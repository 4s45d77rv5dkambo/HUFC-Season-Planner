import asyncio, sys
from hh import run
MED = r"""async (k)=>await new Promise(res=>{const r=indexedDB.open('hufc-media');r.onsuccess=()=>{try{const t=r.result.transaction('clips','readonly');const q=t.objectStore('clips').get(k);q.onsuccess=()=>res(q.result?q.result.size:0);q.onerror=()=>res(-1);}catch(e){res('err '+e.message)}};r.onerror=()=>res(-2);})"""
async def steps(pg, errs):
    await pg.evaluate("()=>document.getElementById('homePgNewBtn').click()"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>{const t=document.querySelector('#titleBar textarea, #titleBar input'); if(t){t.value='PF test'; t.dispatchEvent(new Event('input',{bubbles:true}));}}"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>document.querySelector('#homeBtn').click()"); await pg.wait_for_timeout(1200)
    await pg.evaluate("""async ()=>{
      const S=window.__hufcStore; let key=null;
      for(let i=0;i<S.length;i++){const k=S.key(i); if(k.startsWith('hufc-session-plan:')){const p=JSON.parse(S.getItem(k)); if(/PF test/.test(p.meta.title)){key=k; p.drills[0].clips=[{id:'clipX',kind:'file',name:'a.mp4',size:10,title:'Shared clip'}]; p.savedAt=Date.now(); S.setItem(k, JSON.stringify(p));}}}
      const lib=JSON.parse(S.getItem('hufc-practice-library')); lib.items['pgbX']={libId:'pgbX',pgb:1,group:'U18',updatedAt:Date.now(),practice:{name:'Clip board',clips:[{id:'clipX',kind:'file',name:'a.mp4',title:'Shared clip'}],notes:[],items:[]}}; S.setItem('hufc-practice-library', JSON.stringify(lib));
      const blob=await (await fetch('/_t_match.mp4')).blob();
      await new Promise((res)=>{const r=indexedDB.open('hufc-media',1); r.onupgradeneeded=()=>r.result.createObjectStore('clips'); r.onsuccess=()=>{const t=r.result.transaction('clips','readwrite'); t.objectStore('clips').put(blob,'clipX'); t.oncomplete=res;};});
      return key; }""")
    await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>document.querySelector('#hsNav [data-page=pregames]').click()"); await pg.wait_for_timeout(800)
    await pg.evaluate("()=>{const c=[...document.querySelectorAll('#homePregames .luf-card, #homePregames .session-card')].find(c=>/PF test/.test(c.innerText)); c&&c.click();}"); await pg.wait_for_timeout(2000)
    print('clip rows:', await pg.evaluate("()=>document.querySelectorAll('.pg-clip').length"), 'blob', await pg.evaluate(MED, 'clipX'))
    await pg.evaluate("()=>{const x=document.querySelector('.pg-clip-x'); x&&x.click();}"); await pg.wait_for_timeout(600)
    await pg.evaluate("()=>{const y=document.getElementById('confirmYes'); if(y && y.offsetParent) y.click();}"); await pg.wait_for_timeout(14000)
    print('after removing: rows', await pg.evaluate("()=>document.querySelectorAll('.pg-clip').length"), 'blob', await pg.evaluate(MED, 'clipX'))
asyncio.run(run(steps, profile=sys.argv[1]))
