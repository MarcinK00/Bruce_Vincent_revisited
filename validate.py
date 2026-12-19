"""Independent quadrature of mass, current and voltage plus mesh and scaling checks."""
import pandas as pd
import numpy as np
from scipy.integrate import quad
from solver import Cell, L, D,tp,chi,F,R

def check():
    tests=[]
    for w in pd.read_csv('data/windows.csv').to_dict('records'):
        s=w['system']; T=w['T_C']+273.15
        c=Cell(s,T); fine=Cell(s,T,n=24000); thin=Cell(s,T,length=L/2)
        def integral(fun,a,b):
            return quad(fun,a,b,epsabs=1e-14,epsrel=1e-11,points=[.1,3])[0]
        def g(x): return 1000*F*D(x,T,s)/(1-tp(x,T,s))/(L*1e4)
        def v(x): return 2*R*T/F*(1-tp(x,T,s))*chi(x,T,s)/x
        for f in [.005,.1,.45,.98,1.]:
            j=f*c.jlim
            a,b=c.endpoints(j) if f<1 else (0,float(c.inv(j)))
            checks=dict(current=abs(integral(g,a,b)/j-1),mass=abs(integral(lambda x:g(x)*(x-1),a,b)/j),mesh_lim=abs(c.jlim/fine.jlim-1))
            if f<1:
                r=c.result(j)['ref_ohmcm2']
                checks.update(voltage=abs(integral(v,a,b)/j/r-1),mesh_r=abs(fine.result(j)['ref_ohmcm2']/r-1),scale=abs(thin.result(2*j)['ref_ohmcm2']*2/r-1))
                if j<c.j1:
                    u=j/c.j1
                    ra=integral(lambda x:2*R*T/F*np.sqrt(c.K)/x,1-u,1+u)/j
                    checks['A1']=abs(ra/c.result(j)['A1_ohmcm2']-1)
            tests.append(dict(system=s,T_C=T-273.15,f=f,**checks))
        for tol in (2,5):
            j=w[f'A0_{tol}pct_Acm2']; assert j<c.jfit and abs(abs(c.result(j)['A0_pct'])-tol)<1e-7
    df=pd.DataFrame(tests); df.to_csv('data/tests.csv',index=False)
    print(df.iloc[:,3:].max());assert df.iloc[:,3:].max().max()<1e-6
    grid=pd.read_csv('data/grid.csv'); assert len(grid)==7644 and not grid.duplicated(['T_C','system','fraction']).any()
    print(grid[grid.fraction==.1].groupby('system').A0_pct.min());print(grid[grid.fraction==.1].groupby('system').A0_pct.idxmin().map(grid.T_C))
if __name__=='__main__':check()
