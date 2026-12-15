import json
import unittest
from unittest.mock import patch

from macrolab import EXPERIMENTS
from macrolab.sources import nbs

RUN = EXPERIMENTS / "cross/2026-12-15-source-check/runs/20261215-a-stock-data"


class TestMonthly(unittest.TestCase):
    @patch("macrolab.sources.nbs.urlopen")
    def test_replay(self, fetch):
        count = 0
        for key, record in json.loads((RUN / "requests.json").read_text()).items():
            if not key.endswith("_values"):
                continue
            count += 1
            raw = (RUN / "raw" / (key + ".json")).read_bytes()
            fetch.return_value.__enter__.return_value.read.return_value = raw
            self.assertEqual(nbs.monthly(key.removesuffix("_values"), "202501", "202611"), raw)
            req = fetch.call_args.args[0]
            self.assertEqual(req.full_url, record["url"])
            self.assertEqual(json.loads(req.data), record["body"])
        self.assertEqual(count, 8)

    def test_invalid(self):
        for args in [("hs300", "202601", "202611"), ("cpi0", "202613", "202614"),
                     ("mom0", "202611", "202610")]:
            with self.assertRaises(ValueError):
                nbs.monthly_request(*args)
