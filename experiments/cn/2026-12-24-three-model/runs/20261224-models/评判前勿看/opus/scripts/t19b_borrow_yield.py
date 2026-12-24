# 长样本：非政府融资、政府融资与名义GDP增速，对10年国债收益率12个月变动的解释力
from load import *
from ols import ols
tsf=S('S096'); gov=S('S103'); y10=eom(S('S131')); y30=eom(S('S132')); 
f12=tsf.rolling(12).sum(); g12=gov.rolling(12).sum(); x12=f12-g12
d=pd.DataFrame({'d10':(y10-y10.shift(12))*100,'d3010':((y30-y10)-(y30-y10).shift(12))*100,'igov':(g12-g12.shift(12))/1e4,'iex':(x12-x12.shift(12))/1e4}).dropna()
print(len(d),d.index.min(),d.index.max()); print(d.corr().round(2))
for y in ('d10','d3010'):
    for cols in (['igov'],['iex'],['igov','iex']):
        t,r2,n=ols(d[y],d[cols]); print(y,cols,'R2',round(r2,2),n); print(t.round(2))
ng=S('S016').copy(); 
# 名义GDP同比变化
q=ng; print('nominal gdp',q.index.min(),q.index.max(),len(q))
dq=pd.DataFrame({'dn':q-q.shift(4)}); 
yq=S('S131').resample('QE').last(); dq['d10']=(yq-yq.shift(4))*100
iq=d[['igov','iex']]; dq=dq.join(iq).dropna(); print(len(dq)); print(dq.corr().round(2)); print(dq.round(2).to_string())
