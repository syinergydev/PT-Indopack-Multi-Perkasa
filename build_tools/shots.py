import asyncio, http.server, threading, functools, os
from playwright.async_api import async_playwright
ROOT='/home/claude/indopack-site'
S='/tmp/claude-0/-home-claude/87f157e6-e0bb-53d9-a8a7-8614b618a5fb/scratchpad/shots/'
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=ROOT))
threading.Thread(target=srv.serve_forever,daemon=True).start()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,hgt in [(320,700),(375,800),(768,1000),(1024,800),(1440,900)]:
            pg=await b.new_page(viewport={'width':w,'height':hgt})
            errs=[]
            pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
            pg.on('pageerror',lambda e: errs.append('PAGEERR '+str(e)))
            for name in ['index','details-pc','details-sc']:
                await pg.goto(f'http://127.0.0.1:8765/{name}.html'); await pg.wait_for_timeout(500)
                ov=await pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
                print(w,name,'overflow',ov)
                if name=='index' or w in (375,1440):
                    await pg.screenshot(path=f'{S}{name}-{w}.png',full_page=True)
            print(w,'errors',[e for e in errs if 'ERR_' not in e and 'Failed to load resource' not in e][:5], len(errs))
            await pg.close()
        await b.close()
asyncio.run(main())
