import sys; sys.path.insert(0,'/tmp/macrolab_calc')
import numpy as np, pandas as pd, dp
mom=dp.s('S039')
for m in (.3,.1,0,-.1,-.2):
    def y(k): # k = months after 2026-11
        h=list(mom.loc['2025-12-01':'2026-11-01'].values)
        w=h[k:]+[m]*k
        return round((np.prod(1+np.array(w[-12:])/100)-1)*100,1)
    print(m,{'2027-02':y(3),'03':y(4),'04':y(5),'05':y(6),'06':y(7),'12':y(12) if m is not None else None})
aa,a=dp.s('S141'),dp.s('S142'); g=aa-a
for d in ('2026-10-26','2026-10-30','2026-11-09','2026-11-10','2026-11-20','2026-11-27','2026-12-10','2026-12-11','2026-12-15'): print(d,round(g.loc[d],1),'AAA',a.loc[d],'AA',aa.loc[d])
ev=[74.8,71.2,52.9,2.2,22.3,29.3,40.3,29.6]; print('再走阔中位数',np.median(ev))
print('LPR', dp.s('S113').loc['2025-04':'2025-07'].to_dict(), 'omo', dp.s('S117').loc['2025-05-06':'2025-05-09'].to_dict())
t=dp.s('S024'); print(t.iloc[-3:])
x=dp.s('S012'); print('居民收入实际', x.iloc[-1])
h=dp.s('S107'); print('居民中长贷起点', h.index[0], (h-h.shift(12)).dropna().index[0])
c=dp.s('S102'); nov=c[c.index.month==11]; print(nov.to_dict())
r=dp.s('S155')/dp.s('S151'); r6=(r/r.shift(121)-1)*100; print('红利6个月相对',r6.iloc[-1].round(1)); 
spx=dp.s('S192'); print('SPX 高点', spx.loc['2026'].idxmax().date(), round((spx.iloc[-1]/spx.loc['2026'].max()-1)*100,1))
print('Brent', dp.s('S207').loc['2026-10-23'], dp.s('S207').iloc[-1])
print('CNY 9-24 起', dp.s('S194').loc['2026-10-30'])
