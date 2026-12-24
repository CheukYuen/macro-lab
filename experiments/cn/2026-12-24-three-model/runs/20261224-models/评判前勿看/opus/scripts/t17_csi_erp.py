from load import *
pe=S('S163');dy=S('S164');y=S('S131').reindex(pe.index).ffill();csi=S('S149');px=S('S151')
E=pd.DataFrame({'pe':pe,'dy':dy,'erp':100/pe-y,'dyg':dy-y,'px':px,'tr':csi}).dropna(subset=['pe'])
h=242
E['f12']=(E.tr.shift(-h)/E.tr-1)*100; E['fp12']=(E.px.shift(-h)/E.px-1)*100
E['f3']=(E.tr.shift(-60)/E.tr-1)*100
print('当前',E.iloc[-1].round(2).to_dict())
E['b']=pd.cut(E['dyg'],[-2,-0.5,0,0.5,1.0,1.3,3]); 
print(E.dropna(subset=['f12']).groupby('b',observed=True)[['f12','f3']].agg(['count','mean','min','max']).round(1).to_string())
E['b2']=pd.cut(E['erp'],[0,4,5,5.5,6,6.5,8]); print(E.dropna(subset=['f12']).groupby('b2',observed=True)[['f12','f3']].agg(['count','mean','min','max']).round(1).to_string())
# 长样本：沪深300 全收益，过去6个月跌幅>=15% 后 3/12 个月
t=eom(S('S149')); r6=(t/t.shift(6)-1)*100
x=pd.DataFrame({'r6':r6,'n3':(t.shift(-3)/t-1)*100,'n6':(t.shift(-6)/t-1)*100,'n12':(t.shift(-12)/t-1)*100})
print(x[x.r6<=-15].round(1).to_string())
print('全样本12个月>1.08%的比例',round((x.n12.dropna()>1.08).mean()*100), 'n',x.n12.dropna().shape[0])
