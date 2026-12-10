import asyncio, sys
from hh import run
JOBS = [l.split('|',1) for l in open('mkjobs.txt').read().strip().split('\n')]
JOBS = [j for j in JOBS if j[0] != 'pregame'] + [['pregame', "document.getElementById('homePgNewBtn').click()"]]
W = 'await new Promise(r=>setTimeout(r,700));'
SCAN = r"""()=>{
  const vw = document.documentElement.clientWidth, out = [];
  const doc = document.documentElement.scrollWidth - vw;
  const scrollable = el => { for(let p = el.parentElement; p; p = p.parentElement){ const cs = getComputedStyle(p); if(/(auto|scroll|hidden|clip)/.test(cs.overflowX) && p.scrollWidth > p.clientWidth + 1 && p !== document.body && p !== document.documentElement) return true; } return false; };
  document.querySelectorAll('button, a, input, select, textarea, h1, h2, h3, label, span, div').forEach(el => {
    if(!el.offsetParent || el.closest('[hidden]')) return;
    const r = el.getBoundingClientRect(); if(r.width < 2 || r.height < 2) return;
    if(r.right > vw + 2 && r.left < vw && !scrollable(el)){ out.push((el.tagName + '.' + (el.className||'').toString().split(' ')[0] + ' "' + (el.innerText||el.value||el.getAttribute('aria-label')||'').trim().slice(0,30) + '" right=' + Math.round(r.right))); }
  });
  // buttons whose text is cut off
  const cut = [...document.querySelectorAll('button')].filter(b => b.offsetParent && b.scrollWidth > b.clientWidth + 2 && getComputedStyle(b).overflow !== 'visible' && !/ellipsis/.test(getComputedStyle(b).textOverflow)).map(b => '"' + b.innerText.trim().slice(0,30) + '"');
  return {doc, over:[...new Set(out)].slice(0,8), nOver:out.length, cut:cut.slice(0,6)};
}"""
async def steps(pg, errs):
    for name, js in JOBS:
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1800)
        try:
            await pg.evaluate(js.replace('$W', W)); await pg.wait_for_timeout(1600)
            r = await pg.evaluate(SCAN)
        except Exception as e:
            r = 'open failed ' + str(e)[:80]
        print(name, r, flush=True)
        await pg.screenshot(path='out/lay_%s.png' % name)
asyncio.run(run(steps, profile=sys.argv[1], mobile=True, w=390, hgt=844))
