import asyncio, sys, random, re
from hh import run
OPEN = sys.argv[2]; N = int(sys.argv[3]); SEED = int(sys.argv[4])
SKIP = re.compile(r'delete|remove|clear|sign out|reset|erase|^✕$|^×$|wipe|forget|discard|pdf|export|print|powerpoint|sign in|create my account|back up|restore|share|send|download|leave|log out|install|update now|check for updates', re.I)
PICK = r"""(seed)=>{
  const vis = el => { if(!el.offsetParent || el.disabled) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight * 3; };
  const lab = el => (el.innerText || el.getAttribute('aria-label') || el.title || el.placeholder || '').trim().replace(/\s+/g,' ').slice(0,40);
  const all = [...document.querySelectorAll('button,[role=button],input,textarea,select,a[href^="#"]')].filter(vis).filter(el => !el.closest('#hsSide'));
  return all.map((el,i) => [i, el.tagName, el.type || '', lab(el)]);
}"""
async def steps(pg, errs):
    rnd = random.Random(SEED)
    pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
    pg.on('filechooser', lambda fc: None); pg.on('download', lambda d: None)
    await pg.evaluate(OPEN); await pg.wait_for_timeout(1500)
    log = []
    for step in range(N):
        n0 = len(errs)
        try:
            items = await pg.evaluate(PICK, step)
            items = [x for x in items if not SKIP.search(x[3] or '')]
            if not items or rnd.random() < 0.06:
                k = rnd.choice(['Escape', 'Control+z', 'Control+y', 'Tab', 'Enter'])
                await pg.keyboard.press(k); act = 'key ' + k
            else:
                i, tag, typ, lab = rnd.choice(items)
                h = await pg.evaluate_handle("""(i)=>{const vis = el => { if(!el.offsetParent || el.disabled) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight * 3; };
                  return [...document.querySelectorAll('button,[role=button],input,textarea,select,a[href^="#"]')].filter(vis).filter(el => !el.closest('#hsSide'))[i]}""", i)
                el = h.as_element()
                if tag in ('INPUT','TEXTAREA') and typ not in ('checkbox','radio','file','range','color','date','time','button','submit'):
                    await el.click(timeout=1500); await pg.keyboard.press('End'); await pg.keyboard.type(rnd.choice(['Ab 12', 'Test', '4pm', 'U18', '  ', 'é—“x”', '20']), delay=10); act = 'type ' + lab
                elif tag == 'SELECT':
                    opts = await el.evaluate("s=>[...s.options].map(o=>o.value)")
                    if opts: await el.select_option(rnd.choice(opts)); act = 'select ' + lab
                    else: act = 'noop'
                elif typ == 'file': act = 'skip file'
                else:
                    await el.click(timeout=1500); act = 'click ' + lab
        except Exception as e:
            act = 'fail ' + str(e)[:60]
        await pg.wait_for_timeout(rnd.choice([80, 200, 400]))
        log.append(act)
        if len(errs) > n0:
            print('STEP', step, act, '->', errs[n0:], flush=True); print('   recent:', log[-5:], flush=True)
    print('steps', N, 'done', flush=True)
asyncio.run(run(steps, profile=sys.argv[1]))
