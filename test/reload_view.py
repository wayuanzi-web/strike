"""所有有彈匣的槍：打光換彈的各階段（伸手抓彈匣、拿走、插回、拍底板、拉槍機）排成一張
python3 reload_view.py TAG [槍,槍...] [fp|left|both]  → out/rv_<tag>.png（每列一把槍）"""
import asyncio, base64, io, json, sys
from harness import *
from PIL import Image
TAG = sys.argv[1] if len(sys.argv) > 1 else 'a'; GUNS = (sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else 'rifle,carbine,bullpup,smg,assault,dmr,sniper,shotgun,pistol,deagle').split(','); MODE = sys.argv[3] if len(sys.argv) > 3 else 'fp'
Q = [0.095, 0.17, 0.42, 0.53, 0.87] if len(sys.argv) < 5 else [float(x) for x in sys.argv[4].split(',')]
JS = """([gun, q, view]) => { const s = window.__strike, T = s.THREE, step = (n) => { for (let i = 0; i < n; i++) s.step(1/60); };
  if (s.getWP().id !== gun) { s.giveWeapon(s.WEAPONS[gun], true); } s.W.reloadT = 0; s.player.ads = false; s.W.deployT = 0; s.W.since = 9; step(20); s.W.ammo = 0; s.W.reserve = 60; s.startReload(); s.W.reloadT = s.W.reloadDur * (1 - q) + 1/60; s.vm().rig.visible = true; step(1);
  if (view === 'fp') s.render(); else { const g = s.vm().gun; g.updateMatrixWorld(true); const c = g.localToWorld(new T.Vector3(0, -0.06, -0.12)), cam = new T.PerspectiveCamera(34, 1100 / 520, 0.01, 10), d = g.localToWorld(new T.Vector3(-0.9, 0.12, 0.12)); if (view === 'right') d.copy(g.localToWorld(new T.Vector3(0.9, 0.2, 0.1))); cam.position.copy(d); cam.lookAt(c); cam.updateMatrixWorld(); const r = s.renderer; r.setClearColor(0x4a4f57, 1); r.clear(); r.render(s.vmScene, cam); }
  return s.renderer.domElement.toDataURL('image/jpeg', 0.9); }"""
async def main():
    async with async_playwright() as p:
        browser, page, errors = await open_game(p, w=1100, h=520)
        await page.evaluate("async () => { const s = window.__strike; s.game.manual = true; for (let k = 0; k < 1200 && s.GUNASSET.state === 'loading'; k++) await new Promise((r) => setTimeout(r, 50)); s.startGame('practice'); s.game.freezeBots = true; for (const b of s.bots) { b.alive = false; b.g.visible = false; b.respawnT = 1e9; } for (let i = 0; i < 40; i++) s.step(1/60); }")
        views = ['fp', 'left'] if MODE == 'both' else [MODE]; W, H = (330, 156) if len(Q) > 4 else (550, 260); c = Image.new('RGB', (W * len(Q), H * len(GUNS) * len(views)))
        for j, g in enumerate(GUNS):
            for v, view in enumerate(views):
                for i, q in enumerate(Q):
                    u = await page.evaluate(JS, [g, q, view]); c.paste(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB').resize((W, H), Image.LANCZOS), (i * W, (j * len(views) + v) * H))
        c.save(f'{OUT}/rv_{TAG}.png'); print('ERR', [e for e in errors if '404' not in e][:5]); await browser.close()
asyncio.run(main())
