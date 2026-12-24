# 12个月持有的历史频率：10年 vs 现金、30年 vs 10年、AAA vs 现金；债券回报用 票息+骑乘近似(曲线重估)
from load import *
import numpy as np
y={1:S('S127'),3:S('S128'),5:S('S129'),10:S('S131'),30:S('S132')}
Y=pd.DataFrame(y).dropna(); print(Y.index.min(),Y.index.max(),len(Y))
def price(c,ytm,n): # 年付息
    y_=ytm/100; c_=c/100
    k=np.arange(1,int(np.floor(n))+1) if n>=1 else np.array([])
    # 剩余期限 n 年, 每年付息
    t=np.array([n-i for i in range(int(np.floor(n)),-1,-1)]); t=t[t>0]
    return (c_/(1+y_)**t).sum()+1/(1+y_)**n
def hold(M,y0,curve1):
    n=M-1; yy=np.interp(n,list(curve1.index),curve1.values)
    return (price(y0,yy,n)+y0/100-1)*100
rows=[]
dates=Y.index
for d in dates[::5]:
    e=d+pd.DateOffset(years=1)
    if e>dates[-1]: break
    c1=Y.loc[:e].iloc[-1]; c0=Y.loc[d]
    r10=hold(10,c0[10],c1); r30=hold(30,c0[30],c1); r3=hold(3,c0[3],c1)
    rows.append((d,r10,r30,r3,c0[1],c0[10],c0[30],c1[10]-c0[10]))
R=pd.DataFrame(rows,columns=['d','r10','r30','r3','cash','y10','y30','dy']).set_index('d')
R['x10']=R.r10-R.cash; R['x30']=R.r30-R.r10
for a in ('2016','2019','2021','2023'):
    q=R[a:]; print(a,'n',len(q),'P(10y>cash)',round((q.x10>0).mean(),2),'P(30y>10y)',round((q.x30>0).mean(),2),'均值',round(q.x10.mean(),2),round(q.x30.mean(),2))
R['term']=R.y10-R.cash; R['ts']=R.y30-R.y10
for lo,hi in ((0,.35),(.35,.55),(.55,.9),(.9,3)):
    q=R[(R.term>=lo)&(R.term<hi)]; print('10-1 in',lo,hi,len(q),round((q.x10>0).mean(),2) if len(q) else None, round(q.x10.mean(),2))
print('失败年份(10y<cash)起点:'); f=R[R.x10<0]; print(f.groupby([f.index.year,f.index.quarter]).size().to_string())
# AAA vs cash：中债AAA3年
a=S('S133').dropna(); g3=S('S128'); c=S('S127')
rows=[]
A=pd.DataFrame({'a':a,'g':g3,'c':c}).dropna(); print('AAA',A.index.min(),A.index.max())
g1=S('S127');
for d in A.index[::5]:
    e=d+pd.DateOffset(years=1)
    if e>A.index[-1]: break
    # 1年后剩2年，用3年收益率近似（不计骑乘）
    y0=A.a[d]; y1=A.a[:e].iloc[-1]; ra=(price(y0,y1,2)+y0/100-1)*100
    z0=A.g[d]; z1=A.g[:e].iloc[-1]; rg=(price(z0,z1,2)+z0/100-1)*100
    rows.append((d,ra-A.c[d],ra-rg,A.a[d]-A.g[d]))
Q=pd.DataFrame(rows,columns=['d','xa','xg','sp']).set_index('d')
for a_ in ('2016','2019','2021'):
    q=Q[a_:]; print(a_,'P(AAA>cash)',round((q.xa>0).mean(),2),'P(AAA>CGB3)',round((q.xg>0).mean(),2),len(q), '均值',round(q.xa.mean(),2),round(q.xg.mean(),2))
# 权益与商品
P={'300TR':S('S149'),'金':S('S218'),'铜':S('S210'),'布油':S('S207')}
for k,v in P.items():
    s=eom(v); r=(s.shift(-12)/s-1)*100; cc=eom(S('S127')).reindex(s.index,method='ffill'); x=(r-cc).dropna(); print(k,x.index.min().date(),'P(>cash)',round((x>0).mean(),2),len(x),'均值',round(x.mean(),1))
