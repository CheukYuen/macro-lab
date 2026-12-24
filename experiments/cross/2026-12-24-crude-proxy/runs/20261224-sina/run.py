"""新浪日 K：布伦特连续（OIL）、上海原油主连（SC0）。原始返回原样保存；已有 raw 时跳过。"""
import subprocess
from pathlib import Path

raw = Path(__file__).resolve().parent / "raw"
BASE = "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{0}=/{1}?symbol={0}"
JOBS = {"OIL": "GlobalFuturesService.getGlobalFuturesDailyKLine", "SC0": "InnerFuturesNewService.getDailyKLine"}

if __name__ == "__main__":
    for code, service in JOBS.items():
        dest = raw / f"{code}.txt"
        if dest.exists():
            continue
        text = subprocess.run(["curl", "-sS", "--fail", "-m", "40", "--retry", "2", "-H", "Referer: https://finance.sina.com.cn/",
                               BASE.format(code, service)], capture_output=True, text=True, check=True).stdout
        assert f"var _{code}=([" in text, code
        dest.write_text(text, encoding="utf-8")
        print(code, len(text))
