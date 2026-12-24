from load import *
# PPI 见顶后 3/6/12 个月各资产表现。PPI 顶点：2017-02(7.8)、2018-06(4.7)、2021-10(13.5) 为公开历史值；2026-10(5.7) 为本次
csi=eom(S('S149')); div=eom(tr('H00922')); star=eom(tr('000688CNY01')); hsi=eom(S('S191')); fx=eom(S('S198'))
y10=eom(S('S131')); y30=eom(S('S132')); y1=eom(S('S127')); aaa=eom(S('S135')); gold=eom(S('S218')); cu=eom(S('S210')); oil=eom(S('S214'))
def rr(s,d,h):
    d=pd.Timestamp(d); e=(d+pd.offsets.MonthEnd(h))
    if e>s.index[-1]: return np.nan
    return (s[e]/s[d]-1)*100
def dd(s,d,h):
    d=pd.Timestamp(d); e=(d+pd.offsets.MonthEnd(h))
    if e>s.index[-1]: return np.nan
    return (s[e]-s[d])*100
rows=[]
for p in ['2017-02-28','2018-06-30','2021-10-31']:
    for h in (3,6,12):
        rows.append([p,h,rr(csi,p,h),rr(div,p,h),rr(div,p,h)-rr(csi,p,h),(rr(star,p,h)-rr(csi,p,h)) if p>'2020' else np.nan,dd(y10,p,h),dd(y30,p,h),dd(y30,p,h)-dd(y10,p,h),dd(y1,p,h),(aaa[pd.Timestamp(p)+pd.offsets.MonthEnd(h)]-aaa[pd.Timestamp(p)]),rr(gold,p,h),rr(cu,p,h),rr(oil,p,h)])
print(pd.DataFrame(rows,columns=['PPI顶','月','CSI300TR','红利TR','红利-300','科创-300','10y bp','30y bp','30-10 bp','1y bp','AAA利差bp','沪金','沪铜','布油现货']).round(1).to_string())
