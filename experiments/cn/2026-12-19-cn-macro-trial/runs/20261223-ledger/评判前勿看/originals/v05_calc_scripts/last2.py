import sys; sys.path.insert(0,'/tmp/macrolab_calc')
import numpy as np, pandas as pd, dp
L=dp.s('S111'); B=dp.s('S102')
def w(s,y,a,b): 
    x=s[(s.index.year==y)&(s.index.month>=a)&(s.index.month<=b)]; return round(float(x.sum()))
print('企业中长贷/企业债/合计')
for a,b,n in ((11,11,'Nov'),(10,11,'Oct-Nov'),(1,9,'Jan-Sep'),(1,11,'Jan-Nov')):
    for y in (2024,2025,2026): print(n,y,w(L,y,a,b),w(B,y,a,b),w(L,y,a,b)+w(B,y,a,b))
print('基金支出执行率',69746/118662.85,'基金收入',29123/58076.01,'一般预算支出',228042/300100,'一般预算收入',195671/220700)
# 基金支出若全年完成, 11-12月需要
print('基金 11-12月需', 118662.85-69746)
# 华发集团本部(联合资信公告附表) 到期
hf={'2026-12':[4],'2027-01':[10,10],'2027-02':[10],'2027-03':[10,5,7,3],'2027-04':[3,10,5],'2027-06':[10],'2027-07':[10,11,5,5],'2027-10':[10]}
print({k:sum(v) for k,v in hf.items()}, '2027Q1',sum(sum(hf[k]) for k in ('2027-01','2027-02','2027-03')),'2027全年',sum(sum(v) for k,v in hf.items() if k[:4]=='2027'))
# 出口三月均值与基数
for sid in ('S061','S062','S063','S064','S065','S066','S067','S068'):
    try:
        s=dp.s(sid); print(sid, s.iloc[-4:].to_dict())
    except Exception as e: print(sid,e)
c10=dp.s('S132') if False else None
# 直接给定情景的两版对照
P=np.array([.6,.25,.15])
D={'恒指−300':[(0,-3,0),(0,-2,1)],'红利−300':[(-1,12,-14),(-1,11,-14)],'黄金':[(3,12,-10),(3,11,-11)],'沪铜':[(-1,-20,16),(2,-20,16)],'REITs':[(3,-2,-1),(3,-3,-1)]}
for k,v in D.items(): print(k,[(x,round(float(np.dot(x,P)),2)) for x in v])
