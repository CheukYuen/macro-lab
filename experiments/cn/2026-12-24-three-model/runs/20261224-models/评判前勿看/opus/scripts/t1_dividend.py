from load import *
import numpy as np
def ols(y,X,hac=0):
    d=pd.concat([y.rename('y'),X],axis=1).dropna(); Y=d['y'].values; A=np.column_stack([np.ones(len(d)),d[X.columns].values])
    b,*_=np.linalg.lstsq(A,Y,rcond=None); e=Y-A@b; n,k=A.shape
    XtX=np.linalg.inv(A.T@A)
    # White robust
    V=XtX@(A.T*(e**2))@A@XtX*n/(n-k); se=np.sqrt(np.diag(V))
    r2=1-e@e/((Y-Y.mean())@(Y-Y.mean()))
    return pd.DataFrame({'b':b,'t':b/se},index=['c']+list(X.columns)),r2,n
csi=eom(S('S149')); div=eom(tr('H00922')); star=eom(tr('000688CNY01')); y10=eom(S('S131')); y30=eom(S('S132'))
bspot=eom(S('S214')); bf=eom(S('S207')); fx=eom(S('S198')); cu=eom(S('S210')); gold=eom(S('S218')); hsi=eom(S('S191'))
r=lambda s: s.pct_change()*100
D=pd.DataFrame({'csi':r(csi),'div':r(div),'star':r(star),'dy10':y10.diff()*100,'dy30':y30.diff()*100,'oil':r(bspot),'oilf':r(bf),'cu':r(cu),'gold':r(gold),'hsi':r(hsi)})
D=D[:'2026-11']
D['rel']=D['div']-D['csi']; D['relstar']=D['star']-D['csi']
for a,b in [('2016-02','2026-11'),('2016-02','2021-11'),('2021-12','2026-11'),('2024-06','2026-11'),('2025-07','2026-11')]:
    x=D[a:b]
    print('\n',a,b,'n',len(x)); print(x[['rel','csi','dy10','dy30','oil','cu','gold']].corr()['rel'].round(2).to_dict())
    m,r2,n=ols(x['rel'],x[['csi','dy10','oil']]); print(m.round(3).T.to_string(),'R2',round(r2,2),n)
    m,r2,n=ols(x['div'],x[['csi','dy10','oil']]); print('div abs\n',m.round(3).T.to_string(),'R2',round(r2,2),n)
x=D['2024-02':]
print('\nBrent futures sample'); print(x[['rel','relstar','csi','star','div','dy10','oilf','cu']].corr().round(2).to_string())
m,r2,n=ols(x['rel'],x[['csi','dy10','oilf']]); print(m.round(3).T.to_string(),'R2',round(r2,2),n)
