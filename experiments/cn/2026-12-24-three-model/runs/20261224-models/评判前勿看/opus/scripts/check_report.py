# 终稿核对：编号引用、字数、禁用词、若干未在 t30 覆盖的数字
import re
from load import *
t=open('../report.md',encoding='utf-8').read(); body,app=t.split('## 附录一',1)
cn=lambda s: len(re.findall(r'[\u4e00-\u9fff]',s))
print('正文汉字',cn(body),'| 附录汉字',cn(app))
used=set(int(x) for x in re.findall(r'\[(\d+)\]',t)); listed=set(int(x) for x in re.findall(r'^(\d+)\. ',app.split('## 附录三')[1],flags=re.M))
print('引用未列出',used-listed,'列出未引用',listed-used)
for w in ['Claude','Anthropic','脚本','/Users','/private','私人部门','12 月 17','12 月 18','12 月 19','12 月 2']:
    for m in re.finditer(re.escape(w),t): print('!',w,t[max(0,m.start()-15):m.end()+15].replace('\n',' '))
a=S('S133'); g=S('S128'); aa=S('S141'); a3=S('S142'); ap=S('S143')
for d in ('2026-10-30','2026-11-30','2026-12-15'): print(d,'AAA',round(asof(a,d),3),'3年国债',round(asof(g,d),3),'中证 AAA/AA+/AA',round(asof(a3,d),1),round(asof(ap,d),1),round(asof(aa,d),1))
y=S('S131'); print('十年期历史最低',y.min().round(3),y.idxmin().date(),'末值',y.iloc[-1])
print('PPI 1月/10月/11月',S('S030')['2026-01-31'],S('S030')['2026-10-31'],S('S030')['2026-11-30'])
c=S('S151'); print('沪深300 12个月',round((asof(c,'2026-12-15')/asof(c,'2025-12-15')-1)*100,1))
print('二手房网签', open(f'{RP}/补充-gap2.二手房网签.csv',encoding='utf-8').read().strip().split('\n')[-2:])
from itertools import islice
# 表格列数一致
for blk in re.findall(r'(?:^\|.*\n)+',t,flags=re.M):
    n=set(l.count('|') for l in blk.strip().split('\n')); print('表格列数',n, blk.split('\n')[0][:30])
