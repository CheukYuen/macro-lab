from load import *
# 2026H2 A 股与标普周收益相关、阶段表现
d=pd.DataFrame({'csi':S('S151'),'star':S('S157'),'div':S('S155'),'hsi':S('S191'),'spx':S('S192'),'gold':S('S218'),'cu':S('S211'),'oil':S('S207')})
w=d.resample('W-FRI').last().ffill(limit=1).pct_change()*100
for a,b in [('2024-01','2025-12'),('2026-01','2026-06'),('2026-07','2026-12')]:
    print(a,b); print(w[a:b].corr()[['spx','csi']].round(2).T.to_string())
seg=[('2026-06-30','2026-10-06'),('2026-10-06','2026-10-30'),('2026-10-30','2026-12-15'),('2026-06-30','2026-12-15')]
for a,b in seg:
    print(a,b,{k:round((asof(d[k].dropna(),b)/asof(d[k].dropna(),a)-1)*100,1) for k in d})
