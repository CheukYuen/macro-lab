# 非政府融资同比 vs 10年收益率：列联表；剔除置换影响后是否仍成立；总量是否有解释力
from load import *
from ols import ols
tsf=S('S096'); gov=S('S103'); y10=eom(S('S131')); ref=S('S066')
f12=tsf.rolling(12).sum(); g12=gov.rolling(12).sum(); x12=f12-g12
d=pd.DataFrame({'d10':(y10-y10.shift(12))*100,'igov':(g12-g12.shift(12))/1e4,'iex':(x12-x12.shift(12))/1e4}).dropna()
d['itot']=d.igov+d.iex
print(d.corr().round(2)); 
for a,b,n in ((-99,0,'少增'),(0,99,'多增')):
    q=d[(d.iex>a)&(d.iex<=b)]; print(n,len(q),'d10>+5bp:',(q.d10>5).sum(),'d10>+11bp:',(q.d10>11).sum(),'均值',q.d10.mean().round(1),'中位',q.d10.median().round(1))
print('d10>5 的月份'); print(d[d.d10>5].round(2).to_string())
# 置换近似：2024-11:11000? 用已知节点：2024Q4 2万亿(11月~12月)，2025 2万亿，2026 1.9万亿；按再融资债当月占比分配
def m(s):
    x=s.diff(); jan=s.index.month==1; x[jan]=s[jan]; return x
r=m(ref); sw=pd.Series(0.0,index=tsf.index)
w=r['2024-11':'2024-12']; sw[w.index]=20000*w/w.sum()
w=r['2025-01':'2025-09']; sw[w.index]=20000*w/w.sum()
w=r['2026-01':'2026-10']; sw[w.index]=20000*w/w.sum()
s12=sw.rolling(12).sum(); isw=((s12-s12.shift(12))/1e4).fillna(0).reindex(d.index).fillna(0)
d['iex_adj']=d.iex+isw; d['igov_adj']=d.igov-isw
print('置换12个月合计 同比(万亿):'); print(isw['2024-10':].round(2).to_string())
print(d[['d10','iex','iex_adj','igov','igov_adj','itot']].corr().round(2).iloc[0])
for cols in (['iex_adj'],['igov_adj','iex_adj'],['itot']):
    t,r2,n=ols(d['d10'],d[cols]); print(cols,round(r2,2),n); print(t.round(2))
print(d['2025-10':].round(2).to_string())
