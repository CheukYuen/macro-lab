# 红利相对沪深300：沪深300涨多少才跑输；当前估值比价下的历史结果；油价、标普的敏感度（2026）
from load import *
from ols import ols
c=eom(S('S149')); d=eom(tr('H00922')); r=lambda s,h:(s.shift(-h)/s-1)*100
x=pd.DataFrame({'rel':r(d,12)-r(c,12),'c':r(c,12)}).dropna()
for a in ('2016','2021'):
    q=x[a:]; t,r2,n=ols(q.rel,q[['c']]); A,B=t.b; print(a,'n',n,'截距',round(A,1),'斜率',round(B,2),'R2',round(r2,2),'翻转点',round(-A/B,1))
    for lo,hi in ((-99,0),(0,5),(5,10),(10,15),(15,99)):
        z=q[(q.c>lo)&(q.c<=hi)]; print('  300在(%d,%d]: n=%d 红利跑输比例 %.2f 平均相对 %.1f'%(lo,hi,len(z),(z.rel<0).mean() if len(z) else float('nan'),z.rel.mean() if len(z) else float('nan')))
# 估值比价 + 300回报 两变量
pe=S('S171')/S('S173'); pe.index=pe.index; q=pd.DataFrame({'rel':x.rel,'c':x.c,'pe':pe}).dropna(); t,r2,n=ols(q.rel,q[['c','pe']]); print(t.round(2),round(r2,2),n)
print('当前比价',round(pe.iloc[-1],3)); print('比价>=0.60 的月份:'); print(q[q.pe>=.60].round(2).to_string())
