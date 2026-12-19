"""Independent quadrature of current, salt mass and voltage plus mesh and scaling checks."""
import pandas as pd
from scipy.integrate import quad
from solver import Cell, L, D, tp, chi, F, R


def check():
    tests = []
    windows = pd.read_csv('data/windows.csv')
    for w in windows.to_dict('records'):
        s = w['system']
        T = w['T_C'] + 273.15
        c = Cell(s, T)
        fine = Cell(s, T, n=24000)
        thin = Cell(s, T, length=L / 2)

        def integral(fun, a, b):
            return quad(fun, a, b, epsabs=1e-14, epsrel=1e-11, points=[.1, 3])[0]

        def g(x):
            return 1000 * F * D(x, T, s) / (1 - tp(x, T, s)) / (L * 1e4)

        def v(x):
            return 2 * R * T / F * (1 - tp(x, T, s)) * chi(x, T, s) / x

        for f in [.005, .1, .45, .98, 1.]:
            j = f * c.jlim
            a, b = c.endpoints(j) if f < 1 else (0, float(c.inv(j)))
            checks = dict(
                current=abs(integral(g, a, b) / j - 1),
                mass=abs(integral(lambda x: g(x) * (x - 1), a, b) / j),
                mesh_lim=abs(c.jlim / fine.jlim - 1),
            )
            if f < 1:
                r = c.result(j)['ref_ohmcm2']
                checks.update(
                    voltage=abs(integral(v, a, b) / j / r - 1),
                    mesh_r=abs(fine.result(j)['ref_ohmcm2'] / r - 1),
                    scale=abs(thin.result(2 * j)['ref_ohmcm2'] * 2 / r - 1),
                )
            tests.append(dict(system=s, T_C=T - 273.15, f=f, **checks))

        # The stored 5% threshold must be inside the fit range and reproduce its error.
        j5 = w['err_5pct_Acm2']
        assert j5 < c.jfit
        assert abs(abs(c.result(j5)['err_pct']) - 5.0) < 1e-7

    df = pd.DataFrame(tests)
    df.to_csv('data/tests.csv', index=False)
    print(df.iloc[:, 3:].max())
    assert df.iloc[:, 3:].max().max() < 1e-6

    grid = pd.read_csv('data/grid.csv')
    assert len(grid) == 21960
    assert not grid.duplicated(['T_C', 'system', 'fraction']).any()
    print(grid[grid.fraction == .1].groupby('system').err_pct.min())
    print(grid[grid.fraction == .1].groupby('system').err_pct.idxmin().map(grid.T_C))


if __name__ == '__main__':
    check()
