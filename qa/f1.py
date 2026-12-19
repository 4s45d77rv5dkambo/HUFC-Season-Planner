import asyncio
from hh import run
async def steps(pg, errs):
    reqs=[]; pg.on('request', lambda r: reqs.append(r.url.split('/')[-1]))
    await pg.wait_for_timeout(3000)
    print('logos fetched at start:', 'logos.json' in reqs)
    await pg.evaluate("document.querySelector('#hsNav [data-page=library]').click()"); await pg.wait_for_timeout(1200)
    q = "({cards:document.querySelectorAll('#homeLibrary .lib-card').length, more:document.querySelector('#homeLibrary .lib-more')?.textContent, count:document.getElementById('libCount').textContent, nav:document.getElementById('hsNLibrary')?.textContent})"
    print('open page:', await pg.evaluate(q))
    await pg.locator('#homeLibrary .lib-more').scroll_into_view_if_needed(); await pg.wait_for_timeout(1500)
    print('after scrolling down:', await pg.evaluate(q))
    await pg.locator('#libSearch').fill('Rondo'); await pg.wait_for_timeout(800)
    print('search Rondo:', await pg.evaluate(q))
    await pg.locator('#libSearch').fill(''); await pg.wait_for_timeout(800)
    nav0 = await pg.evaluate("document.getElementById('hsNLibrary')?.textContent")
    # select two and create a session
    await pg.locator('#homeLibrary .btn-select').nth(0).click(); await pg.wait_for_timeout(300)
    await pg.locator('#homeLibrary .btn-select').nth(1).click(); await pg.wait_for_timeout(300)
    print('selected badges:', await pg.evaluate("document.querySelectorAll('#homeLibrary .sel-badge').length"))
    await pg.screenshot(path='lib_new.png')
    btn = pg.locator('button:has-text("Create session"):visible')
    if await btn.count():
        await btn.first.click(); await pg.wait_for_timeout(1500)
        print('new session practices:', await pg.evaluate("[...document.querySelectorAll('input.drill-name')].map(i=>i.value)"))
        print('cards while in a session:', await pg.evaluate("document.querySelectorAll('#homeLibrary .lib-card').length"))
        await pg.evaluate("document.getElementById('homeBtn').click()"); await pg.wait_for_timeout(1200)
        print('back on home (page):', await pg.evaluate("document.getElementById('home').dataset.hpage"), await pg.evaluate(q))
        n1 = await pg.evaluate("document.getElementById('hsNLibrary')?.textContent"); print('PASS' if n1 == nav0 else 'FAIL', 'saved practices used again as they are add no doubles', nav0, n1)
    # go to another page -> dropped
    await pg.evaluate("document.querySelector('#hsNav [data-page=sessions]').click()"); await pg.wait_for_timeout(600)
    print('on Sessions page, cards kept:', await pg.evaluate("document.querySelectorAll('#homeLibrary .lib-card').length"))
    # session picker
    await pg.locator('.ses-row:visible, .luf-card:visible, .session-card:visible').first.click(); await pg.wait_for_timeout(1500)
    pk = pg.locator('button:has-text("From saved practices"):visible')
    if await pk.count():
        await pk.first.click(); await pg.wait_for_timeout(1000)
        print('picker:', await pg.evaluate("({cards:document.querySelectorAll('#pickerGrid .lib-card').length, more:document.querySelector('#pickerGrid .lib-more')?.textContent})"))
        await pg.locator('#pickerGrid .lib-more').click(); await pg.wait_for_timeout(800)
        print('picker after more:', await pg.evaluate("document.querySelectorAll('#pickerGrid .lib-card').length"))
        n0 = await pg.evaluate("document.querySelectorAll('input.drill-name').length")
        await pg.locator('#pickerGrid button:has-text("Add to session")').nth(40).click(); await pg.wait_for_timeout(600)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(600)
        print('practices before/after add:', n0, await pg.evaluate("document.querySelectorAll('input.drill-name').length"))
    else: print('no picker button')
    # lineup logos
    await pg.evaluate("document.getElementById('homeBtn').click()"); await pg.wait_for_timeout(800)
    await pg.evaluate("document.querySelector('#hsNav [data-page=lineups]').click()"); await pg.wait_for_timeout(600)
    await pg.locator('.ses-row:visible, .luf-card:visible, .session-card:visible').first.click(); await pg.wait_for_timeout(2500)
    print('logos fetched after opening lineup:', 'logos.json' in reqs, '| opponent logo shown:', await pg.evaluate("!!document.querySelector('.lu-logo-opp.has img')"), await pg.evaluate("lu && lu.meta ? 0 : 0") if False else '')
asyncio.run(run(steps, profile=__import__('sys').argv[1]))
