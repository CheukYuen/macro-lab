import csv,re,math
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parents[7]; P=R/'experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack/series'; G=R/'experiments/cross/2026-12-15-source-check/reports'
D=defaultdict(dict)
for f in P.glob('*.csv'):
    if f.name.startswith('11'): continue
    for r in csv.DictReader(f.open(encoding='utf-8-sig')):
        if r['数值'] not in('','.'): D[r['series_id']][r['期标']]=float(r['数值']); D[r['指标']+'|'+r['来源']]=D[r['series_id']]
def s(n):
    h=[k for k in D if k.startswith(n+'|')]; assert len(h)==1,(n,h); return D[h[0]]
panel=(R/'experiments/cn/2026-12-24-three-model/reports/宏观面板-台账.md').read_text()
I={}
for l in panel.split('行业,营业收入（亿元）')[1].split('```')[0].split('\n')[1:]:
    if l:
        n,a,b,p,q=l.split(','); I[n]=(float(a),float(b),float(p),None if '亏损' in q else float(q))
T=I.pop('总计'); r0=lambda x:x[0]/(1+x[1]/100); p0=lambda x:x[2]/(1+x[3]/100)
tot0=p0(T); base={n:p0(v) for n,v in I.items() if v[3] is not None}; oil='石油、煤炭及其他燃料加工业'; base[oil]=tot0-sum(base.values())
inc=T[2]-tot0
def grp(ns):
    rv=sum(I[n][0] for n in ns); rb=sum(r0(I[n]) for n in ns); pf=sum(I[n][2] for n in ns); pb=sum(base[n] for n in ns)
    return dict(rev=rv,share=rv/T[0]*100,revg=(rv/rb-1)*100,prof=pf,d=pf-pb,g=(pf/pb-1)*100,m=pf/rv*100,m0=pb/rb*100,incshare=(pf-pb)/inc*100)
f=lambda d:{k:round(v,2) for k,v in d.items()}
print('增量',round(inc,1),'燃料基数',round(base[oil],1),'利润下降行业数',sum(I[n][2]<base[n] for n in I))
el='计算机、通信和其他电子设备制造业'
up7=['煤炭开采和洗选业','石油和天然气开采业','有色金属矿采选业','有色金属冶炼和压延加工业','化学原料和化学制品制造业','化学纤维制造业',oil]
print('8行业',f(grp([el]+up7)));print('电子',f(grp([el])));print('7上游',f(grp(up7)));print('33',f(grp([n for n in I if n not in [el]+up7])))
up10=['煤炭开采和洗选业','石油和天然气开采业','黑色金属矿采选业','有色金属矿采选业',oil,'化学原料和化学制品制造业','化学纤维制造业','非金属矿物制品业','黑色金属冶炼和压延加工业','有色金属冶炼和压延加工业']
print('上游10',f(grp(up10)));print('付款方',f(grp([n for n in I if n not in up10+[el,'医药制造业']])))
eq7=['金属制品业','通用设备制造业','专用设备制造业','汽车制造业','铁路、船舶、航空航天和其他运输设备制造业','电气机械和器材制造业','仪器仪表制造业']
print('装备7',f(grp(eq7)));print('装备8',f(grp(eq7+[el])));print('去汽车电气',f(grp([n for n in eq7 if n[:2] not in('汽车','电气')])))
for n in ('汽车制造业','电气机械和器材制造业','电力、热力生产和供应业'): print(n,round(I[n][2]-base[n],1))
# 财政
g=lambda n:s(n); gi,ge,fi,fe=[s(x) for x in('一般公共预算收入累计','一般公共预算支出累计','政府性基金预算收入累计','政府性基金预算支出累计')]
m='2026-10'; dfc=ge[m]+fe[m]-gi[m]-fi[m]; print('赤字26',dfc,'25发布',[ge['2025-10']+fe['2025-10']-gi['2025-10']-fi['2025-10']])
adj=lambda x,n: x[m]/(1+s(n+'累计同比')[m]/100)
print('赤字25反推',adj(ge,'一般公共预算支出')+adj(fe,'政府性基金预算支出')-adj(gi,'一般公共预算收入')-adj(fi,'政府性基金预算收入'))
gb=s('社融 · 政府债券净融资'); net=lambda y:sum(gb[f'{y}-{k:02d}'] for k in range(1,11)); print('政府债1-10',{y:net(y) for y in(2024,2025,2026)},'缺口',net(2026)-dfc,net(2025)-(ge['2025-10']+fe['2025-10']-gi['2025-10']-fi['2025-10']),net(2024)-(ge['2024-10']+fe['2024-10']-gi['2024-10']-fi['2024-10']))
# PPI翘尾
ppi=s('PPI环比'); 
for last in(0,-.3):
    x={k:ppi[f'2026-{k:02d}'] for k in range(1,12)}; x[12]=last
    print('翘尾',last,{j:round((math.prod(1+x[k]/100 for k in range(j+1,13))-1)*100,2) for j in(1,4,5,10)})
hh=s('新增人民币贷款 · 居民户中长期'); print('居民中长10+11',{y:hh[f'{y}-10']+hh[f'{y}-11'] for y in range(2021,2027)},{y:(hh[f'{y}-10'],hh[f'{y}-11']) for y in(2026,)})
# 贸易
t={(r['商品'],r['期标']):r for r in csv.DictReader((G/'补充-gap2.商品量价.csv').open(encoding='utf-8-sig'))}
print({k[0] for k in t})
# 融资与利率
tsf=s('社会融资规模增量'); y10=s('国债收益率 10Y'); 
def prev(m,k): y,n=divmod(int(m[:4])*12+int(m[5:])-1-k,12); return f'{y}-{n+1:02d}'
pv={k:tsf[k]-gb[k] for k in tsf if k in gb}; r12=lambda x,m:sum(x[prev(m,k)] for k in range(12))
me={}
for d,v in sorted(y10.items()): me[d[:7]]=v
A=[];mm='2026-11'
for k in range(60):
    q=prev(mm,k); A.append(((r12(pv,q)-r12(pv,prev(q,12)))/1e4,(me[q]-me[prev(q,12)])*100,(r12(gb,q)-r12(gb,prev(q,12)))/1e4))
neg=[a for a in A if a[0]<0]; pos=[a for a in A if a[0]>=0]
av=lambda x:sum(x)/len(x)
print('减少',len(neg),sum(a[1]>5 for a in neg),av([a[1] for a in neg]),'增多',len(pos),sum(a[1]>5 for a in pos),av([a[1] for a in pos]),'>11',sum(a[1]>11 for a in pos))
def ols(x,y): mx,my=av(x),av(y); sxy=sum((a-mx)*(b-my) for a,b in zip(x,y)); sxx=sum((a-mx)**2 for a in x); syy=sum((b-my)**2 for b in y); return sxy/sxx,sxy*sxy/sxx/syy
print('回归',ols([a[0] for a in A],[a[1] for a in A]),'政府',ols([a[2] for a in A],[a[1] for a in A]))
print('======= 第二组')
from statistics import median
v=lambda c,m,k:float(t[c,m][k] or 0)
IC='集成电路';PC='自动数据处理设备及其零部件'
def ytd(c,y):
    if (c,f'{y}-01至02') in t: return v(c,f'{y}-01至02','金额_亿美元')+sum(v(c,f'{y}-{k:02d}','金额_亿美元') for k in range(3,12))
    return sum(v(c,f'{y}-{k:02d}','金额_亿美元') for k in range(1,12))
a={(c+d,y):ytd(c+d,y) for c in(IC,PC) for d in('出口','进口') for y in(2025,2026)}
print({k:round(x,1) for k,x in a.items()})
for y in(2025,2026): print(y,'两项净额',round(a[IC+'出口',y]+a[PC+'出口',y]-a[IC+'进口',y]-a[PC+'进口',y],1))
print('出口增量',a[IC+'出口',2026]+a[PC+'出口',2026]-a[IC+'出口',2025]-a[PC+'出口',2025],'进口增量',a[IC+'进口',2026]+a[PC+'进口',2026]-a[IC+'进口',2025]-a[PC+'进口',2025])
q=lambda y:sum(v(IC+'出口',f'{y}-{k:02d}','数量_亿个') for k in range(1,12)); print('IC量',(q(2026)/q(2025)-1)*100,'额',(a[IC+'出口',2026]/a[IC+'出口',2025]-1)*100)
def at(x,d): return x[max(k for k in x if k<=d)]
aaa,g3,g1,g10,g30,g7=[s(n) for n in('中债3年AAA中短票收益率','国债收益率 3Y','国债收益率 1Y','国债收益率 10Y','国债收益率 30Y','国债收益率 7Y')]
for d in('2026-10-30','2026-11-27','2026-12-04','2026-12-08','2026-12-15'): print(d,round(at(aaa,d),4),round(at(g3,d),4),round((at(aaa,d)-at(g3,d))*100,2))
print('7Y,10Y,1Y',at(g7,'2026-12-15'),at(g10,'2026-12-15'),at(g1,'2026-12-15'),'去年底',at(g10,'2025-12-31'),'10-7分位',sum((g10[k]-g7[k])<=(at(g10,'2026-12-15')-at(g7,'2026-12-15')) for k in g10 if k in g7)/len([k for k in g10 if k in g7]))
# AAA 一年持有：利差 45-60bp
import datetime as dt
def yr(d,n=1): x=dt.date.fromisoformat(d); 
def p3(y0,y2,yrs=2): return y0/100+sum((y0/100)/(1+y2/100)**k for k in range(1,yrs+1))+1/(1+y2/100)**yrs-1
def later(d): x=dt.date.fromisoformat(d); return (x.replace(year=x.year+1) if not(x.month==2 and x.day==29) else dt.date(x.year+1,2,28)).isoformat()
win=defaultdict(lambda:[0,0]); n50=[0,0]; end=max(g3)
for d in sorted(aaa):
    if d not in g3: continue
    e=later(d)
    if e>end: continue
    s0=(aaa[d]-g3[d])*100; w=p3(aaa[d],at(aaa,e))-p3(g3[d],at(g3,e))
    if 45<=s0<=60: win['2016' if d<'2017' else ('17-18' if d<'2019' else '19+')][0]+=1; win['2016' if d<'2017' else ('17-18' if d<'2019' else '19+')][1]+=w>0
    if s0>=50 and d<'2026': n50[0]+=1; n50[1]+=((at(aaa,e)-at(g3,e))*100-s0)>26.9
print(dict(win),'≥50',n50,n50[1]/n50[0])
# 30-10 十八个窗口
sp={}
for d in sorted(g30): sp[d[:7]]=(g30[d]-g10[d])*100
W=[]
for k in range(18):
    m0=prev('2025-12',k); m1=prev(m0,-12); W.append((m0,round((sp[m1] if m1!='2026-12' else sp['2026-12'])-sp[m0],1)))
print(W)
gd=s('沪深300收盘'); 
nf=s('美国非农就业人数季调水平'); print('非农6-11均',(nf['2026-11']-nf['2026-05'])/6,'近3月',(nf['2026-11']-nf['2026-08'])/3)
bk=s('布伦特原油期货收盘') if any(k.startswith('布伦特原油期货收盘|') for k in D) else None
print([k for k in D if '布' in k or '铜' in k or '金' in k][:14])
