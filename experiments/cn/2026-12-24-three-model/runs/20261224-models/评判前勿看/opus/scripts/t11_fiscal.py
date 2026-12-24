from load import *
R=S('S067');E=S('S069');GR=S('S070');GE=S('S072');L=S('S074')
gR=S('S068');gE=S('S061');gGR=S('S071');gGE=S('S073');gL=S('S075')
d=pd.DataFrame({'R':R,'E':E,'GR':GR,'GE':GE,'L':L,'gR':gR,'gE':gE,'gGR':gGR,'gGE':gGE,'gL':gL})
for m in ['2025-10-31','2025-12-31','2026-06-30','2026-09-30','2026-10-31']:
    x=d.loc[m]; 
    b={k:x[k]/(1+x['g'+k]/100) for k in ['R','E','GR','GE','L']}
    print(m,{k:round(x[k]) for k in ['R','E','GR','GE','L']},'可比基数',{k:round(v) for k,v in b.items()})
    df=lambda q:(q['E']+q['GE']-q['R']-q['GR'])
    print('   两本账赤字 本期',round(df(x)),'上年同期(反推)',round(df(b)),'变化',round(df(x)-df(b)),' 收入变化',round(x['R']+x['GR']-b['R']-b['GR']),'支出变化',round(x['E']+x['GE']-b['E']-b['GE']))
    try:
        y=d.loc[str(int(m[:4])-1)+m[4:]]; print('   两本账赤字 上年公布',round(df(y)),'变化',round(df(x)-df(y)))
    except Exception as e: pass
# 单月
def mon(s):
    o=s.copy()
    for t in s.index:
        if t.month>2:
            p=(t-pd.offsets.MonthEnd(1)); 
            o[t]=s[t]-s.get(p,np.nan)
    return o
M=pd.DataFrame({k:mon(d[k]) for k in ['R','E','GR','GE','L']}); M['def']=M.E+M.GE-M.R-M.GR; M['sp']=M.E+M.GE; M['rev']=M.R+M.GR
yy=M.copy(); 
out=pd.DataFrame({'赤字':M['def'],'支出':M['sp'],'收入':M['rev']})
out['赤字同比变化']=out['赤字']-out['赤字'].shift(11 if False else 0).reindex(out.index)*0
z=out.copy(); z.index=pd.PeriodIndex(z.index,freq='M')
for c in ['赤字','支出','收入']:
    z[c+'_yoyΔ']=[z[c][p]-z[c].get(p-12,np.nan) for p in z.index]
print(z.round(0).to_string())
