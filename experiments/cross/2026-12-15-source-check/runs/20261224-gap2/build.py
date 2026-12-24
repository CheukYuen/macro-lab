"""把本次 raw 整理成报告用 CSV。单价 = 金额 / 数量，自算，受产品结构影响。"""
import csv
import html
import json
import re
from pathlib import Path

here = Path(__file__).resolve().parent
reports = here.parents[1] / "reports"


def wind(key):
    doc = json.loads((here / f"raw/wind-{key}.json").read_text(encoding="utf-8"))
    return {m["meta"]["code"]: (m["meta"], {f"{d[:4]}-{d[4:6]}": v for d, v in zip(m["date"], m["value"])})
            for m in json.loads(doc["content"][0]["text"])["metrics"]}


def prev(p):
    return f"{int(p[:4]) - 1}{p[4:]}"


def save(name, head, rows):
    with (reports / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    print(name, len(rows))


T = wind("trade")
yoy = lambda s, p: round((s[p] / s[prev(p)] - 1) * 100, 1) if p in s and prev(p) in s else ""
rows = []
for item, v, q in (("集成电路出口", "S0072669", "S0072114"), ("集成电路进口", "S0071650", "S0071239"),
                   ("自动数据处理设备及其零部件出口", "S0270266", None)):
    V, Q = T[v][1], T[q][1] if q else {}
    P = {p: V[p] * 1e4 / (Q[p] * 1e6) for p in Q}
    for p in sorted(V):
        rows.append([item, p, round(V[p] / 1e4, 4), yoy(V, p), round(Q[p] / 100, 1) if q else "", yoy(Q, p),
                     round(P[p], 4) if q else "", yoy(P, p)])


def customs(name, pattern):
    """返回海关英文快讯表中一行的单元格。"""
    t = (here / f"raw/customs/{name}.html").read_text(encoding="utf-8")
    for tr in re.findall(r"(?s)<tr.*?</tr>", t):
        c = [html.unescape(re.sub(r"<[^>]+>", "", d)).replace(",", "").strip() for d in re.findall(r"(?s)<td.*?</td>", tr)]
        if c and re.search(pattern, c[0], re.I):
            return c
    raise ValueError(name)


num = lambda x: None if x == "-" else float(x)
A, checks = {}, []
for f in sorted((here / "raw/customs").glob("import-*.html")):
    p = f.stem[7:]
    c = customs(f.stem, "data processing")
    if len(c) == 8:  # 2024、2025 年 2 月表只有 1-2 月合计
        A[f"{p[:4]}-01至02"] = num(c[3])
        continue
    A[p] = num(c[3])
    if p == "2026-02":
        A["2026-01至02"] = num(c[5])
    ic = customs(f.stem, "integrated circuit")
    checks.append((p, abs(num(ic[3]) - T["S0071650"][1][p] / 100), abs(num(ic[2]) - T["S0071239"][1][p] / 100)))
print("集成电路进口 Wind 对海关快讯：期数", len(checks), "金额最大差(百万美元)", max(checks, key=lambda x: x[1]),
      "数量最大差(亿个)", max(checks, key=lambda x: x[2]))
for p in sorted(A):
    rows.append(["自动数据处理设备及其零部件进口", p, round(A[p] / 100, 4), yoy(A, p), "", "", "", ""])
save("补充-gap2.商品量价.csv", ["商品", "期标", "金额_亿美元", "金额同比_%", "数量_亿个", "数量同比_%", "单价_美元每个_自算", "单价同比_%"], rows)

I = wind("index")
a, b = I["M0043829"][1], I["M0044065"][1]
save("补充-gap2.出口指数.csv", ["期标", "出口价格总指数_上年同月=100", "出口数量总指数_上年同月=100"],
     [[p, a.get(p, ""), b.get(p, "")] for p in sorted(set(a) | set(b))])

rows = []
for code in ("H00922", "000688CNY01"):
    for r in json.loads((here / f"raw/csi-{code}.json").read_text(encoding="utf-8"))["data"]:
        d = r["tradeDate"]
        rows.append([code, r["indexNameCnAll"], f"{d[:4]}-{d[4:6]}-{d[6:]}", r["close"]])
save("补充-gap2.全收益.csv", ["代码", "名称", "日期", "收盘"], rows)


def housing(name):
    t = html.unescape(re.sub(r"<[^>]+>", "", (here / f"raw/nbs/{name}.html").read_text(encoding="utf-8")))
    m = re.search(r"二手房交易网签面积(?:（见附注6）|\[\d+\])?(\d+)万平方米(?:，同比增长([\d.]+)[%％])?", t)
    n = re.search(r"新建商品房销售面积(?:\[\d+\])?(\d+)万平方米", t)
    return int(m[1]), m[2] or "", int(n[1]) if n else ""


H, rows = wind("housing")["B9975881"][1], []
for name, period, src in (("2024-annual", "2024-12", "统计局年度公报"), ("2025-annual", "2025-12", "统计局年度公报"),
                          ("2026-07-people", "2026-07", "人民日报引住建部"), ("2026-08", "2026-08", "统计局月度发布"),
                          ("2026-09", "2026-09", "统计局月度发布"), ("2026-10", "2026-10", "统计局月度发布"),
                          ("2026-11", "2026-11", "统计局月度发布")):
    v, g, new = housing(name)
    assert period not in H or H[period] == v, period
    rows.append([period, v, g, new, round(v / (v + new) * 100, 1) if new else "", src])
save("补充-gap2.二手房网签.csv", ["期标_年内累计", "二手房网签面积_万平方米", "官方同比_%", "新建商品房销售面积_万平方米", "二手房占比_%_自算", "来源"], rows)
