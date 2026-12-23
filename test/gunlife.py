"""每把槍每條命的表現（一樣多錢的單回合，殺敵、存活）：python3 gunlife.py <worktree> <地圖> <回合數> <標籤> [tune JSON]"""
import asyncio, json, sys, collections
WT, MP, N, TAG = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; TUNE = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
sys.path.insert(0, WT + '/test')
from harness import *
JS = """(cfg) => { const s = window.__strike, R = s.ROUND, out = []; if (!window.RS) { window.RS = 1; s.game.manual = true; s.S.difficulty = 'normal'; if (cfg.map !== s.getMap().id) s.switchMap(cfg.map); Object.assign(s.game.tune, cfg.tune, { noFx: true }); s.startGame('match'); const x = s.bots[4]; x.active = false; x.alive = false; x.g.visible = false; }
 for (let k = 0; k < 4; k++) { for (const b of s.bots) { b.alive = false; b.keep = false; b.money = 5200; b.kills = 0; } s.player.alive = false; R.num = 1; R.score = { A: 0, B: 0 }; R.over = false; R.loss = { A: 0, B: 0 }; R.history = []; R.log = []; R.atk = Math.random() < 0.5 ? 'A' : 'B'; R.phase = 'none'; s.startRound();
  const L = s.bots.filter((b) => b.active).map((b) => ({ b, gun: b.primary ? b.primary.id : 'none', side: b.team === R.atk ? 'atk' : 'def', team: b.team, dist: [] })); let n = 0;
  while (!R.log.length && n < 60 * 240) { if (s.player.alive) { s.player.alive = false; s.player.respawnT = Infinity; } s.step(1/60); n++; }
  for (const l of L) out.push([l.gun, l.side, l.team, l.b.kills, l.b.alive ? 1 : 0]); }
 return out; }"""
async def main():
    async with async_playwright() as p:
        b, page, e = await open_game(p, w=320, h=180); A = []
        for _ in range(N // 4): A += await page.evaluate(JS, {'map': MP, 'tune': TUNE})
        g = collections.defaultdict(list); [g[(r[1], r[0])].append(r) for r in A]
        for k, q in sorted(g.items()):
            n = len(q); m = sum(r[3] for r in q) / n; sd = (sum((r[3] - m) ** 2 for r in q) / n) ** .5
            print(TAG, MP, *k, f'lives {n} kills/life {m:.2f} ±{1.96 * sd / n ** .5:.2f} survive {100 * sum(r[4] for r in q) / n:.0f}%', flush=True)
        await b.close()
asyncio.run(main())
