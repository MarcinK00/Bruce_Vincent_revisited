"""Run simulations for the constant diffusion resistance approximation (A0)
on a high-resolution temperature (1 °C step) and current fraction grid.
"""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.optimize import brentq
from solver import Cell

systems = ['EC_EMC_3_7', 'EC_DMC_1_1', 'EMC_FEC_19_1']


def run():
    rows = []
    windows = []
    examples = []
    fracs = np.linspace(0.005, 0.600, 120)
    for s in systems:
        print(f"Simulating {s} (61 temperatures x {len(fracs)} current fractions)...")
        for t in range(-10, 51, 1):
            c = Cell(s, t + 273.15)
            rec = dict(
                system=s,
                T_C=t,
                kappa_Sm=c.k,
                D_m2s=c.d,
                Ne=c.ne,
                rho=1 / (1 + c.ne),
                rD0_ohmcm2=c.r,
                ilim_Acm2=c.jlim,
                ilim_mAcm2=c.jlim * 1000.0,
                fit_end_Acm2=c.jfit,
            )
            prev_f = 0.0
            for f in fracs:
                row = c.result(c.jlim * f)
                rows.append(dict(system=s, T_C=t, fraction=round(float(f), 6), **row))
                if t == 25 and abs(f - 0.10) < 1e-9:
                    examples.append(rows[-1])
                if 'err_5pct_Acm2' not in rec and abs(row['err_pct']) >= 5.0:
                    j5 = brentq(
                        lambda j: abs(c.result(j)['err_pct']) - 5.0,
                        prev_f * c.jlim,
                        f * c.jlim,
                        xtol=1e-14,
                    )
                    rec['err_5pct_Acm2'] = j5
                    rec['err_5pct_mAcm2'] = j5 * 1000.0
                    rec['err_5pct_frac'] = j5 / c.jlim
                prev_f = f
            # If 5% wasn't crossed within 0.60, search up to 0.98
            if 'err_5pct_Acm2' not in rec:
                f_hi = 0.98
                j5 = brentq(
                    lambda j: abs(c.result(j)['err_pct']) - 5.0,
                    fracs[-1] * c.jlim,
                    f_hi * c.jlim,
                    xtol=1e-14,
                )
                rec['err_5pct_Acm2'] = j5
                rec['err_5pct_mAcm2'] = j5 * 1000.0
                rec['err_5pct_frac'] = j5 / c.jlim
            windows.append(rec)

    Path('data').mkdir(exist_ok=True)
    for name, data in [('grid', rows), ('windows', windows), ('examples', examples)]:
        df = pd.DataFrame(data)
        assert not df.duplicated().any()
        df.to_csv('data/' + name + '.csv', index=False)
        print(name, df.shape, 'missing:', df.isna().sum().loc[lambda x: x > 0].to_dict())

    df = pd.DataFrame(rows)
    summary = []
    for f in [0.10, 0.20, 0.30, 0.45]:
        for s in systems:
            d = df[(df.system == s) & (df.fraction <= f + 1e-9)]
            summary.append(dict(system=s, through=f, max_abs_err_pct=d['err_pct'].abs().max()))
    sm = pd.DataFrame(summary)
    print("\nMax |error| (%) across -10 to 50 C:")
    print(sm.to_string(index=False))
    sm.to_csv('data/maxima.csv', index=False)

    wf = pd.DataFrame(windows)
    print("\n5% threshold (mA/cm2) at -10, 25, 50 C:")
    print(wf[wf.T_C.isin([-10, 25, 50])][['system', 'T_C', 'rho', 'rD0_ohmcm2', 'err_5pct_mAcm2', 'err_5pct_frac']].to_string(index=False))


if __name__ == '__main__':
    run()
