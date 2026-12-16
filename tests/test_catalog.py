"""Regression checks for the 2026-12-16 local catalog."""
import csv
import hashlib
import json
import unittest
from collections import Counter, defaultdict

from macrolab import REPO


class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = REPO / "experiments/cross/2026-12-15-source-check"
        cls.reports = cls.root / "reports"
        with (cls.reports / "数据台账.csv").open(encoding="utf-8-sig") as file:
            cls.rows = list(csv.DictReader(file))
        cls.main = [r for r in cls.rows if r["来源排序"] == "1"]

    def test_snapshot(self):
        self.assertEqual(len(self.main), 219)
        self.assertEqual(Counter(r["Wind依赖"] for r in self.main),
                         {"无Wind": 177, "另有Wind": 4, "仅Wind": 35, "部分日期仅Wind": 3})
        self.assertEqual({r["指标"]: int(r["Wind独有期数"]) for r in self.main
                          if r["Wind依赖"] == "部分日期仅Wind"},
                         {"沪铜主连收盘": 1, "7天逆回购固定利率": 663, "布伦特原油连续期货收盘": 33})
        self.assertEqual(sum(r["状态"] == "待补" for r in self.rows), 5)
        self.assertEqual(sum(r["状态"] == "未返回" for r in self.rows), 8)

    def test_sources(self):
        by_key = defaultdict(list)
        for r in self.rows:
            self.assertNotIn(None, r)
            for path in r["证据路径"].split(" | "):
                self.assertTrue((REPO / path).is_file())
            if r["来源排序"]:
                self.assertGreater(int(r["有效观测"]), 0)
                self.assertLessEqual(r["起始"], r["截止"])
                by_key[r["指标"], r["频率"]].append(r)
        for items in by_key.values():
            self.assertEqual([int(r["来源排序"]) for r in items], list(range(1, len(items)+1)))
            self.assertEqual(len(set(r["来源"] for r in items)), len(items))
        self.assertEqual(by_key["沪金主连收盘", "日"][0]["来源"], "新浪期货")
        self.assertEqual(by_key["沪铜主连收盘", "日"][0]["来源"], "同花顺")
        self.assertEqual(by_key["实际GDP同比", "季"][0]["起始"], "2020Q1")
        self.assertEqual(by_key["70城二手住宅价格环比", "月"][0]["有效观测"], "4970")
        self.assertEqual(by_key["沪深300换手率", "日"][0]["有效观测"], "767")

    def test_samples(self):
        values = {}
        for row in self.rows:
            if not row["来源排序"]:
                self.assertEqual(row["样例值"], "")
                continue
            self.assertEqual(row["样例期"], row["截止"])
            self.assertIn(row["样例文件"], row["证据路径"].split(" | "))
            self.assertNotIn(row["单位"], ("", "未标", "原值"))
            values[row["指标"], row["来源"], row["频率"]] = (
                float(row["样例值"]), row["单位"], row["样例城市"])
        self.assertEqual(len(values), 248)
        self.assertEqual(values["实际GDP同比", "统计局", "季"], (4.5, "%", ""))
        self.assertEqual(values["70城二手住宅价格环比", "统计局", "月"], (-0.4, "%", "北京"))
        self.assertEqual(values["沪金主连收盘", "新浪期货", "日"], (798.66, "元/克", ""))
        self.assertEqual(values["资金利率减同期限政策利率", "Wind", "日"], (-0.41, "bp", ""))

    def test_html_consistency(self):
        html = (self.reports / "数据总览.html").read_text(encoding="utf8")
        payload = json.loads(html.split("const records=", 1)[1].split(";\n", 1)[0])
        self.assertEqual(len(payload), len(self.rows))
        for item, row in zip(payload, self.rows, strict=True):
            paths = [(self.reports / f).resolve() for f in item["证据路径"]]
            item["证据路径"] = " | ".join(str(p.relative_to(REPO)) for p in paths)
            self.assertEqual(item, row)
        run = self.root / "runs/20261216-catalog-2"
        meta = json.loads((run / "run_manifest.json").read_text(encoding="utf8"))
        for output in meta["outputs"]:
            digest = hashlib.sha256((run / output["path"]).read_bytes()).hexdigest()
            self.assertEqual(digest, output["sha256"])
