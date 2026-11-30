import asyncio, http.server, threading, functools
from playwright.async_api import async_playwright
ROOT='/home/claude/indopack-site'
S='/tmp/claude-0/-home-claude/87f157e6-e0bb-53d9-a8a7-8614b618a5fb/scratchpad/shots/'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8766),functools.partial(Q,directory=ROOT))
threading.Thread(target=srv.serve_forever,daemon=True).start()
async def scroll(pg):
    await pg.evaluate('''async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}window.scrollTo(0,0)}''')
    await pg.wait_for_timeout(600)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
        await pg.goto('http://127.0.0.1:8766/index.html'); await scroll(pg)
        await pg.screenshot(path=S+'d-hero.png')
        for sel,n in [('#products','d-products'),('#certification','d-cert'),('#why-us','d-why'),('#contact','d-contact')]:
            await pg.evaluate(f"document.querySelector('{sel}').scrollIntoView()"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=S+n+'.png')
        await pg.goto('http://127.0.0.1:8766/details-pc.html'); await scroll(pg)
        await pg.screenshot(path=S+'d-detail.png')
        m=await b.new_page(viewport={'width':375,'height':800})
        await m.goto('http://127.0.0.1:8766/index.html'); await scroll(m)
        await m.screenshot(path=S+'m-hero.png')
        await m.click('.nav-toggle'); await m.wait_for_timeout(400); await m.screenshot(path=S+'m-nav.png')
        await m.click('.nav-toggle'); await m.evaluate("document.querySelector('#products').scrollIntoView()"); await m.wait_for_timeout(300)
        await m.screenshot(path=S+'m-products.png')
        await b.close()
asyncio.run(main())
