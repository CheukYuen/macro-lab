import numpy as np, pandas as pd
def ols(y,X):
    d=pd.concat([y.rename('y'),X],axis=1).dropna(); Y=d['y'].values; A=np.column_stack([np.ones(len(d)),d[X.columns].values])
    b,*_=np.linalg.lstsq(A,Y,rcond=None); e=Y-A@b; n,k=A.shape
    XtX=np.linalg.inv(A.T@A); V=XtX@(A.T*(e**2))@A@XtX*n/(n-k); se=np.sqrt(np.diag(V))
    r2=1-e@e/((Y-Y.mean())@(Y-Y.mean()))
    return pd.DataFrame({'b':b,'t':b/se},index=['c']+list(X.columns)),r2,n
