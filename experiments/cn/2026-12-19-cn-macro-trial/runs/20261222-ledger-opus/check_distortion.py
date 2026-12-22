import pandas as pd, numpy as np
import os; P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','data','')
def load(code):
    d=pd.read_csv(P+'追补-gap.指数.csv'); d=d[d['代码'].str.startswith(code)].copy()
    d['日期']=pd.to_datetime(d['日期']); d=d.set_index('日期').sort_index()
    return d.rename(columns={'收盘':'p','PE_TTM':'pe','股息率TTM%':'dy'})[['p','pe','dy']].astype(float)
def rep(i):  # 财报密集窗口：4月、8月、10/15-11/6（宽口径）
    m,dd=i.month,i.day
    return ((m==4)|((m==5)&(dd<=8))|(m==8)|((m==9)&(dd<=4))|((m==10)&(dd>=14))|((m==11)&(dd<=6))|((m==1)&(dd>=15))|((m==2)&(dd<=5)))
def rebal(i): return (i.month.isin([6,12]))&(i.day>=10)&(i.day<=18)
for c,n in [('000300','沪深300'),('000906','中证800'),('000985','中证全指')]:
    d=load(c); r=np.log(d).diff().dropna(); r['e']=r.p-r.pe; r['div']=r.p+r.dy
    q=r[~rep(r.index)&~rebal(r.index)]
    print('\n',n,'非财报日 隐含盈利日变化 对 股价日涨跌 的斜率')
    for y,g in q.groupby(q.index.year):
        b=np.polyfit(g.p,g.e,1)[0]; print(y,len(g),'beta %.2f corr %.2f'%(b,g.p.corr(g.e)))
    for a,b in [('2026-06-30','2026-09-30'),('2026-09-30','2026-10-28'),('2026-10-28','2026-11-03'),('2026-11-03','2026-12-11'),('2026-12-11','2026-12-15'),('2026-09-30','2026-12-11'),('2026-09-30','2026-12-15')]:
        w=r[(r.index>a)&(r.index<=b)].sum(); f=lambda x:(np.exp(x)-1)*100
        print(a,b,'价%.1f 市盈率%.1f 隐含盈利%.1f 隐含分红%.1f 盈利/分红%.1f'%tuple(map(f,[w.p,w.pe,w.e,w['div'],w.e-w['div']])))
d=load('000300'); r=np.log(d).diff().dropna(); r['e']=r.p-r.pe; r['div']=r.p+r.dy
print('\n沪深300 历次大跌季度：隐含盈利拆成 财报日/非财报日')
for a,b in [('2021-06-30','2021-09-30'),('2021-12-31','2022-03-31'),('2022-06-30','2022-09-30'),('2023-03-31','2023-06-30'),('2023-09-30','2023-12-31'),('2026-06-30','2026-09-30'),('2026-09-30','2026-12-15')]:
    w=r[(r.index>a)&(r.index<=b)]; m=rep(w.index); print(b,'价%.1f 财报窗%.1f 非财报%.1f 隐含分红%.1f'%tuple(100*x for x in (w.p.sum(),w.e[m].sum(),w.e[~m].sum(),w['div'].sum())))
