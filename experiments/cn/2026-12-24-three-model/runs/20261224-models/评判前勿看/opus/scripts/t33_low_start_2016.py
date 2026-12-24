# 补充：2016 年低位起点（历史不足三年，用已有历史计分位）的十年期 vs 现金
from load import *
import numpy as np
src=open('t23_base_rates.py',encoding='utf-8').read().split("rows=[]")[0].split("from load import *")[1].replace("print(Y.index.min(),Y.index.max(),len(Y))","")
exec(src)
rows=[]; dates=Y.index
for d in dates[::5]:
    e=d+pd.DateOffset(years=1)
    if e>dates[-1]: break
    c1=Y.loc[:e].iloc[-1]; c0=Y.loc[d]; h=Y.loc[d-pd.DateOffset(years=3):d,10]
    rows.append((d,hold(10,c0[10],c1)-c0[1],(h<=c0[10]).mean(),len(h),c0[10],(c1[10]-c0[10])*100))
R=pd.DataFrame(rows,columns=['d','x','pct','n','y','f']).set_index('d')
for m in (60,120,240):
    q=R[(R.n>=m)&(R.pct<=.05)]; z=q[q.index.year==2016]
    print('最少历史',m,'n',len(q),'胜率',round((q.x>0).mean(),2),'2016年起点',len(z),'胜率',round((z.x>0).mean(),2) if len(z) else None)
