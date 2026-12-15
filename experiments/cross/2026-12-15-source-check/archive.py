"""Rebuild the four manifests offline from the 2026-12-15 snapshots."""
import csv
import json
import re
from pathlib import Path
from macrolab import manifest
from macrolab.sources import fred

root = Path(__file__).resolve().parent
limits = {
    'choice': '8 项无数据，2 项停更，返回当前版本',
    'wind': '中债权限不足，未匹配窄口径基建与 PMI 一致预测，未验证历史预测快照',
    'fred': '仅普通 CSV，未验证历史首发值',
    'chinabond': '2 年期仅验当日，两位小数',
}
for source, count in [('choice',38),('wind',6),('fred',6),('chinabond',2)]:
    run = root/'runs'/f'20261215-{source}'
    requests = []
    history = []
    for p in sorted((run/'raw').glob('*')):
        if source == 'fred':
            with p.open() as f:
                rows = list(csv.reader(f))
            assert rows[0][1] == p.stem and float(rows[-1][1]) > 0
            requests.append(fred.URL.format(sid=p.stem,start='2025-10-01'))
            continue
        d = json.loads(p.read_text())
        if source == 'choice':
            requests.append(dict(id=p.stem,methods=['edbquery','edb'],start=d['start'],
                                 end=d['end'],retry_from=d.get('wide_start'),errors=d['errors']))
        elif source == 'wind':
            assert not d['isError']
            data = json.loads(d['content'][0]['text'])
            requests.append(dict(query_key=p.stem,script='run.py',observation=3,
                                 request_id=d['_meta']['requestId'],summary=data.get('summary')))
        else:
            assert d['status']==200
            rows = [' '.join(re.sub('<.*?>',' ',t,flags=re.S).split())
                    for t in re.findall(r'<tr.*?</tr>',d['html'],re.S)]
            if p.stem=='curve':
                dates = [t.split()[1] for t in rows if t.startswith('中债国债收益率曲线 2026-')]
                assert len(set(dates)) == 11
            else:
                assert any(t.startswith('2年 1.08 ') for t in rows)
            requests.append(d['url'])
    assert len(requests) == count
    if source == 'choice':
        history.append('首次 SDK 因缺少 .pth 加载失败，使用 out 内临时路径后单次登录完成。')
    if source == 'wind':
        history.append('先查 rates/invest/forecast，补查 narrow/pmi/alternate。CLI 自动更新产生的仓库改动已还原。')
    manifest.write(run, experiment='cross/'+root.name,data_source=source,
                   information_cutoff='2026-12-15 Asia/Shanghai',
                   status='DONE' if source=='fred' else 'DONE_WITH_LIMITS',
                   requests=requests,history=history,limits=[limits[source]],
                   outputs=[f'../../reports/能力验证-{source}.md'])
