# makes a test browser profile filled with test data: python3 seed_profile.py <profile-dir> <data.json>
import asyncio, json, sys
from hh import run
DATA = json.load(open(sys.argv[2]))
async def steps(pg, errs):
    await pg.evaluate("(d)=>{const s=window.__hufcStore; for(const k in d) s.setItem(k,d[k]); return s.length}", DATA)
    await pg.wait_for_timeout(4000)
    await pg.reload(); await pg.wait_for_timeout(9000)   # (the tidy-ups after opening run once)
    print('stored', await pg.evaluate("window.__hufcStore.length"))
asyncio.run(run(steps, profile=sys.argv[1]))
