import sys; sys.path.insert(0, '/tmp/macrolab_calc')
import numpy as np, pandas as pd, dp
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.max_columns', 60)
Y = dp.panel(['S125', 'S126', 'S127', 'S136', 'S128', 'S129', 'S130', 'S131', 'S132'], [.25, .5, 1, 2, 3, 5, 7, 10, 30])
Y = Y.dropna(subset=[1, 3, 5, 7, 10, 30])
c = Y.iloc[-1]; print('曲线', Y.index[-1].date(), c.to_dict())
ten = np.array([.25, .5, 1, 2, 3, 5, 7, 10, 30.])
def interp(curve, t): return float(np.interp(t, ten, curve.values.astype(float)))
def price(cpn, y, n, freq=1):
    y = y/100; k = np.arange(1, int(round(n*freq))+1)
    return (cpn/freq/(1+y/freq)**k).sum()+100/(1+y/freq)**(n*freq)
def hpr(t, new_y):
    """买入 t 年平价债, 持有1年, 期末剩余 t-1 年, 收益率 new_y (%)"""
    cp = interp(c, t); return cp + price(cp, new_y, t-1) - 100
y1 = interp(c, 1)
print('1Y持有收益', y1)
for t in (3, 5, 7, 10, 30):
    base = hpr(t, interp(c, t-1))
    # 盈亏平衡: 期末 t-1 年收益率, 使持有收益 = 1Y 国债 1.08% ; = 存单 1.3925%
    def solve(target):
        lo, hi = -2, 8
        for _ in range(80):
            mid = (lo+hi)/2
            if hpr(t, mid) > target: lo = mid
            else: hi = mid
        return (lo+hi)/2
    b1, b2 = solve(y1), solve(1.3925)
    print(f'{t}Y: 现收益率 {interp(c,t):.3f} 曲线不变持有1年 {base:.2f}% | 期末{t-1}Y 盈亏平衡 vs1Y {b1:.3f} (较今{t-1}Y +{(b1-interp(c,t-1))*100:.1f}bp, 较今{t}Y {(b1-interp(c,t))*100:+.1f}bp) vs存单 {b2:.3f} ({(b2-interp(c,t-1))*100:+.1f}bp)')
print('\n--- 情景: 期末曲线平移 ---')
for sh in (-40, -30, -20, -10, 0, 10, 20, 30, 40, 50):
    print(sh, {t: round(hpr(t, interp(c, t-1)+sh/100), 2) for t in (3, 5, 10, 30)})
print('\n--- 历史分位(2016起) ---')
H = pd.DataFrame({'10-1': Y[10]-Y[1], '30-10': Y[30]-Y[10], '10Y': Y[10], '30Y': Y[30], '1Y': Y[1], '3-1': Y[3]-Y[1]})
for k in H: print(k, round(H[k].iloc[-1]*100, 1), '分位', round((H[k] <= H[k].iloc[-1]).mean()*100, 1), '近3年分位', round((H[k].loc['2023-12-15':] <= H[k].iloc[-1]).mean()*100, 1), '均值', round(H[k].mean()*100, 1), 'min', round(H[k].min()*100, 1), H[k].idxmin().date())
omo = dp.s('S117'); on = dp.s('S119'); d7 = dp.s('S118'); d1 = dp.s('S120'); ncd = dp.s('S116')
z = pd.concat([Y[1].rename('1Y'), Y[10].rename('10Y'), omo.rename('omo7')], axis=1, sort=True).dropna()
z['1Y-omo7'] = (z['1Y']-z.omo7)*100; z['10Y-omo7'] = (z['10Y']-z.omo7)*100
print('10Y-7天逆回购: 历史(2024-01~2026-10)', z['10Y-omo7'].describe().round(1).to_dict(), ' 1Y-7天', z['1Y-omo7'].describe().round(1).to_dict())
print('现在: 1Y-隔夜1.25 =', round((c[1]-1.25)*100, 1), ' 10Y-隔夜1.25 =', round((c[10]-1.25)*100, 1), '若以1.40为7天口径: 1Y', round((c[1]-1.40)*100, 1), '10Y', round((c[10]-1.40)*100, 1))
# 上次降息(2025-05)前后
print(z.loc['2025-04-15':'2025-06-15', ['1Y', '10Y', 'omo7']].iloc[::6].to_string())
print('DR001 近20日均', d1.iloc[-20:].mean().round(3), ' DR007', d7.iloc[-20:].mean().round(3), 'NCD', ncd.iloc[-1])
f = d1.copy(); print('DR001 年度均值', f.groupby(f.index.year).mean().round(3).to_dict())

print('\n=== 信用利差 ===')
A = dp.s('S135'); aaa = dp.s('S142'); aap = dp.s('S143'); aa = dp.s('S141')
for nm, s in [('中债AAA 2016起', A), ('中证AAA 2021-12起', aaa), ('中证AA+ 2024起', aap), ('中证AA 2021-12起', aa), ('AA-AAA', aa-aaa)]:
    s = s.dropna(); v = s.iloc[-1]
    print(f'{nm}: {v:.1f}bp 分位 {(s<=v).mean()*100:.0f}% 中位 {s.median():.1f} 均值 {s.mean():.1f} max {s.max():.1f}({s.idxmax().date()}) min {s.min():.1f}({s.idxmin().date()})')
gap = (aa-aaa).dropna()
print('AA-AAA 10月底', gap.loc['2026-10-30'], ' 11-30', gap.loc['2026-11-30'], ' 12-15', gap.iloc[-1])
for s, n in [(aaa, 'AAA'), (aap, 'AA+'), (aa, 'AA')]:
    print(n, '10-30→12-15', s.loc['2026-10-30'], '→', s.iloc[-1], '变动', round(s.iloc[-1]-s.loc['2026-10-30'], 1))
# 利差变动 = 信用收益率变动 - 国债收益率变动
cy = {'AAA': dp.s('S140'), 'AA+': dp.s('S124'), 'AA': dp.s('S139')}; g3 = dp.s('S138')
for a, b in [('2026-10-30', '2026-11-30'), ('2026-11-30', '2026-12-15')]:
    print(a, b, '国债3Y', round((g3.loc[b]-g3.loc[a])*100, 1), {k: round((v.loc[b]-v.loc[a])*100, 1) for k, v in cy.items()})
# 事件研究: 利差30个交易日走阔 >=20bp 的首日, 之后 60/125/250 日
def event(s, w=30, th=20, cool=120):
    ch = s-s.shift(w); ev = []; last = None
    for d in ch.index[ch >= th]:
        if last is None or (s.index.get_loc(d)-last) > cool:
            ev.append(d)
        last = s.index.get_loc(d) if last is None or (s.index.get_loc(d)-last) > cool else last
    r = []
    for d in ev:
        i = s.index.get_loc(d); x = {'日': d.date(), '利差': round(s.iloc[i], 1), '30日变动': round(ch.loc[d], 1)}
        for h in (20, 60, 125, 250):
            x[f'+{h}'] = round(s.iloc[i+h]-s.iloc[i], 1) if i+h < len(s) else None
        fut = s.iloc[i:i+250]; x['250日内峰值再走阔'] = round(fut.max()-s.iloc[i], 1)
        r.append(x)
    return pd.DataFrame(r)
print('AAA(中债)事件'); print(event(A).to_string())
print('AA(中证)事件'); print(event(aa).to_string())
print('AA-AAA 事件(>=10bp)'); print(event(gap, th=10).to_string())
print('AAA 事件(中证)'); print(event(aaa).to_string())
# 盈亏平衡(3年买入持1年, 剩余2年)
for nm, y, ref in [('AAA vs 国债', cy['AAA'].iloc[-1], g3.iloc[-1]), ('AA+ vs AAA', cy['AA+'].iloc[-1], cy['AAA'].iloc[-1]), ('AA vs AAA', cy['AA'].iloc[-1], cy['AAA'].iloc[-1]), ('AA vs 国债', cy['AA'].iloc[-1], g3.iloc[-1])]:
    dur = price(y, y, 2)*0+ (1/(1+y/100) *y + 2*(100+y)/(1+y/100)**2)/100/(1+y/100)
    print(nm, '利差', round((y-ref)*100, 1), '期末2年修正久期', round(dur, 2), '可承受再走阔bp(不计骑乘)', round((y-ref)*100/dur, 1))
