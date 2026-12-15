"""Drawing on a match clip: draw, put text / a shape / a spotlight inside an area, drag to the edge, delete + undo.
Runs with the rule the online planner's page adds ([hidden] really hides everything, svg too), so it also covers that copy."""
import asyncio, sys
from hh import run
from seedmatch import SEED
def ok(n, v, x=''): print(('PASS ' if v else 'FAIL ') + n, '' if v else x)
async def steps(pg, errs):
    await pg.evaluate(SEED, True); await pg.reload(); await pg.wait_for_timeout(2500)
    await pg.add_style_tag(content='[hidden]:not([hidden="until-found"]){display:none!important}')
    await pg.evaluate("()=>document.querySelector('#hsNav [data-page=matches]').click()"); await pg.wait_for_timeout(800)
    await pg.evaluate("()=>[...document.querySelectorAll('.session-card,.mv-card')].find(c=>c.offsetParent).click()"); await pg.wait_for_timeout(3000)
    await pg.evaluate("()=>document.querySelector('.an-clip-play').click()"); await pg.wait_for_timeout(2500)
    async def btn(t):
        r = await pg.evaluate("(t)=>{const b=[...document.querySelectorAll('#anDrawBar button')].filter(b=>b.innerText.trim().toLowerCase().replace(/^[^a-z]+/,'')===t).pop(); if(!b||b.disabled) return false; b.click(); return true;}", t)
        await pg.wait_for_timeout(350); return r
    async def shp():
        return await pg.evaluate("()=>{const m=JSON.parse(window.__hufcStore.getItem('hufc-match:mvtest1')); return (m.analysis.clips[0].marks||[]).flatMap(k=>k.shapes)}")
    async def at(p):
        b = await pg.evaluate("()=>{const r=document.getElementById('anDraw').getBoundingClientRect(); return [r.x,r.y,r.width,r.height]}"); return b[0]+p[0]*b[2], b[1]+p[1]*b[3]
    async def tap(x, y): await pg.mouse.click(*await at((x, y))); await pg.wait_for_timeout(400)
    async def drag(*P):
        await pg.mouse.move(*await at(P[0])); await pg.mouse.down()
        for q in P[1:]: await pg.mouse.move(*await at(q), steps=8)
        await pg.mouse.up(); await pg.wait_for_timeout(400)
    kinds = lambda S: [s['k'] for s in S]
    await btn('draw')
    for tool, path in (('box', ((.1,.1),(.9,.95))), ('area', ((.15,.15),(.85,.15),(.85,.9),(.15,.9),(.15,.2)))):
        await btn(tool); await drag(*path); S = await shp(); ok('draw ' + tool, kinds(S) == [tool], kinds(S))
        await btn('text'); await tap(.5, .3); t = await pg.evaluate("()=>!!document.querySelector('.an-text-in')")
        if t: await pg.keyboard.type('SPACE'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        ok('text inside ' + tool, t)
        await btn('shape'); await tap(.3, .6); await tap(.5, .7); S = await shp(); ok('shape inside ' + tool, 'chain' in kinds(S), kinds(S)); await btn('finish shape')
        await btn('spotlight'); await tap(.7, .5); S = await shp(); ok('spotlight inside ' + tool, 'spot' in kinds(S), kinds(S))
        await btn('clear')
    await btn('box'); await drag((.4,.4),(.6,.6)); await btn('run'); await tap(.5, .5); await drag((.5,.5),(.98,.5))
    p = ((await shp()) or [{'p':[[0,0],[0,0]]}])[0]['p']; ok('dragged to the edge keeps its size', abs(abs(p[1][0]-p[0][0]) - .2) < .01, p)
    await btn('delete'); n = len(await shp()); await btn('done'); await pg.wait_for_timeout(300)
    await pg.evaluate("()=>{const b=[...document.querySelectorAll('.toast button')].find(b=>/undo/i.test(b.innerText)&&/Drawing deleted/.test(b.closest('.toast').innerText)); b&&b.click();}"); await pg.wait_for_timeout(500)
    ok('delete, Done, Undo puts it back', n == 0 and len(await shp()) == 1, (n, len(await shp())))
asyncio.run(run(steps, profile=sys.argv[1]))
