import asyncio, sys, json
from hh import run
GET = "()=>{const S=window.__hufcStore; let k=window.__ukey; if(!k){for(let i=0;i<S.length;i++){const kk=S.key(i); if(kk.startsWith('hufc-session-plan:')){const p=JSON.parse(S.getItem(kk)); if(p.meta && p.meta.title==='Undo test'){k=kk;window.__ukey=kk;}}}} if(!k) return null; const p=JSON.parse(S.getItem(k)); const m=Object.assign({},p.meta); delete m.title; return JSON.stringify([m, p.drills.map(d=>[d.name,d.duration,d.focus,!!d.par,(d.items||[]).length])]);}"
async def steps(pg, errs):
    await pg.evaluate("()=>document.querySelector('#hsNav [data-page=sessions]').click()"); await pg.wait_for_timeout(600)
    await pg.evaluate("()=>{const cs=[...document.querySelectorAll('#homeSessions .ses-row, #homeSessions .session-card')]; cs[2].click();}"); await pg.wait_for_timeout(1500)
    # name it so we can find it, and let it save
    await pg.evaluate("()=>{const t=document.querySelector('#titleBar textarea, #titleBar input'); t.focus(); t.value='Undo test'; t.dispatchEvent(new Event('input',{bubbles:true})); t.blur();}"); await pg.wait_for_timeout(2500)
    await pg.keyboard.press('Escape'); await pg.mouse.click(5, 300); await pg.wait_for_timeout(300)
    base = await pg.evaluate(GET); print('base ok', bool(base))
    acts = [
      "()=>{const t=document.querySelector('#info [aria-label=\"Start time\"]'); t.focus(); t.value='5:15pm'; t.dispatchEvent(new Event('input',{bubbles:true})); t.dispatchEvent(new Event('change',{bubbles:true})); t.blur();}",
      "()=>{const b=document.querySelector('.rs-par-btn[data-i=\"1\"]'); b&&b.click();}",
      "()=>{const t=document.querySelector('.drill textarea[placeholder^=\"One line\"], .drill .drill-focus textarea'); if(t){t.focus(); t.value=t.value+' extra'; t.dispatchEvent(new Event('input',{bubbles:true})); t.blur();}}",
      "()=>{const b=[...document.querySelectorAll('button')].find(b=>/Add a practice|\\+ Practice|New practice/i.test(b.textContent)&&b.offsetParent); b&&b.click();}",
    ]
    for a in acts:
        await pg.evaluate(a); await pg.wait_for_timeout(1200); await pg.mouse.click(5, 300); await pg.wait_for_timeout(300)
    changed = await pg.evaluate(GET)
    print('changed differs:', changed != base)
    for i in range(12):
        await pg.evaluate("()=>{const b=document.getElementById('undoBtn')||document.querySelector('[aria-label^=Undo]'); b&&!b.disabled&&b.click();}"); await pg.wait_for_timeout(500)
    await pg.wait_for_timeout(2500)
    after = await pg.evaluate(GET)
    print('undo back to start:', after == base)
    if after != base:
        b=json.loads(base); a=json.loads(after)
        print(' base meta', {k:v for k,v in b[0].items() if a[0].get(k)!=v}); print(' after meta', {k:v for k,v in a[0].items() if b[0].get(k)!=v}); print(' drills base', b[1]); print(' drills after', a[1])
    for i in range(12):
        await pg.evaluate("()=>{const b=document.getElementById('redoBtn')||document.querySelector('[aria-label^=Redo]'); b&&!b.disabled&&b.click();}"); await pg.wait_for_timeout(500)
    await pg.wait_for_timeout(2500)
    print('redo back to changed:', await pg.evaluate(GET) == changed)
asyncio.run(run(steps, profile=sys.argv[1]))
