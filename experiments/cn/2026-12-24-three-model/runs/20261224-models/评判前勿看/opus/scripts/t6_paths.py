from load import *
ids={'csi':'S151','star':'S157','div':'S155','hsi':'S191','spx':'S192','gold':'S218','cu':'S211','brent':'S207','nh':'S212','vix':'S144','cny':'S194','dxy':'S206','tips':'S200','cgb10':'S131','mg':'S145'}
d=pd.DataFrame({k:S(v) for k,v in ids.items()})
w=d['2026-01-01':].resample('W-FRI').last()
print(w.round(2).to_string())
# 各资产 2025-06 以来高点与回撤
for k in ['csi','star','div','hsi','spx','gold','cu','brent','nh']:
    s=d[k]['2025-06':].dropna(); p=s.idxmax(); print(k,'peak',p.date(),round(s.max(),1),'last',round(s.iloc[-1],1),'from peak %',round((s.iloc[-1]/s.max()-1)*100,1),'low after',s[p:].idxmin().date(),round(s[p:].min(),1))
