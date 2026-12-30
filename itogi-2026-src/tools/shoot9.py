import asyncio,sys,os
os.makedirs('/tmp/shots',exist_ok=True)
from playwright.async_api import async_playwright
T=[int(x) for x in sys.argv[1].split(',')]
VW,VH=[int(x) for x in (sys.argv[2] if len(sys.argv)>2 else '390,844').split(',')]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':VW,'height':VH},device_scale_factor=1.5)
        pg.on('pageerror',lambda e:print('ERR',e))
        await pg.goto('file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../itogi-2026/index.html')))
        await pg.wait_for_timeout(300)
        await pg.screenshot(path='/tmp/shots/start.png')
        await pg.evaluate("document.getElementById('go').click()")
        for i in range(17):
            if i: await pg.keyboard.press('ArrowRight')
            last=0
            for t in T:
                await pg.wait_for_timeout(t-last); last=t
                await pg.screenshot(path=f'/tmp/shots/v{i+1:02d}_{t}.png')
        await b.close()
asyncio.run(main())
