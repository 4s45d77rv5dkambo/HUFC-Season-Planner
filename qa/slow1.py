import asyncio, sys, time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(sys.argv[1], executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'], service_workers='block', viewport={'width':390,'height':844})
        pg = ctx.pages[0] if ctx.pages else await ctx.new_page()
        await pg.add_init_script("localStorage.setItem('hufc-welcome-skip','1')")
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        cdp = await ctx.new_cdp_session(pg)
        await cdp.send('Network.enable'); await cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
        await cdp.send('Network.emulateNetworkConditions', {'offline':False,'latency':150,'downloadThroughput':int(sys.argv[2])*1024/8,'uploadThroughput':100000})
        t=time.time()
        await pg.goto('http://localhost:8765/index.html', wait_until='load', timeout=300000)
        await pg.wait_for_timeout(4000)
        ok = await pg.evaluate("()=>!!document.getElementById('homeNewBtn') && document.documentElement.classList.contains('view-home')")
        print('loaded in %.0fs' % (time.time()-t), 'app started:', ok, 'errors:', errs)
        await ctx.close()
asyncio.run(main())
