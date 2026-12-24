# 解析统计局 2021/2022/2023 年工业企业利润分行业表，按“涨价受益链 / 其余行业”拆分
import re,sys,html,pandas as pd
base='/private/tmp/claude-501/s/427897770094/scratchpad/nbs/'
def rows(p):
    t=open(p,encoding='utf-8',errors='replace').read()
    out=[]
    for tr in re.findall(r'<tr.*?</tr>',t,flags=re.S|re.I):
        c=[re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>','',x))) for x in re.findall(r'<t[dh].*?</t[dh]>',tr,flags=re.S|re.I)]
        if len(c)>=5: out.append(c)
    return out
for y in ('2021','2022','2023'):
    r=rows(base+f'p{y}.html'); print(y,len(r))
    seen=set()
    for c in r:
        k=tuple(c)
        if k in seen: continue
        seen.add(k); print(c)
