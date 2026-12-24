p='report.md'; t=open(p,encoding='utf-8').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:50]); t=t.replace(a,b)
r('中间确实有过一次信用冲击,AAA 收益率在 11 月上行约 12 个基点,12 月又回落约 12 个基点。','中间确实有过一次信用冲击,AAA 收益率到 11 月 27 日一度上行约 12 个基点,到 12 月中旬又全部回落。')
r('国债收益率若继续下行,票息更高的 AAA 会被带着下行。','国债收益率若继续下行,票息更高的 AAA 最终会被带着下行,只是不会马上发生:12 月 4 日以来 3 年期国债又下行约 10 个基点,AAA 只动了 1 个基点,利差短期内仍可能再走阔一些。')
r('票息足以覆盖约 27 个基点的扩大 | 同方向 |','票息足以覆盖约 27 个基点的扩大 | 同方向,但把握较小 |')
r('83.36 美元 ÷ 去年同季期货日均价 − 1。2026 年一季度均价 77.4 美元,二季度 96.5 美元。','83.36 美元 ÷ 2026 年同一季度期货日均价 − 1。2026 年一季度均价 77.4 美元,二季度 96.5 美元。')
open(p,'w',encoding='utf-8').write(t)
p='candidates.md'; c=open(p,encoding='utf-8').read()
a='- **不利证据**:2016—2017 年去杠杆;'; assert c.count(a)==1
c=c.replace(a,'- **不利证据**:12 月 4 日以来国债下行约 10 个基点,AAA 只动 1 个基点,短期并未跟随;2016—2017 年去杠杆;')
open(p,'w',encoding='utf-8').write(c)
import re
b=t.split('## 附录一')[0]
print('正文汉字',len(re.findall(r'[\u4e00-\u9fff]',b)),'不是',b.count('不是'),'而是',b.count('而是'),'只要',b.count('只要'),'所以',b.count('所以'))
for s in re.findall(r'[^。]*不是[^。]*。',b): print('-',s.strip()[:90])
