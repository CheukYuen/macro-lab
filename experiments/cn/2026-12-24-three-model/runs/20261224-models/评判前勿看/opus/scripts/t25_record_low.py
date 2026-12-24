# 条件检验：10年收益率处在过去3年最低5%分位时，未来12个月10年是否仍跑赢现金；以及过去一年已下行≥25bp时
from load import *
import numpy as np
exec(open('t23_base_rates.py').read().split("rows=[]")[0].split("from load import *")[1].replace("print(Y.index.min(),Y.index.max(),len(Y))",""))
rows=[]; dates=Y.index
for d in dates[::5]:
    e=d+pd.DateOffset(years=1)
    if e>dates[-1]: break
    c1=Y.loc[:e].iloc[-1]; c0=Y.loc[d]; h=Y.loc[d-pd.DateOffset(years=3):d,10]
    past=Y.loc[:d-pd.DateOffset(years=1),10]
    rows.append((d,hold(10,c0[10],c1)-c0[1],hold(30,c0[30],c1)-hold(10,c0[10],c1),(h<=c0[10]).mean(),len(h),(c0[10]-past.iloc[-1])*100 if len(past) else np.nan,(c1[10]-c0[10])*100,c0[10]))
R=pd.DataFrame(rows,columns=['d','x10','x30','pct','n','d12','f12','y10']).set_index('d')
R=R[R.n>240]
lo=R[R.pct<=.05]; print('处于3年最低5%:',len(lo),'P(10y>cash)',round((lo.x10>0).mean(),2),'均值',round(lo.x10.mean(),2),'P(30>10)',round((lo.x30>0).mean(),2),'其后12个月收益率变动均值',round(lo.f12.mean(),1))
print(lo.groupby([lo.index.year,lo.index.quarter]).agg(n=('x10','size'),p=('x10',lambda s:(s>0).mean()),x=('x10','mean'),f=('f12','mean'),y=('y10','mean')).round(2).to_string())
q=R[(R.d12<=-25)]; print('过去一年下行>=25bp:',len(q),round((q.x10>0).mean(),2),round(q.x10.mean(),2),round(q.f12.mean(),1))
q=R[(R.d12<=-25)&(R.pct<=.05)]; print('两者同时:',len(q),round((q.x10>0).mean(),2),round(q.x10.mean(),2),round(q.f12.mean(),1))
