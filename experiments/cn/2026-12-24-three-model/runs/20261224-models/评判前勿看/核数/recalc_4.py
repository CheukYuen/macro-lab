from pathlib import Path
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open(Path(__file__).parent/'recalc_2.py').read())
zz_=s('全国新建商品住宅累计销售面积');f1=lambda x,m:x[m]-x[prev(m,1)]
print('新建住宅11月单月',f1(zz_,'2026-11'),f1(zz_,'2025-11'),(f1(zz_,'2026-11')/f1(zz_,'2025-11')-1)*100)
# 股息率差≥1.15 红利一年后相对
E2=list(hq.items()) if 0 else None
F={}
for r in csv.DictReader((G/'补充-gap2.全收益.csv').open(encoding='utf-8-sig')): F.setdefault(r['名称'],{})[r['日期']]=float(r['收盘'])
print({k:(min(v),max(v)) for k,v in F.items()})
hlt=[v for k,v in F.items() if '红利' in k][0];kct=[v for k,v in F.items() if '科创' in k][0]
E='2026-12-15';print('红利全收益半年领先',C(hlt,'2026-06-15',E)-C(ht,'2026-06-15',E),'科创因子',at(kct,E)/at(kct,Y)/(at(kc,E)/at(kc,Y)))
hd=s('沪深300股息率 TTM');sd={d:hd[d]-at(g10,d) for d in hd};ms={}
for d in sorted(sd): ms[d[:7]]=d
S15=[k for k in ms if '2024'<=k<='2025-11' and sd[ms[k]]>=1.15]
print(len(S15),[(k,round(C(hlt,ms[k],later(ms[k]))-C(ht,ms[k],later(ms[k])),1)) for k in S15])
# 沪深300 持有一年跑赢现金频率
dd=sorted(d for d in ht if later(d)<=E);w=[C(ht,d,later(d))>at(g1,d) for d in dd];print('300 vs 现金 日',sum(w)/len(w)*100)
me2={}
for d in dd: me2[d[:7]]=d
w=[C(ht,d,later(d))>at(g1,d) for d in me2.values()];print('月末',sum(w),len(w),sum(w)/len(w)*100)
# 半年跌超15%
z=[(k,round(C(hs,(dt.date.fromisoformat(d)-dt.timedelta(days=182)).isoformat(),d),1),C(ht,d,later(d))>at(g1,d)) for k,d in me2.items() if d>'2016-07-05' and C(hs,(dt.date.fromisoformat(d)-dt.timedelta(days=182)).isoformat(),d)<-15];print('半年<-15',z)
# 债
def hold(y0,y1,N,f=2):
    K=f*(N-1);return y0/100+sum(y0/100/f*(1+y1/100/f)**-k for k in range(1,K+1))+(1+y1/100/f)**-K-1
def solve(y0,N,t,f=2):
    lo,hi=-1,8
    for _ in range(80):
        mm=(lo+hi)/2
        if hold(y0,mm,N,f)>t: lo=mm
        else: hi=mm
    return lo
y9=(g7[E]+2*g10[E])/3;y29=(g10[E]+19*g30[E])/20;cash=g1[E]/100
print('9Y',y9,'10Y持有',hold(g10[E],y9,10),'门槛',solve(g10[E],10,cash),(solve(g10[E],10,cash)-y9)*100,'不计骑乘',(solve(g10[E],10,cash)-g10[E])*100,hold(g10[E],1.5,10))
r10=hold(g10[E],y9,10);print('30持有',hold(g30[E],y29,30),'单边',(solve(g30[E],30,r10)-y29)*100)
lo,hi=0,20
for _ in range(60):
    mm=(lo+hi)/2
    if hold(g30[E],y29+mm/100,30)>hold(g10[E],y9+mm/100,10): lo=mm
    else: hi=mm
print('平行',lo,'+5bp',hold(g10[E],y9+.05,10),hold(g30[E],y29+.05,30))
lo,hi=0,20
for _ in range(60):
    mm=(lo+hi)/2
    if hold(g30[E],y29-.05+mm/100,30)>hold(g10[E],y9-.05,10): lo=mm
    else: hi=mm
print('9Y-5bp时',lo)
r3=hold(g3[E],g3[E],3,1);print('AAA门槛 对国债',(solve(aaa[E],3,r3,1)-aaa[E])*100,'对现金',solve(aaa[E],3,cash,1),(solve(aaa[E],3,cash,1)-aaa[E])*100)
# 10Y历史持有
wd=[d for d in sorted(g10) if later(d)<=E]
def rr(d): e=later(d);y=(at(g7,e)+2*at(g10,e))/3;return hold(g10[d],y,10)>g1[d]/100
ww=[rr(d) for d in wd[::5]];print('10Y胜率',sum(ww)/len(ww)*100,len(ww))
lowd=[]
for d in wd[::5]:
    h=[g10[x] for x in g10 if (dt.date.fromisoformat(d)-dt.timedelta(days=1095)).isoformat()<=x<=d]
    if sum(v<=g10[d] for v in h)/len(h)<=.05: lowd.append(rr(d))
print('低位',sum(lowd)/len(lowd)*100,len(lowd))
# 3Y-1Y<=5bp 月末, 利差42-62月末
bm={}
for d in wd: bm[d[:7]]=d
bb=[d for k,d in bm.items() if k<='2025-11'];print('月末数',len(bb))
sp3=lambda d:(at(aaa,d)-at(g3,d))*100
c1=[d for d in bb if (g3[d]-g1[d])*100<=5];print('≤5bp',len(c1),sum(sp3(later(d))<sp3(d) for d in c1))
c2_=[d for d in bb if 42<=sp3(d)<=62];print('42-62',len(c2_),'走阔',sum(sp3(later(d))>sp3(d) for d in c2_),'胜',sum(hold(aaa[d],at(aaa,later(d)),3,1)>hold(g3[d],at(g3,later(d)),3,1) for d in c2_))
print('2021末起',sp3('2021-12-31'),sp3('2022-12-31'))
def r30(d): e=later(d);return hold(g30[d],(at(g10,e)+19*at(g30,e))/20,30)
def r10f(d): e=later(d);return hold(g10[d],(at(g7,e)+2*at(g10,e))/3,10)
c3=[d for d in bb if (at(g10,later(d))-g10[d])*100<-10];print('10Y下行>10',len(c3),sum(r30(d)>r10f(d) for d in c3));d=bm['2025-03'];print('2025-03',(at(g10,later(d))-g10[d])*100,(r30(d)-r10f(d))*100)
# 月度
M=lambda x:{k:x[max(d for d in x if d[:7]==k)] for k in sorted({d[:7] for d in x})}
R1=lambda x:{k:M_[k]/M_[prev(k,1)]-1 for M_ in [M(x)] for k in M_ if prev(k,1) in M_}
rh,rl_,rk,ra,rt=R1(ht),R1(hlt),R1(kct),R1(au),M(tips);w5=[prev('2026-11',k) for k in range(60)]
dn=[k for k in w5 if R1(hs)[k]<0] if 0 else [k for k in w5 if rh[k]<0];print('300跌月',len(dn),'红利胜',sum(rl_[k]>rh[k] for k in dn),'红利涨',sum(rl_[k]>0 for k in dn))
wst=sorted(w5,key=lambda k:rh[k])[:12];print('最差12月沪金',sum(ra[k] for k in wst)/12*100);ut=[k for k in w5 if rt[k]-rt[prev(k,1)]>=.1-1e-9];print('实际利率升',len(ut),sum(ra[k]>0 for k in ut))
import statistics as st
print('风格相关',st.correlation([rl_[k]-rh[k] for k in w5],[rk[k]-rh[k] for k in w5]))
