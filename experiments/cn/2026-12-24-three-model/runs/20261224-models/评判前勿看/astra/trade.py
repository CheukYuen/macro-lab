from common import *
import re,html
customs=X.parent/'runs/20261224-gap2/raw/customs'
def rows(f):
    source=f.read_text()
    pub=re.search(r'atcl-date">(.*?)<',source)[1]
    assert pub.replace('/','-')<='2026-12-16'
    for row in re.findall(r'<tr[^>]*>([\s\S]*?)</tr>',source):
        s=[re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]*>','',x))).strip() for x in re.findall(r'<td[^>]*>([\s\S]*?)</td>', row)]
        if len(s)==10:
            yield [f.stem,pub,*s[:2],*[pd.to_numeric(x.replace(',',''),errors='coerce') for x in s[2:]]]
x=pd.DataFrame([row for fname in sorted(customs.glob('*.html')) for row in rows(fname)],columns='id pub type unit q a qcum acum q0 a0 dyq dya'.split())
x['ym']=x.id.str[-7:]
assert x.pub.str.len().min()==10
for typ in ['Copper ores','Unwrought copper','Crude petroleum','Electronic integrated','Automatic data']:
    o=x[x.type.str.lower().str.startswith(typ.lower())&x.id.str.startswith('import')].set_index('ym').sort_index()
    print(typ)
    print(o.loc[[m for m in o.index if m[-2:]=='11' or m>='2026-08'],['pub','unit','q','a','qcum','q0','acum','a0','dyq','dya']])
    for yr in [2024,2025,2026]:
        p=o.loc[str(yr)+'-09':str(yr)+'-11']
        if not p.empty: print(yr, p.pub.tolist(),p.q.sum(min_count=1),p.a.sum(min_count=1))
def mech(side):
    q=x[x.id.eq(side+'-2026-11')].set_index('type')[['acum','a0']]/100
    rem=q.loc['Mechanical and electrical products *']
    elec=q.loc[['Electronic integrated circuits','Automatic data processing machines and parts thereof']].sum()
    auto=q.loc[q.index.str.startswith('Motor vehicles')].sum()
    df=pd.DataFrame(dict(mech=rem,two=elec,ex=rem-elec,noauto=rem-elec-auto,car=auto,IC=q.loc['Electronic integrated circuits'],PC=q.loc['Automatic data processing machines and parts thereof'])).T
    return df
for g in [mech('export'),mech('import'),mech('export')-mech('import')]:
    print(g.assign(d=g.acum-g.a0,pct=100*(g.acum/g.a0-1)))
xv=pd.read_csv(X/'补充-gap2.商品量价.csv')
chi=xv[xv.商品.str.startswith('集成')].pivot(index='期标',columns='商品',values=['金额_亿美元','数量_亿个'])
chi.columns=['ex','im','exq','imq']
for f in [('01','11'),('09','11'),('06','08')]:
    part=chi[(chi.index.str[-2:]>=f[0])&(chi.index.str[-2:]<=f[1])]
    y=part.groupby(part.index.str[:4]).sum()
    y=y.assign(exp=y.ex/y.exq,imp=y.im/y.imq,net=y.ex-y.im)
    print(f,y, (y.pct_change()*100).round(1))
p=pd.read_csv(X/'补充-gap2.出口指数.csv',index_col=0)
print('export annual average price, volume (YoY indices MEAN, not cumulative)',p.groupby(p.index.str[:4]).mean(),p.nlargest(5,p.columns[0]))
print('same month october', p[p.index.str.endswith('-10')])
print('9-11月按8月与11月的各自累计表差分，两期可比基数可能修订')
for t in ['Copper ores','Unwrought copper','Crude petroleum','Electronic integrated']:
    k=x[x.type.str.startswith(t)&x.id.str.startswith('import-2026')].set_index('ym')
    assert k.loc['2026-11','unit']==k.loc['2026-08','unit']
    r=k.loc['2026-11',['qcum','q0']]-k.loc['2026-08',['qcum','q0']]
    print(t,r.values,(r.qcum/r.q0-1)*100)
print('海关同表出口累计量价')
print(x[(x.id=='export-2026-11') & x.type.str.startswith(('Mobile phones','Electric appliances','Electronic integrated','Motor vehicles'))][['type','qcum','q0','acum','a0','dyq','dya']])
k=x[(x.id=='export-2026-11')&(x.type.str.startswith('Motor vehicles'))].iloc[0]
print('美元单位货值',k.acum/k.qcum*100,(k.acum/k.qcum/(k.a0/k.q0)-1)*100)
for s in ['export','import']:
    k=x[(x.id==s+'-2026-11')&(x.type.str.startswith('Electronic integrated'))].iloc[0]
    print('芯片', s,k.acum/k.qcum/100,(k.acum/k.qcum/(k.a0/k.q0)-1)*100)
