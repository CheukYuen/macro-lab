import json
import subprocess
from pathlib import Path
from macrolab import REPO

raw = Path(__file__).resolve().parent / 'raw'
queries = {
    'narrow': '中国国家统计局基础设施投资（不含电力、热力、燃气及水生产和供应业）累计同比，月度，不要广义基建',
    'pmi': '万得一致预测:中国:制造业PMI 月度预测均值',
    'alternate': '中国国债收益率曲线10年、3年、2年 日度 财政部或中证国债收益率曲线，不取中债估值',
    'rates': '中国中债国债到期收益率10年、3年、2年，存款类机构质押式回购加权利率DR007，ICE布伦特原油连续期货每日收盘价',
    'invest': '中国固定资产投资完成额制造业累计同比、中国基础设施投资不含电力累计同比',
    'forecast': '中国CPI同比、PPI同比、制造业PMI的Wind一致预期预测均值（月度，发布前预测，不取实际值）',
}
for name, q in queries.items():
    if (raw/f"{name}.json").exists():
        continue
    args = {'question': q, 'observation': '3'}
    r = subprocess.run(['node','scripts/cli.mjs','call','economic_data',
                        'query_economic_indicator_data',json.dumps(args,ensure_ascii=False)],
                       cwd=REPO/'.agents/skills/wind-mcp-skill',capture_output=True,text=True)
    body = json.loads(r.stdout)
    (raw/f'{name}.json').write_text(r.stdout)
    print(name, r.stdout[:350], flush=True)
    if r.returncode or body.get('ok') is False or body.get('isError'):
        break
