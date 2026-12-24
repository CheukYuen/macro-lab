# 各资产对布伦特（人民币）的周度敏感度，2026下半年与2024-25对比；控制标普
from load import *
from ols import ols
P={'沪深300':S('S151'),'科创50':S('S157'),'红利':S('S155'),'恒指':S('S191'),'沪金':S('S218'),'沪铜':S('S210'),'布油':S('S207'),'标普':S('S192')}
Y={'10年国债':S('S131'),'30年国债':S('S132'),'3年国债':S('S128'),'AAA3年':S('S133'),'美债实际10y':S('S200')}
w={k:v.resample('W-FRI').last().pct_change()*100 for k,v in P.items()}
w.update({k:v.resample('W-FRI').last().diff()*100 for k,v in Y.items()})
W=pd.DataFrame(w)
for nm,a,b in (('2024-25','2024-01','2025-12'),('2026全年','2026-01','2026-12'),('2026H2','2026-07','2026-12')):
    print(nm)
    for k in W.columns:
        if k in('布油','标普'): continue
        d=W.loc[a:b,[k,'布油','标普']].dropna()
        t,r2,n=ols(d[k],d[['布油','标普']]); t1,r1,_=ols(d[k],d[['布油']])
        print(f"  {k:8s} 单变量布油 {t1['b'].iloc[1]:+.3f}(t{t1['t'].iloc[1]:+.1f}) | 控制标普: 布油 {t['b'].iloc[1]:+.3f}(t{t['t'].iloc[1]:+.1f}) 标普 {t['b'].iloc[2]:+.3f}(t{t['t'].iloc[2]:+.1f}) R2={r2:.2f} n={n}")
