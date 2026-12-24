from load import *
s=S('S151'); t=S('S149'); m=eom(s); r6=(m/m.shift(6)-1)*100; f=(eom(t).shift(-12)/eom(t)-1)*100
q=r6[r6<=-15]; print('半年跌>=15%的月份'); print(pd.DataFrame({'p6':q,'n12TR':f.reindex(q.index)}).round(1).to_string())
g=S('S128'); a=S('S133'); sp=(a-g)*100
def pr(c,y,n):
    y/=100;c/=100; return sum(c/(1+y)**k for k in range(1,n+1))+1/(1+y)**n
rows=[]
for d0 in sp.index:
    e=d0+pd.DateOffset(years=1)
    if e>sp.index[-1]: break
    if 45<=sp[d0]<=60:
        ra=pr(a[d0],a[:e].iloc[-1],2)-1+a[d0]/100; rg=pr(g[d0],g[:e].iloc[-1],2)-1+g[d0]/100; rows.append((d0,(ra-rg)*100))
R=pd.DataFrame(rows,columns=['d','x']).set_index('d')
for y in('2016','2019'):
    z=R[y:]; print(y,len(z),round((z.x>0).mean(),3),round(z.x.mean(),2))
b=R[R.x<0]; print('失败起点年份',b.groupby(b.index.year).size().to_dict()); print('全部起点年份',R.groupby(R.index.year).size().to_dict())
# 进口：集成电路+计算机 增量
d=pd.read_csv(f'{RP}/补充-gap2.商品量价.csv')
for k in d['商品'].unique():
    x=d[d['商品']==k]; a_=x[x['期标'].str.startswith('2026')]['金额_亿美元'].sum(); b_=x[x['期标'].str.startswith('2025')&~x['期标'].str.endswith('-12')]['金额_亿美元'].sum(); print(k,round(a_),round(b_),round(a_-b_))
# 出口指数近况
e=pd.read_csv(f'{RP}/补充-gap2.出口指数.csv'); print(e.tail(3).to_string())
# 沪深300 波动与安全垫
print('红利/300 价格敏感度(2026H2) 见 t21')
