"""玄武無托步槍＋拉槍機的手（共用）：商店、數值、機器人、拉機柄平常不動、打光換彈拉得動、畫面上看得到槍"""
import asyncio, json
from harness import *
res = []
def ok(name, cond, info=''): res.append(bool(cond)); print('PASS' if cond else 'FAIL', name, json.dumps(info, ensure_ascii=False))
CALM = "s.startGame('practice'); s.game.freezeBots = true; for (const b of s.bots) { b.alive = false; b.respawnT = 1e9; }"
async def main():
    async with async_playwright() as p:
        browser, page, errors = await open_game(p); ev = page.evaluate
        await ev("async () => { const s = window.__strike; s.game.manual = true; for (let k = 0; k < 1200 && s.GUNASSET.state === 'loading'; k++) await new Promise((r) => setTimeout(r, 50)); }")
        r = await ev("""() => { const s = window.__strike, it = s.SHOP.find((x) => x.id === 'bullpup'); s.startGame('match'); s.player.money = 3300; const ok = s.buyItem('bullpup'); return [it && it.w.price, ok, s.player.money, s.getWP().id, s.W.ammo]; }""")
        ok('1 商店買得到：$3000、買完就拿在手上、30 發', r == [3000, True, 300, 'bullpup', 30], r)
        r = await ev("""() => { const s = window.__strike, W = s.WEAPONS, b = W.bullpup, o = [W.rifle, W.carbine, W.assault], h = (w, d) => +s.weaponDamage(w, 'body', d, true, true).toFixed(1);
          return { first: [b.base, ...o.map((w) => w.base)], move: [b.move, ...o.map((w) => w.move)], deploy: [b.deploy, ...o.map((w) => w.deploy)], reload: [b.reload, ...o.map((w) => w.reload)], far: [b, ...o].map((w) => +(h(w, 60) / h(w, 5)).toFixed(3)), speed: b.speed, ads: [b.adsRate, W.rifle.adsRate || 7] }; }""")
        ok('2 第一發最準、跑動最穩、舉槍開鏡最快；換彈最慢、遠了掉傷害最多；走路不變慢', all(r['first'][0] < x for x in r['first'][1:]) and all(r['move'][0] < x for x in r['move'][1:]) and all(r['deploy'][0] < x for x in r['deploy'][1:]) and all(r['reload'][0] > x for x in r['reload'][1:]) and all(r['far'][0] < x for x in r['far'][1:]) and r['speed'] >= 0.95 and r['ads'][0] > r['ads'][1], r)
        r = await ev("""() => { const s = window.__strike, n = { atk: {}, def: {} }; s.startGame('match'); for (let k = 0; k < 40; k++) { s.ROUND.score.A = s.ROUND.score.B = 0; s.ROUND.num = 2; for (const b of s.bots) { b.money = 9000; b.primary = null; b.alive = false; } s.startRound(); for (const b of s.bots) if (b.active && b.primary) { const q = n[b.team === s.ROUND.atk ? 'atk' : 'def']; q[b.primary.id] = (q[b.primary.id] || 0) + 1; } } return n; }""")
        a = r['def'].get('bullpup', 0) / max(1, sum(r['def'].values())); ok('3 機器人：守方一部分人買（12–45%），攻方不買', 0.12 < a < 0.45 and not r['atk'].get('bullpup'), [round(a, 2), r])
        r = await ev("""() => { const s = window.__strike; """ + CALM + """ s.giveWeapon(s.WEAPONS.bullpup, true); for (let i = 0; i < 90; i++) s.step(1/60); const U = s.vm().gun.userData; if (!U.charge) return 'no charge node'; let mz = 0; s.INPUT.fire = true; for (let i = 0; i < 60; i++) { s.step(1/120); mz = Math.max(mz, U.charge.position.z); } s.INPUT.fire = false; const shots = 30 - s.W.ammo; for (let i = 0; i < 30; i++) s.step(1/60);
          const pull = (n) => { s.W.ammo = n; s.W.reserve = 60; s.startReload(); let m = 0; while (s.W.reloadT > 0) { s.step(1/120); m = Math.max(m, U.charge.position.z); } return +m.toFixed(3); }; return [shots, +mz.toFixed(4), pull(0), pull(10), +U.charge.position.z.toFixed(4)]; }""")
        ok('4 左邊的拉機柄：開槍不動、打光換彈往後拉約 68 公釐（畫面座標 0.10）、沒打光不拉、最後回原位', isinstance(r, list) and r[0] > 3 and r[1] == 0 and r[2] > 0.09 and r[3] == 0 and r[4] == 0, r)
        # 拉槍機那一刻：把槍身畫成白色、手臂畫成黑色數像素——槍要看得到，不能整把被手臂蓋住
        r = await ev("""() => { const s = window.__strike, T = s.THREE, out = {}; """ + CALM + """ const rd = s.renderer, W = 422, H = 195, rt = new T.WebGLRenderTarget(W, H), px = new Uint8Array(W * H * 4), white = new T.MeshBasicMaterial({ color: 0xffffff }), red = new T.MeshBasicMaterial({ color: 0xff0000 });
          for (const g of ['pistol', 'deagle', 'rifle', 'carbine', 'smg', 'bullpup']) { s.giveWeapon(s.WEAPONS[g], true); s.W.deployT = 0; for (let i = 0; i < 40; i++) s.step(1/60); s.W.ammo = 0; s.W.reserve = 60; s.startReload(); s.W.reloadT = s.W.reloadDur * 0.13; s.step(1/60); const vm = s.vm().gun, U = vm.userData, sv = []; const arms = new Set(); for (const a of [U.armL, U.armR]) a.traverse((o) => arms.add(o));
            vm.traverse((o) => { if (o.isMesh || o.isSprite) { sv.push([o, o.material, o.visible]); if (o.isMesh && (o.userData.gunBody || o === U.mag)) o.material = white; else if (arms.has(o)) o.material = red; else o.visible = false; } });
            rd.setRenderTarget(rt); rd.setClearColor(0, 1); rd.clear(); rd.render(s.vmScene, s.vmCam); rd.readRenderTargetPixels(rt, 0, 0, W, H, px); rd.setRenderTarget(null); let gun = 0, arm = 0; for (let i = 0; i < px.length; i += 4) { if (px[i + 1] > 128) gun++; else if (px[i] > 60) arm++; } for (const [o, m, v] of sv) { o.material = m; o.visible = v; }
            out[g] = [+(100 * gun / W / H).toFixed(1), +(100 * arm / W / H).toFixed(1)]; } return out; }""")
        ok('5 拉槍機那一刻看得到槍：槍身佔畫面夠多、手臂佔不到 25%', all(v[0] > (1.2 if k in ('pistol', 'deagle') else 4) and v[1] < 25 for k, v in r.items()), r)
        r = await ev("() => { const s = window.__strike; return [s.ARMS.ladder.length, s.ARMS.ladder.includes('bullpup'), s.RAGE_ARSENAL.includes('bullpup')]; }"); ok('6 軍備競賽不變；狂暴換槍有這把', r == [8, False, True], r)
        r = await ev("""() => { const s = window.__strike; s.startGame('match'); const b = s.bots.find((x) => x.active && x.team === 'B'); b.kbX = 3; b.kbZ = 0; b.kbT = 0.25; s.ROUND.phase = 'none'; b.alive = false; s.startRound(); let m = 0; for (let i = 0; i < 60; i++) { s.step(1/60); m = Math.max(m, Math.hypot(b.phys.vel.x, b.phys.vel.z)); } return [s.ROUND.phase, +m.toFixed(3)]; }""")
        ok('7 上回合中彈的踉蹌不會帶到下回合的準備時間', r[0] == 'freeze' and r[1] < 0.05, r)
        errs = [e for e in errors if '404' not in e]; ok('8 沒有錯誤', not errs, errs[:4]); await browser.close()
    print(f'{sum(res)}/{len(res)} PASS'); print('ERRORS', errs[:4])
asyncio.run(main())
