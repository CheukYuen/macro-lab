from common import *
import html,re
nbs=X.parent/'runs/20261224-gap2/raw/nbs'
h={}
for f in sorted(nbs.glob('2026-??.html')):
    d=re.sub(r'\s+','',html.unescape(re.sub('<[^>]*>','',f.read_text())))
    dates=re.findall(r'2026.\d\d.\d\d',d)
    r=re.findall(r'(?:新建商品房销售面积|新建商品房销售额|网签面积（见附注6）|待售面积|待售3年以下面积|到位资金|国内贷款|自筹资金|定金及预收款|个人按揭贷款)([0-9]+)(?:亿元|万平方米)，(?:同比)?(下降|增长)([.0-9]+)%',d)[:10]
    assert len(r)==10 and f.stem<="2026-11"
    h[f.stem]=[float(q) for q,sign,y in r]+[(-1 if sign=='下降' else 1)*float(y) for q,sign,y in r]
    print(f.stem,dates[0],len(r))
cols='new sale old unsold recent funds bank own deposits loan'.split()
ht=pd.DataFrame(h,index=cols+['y'+x for x in cols]).T
z=ht[cols]
zz=z/(1+ht[['y'+x for x in cols]].set_axis(cols,axis=1)/100)
z=z.assign(aged=z.unsold-z.recent,tobuyer=z.deposits+z.loan)
zz=zz.assign(aged=zz.unsold-zz.recent,tobuyer=zz.deposits+zz.loan)
print(z, '\n',z.diff(),'\nprior bases est',zz.round(1),'\nyoy amounts',(z-zz).round(1),'\ncomp grow',((z/zz-1)*100).round(2))
print('funds gap contribution %',((zz-z).div(zz.funds-z.funds,axis=0)*100).round(1))
print('11月假定恢复购房人付款，剩余缺口比例',((zz.funds-z.funds)-(zz.tobuyer-z.tobuyer)).iloc[-1]/zz.funds.iloc[-1])
print('stock/sales ratio', ((z.unsold/z.new)/(zz.unsold/zz.new)-1)*100,z.aged/z.unsold,zz.aged/zz.unsold)
print('buyer/sale', z.tobuyer/z.sale,zz.tobuyer/zz.sale,'mortgage/sale',z.loan/z.sale,zz.loan/zz.sale)
print('price levels')
hp=pd.read_csv(next(P.glob('11_*')))
m=hp.loc[hp.series_id=='S050'].pivot(index='城市',columns='期标',values='数值')
y=hp.loc[hp.series_id=='S051'].pivot(index='城市',columns='期标',values='数值')
ff=['北京','上海','广州','深圳']
print(m[["2025-10","2025-11","2026-09","2026-10","2026-11"]].loc[ff])
for yr in range(2021,2027):
    zz1=m[[f'{yr}-{i:02}' for i in (9,10,11)]]
    print(yr, 'no falls last 2, all down last 2/3, compounded up 3, winners:',(zz1.iloc[:,1:]>=0).all(axis=1).sum(),(zz1.iloc[:,1:]<0).all(axis=1).sum(), (zz1<0).all(axis=1).sum(), ((1+zz1/100).prod(axis=1)>1).sum(),','.join(zz1[(zz1.iloc[:,1:]>=0).all(axis=1)].index)[:45])
print('YoY better & monthly losses, speed')
for a in ['2026-09','2026-10']:
    r=(y['2026-11']>y[a])
    print(a,r.sum(),(r&(m['2026-11']<0)).sum(),(r&(m['2026-10']<0)&(m['2026-11']<0)).sum(),(m['2026-11']>m[a]).sum(),(m['2026-11']<m[a]).sum())
a=(m.loc[:,'2026-03':'2026-09']>=0).sum(axis=1)
print('three earlier positive',a[a>=3]); print('zero count',((m.loc[:,'2026-03':]<0).all(axis=1)).sum())
lo=panel(5,[110,111,112])
print('Flows')
for yr in range(2021,2027):
    p=lo.loc[f'{yr}-10':f'{yr}-11']
    print(yr, 'Sep,Oct,Nov,Oct+Nov,Jan-Nov',lo.loc[f'{yr}-09'].tolist(),p.values.tolist(),p.sum().tolist(),lo.loc[f'{yr}-01':f'{yr}-11'].sum().tolist())
sf=panel(5,list(range(96,107)))
for yy in ['2025','2026']:
    t=sf.loc[yy+'-09':yy+'-11']
    print(t,'\n',t.sum().to_dict())
f=panel(4,[67,69,70,72,74,62,66])
for yr in range(2024,2027):
    yf=f.loc[str(yr)+'-10']
    df=yf-f.loc[str(yr)+'-09']
    print(yr, 'Oct month',df.to_dict(),'outlay',df[69]+df[72],'expense-revenue',df[69]+df[72]-df[67]-df[70],'ytd gap',yf[69]+yf[72]-yf[67]-yf[70], 'ytd expenditure',yf[69]+yf[72])
pmi=panel(2,[25,31,33,35,38])
print('PMI',pmi.describe())
print(pmi[pmi[38]<=.6])
print('PMI future')
print(pd.concat([pmi[38],pmi[33].shift(-1).rolling(3).mean().shift(-2).round(2)],axis=1)[pmi[38]<=.6])
