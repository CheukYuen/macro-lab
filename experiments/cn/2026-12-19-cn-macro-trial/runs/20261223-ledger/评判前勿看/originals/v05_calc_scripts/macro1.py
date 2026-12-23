import sys; sys.path.insert(0, '/tmp/macrolab_calc')
import numpy as np, pandas as pd, dp
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.max_columns', 60)

print('=== 1. PPI 翘尾 ===')
mom = dp.s('S039'); yoy = dp.s('S030')
idx = (1 + mom/100).cumprod()
base = idx / idx.iloc[0]
# 校验: 由环比连乘得到的同比 vs 官方同比
chk = (idx/idx.shift(12)-1)*100
print(pd.concat([chk.rename('chain'), yoy.rename('official')], axis=1, sort=True).loc['2026-01':].round(2).T.to_string())
fut = pd.date_range('2026-12-01', '2027-12-01', freq='MS')
def path(m):
    ext = mom.copy()
    for i, d in enumerate(fut):
        ext.loc[d] = m[i] if hasattr(m, '__len__') else m
    ix = (1+ext/100).cumprod()
    y = (ix/ix.shift(12)-1)*100
    # 用11月官方同比与连乘同比之差做水平校正
    adj = yoy.iloc[-1] - y.loc['2026-11-01']
    return (y+adj*0).loc['2026-11-01':]
tab = pd.DataFrame({'0': path(0.0), '-0.1': path(-0.1), '-0.2': path(-0.2), '-0.3': path(-0.3), '+0.1': path(0.1), '+0.2': path(0.2),
                    'front': path([-0.5, -0.4, -0.3, -0.2, -0.1, 0, 0, 0, 0, 0, 0, 0, 0])})
print(tab.round(2).to_string())

print('\n=== 2. 广义财政 (一般公共预算+政府性基金) ===')
gr, ge, fr, fe, land = [dp.s(x) for x in ['S067', 'S069', 'S070', 'S072', 'S074']]
f = pd.DataFrame({'gr': gr, 'gx': ge, 'fr': fr, 'fx': fe, 'land': land})
f['rev'] = f['gr']+f['fr']; f['exp'] = f['gx']+f['fx']; f['def'] = f['exp']-f['rev']
for y in (2025, 2026):
    pass
o = []
for m in range(2, 13):
    r = {'m': m}
    for y in (2024, 2025, 2026):
        d = pd.Timestamp(y, m, 1)
        if d in f.index:
            for c in ['rev', 'exp', 'def', 'gx', 'fx', 'gr', 'fr', 'land']:
                r[f'{c}{y%100}'] = f.loc[d, c]
    o.append(r)
o = pd.DataFrame(o).set_index('m')
out = pd.DataFrame({'rev_yoy26': (o.rev26/o.rev25-1)*100, 'exp_yoy26': (o.exp26/o.exp25-1)*100, 'exp_yoy25': (o.exp25/o.exp24-1)*100,
                    'def24': o.def24, 'def25': o.def25, 'def26': o.def26, 'def_chg': o.def26-o.def25})
print(out.round(1).to_string())
# 单月支出同比
def single(c, y):
    s = o[f'{c}{y%100}']
    x = s.diff(); x.loc[2] = s.loc[2]
    return x
sm = pd.DataFrame({'exp_m_yoy26': (single('exp', 2026)/single('exp', 2025)-1)*100, 'ge_m_yoy26': (single('gx', 2026)/single('gx', 2025)-1)*100,
                   'fe_m_yoy26': (single('fx', 2026)/single('fx', 2025)-1)*100, 'land_m_yoy26': (single('land', 2026)/single('land', 2025)-1)*100,
                   'gr_m_yoy26': (single('gr', 2026)/single('gr', 2025)-1)*100,
                   'exp_m_yoy25': (single('exp', 2025)/single('exp', 2024)-1)*100})
print(sm.round(1).to_string())
gdp = dp.s('S009')
g26 = gdp.loc['2026-01':'2026-09'].sum(); g25 = gdp.loc['2025-01':'2025-09'].sum()
print('GDP 前三季度', g26, g25, 'yoy', g26/g25-1)
print('广义赤字收窄/前三季GDP*(10/9)', (o.def26[10]-o.def25[10])/(g26*10/9)*100)
bud = 300100
need = bud - o.gx26[10]; base_nd = o.gx25[12]-o.gx25[10]
print('若完成预算支出 11-12月需', need, '去年同期', base_nd, 'yoy', need/base_nd-1)
print('1-10月支出/预算', o.gx26[10]/bud, ' 去年 1-10/全年实际', o.gx25[10]/o.gx25[12])
print('专项债进度 26:', 38911/44000, '25:', dp.s('S062').loc['2025-10-01']/44000)

print('\n=== 3. 社融 ===')
names = {'S096': '社融', 'S097': '人民币贷款', 'S102': '企业债', 'S103': '政府债', 'S104': '股票', 'S099': '委托', 'S100': '信托', 'S101': '票据', 'S106': '核销', 'S098': '外币'}
t = dp.panel(list(names), list(names.values()))
r12 = t.rolling(12).sum()
r12['除政府债'] = r12['社融']-r12['政府债']
gdp4 = gdp.rolling(4).sum()
g4m = gdp4.reindex(pd.date_range(gdp4.index[0], '2026-12-01', freq='MS')).ffill()
for d in ['2023-11-01', '2024-11-01', '2025-06-01', '2025-11-01', '2026-03-01', '2026-06-01', '2026-09-01', '2026-11-01']:
    x = r12.loc[d]
    print(d[:7], x[['社融', '政府债', '人民币贷款', '企业债', '除政府债']].round(0).to_dict(), '除政府债/GDP%', round(x['除政府债']/g4m.loc[d]*100, 2), '社融/GDP%', round(x['社融']/g4m.loc[d]*100, 2))
ytd = t.loc['2026-01':'2026-11'].sum(); ytd25 = t.loc['2025-01':'2025-11'].sum()
print((pd.DataFrame({'26': ytd, '25': ytd25, 'chg': ytd-ytd25})).round(0).to_string())
print('11月企业债: ', t['企业债'].loc['2020-01':][t['企业债'].index.month == 11].to_dict())
print('企业债单月为负的月份:', t['企业债'][t['企业债'] < 0].to_dict())
print('存量同比(除政府债) 估算:', (470.67-107.71)/(470.67/1.07-107.71/1.143)-1)

print('\n=== 4. 居民/企业中长贷 12个月变化 ===')
h = dp.s('S107'); c = dp.s('S108'); b = dp.s('S109')
z = pd.DataFrame({'hh12': h.diff(12), 'corp12': c.diff(12), 'bill12': b.diff(12), 'hh_yoy': h.pct_change(12)*100, 'corp_yoy': c.pct_change(12)*100})
print(z.loc['2025-06':].round(1).to_string())
print('居民中长贷12个月变化首次转负:', z.hh12[z.hh12 < 0].index[:3].tolist())
w = dp.panel(['S110', 'S111', 'S112'], ['hhml', 'corpml', 'bill'])
print('Wind 1-11月累计', w.loc['2026-01':'2026-11'].sum().to_dict(), '去年', w.loc['2025-01':'2025-11'].sum().to_dict())
