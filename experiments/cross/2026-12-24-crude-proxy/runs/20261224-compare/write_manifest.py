"""为本实验各运行写 run_manifest.json。"""
from pathlib import Path

from macrolab import manifest

runs = Path(__file__).resolve().parents[1]
CUT = "2026-12-24 Asia/Shanghai，行情统计截至 2026-12-15"
EXP = "cross/2026-12-24-crude-proxy"


def w(name, source, status, requests, limits, history=(), outputs=(), **kw):
    manifest.write(runs / name, experiment=EXP, data_source=source, status=status, information_cutoff=CUT,
                   requests=requests, limits=limits, history=list(history), outputs=["run.py", *outputs] if (runs / name / "run.py").exists() else list(outputs), **kw)


w("20261224-choice", "choice", "DONE_WITH_LIMITS",
  ["c.edb EMM01588169 2016–2026 分年，失败改分季", "c.secucode 9 个名称", "c.csd 12 个候选代码，成功者取 2016-01-01 至 2026-12-15"],
  ["EMM01588169 在 2024 年以前仍报 10000013", "B00Y.ICE 的主力字段 2019-06-17 起才有，此后 24 日为空",
   "代码不在 docs/data-ids，由名称查询和试取得到，待用户确认后登记"],
  ["有效代码 B00Y.ICE、SCM.INE、SC2701.INE，其余候选报 10003008"])
w("20261224-choice-2", "choice", "DONE_WITH_LIMITS", ["c.csd 逐合约 CLOSE,CLEAR,VOLUME,HQOI，每合约约 14 个月"],
  ["布伦特 2016-03 至 2018-04 交割的合约代码无效，2018-05 至 2019-08 交割的无数据", "布伦特 2021 年 2–3 月、9 月等有缺日"])
w("20261224-ine", "ine", "DONE_WITH_LIMITS", ["https://www.ine.cn/data/tradedata/future/dailydata/kx{YYYYMMDD}.dat"],
  ["抽样，未逐日全取", "raw 只存原油各合约行，另记整份响应的 sha256；不是完整原始响应"],
  ["起初逐日全取，每次约 2 秒，两次主动中止后改为月末与换月日抽样，已取部分保留"])
w("20261224-sina", "sina", "DONE_WITH_LIMITS", ["GlobalFuturesDailyKLine OIL", "InnerFutures getDailyKLine SC0"],
  ["布伦特自 2016-12-26 起，无结算价和合约", "取数时 2026-12-24 当日未收盘，比较只用到 12-15"])
w("20261224-hithink", "hithink", "DONE_WITH_LIMITS", ["futures daily SCZL.INE"], ["缺 5 日", "已到期合约查不到，未找到布伦特"])
w("20261224-wind", "wind", "BLOCKED", ["economic_data.search_economic_indicator 三次"], ["账户积分不足，未取得数据"])
w("20261224-compare", "choice", "DONE_WITH_LIMITS", [],
  ["布伦特计换月自 2019-06-17", "22 个主力合约日用连续价代替", "未计手续费和保证金利息"],
  ["离线计算。首版固定日换月按持仓量选合约，会选中即将到期的合约，得出 2026 年 +128% 的错误值；改为按交割月选合约后为 +77%。",
   "评审后新增 caliber.py：固定日、结算价、只折盈亏；首稿的主力变更日规则和整条净值折汇不再作为评分建议。",
   "用户定布伦特按美元计，不折人民币，新增 usd.py；与上海原油的对比仍折人民币。"],
  ["build.py", "check.py", "caliber.py", "usd.py", "write_manifest.py", *[f"../../reports/{n}" for n in ("原油代表比较-choice.md", "月度收益-choice.csv", "换月明细-choice.csv")]],
  reads=["20261224-choice", "20261224-choice-2", "20261224-ine", "20261224-sina", "20261224-hithink",
         "experiments/cross/2026-12-15-source-check（FRED 汇率、Wind 存档、国债收益率）", "experiments/cn/2026-12-24-three-model/runs/20261224-ledger/pricing.py（只读引用）"])
w("20261224-discuss", "codex, agy", "DONE_WITH_LIMITS",
  ["codex exec -m gpt-6.3-astra，只读，high", "agy --model gemini-4-neon-high"],
  ["agy 的计算评审（verify）两次都没有结果，重跑报 429 额度用尽；该题只有 codex 一份", "两位评审读的是首稿，未评审改后的报告"],
  ["题目为 decide（取舍）与 verify（计算），两边互不可见"],
  ["consult.sh", *[f"{n}.md" for n in ("decide-prompt", "decide-codex", "decide-agy", "verify-prompt", "verify-codex")]])
