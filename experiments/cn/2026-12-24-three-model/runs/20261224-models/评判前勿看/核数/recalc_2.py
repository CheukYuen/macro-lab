from pathlib import Path
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open(Path(__file__).parent/'recalc_1.py').read())
import datetime as dt
C=lambda n,a,b:(at(n,b)/at(n,a)-1)*100
E='2026-12-15'
def row(l,st,v): print(f'{l:44s} 文中 {st:>16s}  算得 {v if isinstance(v,(str,tuple,list,dict)) else round(v,3)}')
hs=s('沪深300收盘');ht=s('沪深300全收益收盘');kc=s('科创50收盘');hl=s('中证红利收盘');hk=s('恒生指数收盘');sp5=s('标普500收盘');vix=s('标准普尔500波动率指数(VIX)')
cny=s('美元兑人民币在岸即期');cnh=s('美元兑离岸人民币收盘');mid=s('中间价美元兑人民币');au=s('沪金主连收盘');cu=D['沪铜主连收盘|同花顺'];cx=s('COMEX黄金连续期货收盘');bt=D['布伦特原油连续期货收盘|Choice'];dxy=s('美元指数收盘');tips=s('美国10年期通胀保值国债实际收益率');u10=s('美国10年期国债收益率')
Y='2025-12-15'
print('--- 共用市场'); 
row('沪金12月','-18.77',C(au,Y,E));row('COMEX12月','-14.19',C(cx,Y,E));row('USDCNY12月','-5.00',C(cny,Y,E))
mxa=max(au,key=lambda d:au[d] if d>='2025-12' else 0);mxc=max(cx,key=lambda d:cx[d]);row('沪金高点','1-29 1249.12',(mxa,au[mxa],(at(au,E)/au[mxa]-1)*100));row('COMEX高点','1-29 5364.70',(mxc,cx[mxc]))
row('沪深300 12月','-12.3',C(hs,Y,E));row('沪深300全收益12月','-10.3',C(ht,Y,E));row('再投资因子近一年','2.36',((at(ht,E)/at(ht,Y))/(at(hs,E)/at(hs,Y))-1)*100);row('前一年','2.80',((at(ht,Y)/at(ht,'2024-12-15'))/(at(hs,Y)/at(hs,'2024-12-15'))-1)*100)
row('恒指港元','-13.7',C(hk,Y,E));row('恒指人民币','-18',((1+C(hk,Y,E)/100)*(1+C(cny,Y,E)/100)-1)*100)
row('半年跌幅沪深300','逾17',C(hs,'2026-06-15',E));row('半年红利价格领先','18.68/20.45(全收益)',C(hl,'2026-06-15',E)-C(hs,'2026-06-15',E))
for m in('2026-06-30','2026-06-15'): row('300从'+m,'',C(hs,m,E))
row('三季度沪深300/科创','-12.5/-30.7',(C(hs,'2026-06-30','2026-09-30'),C(kc,'2026-06-30','2026-09-30')));row('二季度科创','75.8',C(kc,'2026-03-31','2026-06-30'))
kcm=max((d for d in kc if d>='2026-01'),key=lambda d:kc[d]);hm=max((d for d in hs if d>='2026-01'),key=lambda d:hs[d]);row('300高点回撤','17.2?',(hm,(at(hs,E)/hs[hm]-1)*100))
row('科创近一月领先','5.5',C(kc,'2026-11-15',E)-C(hs,'2026-11-15',E))
row('布油10-30以来','-26.5',C(bt,'2026-10-30',E)); bm=max((d for d in bt if '2026-10-01'<=d<='2026-10-31'),key=lambda d:bt[d]);row('布油10月高点','-29.0',(bm,bt[bm],(at(bt,E)/bt[bm]-1)*100))
row('铜10-30以来','-16.7',C(cu,'2026-10-30',E));cm=max((d for d in cu if '2026-09-01'<=d<='2026-09-30'),key=lambda d:cu[d]);row('铜9月高点','-19.8',(cm,cu[cm],(at(cu,E)/cu[cm]-1)*100));row('铜一个月','-14',C(cu,'2026-11-15',E));row('铜分位16年来','91',sum(x<=at(cu,E) for d,x in cu.items() if d>='2016')/len([d for d in cu if d>='2016'])*100)
row('布油12-15,折人民币','83.36;558',(at(bt,E),at(bt,E)*at(cny,E)));
for q,(a1,b1) in {'Q1':('2026-01-01','2026-03-31'),'Q2':('2026-04-01','2026-06-30'),'1-2月':('2026-01-01','2026-02-27')}.items(): x=[v for d,v in bt.items() if a1<=d<=b1]; row('布油均价'+q,'77.4/96.5/67',sum(x)/len(x))
sm=max((d for d in sp5 if d>='2026'),key=lambda d:sp5[d]);row('标普高点回撤','9月末 -9.9',(sm,(at(sp5,E)/sp5[sm]-1)*100));row('VIX','25.4',at(vix,E))
row('TIPS 2月末,12-14','1.72→2.78',(at(tips,'2026-02-28'),at(tips,E),sum(x<=at(tips,E) for x in tips.values())/len(tips)))
row('美元指数','101.2/104.4/105.8/年初97.1',(at(dxy,'2026-06-30'),at(dxy,'2026-11-30'),at(dxy,E),min((d,x) for d,x in dxy.items() if d>='2026')));row('CNY','6.785/6.653/6.6981/6.989',(at(cny,'2026-06-30'),at(cny,'2026-11-30'),at(cny,E),at(cny,'2025-12-31')))
for d in('2026-10-30','2026-11-30',E): row('在岸减中间价'+d,'-581/-553/-85',(at(cny,d)-at(mid,d))*1e4)
row('CNH-CNY','83',(at(cnh,E)-at(cny,E))*1e4);row('中美10年','-336',(at(g10,'2026-12-14')-at(u10,'2026-12-14'))*100)
cf=s('CFETS人民币汇率指数');row('CFETS','105.9;95.3',(at(cf,E),min((x,d) for d,x in cf.items() if '2025'<=d<'2026')))
al=s('同花顺全A(沪深京)成交额');al2=s('同花顺全A(沪深)成交额');row('全A成交额峰值/12-15','3.29万亿;1.36',(max((x/1e12,d) for d,x in al.items() if d>='2026'),max((x/1e12,d) for d,x in al2.items() if d>='2026'),at(al,E)/1e12,at(al2,E)/1e12,min((x/1e12,d) for d,x in al2.items() if d>='2026')))
rz=s('两融交易额占A股交易额比重');row('两融占比','9.12',(max(rz),at(rz,E),[(d,rz[d]) for d in sorted(rz)[-18:]]))
print('--- 债')
dr=s('DR007');row('DR007','1.28',at(dr,E));cd=s('1年AAA同业存单收益率');row('NCD','1.39',at(cd,E))
A1={d:(aaa[d]-cd[d])*100 for d in aaa if d in cd and d in g3 and d in g1};A2={d:(cd[d]-g1[d])*100 for d in A1};A3={d:(g3[d]-g1[d])*100 for d in A1}
pc=lambda x:sum(v<=x[E] for v in x.values())/len(x)*100
row('三段','21.81/31.21/0.74',(A1[E],A2[E],A3[E],len(A1)));row('中位','20.66/31.72/9.73',(median(A1.values()),median(A2.values()),median(A3.values())));row('第三段分位','2',pc(A3));TT={d:(aaa[d]-g1[d])*100 for d in A1};row('对1年分位','46',pc(TT));SS={d:(aaa[d]-g3[d])*100 for d in A1};row('对3年分位','85',pc(SS))
ap,zz=s('中证3年AA+中短票收益率'),s('中证3年AAA中短票收益率');X={d:(ap[d]-zz[d])*100 for d in ap if d in zz};row('AA+-AAA','3.40/14.85/14.88;715;8',(X['2026-10-30'],X['2026-11-30'],X[E],len(X),sum(v>=X[E]-1e-9 for v in X.values())))
zg=s('中证3年国债收益率');row('中证AAA利差变动','19.69;1.51',(((zz[E]-zg[E])-(zz['2026-10-30']-zg['2026-10-30']))*100,(zz[E]-zz['2026-10-30'])*100))
zs=s('中证3年AAA中短票利差');qs=s('中证3年AA企业债利差');
for d in('2026-10-30','2026-11-30',E): row('AAA利差/AA企业债 '+d,'53→52;78→82;4→30',(zs[d],qs[d],qs[d]-zs[d]))
sprd={d:(g30[d]-g10[d])*100 for d in g30};row('30-10','43.7;年中21;3月53',(sprd[E],min((v,d) for d,v in sprd.items() if '2025'<=d<'2026'),max((v,d) for d,v in sprd.items() if '2026-03'<=d<'2026-04')))
row('2021 10Y','3.14→2.78',(at(g10,'2020-12-31'),at(g10,'2021-12-31')));row('10Y历史最低?','2016来最低',(at(g10,E),min((v,d) for d,v in g10.items())))
row('2017 10Y变化','87',(at(g10,'2017-12-31')-at(g10,'2016-12-31'))*100)
row('24年末1Y;25Q1 10Y','1.08;14bp',(at(g1,'2024-12-31'),(at(g10,'2025-03-31')-at(g10,'2024-12-31'))*100))
gb12=lambda m:r12(gb,m);row('12个月政府/其他变动','-1.4/-2.4;2021 -1.3/-2.1',tuple(round((r12(x,m)-r12(x,prev(m,12)))/1e4,2) for m in('2026-11','2021-12') for x in(gb,pv)))
row('居民中长12月','-1558;1.57万亿',(r12(hh,'2026-11'),r12(hh,'2025-11')));qy=s('新增人民币贷款 · 企(事)业单位中长期');row('企业中长少增','1.05万亿',(r12(qy,'2026-11')-r12(qy,'2025-11'))/1e4);qz=s('社融 · 企业债券增量');row('企业债多增','1万亿',(r12(qz,'2026-11')-r12(qz,'2025-11'))/1e4);row('11月企业债','-314/4145',(qz['2026-11'],qz['2025-11']))
row('企业中长 9;10+11 同比','-200;+4200;3月+4000;1.51',(qy['2026-09']-qy['2025-09'],qy['2026-10']+qy['2026-11']-qy['2025-10']-qy['2025-11'],sum(qy[f'2026-{k:02d}']-qy[f'2025-{k:02d}'] for k in(9,10,11)),sum(qy[f'2026-{k:02d}'] for k in(9,10,11)),qy['2026-11'],qy['2025-11']))
pj=s('新增人民币贷款 · 企(事)业单位票据融资');row('票据10-11同比','-11382',pj['2026-10']+pj['2026-11']-pj['2025-10']-pj['2025-11']);row('企业中长2-9月','3.35万亿',sum(qy[f'2026-{k:02d}'] for k in range(2,10))/1e4)
rl=s('社融 · 人民币贷款增量');row('近3月政府债/贷款同比','+11352/-12422',tuple(sum(x[f'2026-{k:02d}']-x[f'2025-{k:02d}'] for k in(9,10,11)) for x in(gb,rl)))
hy=s('住户中长期贷款余额');ey=s('企事业单位中长期贷款余额');row('住户中长余额同比','-0.05/-0.25',tuple((hy[m]/hy[prev(m,12)]-1)*100 for m in('2026-10','2026-11')));row('企业中长余额同比','6.4',tuple((ey[m]/ey[prev(m,12)]-1)*100 for m in('2026-09','2026-10','2026-11')))
rf=s('地方再融资债券累计');zx=s('新增专项债券累计');row('再融资/新增专项','48943;4.33万亿',(rf['2026-10'],zx['2026-10']))
m='2026-10';print('--- 财政'); row('两本账支出','306717→297788 -2.9',(ge['2025-10']+fe['2025-10'],ge[m]+fe[m],((ge[m]+fe[m])/(ge['2025-10']+fe['2025-10'])-1)*100))
pre=lambda x,mm:x[mm]-(x[prev(mm,1)] if mm[5:] not in('01','02') else 0)
for k in range(3,11): row(f'支出单月{k}','3-9月负',((pre(ge,f"2026-{k:02d}")+pre(fe,f"2026-{k:02d}"))/(pre(ge,f"2025-{k:02d}")+pre(fe,f"2025-{k:02d}"))-1)*100)
row('10月多支/多收','1106/1122;比24年低15%',(pre(ge,m)+pre(fe,m)-pre(ge,'2025-10')-pre(fe,'2025-10'),pre(gi,m)+pre(fi,m)-pre(gi,'2025-10')-pre(fi,'2025-10'),((pre(ge,m)+pre(fe,m))/(pre(ge,'2024-10')+pre(fe,'2024-10'))-1)*100))
row('25年末缺口','11849',sum(gb[f'2025-{k:02d}'] for k in range(1,13))-(ge['2025-12']+fe['2025-12']-gi['2025-12']-fi['2025-12']))
print('--- 疑点')
print('标普',[(d,sp5[d]) for d in sorted(sp5) if '2026-09-24'<=d<='2026-10-08'],at(sp5,E))
print('成交Q2峰值',max((x/1e12,d) for d,x in al.items() if '2026-04'<=d<'2026-07'),'低值',sorted((round(x/1e12,3),d) for d,x in al.items() if d>='2026')[:6],sorted((round(x/1e12,3),d) for d,x in al2.items() if d>='2026')[:6])
print('全收益半年',C(ht,'2026-06-15',E),C(ht,'2026-06-30',E),'美元指数',[(d,x) for d,x in sorted(dxy.items()) if '2025-12-28'<d<'2026-02-28'][::4],min((x,d) for d,x in dxy.items() if d>='2026'))
nb=s('新增一般债券累计');print('新增一般',nb['2026-10'],'合计',nb['2026-10']+zx['2026-10'])
print('30-10 月末',[(k,round(v,1)) for k,v in sp.items() if k>='2025-03'])
nx=s('PPI同比');print('PPI',nx['2026-11'],nx['2026-10'],'月均出口指数')
import csv as c2
X={}
for r in c2.DictReader((G/'补充-gap2.出口指数.csv').open(encoding='utf-8-sig')): X.setdefault(tuple(v for k,v in r.items() if k in('指标','series_id'))[:1],{})[r.get('期标')]=r
print(list(X)[:4]); 
for k,v in X.items(): print(k,{a:list(b.values())[-6:] for a,b in list(v.items())[-2:]})
# 利差分位&比例
b16={d:x for d,x in cu.items() if d>='2016'}
# 科创市盈率
pe=s('科创50市盈率');print('科创PE',pe['2026-11'],'红利PE',s('中证红利市盈率')['2026-11'],s('沪深300市盈率')['2026-11'],'股息',[s(n+'股息率')['2026-11'] for n in('中证红利','沪深300','科创50')])
rp=s('中证红利市盈率');rd=s('中证红利股息率');q=lambda x:sum(v<=x['2026-11'] for v in x.values())/len(x)*100
print('红利PE分位',q(rp),'股息分位',q(rd),'比值',{k:round(rp[k]/s('沪深300市盈率')[k],3) for k in list(rp)[-3:]},q({k:rp[k]/s('沪深300市盈率')[k] for k in rp}))
hd=s('沪深300股息率 TTM');hp=s('沪深300市盈率 TTM');sprd2={d:hd[d]-at(g10,d) for d in hd};print('300股息减10Y',sprd2[E],sum(v<=sprd2[E] for v in sprd2.values())/len(sprd2)*100,'6-30',sprd2['2026-06-30'],at(g10,'2026-06-30'),'2021末',at(sprd2,'2021-12-31'),'PE分位',hp[E],sum(v<=hp[E] for v in hp.values())/len(hp)*100)
hr=sorted(sprd2.items());ms={};
for d,v in hr: ms[d[:7]]=(d,v)
sel=[(k,round(v[1],2),round(hd[v[0]],2)) for k,v in ms.items() if v[1]>=1.25 and k<='2025-11'];print('≥1.25月末',sel)
ha=s('中证红利收盘')
hq={r['日期'] if '日期' in r else r.get('期标'):r for r in c2.DictReader((G/'补充-gap2.全收益.csv').open(encoding='utf-8-sig'))};print(list(hq.items())[-1])
