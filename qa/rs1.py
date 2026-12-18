import asyncio, sys
from hh import run
async def steps(pg, errs):
    await pg.evaluate("()=>document.querySelector('#hsNav [data-page=sessions]').click()"); await pg.wait_for_timeout(600)
    # the Sessions page opens as a list; this test uses (and so also checks) the Cards view
    print('list rows:', await pg.evaluate("()=>document.querySelectorAll('#homeSessions .ses-row').length"), end=' ')
    await pg.evaluate("()=>document.querySelector('.ses-view:not(.lu-view):not(.pg-view) button[data-v=cards]').click()"); await pg.wait_for_timeout(600)
    print('cards:', await pg.evaluate("()=>document.querySelectorAll('#homeSessions .session-card').length"))
    # open a session with >=3 practices
    ok = await pg.evaluate("""()=>{const cs=[...document.querySelectorAll('#homeSessions .session-card')]; const c=cs.find(c=>/(\\d+) practices/.test(c.innerText)&&+c.innerText.match(/(\\d+) practices/)[1]>=3); if(c){c.click(); return c.innerText.split('\\n').slice(0,3).join(' | ');} return null}""")
    print('opened', ok); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>{const t=document.querySelector('#info [aria-label=\"Start time\"]'); if(t){t.focus(); t.value='4:00pm'; t.dispatchEvent(new Event('input',{bubbles:true})); t.dispatchEvent(new Event('change',{bubbles:true})); t.blur();}}"); await pg.wait_for_timeout(500)
    rd = "()=>({rows:[...document.querySelectorAll('#runsheetBody tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' ')), foot:(document.querySelector('#runsheetBody tfoot')||{}).innerText, total:(document.getElementById('totalVal')||{}).textContent, sub:(document.getElementById('totalSub')||{}).textContent})"
    print('before', await pg.evaluate(rd))
    await pg.evaluate("()=>{const b=document.querySelector('.rs-par-btn[data-i=\"1\"]'); b&&b.click();}"); await pg.wait_for_timeout(600)
    print('after same time', await pg.evaluate(rd))
    # session card on Home shows total
    await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>{const b=document.querySelector('#homeBtn'); b&&b.click();}"); await pg.wait_for_timeout(1500)
    print('card:', await pg.evaluate("()=>{const c=document.querySelector('.session-card'); return c&&c.innerText.replace(/\\s+/g,' ')}"))
    # reopen and toggle back
    await pg.evaluate("()=>{const c=document.querySelector('.session-card'); c&&c.click();}"); await pg.wait_for_timeout(1500)
    print('reopen', await pg.evaluate(rd))
    # undo
    await pg.evaluate("()=>{const b=document.querySelector('.rs-par-btn[data-i=\"1\"]'); b&&b.click();}"); await pg.wait_for_timeout(600)
    print('toggle back', await pg.evaluate(rd))
    await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(800)
    print('after undo', await pg.evaluate(rd))
    # print practices 4 a page -> blob
    r = await pg.evaluate("async ()=>{ const r = await window.hufcPrintPractices4('blob'); return r ? [r.fileName, r.blob.size] : null }")
    print('practices4:', r)
asyncio.run(run(steps, profile=sys.argv[1]))
