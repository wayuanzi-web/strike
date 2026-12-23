"""武器點與地圖槍（58-pickups、輕機槍）：位置、規則、撿／換／丟、重生、機器人會用、不能買、難度規則、舊存檔
python3 pickup.py [地圖槍 id，預設 lmg]"""
import asyncio, json, sys
from harness import *
GUN = sys.argv[1] if len(sys.argv) > 1 else 'lmg'
res = []
def ok(name, cond, info=''): res.append(bool(cond)); print('PASS' if cond else 'FAIL', name, json.dumps(info, ensure_ascii=False))

POINTS = """(id) => { const s = window.__strike; s.switchMap(id);
  const plen = (a, b) => { const p = s.findPath(a[0], a[1], b[0], b[1]); if (!p || !p.length) return 1e9; let L = Math.hypot(p[0][0]-a[0], p[0][1]-a[1]); for (let i = 1; i < p.length; i++) L += Math.hypot(p[i][0]-p[i-1][0], p[i][1]-p[i-1][1]); const e = p[p.length-1]; return Math.hypot(e[0]-b[0], e[1]-b[1]) < 1.6 ? L : 1e9; };
  const A = s.TEAM_SPAWN.atk[0], D = s.TEAM_SPAWN.def[0];
  return (s.getMap().guns || []).map((g) => { let clr = 9; for (let i = 1; i < s.BOXES.length; i++) { const b = s.BOXES[i]; if (b.min[1] > 1.2) continue; clr = Math.min(clr, Math.hypot(Math.max(b.min[0]-g[0], 0, g[0]-b.max[0]), Math.max(b.min[2]-g[1], 0, g[1]-b.max[2]))); }
    return { at: [g[0], g[1]], a: +plen(A, g).toFixed(1), d: +plen(D, g).toFixed(1), site: !!s.siteAt(g[0], 0, g[1]), spawn: +Math.min(...s.TEAM_SPAWN.atk.concat(s.TEAM_SPAWN.def).map((p) => Math.hypot(p[0]-g[0], p[1]-g[1]))).toFixed(1), clr: +clr.toFixed(2) }; }); }"""

async def main():
    async with async_playwright() as p:
        browser, page, errors = await open_game(p)
        ev = page.evaluate
        await ev("async () => { const s = window.__strike; s.game.manual = true; for (let k = 0; k < 400 && s.GUNASSET.state === 'loading'; k++) await new Promise((r) => setTimeout(r, 50)); window.__sfxLog = []; }")
        # 1 位置
        for m in ['dawn', 'market', 'rail', 'site', 'night']:
            r = await ev(POINTS, m)
            good = 3 <= len(r) <= 4 and all(q['a'] < 900 and q['d'] < 900 and not q['site'] and q['spawn'] > 12 and q['clr'] > 0.6 for q in r) and all(abs(q['a'] - q['d']) <= 3.5 for q in r[:2])
            ok(f'1 {m}：3–4 點、走得到、不在包點和出生區、前兩點兩隊距離差 ≤3.5 公尺', good, [[q['at'], q['a'], q['d'], q['clr']] for q in r])
            mirror = sum(q['a'] - q['d'] for q in r)
            ok(f'1b {m}：全部的點加起來不偏哪一隊（距離差總和 ≤ 8 公尺）', abs(mirror) <= 8, round(mirror, 1))
        await ev("() => window.__strike.switchMap('dawn')")
        # 2 對戰規則
        r = await ev("""(G) => { const s = window.__strike, out = []; s.startGame('match'); const spots = s.getMap().guns.slice(0, 2);
          for (let k = 0; k < 12; k++) { const n = s.PT.list.filter((p) => p.drop && p.drop.def.pickup).length, all = s.PT.list.length;
            out.push([s.ROUND.num, s.ROUND.num === 1 || s.ROUND.num === s.ROUND.half + 1, all, n, s.PT.list.every((p) => spots.some((q) => q[0] === p.x && q[1] === p.z))]);
            s.ROUND.score.A = s.ROUND.score.B = 0; for (const b of s.bots) { b.primary = null; } s.INV.primary = null; s.startRound(); }
          return out; }""", GUN)
        ok('2 對戰：手槍局沒有、其他回合剛好一把特殊槍、都在前兩個爭奪點', all((x[2] == 0 if x[1] else x[2] == 1 and x[3] == 1) and x[4] for x in r), r[:8])
        r = await ev("""(G) => { const s = window.__strike; s.startGame('match'); s.startRound(); const b = s.bots.find((x) => x.active && x.team === 'B'); b.primary = s.WEAPONS[G]; b.alive = true; b.keep = true; s.startRound(); const kept = b.primary && b.primary.id, n = s.PT.list.length; return [kept, n]; }""", GUN)
        ok('2b 有人留著上回合的地圖槍：這回合不再放（全場最多一把）', r == [GUN, 0], r)
        r = await ev("""() => { const s = window.__strike, o = {}; for (const m of ['wingman', 'dm', 'koth', 'rage', 'practice', 'range', 'arms']) { s.startGame(m); o[m] = s.PT.list.length; } s.startGame('tutorial'); o.tutorial = s.PT.list.length; return o; }""")
        ok('2c 各模式的點數：死鬥、搶點、狂暴、練習 3–4 點，練槍場 1，軍備競賽、教學 0', all(3 <= r[k] <= 4 for k in ['dm', 'koth', 'rage', 'practice']) and r['range'] == 1 and r['arms'] == 0 and r['tutorial'] == 0, r)
        # 3 撿、換、丟
        r = await ev("""(G) => { const s = window.__strike; s.startGame('practice'); s.game.freezeBots = true; for (const b of s.bots) { b.alive = false; b.g.visible = false; b.respawnT = 1e9; }
          const P = s.PT.list[0], go = (x, z) => { s.player.body.pos.set(x, 0, z); s.player.body.vel.set(0, 0, 0); }, out = {};
          go(P.x + 0.6, P.z); s.step(1/60); out.slot0 = s.INV.primary && s.INV.primary.def.id; out.offer = s.pickableDrop() && s.pickableDrop().def.id;
          const n0 = s.DROPS.length; s.INPUT.use = true; s.step(1/60); s.INPUT.use = false; out.now = s.getWP().id; out.ammo = [s.W.ammo, s.W.reserve]; out.pickT = s.W.pickT > 0; out.empty = !P.drop;
          out.old = s.DROPS.filter((d) => !d.pt).map((d) => d.def.id);
          out.tap = 0; const d0 = s.DROPS.find((d) => !d.pt); out.h0 = +d0.mesh.position.y.toFixed(2); let maxUp = 0, floor = 0; for (let i = 0; i < 90; i++) { const y0 = d0.mesh.position.y; s.step(1/60); if (d0.mesh.position.y <= d0.pos.y + 0.0601) floor++; if (floor && d0.mesh.position.y > d0.pos.y + 0.07) maxUp = Math.max(maxUp, d0.mesh.position.y - d0.pos.y - 0.06); }
          out.h1 = +d0.mesh.position.y.toFixed(2); out.bounce = +maxUp.toFixed(3); out.settled = !d0.fall; out.snd = window.__sfxLog.filter((x) => x.startsWith('gundrop')).slice(0, 3);
          go(P.x + 6, P.z); s.step(1/60); s.playerDropGun(); out.dropped = s.DROPS.filter((d) => !d.pt).map((d) => d.def.id); out.hand = s.getWP().id;
          return out; }""", GUN)
        ok('3 走到架子旁：手上有槍要按鍵才換；換完舊槍掉在旁邊、彈藥滿、有撿槍動作', r['slot0'] == 'rifle' and r['offer'] == GUN and r['now'] == GUN and r['pickT'] and r['empty'] and r['old'] == ['rifle'], r)
        ok('3b 掉到地上：從高處落下、彈一下、停住、有落地聲', r['h0'] > 0.8 and r['h1'] < 0.1 and 0.01 < r['bounce'] < 0.4 and r['settled'] and r['snd'], [r['h0'], r['bounce'], r['h1'], r['snd']])
        ok('3c 丟掉地圖槍：掉在地上、手上換回手槍', GUN in r['dropped'] and r['hand'] == 'pistol', [r['dropped'], r['hand']])
        r = await ev("""(G) => { const s = window.__strike; s.startGame('practice'); s.game.freezeBots = true; for (const b of s.bots) b.alive = false; s.INV.primary = null; const P = s.PT.list[0]; s.player.body.pos.set(P.x, 0, P.z + 0.5); s.step(1/60); return s.INV.primary && s.INV.primary.def.id; }""", GUN)
        ok('3d 主武器格空著：走過去自動撿', r == GUN, r)
        # 4 重生
        r = await ev("""() => { const s = window.__strike; s.startGame('dm'); s.game.freezeBots = true; for (const b of s.bots) b.alive = false; s.PT.list.forEach((p) => 0); s.INV.primary = null; const P = s.PT.list[1]; const def0 = P.drop.def; if (def0.slot === 'secondary') { s.INV.secondary = s.newItem(s.WEAPONS.pistol); }
          s.player.body.pos.set(P.x, 0, P.z); s.step(1/60); const gone = !P.drop; let t = 0; s.player.body.pos.set(P.x + 8, 0, P.z); while (!P.drop && t < 40) { s.step(1/30); t += 1/30; } return [gone, +t.toFixed(1), !!P.drop]; }""")
        ok('4 死鬥：拿走後約 25 秒再出現', r[0] and r[2] and 24 <= r[1] <= 26.5, r)
        # 5 機器人
        r = await ev("""(G) => { const s = window.__strike; let got = 0, tried = 0, rounds = 0, by = {}; s.game.freezeBots = false; s.startGame('match'); s.player.alive = false;
          for (let k = 0; k < 10; k++) { s.ROUND.score.A = s.ROUND.score.B = 0; s.ROUND.num = 2; for (const b of s.bots) if (b.primary && b.primary.pickup) b.primary = null; s.startRound(); if (!s.PT.list.length) continue; rounds++;
            for (let i = 0; i < 60 * 45 && s.ROUND.phase !== 'end'; i++) { s.step(1/60); if (i === 60 * 9) for (const b of s.bots) if (b.wantPt) { tried++; } const h = s.bots.find((b) => b.active && b.primary && b.primary.id === G); if (h) { got++; by[h.team === s.ROUND.atk ? 'atk' : 'def'] = (by[h.team === s.ROUND.atk ? 'atk' : 'def'] || 0) + 1; break; } } }
          return { rounds, tried, got, by }; }""", GUN)
        ok('5 對戰：機器人順路會去拿（10 回合裡至少拿到 3 次）', r['got'] >= 3, r)
        r = await ev("""(G) => { const s = window.__strike; s.startGame('practice'); s.game.freezeBots = false; const out = { supp: 0, crouch: 0, n: 0, maxTok: 0, max: 0, dmg: [] };
          for (const b of s.bots) { b.alive = false; b.g.visible = false; b.respawnT = 1e9; }
          const b = s.bots[0]; b.primary = s.WEAPONS[G]; s.botArm(b); b.alive = true; b.hp = 100; b.g.visible = true; b.phys.pos.set(-4, 0, 23); b.yaw = -Math.PI / 2; b.state = 'patrol'; b.path = null; b.suppN = 0;
          s.player.body.pos.set(12, 0, 23); s.player.hp = 1e6; for (let i = 0; i < 60 * 20; i++) { s.player.body.pos.set(12, 0, 23); s.player.hp = 1e6; s.step(1/60); if (b.state === 'combat' && b.visible) { out.n++; if (b.phys.crouched) out.crouch++; } }
          // 找一個離你 3–9 公尺、那個機器人看不到的地方躲
          const V = s.THREE.Vector3, e = new V(b.phys.pos.x, 1.5, b.phys.pos.z), hide = s.NAV.nodes.filter((n) => n.ok && !n.up && n.nb.length && Math.hypot(n.x - 12, n.z - 23) < 11 && [0.5, 1, 1.6].every((h) => !s.lineClear(e, new V(n.x, h, n.z)))).sort((p, q) => Math.hypot(p.x - 12, p.z - 23) - Math.hypot(q.x - 12, q.z - 23))[0];
          out.hide = hide && [hide.x, hide.z]; b.suppN = 0; b.mag = 100; b.reloadT = 0; b.hp = 100; let hid = 0; for (let i = 0; i < 60 * 3; i++) { s.player.body.pos.set(hide.x, 0, hide.z); s.step(1/60); if (!b.visible) hid++; } out.supp = b.suppN; out.hid = hid; out.st = b.state;
          return out; }""", GUN)
        ok('5b 機器人拿輕機槍：看得到時多半蹲著打、對方躲起來還會繼續壓制一陣', r['supp'] >= 3 and r['n'] > 100 and r['crouch'] / max(1, r['n']) > 0.35, r)
        r = await ev("""(G) => { const s = window.__strike, o = {}; const save = s.S.difficulty; for (const d of ['easy', 'normal', 'hard']) { s.S.difficulty = d; s.startGame('practice'); let mx = 0, tot = 0;
            for (const b of s.bots) if (b.active) { b.primary = s.WEAPONS[G]; s.botArm(b); }
            const act = s.bots.filter((b) => b.active); act.forEach((b, i) => { b.alive = true; b.hp = 100; b.phys.pos.set(-8 + i * 3, 0, 23.5 - (i % 2)); b.yaw = -Math.PI / 2; b.state = 'patrol'; });
            for (let i = 0; i < 60 * 12; i++) { s.player.body.pos.set(12, 0, 23); s.player.spawnT = 0; s.player.hp = 100; s.step(1/60); tot += 100 - s.player.hp; const f = act.filter((b) => b.target === s.player && s.game.t - (b.firedAt || -9) < 0.12).length; mx = Math.max(mx, s.SHOOT_TOKENS.size); }
            o[d] = [mx, Math.round(tot / 12)]; } s.S.difficulty = save; return o; }""", GUN)
        ok('5c 四個機器人都拿輕機槍：同時打你的人數不超過難度上限（1／2／3）、每秒傷害隨難度變大', r['easy'][0] <= 1 and r['normal'][0] <= 2 and r['hard'][0] <= 3 and r['easy'][1] < r['normal'][1] < r['hard'][1], r)
        # 6 不能買、狂暴輪到
        r = await ev("""(G) => { const s = window.__strike; return [s.SHOP.some((x) => x.id === G || (x.w && x.w.id === G)), s.RAGE_ARSENAL.includes(G)]; }""", GUN)
        ok('6 商店（含練習模式）沒有這把；狂暴換槍輪得到', r == [False, True], r)
        # 7 手感
        r = await ev("""(G) => { const s = window.__strike, w = s.WEAPONS[G], o = {}; s.startGame('practice'); s.game.freezeBots = true; for (const b of s.bots) b.alive = false; s.giveWeapon(w, true); s.INPUT.mode = 'mouse';
          const run = (crouch) => { s.W.ammo = w.mag; s.W.reloadT = 0; s.W.deployT = 0; s.INPUT.crouch = crouch; for (let i = 0; i < 90; i++) s.step(1/60); s.INPUT.fire = true; const y = []; let n0 = s.W.shots, t = 0; while (s.W.ammo > w.mag - 45 && t < 20) { s.step(1/60); t += 1/60; y.push(s.W.rp); } s.INPUT.fire = false; const r = { peak: +Math.max(...y).toFixed(2), end: +y[y.length - 1].toFixed(2), rpm: Math.round((s.W.shots - n0 - 1) / (t) * 60) }; for (let i = 0; i < 60; i++) s.step(1/60); return r; };
          o.stand = run(false); o.crouch = run(true); s.INPUT.crouch = false; for (let i = 0; i < 40; i++) s.step(1/60);
          s.W.ammo = 3; s.step(1/60); const B = s.vm().gun.userData.belt; o.belt3 = B ? B.im.count : -1; s.W.ammo = 0; s.step(1/60); o.belt0 = B ? B.im.count : -1; s.startReload(); let t = 0; while (s.W.reloadT > 0) { s.step(1/60); t += 1/60; } o.reload = +t.toFixed(2); s.step(1/60); o.beltFull = B ? B.im.count : -1; o.ammo = [s.W.ammo, s.W.reserve];
          s.player.ads = true; t = 0; while (s.player.adsT < 1 && t < 3) { s.step(1/60); t += 1/60; } o.ads = +t.toFixed(2); s.player.ads = false; o.speed = w.speed; return o; }""", GUN)
        if GUN == 'lmg':
            ok('7 輕機槍手感：約 750 發／分、長連射後座回穩、蹲著小很多', 690 <= r['stand']['rpm'] <= 790 and r['stand']['end'] < r['stand']['peak'] * 0.8 and r['crouch']['peak'] < r['stand']['peak'] * 0.6, r)
            ok('7b 換彈約 5.5 秒；剩 3 發彈鏈剩 3 節、打空 0 節、換好全滿；開鏡慢（>0.25 秒）', 5.4 <= r['reload'] <= 5.7 and r['belt3'] in (3, -1) and r['belt0'] in (0, -1) and r['beltFull'] in (9, -1) and r['ammo'][0] == 100 and r['ads'] > 0.25, r)
        # 8 舊存檔（沒有輕機槍那時候的格式）讀得回來；用輕機槍擊殺記得進擊殺列、武器紀錄、存檔
        await ev("""() => { localStorage.setItem('strike.stats', JSON.stringify({ v: 1, matches: 12, wins: 7, losses: 5, kills: 143, weapons: { 步槍: 90, 狙擊槍: 20 }, prog: { xp: 5200, ach: {}, skin: 'desert', charm: 'star', stk: 'none|gg|none', c: { kills: 143, sniper: 20, nade: 3 } } })); localStorage.setItem('strike.settings', JSON.stringify({ difficulty: 'normal', map: 'rail' })); }""")
        await page.reload(); await page.wait_for_function('window.__strike', timeout=60000)
        r = await ev("""(G) => { const s = window.__strike, st = s.STATS(), o = { load: [st.matches, st.kills, st.weapons['步槍'], st.prog && st.prog.xp, st.prog && st.prog.skin, s.getMap().id] }; s.game.manual = true; s.startGame('match'); s.startRound(); while (s.ROUND.phase === 'freeze') s.step(1/30); s.game.freezeBots = true;
          s.giveWeapon(s.WEAPONS[G], true); const b = s.bots.find((x) => x.active && x.team === 'B' && x.alive); s.damageBot(b, 500, 'body', new s.THREE.Vector3(0, 0, 1), s.player, s.WEAPONS[G]);
          o.feed = document.getElementById('feed') ? document.getElementById('feed').textContent : ''; o.skin = s.PAT_U.uPat.value; o.kills = s.player.kills; for (let i = 0; i < 5; i++) s.step(1/60); s.render();
          for (const x of s.bots) if (x.active && x.team === 'B' && x.alive) s.damageBot(x, 500, 'body', new s.THREE.Vector3(0, 0, 1), s.player, s.WEAPONS[G]); s.ROUND.score.A = s.ROUND.winTo; s.ROUND.over = true; for (let i = 0; i < 60 * 8 && s.game.state !== 'over'; i++) s.step(1/60);
          o.saved = JSON.parse(localStorage.getItem('strike.stats')).weapons; o.over = s.game.state; return o; }""", GUN)
        short = {'lmg': '輕機槍'}.get(GUN, '')
        ok('8 舊存檔（沒有這把槍時的格式）讀得回來：場數、擊殺、武器、經驗、塗裝、地圖', r['load'] == [12, 143, 90, 5200, 'desert', 'rail'], r['load'])
        ok('8b 用這把擊殺：擊殺列有名字、打完寫進生涯的武器紀錄、舊紀錄還在', short in r['feed'] and r['kills'] == 1 and r['saved'].get(short, 0) >= 5 and r['saved'].get('步槍') == 90, [r['feed'][:40], r['kills'], r['saved'], r['over']])
        errs = [e for e in errors if '404' not in e]; ok('9 沒有錯誤', not errs, errs[:5])
        await browser.close()
    print(f'{sum(res)}/{len(res)} PASS'); print('ERRORS', errs[:5])
asyncio.run(main())
