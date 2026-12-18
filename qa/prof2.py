import asyncio, json, sys, time, collections
from playwright.async_api import async_playwright
from hh import INIT
PROF=sys.argv[2] if len(sys.argv)>2 else 'out/profile_big'
def report(prof, label, n=14):
    nodes={x['id']:x for x in prof['nodes']}; parent={}
    for x in prof['nodes']:
        for c in x.get('children',[]): parent[c]=x['id']
    self_t=collections.Counter()
    for s,d in zip(prof['samples'],prof['timeDeltas']): self_t[s]+=d
    incl=collections.Counter(); selff=collections.Counter()
    for nid,t in self_t.items():
        cf=nodes[nid]['callFrame']; selff[(cf['functionName'] or '(anon)', cf['lineNumber']+1)]+=t
        seen=set(); x=nid
        while x is not None:
            cf=nodes[x]['callFrame']; key=(cf['functionName'] or '(anon)', cf['lineNumber']+1)
            if key not in seen: incl[key]+=t; seen.add(key)
            x=parent.get(x)
    tot=sum(t for (f,l),t in selff.items() if f not in ('(idle)',))
    print(f'### {label}: busy {tot/1000:.0f}ms')
    print('  self:', ', '.join(f'{f}@{l} {t/1000:.0f}' for (f,l),t in selff.most_common(n) if f!='(idle)'))
    print('  incl:', ', '.join(f'{f}@{l} {t/1000:.0f}' for (f,l),t in incl.most_common(n+8) if f not in ('(idle)','(root)')))
async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(PROF, executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], viewport={'width':1280,'height':900}, service_workers='block')
        await ctx.add_init_script(script=INIT)
        await ctx.route('**/*firebase*/**', lambda r: r.abort()); await ctx.route('**/*googleapis*/**', lambda r: r.abort())
        pg = ctx.pages[0]; cdp = await ctx.new_cdp_session(pg)
        await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', {'interval': 500})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(int(sys.argv[1])*1000)
        async def act(label, js, wait=2500, typing=None):
            await cdp.send('Profiler.start')
            if js: await pg.evaluate(js)
            if typing:
                await pg.locator(typing[0]).nth(typing[1]).click(); await pg.keyboard.type(typing[2], delay=40)
            await pg.wait_for_timeout(wait)
            report((await cdp.send('Profiler.stop'))['profile'], label)
        await act('Sessions page', "document.querySelector('#hsNav [data-page=sessions]').click()")
        await act('Saved practices page', "document.querySelector('#hsNav [data-page=library]').click()", 8000)
        await act('Home', "document.querySelector('#hsNav [data-page=home]').click()")
        await pg.evaluate("document.querySelector('#hsNav [data-page=sessions]').click()"); await pg.wait_for_timeout(1500)
        await act('Open a session', "[...document.querySelectorAll('.ses-row,.luf-card,.session-card')].find(e=>e.offsetParent).click()", 9000)
        await act('Typing 20 chars', None, 2000, ('textarea[placeholder^="One line"]', 1, 'Scanning before recei'))
        await act('Back to Home', "document.getElementById('homeBtn').click()", 4000)
        await ctx.close()
if __name__ == "__main__": asyncio.run(main())
