"""每格時間前後比較（交錯跑、同一個場景：模擬一步＋軟體繪圖一格）：python3 frame_ab.py <之前的 worktree> <之後的 worktree> [輪數]；要在沒有別的東西在跑的時候量"""
import asyncio, sys, json, statistics as S, pathlib
import harness as H
from harness import *
JS="""async (mp) => { const s = window.__strike; s.game.manual = true; if (s.getMap().id !== mp) s.switchMap(mp); s.startGame('match'); for (let i = 0; i < 60; i++) s.step(1/60);
 for (let k = 0; k < 900 && s.GUNASSET.state === 'loading'; k++) await new Promise((r) => setTimeout(r, 50)); await new Promise((r) => setTimeout(r, 4000)); s.player.hp = 1e6;
 for (let i = 0; i < 60 * 8; i++) s.step(1/60);
 const gl = s.renderer.getContext(), px = new Uint8Array(4), fin = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); s.render(); fin();
 const st = [], rd = []; for (let i = 0; i < 240; i++) { s.player.hp = 1e6; const t0 = performance.now(); s.step(1/60); st.push(performance.now() - t0); if (i % 8 === 0) { const t1 = performance.now(); s.render(); fin(); rd.push(performance.now() - t1); } }
 const q = (a, p) => { a = [...a].sort((x, y) => x - y); return a[Math.floor(a.length * p)]; }; return { st: q(st, .5), st95: q(st, .95), rd: q(rd, .5), rd95: q(rd, .95), calls: s.renderer.info.render.calls, tris: s.renderer.info.render.triangles }; }"""
async def main():
    N=int(sys.argv[3]) if len(sys.argv)>3 else 4; res={}
    async with async_playwright() as p:
        for k in range(N):
            for n in ((1,2) if k%2==0 else (2,1)):
                H.DIST=pathlib.Path(sys.argv[n])/'src/dist'
                for mp in ('dawn','market'):
                    b,page,e=await open_game(p); res.setdefault((n,mp),[]).append(await page.evaluate(JS,mp)); await b.close()
    for (n,mp),L in sorted(res.items(),key=lambda a:a[0][::-1]): print(mp,['','before','after'][n],{k:round(S.median(x[k] for x in L),2) for k in L[0]},'runs step',[round(x['st'],2) for x in L],'render',[round(x['rd'],1) for x in L])
asyncio.run(main())
