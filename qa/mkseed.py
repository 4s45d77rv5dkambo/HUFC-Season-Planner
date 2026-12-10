import asyncio, sys
from hh import run
from seedmatch import SEED
async def steps(pg, errs):
    print(await pg.evaluate(SEED, True)); await pg.reload(); await pg.wait_for_timeout(2500)
    await pg.evaluate("()=>document.getElementById('homePgNewBtn').click()"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>document.querySelector('#homeBtn').click()"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>document.getElementById('homeAnaNewBtn').click()"); await pg.wait_for_timeout(1500)
    await pg.select_option('.ana-mv-sel', 'mvtest1'); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>document.querySelector('#homeBtn').click()"); await pg.wait_for_timeout(1500)
asyncio.run(run(steps, profile=sys.argv[1]))
