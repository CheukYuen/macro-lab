# 第三轮修改 + 统一中文标点（保护链接、代码、数字千分位）
import re
def load(p): return open(p,encoding='utf-8').read()
p='report.md'; t=load(p)
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:50]); t=t.replace(a,b)
r('当时美元兑人民币一年上升约 14%,现在监管提高外汇存款准备金率,压的是人民币升值。','2021 年 10 月到 2022 年 10 月,美元兑人民币上升约 14%;现在监管提高外汇存款准备金率,压的是人民币升值。')
r('市盈率约为 21 倍,仅这一次换样','市盈率约为 21.5 倍,仅这一次换样')
r('我们认为,这就是名义增速回升却没有推高利率、工业利润大增却没有进入沪深300 的原因。','我们认为,这就是名义增速回升却没有推高利率、工业利润大增却没有进入沪深300 的原因。至于松动的先后,我们按传导路径推断:进口价格随市场报价变动,一两个季度就会进入付款方的报表;国库的钱要等三月预算和随后的拨付;涨价企业手里还有合同和低价库存,利润会比价格晚一段时间回落,但它们的盈利全靠价格,一旦回落就会很快。')
CJK='\u4e00-\u9fff'
def conv(s):
    keep=[]
    def stash(m): keep.append(m.group(0)); return f'\ue000{len(keep)-1}\ue001'
    s=re.sub(r'`[^`]*`',stash,s)
    s=re.sub(r'\[[^\]]*\]\(https?://[^)\s]*\)',stash,s)
    s=re.sub(r'"([^"\n]*)"',r'“\1”',s)
    for _ in range(3): s=re.sub(r'\(([^()\n]*(?:[%s]|\ue000)[^()\n]*)\)'%CJK,r'(\1)',s)
    L=r'(?<=[%s%%”)】》\]\d\ue001*A-Za-z])'%CJK
    for a,b in ((',',','),(';',';'),(':',':'),('?','?')):
        s=re.sub(L+re.escape(a)+r'(?!\d{3}(?:\D|$))(?=\s*[^\s\d/-]|\s*\d|$)',b,s) if a==',' else re.sub(L+re.escape(a)+r'(?!//)',b,s)
    s=re.sub(r'([,;:?])[ ]+',r'\1',s)
    return re.sub('\ue000(\\d+)\ue001',lambda m:keep[int(m.group(1))],s)
t=conv(t); open(p,'w',encoding='utf-8').write(t)
c=conv(load('candidates.md')); open('candidates.md','w',encoding='utf-8').write(c)
for nm,x in (('report',t),('candidates',c)):
    y=re.sub(r'\(https?://[^)]*\)','',x)
    print(nm,'残留半角:',{k:len(re.findall(r'(?<=[%s])%s|%s(?=[%s])'%(CJK,re.escape(k),re.escape(k),CJK),y)) for k in (',',';',':','(',')','"','?')})
    print('千分位样例',re.findall(r'\d,\d{3}',x)[:6],'误改千分位',re.findall(r'\d,\d{3}(?!\d)',x)[:8])
