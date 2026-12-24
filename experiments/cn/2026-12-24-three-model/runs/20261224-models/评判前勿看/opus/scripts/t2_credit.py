from load import *
a=S('S133'); g=S('S128'); sp=S('S135')  # bp
sp=sp.dropna(); g=g.reindex(sp.index).ffill(); a=a.reindex(sp.index).ffill()
print('中债3年AAA利差 描述', sp.describe().round(1).to_dict())
# 事件：20个交易日内利差走阔>=15bp 的首日（冷却120日）
ch=sp-sp.shift(20)
ev=[];last=None
for d,v in ch.dropna().items():
    if v>=15 and (last is None or (d-last).days>120):
        ev.append(d); last=d
rows=[]
for d in ev:
    i=sp.index.get_loc(d)
    f=lambda s,k: s.iloc[i+k] if i+k<len(s) else np.nan
    # 走阔中 AAA 收益率与国债收益率各贡献
    da=(a.iloc[i]-a.iloc[i-20])*100; dg=(g.iloc[i]-g.iloc[i-20])*100
    pk=sp.iloc[i:i+120].max(); pkd=sp.iloc[i:i+120].idxmax()
    rows.append([d.date(),round(sp.iloc[i-20],1),round(sp.iloc[i],1),round(da,1),round(dg,1),round(pk,1),pkd.date(),*[round(f(sp,k),1) for k in (60,120,250)]])
print(pd.DataFrame(rows,columns=['触发日','前20日利差','触发利差','AAA收益率变动bp','国债变动bp','120日内峰值','峰值日','+60日','+120日','+250日']).to_string())
# 按起始利差分组，看12个月后利差变化与相对回报
h=245
D=pd.DataFrame({'sp':sp,'fwd':sp.shift(-h)-sp})
D['win']=(D['fwd']<26.9)
D['bucket']=pd.cut(D['sp'],[0,30,40,50,60,70,80,200])
print(D.dropna().groupby('bucket',observed=True)['fwd'].describe()[['count','mean','min','25%','50%','75%','max']].round(1).to_string())
print(D.dropna().groupby('bucket',observed=True)['win'].mean().round(3))
