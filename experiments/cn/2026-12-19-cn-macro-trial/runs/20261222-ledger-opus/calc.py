# -*- coding: utf-8 -*-
"""重算 report.md 中的全部衍生数字，输出 numbers.csv。只读 out/data，不联网。用法：python3 calc.py"""
import os, csv
import numpy as np, pandas as pd
np.seterr(all='ignore')
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'data')
rd = lambda f, **k: pd.read_csv(os.path.join(D, f), **k)
OUT = []
def add(desc, val, unit, src, formula='直接读取', nd=2):
    v = val if isinstance(val, str) else round(float(val), nd)
    OUT.append([f'N{len(OUT)+1:03d}', desc, v, unit, src, formula]); return val

# ---------- 读数 ----------
ix = rd('追补-gap.指数.csv', parse_dates=['日期'])
ix['eps'] = ix['收盘'] / ix['PE_TTM']
P = ix.pivot(index='日期', columns='代码', values='收盘')
PE = ix.pivot(index='日期', columns='代码', values='PE_TTM')
EPS = ix.pivot(index='日期', columns='代码', values='eps')
DY = ix.pivot(index='日期', columns='代码', values='股息率TTM%')
H = '000300.SH'
z = rd('补充-market.中证.csv', dtype={'日期': str}); z['d'] = pd.to_datetime(z['日期'])
Q = z.pivot_table(index='d', columns='指数简称', values='收盘')
hs = Q['沪深300'].dropna()
rq = hs.groupby(hs.index.to_period('Q')).last().pct_change() * 100   # 季度涨跌；2026Q4 截至 12-15
gb = rd('补充-market.中债.csv', parse_dates=['日期']).set_index('日期')
pan = rd('panel_macro.csv')
def row(r, p): return float(pan[(pan.row == r) & (pan.period == p)].value.iloc[0])
nbs = rd('补充-nbs.原始序列.csv')
def ser(k):
    g = nbs[nbs['指标'] == k]; return pd.Series(g['数值'].values, index=pd.PeriodIndex(g['所属期'], freq='M'))
cu, ba = ser('利润总额累计值 (亿元)'), ser('利润总额上年同期累计值 (亿元)')
def qd(s, p):
    m = p.asfreq('M', 'end'); return s[m] if p.quarter == 1 else s[m] - s[(p - 1).asfreq('M', 'end')]


rr = lambda f: (np.exp(f / 100) - 1) * 100          # 对数百分点 → 普通百分比
z['pe'] = pd.to_numeric(z['peg原字段'], errors='coerce'); CP = z.pivot_table(index='d', columns='指数简称', values='pe')
SRC = '168;补充-market.中证.csv'; G = gb['10Y%']; T0, T1 = '2026-06-30', '2026-12-15'; T9 = '2026-09-30'
WIN = {'年报+一季报': ('03-20', '05-08'), '中报': ('08-10', '09-06'), '三季报': ('10-14', '11-06')}
def rebal(ix):
    """6、12 月第二个周五之后的首个交易日 = 成分股定期调整生效日（推断）"""
    o = []
    for y in range(2016, 2027):
        for m_ in (6, 12):
            k = ix[ix > pd.date_range(f'{y}-{m_}-01', f'{y}-{m_}-28', freq='W-FRI')[1]]
            if len(k): o.append(k[0])
    return pd.Series(ix.isin(o), index=ix)
def inwin(ix): return pd.Series([any(pd.Timestamp(f'{x.year}-{a}') <= x <= pd.Timestamp(f'{x.year}-{b}') for a, b in WIN.values()) for x in ix], index=ix)
FAC = (np.log(Q).diff() * 100)[['中证800', '中证红利', '科创50']]

# ---------- 1 三种剔除错配的方法 ----------
# 设指数点位 P、市盈率篮子总市值 M、总利润 E、总分红 D。隐含盈利变化 e=ΔlnP-ΔlnM+ΔlnE；隐含分红变化 d=ΔlnP-ΔlnM+ΔlnD。
# 二者共有的 ΔlnP-ΔlnM 就是错配 m。没有新财报、新分红的日子 e=d=m，可以直接观察到。
def choice(code):
    p = np.log(P[code]).diff() * 100; e = np.log(EPS[code]).diff() * 100; d = np.log(P[code] * DY[code]).diff() * 100
    X = FAC.reindex(p.index).copy(); X['p'] = p; rb = rebal(p.index); w = inwin(p.index)
    same = ((e - d).abs() <= .02) & (e.abs() < 4) & X.notna().all(axis=1); mh = pd.Series(np.nan, index=p.index); mc = mh.copy(); sB, sC = {}, {}
    for y in range(2021, 2027):
        yy = np.asarray(p.index.year == y); full = np.column_stack([np.ones(yy.sum()), X[yy].fillna(0)])
        t = same & yy; A = np.column_stack([np.ones(t.sum()), X[t]]); b = np.linalg.lstsq(A, e[t], rcond=None)[0]; mh[yy] = full @ b; sB[y] = (e[t] - A @ b).std()
        t = yy & ~w & ~rb & e.notna() & (e.abs() < 3) & X.notna().all(axis=1); A = np.column_stack([np.ones(t.sum()), X[t]]); b = np.linalg.lstsq(A, e[t], rcond=None)[0]; b[0] = 0; mc[yy] = full @ b; sC[y] = (e[t] - A @ b).std()
    m = e.where(same, mh)                       # 方法二：无事件日直接读出，有事件日用当年无事件日的回归估计
    return dict(p=p, e=e, A=(e - d).where(~rb, 0), B=(e - m).where(~rb, 0), C=(e - mc).where(~rb, 0), m=m, same=same, rb=rb, w=w, sB=sB, sC=sC)
def csi(name):
    p = (np.log(Q[name].dropna()).diff() * 100); e = (np.log(Q[name] / CP[name]).diff() * 100).reindex(p.index); X = FAC.reindex(p.index).copy(); X['p'] = p
    if name in X.columns: X = X.drop(columns=name)
    rb, w = rebal(p.index), inwin(p.index); mc = pd.Series(np.nan, index=p.index); s = {}
    for y in range(2016, 2027):
        yy = np.asarray(p.index.year == y); cols = [c for c in X if X.loc[yy, c].notna().mean() > .9]
        t = yy & ~w & ~rb & e.notna() & (e.abs() < 3) & X[cols].notna().all(axis=1); A = np.column_stack([np.ones(t.sum()), X.loc[t, cols]]); b = np.linalg.lstsq(A, e[t], rcond=None)[0]; b[0] = 0
        mc[yy] = np.column_stack([np.ones(yy.sum()), X.loc[yy, cols].fillna(0)]) @ b; s[y] = (e[t] - A @ b).std()
    return dict(p=p, e=e, C=(e - mc).where(~rb, 0), m=mc, rb=rb, w=w, s=s)
K = {'沪深300': choice(H), '中证800': choice('000906.SH'), '中证全指': choice('000985.CSI')}; Z = csi('沪深300'); ZR = csi('中证红利')
c3 = K['沪深300']
def S(s, a, b): return s[(s.index > a) & (s.index <= b)].sum()
same = c3['same']; add('沪深300 2026年隐含盈利与隐含分红日变化相同（差≤0.02个百分点）的日数', same['2026':].sum(), '日', '169,188,189', '计数', 0); add('2026年样本日数', c3['e']['2026':].notna().sum(), '日', '同上', '计数', 0)
for y in range(2021, 2027):
    t = ~c3['w'] & ~c3['rb'] & (c3['e'].index.year == y) & (c3['e'].abs() < 4) & c3['e'].notna(); add(f'非财报日隐含盈利对股价的斜率 {y}', np.polyfit(c3['p'][t], c3['e'][t], 1)[0], '', '169,188', '日变化一元回归'); 
    if y == 2026: add('  2026年相关系数', c3['p'][t].corr(c3['e'][t]), '', '同上', '皮尔逊')
t = '2026-11-27'; add(f'{t} 沪深300涨跌', rr(c3['p'][t]), '%', '169', '日涨跌', 1); add(f'{t} 市盈率变化', rr(c3['p'][t] - c3['e'][t]), '%', '188', '日变化', 1); add(f'{t} 隐含盈利变化', rr(c3['e'][t]), '%', '169,188', '日变化', 1)
SEG = [('2025-12-15', T1, '近一年'), (T0, T1, '6-30→12-15'), ('2026-08-31', T1, '8-31→12-15'), (T9, T1, '9-30→12-15'), ('2026-10-28', T1, '10-28→12-15'), (T0, T9, '6-30→9-30'), (T9, '2026-10-28', '9-30→10-28')]
RES = {}
for a, b, nm in SEG:
    pr = S(c3['p'], a, b); v = {'分红参照': S(c3['A'], a, b), '逐日归因': S(c3['B'], a, b), '回归剔除': S(c3['C'], a, b), '中证回归': S(Z['C'], a, b)}; RES[nm] = (pr, v)
    add(f'{nm} 沪深300价格', rr(pr), '%', '169', '相除', 1); add(f'{nm} Choice市盈率', rr(pr - S(c3['e'], a, b)), '%', '188', '相除', 1); add(f'{nm} 中证市盈率', rr(S(Z['p'], a, b) - S(Z['e'], a, b)), '%', SRC, '相除', 1)
    for k, x in v.items(): add(f'{nm} 修正盈利 {k}', rr(x), '%', '169,188,189' if k != '中证回归' else SRC, '见calc.py方法说明；不含成分调整日', 1)
    lo, hi = min(v.values()), max(v.values()); add(f'{nm} 修正估值 跌幅较大端', rr(pr - hi), '%', '同上', '价格/修正盈利', 1); add(f'{nm} 修正估值 跌幅较小端', rr(pr - lo), '%', '同上', '价格/修正盈利', 1); add(f'{nm} 估值承担跌幅比例 低端', (pr - lo) / pr * 100, '%', '同上', '对数口径', 0); add(f'{nm} 估值承担跌幅比例 高端', (pr - hi) / pr * 100, '%', '同上', '对数口径', 0)
    n_ = lambda s, a=a, b=b: s[(s.index > a) & (s.index <= b)]
    add(f'{nm} 误差（1个标准差）逐日归因', np.sqrt(sum(c3['sB'][x.year] ** 2 for x in n_(~same)[n_(~same)].index)), '百分点', '同上', '有事件日残差平方和开方，假设逐日独立', 1); add(f'{nm} 误差（1个标准差）回归剔除', np.sqrt(sum(c3['sC'][x.year] ** 2 for x in n_(c3['e']).index)), '百分点', '同上', '残差平方和开方', 1)
    add(f'{nm} 市盈率篮子自身涨跌（逐日归因）', rr(pr - S(c3['m'], a, b)), '%', '同上', '价格减错配', 1); add(f'{nm} 市盈率篮子自身涨跌（中证回归）', rr(pr - S(Z['m'], a, b)), '%', SRC, '价格减错配', 1)
for n in ('中证800', '中证全指'):
    for a, b, nm in SEG[1:2] + SEG[3:5]:
        q = K[n]; pr = S(q['p'], a, b); v = [S(q[k], a, b) for k in 'ABC']; add(f'{nm} {n}价格', rr(pr), '%', '174' if n == '中证800' else '184', '相除', 1); add(f'{nm} {n}市盈率', rr(pr - S(q['e'], a, b)), '%', '191' if n == '中证800' else '185', '相除', 1); add(f'{nm} {n}修正盈利 低端', rr(min(v)), '%', '同上', '三法最小', 1); add(f'{nm} {n}修正盈利 高端', rr(max(v)), '%', '同上', '三法最大', 1)
d_ = '2026-12-14'; add('成分调整日12-14 隐含盈利变化', rr(c3['e'][d_]), '%', '169,188', '日变化', 1); add('股息率 12-11', DY.loc['2026-12-11', H], '%', '189'); add('股息率 12-14', DY.loc[d_, H], '%', '189')
for nm, s in [('Choice逐日归因，2021年起', c3['m']), ('中证回归，2016年起', Z['m'])]:
    k = s.dropna().rolling(int((s.loc[T0:T1]).shape[0] - 1)).sum().dropna(); k = k['2021-08':] if 'Choice' in nm else k; add(f'下半年错配在同长度窗口中排名（1为最负，{nm}）', (k < k.iloc[-1] - 1e-9).sum() + 1, '', '同上', f'{len(k)}个滚动窗口', 0); add(f'  下半年错配幅度（{nm}）', k.iloc[-1], '对数百分点', '同上', '累计', 1); add(f'  此前最负（{nm}，2026年以前）', k[:'2025-12-31'].min(), '对数百分点', '同上', '滚动最小', 1)

for k_, v_ in RES['9-30→12-15'][1].items():
    raw_ = S(c3['e'], T9, T1) if k_ != '中证回归' else S(Z['e'], T9, T1); add(f'四季度隐含盈利降幅中非利润部分占比 {k_}', (1 - v_ / raw_) * 100, '%', '169,188,189;中证', '1-修正/原始，对数口径', 0)
_j = pd.DataFrame({'m': c3['m'], 'x': FAC['中证红利'] - FAC['科创50']})['2026':].dropna(); add('2026年每日错配与（中证红利-科创50）涨跌差相关', _j.corr().iloc[0, 1], '', '168,178,181,188,189', f'{len(_j)}日')

# ---------- 2 用指数自己发的分红核对 ----------
h = Q[['300收益', '沪深300']].dropna(); g = h['300收益'] / h['300收益'].shift(1) - h['沪深300'] / h['沪深300'].shift(1); dp = g * h['沪深300'].shift(1); dp[dp < .02] = 0
D12 = pd.Series([dp[(dp.index > t - pd.DateOffset(years=1)) & (dp.index <= t)].sum() for t in dp.index], index=dp.index)['2017-01-04':]; YD = D12 / h['沪深300'] * 100; SP = (YD - G).dropna()
for t in ('2025-12-15', T0, T9, T1):
    add(f'沪深300收盘 {t}', h['沪深300'][t], '点', '168', nd=0)
    add(f'持有指数过去12个月分红 {t}', D12[t], '点', '166,168', '全收益日收益减价格日收益，乘前日点位，滚动一年累计', 1); add(f'实收股息率 {t}', YD[t], '%', '166,168', '分红/点位'); add(f'实收股息率减10年国债 {t}', SP[t], '百分点', '166,168,147', '相减')
add('每元分红对应价格变化 6-30→12-15', (YD[T0] / YD[T1] - 1) * 100, '%', '166,168', '股息率倒数之比', 1)
add('息差扩大 6-30→12-15', SP[T1] - SP[T0], '百分点', '166,168,147', '相减'); add('  其中股息率贡献', YD[T1] - YD[T0], '百分点', '166,168', '相减'); add('  其中国债贡献', G[T0] - G[T1], '百分点', '147', '相减')
add('实收股息率分位 2017年起', (YD <= YD[T1]).mean() * 100, '%', '166,168', '日占比', 0); add('息差分位 2017年起', (SP <= SP[T1]).mean() * 100, '%', '166,168,147', '日占比', 0); add('息差分位 2021年起', (SP['2021':] <= SP[T1]).mean() * 100, '%', '同上', '日占比', 0)
add('10年国债收益率 12-15', G[T1], '%', '147', nd=3); add('10年国债收益率 6-30', G[T0], '%', '147', nd=3)
add('价格可承受跌幅（实收股息率减国债票息）', SP[T1], '%', '166,168,147', '一年票息差', 1)

# ---------- 3 现在处在什么位置 ----------
VB = (c3['p'].fillna(0) - c3['B'].fillna(0)).cumsum()['2021-01-05':]; VZ = (Z['p'].fillna(0) - Z['C'].fillna(0)).cumsum(); L16 = [('Choice逐日归因，2021年起', VB), ('中证回归，2021年起', VZ['2021':]), ('中证回归，2016年起', VZ)]
for t in (T0, T1): add(f'Choice市盈率 {t}', PE.loc[t, H], '倍', '188'); add(f'Choice市盈率分位 {t}', (PE[H] <= PE.loc[t, H]).mean() * 100, '%', '188', '2021年起日占比', 0); add(f'中证市盈率 {t}', CP.loc[t, '沪深300'], '倍', SRC)
for nm, s in L16:
    for t in (T0, T9, T1): add(f'修正估值分位 {t}（{nm}）', (s <= s[t]).mean() * 100, '%', '同上', '日占比', 0)
    for q_ in (.5, .75): add(f'修正估值回到{int(q_*100)}%分位对应点位（{nm}）', P.loc[T1, H] * np.exp((s.quantile(q_) - s.iloc[-1]) / 100), '点', '同上', '现价×估值差', 0)
    for c in (5, 7.5, 10, 15): add(f'利润再降{c}%后估值分位（{nm}）', (s <= s.iloc[-1] - 100 * np.log(1 - c / 100)).mean() * 100, '%', '同上', '现价不变', 0)
mv = [RES['6-30→12-15'][0] - x for x in RES['6-30→12-15'][1].values()]
for c in (7.5, 15): add(f'利润再降{c}%后估值较6-30 低端', rr(min(mv) - 100 * np.log(1 - c / 100)), '%', '同上', '四法', 1); add(f'利润再降{c}%后估值较6-30 高端', rr(max(mv) - 100 * np.log(1 - c / 100)), '%', '同上', '四法', 1)
sb = rd('补充-market.股债.csv'); sb['m'] = pd.PeriodIndex(sb['月份'], freq='M'); sb = sb.set_index('m'); E0, B0 = sb['沪深300全收益'], sb['中债新综合财富总值']; f12 = ((E0.shift(-12) / E0 - B0.shift(-12) / B0) * 100).dropna()
mon = lambda s: s.dropna().groupby(s.dropna().index.to_period('M')).last()
def epis(ix): return 1 + sum((b - a).n > 3 for a, b in zip(ix[:-1], ix[1:])) if len(ix) else 0
TT = pd.DataFrame({'f': f12, '实收股息率': mon(YD), 'Choice市盈率': mon(PE[H]), '中证市盈率': mon(CP['沪深300']), 'VB': mon(VB), 'VZ': mon(VZ)})
for c in ('实收股息率', 'Choice市盈率', '中证市盈率', 'VB', 'VZ'):
    for nm, k in [('2021年起', TT['2021':]), ('2017–2020', TT['2017':'2020'])]:
        k = k[['f', c]].dropna()
        if len(k) > 12: add(f'{c}与其后12个月股票减债券收益相关 {nm}', k[c].corr(k.f), '', '203,204及对应序列', f'{len(k)}个重叠月')
for nm, k in [('实收股息率不低于现值', TT[(TT['实收股息率'] >= YD[T1]) & TT.f.notna()]), ('修正估值不高于现值（逐日归因）', TT[(TT.VB <= VB.iloc[-1]) & TT.f.notna()]), ('修正估值不高于现值（中证回归）', TT[(TT.VZ <= VZ.iloc[-1]) & TT.f.notna()])]:
    add(f'{nm} 月数', len(k), '月', '203,204', '计数', 0); add(f'{nm} 不连续段数', epis(k.index), '段', '同上', '间隔超过3个月算新一段', 0); add(f'{nm} 其后12个月股票跑赢债券占比', (k.f > 0).mean() * 100, '%', '同上', '计数', 0); add(f'{nm} 最差', k.f.min(), '百分点', '同上', '最小值', 1); add(f'{nm} 月份', ' '.join(map(str, k.index)), '', '同上', '列出')
add('任意月份其后12个月股票跑赢债券占比', (f12 > 0).mean() * 100, '%', '203,204', f'{len(f12)}个月', 0)

# ---------- 4 十次大跌重算 ----------
hs_q = hs.groupby(hs.index.to_period('Q')).last(); qc = (hs_q / hs_q.shift(1) - 1) * 100; olds = []
for q_ in qc[qc <= -5].index:
    a, b = str((q_ - 1).end_time.date()), str(q_.end_time.date()); pr = S(Z['p'], a, b); vs = {'中证回归': S(Z['C'], a, b)}
    if q_.year >= 2021: vs.update({'分红参照': S(c3['A'], a, b), '逐日归因': S(c3['B'], a, b), '回归剔除': S(c3['C'], a, b)})
    add(f'{q_} 价格', rr(pr), '%', '168', '季末相除', 1); add(f'{q_} 市盈率变化（中证）', rr(pr - S(Z['e'], a, b)), '%', SRC, '相除', 1); add(f'{q_} 修正盈利 低端', rr(min(vs.values())), '%', '同上', f'{len(vs)}种方法', 1); add(f'{q_} 修正盈利 高端', rr(max(vs.values())), '%', '同上', f'{len(vs)}种方法', 1)
    lo, hi = (pr - min(vs.values())) / pr * 100, (pr - max(vs.values())) / pr * 100; add(f'{q_} 估值承担比例 低端', lo, '%', '同上', '对数口径', 0); add(f'{q_} 估值承担比例 高端', hi, '%', '同上', '对数口径', 0)
    if str(q_) != '2026Q4': olds.append((lo, hi))
add('单季跌幅不小于5%的季度数', len(olds) + 1, '个', '168', '2016Q2起，含2026Q4至12-15', 0); add('此前九次承担比例低端的最小值', min(x for x, _ in olds), '%', '同上', '最小值', 0)

# ---------- 5 利润、红利、门槛 ----------
q3n, q3b = qd(cu, pd.Period('2026Q3')), qd(ba, pd.Period('2026Q3')); add('工业利润2026Q3单季同比', (q3n / q3b - 1) * 100, '%', '15,16', '累计相减后相除', 1); add('工业利润1-10月累计同比', ser('利润总额累计增长 (%)')['2026-10'], '%', '17')
rec = []
def qs(y, w): return {'年报+一季报': [pd.Period(f'{y-1}Q4'), pd.Period(f'{y}Q1')], '中报': [pd.Period(f'{y}Q2')], '三季报': [pd.Period(f'{y}Q3')]}[w]
for y in range(2021, 2027):
    for w, (a, b) in WIN.items():
        try: ip = (sum(qd(cu, p) for p in qs(y, w)) / sum(qd(ba, p) for p in qs(y, w)) - 1) * 100
        except KeyError: ip = np.nan
        rec.append(dict(y=y, w=w, B=S(c3['B'], f'{y}-{a}', f'{y}-{b}'), Z=S(Z['C'], f'{y}-{a}', f'{y}-{b}'), ip=ip, dr=sum(rq[p] - rq[p - 4] for p in qs(y, w))))
W = pd.DataFrame(rec); k = W.dropna(subset=['ip'])
for c, n in (('B', '逐日归因'), ('Z', '中证回归')): add(f'17次财报窗修正盈利与工业利润单季同比相关（{n}）', k[c].corr(k.ip), '', '15,16,169,188', '皮尔逊'); add(f'2026三季报窗修正盈利（{n}）', rr(W[c].iloc[-1]), '%', '同上', '10-14→11-06', 1); add(f'2026中报窗修正盈利（{n}）', rr(W[c].iloc[-2]), '%', '同上', '8-10→9-06', 1); add(f'18次中2026三季报窗排名（{n}，1为最低）', W[c].rank().iloc[-1], '', '同上', '排序', 0)
for c, n in (('B', '逐日归因'), ('Z', '中证回归')): kk = W[W.y > 2021]; add(f'股价动能差与修正盈利相关 2022年起15次（{n}）', kk[c].corr(kk.dr), '', '168及同上', '候选2')
z17 = pd.DataFrame([dict(e=S(Z['C'], f'{y}-{a}', f'{y}-{b}'), dr=sum(rq.get(p, np.nan) - rq.get(p - 4, np.nan) for p in qs(y, w))) for y in range(2017, 2021) for w, (a, b) in WIN.items()]).dropna(); add('股价动能差与修正盈利相关 2017–2020（中证回归）', z17.e.corr(z17.dr), '', '168;中证', f'{len(z17)}次')
add('三季报单季利润同比推算 低端', RES['10-28→12-15'][1] and rr(min(RES['10-28→12-15'][1].values())) / .25, '%', '同上', '修正降幅/0.25，0.25为假设', 0); add('三季报单季利润同比推算 高端', rr(max(RES['10-28→12-15'][1].values())) / .25, '%', '同上', '同上', 0)
pr = S(ZR['p'], T0, T1); er_ = S(ZR['C'], T0, T1); add('中证红利价格 6-30→12-15', rr(pr), '%', '178', '相除', 1); add('中证红利市盈率 6-30→12-15', rr(pr - S(ZR['e'], T0, T1)), '%', SRC, '相除', 1); add('中证红利修正盈利 6-30→12-15', rr(er_), '%', SRC, '中证回归', 1); add('  误差（1个标准差）', np.sqrt(sum(ZR['s'][x.year] ** 2 for x in ZR['p'][(ZR['p'].index > T0)].index)), '百分点', SRC, '残差平方和开方', 1)
rat = (Q['中证红利'] / Q['沪深300']).dropna(); add('红利/沪深300点位比 6-30', rat[T0], '', '178,168'); add('红利/沪深300点位比 12-15', rat[T1], '', '178,168'); add('  分位 2016年起', (rat <= rat[T1]).mean() * 100, '%', '178,168', '日占比', 0)
rm = mon(rat); fr = ((rm.shift(-12) / rm - 1) * 100)[:pd.Period('2025-11')].dropna(); add('点位比与其后12个月变化相关', rm.reindex(fr.index).corr(fr), '', '178,168', f'{len(fr)}个重叠月'); k = fr[rm.reindex(fr.index) >= 1.35]; add('点位比≥1.35月数', len(k), '月', '178,168', '计数', 0); add('  不连续段数', epis(k.index), '段', '同上', '间隔超过3个月', 0); add('  其后12个月红利价格跑输占比', (k < 0).mean() * 100, '%', '同上', '计数', 0); add('  平均', k.mean(), '%', '同上', '均值', 1); add('  月份', f'{k.index[0]}~{k.index[-1]}', '', '同上', '首尾')
add('  点位比1.20相对现值', (1.2 / rat[T1] - 1) * 100, '%', '同上', '相除', 1); add('  点位比中位数', rat.median(), '', '同上', '2016年起')
vv = rd('补充-market.估值.csv'); vv = vv[vv['月份'] == '2026-11'].set_index('名称')['股息率%']; add('中证红利股息率（Wind）2026-11', vv['中证红利'], '%', '197'); add('沪深300股息率（Wind）2026-11', vv['沪深300'], '%', '199'); add('差', vv['中证红利'] - vv['沪深300'], '百分点', '197,199', '相减')
add('4650点较现价', (4650 / P.loc[T1, H] - 1) * 100, '%', '169', '相除', 1)
aug = mon(D12); aug = aug[aug.index.month == 8]; ay = (aug.pct_change() * 100).dropna(); add('过去12个月分红 2026-08-31', aug.iloc[-1], '点', '166,168', '同D12', 1); add('  8月末同比 最低（2018–2026）', ay.min(), '%', '同上', f'{len(ay)}年', 1); add('  8月末同比 中位数', ay.median(), '%', '同上', '中位数', 1); add('  门槛：较2026-08-31低5%', aug.iloc[-1] * .95, '点', '同上', '×0.95', 1)
for y in range(2021, 2027):
    k = pd.DataFrame({'p': c3['p'], 'e': c3['e']})[f'{y}-01-05':f'{y}-03-19'].dropna(); k = k[k.e.abs() < 4]; add(f'1-5至3-19 隐含盈利对股价斜率 {y}', np.polyfit(k.p, k.e, 1)[0], '', '169,188', '日回归')
v = row(36, '2026-11'); lev = 1 + v / 100
for mth, p in zip(['2026-12', '2027-01', '2027-02', '2027-03', '2027-04'], ['2025-12', '2026-01', '2026-02', '2026-03', '2026-04']):
    lev /= 1 + row(46, p) / 100; add(f'PPI环比为零时的同比 {mth}', (lev - 1) * 100, '%', '36,46', '逐月剔除上年同月环比', 1)

add('PPI同比在2027-04守住3%所需五个月累计环比', (1.03 / lev - 1) * 100, '%', '36,46', '1.03/环比为零时的同比指数-1', 1)
add('PPI同比 2026-11', v, '%', '36', nd=1)

# ---------- 5 底表与候选 ----------
f = rd('补充-fiscal.csv').set_index('所属月'); G = '全国一般公共预算'; K = '全国政府性基金预算'
ex = f[G + '支出'] + f[K + '支出']; inc = f[G + '收入'] + f[K + '收入']
add('两本账支出1-10月 2026', ex['2026-10'], '亿元', '81,84', '相加', 0); add('两本账支出1-10月同比', (ex['2026-10'] / ex['2025-10'] - 1) * 100, '%', '81,84', '按金额相除', 1)
for yy in ('2025', '2026'): add(f'两本账收支差1-10月 {yy}', ex[yy + '-10'] - inc[yy + '-10'], '亿元', '79,81,82,84', '支出-收入', 0)
pb = rd('补充-pboc.csv').set_index('月份'); ng = pb['社会融资规模增量'] - pb['政府债券']
for yy in ('2025', '2026'):
    add(f'社融减政府债 1-11月 {yy}', ng[yy + '-01':yy + '-11'].sum() / 1e4, '万亿元', '108,115', '累计'); add(f'政府债净融资 1-10月 {yy}', pb['政府债券'][yy + '-01':yy + '-10'].sum(), '亿元', '115', '累计', 0)
add('社融减政府债 1-11月同比', (ng['2026-01':'2026-11'].sum() / ng['2025-01':'2025-11'].sum() - 1) * 100, '%', '108,115', '相除', 1)
hl = pb['住户中长期贷款余额']; add('住户中长期贷款余额同比 2026-11', (hl['2026-11'] / hl['2025-11'] - 1) * 100, '%', '119', '相除', 1)
add('出口与进口增速下顺差零增长的进口/出口比', row(7, '2026-11') / row(8, '2026-11') * 100, '%', '7,8', '23.4/34.3', 0)
exo = pan[pan.row == 7].set_index('period').value; neo = pan[pan.row == 29].set_index('period').value; jj = pd.concat([exo, neo], axis=1).dropna()
add('出口同比与新出口订单相关', jj.iloc[:, 0].corr(jj.iloc[:, 1]), '', '7,29', f'{len(jj)}个月'); add('近12个月新出口订单低于50的月数', (neo.tail(12) < 50).sum(), '月', '29', '计数', 0)
kk = 30; dg = gb['3Y%'].diff(kk) * 100; ds = gb['AAA中短票-国债3Y(bp)'].diff(kk); fw = (gb['10Y%'].shift(-60) - gb['10Y%']) * 100; ev = []; last = None
for t in gb.index[(dg < -12) & (ds > 10)]:
    if last is None or (t - last).days > 60: ev.append(t)
    last = t
ov = [fw[t] for t in ev if not np.isnan(fw[t])]
add('国债涨而信用利差走阔 历史独立次数', len(ov), '次', '143,152', '30个交易日3年国债降>12bp且利差升>10bp', 0); add('其后60个交易日10年国债下行次数', sum(v < 0 for v in ov), '次', '147', '计数', 0); add('任意日其后60个交易日下行占比', (fw.dropna() < 0).mean() * 100, '%', '147', '计数', 0)
add('3年AAA中短票利差 9-30', gb.loc[T9, 'AAA中短票-国债3Y(bp)'], 'bp', '152', nd=1); add('3年AAA中短票利差 12-15', gb.loc[T1, 'AAA中短票-国债3Y(bp)'], 'bp', '152', nd=1)
ve = rd('补充-market.估值.csv'); ve['m'] = pd.PeriodIndex(ve['月份'], freq='M'); wdy = ve.pivot(index='m', columns='名称', values='股息率%'); qm = Q.groupby(Q.index.to_period('M')).last()
add('红利隐含股息 2022-12', (qm['中证红利'] * wdy['中证红利'] / 100)[pd.Period('2022-12')], '点', '178,197', '指数×股息率', 0); add('红利隐含股息 2025-12', (qm['中证红利'] * wdy['中证红利'] / 100)[pd.Period('2025-12')], '点', '178,197', '同上', 0)
for d_ in ('2025-11', '2026-11'): add(f'红利隐含股息 {d_}', (qm['中证红利'] * wdy['中证红利'] / 100)[pd.Period(d_)], '点', '178,197', '同上', 0)
fr = rd('补充-market.FRED.csv', dtype={'原始值': str}); fr['v'] = pd.to_numeric(fr['原始值'], errors='coerce'); FR = fr.pivot_table(index='期标', columns='代码', values='v')
cp = FR['CPIAUCNS'].dropna(); add('美国CPI同比 2026-11', (cp['2026-11-01'] / cp['2025-11-01'] - 1) * 100, '%', '223', '同比', 1)
gd = rd('追补-gap.黄金主连.csv', parse_dates=['日期']).set_index('日期')['收盘元每克'].resample('ME').last(); fm = FR[['DEXCHUS', 'DFII10']].copy(); fm.index = pd.to_datetime(fm.index); fm = fm.ffill().resample('ME').last()
gg = pd.DataFrame({'g': np.log(gd * 31.1035 / fm.DEXCHUS).diff(3), 't': fm.DFII10.diff(3)}).dropna()
add('黄金（折美元）3个月变化与美国实际利率变化相关 2016-2021', gg['2016':'2021'].corr().iloc[0, 1], '', '244,224,226', '月度重叠'); add('同上 2022年以来', gg['2022':].corr().iloc[0, 1], '', '同上', '月度重叠')
ml = rd('panel_market_latest.csv').set_index('row')
for r_, nm, col, u in [(236, '沪铜主连近3个月', 'chg_3m', '%'), (238, '南华工业品近3个月', 'chg_3m', '%'), (221, 'CFETS人民币指数近12个月', 'chg_12m', '%'), (220, '美元兑人民币近12个月', 'chg_12m', '%')]: add(nm, ml.loc[r_, col], u, str(r_), nd=1)
for r_, p, nm in [(2, '2026Q3', 'GDP实际同比'), (18, '2026Q3', 'GDP名义同比'), (4, '2026-11', '工业增加值同比'), (24, '2026-11', '服务业生产指数同比'), (27, '2026-11', '制造业PMI'), (43, '2026Q3', '工业产能利用率'), (36, '2026-11', 'PPI同比'), (46, '2026-11', 'PPI环比'), (34, '2026-11', 'CPI同比'), (47, '2026-11', '核心CPI同比'), (19, '2026Q3', 'GDP平减指数同比'), (5, '2026-11', '社零同比'), (14, '2026Q3', '居民收入实际累计同比'), (9, '2026-11', '城镇调查失业率'), (52, '2026-11', '制造业投资累计同比'), (56, '2026-11', '设备购置投资累计同比'), (57, '2026-11', '基建投资累计同比含电力'), (58, '2026-11', '房地产开发投资累计同比'), (66, '2026-11', '70城二手房环比中位数'), (87, '2026-10', '土地出让收入累计同比'), (104, '2026-11', 'M2同比'), (106, '2026-11', 'M1同比'), (107, '2026-11', '社融存量同比'), (7, '2026-11', '出口同比人民币'), (8, '2026-11', '进口同比人民币'), (29, '2026-11', '新出口订单')]:
    try: add(f'{nm} {p}', row(r_, p), '%' if r_ not in (27, 29) else '点', str(r_), nd=2)
    except IndexError:
        if r_ == 18: gx = rd('补充-nbs.GDP.csv').set_index('季度'); add(f'{nm} {p}', gx.loc[p, '名义同比%'], '%', '18')
        else: raise
for c, nm, r_ in [('DGS10', '美国10年期国债收益率', '227'), ('DFF', '有效联邦基金利率', '225'), ('DFII10', '美国10年期实际收益率', '226'), ('DCOILBRENTEU', '布伦特原油现货', '240')]:
    sx = FR[c].dropna(); add(f'{nm} {sx.index[-1]}', sx.iloc[-1], '%' if c != 'DCOILBRENTEU' else '美元/桶', r_)
add('美元兑人民币 12-15', ml.loc[220, 'last'], '', '220'); add('沪铜主连 12-15', ml.loc[236, 'last'], '元/吨', '236', nd=0); add('1年AAA存单 12-15', ml.loc[129, 'last'], '%', '129'); add('沪金主连 12-15', 798.66 if False else rd('追补-gap.黄金主连.csv')['收盘元每克'].iloc[-1], '元/克', '244')

with open(os.path.join(HERE, 'numbers.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['编号', '说明', '数值', '单位', '来源行号或文件', '公式']); w.writerows(OUT)
print(len(OUT), 'numbers written')
