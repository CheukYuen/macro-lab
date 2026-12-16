"""Wind EDB historical responses. Use a private copy of the CLI for this run."""
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from macrolab import REPO, ids

root = Path(__file__).resolve().parent
raw = root / 'raw'
queries = {
    'overnight': ('中国人民银行公开市场逆回购操作利率:隔夜（1天期），政策利率，日度', '2026-01-01'),
    'dr001': ('DR001 银行间存款类机构质押式回购加权平均利率 隔夜 日度', '2014-12-01'),
}
codes = {r['key']:r['id'] for r in ids.load('wind-overnight')}
queries.update({
    'early': (codes['dr001'], '2014-12-15'),
    'middle': (codes['dr001'], '2018-01-01'),
    'latest': (codes['overnight'], '2026-12-15'),
})
ends = {'early':'2018-01-01', 'middle':'2021-12-15', 'latest':'2026-12-16'}
def params(key):
    q, start = queries[key]
    return dict(question=q, beginDate=start, endDate=ends.get(key,'2026-12-15'))

if __name__ == '__main__':
    raw.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        cli = Path(tmp)/'wind-mcp-skill'
        shutil.copytree(REPO/'.agents/skills/wind-mcp-skill',cli,
                        ignore=shutil.ignore_patterns('update-*','config.json'))
        for key in queries:
            p=raw/f'{key}.json'
            if not p.exists():
                r=subprocess.run(['node','scripts/cli.mjs','call','economic_data',
                                  'query_economic_indicator_data',json.dumps(params(key),ensure_ascii=False)],
                                 cwd=cli,capture_output=True,timeout=120)
                json.loads(r.stdout)
                p.write_bytes(r.stdout)
            d=json.loads(p.read_bytes())
            if d.get('ok') is False or d.get('isError'):
                print(str(d)[:300])
                break
            body=json.loads(d['content'][0]['text'])
            print(key,body.get('summary','')[:150],flush=True)
            for m in body.get('metrics',[]):
                print(m['meta']['code'],m['meta']['name'],len(m['date']),m['date'][:1],m['date'][-1:],m['value'][-1:],flush=True)
