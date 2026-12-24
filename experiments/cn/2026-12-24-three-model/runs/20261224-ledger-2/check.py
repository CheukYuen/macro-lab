"""独立核对：不用台账、pricing.py 和 build.py，按净值与协方差公式从来源 CSV 重算全部数字。

读数和债券定价借用 20261224-ledger/check.py（导入时会顺带重跑定价表核对）。"""
import calendar
import csv
import math
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "20261224-ledger"))
from check import S as spot_based, at, cb, r, rd  # noqa: E402

last_day = lambda y, m: f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]}"
fred = lambda c: rd("补充-market.FRED.csv", "期标", "原始值", 代码=c)
ny = fred("DEXCHUS")
cny = lambda s: {d: v * at(ny, d) for d, v in s.items()}
hsi, fut = rd("补充-choice.行情.csv", "日期", "收盘", 代码="HSI.HI"), rd("补充-choice.EDB.csv", "日期", "数值", 代码="EMM01588169")
px = {k: v for k, v in spot_based.items() if "折人民币" not in k}
px |= {"恒生（折人民币）": cny(hsi), "布伦特期货（折人民币）": cny(fut), "布伦特现货（折人民币）": cny(fred("DCOILBRENTEU"))}


def month(n, m):
    """m 月收益，小数。"""
    y, k = int(m[:4]), int(m[5:])
    a, b = last_day(y - (k == 1), 12 if k == 1 else k - 1), last_day(y, k)
    return at(px[n], b) / at(px[n], a) - 1 if n in px else r(n, a, b) / 100


def span(a, b):
    i, j = (int(x[:4]) * 12 + int(x[5:]) - 1 for x in (a, b))
    return [f"{k // 12}-{k % 12 + 1:02d}" for k in range(i, j + 1)]


cache = {}


def get(n, ms):
    return [cache[n, m] if (n, m) in cache else cache.setdefault((n, m), month(n, m)) for m in ms]


def cov(a, b):
    n = len(a)
    return (sum(x * y for x, y in zip(a, b)) - sum(a) * sum(b) / n) / (n - 1)


comp = lambda v: (math.exp(sum(map(math.log1p, v)) * 12 / len(v)) - 1) * 100
vol = lambda v: math.sqrt(12 * cov(v, v)) * 100
ratio = lambda v: sum(v) / len(v) / math.sqrt(cov(v, v)) * math.sqrt(12)


def dd(nav):
    return min(nav[j] / max(nav[:j + 1]) - 1 for j in range(len(nav))) * 100


def levels(n, ms):
    """价格类用日收盘；债券用月末净值。"""
    y, k = int(ms[0][:4]), int(ms[0][5:])
    a, b = last_day(y - (k == 1), 12 if k == 1 else k - 1), last_day(*map(int, ms[-1].split("-")))
    if n in px:
        return [v for d, v in sorted(px[n].items()) if a <= d <= b]
    out = [1.0]
    for x in get(n, ms):
        out.append(out[-1] * (1 + x))
    return out


sub = lambda a, b: [x - y for x, y in zip(a, b)]
five = span("2021-12", "2026-11")
eq = dict(zip(five, get("沪深300全收益", five)))
down = [m for m in five if eq[m] < 0]
sets = {"下跌月": down, "最差12个月": [m for m in five if sum(eq[k] < eq[m] for k in five) < 12]}
WIN = {"3年": ("2023-12", "2026-11"), "5年": ("2021-12", "2026-11"), "2016–2021": ("2016-02", "2021-11"), "2024-02起": ("2024-02", "2026-11")}
count, worst = {}, 0.0
for x in csv.DictReader((here.parents[1] / "reports/长期风险收益表-台账.csv").open(encoding="utf-8")):
    t, item, f = x["表"], x["项目"], x["指标"]
    if t == "下跌表现":
        ms = sets[f.replace("平均", "").replace("上涨次数", "")]
        v = get(item, ms)
        mine = sum(v) / len(v) * 100 if "平均" in f else sum(z > 0 for z in v)
    else:
        ms = span(x["起始月"], x["截止月"])
        for w, (a, b) in WIN.items():
            assert not f.startswith(w) or (ms[0], ms[-1]) == (a, b), x
        if t in ("风险收益", "参考"):
            v = get(item, ms)
            mine = comp(v) if "回报" in f else vol(v) if "波动" in f else dd(levels(item, ms)) if "回撤" in f else ratio(sub(v, get("现金", ms)))
        elif t in ("相关性", "分段相关性"):
            a, b = (get(n, ms) for n in item.split("|"))
            if "相对沪深300" in f:
                a, b = (sub(z, get("沪深300全收益", ms)) for z in (a, b))
            mine = cov(a, b) / math.sqrt(cov(a, a) * cov(b, b))
        else:
            mine = sum(at(cb[f"{item[:2]}Y"], last_day(int(m[:4]), int(m[5:]))) for m in span("2021-11", "2026-10")) / 60
    assert len(ms) == int(x["月数"]), x
    d = abs(float(x["数值"]) - mine)
    assert d < 1e-4, (x, mine)
    count[t], worst = count.get(t, 0) + 1, max(worst, d)
print("通过：" + "，".join(f"{k} {v} 项" for k, v in count.items()) + f"；最大差 {worst:.6f}")
