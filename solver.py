"""Diffusion resistance solver (A0 constant-resistance approximation vs. reference).
c in M, T in K, i in A/cm2, r in ohm cm2. Mean c = 1 M.
"""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.integrate import cumulative_simpson
from landesfeind_properties import (D_landesfeind as D, t_plus_landesfeind as tp,
    tdf_landesfeind as chi, kappa_landesfeind as kappa)

F, R = 96485.33212, 8.314462618
L = 500e-6


class Cell:
    def __init__(self, s, T, length=L, n=12000, freeze=False):
        self.s, self.T = s, T
        self.k = kappa(1, T, s)
        self.d = D(1, T, s)
        self.K = (1 - tp(1, T, s))**2 * chi(1, T, s)
        self.ne = 2 * R * T * self.K * self.k / (F**2 * self.d * 1000)
        self.r = length * self.ne / self.k * 1e4  # r_D,0 in ohm cm2
        c = np.linspace(0, 6, n + 1)
        g = D(np.clip(c, 0.1, 3) if freeze else c, T, s) / (1 - tp(c, T, s))
        assert np.all(g > 0)
        # Scale the transport integral directly to A/cm2. Its span equals applied current density.
        w = g * 1000 * F / (length * 1e4)
        p = cumulative_simpson(w, x=c, initial=0)
        m = cumulative_simpson((c - 1) * w, x=c, initial=0)
        self.inv = CubicSpline(p, c, extrapolate=False)
        self.m = CubicSpline(p, m, extrapolate=False)
        self.p0 = p[n // 6]
        self.end = p[-1]
        self.jlim = brentq(self.m, self.p0, self.end, xtol=1e-15)
        self.jfit = (
            brentq(lambda x: self.m(x) - self.m(p[n // 60]), self.p0, self.end, xtol=1e-15) - p[n // 60]
            if self.m(p[n // 60]) <= self.m(p[n // 2])
            else p[n // 2] - brentq(lambda x: self.m(x) - self.m(p[n // 2]), 0, self.p0, xtol=1e-15)
        )
        # Integrate the diffusion potential in log c; split at both continuation boundaries.
        u = np.concatenate(
            [np.linspace(a, b, n // 3, endpoint=False) for a, b in zip(np.log([1e-6, 0.1, 3]), np.log([0.1, 3, 6]))]
            + [[np.log(6)]]
        )
        z = np.exp(u)
        v = 2 * R * T / F * (1 - tp(z, T, s)) * chi(z, T, s)
        self.V = CubicSpline(u, cumulative_simpson(v, x=u, initial=0), extrapolate=False)

    def endpoints(self, j):
        assert 0 < j < self.jlim
        upper = min(self.p0, np.nextafter(self.end - j, 0))
        a = brentq(lambda x: self.m(x + j) - self.m(x), max(0.0, self.p0 - j), upper, xtol=1e-15)
        return self.inv(np.array([a, a + j]))

    def result(self, j):
        lo, hi = self.endpoints(j)
        ref = np.diff(self.V(np.log([lo, hi])))[0] / j
        return dict(
            i_Acm2=j,
            cmin_M=lo,
            cmax_M=hi,
            in_fit=lo >= 0.1 and hi <= 3,
            ref_ohmcm2=ref,
            rD0_ohmcm2=self.r,
            err_pct=100 * (self.r / ref - 1),
        )
