"""離線快取（sw.js）：有一把槍的模型抓不到也裝得起來、其他槍載過後收進快取、斷線後頁面和模型都開得起來、升版時沒改的模型沿用舊快取"""
import asyncio, functools, http.server, json, pathlib, re, shutil, sys, tempfile, threading
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent; res = []
def ok(n, c, i=''): res.append(bool(c)); print('PASS' if c else 'FAIL', n, json.dumps(i, ensure_ascii=False))
BLOCK = {'smg_fp', 'pistol_fp'}; HITS = []
def serve(d):
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
        def do_GET(self):
            m = re.search(r'guns/(\w+)\.glb', self.path)
            if m: HITS.append(m.group(1))
            if m and m.group(1) in BLOCK: self.send_error(500); return
            super().do_GET()
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(d))); threading.Thread(target=s.serve_forever, daemon=True).start(); return s
REG = "async () => { const r = await navigator.serviceWorker.register('sw.js'); await navigator.serviceWorker.ready; for (let i = 0; i < 100 && !navigator.serviceWorker.controller; i++) await new Promise((q) => setTimeout(q, 100)); return !!navigator.serviceWorker.controller; }"
KEYS = "async () => { const o = {}; for (const k of await caches.keys()) o[k] = (await (await caches.open(k)).keys()).map((r) => r.url.split('/').pop()); return o; }"
async def main():
    d = pathlib.Path(tempfile.mkdtemp()); 
    for f in ['index.html', 'three.module.min.js', 'sw.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png']: shutil.copy(ROOT / f, d / f)
    shutil.copytree(ROOT / 'assets', d / 'assets'); srv = serve(d); url = f'http://127.0.0.1:{srv.server_port}/'
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        c = await b.new_context(); page = await c.new_page(); await page.goto(url); await page.wait_for_function('window.__strike', timeout=60000)
        r = await page.evaluate(REG); k = await page.evaluate(KEYS); L = list(k.values())[0]
        ok('1 有兩個模型抓不到（500），離線快取照樣裝好並接手', r and 'index.html' in L and any(x.startswith('rifle_fp') for x in L) and not any(x.startswith('pistol_fp') for x in L), L)
        await page.reload(); await page.wait_for_function("window.__strike && window.__strike.GUNASSET.state !== 'loading'", timeout=180000)
        g = await page.evaluate('() => [window.__strike.GUNASSET.state, window.__strike.GUNASSET.err, Object.keys(window.__strike.GUNASSET.guns).filter((k) => window.__strike.GUNASSET.guns[k].tris)]')
        ok('2 抓不到的槍留著程式畫的版本，其他照常換上', g[0] == 'ok' and 'smg' not in g[2] and 'lmg' in g[2], g)
        await page.wait_for_timeout(3000); L = list((await page.evaluate(KEYS)).values())[0]; n = sum(x.split('?')[0].endswith('.glb') for x in L); tot = len(list((d / 'assets/guns').glob('*.glb')))
        ok('3 載過的模型都收進快取（全部只差抓不到的兩個）', n == tot - 2, [n, tot])
        BLOCK.clear(); await c.set_offline(True); srv2 = srv; srv.shutdown(); await page.reload(); await page.wait_for_function("window.__strike && window.__strike.GUNASSET.state !== 'loading'", timeout=180000)
        g = await page.evaluate('() => [window.__strike.GUNASSET.state, Object.keys(window.__strike.GUNASSET.guns).filter((k) => window.__strike.GUNASSET.guns[k].tris)]')
        ok('4 斷線後重新整理：頁面開得起來、輕機槍模型也在', g[0] == 'ok' and 'lmg' in g[1], g)
        await b.close()
        # 升版：快取名稱換了、只有一把槍的雜湊變了 → 其他不重新下載
        srv = serve(d); url = f'http://127.0.0.1:{srv.server_port}/'; b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        c = await b.new_context(); page = await c.new_page(); await page.goto(url); await page.wait_for_function('window.__strike', timeout=60000); await page.evaluate(REG)
        await page.reload(); await page.wait_for_function("window.__strike && window.__strike.GUNASSET.state !== 'loading'", timeout=180000); await page.wait_for_timeout(3000)
        s = (d / 'sw.js').read_text(); s = re.sub(r"strike-\d+", 'strike-99999999999999', s); old = re.search(r'"rifle_fp": "(\w+)"', s).group(1); s = s.replace(old, 'deadbeef'); (d / 'sw.js').write_text(s)
        i = (d / 'index.html').read_text().replace(old, 'deadbeef'); (d / 'index.html').write_text(i); HITS.clear()
        await page.evaluate("async () => { const r = await navigator.serviceWorker.getRegistration(); await r.update(); for (let i = 0; i < 100; i++) { const k = await caches.keys(); if (k.length === 1 && k[0].endsWith('99')) break; await new Promise((q) => setTimeout(q, 100)); } }")
        await page.reload(); await page.wait_for_function("window.__strike && window.__strike.GUNASSET.state !== 'loading'", timeout=180000); await page.wait_for_timeout(1500); k = await page.evaluate(KEYS)
        ok('5 升版：舊快取清掉、只重新下載有改的那把', len(k) == 1 and set(HITS) == {'rifle_fp'}, [list(k), HITS]); await b.close()
    print(f'{sum(res)}/{len(res)} PASS')
asyncio.run(main())
