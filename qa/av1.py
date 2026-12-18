"""Injuries count from the day they're set: attendance opened from Squads -> Training groups judges each player by the
day you're looking at (not by today, and not by the session open behind Squads)."""
import asyncio, sys, datetime
from hh import run
def ok(n, v, x=''): print(('PASS ' if v else 'FAIL ') + n, '' if v else x)
D = datetime.date.today(); iso = lambda n: (D + datetime.timedelta(days=n)).isoformat()
async def steps(pg, errs):
    T = await pg.evaluate("""([t, back])=>{const S=window.__hufcStore; for(let i=0;i<S.length;i++){const k=S.key(i); if(!k.startsWith('hufc-squad:')) continue;
        const o=JSON.parse(S.getItem(k)), g=o.team||o.group; if(!g||!(o.players||[]).length) continue;
        const p=o.players.find(p=>p.name); const key=window.gtKey?gtKey(p.name):p.name.toLowerCase().trim().replace(/\\s+/g,' ');
        o.avail={}; o.avail[key]={st:'inj', from:t, back:back}; o.savedAt=Date.now(); S.setItem(k, JSON.stringify(o)); return [g, p.name, key];} return null}""", [iso(0), iso(10)])
    print('player', T)
    if not T: print('FAIL no squad in the test data'); return
    await pg.reload(); await pg.wait_for_timeout(2500)
    async def att(day, every=False):
        await pg.evaluate("()=>[...document.querySelectorAll('.tg-page .gt-tab, .gt-tab')].find(b=>/Training groups/i.test(b.textContent)).click()"); await pg.wait_for_timeout(700)
        await pg.evaluate("(d)=>{const i=document.querySelector('.tg-date-in'); i.value=d; i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new Event('change',{bubbles:true}));}", day); await pg.wait_for_timeout(700)
        r = await pg.evaluate("(T)=>{const b=[...document.querySelectorAll('.tg-att')].filter(b=>b.tagName==='BUTTON'); const c=b.find(b=>(b.title||'').indexOf(' '+T[0]+' ')!==-1)||b[0]; if(!c) return 'no attendance button'; c.click(); return c.title;}", T); await pg.wait_for_timeout(700)
        out = await pg.evaluate("(T)=>{const w=[...document.querySelectorAll('.att-row')].find(x=>x.innerText.indexOf(T[1])!==-1); return w?w.classList.contains('is-out'):'no row';}", T)
        cnt = await pg.evaluate("()=>(document.querySelector('.att-count')||{}).textContent")
        if every:
            await pg.evaluate("(T)=>{const c=(document.querySelector('.att-count')||{}).textContent; const b=[...document.querySelectorAll('.att-tools button')].find(b=>/Everyone available/.test(b.textContent)); b&&b.click(); const w=[...document.querySelectorAll('.att-row')].find(x=>x.innerText.indexOf(T[1])!==-1); window.__avr=[c, w?w.querySelector('input').checked:null];}", T)
        print(' ', day, '|', r, '| shown out:', out, '|', cnt)
        await pg.evaluate("()=>{const b=[...document.querySelectorAll('.att-body')].pop(); const m=b&&b.closest('.modal,.se-form,[role=dialog]'); const c=m&&[...m.querySelectorAll('button')].find(x=>x.textContent==='Cancel'||x.textContent==='Close'); c&&c.click();}"); await pg.wait_for_timeout(600)
        return out
    async def three(where):
        ok(where + ': before the injury shows available', await att(iso(-7)) is False)
        ok(where + ': while injured shows out', await att(iso(2)) is True)
        ok(where + ': after the back day shows available', await att(iso(12)) is False)
    await pg.evaluate("()=>document.getElementById('homeSquadsBtn').click()"); await pg.wait_for_timeout(900)
    await three('from Home')
    # a player joining another group that day: their own squad's status counts there too
    U = await pg.evaluate("([T, d])=>{const g=T[0]==='U20'?'U18':'U20'; window.__hufcStore.setItem('hufc-tgroups:day-'+d+'-test', JSON.stringify({kind:'tgroups',tg:'day',group:'U13',date:d,teams:[T[0],g],moves:{[T[2]]:g},savedAt:Date.now(),by:'Test'})); return g;}", [T, iso(3)])
    await pg.evaluate("()=>{document.getElementById('tgClose').click()}"); await pg.wait_for_timeout(600)
    await pg.evaluate("()=>document.getElementById('homeSquadsBtn').click()"); await pg.wait_for_timeout(900)
    T0 = list(T); T[0] = U
    await att(iso(3), True)
    r = await pg.evaluate("()=>window.__avr"); T = T0
    ok('joining %s: counted as out, and "Everyone available" leaves them unticked' % U, r and '1 out' in r[0] and r[1] is False, r)
    await pg.evaluate("()=>{document.getElementById('tgClose').click()}"); await pg.wait_for_timeout(600)
    # opened from inside an old session: still the day you're looking at, not that session's
    await pg.evaluate("()=>document.querySelector('#hsNav [data-page=sessions]').click()"); await pg.wait_for_timeout(700)
    await pg.evaluate("()=>document.querySelector('#homeSessions .ses-row').click()"); await pg.wait_for_timeout(1500)
    print('in a session:', await pg.evaluate("()=>!document.documentElement.classList.contains('view-home')"))
    await pg.evaluate("()=>document.getElementById('homeSquadsBtn').click()"); await pg.wait_for_timeout(900)
    await three('from a session')
    if errs: print([e for e in errs if 'PAGEERROR' in e][:3])
asyncio.run(run(steps, profile=sys.argv[1]))
