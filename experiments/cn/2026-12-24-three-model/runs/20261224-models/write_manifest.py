"""给本轮提示词、讨论、三模型运行各写一份 run_manifest.json。清单不写哪篇是谁写的。"""
import hashlib
from pathlib import Path

from macrolab import manifest

here = Path(__file__).resolve().parent
runs = here.parent
common = dict(experiment="cn/2026-12-24-three-model", information_cutoff="2026-12-16 Asia/Shanghai")
rel = lambda base, pats: sorted({str(p.relative_to(base)) for x in pats for p in base.glob(x) if p.is_file() and p.name != ".DS_Store"})

d = runs / "20261224-discuss"
manifest.write(d, data_source="codex-agy", status="DONE",
               requests=["codex exec -m gpt-6.3-astra（max）、agy --model gemini-4-neon-xhigh，每题各一次"],
               limits=["两方意见是参考，取舍见总报告"], history=["题目：任务 1、3、4、6、7 与 8"],
               outputs=rel(d, ["*.md", "consult.sh"]), **common)
p = runs / "20261224-prompt"
manifest.write(p, data_source="ledger", status="DONE", requests=[],
               limits=["prompt-final.md 是实际开跑的全文；开跑后事件表更正过一处央行公告文号名称，重跑 build.py 会差这一处"],
               history=["draft-v1.md 送两方评审后改为 template.md；全文见 prompt-final.md"],
               outputs=rel(p, ["*.md", "*.py", "*.sh"]), **common)
manifest.write(here, data_source="ledger+web", status="DONE_WITH_LIMITS",
               requests=["三家命令行各一次，命令见 ../20261224-prompt/run.sh"],
               limits=["各跑一次，不能区分模型水平与运气", "思考档位名称不同，不能证明等量", "仓库全开放，旧材料可读，读了什么有日志",
                       "联网搜索摘要混有截止日后的网页", "核数的 Gemini 一方两次（18:19、20:36）都因每周额度用尽中断，2026-12-29 12:28 恢复"],
               history=["2026-12-24 17:25 同时开跑，均正常退出", "两方核数后只改有原始来源证明的硬伤，原稿保留", "评判前勿看/ 含对应关系、原稿、日志、核数与修改对照"],
               outputs=[f"../../reports/中国宏观分析-202612-{k}-台账.md" for k in "甲乙丙"], **common)
# 封存区单独记哈希：放进上面的清单，按文件大小就能猜出哪篇是谁写的
sealed = here / "评判前勿看"
(sealed / "sha256.txt").write_text("".join(f"{hashlib.sha256((sealed / x).read_bytes()).hexdigest()}  {x}\n" for x in rel(sealed, ["**/*"]) if x != "sha256.txt"), encoding="utf-8")
