import sys; sys.path.insert(0, '/tmp/macrolab_calc')
import numpy as np, pandas as pd, dp
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.max_columns', 60)
pct = lambda s, v=None: round((s.dropna() <= (s.dropna().iloc[-1] if v is None else v)).mean()*100, 0)
def ols(y, X, names):
    X = np.column_stack([np.ones(len(X)), X]); b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y-X@b
    s2 = e@e/(len(y)-X.shape[1]); se = np.sqrt(np.diag(s2*np.linalg.inv(X.T@X))); r2 = 1-(e@e)/((y-y.mean())@(y-y.mean()))
    return {n: (round(float(bi), 3), round(float(bi/si), 1)) for n, bi, si in zip(['c']+names, b, se)}, round(float(r2), 2), len(y)
us2, us10, tips, dff, cpi = [dp.s(x) for x in ['S202', 'S201', 'S200', 'S199', 'S197']]
cny = dp.s('S198'); on = dp.s('S194'); cnh = dp.s('S205'); mid = dp.s('S193'); cfets = dp.s('S195'); dxy = dp.s('S206'); bus = dp.s('S203')
y1 = dp.s('S127'); y2 = dp.s('S136'); y10 = dp.s('S131'); ncd = dp.s('S116')
print('=== 汇率 ===')
print('在岸', on.iloc[-1], '中间价', mid.iloc[-1], '离岸', cnh.iloc[-1], ' 在岸-中间价(pips)', round((on.iloc[-1]-mid.iloc[-1])*1e4), ' 年初以来', round((on.iloc[-1]/on.loc[:'2025-12-31'].iloc[-1]-1)*100, 2), ' 同比', round((on.iloc[-1]/on.loc[:'2025-12-15'].iloc[-1]-1)*100, 2), '年内低点', on.loc['2026'].min(), on.loc['2026'].idxmin().date())
print('CFETS', cfets.iloc[-1], '年初', cfets.loc[:'2025-12-31'].iloc[-1], '变动', round((cfets.iloc[-1]/cfets.loc[:'2025-12-31'].iloc[-1]-1)*100, 1), ' 2024以来max', cfets.max(), cfets.idxmax().date(), ' 10-30', cfets.loc[:'2026-10-30'].iloc[-1])
print('美元指数', dxy.iloc[-1], '10-30以来', round((dxy.iloc[-1]/dxy.loc[:'2026-10-30'].iloc[-1]-1)*100, 1), ' 同期美元兑在岸', round((on.iloc[-1]/on.loc[:'2026-10-30'].iloc[-1]-1)*100, 2), ' 名义广义美元 同比', round((bus.iloc[-1]/bus.loc[:'2025-12-11'].iloc[-1]-1)*100, 1))
S = on.iloc[-1]
for nm, ru, rc in [('美元用有效联邦基金4.14, 人民币存单1.3925', 4.14, 1.3925), ('美元用2年国债4.72, 人民币1Y国债1.08', 4.72, 1.0804), ('美元用EFFR 4.14, 人民币 DR001 1.25', 4.14, 1.25)]:
    be = S*(1+rc/100)/(1+ru/100); print(nm, '盈亏平衡汇率', round(be, 3), '人民币需升值%', round((S/be-1)*100, 2))
sp = (us2.reindex(y2.index).ffill()-y2).dropna(); print('中美2年利差(美-中)', round(sp.iloc[-1], 2), '分位2016起', pct(sp), 'max', round(sp.max(), 2), sp.idxmax().date())
r12 = (cny.shift(-250)/cny-1)*100
q = pd.concat([sp.rename('sp'), r12.rename('r')], axis=1, sort=True).dropna()
q['tot'] = q.r+q.sp
print('利差>2时随后12个月 USDCNY变动 mean', q[q.sp > 2].r.mean().round(2), ' 美元持有超额(利差+汇率) mean', q[q.sp > 2].tot.mean().round(2), 'hit', (q[q.sp > 2].tot > 0).mean().round(2), 'n', (q.sp > 2).sum(), '期间', q[q.sp > 2].index.min().date(), q[q.sp > 2].index.max().date())
print('滚动12个月 USDCNY 跌幅(人民币升值)超过2.6%的频率(2016起)', ((cny/cny.shift(250)-1)*100 < -2.6).mean().round(2), ' 最大12个月人民币升值', ((cny/cny.shift(250)-1)*100).min().round(1), ((cny/cny.shift(250)-1)).idxmin().date())
print('12个月变动序列(月末):', ((cny/cny.shift(250)-1)*100).groupby(cny.index.to_period('Q')).last().round(1).iloc[-14:].to_dict())

print('\n=== 恒指(人民币计) 相对 沪深300 ===')
hsi = dp.s('S191'); px = dp.s('S151')
W = pd.concat([hsi, px, cnh, tips, us10, dxy, y10], axis=1, keys=['h', 'a', 'cnh', 'tips', 'us10', 'dxy', 'y10'], sort=True).ffill().dropna()
m = W.groupby(W.index.to_period('M')).last(); m = m.iloc[:-1]
d = pd.DataFrame({'rel': (np.log(m.h*m.cnh).diff()-np.log(m.a).diff())*100, 'dt': m.tips.diff(), 'dxy': np.log(m.dxy).diff()*100, 'dy': m.y10.diff(), 'a': np.log(m.a).diff()*100}).dropna()
print(ols(d.rel.values, d[['dt', 'dxy', 'dy']].values, ['ΔTIPS', 'DXY%', 'Δ中国10Y']))
h12 = (W.h*W.cnh); rel = h12/W.a
print('恒指/300 比值分位(2021起)', pct(rel), ' 6个月相对', round((rel.iloc[-1]/rel.loc[:'2026-06-15'].iloc[-1]-1)*100, 1), ' 12个月', round((rel.iloc[-1]/rel.loc[:'2025-12-15'].iloc[-1]-1)*100, 1))
f = (rel.shift(-250)/rel-1)*100; b = (rel/rel.shift(125)-1)*100; q = pd.concat([b.rename('b'), f.rename('f')], axis=1).dropna()
print(q.groupby(pd.cut(q.b, [-50, -10, -5, 0, 5, 10, 60]), observed=True).f.agg(['count', 'mean', 'min', 'max', lambda s: (s > 0).mean()]).round(2).to_string())
t12 = (W.tips-W.tips.shift(250)); print('美实际利率12个月变动', round(t12.iloc[-1], 2))

print('\n=== 黄金 ===')
au = dp.s('S218'); cx = dp.s('S209'); spot = dp.s('S213')
print('沪金', au.iloc[-1], 'max', au.max(), au.idxmax().date(), '回撤', round((au.iloc[-1]/au.max()-1)*100, 1), '年内', round((au.iloc[-1]/au.loc[:'2025-12-31'].iloc[-1]-1)*100, 1), '同比', round((au.iloc[-1]/au.loc[:'2025-12-15'].iloc[-1]-1)*100, 1), ' COMEX', cx.iloc[-1], 'max', cx.max(), cx.idxmax().date(), round((cx.iloc[-1]/cx.max()-1)*100, 1))
G = pd.concat([au, tips, bus, cny], axis=1, keys=['au', 'tips', 'bus', 'cny'], sort=True).ffill().dropna(); G['usd'] = G.au/G.cny*31.1035
gm = G.groupby(G.index.to_period('M')).last().iloc[:-1]
gd = pd.DataFrame({'g': np.log(gm.usd).diff()*100, 'dt': gm.tips.diff(), 'b': np.log(gm.bus).diff()*100}).dropna()
for a, b in [('2016', '2021-12'), ('2022', '2025-09'), ('2025-10', '2026-11'), ('2016', '2026-11')]:
    x = gd.loc[a:b]; print(a, b, ols(x.g.values, x[['dt', 'b']].values, ['ΔTIPS', '广义美元%']))
g12 = (au.shift(-243)/au-1)*100
t = tips.reindex(au.index).ffill(); q = pd.concat([t.rename('t'), g12.rename('g')], axis=1).dropna()
print('实际利率水平 → 沪金随后12个月 (2016起)'); print(q.loc['2016':].groupby(pd.cut(q.loc['2016':].t, [-2, -.5, 0, .5, 1, 1.5, 2, 2.5, 3]), observed=True).g.agg(['count', 'mean', 'min', 'max', lambda s: (s > 0).mean()]).round(2).to_string())
dd = au/au.rolling(250).max()-1
first = []
last = -999
for i, (dte, v) in enumerate(dd.items()):
    if v <= -.25 and i-last > 250:
        first.append(dte); last = i
print('首次较一年高点回撤25%:', [(x.date(), round(g12.get(x, np.nan), 1)) for x in first])
print('实际利率现值', tips.iloc[-1], '分位(2016起)', pct(tips), 'max', tips.max(), tips.idxmax().date())
print('美国CPI同比', round((cpi.iloc[-1]/cpi.loc['2025-11-01']-1)*100, 2), ' 3个月年化(未季调)', round(((cpi.iloc[-1]/cpi.loc['2026-08-01'])**4-1)*100, 2))
print('2年美债-EFFR', round(us2.iloc[-1]-dff.iloc[-1], 2), ' EFFR 9月前', dff.loc['2026-09-10'], ' 现', dff.iloc[-1])

print('\n=== 铜/工业品/油 ===')
cu = dp.s('S211'); nh = dp.s('S212'); br = dp.s('S207'); cu0 = dp.s('S210')
for n, s in [('沪铜', cu), ('南华工业', nh), ('布伦特', br)]:
    print(n, s.iloc[-1], 'max', s.max(), s.idxmax().date(), '回撤', round((s.iloc[-1]/s.max()-1)*100, 1), '年内', round((s.iloc[-1]/s.loc[:'2025-12-31'].iloc[-1]-1)*100, 1), '同比', round((s.iloc[-1]/s.loc[:'2025-12-15'].iloc[-1]-1)*100, 1), ' 9月末以来', round((s.iloc[-1]/s.loc[:'2026-09-30'].iloc[-1]-1)*100, 1))
c12 = (cu0.shift(-243)/cu0-1)*100; dd = (cu0/cu0.rolling(250).max()-1)*100; q = pd.concat([dd.rename('dd'), c12.rename('f')], axis=1).dropna()
print(q.groupby(pd.cut(q.dd, [-50, -20, -15, -10, -5, 0.1]), observed=True).f.agg(['count', 'mean', 'median', 'min', 'max', lambda s: (s > 0).mean()]).round(1).to_string())
print('沪铜当前回撤', dd.iloc[-1].round(1), ' 年化波动近250日', round(cu.pct_change().iloc[-250:].std()*np.sqrt(243)*100, 1), '沪金', round(au.pct_change().iloc[-250:].std()*np.sqrt(243)*100, 1))
p = dp.s('S030'); n12 = nh.groupby(nh.index.to_period('M')).mean(); n12.index = n12.index.to_timestamp(); ny = (n12/n12.shift(12)-1)*100
q = pd.concat([ny.rename('nh'), p.rename('ppi')], axis=1, sort=True).dropna(); print('PPI~南华工业品均价同比', ols(q.ppi.values, q[['nh']].values, ['nh']), '相关', q.corr().iloc[0, 1].round(2))
print('南华同比 路径(价格维持12-15水平):')
ex = n12.copy(); cur = nh.iloc[-1]
for d0 in pd.date_range('2026-12-01', '2027-12-01', freq='MS'): ex.loc[d0] = cur
yy = (ex/ex.shift(12)-1)*100; print(yy.loc['2026-10':].round(1).to_dict())
