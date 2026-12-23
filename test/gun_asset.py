"""烘焙槍（79-gunasset）：載入時間、大小、繪製次數、每格時間（開／關比較）＋截圖
python3 gun_asset.py [tag]   截圖：out/ga_<tag>_{hip,ads,bot3m,drop,old_hip}.png"""
import asyncio, sys, json, functools, http.server, threading
from harness import *
TAG = sys.argv[1] if len(sys.argv) > 1 else 'a'
GUN = sys.argv[2] if len(sys.argv) > 2 else 'rifle'   # rifle | carbine

PERF = """async () => { const s = window.__strike; const t = (window.__GA_OFF ? 0 : 1);
  for (let k = 0; k < 200 && s.GUNASSET && s.GUNASSET.state === 'loading'; k++) await new Promise((r) => setTimeout(r, 50));
  s.game.manual = true; s.startGame('practice'); s.game.freezeBots = true; for (let i = 0; i < 120; i++) s.step(1/60);
  s.render(); const inf = s.renderer.info; const calls = inf.render.calls, tris = inf.render.triangles;
  // 只畫手上的槍那一層，量它自己的繪製次數
  s.renderer.info.reset(); s.renderer.render(s.vmScene, s.vmCam); const vmCalls = s.renderer.info.render.calls, vmTris = s.renderer.info.render.triangles;
  const N = 60, t0 = performance.now(); for (let i = 0; i < N; i++) { s.step(1/60); s.render(); } s.renderer.getContext().finish();
  const ms = (performance.now() - t0) / N;
  return { ga: s.GUNASSET ? { state: s.GUNASSET.state, ms: s.GUNASSET.ms, kb: Math.round(s.GUNASSET.bytes / 1024), tris: s.GUNASSET.tris, err: s.GUNASSET.err } : null,
    calls, tris, vmCalls, vmTris, frameMs: +ms.toFixed(2) }; }"""

async def run(p, off):
    browser = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
        args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'])
    ctx = await browser.new_context(viewport={'width': 1100, 'height': 520}, device_scale_factor=1, has_touch=True, is_mobile=True)
    if off: await ctx.add_init_script('window.__GA_OFF = true;')
    page = await ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
    srv, url = serve(); t0 = asyncio.get_event_loop().time()
    await page.goto(url); await page.wait_for_function('window.__strike', timeout=60000)
    boot = asyncio.get_event_loop().time() - t0
    r = await page.evaluate(PERF); r['bootS'] = round(boot, 2)
    return browser, page, errors, r

SHOT = ("""(what) => { const s = window.__strike; if (s.getWP().id !== '__GUN__') s.giveWeapon(s.WEAPONS['__GUN__'], true); s.player.ads = what === 'ads'; s.vm().rig.visible = true; for (let i = 0; i < 50; i++) s.step(1/60); s.render(); return true; }""")
BOT = """() => { const s = window.__strike; for (const b of s.bots) { b.alive = false; b.g.visible = false; }
  const b = s.bots.find((x) => x.team === 'B' && !x.rageOnly) || s.bots[0]; s.setHumanLook(b, 'grunt'); s.player.body.pos.set(-30, 0.05, 20); b.primary = s.WEAPONS['__GUN__']; s.botArm(b);
  b.alive = true; b.hp = 100; b.active = true; b.g.visible = true; b.respawnT = Infinity; b.state = 'patrol'; b.target = null; b.phys.vel.set(0, 0, 0);
  for (let i = 0; i < 30; i++) { b.phys.pos.set(-28, 0, 8); b.yaw = Math.PI; s.step(1/60); b.phys.pos.set(-28, 0, 8); b.yaw = Math.PI; s.humanPose(b, 1/60); }
  const c = s.camera, P = b.phys.pos; c.position.set(P.x + 2.4, 1.5, P.z + 1.8); c.lookAt(P.x, 1.25, P.z); c.updateMatrixWorld();
  s.renderer.clear(); s.renderer.render(s.scene, c); return s.renderer.domElement.toDataURL('image/png'); }"""
import base64
async def botshot(page, path):
    url = await page.evaluate(BOT); open(path, 'wb').write(base64.b64decode(url.split(',')[1]))

async def main():
    global SHOT, BOT
    SHOT = SHOT.replace('__GUN__', GUN); BOT = BOT.replace('__GUN__', GUN)
    out = {}
    async with async_playwright() as p:
        for off in (True, False):
            browser, page, errors, r = await run(p, off)
            out['off' if off else 'on'] = r; print('OFF' if off else 'ON', json.dumps(r, ensure_ascii=False))
            ev = page.evaluate
            if off:
                await ev(SHOT, 'hip'); await page.screenshot(path=f'{OUT}/ga_{TAG}_old_hip.png')
                await botshot(page, f'{OUT}/ga_{TAG}_old_bot3m.png')
            else:
                await ev(SHOT, 'hip'); await page.screenshot(path=f'{OUT}/ga_{TAG}_hip.png')
                await ev(SHOT, 'ads'); await page.screenshot(path=f'{OUT}/ga_{TAG}_ads.png')
                # 換彈中間（左手拿著彈匣往上插）
                await ev("() => { const s = window.__strike; s.player.ads = false; for (let i = 0; i < 30; i++) s.step(1/60); s.W.ammo = 1; s.startReload(); const n = Math.round(s.W.reloadDur * 0.5 * 60); for (let i = 0; i < n; i++) s.step(1/60); s.render(); }")
                await page.screenshot(path=f'{OUT}/ga_{TAG}_reload.png')
                await ev("() => { const s = window.__strike; for (let i = 0; i < 300; i++) s.step(1/60); }")
                if GUN in ('pistol', 'deagle'):   # 滑套打空停在後面
                    await ev("() => { const s = window.__strike; s.player.ads = false; s.W.ammo = 0; s.W.since = 2; for (let i = 0; i < 40; i++) s.step(1/60); s.render(); }")
                    await page.screenshot(path=f'{OUT}/ga_{TAG}_lock.png')
                if GUN == 'sniper':   # 拉機柄動畫：開槍後 0.4 秒（抬起、拉到底）；開鏡過渡中（還看得到槍）
                    await ev("() => { const s = window.__strike; s.player.ads = false; for (let i = 0; i < 60; i++) s.step(1/60); s.W.since = 0.40; s.step(1/60); s.render(); }")
                    await page.screenshot(path=f'{OUT}/ga_{TAG}_cycle.png')
                    await ev("() => { const s = window.__strike; s.W.since = 9; s.player.ads = true; for (let i = 0; i < 3; i++) s.step(1/60); s.render(); }")
                    await page.screenshot(path=f'{OUT}/ga_{TAG}_adsT.png')
                if GUN == 'shotgun':   # 泵動：開槍後護木拉到底（q≈0.47）
                    await ev("() => { const s = window.__strike; s.player.ads = false; for (let i = 0; i < 60; i++) s.step(1/60); s.W.pumpT = 0.55 * 0.53 + 1/60; s.step(1/60); s.render(); return s.getGun().userData.pump ? s.getGun().userData.pump.position.z : -1; }")
                    await page.screenshot(path=f'{OUT}/ga_{TAG}_pump.png')
                    print('PUMP z', await ev("() => window.__strike.getGun().userData.pump ? window.__strike.getGun().userData.pump.position.z : -1"))
                await botshot(page, f'{OUT}/ga_{TAG}_bot3m.png')
                # 地上的槍：放在空地上，鏡頭在 1.5 m 外往下看（只畫場景）
                url = await ev("""() => { const s = window.__strike; for (const b of s.bots) { b.alive = false; b.g.visible = false; }
                  const d = s.spawnDrop(Object.assign({}, s.WEAPONS['""" + GUN + """']), 30, 90, -28, 0, 8);   /* 複製一份：基本手槍平常不會掉 */ const p = d.mesh.position; for (let i = 0; i < 90; i++) s.step(1/60);
                  const c = s.camera; c.position.set(p.x + 0.9, p.y + 1.15, p.z + 0.75); c.lookAt(p.x, p.y, p.z); c.updateMatrixWorld();
                  s.renderer.clear(); s.renderer.render(s.scene, c); window.__dropInfo = [p.x, p.y, p.z, d.mesh.geometry.attributes.position.count, d.mesh.material.type, !!d.mesh.material.map];
                  return s.renderer.domElement.toDataURL('image/png'); }""")
                open(f'{OUT}/ga_{TAG}_drop.png', 'wb').write(base64.b64decode(url.split(',')[1])); print('DROP', await ev("() => window.__dropInfo"))
            print('ERR', [e for e in errors if '404' not in e][:6]); await browser.close()
    json.dump(out, open(f'{OUT}/ga_{TAG}_perf.json', 'w'), ensure_ascii=False, indent=1)
if __name__ == "__main__": asyncio.run(main())
