"""⚡ Follow by itself: runs to the end without errors, and closing the clip (and opening another) while it's following
or still getting ready leaves the drawing as it was and the other clip working."""
import asyncio, sys
from hh import run
from seedmatch import SEED
def ok(n, v, x=''): print(('PASS ' if v else 'FAIL ') + n, '' if v else x)
DELAY = [0]
async def steps(pg, errs):
    async def cdn(r):
        await asyncio.sleep(DELAY[0])
        try: await r.abort()
        except Exception: pass
    await pg.context.route('**/cdn.jsdelivr.net/**', cdn)     # (no player-finder here: it follows by colours)
    await pg.evaluate(SEED, True); await pg.reload(); await pg.wait_for_timeout(2500)
    await pg.evaluate("()=>document.querySelector('#hsNav [data-page=matches]').click()"); await pg.wait_for_timeout(800)
    await pg.evaluate("()=>[...document.querySelectorAll('.session-card,.mv-card')].find(c=>c.offsetParent).click()"); await pg.wait_for_timeout(3000)
    async def play(i):
        await pg.evaluate("(i)=>document.querySelectorAll('.an-clip-play')[i].click()", i); await pg.wait_for_timeout(1500)
    async def btn(t):
        r = await pg.evaluate("(t)=>{const b=[...document.querySelectorAll('#anDrawBar button')].filter(b=>b.innerText.trim().toLowerCase().replace(/^[^a-z]+/,'')===t).pop(); if(!b||b.disabled) return false; b.click(); return true;}", t)
        await pg.wait_for_timeout(350); return r
    async def shp(i=0):
        return await pg.evaluate("(i)=>{const m=JSON.parse(window.__hufcStore.getItem('hufc-match:mvtest1')); return (m.analysis.clips[i].marks||[]).flatMap(k=>k.shapes)}", i)
    flag = lambda: pg.evaluate("()=>{const f=document.getElementById('anFreezeFlag'); return f.hidden?'':f.textContent}")
    async def idle(s=60):
        for _ in range(s * 2):
            if '⚡' not in await flag(): return
            await pg.wait_for_timeout(500)
    titles = await pg.evaluate("()=>[...document.querySelectorAll('.an-clip-play')].length"); print('clips', titles)
    async def spot():
        await btn('draw'); await btn('spotlight')
        b = await pg.evaluate("()=>{const r=document.getElementById('anDraw').getBoundingClientRect(); return [r.x,r.y,r.width,r.height]}")
        await pg.mouse.click(b[0] + .6 * b[2], b[1] + .6 * b[3]); await pg.wait_for_timeout(500)
    pe = lambda: [e for e in errs if 'PAGEERROR' in e and "reading 'update'" not in e]
    # 1. straight through
    await play(0); await spot()
    which = 0 if await shp(0) else 1
    st = await btn('follow by itself'); ok('follow starts', st); await idle()
    print('after a full follow:', len(((await shp(which)) or [{}])[0].get('f', [])), 'steps')
    ok('no errors following', not pe(), errs)
    async def clear():
        await btn('clear'); await btn('done'); await pg.evaluate("()=>document.getElementById('anClipClose').click()"); await pg.wait_for_timeout(700)
    await clear()
    # 2 + 3. closed part-way (while getting ready, and while following), another clip opened
    for name, delay, wait in (('getting ready', 5, 'Getting ready'), ('following', 0, 'Following'), ('checking', 0, 'Checking')):
        errs.clear(); DELAY[0] = delay
        await play(0); await spot(); a = await shp(which)
        await btn('follow by itself')
        for _ in range(300):
            if wait in await flag(): break
            await pg.wait_for_timeout(100)
        print(name, '|', await flag())
        await pg.evaluate("()=>document.getElementById('anClipClose').click()"); await pg.wait_for_timeout(300)
        await play(1); await pg.wait_for_timeout(13000 if delay else 3000)
        b = await shp(which)
        ok('closed while %s: the drawing stays as it was' % name, a and b and a[0]['p'] == b[0]['p'] and not b[0].get('f'), (a, b))
        ok('closed while %s: no errors' % name, not pe(), pe())
        ok('closed while %s: no leftover label on the next clip' % name, await flag() == '', await flag())
        n0 = len(await shp(1 - which)); await spot(); ok('the next clip can be drawn on', len(await shp(1 - which)) == n0 + 1)
        ok('and followed', await btn('follow by itself')); await idle(); await clear()
asyncio.run(run(steps, profile=sys.argv[1]))
