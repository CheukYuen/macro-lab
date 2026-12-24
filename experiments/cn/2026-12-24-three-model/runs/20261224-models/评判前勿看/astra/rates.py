from common import *
bond=px(7,[124,127,128,129,130,131,132,133,135,138,140,142,143]).join(px(6,[116,118,120]))
b=bond.copy()
b['AA+_AAA']=(b[124]-b[140])*100
b['AAA_CD']=(b[133]-b[116])*100
b['CD_gov']=(b[116]-b[128])*100
b['10_1']=(b[131]-b[127])*100
b['30_10']=(b[132]-b[131])*100
b['10_7']=(b[131]-b[130])*100
print(b.loc['2026-10-19':,[128,130,131,132,133,135,116,120,142,143,'AA+_AAA','AAA_CD','CD_gov','30_10','10_7']].round(3))
print(b.loc[['2026-06-30','2026-09-30','2026-10-30','2026-11-30','2026-12-15']].T)
for begin in ['2016','2022','2024','2026','2026-10-01']:
    a=b.loc[begin:, [135,142,'AA+_AAA','AAA_CD','CD_gov','10_1','30_10','10_7']].dropna(axis=1,how='all')
    print(begin,'\n',pd.concat([a.count(),a.min(),a.median(),a.max(),a.iloc[-1],a.rank(pct=True,method='max').iloc[-1]],axis=1).T.round(3))
m=b.resample('ME').last().loc[:'2026-11']
dm=m.diff()
print('increases >15bp month')
print(pd.concat([m[[135]],dm[[135]],dm[[128,133,131]]*100,dm[['AA+_AAA','AAA_CD','CD_gov']],m[135].shift(-3)-m[135]],axis=1).loc[dm[135]>=15].round(2))
print('3m gov down + spread up')
print(m[[128,133,135,116]].loc['2024':].round(3))
print('durations')
def yr(r0,r1,n,f=2):
    t=(n-1)*f
    return (r0/f)*sum((1+r1/100/f)**-i for i in range(1,t+1))+100*(1+r1/100/f)**-t+r0-100
# Same repricing convention as input, use full residual duration for 3y, ignore roll there.
def annual(m):
    y=m.shift(-12)
    Y9=(y[130]+2*y[131])/3
    Y29=(y[131]+19*y[132])/20
    g10=yr(m[131],Y9,10)
    g30=yr(m[132],Y29,30)
    a3=yr(m[133],y[133],3,1)
    g3=yr(m[128],y[128],3,1)
    return pd.DataFrame(dict(cash=m[127],g10=g10,g30=g30,dg=g10-m[127],extra=g30-g10,chg10=(y[131]-m[131])*100,dcurve=y['30_10']-m['30_10'],spread=m[135],end=y[135],dsp=y[135]-m[135],cr=a3-g3,ac=a3-m[127],da=(y[133]-m[133])*100,a3=a3)).dropna()
t=annual(m)
print(t[t.index.month==11].round(2))
print('10w30l',t[(t.dg>0)&(t.extra<0)].round(2))
for d in [t,t.loc['2021-12':],t[t.spread>=50],t[(t.spread>=42)&(t.spread<=62)],t[m['10_1'].reindex(t.index)<=50]]:
    print('episodes',len(d),'positive\n',(d>0).sum().to_dict(),'median\n',d.median().round(2).to_dict())
print('risky',t[t.cr<=0].round(2).to_string()[:1250])
yield1,yield3,yield7,yield10,yield30,aaa=b.iloc[-1][[127,128,130,131,132,133]]
y9=(yield7+2*yield10)/3
y29=(yield10+19*yield30)/20
print('today',yield1,yield3,yield7,yield10,yield30,aaa,y9,y29)
for z in [-10,-5,0,3,5,10,11.3,15]:
    g10=yr(yield10,y9+z/100,10)
    g30=yr(yield30,y29+z/100,30)
    print(z,np.round([g10,g30,g10-yield1,g30-g10],4))
print('tests')
for z in [-10,-5,0,3,5,10,11.3,15]:
    g10=yr(yield10,y9+z/100,10)
    eps=np.arange(-15,15,.001)
    i=np.argmin(abs(yr(yield30,y29+(z+eps)/100,30)-g10))
    print('shift 9yr, 29-9 red line',z, round(eps[i],3))
for n in [1,3,5,7,10,30]:
    j={1:127,3:128,5:129,7:130,10:131,30:132}[n]
    print(n,'10/30',b.loc['2026-10-30',j],'12/15',b.iloc[-1][j])
print('decomposition at different dates')
last=b.iloc[-1]
for d in ['2026-10-16','2026-10-23','2026-10-30','2026-11-10','2026-11-13','2026-11-16','2026-11-27','2026-11-30','2026-12-08','2026-12-11']:
    now=b.loc[d]
    sub=(last-now)[[128,133,135,138,140,142,'AA+_AAA','AAA_CD','CD_gov']]
    sub.loc[[128,133,138,140]]*=100
    print(d,sub.round(3).to_dict())
r=m[[116,128,133,135,'AAA_CD','CD_gov','AA+_AAA','10_7']].loc['2024':]
for k in ['CD_gov','AAA_CD','AA+_AAA']:
    print(k, r.sort_values(k,ascending=False).head(5))
print('rates stress, actual cases')
for date in ['2022-10','2022-11','2022-12','2023-01','2023-11','2024-02','2024-03','2024-05','2024-09','2024-12','2025-01','2025-02','2025-09','2026-01']:
    print(date, m.loc[date,[127,128,130,131,132,133,135,116,'AAA_CD','CD_gov','10_7','30_10']].values.round(3))
print('flat/up modest 10 outcomes: 30 and 10 better')
for cond in [t.chg10.between(0,10), t.chg10.between(-10,10), t.chg10.between(-5,5),(t.chg10<-10)]:
    u=t[cond]
    print(len(u), (u.dg>0).sum(),(u.extra>0).sum(), u.extra.median())
for cond in [t.spread.between(42,62),t.spread.between(47,57),t.spread.between(40,65),t.spread.between(42,62)&(t.index.year>=2018)]:
    u=t[cond]
    print('AAA similar',len(u), (u.dsp>0).sum(),(u.cr>0).sum(),(u.ac>0).sum(),u[u.cr<0].index.strftime('%Y-%m').tolist())
print('持有期及利差缓冲')
for h in [1,3,6,12]:
    # Interest accrual approximated with simple prorated carry between coupon dates (D as derivative of price).
    y=aaa/100
    md=sum((i-h/12)*(y+(i==3))/(1+y)**(i-h/12+1) for i in [1,2,3])
    print(h,md,(aaa-yield3)*100*h/12/md)
print('floor')
for h in [1.50,1.55,1.56,1.58,1.60]:
    print(h,yr(yield10,h,10))
print('利差增加26.9基点时一年相对回报', (yr(aaa,aaa+.269,3,1)-yield3))
print('transfer 2026 spread frequency', (b.loc['2024':,'AA+_AAA']>=14.88-1e-6).sum())
print(t.loc[['2021-12-31','2023-09-30','2024-12-31','2025-03-31']])
# 同时改变基准收益率和利差，查找回报持平点。
for dy in [-20,-10,0,10,20,30]:
   deltas=np.linspace(-.2,.8,10001)
   exceed=yr(aaa,aaa+dy/100+deltas,3,1)-yr(yield3,yield3+dy/100,3,1)
   print('gov up',dy,'breakeven increase',deltas[np.argmin(abs(exceed))]*100)
print('monthly gov-linked peaks')
print(b.loc['2026-11-27':,[128,133,135,116,'AA+_AAA','AAA_CD','CD_gov']].round(4))
print('把三年AAA相对国债的利差拆成三段，单位均为基点')
layers=pd.DataFrame({'AAA − 同业存单':b['AAA_CD'],'同业存单 − 一年国债':(b[116]-b[127])*100,'三年减一年国债':(b[128]-b[127])*100,'AAA − 一年国债':(b[133]-b[127])*100,'AAA − 三年国债':b[135]}).loc['2024':].dropna().round(5)
assert np.allclose(layers.iloc[:,0]+layers.iloc[:,1]-layers.iloc[:,2],layers.iloc[:,4])
print(layers.loc[['2026-10-30','2026-11-27','2026-11-30','2026-12-08','2026-12-15']])
print(len(layers),layers.median().to_dict(),layers.rank(method="max",pct=True).iloc[-1].to_dict())
print('利差历史和纯曲线平坦的样本')
tm=t.join(m['10_1']).join(((m[128]-m[127])*100).rename('slope'))
for high in [1,2,3,5,10]:
    r=tm[tm.slope<=high]
    print(high,len(r),sum(r.dsp<0),sum(r.cr>0),r.dsp.median(),r.index.strftime('%Y-%m').tolist()[:15])
print('一年期判定值（现金固定1.08%）')
grid=np.arange(1.45,1.95,.000001)
for pv,mat,f,hurdle in [(aaa,3,1,1.08),(aaa,3,1,yield3),(yield10,10,2,1.08)]:
    endpoint=grid[np.argmin(abs(yr(pv,grid,mat,f)-hurdle))]
    print(pv,mat,hurdle,endpoint,'较起点上行bp',(endpoint-pv)*100)
