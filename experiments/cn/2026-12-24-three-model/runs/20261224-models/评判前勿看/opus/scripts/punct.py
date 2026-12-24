# 统一为全角中文标点（用转义写目标字符；保护链接、行内代码、数字千分位）
import re
C,SC,CO,Q,LP,RP='\uff0c','\uff1b','\uff1a','\uff1f','\uff08','\uff09'
def conv(s):
    keep=[]
    def stash(m): keep.append(m.group(0)); return f'\ue000{len(keep)-1}\ue001'
    s=re.sub(r'`[^`]*`',stash,s); s=re.sub(r'\[[^\]]*\]\(https?://[^)\s]*\)',stash,s)
    s=re.sub(r'(?<=\d),(?=\d{3}(?!\d))','\ue002',s)
    s=s.replace(',',C).replace(';',SC).replace(':',CO).replace('?',Q).replace('(',LP).replace(')',RP)
    s=re.sub('([%s])[ ]+'%(C+SC+CO+Q),r'\1',s)
    s=s.replace('\ue002',',')
    return re.sub('\ue000(\\d+)\ue001',lambda m:keep[int(m.group(1))],s)
for p in ('report.md','candidates.md'):
    t=open(p,encoding='utf-8').read(); n=conv(t); open(p,'w',encoding='utf-8').write(n)
    y=re.sub(r'\]\(https?://[^)]*\)',']',n); y=re.sub(r'`[^`]*`','',y)
    print(p,{k:y.count(k) for k in ',;:?()"'},'链接数',len(re.findall(r'\]\(https?://',n)),'千分位',len(re.findall(r'\d,\d{3}(?!\d)',n)))
