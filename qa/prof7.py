import asyncio, sys
from playwright.async_api import async_playwright
from hh import INIT
from prof2 import report
PROF=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch_persistent_context(PROF, executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], viewport={'width':390,'height':844}, is_mobile=True, has_touch=True, device_scale_factor=3, service_workers='block')
        await b.add_init_script(script=INIT)
        pg = b.pages[0]; cdp = await b.new_cdp_session(pg)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', {'interval': 500}); await cdp.send('Profiler.start')
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(9000)
        report((await cdp.send('Profiler.stop'))['profile'], 'start-up x4', 22)
        await b.close()
asyncio.run(main())
