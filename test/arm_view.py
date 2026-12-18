"""烘焙手臂的擺姿勢檢查：第一人稱＋側面＋下面三個角度（只畫手上的槍那一層）
python3 arm_view.py TAG GUN [hip|ads]   → out/av_<tag>_<gun>_{fp,side,low}.png"""
import asyncio, sys, json, base64
from harness import *
sys.argv += [''] * 4
TAG, GUN, MODE = sys.argv[1] or 'a', sys.argv[2] or 'rifle', sys.argv[3] or 'hip'
import gun_asset as GA, os
POSE = json.load(open(sys.argv[5])) if len(sys.argv) > 5 and sys.argv[5] and os.path.exists(sys.argv[5]) else None
sys.argv += ['']
VIEW = """(a) => { const [gun, mode, view, pose] = a; const s = window.__strike, T = s.THREE;
  if (!s.WEAPONS[gun]) s.setViewmodel(gun); else if (s.getWP().id !== gun) s.giveWeapon(s.WEAPONS[gun], true); s.player.ads = mode === 'ads'; s.vm().rig.visible = true;
  const G = s.vm().gun; if (pose) for (const side of ['r', 'l']) if (pose[side]) { const m = side === 'r' ? G.userData.armR : G.userData.armL; Object.assign(m.userData.arm.P, pose[side]); window.__armDbg.armPose(m); }
  for (let i = 0; i < 50; i++) s.step(1/60);
  if (view === 'fp') { s.render(); return s.renderer.domElement.toDataURL('image/png'); }
  const g = s.vm().gun, body = g.children.find((m) => m.name === 'gaBody') || g; g.updateMatrixWorld(true); const b = new T.Box3().setFromObject(body), c = b.getCenter(new T.Vector3()); if (view.endsWith('R')) { const r = g.userData.armR; c.setFromMatrixPosition(r.skeleton.bones[1].matrixWorld); }
  const cam = new T.PerspectiveCamera(30, 1100 / 520, 0.01, 10);
  const D = view.endsWith('R') ? 0.45 : 1.4; if (view.startsWith('side')) cam.position.set(c.x + D, c.y + 0.05, c.z); else if (view.startsWith('low')) cam.position.set(c.x - 0.4 * D, c.y - 0.7 * D, c.z + 0.5 * D); else if (view.startsWith('back')) cam.position.set(c.x + 0.2 * D, c.y + 0.3 * D, c.z + D); else cam.position.set(c.x - D, c.y + 0.25 * D, c.z + 0.15 * D);
  cam.lookAt(c); cam.updateMatrixWorld(); const r = s.renderer; r.setClearColor(0x30343a, 1); r.clear(); r.render(s.vmScene, cam);
  return r.domElement.toDataURL('image/png'); }"""
async def main():
    async with async_playwright() as p:
        if os.environ.get('ARMS_OFF'):   # 比較用：烘焙的槍＋原本程式畫的手
            _np = GA.async_playwright
            orig = GA.run
            async def run2(p, off):
                b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
                ctx = await b.new_context(viewport={'width': 1100, 'height': 520}, device_scale_factor=1, has_touch=True, is_mobile=True)
                await ctx.add_init_script('window.__ARMS_OFF = true;')
                pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                srv, url = serve(); await pg.goto(url); await pg.wait_for_function('window.__strike', timeout=60000)
                r = await pg.evaluate(GA.PERF); return b, pg, errs, r
            browser, page, errors, r = await run2(p, False)
        else:
            browser, page, errors, r = await GA.run(p, False)
        print(json.dumps(r['ga'], ensure_ascii=False))
        VAR = POSE['variants'] if POSE and 'variants' in POSE else [dict(POSE or {}, tag='')]
        for pv in VAR:
            for v in (sys.argv[4].split(',') if sys.argv[4] else ('fp', 'side', 'low', 'left', 'sideR', 'leftR', 'backR')):
                url = await page.evaluate(VIEW, [pv.get('gun', GUN), pv.get('mode', MODE), v, pv]); open(f'{OUT}/av_{TAG}{pv["tag"]}_{pv.get("gun", GUN)}_{v}.png', 'wb').write(base64.b64decode(url.split(',')[1]))
        print('ERR', [e for e in errors if '404' not in e][:6]); await browser.close()
asyncio.run(main())
