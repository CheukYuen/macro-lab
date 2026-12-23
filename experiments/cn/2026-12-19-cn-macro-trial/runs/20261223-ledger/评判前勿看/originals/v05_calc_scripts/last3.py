import sys; sys.path.insert(0,'/tmp/macrolab_calc')
import numpy as np, pandas as pd, dp
# 未花资金若在2027上半年花掉, 对名义增速的影响
g=dp.s('S009').iloc[-4:]; print(g.to_dict()); 
h=dp.s('S009'); print('2026H1', h.loc['2026-01':'2026-06'].sum())
for a in (9067,10200): print(a, round(a/h.loc['2026-01':'2026-06'].sum()*100,2))
# 美元平衡汇率对美元收益的敏感度
for u in (4.14,3.14,3.5): print(u, round(6.69809*1.013925/(1+u/100),3))
# 贸易条件: 顺差增量/GDP
print('顺差增量/GDP', round((44254-41313)/g.sum()*100,2))
# PPI Q3 均值与 Q4
p=dp.s('S036') if False else None
for sid in ('S034','S035','S036','S037','S038','S039'):
    s=dp.s(sid); print(sid, s.iloc[-6:].round(2).to_dict())
# 11-20 之后利差分段
aa,a,ap=dp.s('S141'),dp.s('S142'),dp.s('S143')
for d in ('2026-10-30','2026-11-30','2026-12-15'): print(d,a.loc[d],ap.loc[d],aa.loc[d],round(aa.loc[d]-a.loc[d],1))
z=(aa-a).dropna(); print('AA-AAA 中位',round(z.median(),1),'分位',round((z<=z.iloc[-1]).mean()*100),'最低',round(z.min(),1),z.idxmin().date(),'最高',round(z.max(),1))
c=dp.s('S131'); print('10Y 样本',c.index[0].date(),'min',c.min(),c.idxmin().date())
