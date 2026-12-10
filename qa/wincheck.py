import asyncio, sys
from hh import run
async def steps(pg, errs):
    for js in ["document.querySelector('#hsNav [data-page=sessions]').click()", "document.querySelector('#homeSessions .session-card').click()", "document.querySelector('#homeBtn').click()",
               "document.getElementById('homeAnaNewBtn').click()", "document.querySelector('#homeBtn').click()", "document.querySelector('#hsNav [data-page=clips]').click()",
               "document.getElementById('homeSquadsBtn').click()"]:
        try: await pg.evaluate("()=>{"+js+"}")
        except Exception as e: print('fail', js[:50], str(e)[:80])
        await pg.wait_for_timeout(1500)
    print('build', await pg.evaluate("()=>document.querySelector('meta[name=hufc-build]').content"), 'errors', len(errs))
asyncio.run(run(steps, url='http://localhost:8765/win/planner.html', profile=sys.argv[1]))
