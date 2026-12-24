# 检验：10年国债收益率跟的是“全社会借了多少”，还是名义增长/PPI？
from load import *
from ols import ols
tsf=S('S096'); gov=S('S103')
print(tsf.index.min(), tsf.index.max(), len(tsf))
y10=eom(S('S131')); ppi=S('S030'); 
f12=tsf.rolling(12).sum(); g12=gov.rolling(12).sum(); x12=f12-g12
gdp=S('S001'); print(S('S001').tail(3), S('S009').tail(3), S('S016').tail(3), S('S017').tail(3))
imp=(f12-f12.shift(12))/1e4; ig=(g12-g12.shift(12))/1e4; ix=(x12-x12.shift(12))/1e4
dy=(y10-y10.shift(12))*100
dppi=ppi-ppi.shift(12)
d=pd.concat([dy.rename('d10'),imp.rename('imp'),ig.rename('igov'),ix.rename('iex'),dppi.rename('dppi')],axis=1).dropna()
print(len(d), d.index.min(), d.index.max())
print(d.corr().round(2))
for cols in (['imp'],['dppi'],['imp','dppi'],['igov','iex'],['igov','iex','dppi']):
    t,r2,n=ols(d['d10'],d[cols]); print(cols,'R2',round(r2,2),n); print(t.round(2))
# 年度对照
yr=pd.DataFrame({'TSF':tsf.resample('YE').sum()/1e4,'GOV':gov.resample('YE').sum()/1e4}); yr['dTSF']=yr.TSF.diff(); yr['dGOV']=yr.GOV.diff()
y=S('S131').resample('YE').last(); yr['10y']=y; yr['d10']=y.diff()*100
print(yr.round(2))
print(d.iloc[::3].round(1).to_string())
