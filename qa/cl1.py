import asyncio, sys
from hh import run
from seedmatch import SEED
MED = r"""async (k)=>await new Promise(res=>{const r=indexedDB.open('hufc-media');r.onsuccess=()=>{try{const t=r.result.transaction('clips','readonly');const q=t.objectStore('clips').get(k);q.onsuccess=()=>res(q.result?q.result.size:0);q.onerror=()=>res(-1);}catch(e){res('err '+e.message)}};r.onerror=()=>res(-2);})"""
async def steps(pg, errs):
    await pg.evaluate(SEED, True)
    await pg.reload(); await pg.wait_for_timeout(3000)
    # a new pre-game, then back home
    await pg.evaluate("()=>document.getElementById('homePgNewBtn').click()"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>{const t=document.querySelector('#titleBar textarea, #titleBar input'); if(t){t.value='Test pre-game'; t.dispatchEvent(new Event('input',{bubbles:true}));}}"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>document.querySelector('#homeBtn').click()"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>document.querySelector('#hsNav [data-page=clips]').click()"); await pg.wait_for_timeout(1200)
    print('clips page:', await pg.evaluate("()=>({h:(document.getElementById('vlH2')||{}).textContent, n:document.querySelectorAll('#vlGrid .vl-card').length, phases:[...document.querySelectorAll('#vlPhases .vl-pc')].map(b=>b.innerText.replace(/\\s+/g,' ')).slice(0,4), count:(document.getElementById('vlCount')||{}).textContent, menuN:(document.getElementById('hsNClips')||{}).textContent})"))
    await pg.evaluate("()=>{const c=[...document.querySelectorAll('#vlGrid .vl-card')].find(c=>/Press on/.test(c.innerText)); c.click();}"); await pg.wait_for_timeout(3500)
    print('view:', await pg.evaluate("()=>{const v=document.querySelector('.vl-view video'); const t=document.querySelector('.vl-view .pg-vid-bar'); return {v:!!v, t:v&&v.currentTime, time:t&&t.innerText, info:(document.querySelector('.vl-view .vl-info')||{}).innerText}}"))
    await pg.evaluate("()=>{const b=document.querySelector('.vl-view .pg-vid-play'); b&&b.click();}"); await pg.wait_for_timeout(2500)
    print('playing:', await pg.evaluate("()=>{const v=document.querySelector('.vl-view video'); return v&&[v.currentTime, v.paused]}"))
    await pg.screenshot(path='out/cl_view.png')
    # add to the pre-game
    await pg.evaluate("()=>{const b=[...document.querySelectorAll('.vl-view .vl-acts button')].find(b=>/pre-game/.test(b.textContent)); b.click();}"); await pg.wait_for_timeout(800)
    print('pick:', await pg.evaluate("()=>[...document.querySelectorAll('.vl-pick select')].map(s=>[...s.options].map(o=>o.text).slice(0,3))"))
    await pg.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>b.textContent==='Add the clip'); b.click();}")
    for i in range(40):
        await pg.wait_for_timeout(1000)
        t = await pg.evaluate("()=>[...document.querySelectorAll('.toast')].map(t=>t.innerText).join(' | ')")
        if 'Added to' in t or 'Couldn' in t: break
    print('toast:', t)
    st = await pg.evaluate("()=>{const S=window.__hufcStore; for(let i=0;i<S.length;i++){const k=S.key(i); if(k.startsWith('hufc-session-plan')){const p=JSON.parse(S.getItem(k)); if(p.doc==='pregame' && /Test pre-game/.test(p.meta.title)) return {key:k, clips:p.drills.map(d=>(d.clips||[]).map(c=>c.id))}}} return null}")
    print('pregame:', st)
    cid = [c for d in st['clips'] for c in d][0] if st else None
    print('blob', cid, await pg.evaluate(MED, cid))
    # open the pre-game so Saved boards keeps the board
    await pg.evaluate("()=>document.querySelector('#homeBtn')&&0")
    await pg.evaluate("(k)=>{ document.querySelector('#hsNav [data-page=pregames]').click(); }", st['key']); await pg.wait_for_timeout(800)
    await pg.evaluate("()=>{const c=[...document.querySelectorAll('#homePregames .luf-card, #homePregames .session-card')].find(c=>/Test pre-game/.test(c.innerText)); c&&c.click();}"); await pg.wait_for_timeout(2000)
    await pg.evaluate("()=>{ try{ window.dispatchEvent(new Event('beforeunload')); }catch(e){} }")
    # make a small change to trigger save (title)
    await pg.evaluate("()=>{const t=document.querySelector('#titleBar textarea, #titleBar input'); if(t){t.value='Test pre-game 2'; t.dispatchEvent(new Event('input',{bubbles:true}));}}"); await pg.wait_for_timeout(2500)
    inlib = await pg.evaluate("(cid)=>(window.__hufcStore.getItem('hufc-practice-library')||'').indexOf(cid)!==-1", cid)
    print('clip in Saved boards:', inlib)
    # remove the clip from the pre-game board
    await pg.evaluate("()=>{const x=document.querySelector('.pg-clip-x'); x&&x.click();}"); await pg.wait_for_timeout(800)
    await pg.evaluate("()=>{const y=document.getElementById('confirmYes'); if(y && y.offsetParent) y.click();}"); await pg.wait_for_timeout(15000)
    print('after removing from the pre-game: in library', await pg.evaluate("(cid)=>(window.__hufcStore.getItem('hufc-practice-library')||'').indexOf(cid)!==-1", cid), 'blob', await pg.evaluate(MED, cid))
asyncio.run(run(steps, profile=sys.argv[1]))
