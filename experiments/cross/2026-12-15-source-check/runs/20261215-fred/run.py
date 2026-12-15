from pathlib import Path
from macrolab import ids
from macrolab.sources import fred

raw = Path(__file__).parent / 'raw'
for row in ids.load('fred'):
    sid = row['id']
    try:
        p = fred.download(sid, '2025-10-01', raw)
        print(sid, p.read_text().splitlines()[-2:], flush=True)
    except OSError as e:
        print(sid, e, flush=True)
