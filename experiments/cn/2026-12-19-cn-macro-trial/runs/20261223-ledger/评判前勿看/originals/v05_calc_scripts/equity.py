import sys; sys.path.insert(0, '/tmp/macrolab_calc')
import numpy as np, pandas as pd, dp
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.max_columns', 60)
pct = lambda s, v=None: round((s.dropna() <= (s.dropna().iloc[-1] if v is None else v)).mean()*100, 0)
tr = dp.s('S149'); px = dp.s('S151'); div = dp.s('S155'); kc = dp.s('S157'); cyb = dp.s('S190'); a8 = dp.s('S153'); al = dp.s('S159'); hsi = dp.s('S191'); spx = dp.s('S192')
pe3, dy3, pe8, dy8, peA, dyA = [dp.s(x) for x in ['S163', 'S164', 'S166', 'S167', 'S160', 'S161']]
y10 = dp.s('S131'); y1 = dp.s('S127')
print('=== 估值分位(2021起日频 TTM) ===')
for n, s in [('沪深300 PE', pe3), ('沪深300 股息率', dy3), ('中证800 PE', pe8), ('中证800 股息率', dy8), ('全指 PE', peA), ('全指 股息率', dyA)]:
    print(n, s.iloc[-1], '分位', pct(s), '中位', round(s.median(), 2), 'min', s.min(), s.idxmin().date(), 'max', s.max(), s.idxmax().date())
for n, p, d in [('沪深300', pe3, dy3), ('中证800', pe8, dy8), ('全指', peA, dyA)]:
    e = (100/p - y10).dropna(); g = (d-y10).dropna()
    print(n, '1/PE-10Y', round(e.iloc[-1], 2), '分位', pct(e), ' 股息率-10Y', round(g.iloc[-1], 2), '分位', pct(g), ' 上年末', round(e.loc[:'2025-12-31'].iloc[-1], 2), ' 6月末', round(e.loc[:'2026-06-30'].iloc[-1], 2), ' 2024-09-13', round(e.loc[:'2024-09-13'].iloc[-1], 2))
print('Wind月度PE:');
for sid, n in [('S173', '沪深300'), ('S171', '中证红利'), ('S175', '科创50'), ('S169', '中证800')]:
    s = dp.s(sid); print(n, s.iloc[-1], '分位', pct(s), '中位', round(s.median(), 1), '6月末', s.loc['2026-06-01'], '范围', s.min(), s.max())
dyR = dp.s('S172'); m10 = y10.groupby(y10.index.to_period('M')).last(); m10.index = m10.index.to_timestamp()
g = (dyR-m10).dropna(); print('红利股息率-10Y', round(g.iloc[-1], 2), '分位', pct(g), '范围', g.min().round(2), g.max().round(2), ' 红利-300股息率', round(dyR.iloc[-1]-dp.s('S174').iloc[-1], 2), '分位', pct((dyR-dp.s('S174')).dropna()))
print('\n=== 区间涨跌 ===')
def chg(s, a, b=None):
    x = s.loc[:a].iloc[-1]; y = s.iloc[-1] if b is None else s.loc[:b].iloc[-1]; return round((y/x-1)*100, 1)
for n, s in [('300全收益', tr), ('300', px), ('800', a8), ('红利', div), ('科创50', kc), ('创业板', cyb), ('全指', al), ('恒指', hsi), ('标普', spx)]:
    print(n, '较2025末', chg(s, '2025-12-31'), ' 较6-30', chg(s, '2026-06-30'), ' 较9-30', chg(s, '2026-09-30'), ' 较10-30', chg(s, '2026-10-30'), ' 较11-30', chg(s, '2026-11-30'), ' 近250日高点', s.iloc[-250:].idxmax().date(), round((s.iloc[-1]/s.iloc[-250:].max()-1)*100, 1))
cnh = dp.s('S205'); h2 = pd.concat([hsi, dp.s('S198')], axis=1, sort=True).ffill().dropna()

print('\n=== ERP 与随后12个月相对现金回报 (沪深300全收益, 月末) ===')
M = pd.DataFrame({'tr': tr.groupby(tr.index.to_period('M')).last(), 'px': px.groupby(px.index.to_period('M')).last(), 'pe': pe3.groupby(pe3.index.to_period('M')).last(), 'y10': y10.groupby(y10.index.to_period('M')).last(), 'y1': y1.groupby(y1.index.to_period('M')).last(),
                  'div': div.groupby(div.index.to_period('M')).last(), 'kc': kc.groupby(kc.index.to_period('M')).last(), 'hsi': hsi.groupby(hsi.index.to_period('M')).last(), 'a8': a8.groupby(a8.index.to_period('M')).last()})
M = M.iloc[:-1]
M['erp'] = 100/M.pe-M.y10
M['f12'] = (M.tr.shift(-12)/M.tr-1)*100-M.y1
x = M.dropna(subset=['erp', 'f12'])
print('2021-2025 样本', len(x), 'corr', x.erp.corr(x.f12).round(2))
print(x.groupby(pd.cut(x.erp, [0, 4.5, 5, 5.5, 6, 7, 9]), observed=True).f12.agg(['count', 'mean', 'min', 'max', lambda s: (s > 0).mean()]).round(2).to_string())
M2 = M.copy(); M2['dd'] = (M2.tr/M2.tr.rolling(12, min_periods=6).max()-1)*100
z = M2.dropna(subset=['dd', 'f12'])
print('2016-2025: 距12个月高点回撤分组 → 随后12个月超额')
print(z.groupby(pd.cut(z.dd, [-50, -20, -15, -10, -5, 0.1]), observed=True).f12.agg(['count', 'mean', 'median', 'min', 'max', lambda s: (s > 0).mean()]).round(2).to_string())
print('全样本12个月超额 mean/med/hit', z.f12.mean().round(1), z.f12.median().round(1), (z.f12 > 0).mean().round(2), 'std', z.f12.std().round(1))
print('当前回撤(月末口径 11-30)', M2.dd.iloc[-1].round(1), ' 日频', round((tr.iloc[-1]/tr.iloc[-250:].max()-1)*100, 1))

print('\n=== 红利 相对 沪深300 (均为价格指数) ===')
R = (M['div']/M['px']); D = pd.concat([div, px], axis=1, keys=['d', 'p'], sort=True).dropna(); r = D.d/D.p
print('相对强弱 6个月', round((r.iloc[-1]/r.loc[:'2026-06-15'].iloc[-1]-1)*100, 1), ' 12个月', round((r.iloc[-1]/r.loc[:'2025-12-15'].iloc[-1]-1)*100, 1), ' 自6-30', round((r.iloc[-1]/r.loc[:'2026-06-30'].iloc[-1]-1)*100, 1))
r6 = (r/r.shift(121)-1)*100; f12 = (r.shift(-243)/r-1)*100
q = pd.concat([r6.rename('r6'), f12.rename('f12')], axis=1).dropna()
print('当前6个月相对收益', r6.iloc[-1].round(1), '历史分位', pct(r6), ' max', r6.max().round(1), r6.idxmax().date())
print(q.groupby(pd.cut(q.r6, [-40, -10, -5, 0, 5, 10, 15, 40]), observed=True).f12.agg(['count', 'mean', 'median', 'min', 'max', lambda s: (s > 0).mean()]).round(2).to_string())
hi = q[q.r6 > 15]; print('6个月相对>15% 的区间:', sorted(set(hi.index.to_period('M').astype(str))))
print('相对比值分位(2016起)', pct(r), '均值', r.mean().round(3), '当前', r.iloc[-1].round(3), 'max', r.max().round(3), r.idxmax().date())
print('\n=== 科创50 相对 沪深300 ===')
D = pd.concat([kc, px], axis=1, keys=['d', 'p'], sort=True).dropna(); r = D.d/D.p; r6 = (r/r.shift(121)-1)*100; f12 = (r.shift(-243)/r-1)*100
print('6个月相对', r6.iloc[-1].round(1), '分位', pct(r6), ' 比值分位', pct(r), ' 当前', r.iloc[-1].round(3), '中位', r.median().round(3))
q = pd.concat([r6.rename('r6'), f12.rename('f12')], axis=1).dropna()
print(q.groupby(pd.cut(q.r6, [-40, -20, -10, 0, 10, 20, 80]), observed=True).f12.agg(['count', 'mean', 'median', 'min', 'max', lambda s: (s > 0).mean()]).round(2).to_string())
print('年化波动(近250日): 300 %.1f 科创 %.1f 红利 %.1f 恒指 %.1f 全样本300 %.1f' % tuple([s.pct_change().iloc[-250:].std()*np.sqrt(243)*100 for s in (px, kc, div, hsi)]+[px.pct_change().std()*np.sqrt(243)*100]))
