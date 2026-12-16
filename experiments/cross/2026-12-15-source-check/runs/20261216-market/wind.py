"""Serial Wind queries using a temporary CLI copy to avoid modifying the project skill."""
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from macrolab import REPO
from fetch import raw, end

queries={
    'rates':'中国人民银行公开市场逆回购利率7天、DR007存款类机构质押式回购加权利率、中债商业银行同业存单到期收益率(AAA)1年',
    'credit':'中债中短期票据到期收益率(AA+):3年、中债企业债到期收益率(AA):3年',
    'fx':'CFETS人民币汇率指数、人民币即期汇率美元兑人民币、上海黄金交易所黄金Au99.99收盘价、南华工业品指数',
    'cycle':'全球制造业PMI、韩国出口金额当月同比增速美元计价、中国工业产能利用率',
    'loans':'中国新增人民币贷款当月值分项：住户中长期贷款、企事业单位中长期贷款、票据融资',
    'valuation':'沪深300指数和中证800指数2026年12月15日的市盈率TTM、市净率和股息率',
    'omo':'中国公开市场操作7天期逆回购中标利率、中国人民银行政策利率7天逆回购操作利率',
    'korea':'韩国:出口总额:同比，韩国海关按美元统计的月度出口同比',
    'margin':'沪深两市A股换手率、沪深两市融资买入额占A股成交额比例、沪深两市A股成交金额',
    'style':'2021年1月至2026年11月逐月月末沪深300、中证800、中证红利和科创50指数的市盈率TTM、股息率，月度序列',
    'bondtr':'中债-新综合财富(总值)指数',
    'stocktr':'沪深300全收益指数',
}
for year in (2021,2023):
    queries[f'style{year}']=f'{year}年1月至{year+1}年12月逐月月末沪深300、中证800、中证红利和科创50指数的市盈率TTM、股息率，月度序列'
queries['turnover']='中国沪深两市A股市场整体换手率 日度'
queries['copper']='上海期货交易所阴极铜期货收盘价连续合约 日度'
def request(key):
    args={'question':queries[key]}
    if key in ('bondtr','stocktr'):
        return 'index_data','get_index_kline',dict(windcode=queries[key],begin_date='2016-01-01',
                     end_date=str(end),period='1mo',aftype='2')
    if key=='valuation' or key.startswith('style'):
        return 'index_data','get_index_fundamentals',args
    args.update(beginDate='2021-01-01' if key in ('cycle','loans') else '2024-01-01',endDate=str(end))
    return 'economic_data','query_economic_indicator_data',args

if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        cli=Path(tmp)/'wind-mcp-skill'
        shutil.copytree(REPO/'.agents/skills/wind-mcp-skill',cli,
                        ignore=shutil.ignore_patterns('update-*','config.json'))
        for key in queries:
            dest=raw/f'wind-{key}.json'
            if dest.exists():
                continue
            service,method,params=request(key)
            r=subprocess.run(['node','scripts/cli.mjs','call',service,method,json.dumps(params,ensure_ascii=False)],
                             cwd=cli,capture_output=True,text=True,timeout=120)
            d=json.loads(r.stdout)
            print(key,len(r.stdout),r.stdout[:320],flush=True)
            dest.write_text(r.stdout)
            if r.returncode or d.get('ok') is False or d.get('isError'):
                break
