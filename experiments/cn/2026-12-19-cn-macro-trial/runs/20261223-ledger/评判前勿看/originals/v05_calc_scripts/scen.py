"""情景回报: 假设 → 12个月总回报 → 概率加权 → 翻转所需概率"""
import sys; sys.path.insert(0, '/tmp/macrolab_calc')
import numpy as np, pandas as pd
import importlib.util, io, contextlib
spec = importlib.util.spec_from_file_location('bonds', '/tmp/macrolab_calc/bonds.py'); b = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(b)
P = np.array([.60, .25, .15])
cash = 1.3925
c = b.c
def bond(t, y10_end, y1_end, y30_end):
    # 期末曲线: 1Y, 10Y, 30Y 给定, 中间按今日形状线性缩放
    d1, d10, d30 = y1_end-c[1], y10_end-c[10], y30_end-c[30]
    sh = np.interp(b.ten, [.25, 1, 10, 30], [d1, d1, d10, d30])
    new = pd.Series(c.values+sh, index=c.index); return b.hpr(t, b.interp(new, t-1))
S = {'S1': dict(y1=1.00, y10=1.42, y30=1.90, sp=45, aa=42, aa_loss=.10, eps=2, pe=13.6, spot=6.68, us=4.0),
     'S2': dict(y1=.85, y10=1.18, y30=1.62, sp=75, aa=70, aa_loss=.35, eps=-8, pe=11.9, spot=6.95, us=3.6),
     'S3': dict(y1=1.35, y10=1.92, y30=2.40, sp=38, aa=28, aa_loss=.05, eps=10, pe=15.0, spot=6.42, us=4.4)}
rows = {}
for k, v in S.items():
    g3 = float(np.interp(2, [1, 3], [v['y1'], v['y1']+.05]))  # 期末2年期国债
    ytm = {'国债3Y': 1.0878, 'AAA3Y': 1.6064, 'AA3Y': 1.9087}
    r_g = ytm['国债3Y']+b.price(ytm['国债3Y'], g3, 2)-100
    r_a = ytm['AAA3Y']+b.price(ytm['AAA3Y'], g3+v['sp']/100, 2)-100
    r_l = ytm['AA3Y']+b.price(ytm['AA3Y'], g3+(v['sp']+v['aa'])/100, 2)-100-v['aa_loss']
    eq = ((1+v['eps']/100)*(v['pe']/13.2429)-1)*100+2.81
    usd = ((1+v['us']/100)*(v['spot']/6.69809)-1)*100
    rows[k] = {'10Y−1Y国债': bond(10, v['y10'], v['y1'], v['y30'])-1.0804, '30Y−1Y国债': bond(30, v['y10'], v['y1'], v['y30'])-1.0804,
               'AAA−国债(3Y)': r_a-r_g, 'AA−AAA(3Y)': r_l-r_a, '沪深300全收益−现金': eq-cash, '美元现金−人民币现金': usd-cash}
T = pd.DataFrame(rows)
# 直接给定假设的资产(相对基准, %)
direct = {'恒指−沪深300': (0, -3, 0), '红利−沪深300': (-1, 12, -14), '科创50−沪深300': (-4, -18, 10), '黄金−现金': (3, 12, -10), '沪铜−现金': (-1, -20, 16), 'REITs−现金': (3, -2, -1)}
for k, v in direct.items(): T.loc[k] = v
T['加权'] = T[['S1', 'S2', 'S3']].values@P
def flip(r):
    """保持 S1:S3 或 S1:S2 比例, 求使加权为0的 S2 或 S3 概率"""
    a, d, u = r['S1'], r['S2'], r['S3']; out = []
    for nm, x, other, po in (('S2', d, u, P[2]), ('S3', u, d, P[1])):
        # p*x + (1-p)*(w1*a + wo*other)=0, w 按原比例
        w1 = P[0]/(P[0]+po); wo = po/(P[0]+po); m = w1*a+wo*other
        if (x-m) != 0:
            p = -m/(x-m); out.append(f'{nm}={p*100:.0f}%' if 0 < p < 1 else f'{nm}:无')
    return ' '.join(out)
T['翻转概率'] = T.apply(flip, axis=1)
print(T.round(2).to_string())
for p in ([.5, .3, .2], [.65, .2, .15], [.5, .2, .3], [.5, .35, .15]):
    print(p, (T[['S1', 'S2', 'S3']].astype(float).values@np.array(p)).round(1).tolist())
