"""烘焙手臂的效能：同一個瀏覽器設定，烘焙槍＋程式畫的手 vs 烘焙槍＋烘焙手臂，各量 N 次取中位數（每格毫秒、手上那層的繪製次數）"""
import asyncio, sys, json, statistics
from harness import *
import gun_asset as GA
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3
async def one(p, off):
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = await b.new_context(viewport={'width': 1100, 'height': 520}, device_scale_factor=1, has_touch=True, is_mobile=True)
    if off: await ctx.add_init_script('window.__ARMS_OFF = true;')
    pg = await ctx.new_page(); srv, url = serve(); await pg.goto(url); await pg.wait_for_function('window.__strike', timeout=60000)
    r = await pg.evaluate(GA.PERF); await b.close(); return r
async def main():
    res = {'old': [], 'new': []}
    async with async_playwright() as p:
        for k in range(N):
            for off in (True, False): r = await one(p, off); res['old' if off else 'new'].append(r)
    for k, L in res.items(): print(k, 'frameMs median', statistics.median(x['frameMs'] for x in L), [x['frameMs'] for x in L], 'vmCalls', L[0]['vmCalls'], 'vmTris', L[0]['vmTris'], 'kb', L[0]['ga']['kb'])
asyncio.run(main())
