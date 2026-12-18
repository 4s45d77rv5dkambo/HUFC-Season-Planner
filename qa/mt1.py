import asyncio, sys
from hh import run
SEED = r"""()=>{
  const S=window.__hufcStore; const st=JSON.parse(S.getItem('hufc-settings')||'{}'); st.groups=['U18','U20','U23']; st.group='U18'; S.setItem('hufc-settings', JSON.stringify(st));
  // take one session, make U18 and U20 copies
  let src=null; for(let i=0;i<S.length;i++){const k=S.key(i); if(k.startsWith('hufc-session-plan:')){const p=JSON.parse(S.getItem(k)); if(p.doc!=='pregame' && (p.drills||[]).length>=2){src=p;break;}}}
  const a=JSON.parse(JSON.stringify(src)), b=JSON.parse(JSON.stringify(src));
  a.planId='mtA'; a.meta.squad='U18'; a.group='U18'; a.savedAt=Date.now()-60000; a.meta.title='Join me';
  b.planId='mtB'; b.meta.squad='U20'; b.group='U20'; b.savedAt=Date.now()-30000; b.meta.title='Join me';
  S.setItem('hufc-session-plan:mtA', JSON.stringify(a)); S.setItem('hufc-session-plan:mtB', JSON.stringify(b));
  return [src.meta.title, groupsOk=st.groups];
}"""
async def steps(pg, errs):
    print(await pg.evaluate(SEED))
    await pg.reload(); await pg.wait_for_timeout(7000)
    print('after:', await pg.evaluate("()=>{const S=window.__hufcStore; return {A:!!S.getItem('hufc-session-plan:mtA'), B:!!S.getItem('hufc-session-plan:mtB'), sq:(JSON.parse(S.getItem('hufc-session-plan:mtA')||S.getItem('hufc-session-plan:mtB')||'{}').meta||{}).squad, rm:Object.keys(JSON.parse(S.getItem('hufc-removed-copies')||'{}')).length, toast:[...document.querySelectorAll('.toast')].map(t=>t.innerText).join(' | ')}}"))
    await pg.evaluate("()=>document.querySelector('#hsNav [data-page=sessions]').click()"); await pg.wait_for_timeout(600)
    print('card:', await pg.evaluate("()=>{const c=[...document.querySelectorAll('#homeSessions .ses-row, #homeSessions .session-card')].find(c=>/Join me/.test(c.innerText)); return c&&c.innerText.replace(/\\s+/g,' ')}"))
    # new session: squad default
    await pg.evaluate("()=>document.getElementById('homeNewBtn').click()"); await pg.wait_for_timeout(1500)
    print('new session squad:', await pg.evaluate("()=>{const c=[...document.querySelectorAll('#info .cell')].find(c=>/Squad/.test(c.innerText)); return c&&(c.querySelector('input,textarea')||{}).value}"), 'folderPick hidden:', await pg.evaluate("()=>{const w=document.getElementById('folderPickWrap'); return w? w.hidden:null}"))
asyncio.run(run(steps, profile=sys.argv[1]))
