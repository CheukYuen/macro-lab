from load import *; from ols import ols
pe_d=S('S171');dy_d=S('S172');pe3=S('S173');dy3=S('S174');pek=S('S175');dyk=S('S176')
D=pd.DataFrame({'pe_d':pe_d,'dy_d':dy_d,'pe3':pe3,'dy3':dy3,'pek':pek,'dyk':dyk})
D['pe_ratio']=D.pe_d/D.pe3; D['dy_gap']=D.dy_d-D.dy3; D['pek_ratio']=D.pek/D.pe3
csi=eom(S('S149'));div=eom(tr('H00922'));star=eom(tr('000688CNY01'))
f=lambda s,h: s.shift(-h)/s-1
D['rel12']=((f(div,12)-f(csi,12))*100).reindex(D.index); D['rel6']=((f(div,6)-f(csi,6))*100).reindex(D.index)
D['srel12']=((f(star,12)-f(csi,12))*100).reindex(D.index)
D['past6']=((div/div.shift(6)-csi/csi.shift(6))*100).reindex(D.index)
D['csi12']=(f(csi,12)*100).reindex(D.index)
print(D['2025-06':].round(2).to_string())
for c in ['pe_ratio','dy_gap','pe_d','dy_d','pek_ratio','pek']:
    print(c,'当前',round(D[c].iloc[-1],3),'分位',round((D[c]<=D[c].iloc[-1]).mean()*100),'min',round(D[c].min(),2),'max',round(D[c].max(),2))
print(D[['pe_ratio','dy_gap','past6','rel12','rel6','csi12']].corr().round(2).to_string())
print(D[['pek_ratio','srel12']].corr().round(2))
# 过去6个月红利跑赢>=12个点之后
x=pd.DataFrame({'p6':(div/div.shift(6)-csi/csi.shift(6))*100,'n3':(f(div,3)-f(csi,3))*100,'n6':(f(div,6)-f(csi,6))*100,'n12':(f(div,12)-f(csi,12))*100,'c12':f(csi,12)*100,'c6p':(csi/csi.shift(6)-1)*100})
print(x[x.p6>=12].round(1).to_string())
