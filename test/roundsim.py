"""單回合平衡模擬：每回合都重新發錢（兩隊一樣多）、重新配裝，回合之間互不影響，所以同樣的時間比整場模擬準很多。
拿來找原因、試旋鈕；最後的數字還是要用 sim_batch.py（整場、有經濟）另外跑。
python3 roundsim.py <worktree> <地圖> <回合數> [JSON 設定] [標籤]
  設定：{"edge": 1.2}＝改這張圖的守點反應係數；{"tune": {"noPoints": true}}＝平衡實驗開關；{"js": "..."}＝開始前跑一段（m＝MAP）
每回合一行寫進 test/out/rounds.jsonl；python3 roundsim.py report [標籤開頭]"""
import asyncio, collections, json, math, pathlib, subprocess, sys, time, os
OUT = pathlib.Path(__file__).resolve().parent / 'out' / 'rounds.jsonl'
JS = """(cfg) => { const s = window.__strike, R = s.ROUND, out = [];
  if (!window.RS) { window.RS = 1; s.game.manual = true; s.S.difficulty = 'normal'; if (cfg.map !== s.getMap().id) s.switchMap(cfg.map); Object.assign(s.game.tune, cfg.tune || {}, { noFx: true }); s.startGame('match');
    const x = s.bots[4]; x.active = false; x.alive = false; x.g.visible = false; const m = s.getMap(); if (cfg.edge) m.defEdge = cfg.edge; if (cfg.js) (new Function('s', 'm', cfg.js))(s, m); }
  for (let k = 0; k < cfg.k; k++) {
    const q = Math.random(), money = q < 0.12 ? 800 : q < 0.3 ? 2600 : 5200, pistol = q < 0.12;
    for (const b of s.bots) { b.alive = false; b.keep = false; b.money = money; } s.player.alive = false;
    R.num = pistol ? 0 : 1; R.score = { A: 0, B: 0 }; R.over = false; R.loss = { A: 0, B: 0 }; R.history = []; R.log = []; R.atk = Math.random() < 0.5 ? 'A' : 'B'; R.phase = 'none'; s.startRound();
    const pt = s.PT.list[0] ? [s.PT.list[0].x, s.PT.list[0].z] : null, r = { m: cfg.map, money, pt, lmg: null, lt: 0, fb: null, atkT: R.atk };
    let n = 0;
    while (R.log.length === 0 && n < 60 * 240) { if (s.player.alive) { s.player.alive = false; s.player.respawnT = Infinity; } s.step(1/60); n++;
      if (n % 6 === 0) { if (!r.lmg) { const h = s.bots.find((b) => b.active && b.alive && b.primary && b.primary.pickup); if (h) { r.lmg = h.team === R.atk ? 'atk' : 'def'; r.lt = +R.liveT.toFixed(1); } }
        if (!r.fb) { const d = s.bots.find((b) => b.active && !b.alive); if (d && R.phase === 'live') { r.fb = d.team === R.atk ? 'def' : 'atk'; r.ft = +R.liveT.toFixed(1); } } } }
    const L = R.log[0]; if (!L) { r.w = 'none'; out.push(r); continue; }
    r.w = L.w === L.atk ? 'atk' : 'def'; r.kind = L.kind; r.pl = L.planted ? 1 : 0; r.site = R.plan && R.plan.site; r.t = L.t; r.tac = L.tactic; out.push(r);
  }
  return out; }"""
async def run(wt, mp, n, cfg, tag):
    sys.path.insert(0, wt + '/test')
    from harness import open_game, async_playwright
    build = subprocess.check_output(['git', '-C', wt, 'rev-parse', '--short', 'HEAD'], text=True).strip(); t0 = time.time()
    async with async_playwright() as p:
        browser, page, errors = await open_game(p, w=320, h=180); done = 0
        while done < n:
            rs = await page.evaluate(JS, dict(cfg, map=mp, k=min(4, n - done))); done += len(rs)
            with open(OUT, 'a') as f:
                for r in rs: f.write(json.dumps(dict(r, build=build, tag=tag)) + '\n')
        print(mp, tag, done, f'{time.time() - t0:.0f}s', [e for e in errors if '404' not in e][:3], flush=True); await browser.close()
def report(pre=''):
    R = [json.loads(l) for l in open(OUT)]; g = collections.OrderedDict()
    for r in R:
        if r['tag'].startswith(pre): g.setdefault((r['build'], r['m'], r['tag']), []).append(r)
    pc = lambda q: f"{100 * sum(r['w'] == 'atk' for r in q) / len(q):.0f}%/{len(q)}" if q else '-'
    for k, q in g.items():
        n = len(q); w = sum(r['w'] == 'atk' for r in q) / n
        print(*k, f"n={n} 攻方 {100*w:.1f}% ±{196*math.sqrt(w*(1-w)/n):.1f} 裝彈 {100*sum(r.get('pl',0) for r in q)/n:.0f}% | 手槍 {pc([r for r in q if r['money']==800])} 半 {pc([r for r in q if r['money']==2600])} 全 {pc([r for r in q if r['money']>5000])} | 輕機槍：攻拿 {pc([r for r in q if r['lmg']=='atk'])} 守拿 {pc([r for r in q if r['lmg']=='def'])} 沒人拿 {pc([r for r in q if r['pt'] and not r['lmg']])} | 首殺攻 {100*sum(r['fb']=='atk' for r in q)/n:.0f}% 打A {pc([r for r in q if r.get('site')=='A'])} 打B {pc([r for r in q if r.get('site')=='B'])} 平均 {sum(r.get('t',0) for r in q)/n:.0f}s")
        t = collections.defaultdict(list); [t[r.get('tac')].append(r) for r in q]; print('     打法', {a: pc(b) for a, b in t.items()}, '點', {str(a): pc([r for r in q if r['pt'] == a]) for a in [p for i, p in enumerate([r['pt'] for r in q]) if p not in [x['pt'] for x in q[:i]]]})
if __name__ == '__main__':
    if sys.argv[1] == 'report': report(*sys.argv[2:3])
    else: asyncio.run(run(os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3]), json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}, sys.argv[5] if len(sys.argv) > 5 else 'base'))
