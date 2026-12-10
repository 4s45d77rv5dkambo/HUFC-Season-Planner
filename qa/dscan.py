import asyncio, sys
from hh import run
SCAN = r"""()=>{
  const S = window.__hufcStore, bad = [];
  const ids = {};
  for(let i = 0; i < S.length; i++){
    const k = S.key(i), v = S.getItem(k) || '';
    if(/NaN|"undefined"|\[object Object\]|Infinity/.test(v)) { const m = v.match(/.{0,40}(NaN|"undefined"|\[object Object\]|Infinity).{0,40}/); bad.push(k + ' has ' + (m ? m[0] : '?')); }
    if(!k.startsWith('hufc-session-plan:')) continue;
    let p; try{ p = JSON.parse(v); }catch(e){ bad.push(k + ' not readable'); continue; }
    (p.drills || []).forEach((d, j) => { if(!d.id) bad.push(k + ' practice ' + j + ' has no id'); else if(ids[d.id] && ids[d.id] !== k) {} ; ids[d.id] = ids[d.id] || k;
      if(d.duration != null && d.duration !== '' && isNaN(parseFloat(d.duration))) bad.push(k + ' practice ' + j + ' length "' + d.duration + '"'); });
    if(!p.meta) bad.push(k + ' no meta');
  }
  return {n:S.length, bad:bad.slice(0, 15), nb:bad.length};
}"""
async def steps(pg, errs):
    print(await pg.evaluate(SCAN))
asyncio.run(run(steps, profile=sys.argv[1]))
