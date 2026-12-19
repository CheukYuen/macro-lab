"""仅用标准库离线读取台账证据；不调用取数模块，不修改输入。"""
import csv
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
LEDGER = ROOT / 'experiments/cross/2026-12-15-source-check/reports/数据台账.csv'
ROWS = [2,4,5,7,8,9,10,12,14,17,19,20,24,26,27,29,33,34,36,37,38,39,40,41,42,43,45,46,47,48,52,55,56,57,58,59,62,66,71,73,75,78,85,87,104,106,107,108,115,119,120,122,123,124,125,128]


def period(s, freq):
    s = str(s).strip()
    if freq == '年':
        return s[:4]
    if 'Q' in s:
        return s
    digits = re.sub(r'\D', '', s)
    y, m = digits[:4], int(digits[4:6])
    assert 1 <= m <= 12, s
    return f'{y}Q{(m-1)//3+1}' if freq == '季' else f'{y}-{m:02d}'


def number(v):
    if v is None or str(v).strip() in ('', '--', 'None', 'null', 'nan'):
        return None
    v = float(v)
    return v if math.isfinite(v) else None


def read_file(path, meta):
    code, fields = meta['代码'], meta['原始字段'].split(' | ')
    if path.endswith('.json'):
        d = json.loads((ROOT / path).read_text(encoding='utf-8'))
        d = d.get('values', d)[code]
        assert len(d['dates']) == len(d['data'][code][0])
        for p, v in zip(d['dates'], d['data'][code][0]):
            yield period(p, meta['频率']), number(v), fields[0]
        return
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            field = None
            if 'ID' in r:
                if r['ID'] != code or r['指标'] not in fields:
                    continue
                field, v = r['指标'], r['数值']
            elif '原指标或系列' in r:
                if r['原指标或系列'] not in fields:
                    continue
                field, v = r['原指标或系列'], r['原始读数']
            elif '代码' in r:
                if r['代码'] != code or r['指标'] not in fields:
                    continue
                field, v = r['指标'], r['值']
            else:
                if '方向' in r and r['方向'] != '出口':
                    continue
                if '发布补录' in path and r['指标'] != '设备工器具购置投资':
                    continue
                field = next((x for x in fields if x in r), None)
                if field is None:
                    raise ValueError(f'未知字段 {path}: {fields}')
                v = r[field]
            p = next(r[k] for k in ('所属期','所属月','季度','月份','期标') if k in r)
            v = number(v)
            if v is not None and '=100' in field and meta['单位'] == '%':
                v -= 100
            yield period(p, meta['频率']), v, field


def within(p, freq):
    return {'月': '2024-09', '季': '2024Q1', '年': '0000'}[freq] <= p <= {'月': '2026-12', '季': '2026Q4', '年': '2026'}[freq]


def write_csv(name, columns, rows):
    with (OUT / name).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=columns.split(','))
        w.writeheader()
        w.writerows(rows)


def shift(p, months):
    y, m = map(int, p.split('-'))
    y, m = divmod(y * 12 + m - 1 + months, 12)
    return f'{y:04d}-{m+1:02d}'


def main():
    with LEDGER.open(encoding='utf-8-sig', newline='') as f:
        ledger = list(csv.DictReader(f))
    series, metas, panel, checks = {}, {}, [], []
    for n in ROWS:
        meta = metas[n] = ledger[n-2]
        merged = {}
        # 文件路径含运行日期时按日期倒序；报告同版优先台账样例文件，之后按台账顺序。
        paths = meta['证据路径'].split(' | ')
        def priority(p):
            dates = re.findall(r'/runs/(\d{8})', p)
            return (dates[0] if dates else '20261216', p == meta['样例文件'])
        for path in sorted(paths, key=priority, reverse=True):
            local = {}
            for p, v, field in read_file(path, meta):
                if v is None or p[:4] > '2026':
                    continue
                if p in local and local[p][0] != v:
                    raise ValueError(f'同文件冲突: 行{n} {path} {p}')
                local[p] = (v, path, field)
            # 旧文件只补更早期，不填新版覆盖区间内部的空缺。
            earliest = min(merged) if merged else '9999'
            for p, item in local.items():
                if p < earliest:
                    merged[p] = item
        series[n] = merged
        selected = sorted(p for p in merged if within(p, meta['频率']))
        for p in selected:
            v, file, field = merged[p]
            panel.append(dict(row=n, indicator=meta['指标'], freq=meta['频率'], source=meta['来源'], unit=meta['单位'], period=p, value=round(v,10), evidence_file=file, raw_field=field))
        expected = float(meta['样例值'])
        actual = merged.get(meta['样例期'], (None,))[0]
        ok = actual is not None and math.isclose(actual, expected, rel_tol=1e-9, abs_tol=0.00005)
        checks.append(f'行{n} {meta["指标"]}: {len(selected)}期 {selected[0] if selected else "空"}—{selected[-1] if selected else "空"}; {"OK" if ok else "MISMATCH"} 样例{meta["样例期"]} 台账={expected} 抽取={actual}')
    derived = []
    def val(n,p):
        return series.get(n,{}).get(p,(None,))[0]
    def emit(name,p,v,unit,formula,inputs):
        if within(p,'月'):
            derived.append(dict(name=name,period=p,value=round(v,10),unit=unit,formula=formula,inputs=json.dumps(inputs,ensure_ascii=False)))
    def inp(n,p):
        v, file, field = series[n][p]
        return dict(row=n,period=p,value=v,evidence_file=file,raw_field=field)
    nongov = {p:val(108,p)-val(115,p) for p in series[108] if val(115,p) is not None}
    for p,v in sorted(nongov.items()):
        emit('非政府债社融增量',p,v,'亿元','行108[t] - 行115[t]',[inp(108,p),inp(115,p)])
        q=shift(p,-12)
        if q in nongov:
            emit('非政府债部分同比多增额',p,v-nongov[q],'亿元','(行108[t]-行115[t])-(行108[t-12]-行115[t-12])',[inp(n,t) for t in (p,q) for n in (108,115)])
    for n in [108,115,122,123,124,119,120,27,39,41,37,29,40,38]:
        mom=n in [27,39,41,37,29,40,38]
        growth=n in [119,120]
        for p in sorted(series[n]):
            q=shift(p,-1 if mom else -12)
            a,b=val(n,p),val(n,q)
            if b is None or (growth and b==0): continue
            v=(a/b-1)*100 if growth else a-b
            suffix='月度点数变化' if mom else '同比增速' if growth else '同比多增额'
            emit(metas[n]['指标']+suffix,p,v,'点' if mom else '%' if growth else '亿元',f'(行{n}[t]/行{n}[t-12]-1)*100' if growth else f'行{n}[t]-行{n}[t-{"1" if mom else "12"}]',[inp(n,p),inp(n,q)])
    for p in sorted(series[73]):
        target=val(75,p[:4])
        if target:
            emit('新增专项债累计占当年目标进度',p,val(73,p)/(target*10000)*100,'%','行73[t]/(行75[当年]*10000)*100',[inp(73,p),inp(75,p[:4])])
    write_csv('panel_macro.csv','row,indicator,freq,source,unit,period,value,evidence_file,raw_field',panel)
    write_csv('derived_macro.csv','name,period,value,unit,formula,inputs',derived)
    checks += ['',f'合计：{len(ROWS)}条序列，panel {len(panel)}行，derived {len(derived)}行。', '口径说明：', '原始指数上月/上年同期=100减100转为百分比；月度补充表使用原始读数，避免对百分数值二次转换。', '缺失期不补零；1—2月合并发布保留原所属期，不拆分；同比及环比可用输出窗口前的原始基期，inputs保留完整定位。', '旧证据只补新版最早有效期之前的数据；不同来源不拼接。样例校验容差0.00005（支持台账四位小数）。', '行38为建筑业、行40为服务业商务活动指数，并非制造业分项；仍按指定行计算月度点数变化。', 'PMI变化是点数；行33消费者信心指数台账单位为%，输出照录，但其水平是指数，不应解释为同比增速。', '专项债进度是累计发行额/年度目标，发行额未扣还本；信贷余额同比与新增贷款流量同比多增不等价。']
    checks += [f'行{n} 台账限制：{metas[n]["限制"]}' for n in ROWS if metas[n]['限制']]
    text='\n'.join(checks)+'\n'
    (OUT/'check_macro.txt').write_text(text,encoding='utf-8')
    print(text,end='')
    if any('MISMATCH' in s for s in checks):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
