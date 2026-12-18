import asyncio, sys
from hh import run, INIT
PAGE=sys.argv[3]
async def timeit(pg, js, until):
    return await pg.evaluate("""async ([js, until])=>{const t0=performance.now(); (new Function(js))();
      await new Promise(r=>{const c=()=>{ if((new Function('return '+until))()) requestAnimationFrame(()=>setTimeout(r,0)); else setTimeout(c,5)}; c()});
      await new Promise(r=>requestAnimationFrame(()=>setTimeout(r,0)));
      return Math.round(performance.now()-t0)}""", [js, until])
async def steps(pg, errs):
    await pg.wait_for_timeout(5000)
    R={}
    def add(k,v): R.setdefault(k,[]).append(v)
    for i in range(3):
        await pg.evaluate("document.querySelector('#hsNav [data-page=sessions]').click()"); await pg.wait_for_timeout(500)
        add('open session', await timeit(pg, "[...document.querySelectorAll('.ses-row,.luf-card,.session-card')].filter(e=>e.offsetParent)[%d].click()"%i, "!document.documentElement.classList.contains('view-home')")); await pg.wait_for_timeout(1000)
        add('home from session', await timeit(pg, "document.getElementById('homeBtn').click()", "document.documentElement.classList.contains('view-home')")); await pg.wait_for_timeout(800)
        await pg.evaluate("document.querySelector('#hsNav [data-page=lineups]').click()"); await pg.wait_for_timeout(500)
        add('open lineup', await timeit(pg, "[...document.querySelectorAll('.ses-row,.luf-card,.session-card')].filter(e=>e.offsetParent)[%d].click()"%i, "document.body.classList.contains('view-lineup')")); await pg.wait_for_timeout(1000)
        add('home from lineup', await timeit(pg, "document.getElementById('homeBtn').click()", "document.documentElement.classList.contains('view-home')")); await pg.wait_for_timeout(800)
        add('Saved practices page', await timeit(pg, "document.querySelector('#hsNav [data-page=library]').click()", "document.querySelectorAll('#homeLibrary .lib-card').length>0")); await pg.wait_for_timeout(800)
        add('Sessions page', await timeit(pg, "document.querySelector('#hsNav [data-page=sessions]').click()", "true")); await pg.wait_for_timeout(800)
        add('New session', await timeit(pg, "document.getElementById('homeNewBtn').click()", "!document.documentElement.classList.contains('view-home')")); await pg.wait_for_timeout(800)
        await pg.evaluate("document.getElementById('homeBtn').click()"); await pg.wait_for_timeout(800)
        add('Squads', await timeit(pg, "document.getElementById('homeSquadsBtn').click()", "true")); await pg.wait_for_timeout(800)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(500); await pg.evaluate("document.querySelectorAll('.modal:not([hidden]) .modal-close, .modal:not([hidden]) [data-close]').forEach(b=>b.click())"); await pg.evaluate("document.getElementById('homeBtn')?.click()"); await pg.wait_for_timeout(500)
    for k,v in R.items(): print(f'  {k}: {v}')
asyncio.run(run(steps, w=390, hgt=844, mobile=True, cpu=int(sys.argv[1]), profile=sys.argv[2], url='http://localhost:8765/'+PAGE))
