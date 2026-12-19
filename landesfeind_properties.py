"""
Exact Landesfeind & Gasteiger (2019) electrolyte transport & thermodynamic
parameterizations for 0.1-3.0 M LiPF6 in:
  - EC:DMC (1:1 w:w)
  - EC:EMC (3:7 w:w)
  - EMC:FEC (19:1 w:w)
across -10 to +50 degC (263.15 to 323.15 K).

Reference:
  J. Landesfeind and H. A. Gasteiger, J. Electrochem. Soc. 166 (14),
  A3079-A3097 (2019), Eqs. (15), (18), (19), (20) and Table II.
"""

import numpy as np

# Table II parameters from Landesfeind & Gasteiger (2019)
LANDESFEIND_PARAMS = {
    "EC_DMC_1_1": {
        "label": "EC:DMC (1:1 w:w)",
        "kappa": [0.798, 228.0, -1.22, 0.509, -0.00400, 0.00379],
        "D": [1470.0, 1.33, -1690.0, -563.0],
        "TDF": [-5.58, 7.17, 3.80e-2, 1.91, -6.65e-2, -5.08e-5, 1.10e-1, -6.10e-3, 1.51e-4],
        "t_plus": [-7.91, 0.245, 5.28e-2, 0.698, -1.08e-2, -8.21e-5, 7.43e-4, -2.22e-3, 3.07e-5],
    },
    "EC_EMC_3_7": {
        "label": "EC:EMC (3:7 w:w)",
        "kappa": [0.521, 228.0, -1.06, 0.353, -0.00359, 0.00148],
        "D": [1010.0, 1.01, -1560.0, -487.0],
        "TDF": [25.7, -45.1, -1.77e-1, 1.94, 2.95e-1, 3.08e-4, 2.59e-1, -9.46e-3, -4.54e-4],
        "t_plus": [-12.8, -6.12, 8.21e-2, 0.904, 3.18e-2, -1.27e-4, 1.75e-2, -3.12e-3, -3.96e-5],
    },
    "EMC_FEC_19_1": {
        "label": "EMC:FEC (19:1 w:w)",
        "kappa": [0.0251, 175.0, 1.23, 0.205, -0.0881, 0.00283],
        "D": [586.0, 1.33, -1380.0, -582.0],
        "TDF": [3.22, -10.1, -1.58e-2, 6.12, 2.96e-2, 2.42e-5, -2.22e-1, -1.57e-2, 6.30e-6],
        "t_plus": [-12.2, -3.05, 8.38e-2, 1.78, 1.51e-3, -1.37e-4, -2.45e-2, -5.15e-3, 2.14e-5],
    },
}


def _poly_9(c, T_K, p):
    """Eqs. (19) and (20) in Landesfeind & Gasteiger (2019)."""
    p1, p2, p3, p4, p5, p6, p7, p8, p9 = p
    return (
        p1
        + p2 * c
        + p3 * T_K
        + p4 * (c**2)
        + p5 * c * T_K
        + p6 * (T_K**2)
        + p7 * (c**3)
        + p8 * (c**2) * T_K
        + p9 * c * (T_K**2)
    )


def kappa_landesfeind(c_M, T_K, system="EC_EMC_3_7"):
    """Ionic conductivity in S/m (Eq. 15 converted from mS/cm to S/m)."""
    c = np.maximum(np.asarray(c_M, dtype=float), 0.0)
    T = np.asarray(T_K, dtype=float)
    p1, p2, p3, p4, p5, p6 = LANDESFEIND_PARAMS[system]["kappa"]
    num = 1.0 + p3 * np.sqrt(c) + p4 * (1.0 + p5 * np.exp(1000.0 / T)) * c
    den = 1.0 + (c**4) * (p6 * np.exp(1000.0 / T))
    kappa_mScm = p1 * (1.0 + (T - p2)) * c * (num / den)
    return 0.1 * np.maximum(kappa_mScm, 1e-6)  # S/m


def D_landesfeind(c_M, T_K, system="EC_EMC_3_7"):
    """Binary diffusion coefficient in m^2/s (Eq. 18 converted from 1e-6 cm^2/s)."""
    c = np.maximum(np.asarray(c_M, dtype=float), 0.0)
    T = np.asarray(T_K, dtype=float)
    p1, p2, p3, p4 = LANDESFEIND_PARAMS[system]["D"]
    D_1e6_cm2s = p1 * np.exp(p2 * c) * np.exp(p3 / T) * np.exp((p4 / T) * c)
    return 1e-10 * D_1e6_cm2s  # m^2/s


def tdf_landesfeind(c_M, T_K, system="EC_EMC_3_7", clamp_bounds=True):
    """Thermodynamic factor TDF = 1 + d ln(f_+-) / d ln(c) (Eq. 19).
    For c < 0.1 M, linearly interpolate toward TDF(0) = 1.0.
    For c > 3.0 M (above fitted range), hold constant at TDF(3.0 M, T).
    """
    c = np.asarray(c_M, dtype=float)
    T = np.asarray(T_K, dtype=float)
    p = LANDESFEIND_PARAMS[system]["TDF"]
    if not clamp_bounds:
        return np.maximum(_poly_9(c, T, p), 0.05)

    c_hi = np.minimum(c, 3.0)
    val_c = _poly_9(c_hi, T, p)
    val_01 = _poly_9(0.1, T, p)
    ramp = 1.0 + (c / 0.1) * (val_01 - 1.0)
    out = np.where(c < 0.1, ramp, val_c)
    return np.maximum(out, 0.05)


def t_plus_landesfeind(c_M, T_K, system="EC_EMC_3_7", clamp_bounds=True):
    """Cationic transference number t_+^0 (Eq. 20).
    For c outside [0.1, 3.0] M (the fitted range), clamp to [0.1, 3.0] M
    to avoid unphysical cubic polynomial divergence.
    """
    c = np.asarray(c_M, dtype=float)
    T = np.asarray(T_K, dtype=float)
    p = LANDESFEIND_PARAMS[system]["t_plus"]
    c_eval = np.clip(c, 0.1, 3.0) if clamp_bounds else c
    return _poly_9(c_eval, T, p)


if __name__ == "__main__":
    # Verify against quoted numbers in Landesfeind & Gasteiger (2019)
    for sys_key in ["EC_DMC_1_1", "EC_EMC_3_7", "EMC_FEC_19_1"]:
        k20 = kappa_landesfeind(1.0, 293.15, sys_key) * 10.0  # mS/cm
        k30 = kappa_landesfeind(1.0, 303.15, sys_key) * 10.0
        D20 = D_landesfeind(1.0, 293.15, sys_key) * 1e10  # 1e-6 cm^2/s
        D30 = D_landesfeind(1.0, 303.15, sys_key) * 1e10
        tdf20 = tdf_landesfeind(1.0, 293.15, sys_key)
        tdf30 = tdf_landesfeind(1.0, 303.15, sys_key)
        tp20 = t_plus_landesfeind(1.0, 293.15, sys_key)
        tp30 = t_plus_landesfeind(1.0, 303.15, sys_key)
        print(
            f"{sys_key} (1.0 M): "
            f"k(20C)={k20:.2f}, k(30C)={k30:.2f} mS/cm | "
            f"D(20C)={D20:.2f}, D(30C)={D30:.2f}e-6 cm2/s | "
            f"TDF(20C)={tdf20:.2f}, TDF(30C)={tdf30:.2f} | "
            f"t+(20C)={tp20:.2f}, t+(30C)={tp30:.2f}"
        )
