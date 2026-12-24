# 恒指(人民币)相对沪深300价格：12个月相对收益与起点/同期变量
from load import *
from ols import ols
h=S('S191'); f=S('S198'); c=S('S151'); ust=S('S201'); tips=S('S200'); b=S('S214')
hk=(eom(h)*eom(f)); m=pd.DataFrame({'h':hk,'c':eom(c),'fx':eom(f),'ust':eom(ust),'tips':eom(tips)})
r=(m.shift(-12)/m-1)*100
rel=(r['h']-r['c']).rename('rel')
x=pd.DataFrame({'rel':rel,'c':r['c'],'fx':r['fx'],'dust':(m.ust.shift(-12)-m.ust)*100,'dtips':(m.tips.shift(-12)-m.tips)*100,'past12':((m.h/m.h.shift(12)-m.c/m.c.shift(12))*100)}).dropna()
print(len(x),x.index.min(),x.index.max()); print(x.corr().round(2).to_string())
t,r2,n=ols(x.rel,x[['c','fx','dust']]); print(round(r2,2),n); print(t.round(2))
print('P(rel>0)',(x.rel>0).mean().round(2),'均值',x.rel.mean().round(1),'年跑赢>0 when past12<-3:',(x[x.past12<-3].rel>0).mean().round(2),len(x[x.past12<-3]))
y=x.copy(); y['rel']=y.rel.round(1); print(y.iloc[::6].round(1).to_string())
# 比价位置
ratio=(m.h/m.c).dropna(); print('恒指/300 比价 分位', (ratio<=ratio.iloc[-1]).mean().round(2), ratio.iloc[-1].round(3), ratio.min().round(3), ratio.max().round(3))
