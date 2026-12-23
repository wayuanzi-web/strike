"""輕機槍的畫面檢查：腰射、開鏡、換彈各階段、撿槍、打剩幾發（只看手上那層的側面也畫）
python3 lmg_view.py TAG [槍 id]   → out/lv_<tag>_*.png ＋ out/lv_<tag>_sheet.png"""
import asyncio, sys, json, base64
from harness import *
from PIL import Image
TAG = sys.argv[1] if len(sys.argv) > 1 else 'a'; GUN = sys.argv[2] if len(sys.argv) > 2 else 'lmg'
SHOT = """(a) => { const [gun, what, v] = a, s = window.__strike, T = s.THREE, step = (n) => { for (let i = 0; i < n; i++) s.step(1/60); };
  if (s.getWP().id !== gun) { s.giveWeapon(s.WEAPONS[gun], true); step(90); } s.W.reloadT = 0; s.player.ads = false; s.W.ammo = s.getWP().mag; s.W.reserve = 100; s.vm().rig.visible = true; step(40);
  if (what === 'ads' || what === 'adsfire') { s.player.ads = true; step(50); if (what === 'adsfire') { s.INPUT.fire = true; step(14); s.INPUT.fire = false; } }
  if (what === 'fire') { s.INPUT.fire = true; step(20); s.INPUT.fire = false; }
  if (what === 'last') { s.W.ammo = 4; step(10); }
  if (what === 'reload') { s.W.ammo = 1; s.startReload(); step(Math.round(s.W.reloadDur * v * 60)); }
  if (what === 'pick') { s.W.pickT = 0.55; step(Math.round(0.55 * v * 60)); }
  if (what !== 'side' && what !== 'left' && what !== 'top') { s.render(); return s.renderer.domElement.toDataURL('image/png'); }
  if (v) { s.W.ammo = 1; s.startReload(); step(Math.round(s.W.reloadDur * v * 60)); }
  const g = s.vm().gun, body = g.children.find((m) => m.name === 'gaBody') || g; g.updateMatrixWorld(true); const c = new T.Box3().setFromObject(body).getCenter(new T.Vector3()), cam = new T.PerspectiveCamera(30, 1100 / 520, 0.01, 10);
  cam.position.set(c.x + (what === 'side' ? 1.7 : what === 'left' ? -1.1 : -0.7), c.y + (what === 'top' ? 1.0 : 0.25), c.z + (what === 'top' ? 0.8 : 0.35)); cam.lookAt(c); cam.updateMatrixWorld(); const r = s.renderer; r.setClearColor(0x30343a, 1); r.clear(); r.render(s.vmScene, cam); return r.domElement.toDataURL('image/png'); }"""
VIEWS = [('hip', 0), ('ads', 0), ('fire', 0), ('adsfire', 0), ('side', 0), ('left', 0)] if GUN != 'lmg' else [('hip', 0), ('ads', 0), ('fire', 0), ('last', 0), ('reload', 0.1), ('reload', 0.2), ('reload', 0.31), ('reload', 0.54), ('reload', 0.72), ('reload', 0.87), ('pick', 0.4), ('adsfire', 0)]
async def main():
    async with async_playwright() as p:
        browser, page, errors = await open_game(p, w=1100, h=520)
        r = await page.evaluate("async () => { const s = window.__strike; s.game.manual = true; for (let k = 0; k < 600 && s.GUNASSET.state === 'loading'; k++) await new Promise((r) => setTimeout(r, 50)); s.startGame('practice'); s.game.freezeBots = true; for (let i = 0; i < 60; i++) s.step(1/60); return [s.GUNASSET.state, s.GUNASSET.err, s.GUNASSET.guns]; }")
        print(json.dumps(r)); ims = []
        for what, v in VIEWS:
            url = await page.evaluate(SHOT, [GUN, what, v]); f = f'{OUT}/lv_{TAG}_{what}{int(v * 100) or ""}.png'; open(f, 'wb').write(base64.b64decode(url.split(',')[1])); ims.append(Image.open(f).convert('RGB').resize((550, 260)))
        c = Image.new('RGB', (1100, 260 * ((len(ims) + 1) // 2)))
        for i, im in enumerate(ims): c.paste(im, ((i % 2) * 550, (i // 2) * 260))
        c.save(f'{OUT}/lv_{TAG}_sheet.png'); print('ERR', [e for e in errors if '404' not in e][:5]); await browser.close()
asyncio.run(main())
