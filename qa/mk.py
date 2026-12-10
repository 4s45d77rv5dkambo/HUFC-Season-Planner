import asyncio, sys, re, shutil
from hh import run
SKIP = re.compile(r'delete|remove|clear|sign out|reset|erase|^✕$|^×$|wipe|forget|discard|toast|pdf|export|print|powerpoint|sign in|create my account|back up|restore', re.I)
OPEN = sys.argv[1]; PROF=sys.argv[2]
FIL = """()=>[...document.querySelectorAll('button,[role=button]')].filter(b=>b.offsetParent && !b.disabled && !b.closest('#hsSide') && b.getBoundingClientRect().width>0)"""
LAB = f"()=>({FIL})().map(b=>(b.innerText||b.getAttribute('aria-label')||b.title||b.className||'').trim().replace(/\\s+/g,' ').slice(0,40))"
async def reopen(pg):
    await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
    await pg.evaluate(OPEN); await pg.wait_for_timeout(1300)
async def steps(pg, errs):
    pg.on('filechooser', lambda fc: None)
    pg.on('download', lambda d: None)
    await reopen(pg)
    labels = await pg.evaluate(LAB)
    print(f'### {len(labels)} buttons', flush=True)
    done=set()
    for i, lab in enumerate(labels):
        if SKIP.search(lab or '') or lab in done: continue
        done.add(lab); n = len(errs)
        try:
            cur = await pg.evaluate(LAB)
            if i >= len(cur) or cur[i] != lab:
                await reopen(pg); cur = await pg.evaluate(LAB)
                if i >= len(cur) or cur[i] != lab: continue
            hdl = await pg.evaluate_handle(f"(i)=>({FIL})()[i]", i)
            await hdl.as_element().click(timeout=2000); await pg.wait_for_timeout(500)
        except Exception as e: pass
        if len(errs) > n: print(f'  click "{lab}" ->', errs[n:], flush=True)
        await reopen(pg)
    print('done', flush=True)
asyncio.run(run(steps, profile=PROF))
