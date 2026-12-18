import asyncio, sys
from hh import run
from seedmatch import SEED
MOB = len(sys.argv) > 2 and sys.argv[2] == 'm'
async def steps(pg, errs):
    print('group', await pg.evaluate(SEED, True))
    await pg.reload(); await pg.wait_for_timeout(3000)
    # new analysis
    await pg.evaluate("()=>document.getElementById('homeAnaNewBtn').click()"); await pg.wait_for_timeout(1500)
    print('editor:', await pg.evaluate("()=>({home:document.documentElement.classList.contains('view-home'), title:document.title, boards:document.querySelectorAll('.drill').length, sel:!!document.querySelector('.ana-mv-sel'), opts:[...document.querySelectorAll('.ana-mv-sel option')].map(o=>o.textContent), stats:(document.getElementById('anaStats')||{}).innerText})"))
    await pg.select_option('.ana-mv-sel', 'mvtest1'); await pg.wait_for_timeout(1200)
    print('picked:', await pg.evaluate("()=>{const g=n=>{const c=[...document.querySelectorAll('#info .cell')].find(c=>c.querySelector('.lbl')&&c.querySelector('.lbl').textContent.trim()===n);return c?(c.querySelector('input,textarea')||{}).value:null};return {opp:g('Opponent'),date:g('Date'),result:g('Result'),squad:g('Squad / group'),tabs:[...document.querySelectorAll('#anaStats .ana-tabs button')].map(b=>b.textContent), band:(document.querySelector('#anaStats .ana-band')||{}).innerText, rows:document.querySelectorAll('#anaStats .ana-r').length}}"))
    for t in ['m0','m1','m2','stats']:
        await pg.evaluate("(t)=>{const b=document.querySelector('#anaStats .ana-tabs button[data-t=\"'+t+'\"]'); if(b) b.click();}", t); await pg.wait_for_timeout(500)
        print('tab', t, await pg.evaluate("()=>({svg:document.querySelectorAll('#anaStats svg').length, side:(document.querySelector('#anaStats .ana-side')||{}).innerText||''})"))
    await pg.screenshot(path='out/ana_%s.png' % ('m' if MOB else 'd'), full_page=False)
    # click a map control inside analysis (team/half picker)
    await pg.evaluate("()=>{const b=document.querySelector('#anaStats .ana-tabs button[data-t=\"m0\"]'); b&&b.click();}"); await pg.wait_for_timeout(300)
    r = await pg.evaluate("()=>{const bs=[...document.querySelectorAll('#anaStats .an-map button, #anaStats .an-map select')]; const n=bs.length; if(bs[0]) bs[0].click(); return n}")
    await pg.wait_for_timeout(500)
    print('map controls', r, 'still map:', await pg.evaluate("()=>document.querySelectorAll('#anaStats .an-map').length"))
    # add a clip to board 1 from Clips via + From video library
    # present
    await pg.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>/Present/i.test(b.textContent)&&b.offsetParent); b&&b.click();}"); await pg.wait_for_timeout(1200)
    seen=[]
    for i in range(14):
        s = await pg.evaluate("()=>{const e=document.querySelector('.pg-show'); if(!e||e.hidden) return null; return (e.querySelector('.pg-show-board')||e.querySelector('.pg-ts-name')||{}).textContent + ' | ' + (e.querySelector('.pg-show-count')||{}).textContent}")
        seen.append(s)
        await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(350)
    print('present:', seen)
    await pg.screenshot(path='out/ana_pres_%s.png' % ('m' if MOB else 'd'))
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(500)
    # go home, check list, then open a session and check no analysis stats remain
    await pg.evaluate("()=>{const b=document.querySelector('#homeBtn, .home-btn, [data-act=home]'); b&&b.click();}"); await pg.wait_for_timeout(1500)
    print('home analysis count:', await pg.evaluate("()=>({n:(document.getElementById('hsNAnalysis')||{}).textContent, pg:(document.getElementById('hsNPregames')||{}).textContent})"))
    await pg.evaluate("()=>document.querySelector('#hsNav [data-page=sessions]').click()"); await pg.wait_for_timeout(600)
    await pg.evaluate("()=>{const c=document.querySelector('#homeSessions .ses-row, #homeSessions .session-card'); c&&c.click();}"); await pg.wait_for_timeout(1500)
    print('session after analysis:', await pg.evaluate("()=>({anaStats:!!document.getElementById('anaStats'), docTitle:(document.querySelector('.doc-title strong')||{}).textContent, bodyAna:document.body.classList.contains('doc-analysis')})"))
asyncio.run(run(steps, profile=sys.argv[1], mobile=MOB, w=390 if MOB else 1280, hgt=844 if MOB else 900))
