"""上期能源官网日行情，抽样核对 Choice：每月最后交易日、Choice 主连换月日及前一交易日。只留原油（sc）各合约行，字段原样。

官网每日文件含全部品种，整份存档约数十 MB，故只存 sc 行，并记录整份响应的 sha256。可断点续取。
用法：run.py [分段号 总段数]，各段写各自文件，可同时跑。raw 中 sc-2018、sc-2021、sc-2024 三个文件是
最初打算逐日全取时留下的（官网每次响应约 2 秒，改为抽样后停止），照样用于核对。
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

raw = Path(__file__).resolve().parent / "raw"
URL = "https://www.ine.cn/data/tradedata/future/dailydata/kx{}.dat"
CHOICE = Path(__file__).resolve().parents[1] / "20261224-choice/raw/choice.json"


def days():
    """主连的每月最后交易日，加换月日及前一交易日。"""
    f = json.loads(CHOICE.read_bytes())["csd"]["SCM.INE"]["full"]
    main = f["data"]["SCM.INE"][f["indicators"].index("MAINFORCE")]
    close = f["data"]["SCM.INE"][f["indicators"].index("CLOSE")]
    s = [("".join(p.zfill(2) for p in t.replace("-", "/").split("/")), m) for t, m, c in zip(f["dates"], main, close) if c is not None]
    pick = {s[-1][0]}
    for (a, ma), (b, mb) in zip(s, s[1:]):
        if a[:6] != b[:6]:
            pick.add(a)
        if ma != mb:
            pick |= {a, b}
    return sorted(pick)


if __name__ == "__main__":
    part, total = (int(x) for x in sys.argv[1:3]) if len(sys.argv) > 2 else (0, 1)
    done = {json.loads(x)["day"] for f in raw.glob("sc-*.jsonl") for x in f.read_text(encoding="utf-8").splitlines()}
    todo, bad = [d for d in days() if d not in done][part::total], 0
    for day in todo:
        r = subprocess.run(["curl", "-sS", "-m", "40", "--retry", "2", "-A", "Mozilla/5.0", "-w", "\n%{http_code}", URL.format(day)],
                           capture_output=True)
        body, _, code = r.stdout.rpartition(b"\n")
        rec = dict(day=day, http=code.decode())
        if code == b"200":
            try:
                p = json.loads(body)
            except ValueError:
                sys.exit(f"{day} 返回非 JSON，停止")
            rec.update(sha256=hashlib.sha256(body).hexdigest(), report_date=p.get("report_date"),
                       rows=[x for x in p["o_curinstrument"] if str(x.get("PRODUCTID", "")).strip() == "sc_f"])
        elif code != b"404":
            bad += 1
            print(day, code, r.stderr[:200])
            if bad > 5:
                sys.exit("连续异常，停止")
            time.sleep(5)
            continue
        with (raw / f"sc-sample-{part}.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        time.sleep(0.25)
    print("完成")
