import json, re, html
R='/Users/leon/Stock/macro-lab/experiments/cross/2026-12-15-source-check/runs/20261216-omo/raw/'
for f in ['switch.json','general.json','2026112413453178865.json','2026111308562844801.json','2026121608502130845.json']:
    o=json.load(open(R+f,encoding='utf-8'))
    c=o['html']
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',c,flags=re.S)
    t=re.sub(r'<[^>]+>',' ',t); t=html.unescape(t); t=re.sub(r'\s+',' ',t)
    print('=====',f,o['url'],len(t))
    i=t.find('字号'); i = i if i>0 else 0
    print(t[i:i+(2500 if f!='general.json' else 5000)])
