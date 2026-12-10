import asyncio, sys, json, time
from playwright.async_api import async_playwright
URL='http://localhost:8765/index.html'
INIT="try{localStorage.setItem('hufc-welcome-skip','1')}catch(e){}"
async def run(steps, w=1280, hgt=900, mobile=False, profile='out/profile', cpu=1, url=URL, init=INIT):
    async with async_playwright() as p:
        kw = dict(executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--enable-precise-memory-info','--js-flags=--expose-gc'], viewport={'width':w,'height':hgt}, service_workers='block')
        if mobile: kw.update(is_mobile=True, has_touch=True, device_scale_factor=3)
        ctx = await p.chromium.launch_persistent_context(profile, **kw)
        await ctx.add_init_script(script=init)
        await ctx.route('**/*firebase*/**', lambda r: r.abort()); await ctx.route('**/*googleapis*/**', lambda r: r.abort()); await ctx.route('**/*gstatic*/**', lambda r: r.abort())
        pg = ctx.pages[0] if ctx.pages else await ctx.new_page()
        if cpu > 1:
            cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': cpu})
        errs=[]
        pg.on('console', lambda m: errs.append(f'[{m.type}] {m.text[:300]}') if m.type in ('error','warning') else None)
        pg.on('pageerror', lambda e: errs.append(f'PAGEERROR: {str(e)[:500]}'))
        async def ondlg(d):
            errs.append(f'DIALOG {d.type}: {d.message[:200]}'); await d.dismiss()
        pg.on('dialog', lambda d: asyncio.ensure_future(ondlg(d)))
        t0=time.time()
        await pg.goto(url); 
        try: await pg.wait_for_selector('#hsNav, #groupDone', timeout=20000)
        except Exception as e: errs.append('NO HOME '+str(e)[:100])
        pg._load_s = time.time()-t0
        await pg.wait_for_timeout(1200)
        await steps(pg, errs)
        if errs: print('---ERRORS---'); print('\n'.join(errs[:40]))
        await ctx.close()
