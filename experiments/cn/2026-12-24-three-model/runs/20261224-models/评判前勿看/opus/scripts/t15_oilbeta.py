from load import *; from ols import ols
d=pd.DataFrame({'csi':S('S151'),'star':S('S157'),'div':S('S155'),'hsi':S('S191'),'spx':S('S192'),'cu':S('S211'),'oil':S('S207'),'gold':S('S218')})
w=(d.resample('W-FRI').last().ffill(limit=1).pct_change()*100)
w['tips']=S('S200').resample('W-FRI').last().diff()*100; w['cgb']=S('S131').resample('W-FRI').last().diff()*100
w['divrel']=w['div']-w['csi']; w['starrel']=w['star']-w['csi']; w['hsirel']=w['hsi']-w['csi']
for a,b in [('2024-02','2025-12'),('2026-01','2026-06'),('2026-07','2026-12'),('2026-01','2026-12')]:
    print('\n==',a,b)
    for y in ['csi','div','star','divrel','starrel','hsirel']:
        m,r2,n=ols(w[y][a:b],w[['spx','oil','tips']][a:b]); print(y.ljust(8),'n',n,'R2',round(r2,2),' '.join(f"{i}:{m.b[i]:.3f}(t{m.t[i]:.1f})" for i in m.index[1:]))
# 剔除 7-9 月科技去杠杆最剧烈几周的稳健性：去掉 STAR 周跌幅>8% 的周
x=w['2026-07':'2026-12']; x=x[x['star']>-8]
m,r2,n=ols(x['csi'],x[['spx','oil','tips']]); print('\nH2 剔除科创周跌>8%：n',n,'R2',round(r2,2),m.round(3).T.to_string())
