import sys; sys.path.insert(0, '/tmp/macrolab_calc')
import numpy as np, pandas as pd, dp
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.max_columns', 60)

print('=== 1. 固定资产投资: 由统计局环比(季调)连乘 ===')
# 统计局 2026-12-15 投资发布稿附环比
mm = {'2025-11': -0.26, '2025-12': -2.80, '2026-01': 0.75, '2026-02': 0.05, '2026-03': -1.27, '2026-04': -2.73, '2026-05': -1.25,
      '2026-06': -0.50, '2026-07': -1.71, '2026-08': -1.10, '2026-09': 0.04, '2026-10': -3.22, '2026-11': -0.57}
s = pd.Series(mm); s.index = pd.PeriodIndex(s.index, freq='M')
lvl = (1+s/100).cumprod()
lvl = lvl/lvl.loc['2025-11']
print('2026-11 / 2025-11 隐含同比 %:', (lvl.iloc[-1]-1)*100)
print('近3个月(9-11)累计环比 %:', ((1+s.iloc[-3:]/100).prod()-1)*100, ' 近6个月:', ((1+s.iloc[-6:]/100).prod()-1)*100)
L = lvl.copy()
for flat in (0.0, 0.5, 1.0, 1.5, -0.5):
    x = L.copy(); cur = x.iloc[-1]
    for p in pd.period_range('2026-12', '2027-12', freq='M'):
        cur = cur*(1+flat/100); x.loc[p] = cur
    # 季节权重: 月度投资占比约(1-2月合并,近似使用均匀权重作敏感性) 另用粗略季节权重
    w = pd.Series({1: .055, 2: .055, 3: .085, 4: .075, 5: .083, 6: .108, 7: .077, 8: .076, 9: .092, 10: .078, 11: .08, 12: .136})
    def cum(y, m):
        return sum(x.loc[pd.Period(f'{y}-{k:02d}')]*w[k] for k in range(1, m+1))
    print('环比', flat, ' 2027年1-6月累计同比 %.1f  1-11月 %.1f 全年 %.1f' % ((cum(2027, 6)/cum(2026, 6)-1)*100, (cum(2027, 11)/cum(2026, 11)-1)*100, (cum(2027, 12)/cum(2026, 12)-1)*100))

print('\n=== 2. 外贸 (人民币, 统计局 12-15 / 海关) ===')
ex, im, exg, img = 288754, 209254, .181, .246
ex0, im0 = ex/(1+exg), im/(1+img)
print('1-11月 出口增量', ex-ex0, '进口增量', im-im0, '进口增量/出口增量', (im-im0)/(ex-ex0), '顺差', ex-im, '去年', ex0-im0, 'yoy', (ex-im)/(ex0-im0)-1)
e, i, eg, ig = 28908, 20998, .234, .343
e0, i0 = e/(1+eg), i/(1+ig)
print('11月 出口增量', e-e0, '进口增量', i-i0, '比', (i-i0)/(e-e0), '顺差', e-i, '去年', e0-i0, 'yoy', (e-i)/(e0-i0)-1)
print('出口 剔除IC与计算机:')
ic, icg, adp, adpg = 26116, 1.026, 20403, .554
ic0, adp0 = ic/(1+icg), adp/(1+adpg)
rest, rest0 = ex-ic-adp, ex0-ic0-adp0
print(' IC增量', ic-ic0, 'ADP增量', adp-adp0, '合计占出口增量', (ic-ic0+adp-adp0)/(ex-ex0), '其余出口同比', rest/rest0-1, '两类占出口', (ic+adp)/ex)

print('\n=== 3. 社零 ex 汽车 ===')
tot, totg, xa, xag = 460560, .010, 424553, .028
a, a0 = tot-xa, tot/(1+totg)-xa/(1+xag)
print('1-11月 汽车', a, '去年', a0, 'yoy', a/a0-1, '对社零拖累pp', (a-a0)/(tot/(1+totg))*100)
tot, totg, xa, xag = 44096, .005, 40625, .028
a, a0 = tot-xa, tot/(1+totg)-xa/(1+xag)
print('11月 汽车', a, '去年', a0, 'yoy', a/a0-1, '拖累pp', (a-a0)/(tot/(1+totg))*100)

print('\n=== 4. 工业利润拆分 1-10月 (统计局 11-27) ===')
T, T0 = 67373.6, 58090.7
sec = {'计算机通信电子': (11253.0, 1.009), '有色冶炼': (4859.5, .717), '有色采选': (1692.1, .602), '煤炭': (4171.4, .614), '油气开采': (3422.8, .228), '化工': (4414.1, .503),
       '汽车': (2866.7, -.26), '非金属矿物': (595.2, -.467), '电气机械': (4543.7, -.08), '电力热力': (5170.0, -.184), '黑色冶炼': (846.1, -.142)}
inc = {k: v[0]-v[0]/(1+v[1]) for k, v in sec.items()}
print('总增量', T-T0, {k: round(x) for k, x in inc.items()})
six = ['计算机通信电子', '有色冶炼', '有色采选', '煤炭', '油气开采', '化工']
s6 = sum(sec[k][0] for k in six); i6 = sum(inc[k] for k in six)
print('六行业 利润', s6, '增量', i6, '占总增量', i6/(T-T0), '其余行业同比', (T-s6)/(T0-(s6-i6))-1, '其余占比', (T-s6)/T)
print('电子占总增量', inc['计算机通信电子']/(T-T0))
el_up = ['计算机通信电子']
rest = T-s6; rest0 = T0-(s6-i6)
print('其余利润', rest, rest0)
P = dp.panel(['S014', 'S013'], ['cur', 'prev']).loc['2026-02':]
m = P.diff(); m.iloc[0] = P.iloc[0]
print(((m.cur/m.prev-1)*100).round(1).to_string())
print('产成品存货/营收: 7.54万亿 / (118.41万亿/10) 月 =', 7.54/(118.41448/10), '存货同比12.0 vs 营收6.7')

print('\n=== 5. PMI ===')
pm = dp.panel(['S025', 'S035', 'S033', 'S026', 'S031', 'S038', 'S034', 'S032'], ['PMI', '生产', '新订单', '新出口', '库存', '新订单-库存', '服务', '建筑'])
pm['生产-新订单'] = pm['生产']-pm['新订单']; pm['新出口-新订单'] = pm['新出口']-pm['新订单']
print(pm.iloc[-8:].round(1).to_string())
last = pm.iloc[-1]
print('71个月分位(<=):'); print(((pm <= last).mean()*100).round(0).to_string())
print('PMI连续: 2026年<50的月份数', (pm.PMI.loc['2026'] < 50).sum(), '/', len(pm.PMI.loc['2026']))
print('建筑业 2026 均值', pm['建筑'].loc['2026'].mean(), '2025', pm['建筑'].loc['2025'].mean(), '2024', pm['建筑'].loc['2024'].mean())

print('\n=== 6. 70城二手房 ===')
h = dp.housing()
mo = h[h.series_id == 'S050'].pivot(index='期标', columns='城市', values='数值'); yo = h[h.series_id == 'S051'].pivot(index='期标', columns='城市', values='数值')
t1 = ['北京', '上海', '广州', '深圳']
print('一线环比'); print(mo[t1].iloc[-12:].to_string())
print('一线同比'); print(yo[t1].iloc[-4:].to_string())
cum = (1+mo/100).cumprod()
peak = cum.cummax()
dd = (cum.iloc[-1]/cum.max()-1)*100
print('自2021年高点累计跌幅 中位数 %.1f 一线 %s' % (dd.median(), dd[t1].round(1).to_dict()))
print('近3个月环比中位数累计年化', ((1+mo.iloc[-3:].median(axis=1)/100).prod()**4-1)*100, ' 去年同期', ((1+mo.loc['2025-09':'2025-11'].median(axis=1)/100).prod()**4-1)*100)
print('环比均值近月', mo.mean(axis=1).iloc[-12:].round(2).to_dict())

print('\n=== 7. 实际借款利率 ===')
corp, mort = 2.96, 3.1
for nm, r, p in [('企业-PPI(11月)', corp, 5.3), ('企业-PPI(2027-05, 环比0)', corp, 0.99), ('企业-核心CPI', corp, 0.8), ('房贷-CPI', mort, 0.6), ('房贷-二手房价同比中位数', mort, -4.1)]:
    print(nm, round(r-p, 2))
print('GDP平减 近4季', dp.s('S017').iloc[-4:].round(2).to_dict())
g = dp.s('S009'); print('名义GDP季度同比', (g.pct_change(4)*100).iloc[-6:].round(2).to_dict())
