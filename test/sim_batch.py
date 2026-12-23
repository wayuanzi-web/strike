"""分批跑對戰平衡模擬，可以隨時中斷、重跑會接著補：每場一行寫進 test/out/balance.jsonl（地圖、建置的 commit、攻守勝回合數）
跑：  python3 sim_batch.py run <worktree 路徑> <每張地圖要幾場> [地圖 ...]     （用那個 worktree 的 src/dist，commit 自動標上）
看：  python3 sim_batch.py report"""
import json, os, re, subprocess, sys, pathlib, math, fcntl
OUT = pathlib.Path(__file__).resolve().parent / 'out' / 'balance.jsonl'
MAPS = ['dawn', 'market', 'rail', 'site', 'night']
rows = lambda: [json.loads(l) for l in open(OUT)] if OUT.exists() else []
def add(r):
    with open(OUT, 'a') as f: fcntl.flock(f, fcntl.LOCK_EX); f.write(json.dumps(r, ensure_ascii=False) + '\n'); f.flush(); os.fsync(f.fileno())
if sys.argv[1] == 'run':
    wt, n, maps = os.path.abspath(sys.argv[2]), int(sys.argv[3]), sys.argv[4:] or MAPS
    build = subprocess.check_output(['git', '-C', wt, 'rev-parse', '--short', 'HEAD'], text=True).strip()
    if subprocess.check_output(['git', '-C', wt, 'status', '--porcelain', 'src/parts'], text=True).strip(): sys.exit('worktree 有沒提交的修改，標不準 commit')
    for k in range(n):
        for m in maps:
            if sum(r['map'] == m and r['build'] == build for r in rows()) > k: continue
            p = subprocess.run([sys.executable, 'm2sim.py', '1', 'ghost', m, '{"noFx": true}'], cwd=wt + '/test', capture_output=True, text=True, timeout=1500)
            t = re.search(r'^TOTAL (.*)$', p.stdout, re.M)
            if not t or 'match 0 over' not in p.stdout: print('失敗', m, p.stdout[-300:], p.stderr[-200:], flush=True); continue
            d = json.loads(t.group(1)); add({'map': m, 'build': build, 'atk': d['atk'], 'def': d['def'], 'plants': d['plants'], 'kinds': d['kinds'], 'err': 'ERRORS' in p.stdout}); print(build, m, d['atk'], d['def'], flush=True)
else:
    R = rows(); builds = list(dict.fromkeys(r['build'] for r in R))
    for b in builds:
        A = D = 0
        for m in MAPS:
            q = [r for r in R if r['build'] == b and r['map'] == m]; a, d = sum(r['atk'] for r in q), sum(r['def'] for r in q); A += a; D += d; n = a + d
            if n:   # 同一場的回合互相影響（經濟、機器人配置）：誤差用「場與場之間」的差異算，不能當成每回合獨立
                w, k = a / n, len(q); se = math.sqrt(k / max(1, k - 1) * sum((r['atk'] - w * (r['atk'] + r['def'])) ** 2 for r in q)) / n
                print(f"{b} {m:7s} 場 {k:3d} 回合 {n:4d} 攻方 {w*100:5.1f}% ±{196*se:4.1f}  裝彈 {sum(r['plants'] for r in q)}  錯誤 {sum(r['err'] for r in q)}")
        if A + D: print(f"{b} 全部    回合 {A+D} 攻方 {A/(A+D)*100:.1f}%")
