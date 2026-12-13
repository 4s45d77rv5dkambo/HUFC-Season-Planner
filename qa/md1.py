# Squads -> Matchday squads: build a team's squad for the next match day, take players out, and check a lineup
# for that team and day follows it. Prints PASS / FAIL lines.
import asyncio, sys, json
from hh import run
COL = "document.querySelector('.tg-md-col[data-g=\"'+T+'\"]')"
async def steps(pg, errs):
    T = await pg.evaluate("()=>{const S=window.__hufcStore; for(let i=0;i<S.length;i++){const k=S.key(i); if(k.startsWith('hufc-squad:')){const o=JSON.parse(S.getItem(k)); return o.team||o.group||k.split(':')[1];}} return 'U18';}")
    print('team', T)
    async def openmd():
        await pg.evaluate("()=>document.getElementById('homeSquadsBtn').click()"); await pg.wait_for_timeout(900)
        await pg.evaluate("()=>[...document.querySelectorAll('.tg-tabs button,[role=tab]')].find(b=>/Matchday/.test(b.textContent)).click()"); await pg.wait_for_timeout(900)
        on = await pg.evaluate("(T)=>!!document.querySelector('.tg-md-col[data-g=\"'+T+'\"]')", T)
        if not on:
            await pg.evaluate("(T)=>{const b=[...document.querySelectorAll('.tg-teams button')].find(b=>b.textContent.trim()===T); b&&b.click();}", T); await pg.wait_for_timeout(900)
    cards = "(T)=>[...document.querySelectorAll('.tg-md-col[data-g=\"'+T+'\"] .tg-card .tg-nm')].map(e=>e.textContent)"
    await openmd()
    print('date', await pg.evaluate("()=>(document.querySelector('.tg-datenav, .tg-date')||{}).textContent"))
    await pg.evaluate("(T)=>{const b=document.querySelector('.tg-md-col[data-g=\"'+T+'\"] .tg-md-fill'); b&&b.click();}", T); await pg.wait_for_timeout(900)
    c1 = await pg.evaluate(cards, T); print('squad filled:', len(c1))
    print('PASS fill' if len(c1) >= 5 else 'FAIL fill: the squad did not fill from the team')
    # tap a player: every option that should work must not be greyed out
    menu = await pg.evaluate("(T)=>{const c=document.querySelectorAll('.tg-md-col[data-g=\"'+T+'\"] .tg-card')[0]; c.click(); return [...document.querySelectorAll('.tg-menu button')].map(b=>[b.textContent.trim(), b.disabled, b.classList.contains('on')]);}", T)
    print('menu', menu)
    bad = [m[0] for m in menu if m[1] and not m[2]]
    print('PASS menu' if not bad and any(m[0].startswith('Take out') for m in menu) else 'FAIL menu: greyed out by mistake: %s' % bad)
    await pg.evaluate("()=>{const b=[...document.querySelectorAll('.tg-menu button')].find(b=>/^Take out/.test(b.textContent.trim())); b&&b.click();}"); await pg.wait_for_timeout(900)
    c2 = await pg.evaluate(cards, T)
    print('PASS take out' if len(c2) == len(c1) - 1 and c1[0] not in c2 else 'FAIL take out: %d -> %d' % (len(c1), len(c2)))
    # a lineup for that team and day takes the matchday squad
    iso = await pg.evaluate("(T)=>{const S=window.__hufcStore; for(let i=0;i<S.length;i++){const k=S.key(i); const m=k.match(/^hufc-tgroups:match-(\\d{4}-\\d\\d-\\d\\d)-/); if(m && k.indexOf('-'+T+'-')!==-1) return m[1];} return '';}", T)
    print('match day', iso)
    await pg.evaluate("""([T, iso])=>{const S=window.__hufcStore; let src=null; for(let i=0;i<S.length;i++){const k=S.key(i); if(k.startsWith('hufc-lineup:')){src=JSON.parse(S.getItem(k)); break;}}
        if(!src) return; const L=JSON.parse(JSON.stringify(src)); L.id='mdtest1'; L.title='Matchday test'; L.group=T; delete L.mdAt; delete L.dropped; L.savedAt=Date.now();
        const p=iso.split('-'); L.meta=Object.assign({}, L.meta, {date:p[2]+'/'+p[1]+'/'+p[0].slice(2), opponent:'Matchday test FC'}); S.setItem('hufc-lineup:mdtest1', JSON.stringify(L));}""", [T, iso])
    await pg.reload(); await pg.wait_for_timeout(2500)
    await openmd()
    opened = await pg.evaluate("(T)=>{const b=document.querySelector('.tg-md-col[data-g=\"'+T+'\"] .tg-md-lu'); if(!b) return false; b.click(); return true;}", T); await pg.wait_for_timeout(2500)
    print('PASS open lineup button' if opened else 'FAIL open lineup button: no "Open lineup" on the matchday squad')
    names = await pg.evaluate("()=>[...document.querySelectorAll('input')].filter(i=>/^Player name|Name/.test(i.getAttribute('aria-label')||'') || i.classList.contains('lu-name')).map(i=>i.value).filter(Boolean)")
    if not names:
        names = await pg.evaluate("()=>{const S=window.__hufcStore; const L=JSON.parse(S.getItem('hufc-lineup:mdtest1')); return L.squad.map(p=>p.name).filter(Boolean);}")
    c2s = set(c2); ns = set(names)
    print('PASS lineup follows' if c2s and c2s <= ns and c1[0] not in ns else 'FAIL lineup follows: matchday %d, lineup %d, missing %s, extra-out %s' % (len(c2s), len(ns), sorted(c2s - ns)[:5], c1[0] in ns))
    # take another out: the lineup follows again
    await pg.evaluate("()=>{const b=document.getElementById('homeBtn'); b&&b.click();}"); await pg.wait_for_timeout(1200)
    await openmd()
    await pg.evaluate("(T)=>{const c=document.querySelectorAll('.tg-md-col[data-g=\"'+T+'\"] .tg-card')[0]; c.click();}", T); await pg.wait_for_timeout(300)
    await pg.evaluate("()=>{const b=[...document.querySelectorAll('.tg-menu button')].find(b=>/^Take out/.test(b.textContent.trim())); b&&b.click();}"); await pg.wait_for_timeout(900)
    c3 = await pg.evaluate(cards, T); gone = [x for x in c2 if x not in c3]
    await pg.evaluate("(T)=>{const b=document.querySelector('.tg-md-col[data-g=\"'+T+'\"] .tg-md-lu'); b&&b.click();}", T); await pg.wait_for_timeout(2500)
    ns2 = await pg.evaluate("()=>{const S=window.__hufcStore; const L=JSON.parse(S.getItem('hufc-lineup:mdtest1')); return L.squad.map(p=>p.name).filter(Boolean);}")
    print('PASS lineup follows a change' if gone and gone[0] not in ns2 else 'FAIL lineup follows a change: %s still in the lineup' % gone)
asyncio.run(run(steps, profile=sys.argv[1]))
