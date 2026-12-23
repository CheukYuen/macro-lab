import sys; sys.path.insert(0,'/tmp/macrolab_calc')
import numpy as np, pandas as pd, dp
cu=dp.s('S210'); dd=(cu/cu.rolling(250).max()-1)*100; f=(cu.shift(-243)/cu-1)*100; yoy=(cu/cu.shift(243)-1)*100; ma3=(cu/cu.rolling(729).mean()-1)*100
q=pd.concat([dd,f,yoy,ma3],axis=1,keys=['dd','f','yoy','ma3']).dropna(subset=['dd','f'])
z=q[q.dd<=-15]
print('回撤>15%的区间:'); g=(z.index.to_series().diff().dt.days>60).cumsum()
for k,x in z.groupby(g): print(x.index[0].date(),x.index[-1].date(),'n',len(x),'yoy',round(float(x.yoy.mean()),1),'较3年均',round(float(x.ma3.mean()),1),'随后12M',round(float(x.f.mean()),1),round(float(x.f.min()),1),round(float(x.f.max()),1))
print('现在 yoy',yoy.iloc[-1].round(1),'较3年均线',ma3.iloc[-1].round(1),'dd',dd.iloc[-1].round(1))
# 期权式检验: 12个月后, 从今日起沪深300、沪铜、沪金的 1 个标准差区间
for sid,n in [('S151','300'),('S210','铜'),('S218','金'),('S194','CNY')]:
    s=dp.s(sid); print(n,'近250日年化波动',round(s.pct_change().iloc[-250:].std()*np.sqrt(243)*100,1))
# 名义GDP Q4 估计
ppi=[5.7,5.3]; 
for dec in (4.6,4.9,5.1):
    a=np.mean(ppi+[dec]); d=.081+.369*a; print('12月PPI',dec,'Q4均值',round(a,2),'平减',round(d,2),'名义(实际4.4~4.5)',round(4.4+d,2),round(4.5+d,2))
nh=dp.s('S212'); m=nh.groupby(nh.index.to_period('M')).mean(); print('南华均值 10/11/12月',m.iloc[-3:].round(0).to_dict(),'12月环比',round((m.iloc[-1]/m.iloc[-2]-1)*100,1),'11月环比',round((m.iloc[-2]/m.iloc[-3]-1)*100,1))
p=dp.s('S039'); mm=(m/m.shift(1)-1)*100; mm.index=mm.index.to_timestamp(); j=pd.concat([mm.rename('n'),p.rename('p')],axis=1,sort=True).dropna()
X=np.column_stack([np.ones(len(j)-1),j.n.values[1:],j.n.values[:-1]]); b,*_=np.linalg.lstsq(X,j.p.values[1:],rcond=None); e=j.p.values[1:]-X@b; print('PPI环比~南华环比(当月,上月)',b.round(3),'R2',round(1-(e@e)/((j.p.values[1:]-j.p.values[1:].mean())**2).sum(),2),'12月拟合',round(float(b@[1,mm.iloc[-1],mm.iloc[-2]]),2))
fx=dp.s('S195'); print('CFETS 近13周变动',round((fx.iloc[-1]/fx.iloc[-14]-1)*100,1))
r=dp.s('S196'); print(r.iloc[-6:].to_dict())
vol=dp.s('S185'); print('同花顺全A成交额(万亿) 近20日均',round(vol.iloc[-20:].mean()/1e12,2),' 7月均',round(vol.loc['2026-07'].mean()/1e12,2),' 10月均',round(vol.loc['2026-10'].mean()/1e12,2))
mg=dp.s('S145'); print('两融占比',mg.iloc[-1],'近20日均',mg.iloc[-20:].mean().round(2))
c=dp.s('S028'); print('消费者信心',c.iloc[-1])
y=dp.s('S024'); print('青年失业率',y.iloc[-1], '去年同月', y.loc['2025-10-01'])

b11,b10=395107/(1-.089),364824/(1-.081)
print('固投 11月单月', 395107-364824,'去年',round(b11-b10),'同比',round(((395107-364824)/(b11-b10)-1)*100,1))
lo=[((395107-364824)/(395107/(1-a)-364824/(1-b))-1)*100 for a in (.0885,.0895) for b in (.0805,.0815)]
print('四舍五入区间',round(min(lo),1),round(max(lo),1))
