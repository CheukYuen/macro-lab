"""同花顺：上海原油主连日线（SCZL.INE）。需本机已登录的 hithink-finance CLI；已有 raw 时跳过。"""
import subprocess
from pathlib import Path

dest = Path(__file__).resolve().parent / "raw/SCZL.INE.json"
if not dest.exists():
    dest.write_text(subprocess.run(["hithink-finance", "futures", "daily", "--thscode", "SCZL.INE", "--start", "1521993600000",
                                    "--end", "1797350399999", "--format", "json"], capture_output=True, text=True, check=True).stdout, encoding="utf-8")
