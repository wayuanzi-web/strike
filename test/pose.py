"""調手的姿勢用：同一刻畫出好幾種姿勢比較。python3 pose.py out.png variants.json（[{gun, q（換彈進度，-1＝平常）, pull|hold|rest:{w,f,n,e,c}, rig:[轉xyz,移xyz], view, cam}]）"""
import asyncio, base64, io, json, sys

from harness import *
from PIL import Image, ImageDraw
OUTF, V = sys.argv[1], json.load(open(sys.argv[2]))
JS = """([v]) => { const s = window.__strike, T = s.THREE, gun = v.gun, q = v.q, step = (n) => { for (let i = 0; i < n; i++) s.step(1/60); };
  if (s.getWP().id !== gun) s.giveWeapon(s.WEAPONS[gun], true); s.W.reloadT = 0; s.player.ads = false; s.W.deployT = 0; s.W.since = 9; step(20);
  const G = s.vm().gun.userData.grab; if (v.pull) { window.__o = window.__o || {}; window.__o[gun] = window.__o[gun] || JSON.parse(JSON.stringify(G.pull || {})); G.pull = Object.assign({}, window.__o[gun], v.pull); } if (v.hold) G.hold = Object.assign({}, G.hold, v.hold); if (v.rest) Object.assign(s.vm().gun.userData.armL.userData.arm.P, v.rest);
  s.W.ammo = 0; s.W.reserve = 60; if (q >= 0) { s.startReload(); s.W.reloadT = s.W.reloadDur * (1 - q) + 1/60; } s.vm().rig.visible = true; if (v.rest) { s.W.ammo = 30; } step(1);
  const R = s.vm().rig; if (v.rig) { const r = v.rig; R.rotation.x += r[0]; R.rotation.y += r[1]; R.rotation.z += r[2]; R.position.x += r[3]; R.position.y += r[4]; R.position.z += r[5]; }
  R.updateMatrixWorld(true);
  if (!v.view || v.view === 'fp') s.render(); else { const g = s.vm().gun; const c = g.localToWorld(new T.Vector3(...(v.at || [0, -0.04, -0.1]))), cam = new T.PerspectiveCamera(34, 1100 / 520, 0.01, 10); cam.position.copy(g.localToWorld(new T.Vector3(...(v.cam || [-0.9, 0.15, 0.2])))); cam.lookAt(c); cam.updateMatrixWorld(); const r = s.renderer; r.setClearColor(0x4a4f57, 1); r.clear(); r.render(s.vmScene, cam); }
  return s.renderer.domElement.toDataURL('image/jpeg', 0.92); }"""
async def main():
    async with async_playwright() as p:
        b, page, e = await open_game(p, w=1100, h=520)
        await page.evaluate("async () => { const s = window.__strike; s.game.manual = true; for (let k = 0; k < 1200 && s.GUNASSET.state === 'loading'; k++) await new Promise((r) => setTimeout(r, 50)); s.startGame('practice'); s.game.freezeBots = true; for (const b of s.bots) { b.alive = false; b.g.visible = false; b.respawnT = 1e9; } for (let i = 0; i < 40; i++) s.step(1/60); }")
        W, H = 690, 400; cols = 2; c = Image.new('RGB', (W * cols, H * ((len(V) + cols - 1) // cols)))
        for i, v in enumerate(V):
            if i == 0 or v['gun'] != V[i - 1]['gun']: await page.evaluate("async (g) => { const s = window.__strike; s.giveWeapon(s.WEAPONS[g], true); for (let k = 0; k < 400 && !(s.vm().gun.userData.ga); k++) { s.step(1/60); await new Promise((r) => setTimeout(r, 50)); } }", v['gun'])
            u = await page.evaluate(JS, [v]); im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); w, h = im.size
            im = im.crop((int(w * .30), int(h * .30), int(w * 1.0), h)) if v.get('view', 'fp') == 'fp' else im; r = min(W / im.width, H / im.height); im = im.resize((int(im.width * r), int(im.height * r)))
            c.paste(im, ((i % cols) * W, (i // cols) * H)); ImageDraw.Draw(c).text(((i % cols) * W + 6, (i // cols) * H + 6), f"{i} {v['gun']} q={v['q']}", fill=(255, 255, 0))
        c.save(OUTF); print('ERR', [x for x in e if '404' not in x][:3]); await b.close()
asyncio.run(main())
