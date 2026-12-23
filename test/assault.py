"""虎賁突擊步槍＋換彈抓彈匣（共用）：商店、數值、機器人、拉機柄、彈匣和手一起動、打斷換彈會歸位"""
import asyncio, json
from harness import *
res = []
def ok(name, cond, info=''): res.append(bool(cond)); print('PASS' if cond else 'FAIL', name, json.dumps(info, ensure_ascii=False))
async def main():
    async with async_playwright() as p:
        browser, page, errors = await open_game(p); ev = page.evaluate
        await ev("async () => { const s = window.__strike; s.game.manual = true; for (let k = 0; k < 1200 && s.GUNASSET.state === 'loading'; k++) await new Promise((r) => setTimeout(r, 50)); }")
        r = await ev("""() => { const s = window.__strike, it = s.SHOP.find((x) => x.id === 'assault'); s.startGame('match'); s.player.money = 3000; const ok = s.buyItem('assault'); return [it && it.w.price, ok, s.player.money, s.getWP().id, s.W.ammo]; }""")
        ok('1 商店買得到：$2700、買完就拿在手上、30 發', r == [2700, True, 300, 'assault', 30], r)
        r = await ev("""() => { const s = window.__strike, a = s.WEAPONS.assault, b = s.WEAPONS.rifle, h = (w, d) => +s.weaponDamage(w, 'head', d, true, true).toFixed(1); return { head: [h(a, 5), h(a, 60), h(b, 5), h(b, 60)], body: [+s.weaponDamage(a, 'body', 15, true, true).toFixed(1), +s.weaponDamage(b, 'body', 15, true, true).toFixed(1)], rpm: [Math.round(60 / a.rate), Math.round(60 / b.rate)], rec: [a.recoilK, b.recoilK], move: [a.move, b.move] }; }""")
        ok('2 比曙七痛、射速慢、後座大、跑動更不準；60 公尺戴頭盔爆頭一發倒（曙七不行）', r['head'][1] >= 100 > r['head'][3] and r['body'][0] > r['body'][1] and r['rpm'][0] < r['rpm'][1] and r['rec'][0] > r['rec'][1] and r['move'][0] > r['move'][1], r)
        r = await ev("""() => { const s = window.__strike, n = { atk: {}, def: {} }; s.startGame('match'); for (let k = 0; k < 40; k++) { s.ROUND.score.A = s.ROUND.score.B = 0; s.ROUND.num = 2; for (const b of s.bots) { b.money = 9000; b.primary = null; b.alive = false; } s.startRound(); for (const b of s.bots) if (b.active && b.primary) { const q = n[b.team === s.ROUND.atk ? 'atk' : 'def']; q[b.primary.id] = (q[b.primary.id] || 0) + 1; } } return n; }""")
        a = r['atk'].get('assault', 0) / max(1, sum(r['atk'].values())); ok('3 機器人：攻方一部分人買（20–55%），守方不買', 0.2 < a < 0.55 and not r['def'].get('assault'), [round(a, 2), r])
        r = await ev("""() => { const s = window.__strike; s.startGame('practice'); s.game.freezeBots = true; for (const b of s.bots) { b.alive = false; b.respawnT = 1e9; } s.giveWeapon(s.WEAPONS.assault, true); for (let i = 0; i < 90; i++) s.step(1/60); const U = s.vm().gun.userData, z = []; if (!U.charge) return 'no charge node'; s.INPUT.fire = true; for (let i = 0; i < 60; i++) { s.step(1/120); z.push(U.charge.position.z); } s.INPUT.fire = false; for (let i = 0; i < 30; i++) s.step(1/60); let peaks = 0; for (let i = 1; i < z.length - 1; i++) if (z[i] > 0.05 && z[i] >= z[i - 1] && z[i] > z[i + 1]) peaks++; return [+Math.max(...z).toFixed(3), peaks, +U.charge.position.z.toFixed(4), 30 - s.W.ammo]; }""")
        ok('4 拉機柄每發往後約 75 公釐（畫面座標 0.11）再回來', isinstance(r, list) and r[0] > 0.09 and abs(r[1] - r[3]) <= 1 and r[2] == 0, r)
        r = await ev("""() => { const s = window.__strike, T = s.THREE, out = {}, v = new T.Vector3(), inv = new T.Matrix4(); s.startGame('practice'); s.game.freezeBots = true; for (const b of s.bots) { b.alive = false; b.respawnT = 1e9; }
          const tipInMag = (U) => { s.vm().rig.updateMatrixWorld(true); v.setFromMatrixPosition(U.armL.skeleton.bones[10].matrixWorld); return v.applyMatrix4(inv.copy(U.mag.matrixWorld).invert()).toArray(); };   // 中指第三節在彈匣座標裡的位置
          for (const g of ['rifle', 'carbine', 'smg', 'assault', 'bullpup', 'dmr', 'sniper', 'shotgun', 'pistol', 'deagle']) { s.giveWeapon(s.WEAPONS[g], true); s.W.deployT = 0; for (let i = 0; i < 60; i++) s.step(1/60); const U = s.vm().gun.userData; if (!U.grab) { out[g] = 'no grab'; continue; }
            const rest = U.armL.skeleton.bones.map((b) => b.quaternion.toArray()).flat(), lp = U.leftArm.position.toArray(); s.W.ammo = 0; s.W.reserve = 60; s.startReload(); const pts = []; let mx = 0; while (s.W.reloadT > 0) { s.step(1/120); const base = s.getWP().reload / s.W.reloadDur, p = (1 - s.W.reloadT / s.W.reloadDur) / base; if (p > 0.13 && p < 0.31) { pts.push(tipInMag(U)); mx = Math.max(mx, U.mag.position.length()); } }
            for (let i = 0; i < 3; i++) s.step(1/60); let slip = 0; for (const q of pts) slip = Math.max(slip, Math.hypot(q[0] - pts[0][0], q[1] - pts[0][1], q[2] - pts[0][2]));
            const now = U.armL.skeleton.bones.map((b) => b.quaternion.toArray()).flat(), back = Math.max(...now.map((x, i) => Math.abs(x - rest[i])), ...U.leftArm.position.toArray().map((x, i) => Math.abs(x - lp[i])), U.mag.position.distanceTo(new T.Vector3(0, U.magY, 0)), Math.abs(U.mag.rotation.x)); out[g] = [pts.length, +mx.toFixed(2), +slip.toFixed(4), +back.toFixed(4)]; }
          return out; }""")
        ok('5 十把槍：拿走彈匣時手指跟著彈匣不滑（< 2 公釐），換完手和彈匣都回原位', all(isinstance(x, list) and x[0] > 10 and x[1] > 0.2 and x[2] < 0.002 and x[3] < 0.001 for x in r.values()), r)
        r = await ev("""() => { const s = window.__strike, T = s.THREE, out = []; s.giveWeapon(s.WEAPONS.assault, true); s.W.deployT = 0; for (let i = 0; i < 40; i++) s.step(1/60); const U = s.vm().gun.userData; s.W.ammo = 0; s.W.reserve = 60; s.startReload(); let mr = 0, mz = 0; while (s.W.reloadT > 0) { s.step(1/120); mr = Math.max(mr, U.mag.rotation.x); if (1 - s.W.reloadT / s.W.reloadDur > 0.8) mz = Math.max(mz, U.charge.position.z); } out.push(+mr.toFixed(2), +mz.toFixed(3));
          s.W.ammo = 10; s.startReload(); mz = 0; while (s.W.reloadT > 0) { s.step(1/120); mz = Math.max(mz, U.charge.position.z); } out.push(+mz.toFixed(3));
          s.W.ammo = 0; s.startReload(); for (let i = 0; i < 40; i++) s.step(1/60); const mid = U.mag.position.length(); s.equip('secondary'); for (let i = 0; i < 30; i++) s.step(1/60); s.equip('primary'); for (let i = 0; i < 5; i++) s.step(1/60); out.push(mid > 0.05, +U.mag.position.length().toFixed(4), U.mag.visible); return out; }""")
        ok('6 虎賁：彈匣轉著卸（約 0.6 弧度）；打光才由右手拉機柄；換到一半切槍再切回來會歸位', r[0] > 0.5 and r[1] > 0.1 and r[2] == 0 and r[3:] == [True, 0, True], r)
        r = await ev("() => { const s = window.__strike; return [s.ARMS.ladder.length, s.ARMS.ladder.includes('assault'), s.RAGE_ARSENAL.includes('assault')]; }")
        ok('7 軍備競賽維持 8 關不變；狂暴換槍有這把', r == [8, False, True], r)
        errs = [e for e in errors if '404' not in e]; ok('8 沒有錯誤', not errs, errs[:4]); await browser.close()
    print(f'{sum(res)}/{len(res)} PASS'); print('ERRORS', errs[:4])
asyncio.run(main())
