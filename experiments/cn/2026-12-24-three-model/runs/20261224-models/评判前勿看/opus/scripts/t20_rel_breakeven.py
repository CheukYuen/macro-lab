# 红利、科创50、恒指相对沪深300的“盈亏平衡点”：沪深300涨多少，相对收益的符号会翻转？
from load import *
from ols import ols
c300=S('S149'); print(c300.index.min(), c300.index.max())
div=tr('H00922'); star=tr('000688CNY01'); print(div.index.min(), div.index.max(), star.index.min(), star.index.max())
hsi=S('S191'); fx=S('S194'); fx2=S('S198'); print(hsi.index.min(), fx.index.min(), fx2.index.min())
p300=S('S151')
m=pd.concat([eom(c300).rename('c'),eom(div).rename('d'),eom(star).rename('s')],axis=1)
for h in (3,6,12):
    r=(m.shift(-h)/m-1)*100
    for k in ('d','s'):
        x=pd.concat([(r[k]-r['c']).rename('rel'),r['c'].rename('c')],axis=1).dropna()
        t,r2,n=ols(x['rel'],x[['c']]); a,b=t.loc['c','b'],None
        a=t['b'].iloc[0]; b=t['b'].iloc[1]
        be=-a/b
        up=x[x.c>1.08*h/12]; dn=x[x.c<=1.08*h/12]
        print(f'h={h} {k}: a={a:.2f} b={b:.2f} t={t["t"].iloc[1]:.1f} R2={r2:.2f} n={n} breakeven300={be:.1f}% | P(rel<0|300>cash)={(up.rel<0).mean():.2f} (n={len(up)}), P(rel<0|300<=cash)={(dn.rel<0).mean():.2f} (n={len(dn)}), uncond P(rel<0)={(x.rel<0).mean():.2f}')
# 自2021以来
print('since 2021')
m2=m['2021':]
for h in (12,):
    r=(m2.shift(-h)/m2-1)*100
    for k in ('d','s'):
        x=pd.concat([(r[k]-r['c']).rename('rel'),r['c'].rename('c')],axis=1).dropna()
        t,r2,n=ols(x['rel'],x[['c']]); a=t['b'].iloc[0]; b=t['b'].iloc[1]
        up=x[x.c>1.08]; dn=x[x.c<=1.08]
        print(f'h={h} {k}: a={a:.2f} b={b:.2f} R2={r2:.2f} n={n} be={-a/b:.1f} | P(rel<0|up)={(up.rel<0).mean():.2f} n={len(up)} P(rel<0|dn)={(dn.rel<0).mean():.2f} n={len(dn)}')
# 科创50：排除2024-09~2026-06的风险偏好行情后
r=(m.shift(-12)/m-1)*100
x=pd.concat([(r['s']-r['c']).rename('rel'),r['c'].rename('c')],axis=1).dropna()
print(x.iloc[::3].round(1).to_string())
