import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(sys.argv[1], executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'], viewport={'width':390,'height':844})
        pg = ctx.pages[0] if ctx.pages else await ctx.new_page()
        await pg.add_init_script("localStorage.setItem('hufc-welcome-skip','1')")
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(4000)
        r = await pg.evaluate("""async ()=>{ const reg = await navigator.serviceWorker.ready.catch(()=>null); await new Promise(r=>setTimeout(r,8000));
            const ks = await caches.keys(); let files = []; for(const k of ks){ const c = await caches.open(k); files = files.concat((await c.keys()).map(r=>new URL(r.url).pathname)); }
            return {sw:!!reg, caches:ks, files:files.length}; }""")
        print('installed:', r)
        await ctx.set_offline(True)
        await pg.reload(); await pg.wait_for_timeout(5000)
        ok = await pg.evaluate("()=>!!document.getElementById('homeNewBtn') && document.documentElement.classList.contains('view-home')")
        # open a session offline and go home
        await pg.evaluate("()=>{document.querySelector('#hsNav [data-page=sessions]').click()}"); await pg.wait_for_timeout(600)
        await pg.evaluate("()=>{const c=document.querySelector('#homeSessions .ses-row, #homeSessions .session-card'); c&&c.click()}"); await pg.wait_for_timeout(1500)
        st = await pg.evaluate("()=>(document.querySelector('#status .status-text')||{}).textContent")
        print('offline open:', ok, 'session status:', st, 'errors:', errs)
        await ctx.close()
asyncio.run(main())
