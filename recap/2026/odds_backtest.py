"""Backtest for playoff_odds.py: predict each week from the weeks before it (Weeks 7-14, all 24 teams).
Run from the repo root: python3 recap/2026/odds_backtest.py
Scores the settings by CRPS (lower is better), bias, MAE and how often the actual score lands in the 10-90 range (target 0.80).
Baseline: each team's season-to-date average and spread."""
import json, numpy as np, itertools, sys
d = json.load(open('data/scores.json')); sched = json.load(open('data/schedule.json'))
REG = 14; T = d['teams']; rng = np.random.default_rng(1)
teams = {}
for t in T:
    pl = {}
    for w in range(REG):
        for p in t['rosters'][w]:
            o = pl.setdefault(p['i'], dict(n=p['n'], pos=p['p'], weekly=[0.0]*REG, nfl={}))
            o['weekly'][w] = p['pts']; o['nfl'][w] = p['t']
    teams[t['name'].strip()] = (list(pl.values()), t['scores'][:REG])
def played(nfl, wk): return bool((sched.get(str(wk)) or {}).get(nfl, {}).get('opp'))
def sim_team(pl, k, wk, half, noise, n, keep_zero=False):
    # data: weeks 1..k ; predict week wk
    bp = {'QB': [], 'RB': [], 'WR': [], 'TE': []}
    for o in pl:
        if o['pos'] not in bp: continue
        nfl = o['nfl'].get(k-1) or list(o['nfl'].values())[-1]
        games = [(w, x) for w, x in enumerate(o['weekly'][:k]) if x != 0]
        pw = [w for w in range(k) if played(o['nfl'].get(w, nfl), w+1)]
        last2 = [o['weekly'][w] for w in pw[-2:]]
        if not games: av = 0
        elif len(last2) == 2 and last2[0] == 0 and last2[1] == 0: av = 0.15
        elif last2 and last2[-1] == 0: av = 0.7
        else: av = 0.94
        x = np.zeros(n)
        if games and played(nfl, wk):
            vals = np.array([g for _, g in games]); wts = np.array([0.5 ** ((k-1-w)/half) for w, _ in games]); wts /= wts.sum()
            x = rng.choice(vals, n, p=wts) * np.exp(rng.normal(0, noise, n) - noise**2/2)
            x = np.where(rng.random(n) < av, x, 0)
        bp[o['pos']].append(x)
    def top(pos, kk):
        m = np.sort(np.stack(bp[pos] or [np.zeros(n)]), axis=0)[::-1]
        m = np.vstack([m, np.zeros((max(0, kk+1-m.shape[0]), n))]); return m[:kk].sum(0), m[kk]
    qb,_ = top('QB',1); rb,rn = top('RB',2); wr,wn = top('WR',3); te,tn = top('TE',1)
    return qb+rb+wr+te+np.maximum(np.maximum(rn,wn),tn)
def crps(s, y):
    s = np.sort(s); n = len(s)
    return np.mean(np.abs(s - y)) - np.sum((2*np.arange(1, n+1) - n - 1) * s) / n**2
res = []
for half, noise in itertools.product([3, 6, 12, 1e9], [0.0, 0.15, 0.25]):
    pred = []; act = []; cov = []; cr = []
    for k in range(6, REG):  # data through week k, predict k+1
        for nm, (pl, sc) in teams.items():
            s = sim_team(pl, k, k+1, half, noise, 3000)
            y = sc[k]; pred.append(s.mean()); act.append(y); cov.append(np.percentile(s, 10) <= y <= np.percentile(s, 90)); cr.append(crps(s, y))
    pred, act = np.array(pred), np.array(act)
    res.append((np.mean(cr), half, noise, (act-pred).mean(), np.abs(act-pred).mean(), np.mean(cov)))
    print(f"half {half:>6} noise {noise:.2f}: CRPS {np.mean(cr):.2f}  bias(actual-pred) {(act-pred).mean():+.1f}  MAE {np.abs(act-pred).mean():.1f}  10-90 coverage {np.mean(cov):.2f}", flush=True)
# baseline: team's own season-to-date mean +- its sd (normal)
cr=[]; bias=[]; cov=[]
for k in range(6, REG):
    for nm, (pl, sc) in teams.items():
        h = np.array(sc[:k]); s = rng.normal(h.mean(), h.std(), 3000); y = sc[k]
        cr.append(crps(s, y)); bias.append(y - h.mean()); cov.append(np.percentile(s,10) <= y <= np.percentile(s,90))
print(f"baseline team-average: CRPS {np.mean(cr):.2f} bias {np.mean(bias):+.1f} MAE {np.mean(np.abs(bias)):.1f} coverage {np.mean(cov):.2f}")
