"""Validate the original issue, recompute diagnostics, render the reader, seal the run."""
import json
import re
import subprocess
from html.parser import HTMLParser

from macrolab import manifest
from analysis import FILES, HERE, OLD, PIN, calculate, digest, rows, verify
from build_html import COMPARE, FRAME, REPORTS, TITLE, build


class ReaderCheck(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if "id" in props:
            assert props["id"] not in self.ids, props["id"]
            self.ids.add(props["id"])
        if tag == "a":
            self.targets.append(props["href"])


def validate():
    doc = (HERE / FRAME).read_text(encoding="utf-8")
    inventory = doc.split("### 2.1 ")[1].split("### 2.2 ")[0].split("| 研究问题")[1]
    actual = {int(r["row"]) for name in FILES[:2] for r in rows(OLD / name)}
    assert set(map(int, re.findall(r"\d+", inventory))) == actual
    # Reference results independently checked against the frozen panel.
    table = rows(HERE / "evidence.csv")
    for title, interval, number in [
        ("政府债同比多增", "2026年9–11月", 11352),
        ("扣除政府债后的社融同比多增", "2026年9–11月", -16723),
        ("社融同比多增", "2026年9–11月", -5371),
        ("地方再融资债发行同比多发", "2026年9–10月", -561),
        ("新增专项债发行同比多发", "2026年9–10月", 2478),
        ("新增住户中长贷基准", "2025-12至2026-02", 1754),
        ("企事业票据加中长贷同比多增", "2026年9–11月", -3856),
        ("PPI环比还原同比", "2026-11", 5.29962),
    ]:
        assert [float(r["结果"]) for r in table if (r["指标"], r["期间"]) == (title, interval)] == [number]
    report = (REPORTS / (TITLE + ".md")).read_text(encoding="utf-8")
    comparison = (REPORTS / COMPARE).read_text(encoding="utf-8")
    for r in table:
        if r["指标"] in ("PPI同比压力测试", "长债相对短债持平所需下行情景概率", "股票每股盈利所需增速"):
            precision = 1 if "概率" in r["指标"] else 2
            val = f'{float(r["结果"]):.{precision}f}'.rstrip("0").rstrip(".")
            assert val + "%" in report
    for r in rows(HERE / "scenarios.csv"):
        vals = " | ".join(f'{float(r[x]):.3f}' for x in ("本版条件分数", "等权条件分数", "样本频率条件分数"))
        assert f'{r["主观概率%"]}% | {vals}' in comparison
        assert f'**{r["主观概率%"]}%**' in report
    check = ReaderCheck()
    check.feed((REPORTS / (TITLE + ".html")).read_text(encoding="utf-8"))
    for t in check.targets:
        if t.startswith("#"):
            assert t[1:] in check.ids, t
        else:
            if (REPORTS / t).resolve() != HERE / "run_manifest.json":
                assert (REPORTS / t).is_file(), t  # manifest path checked after writing


def main():
    if not __debug__:
        raise RuntimeError("请在未禁用断言的环境下运行")
    meta = verify()
    data = calculate()
    build(data)
    runs = ["analysis.py", "build_html.py", "reader.html", "run.py", "evidence.csv", "scenarios.csv"]
    files = [f"../../reports/{name}" for name in (TITLE + ".md", TITLE + ".html", COMPARE)]
    inputs = [dict(path="../20261219-ledger/" + x, sha256=digest(OLD / x)) for x in FILES]
    validate()
    path = manifest.write(
        HERE, experiment=meta["experiment"], data_source="ledger-astra",
        status="DONE_WITH_LIMITS", information_cutoff=meta["information_cutoff"],
        inputs=inputs, source_manifest_sha256=PIN, source_commit="2041724",
        framework=dict(path=FRAME, sha256=digest(HERE / FRAME)),
        requests="零新增数据请求。仅计算原运行三张面板中的 56 条国内和 26 条市场及海外序列。原版报告用于文字比较。",
        steps=["先完成 v0.4-astra 框架，再用同截面撰写示范报告与版本比较。",
               "核验原清单与全部登记产物，重算衍生量、条件损益和概率评分。",
               "Pandoc 渲染离线页面，校验指标覆盖、关键结果、概率表和页面内部链接。"],
        rendering=subprocess.check_output(["pandoc", "--version"], text=True).splitlines()[0],
        limits=meta["limits"][:-1] + [
            "回顾性复写，非当时实时发布或样本外回测。主观概率与调查分类待验证。无共识快照与可识别的隐含概率。",
            "利率与利差为曲线截面，现金、平价券、久期、信用损失及估值条件属于假设。缺可比资产全收益与风险预算，未给正式组合权重。"],
        failures="首次运行在清单生成前校验其链接，现改为生成后复核。原输入校验与计算通过，无新增取数，缺失保持不变。",
        outputs=runs + files)
    validate_links = [HERE / FRAME, REPORTS / (TITLE + ".md"), REPORTS / COMPARE]
    for doc in validate_links:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            if not link.startswith(("https://", "#")):
                assert (doc.parent / link.split("#")[0]).exists(), link
    for item in json.loads(path.read_text(encoding="utf-8"))["outputs"]:
        assert digest(HERE / item["path"]) == item["sha256"]
    print("OK · 82 条原序列，3 张输入面板，原版清单及产物哈希一致。", path.name)


if __name__ == "__main__":
    main()
