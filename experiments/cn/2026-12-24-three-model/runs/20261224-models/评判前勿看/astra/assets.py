from common import *
e=px(8,[149,151,155,157,163,164,191,192])
div=pd.read_csv(X/'补充-gap2.全收益.csv',parse_dates=['日期']).pivot(index='日期',columns='代码',values='收盘')
div=div.loc[:'2026-12-15'].rename(columns={'H00922':'div','000688CNY01':'star'})
print(div.describe())
u=px(9,[194,198,200,206])
c=px(10,[207,209,210,213,214,218])
b=px(7,[127,131])
v=e.join(div,how='outer').join(b,how='outer').join(u,how='outer').join(c,how='outer').loc['2016':]
v['br']=c[207]*u[194]
v['au']=c[209]*u[194]/31.1034768
v['hsi']=e[191]*u[194]
v['rel']=v[164]-v[131]
v['er']=100/v[163]-v[131]
v['cash']=v[127]
print('latest values',v.ffill().tail(2).T)
for start in ['2025-12-15','2025-12-31','2026-06-15','2026-09-15','2026-11-15','2026-12-11']:
    a=v.loc[:start].ffill().iloc[-1]
    z=v.ffill().iloc[-1]
    ret=(z/a-1)*100
    print(start,ret[[149,151,155,'div',157,'star',191,'hsi',194,209,'au',218,'br',207,210]].round(3).to_dict())
    print('price/total/dividend excess (pp)')
    for ticker,index in [('div',155),('star',157)]:
        print(ticker,np.round([ret[index]-ret[151],ret[ticker]-ret[149],ret[ticker]-ret[149]-(ret[index]-ret[151]),(z[ticker]/a[ticker]/(z[index]/a[index])-1)*100,(z[149]/a[149]/(z[151]/a[151])-1)*100],4))
m=v.resample('ME').last().loc[:'2026-11']
fwd=m.shift(-12)/m-1
m['fwdA']=fwd[149]*100-m[127]
m['fwdD']=(fwd['div']-fwd[149])*100
m['fwdS']=(fwd['star']-fwd[149])*100
m['trailingD']=(m['div'].pct_change(6)-m[149].pct_change(6))*100
print(m.loc['2026-01':,[149,151,163,164,131,'rel','er','div','star','trailingD']])
print('extreme vs rates',m.loc[(m.rel>=1.25)&(m.index>'2020'),[151,163,164,131,'rel','er','fwdA','fwdD']].round(3))
print('big div moves',m.loc[m.trailingD>15,[151,163,164,131,'trailingD','fwdA','fwdD','fwdS']].round(3))
print('lookback')
l=m.pct_change(fill_method=None)*100
for a,r in [(149,'div'),(149,'star')]:
    z1=l.loc['2021-12':]
    for g in [z1,z1[z1[a]<0],z1[z1[a]>=0],z1[z1[a].abs()<=2]]:
        print(r,len(g),'wins',(g[r]>g[a]).sum(), 'avgexcess', (g[r]-g[a]).mean(),'relative coef',(g[r]-g[a]).corr(g[a]), 'beta',g[a].cov(g[r])/g[a].var())
print('corr', (l['div']-l[149]).loc['2021-12':].corr((l['star']-l[149]).loc['2021-12':]))
print('overseas')
j=l.loc['2024-02':,[218,209,194,'au',207,210,214]].copy()
j['real']=(m[200].diff()*100).round(5)
j['spot_diff']=m[214]-m[207]
print(j.round(2))
for w in [j,j[j.real>0],j[j.real<0],j[(j.real>0)&(j[194]<0)],j[j.spot_diff>2]]:
    print(len(w),w[[218,209,194,'au',207,210,214]].mean().round(3).to_dict(), (w[218]>0).sum())
for s in ('2016','2021-12','2024-02'):
    q=l.loc[s:,[218,198,210]].copy()
    q['real']=(m[200].diff()*100).round(5)
    r=q.loc[q.real>=10].dropna()
    print(s,len(r),'positive gold', (r[218]>0).sum(),'median',r[218].median(),r[218].mean(),'corr',q[218].corr(q.real))
p=v[[207,214]].dropna()
print('brent',p.loc['2026-12':],(p[214]-p[207]).groupby(p.index.year).describe())
print((v.loc['2024':,218]/v.au-1).dropna().describe())
print('hurdles',v.iloc[-1][[218,210,207,194,'br']]*1.0108)
print('仅按实际利率与黄金两项齐全取样')
g=(m[200].diff()*100).round(4)
for s in ['2016','2021-12','2024-02']:
    r=l.loc[s:][g.loc[s:]>=10][218]
    print(s,len(r),sum(r>0),r.median(),r.mean())
print('previous holding 60m 12m stock breakeven')
for s in ['2021-01','2021-12','2024-01']:
    k=m.loc[s:].dropna(subset=['fwdA'])
    print(s,len(k), (k.fwdA>0).sum(), k.loc[k.rel>1.25].shape)
print('prod base vs 10', m.loc['2026-06-30',[164,131]],v.loc['2026-12-15',[164,131]])
print('gold currency',v.loc['2026-12-15','au'],v.loc['2026-12-15',218])
print('同一指数全收益相对价格的复合增益，各自12月15日或之前最近交易日')
pairs=[(149,151),('div',155),('star',157)]
for year in range(2017,2027):
    end=v.loc[:f'{year}-12-15'].ffill().iloc[-1]
    begin=v.loc[:f'{year-1}-12-15'].ffill().iloc[-1]
    z=end/begin
    t=[z[a]/z[d]-1 for a,d in pairs]
    print(year, '复合增益%与差值、同日沪深股息率，现金相对价格门槛', np.round([a*100 for a in t]+[100*(t[1]-t[0]),100*(t[2]-t[0]),end[164],100*(1.0108/(1+t[0])-1)],4))
print('科创相对价格实际门槛%',100*((1+t[0])/(1+t[2])-1))
print('Wind股息率')
print(panel(8,[172,174,176]).tail())
