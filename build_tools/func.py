import asyncio, http.server, threading, functools
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8767),functools.partial(Q,directory='/home/claude/indopack-site'))
threading.Thread(target=srv.serve_forever,daemon=True).start()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8767/index.html')
        for f,exp in [('pc',6),('ps',2),('lb',1),('sc',1),('all',14)]:
            await pg.click(f'[data-filter="{f}"]'); await pg.wait_for_timeout(100)
            n=await pg.evaluate("[...document.querySelectorAll('.product-card')].filter(c=>!c.hidden).length")
            print(f,n,'OK' if n==exp else 'FAIL')
        print(await pg.evaluate("[...document.querySelectorAll('a[href*=\"wa.me\"]')].map(a=>a.href.split('?')[0]).filter((v,i,a)=>a.indexOf(v)==i)"))
        await pg.goto('http://127.0.0.1:8767/details-pc.html?x#pc-9oz')
        await pg.click('#pc-4oz .spec-thumb'); await pg.wait_for_timeout(200)
        print('lightbox open', await pg.evaluate("document.getElementById('lightbox').open"))
        await pg.keyboard.press('Escape')
        await pg.click('#pc-4oz .gallery-thumbs button:nth-child(2)')
        print('gallery', await pg.evaluate("document.querySelector('#pc-4oz .gallery-main img').src.split('/').pop()"))
        await pg.goto('http://127.0.0.1:8767/details-pb.html'); print(await pg.title(), await pg.inner_text('h1'))
        print('pageerrors',errs)
        await b.close()
asyncio.run(main())
