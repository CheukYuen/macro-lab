import pandas as pd, numpy as np
import os; P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','data','')
z=pd.read_csv(P+'补充-market.中证.csv',dtype={'日期':str,'指数代码':str}); z['日期']=pd.to_datetime(z['日期'])
w=z.pivot_table(index='日期',columns='指数代码',values='收盘',aggfunc='last'); print(list(w.columns))
pr=w[[c for c in w if c.lstrip('0')=='300' or c=='000300'][0]]; tr=w['H00300']
x=pd.concat([pr,tr],axis=1,keys=['p','t']).dropna()
d=(x.t/x.t.shift()-x.p/x.p.shift())*x.p.shift()   # 实收分红（指数点）
b=pd.read_csv(P+'补充-market.中债.csv',parse_dates=['日期']).set_index('日期')['10Y%'].astype(float)
S=d.rolling('365D').sum(); y=(S/x.p*100)[x.index>=x.index[0]+pd.Timedelta(days=370)]
sp=(y-b.reindex(y.index).ffill()).dropna()
for t in ['2025-12-15','2026-06-30','2026-09-30','2026-10-28','2026-12-15']:
    print(t,'点位%.0f 12月实收分红%.1f点 股息率%.2f 减国债%.2f'%(x.p[t],S[t],y[t],sp[t]))
print('每元分红对应价格半年变化 %.1f%%'%((y['2026-06-30']/y['2026-12-15']-1)*100),'利差分位 2017起 %.1f'%(100*(sp['2017-01-10':]<=sp['2026-12-15']).mean()))
m=d.groupby([d.index.year,d.index.month]).sum().unstack(); print(m.round(1).tail(4).to_string())
# 后续12个月 股-债，按非重叠簇
s=pd.read_csv(P+'补充-market.股债.csv').set_index('月份').astype(float); a,bd=s.iloc[:,0],s.iloc[:,1]
f=((a.shift(-12)/a-bd.shift(-12)/bd)*100).dropna()
me=sp.groupby(sp.index.strftime('%Y-%m')).last(); k=me.reindex(f.index).dropna()
print('基准胜率 %.0f%% n=%d'%(100*(f>0).mean(),len(f)))
for th in [.8,1.0,1.2]:
    g=f[k[k>=th].index]; print('实收息差>=%.1f n=%d 胜率%.0f%% 均值%.1f'%(th,len(g),100*(g>0).mean() if len(g) else 0,g.mean() if len(g) else 0),list(g.index[:1]),list(g.index[-1:]))
print('当前全收益半年', a['2026-11']/a['2026-06']-1)
