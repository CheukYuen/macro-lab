from load import *
sp=S('S135').dropna(); a=S('S133'); g=S('S128')
rows=[]
for yr in range(2016,2026):
    d=f'{yr}-12-15'; 
    r=[yr,asof(sp,f'{yr}-10-31'),asof(sp,d)]
    for e in (f'{yr+1}-01-31',f'{yr+1}-03-15',f'{yr+1}-06-15',f'{yr+1}-12-15'):
        r.append(asof(sp,e)-asof(sp,d) if pd.Timestamp(e)<=sp.index[-1] else np.nan)
    r.append((asof(a,f'{yr+1}-03-15')-asof(a,d))*100)
    rows.append(r)
print(pd.DataFrame(rows,columns=['年','10-31利差','12-15利差','→1月末','→3-15','→6-15','→次年12-15','AAA收益率→3-15']).round(1).to_string())
# 分解 10-30 以来
for a0,b0 in [('2026-10-30','2026-11-27'),('2026-11-27','2026-12-15'),('2026-10-30','2026-12-15')]:
    print(a0,b0,'AAA收益率变动bp',round((asof(a,b0)-asof(a,a0))*100,1),'3年国债变动bp',round((asof(g,b0)-asof(g,a0))*100,1),'利差变动',round(asof(sp,b0)-asof(sp,a0),1))
n=S('S116');print('AAA3y-NCD1y bp',round((asof(a,'2026-12-15')-asof(n,'2026-12-15'))*100,1),'10-30',round((asof(a,'2026-10-30')-asof(n,'2026-10-30'))*100,1))
# 两类走阔事件：触发日前20日 AAA 收益率上行 vs 国债下行主导，之后 120/245 日利差
D=pd.DataFrame({'sp':sp,'a':a.reindex(sp.index).ffill(),'g':g.reindex(sp.index).ffill()})
D['d']=D.sp-D.sp.shift(30); D['da']=(D.a-D.a.shift(30))*100; D['dg']=(D.g-D.g.shift(30))*100
x=D[D.d>=12].copy(); x['type']=np.where(x.da>=6,'信用卖出(AAA上行)','国债稀缺(AAA不动/下行)')
for h in (60,120,245): x[f'f{h}']=(D.sp.shift(-h)-D.sp).reindex(x.index)
print(x.groupby('type')[['f60','f120','f245']].agg(['count','mean','median']).round(1).to_string())
x['ym']=x.index.to_period('Q'); print(x.groupby(['type','ym'])['f245'].agg(['count','mean']).round(1).to_string())
# 资产持有到 12 个月：AAA 对国债相对回报 = 起始利差 - 2.0*(利差变动) 近似（剩余久期约1.94）
D['rel']=(D.sp/100-1.94*(D.sp.shift(-245)-D.sp)/100)
z=D.dropna(subset=['rel']); print('全样本 AAA 跑赢国债比例',round((z.rel>0).mean()*100,1)); 
zz=z[(z.sp>45)&(z.sp<60)]; print('起始利差45-60bp 跑赢比例',round((zz.rel>0).mean()*100,1),'n',len(zz),'均值%',round(zz.rel.mean(),2))
z21=z['2019':]; zz=z21[(z21.sp>45)&(z21.sp<60)]; print('2019年以来 45-60bp 跑赢比例',round((zz.rel>0).mean()*100,1),'n',len(zz),'均值%',round(zz.rel.mean(),2)); print('2019以来全体',round((z21.rel>0).mean()*100,1))
