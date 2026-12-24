"""用 .venv/bin/python 执行，核对引用的计算及交付格式。无需联网。"""
import contextlib
import io
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    import industry as ind
    import trade
    import housing_credit as housing
    import rates
    import assets
import numpy as np

def close(a, b, tolerance=.005):
    assert np.allclose(a, b, atol=tolerance, rtol=0), (a,b)

def bridge(period, selection):
    z = ind.inputs(ind.history[period]).loc[list(selection)]
    v = z.sum()
    return (v.r-v.r0-v.c+v.c0, v.p-v.p0, (z.p/z.r<z.p0/z.r0).sum())

seven='金通设汽运电仪'
close(bridge('2025-10',seven),(1278,1016,4),.5)
close(bridge('2026-10',seven),(1272,-1400,7),.5)
close(bridge('2026-10','金通设运仪'),(1418.67,2.495,5),.01)
close((ind.p-ind.p0)/(ind.n-ind.n0),.1101,.0001)
close((1184144.8*1.4+1007200.3*.6)/300,7540,.5)
print('工业及公司分解通过')

export,impt=trade.mech('export'),trade.mech('import')
net=export-impt
close((net.acum-net.a0).loc[['two','ex','noauto']],[-509,3160,2452],.5)
close((export.acum/export.a0-1).loc[['ex','noauto']],[.198,.173],.0005)
for product,q,prior in [('Unwrought copper',141.7,135.0),('Copper ores',689.8,755.6)]:
    z=trade.x[trade.x.type.str.startswith(product)&trade.x.id.str.startswith('import-2026')].set_index('ym')
    close((z.loc['2026-11',['qcum','q0']]-z.loc['2026-08',['qcum','q0']]).astype(float),[q,prior])
print('海关量值通过')

z,prior=housing.z,housing.zz
close(z.aged,[20530,20628,20760,20810])
close((prior.tobuyer-z.tobuyer)/(prior.funds-z.funds),[.352,.339,.347,.343],.0006)
close(((prior.funds-z.funds-prior.tobuyer+z.tobuyer)/prior.funds).iloc[-1],.1477,.0001)
m,y=housing.m,housing.y
improved=y['2026-11']>y['2026-10']
close([sum(improved),sum(improved&(m['2026-10']<0)&(m['2026-11']<0))],[57,44])
close(housing.lo.loc['2026-10':'2026-11'].sum(),[-2720,6200,-3034])
f=housing.f
octs=[f.loc[f'{yr}-10']-f.loc[f'{yr}-09'] for yr in (2024,2025,2026)]
close([a[69]+a[72] for a in octs],[29345,23729,24835])
close((octs[-1]-octs[-2])[[67,70]].sum(),1122)
print('住房、财政和贷款通过')

t=rates.t
assert len(t)==119 and len(rates.layers)==735
for lo,hi,n,winners,wider in [(42,62,38,30,19),(47,57,26,21,11)]:
    part=t[t.spread.between(lo,hi)]
    close([len(part),sum(part.cr>0),sum(part.dsp>0)],[n,winners,wider])
for mask,n,winners in [(t.chg10<-10,68,66),(t.chg10.between(-5,5),8,3)]:
    close([sum(mask),sum(t[mask].extra>0)],[n,winners])
close([rates.yr(rates.yield10,rates.y9,10),rates.yr(rates.yield30,rates.y29,30)],[2.03,2.42])
close([rates.yr(rates.yield10,1.5513,10),rates.yr(rates.aaa,1.8834,3,1)],[1.08,1.08],.0001)
close(rates.layers.iloc[-1],[21.81,31.21,.74,53.02,52.28])
close(rates.layers.median(),[20.66,31.72,9.73,53.82,41.88])
print('曲线重估与历史持有期通过')

z=assets.v.ffill()
latest=z.iloc[-1]
assert z.index[-1].strftime('%Y-%m-%d')=='2026-12-15'
v=latest/z.loc['2025-12-15']
close(100*np.array([v[149]/v[151]-1,v['star']/v[157]-1,1.0108*v[151]/v[149]-1]),[2.3584,.2669,-1.2489])
q=latest/z.loc['2026-06-15']
close([100*(q['div']-q[149]),100*(q[155]-q[151])],[20.45,18.68])
close([latest[218]*1.0108,latest[210]*1.0108,latest[207]*1.0108],[807.29,90972,84.26])
m=assets.m
sub=m.loc['2021-01':].dropna(subset=['fwdA'])
sel=sub[sub.rel>=1.25]
assert len(sel)==8 and (sel.fwdA>0).all()
m=assets.l.loc['2021-12':]
close([len(m),sum(m[149]<0),sum((m[149]<0)&(m['div']>m[149]))],[60,29,23])
close(m.nsmallest(12,149)[218].mean(),-1.58)
print('股票与商品通过')

report=(here/'report.md').read_text(encoding='utf-8')
candidates=(here/'candidates.md').read_text(encoding='utf-8')
body,appendix=report.split('## 附录一')
lines=[a for a in body.splitlines() if a.startswith('|')]
assert len(lines)==12 and all(a.count('|')==7 for a in lines)
assert len(re.findall(r'^### \d+',candidates,re.M))==12
assert len(re.findall(r'^\d+\. \*\*2027',appendix,re.M))==6
assert len(re.findall(r'^## [一二三四]、',body,re.M))==4
for n in range(1,13):
    assert f'**〔{n}〕' in appendix
assert all(ref.startswith('http') for ref in re.findall(r'\]\((.*?)\)',report))
assert not any(x in report for x in ['/Users/','/private/','.py','TODO','ChatGPT','Codex'])
print('正文汉字',len(re.findall(r'[\u4e00-\u9fff]',body)),'候选项 12，核心问题 4，表中结论 10，预测 6。')
