from pathlib import Path
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open(Path(__file__).parent/'recalc_2.py').read())
H=defaultdict(dict)
for r in csv.DictReader((P/'11_housing_70cities_panel.csv').open(encoding='utf-8-sig')): H[r['指标'],r['期标']][r['城市']]=float(r['数值'])
print({k[0] for k in H})
mo='70城二手住宅价格环比';yo='70城二手住宅价格同比'
a,b=H[yo,'2026-11'],H[yo,'2026-10'];up=[c for c in a if a[c]>b[c]];print('同比回升城市',len(up),'其中两月都跌',sum(H[mo,'2026-10'][c]<0 and H[mo,'2026-11'][c]<0 for c in up))
for y in(2024,2025,2026): print(y,'两月都没跌',sum(H[mo,f'{y}-10'][c]>=0 and H[mo,f'{y}-11'][c]>=0 for c in a),'两月都跌',sum(H[mo,f'{y}-10'][c]<0 and H[mo,f'{y}-11'][c]<0 for c in a),'单月跌',[sum(H[mo,f'{y}-{k}'][c]<0 for c in a) for k in(10,11)])
t1=['北京','上海','广州','深圳'];t2='天津 石家庄 太原 呼和浩特 沈阳 大连 长春 哈尔滨 南京 杭州 宁波 合肥 福州 厦门 南昌 济南 青岛 郑州 武汉 长沙 南宁 海口 重庆 成都 贵阳 昆明 西安 兰州 西宁 银川 乌鲁木齐'.split();t3=[c for c in a if c not in t1+t2];print(len(t2),len(t3))
for k in range(1,12): print(k,[round(sum(H[mo,f'2026-{k:02d}'][c] for c in g)/len(g),3) for g in(t1,t2,t3)],end=' ')
print();print('一线11月同比',sum(a[c] for c in t1)/4,'2025-11环比',sum(H[mo,'2025-11'][c] for c in t1)/4,{c:H[mo,'2026-11'][c] for c in t1})
import re as r_
txt=(R/'experiments/cn/2026-12-24-three-model/runs/20261224-ledger-3/raw/统计局-20261215-房地产.txt').read_text();i=txt.find('到位资金');print(txt[i-200:i+700]);
for w in('三年','待售','竣工','新开工','网签'): 
    for q in list(r_.finditer(w,txt))[:3]: print(w,'|',txt[max(0,q.start()-60):q.start()+90].replace('\n',' '))
