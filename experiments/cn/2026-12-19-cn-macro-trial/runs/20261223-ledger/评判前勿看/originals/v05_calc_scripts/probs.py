import sys; sys.path.insert(0, '/tmp/macrolab_calc')
import math
import numpy as np, pandas as pd, dp
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.max_columns', 60)
N = lambda z: 0.5*(1+math.erf(z/math.sqrt(2)))
print('=== 平减指数 ~ PPI, CPI (季度均值, 2024Q4起 PPI/CPI 数据) ===')
ppi = dp.s('S030'); cpi = dp.s('S029'); de = dp.s('S017')
q = lambda s: s.groupby(s.index.to_period('Q')).mean()
D = pd.concat([de.groupby(de.index.to_period('Q')).last().rename('de'), q(ppi).rename('ppi'), q(cpi).rename('cpi')], axis=1, sort=True).dropna()
print(D.round(2).to_string())
D = D.loc['2024Q4':]
X = np.column_stack([np.ones(len(D)), D.ppi, D.cpi]); b, *_ = np.linalg.lstsq(X, D.de.values, rcond=None); print('含CPI系数', b.round(3), 'n', len(D))
X1 = np.column_stack([np.ones(len(D)), D.ppi]); b1, *_ = np.linalg.lstsq(X1, D.de.values, rcond=None); e = D.de.values-X1@b1; print('仅PPI系数', b1.round(3), 'R2', round(1-(e@e)/((D.de-D.de.mean())**2).sum(), 2))
for p, c in [(5.4, .65), (3.0, .5), (1.0, .5), (0, .5), (-1.5, .4)]:
    print('PPI', p, 'CPI', c, '→平减', round(float(b@[1, p, c]), 2), '| 仅PPI', round(float(b1@[1, p]), 2))
print('\n=== 历史波动给出的基准概率 ===')
def dist(s, h, kind='diff'):
    x = (s.shift(-h)-s) if kind == 'diff' else np.log(s.shift(-h)/s)*100
    return x.dropna()
y10 = dp.s('S131')
for st in ('2016', '2021', '2024'):
    d = dist(y10.loc[st:], 123)*100; print('10Y 半年变动bp', st, 'mean', d.mean().round(1), 'std', d.std().round(1), ' P(变动<=+4.9bp) 经验', (d <= 4.9).mean().round(2), ' 零漂移正态', round(N(4.9/d.std()), 2))
aa = (dp.s('S141')-dp.s('S142')).dropna(); d = dist(aa, 125); print('AA-AAA 半年变动 std', d.std().round(1), ' P(>0)', (d > 0).mean().round(2), ' 1年 std', dist(aa, 240).std().round(1), 'P(<+15.5) 1年', (dist(aa, 240) < 15.5).mean().round(2))
for a, b_ in [('2021-12', '2023-06'), ('2023-07', '2024-07'), ('2024-08', '2026-10')]:
    print('  AA-AAA 均值', a, b_, aa.loc[a:b_].mean().round(1))
cny = dp.s('S198'); r = dist(cny.loc['2016':], 250, 'log'); print('USDCNY 12个月 log变动 mean', r.mean().round(2), 'std', r.std().round(2), ' P(>-2.75%)', (r > -2.75).mean().round(2), ' 正态零漂移', round(N(2.75/r.std()), 2))
vol = np.log(dp.s('S194')).diff().iloc[-250:].std()*np.sqrt(245)*100; print('在岸近一年年化波动', round(vol, 2))
tr = dp.s('S149'); x = dist(tr, 243, 'log'); print('300TR 12个月 >1.4% 频率', (x > 1.4).mean().round(2), 'mean', x.mean().round(1), 'std', x.std().round(1))
A = dp.s('S142').dropna(); d = dist(A, 240); print('中证AAA 1年变动 P(<+26.6)', (d < 26.6).mean().round(2), ' 中债AAA 2016起', (dist(dp.s('S135'), 250) < 26.6).mean().round(2))
gap8 = dp.s('S155')/dp.s('S151'); d = dist(gap8, 243, 'log'); print('红利/300 12个月 P(>-1.5)', (d > -1.5).mean().round(2))
mom = dp.s('S039'); print('PPI 环比 2025-01起 std', mom.std().round(2))
rng = np.random.default_rng(0)
# PPI 2027-04 同比: 12月起点环比均值 -0.5,1月-0.3,其后 -0.1, 标准差0.45, AR(1)=0.5
sim = []
base = [1.0, 1.7]  # 2026-03, 2026-04 环比(仅作说明)
hist = mom.copy()
for _ in range(20000):
    e = 0; m = []
    for mu in (-.5, -.3, -.15, -.05, 0, 0, 0):
        e = .5*e+rng.normal(0, .4); m.append(mu+e)
    ix = np.array(list(hist.loc['2026-05-01':'2026-11-01'].values)+m[:5])
    y4 = (np.prod(1+ix/100)-1)*100
    ix2 = np.array(list(hist.loc['2026-07-01':'2026-11-01'].values)+m[:7]); y6 = (np.prod(1+ix2/100)-1)*100
    ix3 = np.array(list(hist.loc['2026-06-01':'2026-11-01'].values)+m[:6]); y5 = (np.prod(1+ix3/100)-1)*100
    sim.append((y4, y5, y6))
s = pd.DataFrame(sim, columns=['4月', '5月', '6月']); print('PPI 模拟', s.describe().round(2).loc[['mean', 'std', '5%' if '5%' in s.describe().index else 'min']].to_string(), '\nP(4月<=1.5)', (s['4月'] <= 1.5).mean().round(2), 'P(4-6月至少一个月<=0)', ((s <= 0).any(axis=1)).mean().round(2))
