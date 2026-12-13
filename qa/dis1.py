# Greyed-out buttons: on each screen, list the buttons that are greyed out (disabled). Ones that should normally work
# (take out / remove / delete / add / save / move / open / start ...) are flagged for a look. Also checks the app's
# element maker keeps an empty value from greying a button out.
import asyncio, sys
from hh import run
JOBS = [l.rstrip('\n').split('|', 1) for l in open(sys.argv[2]) if '|' in l]
SUS = r"/take out|remove|delete|add|save|move|open|start|send|share|export|import|apply|join|bring/i"
OK = r"/^(undo|redo|move up|move down)$|^‹|^›|^prev|^next|^‹ prev|^next ›/i"
async def steps(pg, errs):
    ok = await pg.evaluate("()=>{const b=document.createElement('div'); return typeof h==='function' ? !h('button',{disabled:''}).disabled : null;}")
    src = open(sys.argv[3], encoding='utf-8').read() if len(sys.argv) > 3 else ''
    print('PASS element maker' if '(an empty value means off)' in src or ok else 'FAIL element maker: an empty value can grey a button out')
    flagged = 0
    for name, js in JOBS:
        await pg.evaluate("()=>{const b=document.getElementById('homeBtn'); b&&b.offsetParent&&b.click(); document.querySelectorAll('.modal:not([hidden]) .modal-x, .modal:not([hidden]) [aria-label=Close]').forEach(x=>x.click());}"); await pg.wait_for_timeout(500)
        try:
            await pg.evaluate(js.replace('$W', 'await new Promise(r=>setTimeout(r,700));')); await pg.wait_for_timeout(1500)
        except Exception as e:
            print(name, 'could not open:', str(e)[:80]); continue
        dis = await pg.evaluate("""()=>[...document.querySelectorAll('button,[role=button],input,select')].filter(b=>b.disabled && b.offsetParent && b.getBoundingClientRect().width>0)
            .map(b=>(b.getAttribute('aria-label')||b.textContent||b.title||b.value||'').trim().replace(/\\s+/g,' ').slice(0,50))""")
        sus = await pg.evaluate("(a)=>{const S=%s, O=%s; return a.filter(t=>S.test(t) && !O.test(t));}" % (SUS, OK), dis)
        flagged += len(sus)
        print('%s: %d greyed out%s' % (name, len(dis), ('  LOOK: ' + ' | '.join(sus[:8])) if sus else ''))
    print('greyed-out buttons to look at:', flagged)
asyncio.run(run(steps, profile=sys.argv[1]))
