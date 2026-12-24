# 检验：地方置换（再融资）债券发行 → 企业中长期贷款少增（还款）。置换停止后，非政府融资会不会“自动”好转？
from load import *
from ols import ols
ref=S('S066'); mlt=S('S111'); loans=S('S097'); corp=S('S102'); gov=S('S103'); tsf=S('S096'); hh=S('S110'); bill=S('S112'); trust=S('S100')
# 累计转当月
def m(s):
    d=s.diff(); jan=s.index.month==1; d[jan]=s[jan]; return d
rm=m(ref)
d=pd.DataFrame({'再融资当月':rm,'企业中长贷':mlt,'社融贷款':loans,'企业债':corp,'政府债':gov,'居民中长':hh,'票据':bill})
print(d['2024-01':].round(0).to_string())
y=d-d.shift(12)
y['再融资_L01']=y['再融资当月']+y['再融资当月'].shift(1)
z=y['2025-01':].dropna()
print(z[['再融资当月','企业中长贷','社融贷款']].round(0).to_string())
for cols in (['再融资当月'],['再融资_L01']):
    t,r2,n=ols(z['企业中长贷'],z[cols]); print(cols,round(r2,2),n); print(t.round(2))
# 用3个月滚动
r3=(d.rolling(3).sum()-d.rolling(3).sum().shift(12)).dropna()
t,r2,n=ols(r3['企业中长贷'],r3[['再融资当月']]); print('3m',round(r2,2),n); print(t.round(2))
t,r2,n=ols(r3['社融贷款'],r3[['再融资当月']]); print('3m 社融贷款',round(r2,2),n); print(t.round(2))
