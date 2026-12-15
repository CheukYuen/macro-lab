import json
from pathlib import Path
from macrolab import ids
from macrolab.sources import choice

raw = Path(__file__).parent / 'raw'
starts = {'日':'2026-12-01','月':'2025-11-01','季':'2025-01-01','年':'2024-01-01'}
end = '2026-12-15'
# macOS SDK locates its dylib via EmQuantAPI.pth in a site-packages directory.
import sys
site = raw.parent.resolve() / "out" / "site-packages"
site.mkdir(parents=True, exist_ok=True)
(site / "EmQuantAPI.pth").write_text(str(choice.SDK_DIR) + "\n")
sys.path.insert(0, str(site))
with choice.session() as c:
    for row in ids.load():
        sid = row['id']
        start = starts[row['frequency']]
        m = c.edbquery(sid)
        meta = {k:getattr(m,k) for k in ('ErrorCode','ErrorMsg','Codes','Indicators','Dates','Data')}
        values, errors = choice.edb(c,[sid],start,end)
        result = dict(start=start,end=end,meta=meta,values=values,errors=errors)
        if errors and row['frequency']=='日':
            result['wide_start'] = '2026-06-01'
            result['wide'] = choice.edb(c,[sid],result['wide_start'],end)
        (raw/f'{sid}.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
        print(sid, errors or values[sid]['dates'][-1:], flush=True)
        if '10001009' in str(errors):
            break
