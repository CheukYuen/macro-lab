"""Serial Wind queries using a temporary CLI copy to avoid modifying the project skill."""
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from macrolab import REPO
raw=Path(__file__).resolve().parent/'raw'
queries={
 'aa':'中证指数公司 中国:企业债到期收益率(AA):3年、中国:中短票据到期收益率(AAA):3年、中国:国债到期收益率:3年',
 'infra':'中国基础设施投资累计同比不含电力热力燃气及水生产和供应业 国家统计局 月度原口径',
 'forward':'沪深300指数和中证800指数2026年12月15日未来12个月预测市盈率PE(FY1)、未来12个月滚动预测市盈率PE(Fwd 12M)',
}
def request(key):
    if key=='forward':
        return 'index_data','get_index_fundamentals',dict(question=queries[key])
    return 'economic_data','query_economic_indicator_data',dict(question=queries[key],beginDate='2021-01-01',endDate='2026-12-15')

if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        cli=Path(tmp)/'wind-mcp-skill'
        shutil.copytree(REPO/'.agents/skills/wind-mcp-skill',cli,
                        ignore=shutil.ignore_patterns('update-*','config.json'))
        for key in queries:
            dest=raw/f'wind-{key}.json'
            if dest.exists():
                if json.loads(dest.read_text()).get("ok") is False:
                    break
                continue
            service,method,params=request(key)
            r=subprocess.run(['node','scripts/cli.mjs','call',service,method,json.dumps(params,ensure_ascii=False)],
                             cwd=cli,capture_output=True,text=True,timeout=120)
            d=json.loads(r.stdout)
            print(key,len(r.stdout),r.stdout[:320],flush=True)
            dest.write_text(r.stdout)
            if r.returncode or d.get('ok') is False or d.get('isError'):
                break
