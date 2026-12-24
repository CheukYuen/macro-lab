"""为本实验各 run 写 run_manifest.json。"""
from pathlib import Path
from macrolab import manifest
R = Path(__file__).resolve().parents[1]
E = "cross/2026-12-24-data-update"
rep = sorted((R.parent / "reports").iterdir())
def w(run, src, st, cut, limits, **k):
    manifest.write(R / run, experiment=E, data_source=src, status=st, information_cutoff=cut, limits=limits, **k)
w("20261224-choice", "choice", "DONE_WITH_LIMITS", "2026-12-24 18:26 CST", ["DR007.IB、DR001.IB、USDCNY.IB 返回空；USDCNY.FX、USDCNYSP.IB、NHII.NHF、NHII.SPI 报 10003008", "海外行情最新 12-23"],
  requests="fetch.py、fetch_extra.py；共登录两次", failures=["首次登录漏取分合约布伦特与替代序列，故第二次登录补取"])
w("20261224-public", "public", "DONE_WITH_LIMITS", "2026-12-24 18:45 CST", ["中证官网 12-24 未发布", "dr-2026-12-18.json 由 curl 取得后手工录入，仅两位小数", "mlf-202612.json 由临时脚本取自央行公告页", "美国财政部收益率页面握手超时，未取到"],
  requests="fetch.py、fetch_official.py、fetch_alt.py、fetch_check.py", failures=["东方财富行情接口断开连接，恒指、离岸人民币、美元指数改用腾讯和新浪"])
w("20261224-hithink", "hithink", "DONE", "2026-12-24 收盘", [], requests="fetch.py")
w("20261224-wind", "wind", "BLOCKED", "2026-12-24", ["积分余额不足，没有取得任何序列"], requests="fetch.py", failures=["首个请求即返回积分不足，随后停止"])
w("20261224-build", "derived", "DONE_WITH_LIMITS", "2026-12-24 18:45 CST", ["Wind 独有 11 条未续", "美债、全收益指数、估值未做独立来源核对"], requests="无网络请求；读取同级 run 的 raw 与旧 datapack",
  outputs=[f"../../reports/{p.name}" for p in rep])
