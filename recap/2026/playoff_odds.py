"""BDI playoff odds: a player-level best-ball simulation of the three playoff weeks.

Run from the repo root after the regular season is final (BDI_FINAL_WEEK=14 works before the site flips):
    python3 recap/2026/playoff_odds.py            -> recap/2026/playoff-odds.json
Method (also in odds-methodology.md):
  1. Each player's weekly score is drawn from his own 2026 games (weeks he scored anything), weighted
     toward recent games (half-life HALF_LIFE weeks), then nudged by random noise so a player with few
     games isn't stuck repeating them exactly.
  2. Each player plays a given week with probability AVAIL: injury news where we have it, otherwise a rule
     based on his last two games (zeros while his NFL team played usually mean he was inactive).
  3. Every simulated week, each team scores its best legal lineup (QB, 2 RB, 3 WR, TE, 1 RB/WR/TE flex),
     same as the site.
  4. The bracket is played out: Week 15 top 5 of 8 advance, Week 16 top 3 of 5, Week 17 decides 1-2-3.
     Scores reset every week.
  5. Chances become American odds with a sportsbook-style hold, rounded to the steps a book would post.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REG, WEEKS = 14, (15, 16, 17)
N = 40000
HALF_LIFE = 12.0        # weeks; a game 12 weeks ago counts half as much as the latest (picked by odds_backtest.py)
NOISE = 0.20            # sd of the log-scale noise on each draw (picked by odds_backtest.py)
DEFAULT_AVAIL = 0.94    # healthy player: about one in 17 misses a given week
HOLD_TITLE = 0.20       # title market overround (an 8-team futures board, priced like a book)
HOLD_PROP = 0.05        # yes/no markets (top 3, survive Week 15)
SEED = 20261214

# Injury news as of Dec 14 (sources in research-notes.md). Chance he plays in Weeks 15, 16, 17.
AVAIL = {
    ('J. Gibbs', 'DET'): (0.75, 0.90, 0.90, 'low ankle sprain, missed Week 14, Lions optimistic for Week 15'),
    ('T. Kraft', 'GB'): (0.03, 0.05, 0.08, 'knee, carted off Week 14, may miss rest of season'),
    ('T. Shough', 'NO'): (0.00, 0.15, 0.30, 'AC joint, ruled out for Week 15, has not practiced'),
    ('M. Willis', 'MIA'): (0.40, 0.60, 0.70, 'core, on IR with practice window open'),
    ('K. Murray', 'MIN'): (0.03, 0.03, 0.03, 'healthy scratch / backup since Cousins took over'),
    ('L. Jackson', 'BAL'): (0.00, 0.05, 0.15, 'thumb surgery, IR; return only if BAL alive'),
    ('J. Brissett', 'BAL'): (0.95, 0.90, 0.85, 'starter while Lamar is on IR'),
    ('D. Adams', 'LAR'): (0.05, 0.10, 0.15, 'hamstring, has not played since Week 6'),
    ('D. Smith', 'PHI'): (0.94, 0.94, 0.94, 'healthy: 0 catches on 4 targets in Week 14, not an injury'),
}


def american(p, hold):
    p = min(max(p * (1 + hold), 1e-4), 0.995)
    if p >= 0.5:
        v = -100 * p / (1 - p)
        steps = [-100, -105, -110, -115, -120, -125, -130, -135, -140, -145, -150, -160, -170, -180, -190, -200,
                 -220, -240, -250, -275, -300, -325, -350, -400, -450, -500, -600, -700, -800, -1000, -1500, -2000, -5000]
        return min(steps, key=lambda x: abs(x - v))
    v = 100 * (1 - p) / p
    steps = [100, 105, 110, 115, 120, 125, 130, 140, 150, 160, 170, 180, 190, 200, 220, 240, 250, 275, 300, 325, 350,
             375, 400, 450, 500, 550, 600, 650, 700, 750, 800, 900, 1000, 1100, 1200, 1400, 1600, 1800, 2000, 2500,
             3000, 4000, 5000, 7500, 10000, 15000, 25000, 50000]
    return min(steps, key=lambda x: abs(x - v))


def fmt(o):
    if abs(o) == 100:
        return 'EVEN'
    return f'+{o}' if o > 0 else f'\u2212{-o}'


def run(field=None, quiet=False):
    """field: the eight playoff team names (build_recap.py passes them). Returns the odds dict and writes playoff-odds.json."""
    d = json.load(open('data/scores.json'))
    rng = np.random.default_rng(SEED)
    T = d['teams']
    if field is None:
        numbers = json.load(open(os.path.join(HERE, 'recap-numbers.json')))
        assert numbers['final'], 'run build_recap.py in final mode first (it decides the field)'
        field = [n for n, v in numbers['status'].items() if v['status'] == 'IN']
    assert len(field) == 8, field

    rosters, notes = {}, {}
    for t in T:
        nm = t['name'].strip()
        if nm not in field:
            continue
        players = {}
        for w in range(REG):
            for p in t['rosters'][w]:
                o = players.setdefault(p['i'], dict(id=p['i'], n=p['n'], pos=p['p'], weekly=[0.0] * REG))
                o['weekly'][w] = p['pts']
                o['nfl'] = p['t']  # last seen team (handles mid-season trades)
        rosters[nm] = list(players.values())

    sched = json.load(open('data/schedule.json'))
    sims = {nm: np.zeros((len(WEEKS), N)) for nm in field}
    proj = {}
    shared = {}  # one draw per NFL player per simulated week, shared by every BDI team that rosters him
    for nm, pl in rosters.items():
        by_pos = {'QB': [], 'RB': [], 'WR': [], 'TE': []}
        for o in pl:
            games = [(w, x) for w, x in enumerate(o['weekly']) if x != 0]
            key = (o['n'], o['nfl'])
            # availability rule when there is no news: zeros in the last two weeks his team played mean inactive
            played_wks = [w for w in range(REG) if (sched.get(str(w + 1)) or {}).get(o['nfl'], {}).get('opp')]
            last2 = [o['weekly'][w] for w in played_wks[-2:]]
            streak = 0  # zeros in a row at the end, counting only weeks his team played
            for w in reversed(played_wks):
                if o['weekly'][w] != 0:
                    break
                streak += 1
            if key in AVAIL:
                av = AVAIL[key][:3]; why = AVAIL[key][3]
            elif not games:
                av = (0, 0, 0); why = 'no 2026 points'
            elif streak >= 4:
                av = (0.03, 0.03, 0.03); why = f'zero in each of the last {streak} weeks his team played'
            elif streak >= 2:
                av = (0.15, 0.2, 0.25); why = f'zero the last {streak} weeks his team played'
            elif last2 and last2[-1] == 0:
                av = (0.7, 0.8, 0.85); why = 'zero in Week 14'
            else:
                av = (DEFAULT_AVAIL,) * 3; why = None
            if why and o['pos'] in by_pos and games:
                notes.setdefault(nm, []).append(f"{o['n']}: {why} ({', '.join(f'{x:.0%}' for x in av)})")
            if o['pos'] not in by_pos:
                continue
            if o['id'] in shared:
                by_pos[o['pos']].append(shared[o['id']])
                continue
            draws = np.zeros((len(WEEKS), N))
            if games:
                vals = np.array([x for _, x in games])
                wts = np.array([0.5 ** ((REG - 1 - w) / HALF_LIFE) for w, _ in games]); wts /= wts.sum()
                for i, wk in enumerate(WEEKS):
                    if not (sched.get(str(wk)) or {}).get(o['nfl'], {}).get('opp'):
                        continue  # bye or team unknown
                    pick = rng.choice(vals, size=N, p=wts)
                    noise = np.exp(rng.normal(0, NOISE, N) - NOISE ** 2 / 2)
                    plays = rng.random(N) < av[i]
                    draws[i] = np.where(plays, pick * noise, 0.0)
            shared[o['id']] = draws
            by_pos[o['pos']].append(draws)
        # best legal lineup per simulated week
        for i in range(len(WEEKS)):
            def top(pos, k):
                m = np.sort(np.stack([x[i] for x in by_pos[pos]] or [np.zeros(N)]), axis=0)[::-1]
                m = np.vstack([m, np.zeros((max(0, k + 1 - m.shape[0]), N))])
                return m[:k].sum(0), m[k]
            qb, _ = top('QB', 1); rb, rb_n = top('RB', 2); wr, wr_n = top('WR', 3); te, te_n = top('TE', 1)
            sims[nm][i] = qb + rb + wr + te + np.maximum(np.maximum(rb_n, wr_n), te_n)
        proj[nm] = float(sims[nm][0].mean())

    names = list(field)
    S = np.stack([sims[n] for n in names])  # team x week x sim
    S = S + rng.random(S.shape) * 1e-6       # break exact ties at random
    alive = np.ones((len(names), N), bool)
    adv15 = np.zeros(len(names)); top3 = np.zeros(len(names)); place = np.zeros((len(names), 3))
    # Week 15: top 5 of 8
    r = np.argsort(-S[:, 0, :], axis=0)
    w15 = np.zeros_like(alive); np.put_along_axis(w15, r[:5], True, axis=0)
    # Week 16: top 3 of the 5 survivors
    s16 = np.where(w15, S[:, 1, :], -np.inf)
    r = np.argsort(-s16, axis=0)
    w16 = np.zeros_like(alive); np.put_along_axis(w16, r[:3], True, axis=0)
    # Week 17: 1-2-3 among the final three
    s17 = np.where(w16, S[:, 2, :], -np.inf)
    r = np.argsort(-s17, axis=0)
    for k in range(3):
        np.add.at(place[:, k], r[k], 1)
    adv15 = w15.mean(1); top3 = w16.mean(1); place /= N

    out = {'n_sims': N, 'seed': SEED, 'news_as_of': 'Dec 14', 'teams': {}}
    for i, n in enumerate(names):
        out['teams'][n] = dict(
            title=place[i, 0], top3=top3[i], adv15=adv15[i], proj=proj[n],
            p10=float(np.percentile(sims[n][0], 10)), p90=float(np.percentile(sims[n][0], 90)),
            title_odds=fmt(american(place[i, 0], HOLD_TITLE)), top3_odds=fmt(american(top3[i], HOLD_PROP)),
            adv15_odds=fmt(american(adv15[i], HOLD_PROP)), availability_notes=notes.get(n, []))
    json.dump(out, open(os.path.join(HERE, 'playoff-odds.json'), 'w'), indent=1)
    if quiet:
        return out
    for n in sorted(names, key=lambda n: -out['teams'][n]['title']):
        o = out['teams'][n]
        print(f"{n:20s} title {o['title']:.3f} {o['title_odds']:>6}  top3 {o['top3']:.3f} {o['top3_odds']:>6}  "
              f"wk15 {o['adv15']:.3f} {o['adv15_odds']:>6}  proj {o['proj']:.1f} ({o['p10']:.0f}-{o['p90']:.0f})")
    print('sum title', place[:, 0].sum().round(3), 'sum top3', top3.sum().round(3), 'sum adv15', adv15.sum().round(3))
    return out


if __name__ == '__main__':
    run()
