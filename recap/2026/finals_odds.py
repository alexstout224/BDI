"""BDI final (Week 17) odds: the same player-level best-ball simulation as playoff_odds.py, run for one week
and the three finalists, with every 2026 game through Week 16 as history.

    python3 recap/2026/finals_odds.py      -> recap/2026/finals-odds.json

Extra outputs for the preview: finishing-place chances, a few props, and how often the Monday night game
(GB vs HOU) changes who is in first.
"""
import json, os
import numpy as np
from playoff_odds import american, fmt, HALF_LIFE, NOISE, DEFAULT_AVAIL

HERE = os.path.dirname(os.path.abspath(__file__))
HIST, WEEK = 16, 17          # history through Week 16; simulate Week 17
N = 40000
SEED = 20261229
HOLD_WIN = 0.10              # three-way market
HOLD_PROP = 0.05
FINAL = ['calebterry', 'Free Josh Jacobs', 'BowB4MePeasant777']
NEWS_AS_OF = 'Dec 30'
MNF = {'GB', 'HOU'}

# Week 17 news as of Dec 30 (sources in research-notes.md): (chance he plays, note)
AVAIL = {
    ('B. Robinson', 'ATL'): (0.92, 'knee, missed Week 16; practiced Wednesday, says he is "ready to go"'),
    ('D. Adams', 'LAR'): (0.20, 'IR, practice window open, still feeling the hamstring; unlikely for Week 17'),
    ('P. Freiermuth', 'PIT'): (0.50, 'knee/hamstring, missed Week 16, no update yet'),
    ('D. Moore', 'BUF'): (0.75, 'hyperextended left knee on Christmas; tests were good news, sat out Wednesday walkthrough'),
    ('T. Kraft', 'GB'): (0.0, 'knee, injured reserve'),
    ('J. Reed', 'GB'): (0.0, 'injured reserve'),
    ('T. McLaurin', 'WAS'): (0.0, 'patellar tendon, out for the season'),
    ('J. Dart', 'NYG'): (0.0, 'has not played since Week 2'),
    ('D. Schultz', 'HOU'): (DEFAULT_AVAIL, 'healthy: 0 catches on 1 target in the rain in Week 16'),
    ('A. St. Brown', 'DET'): (0.92, 'ribs, played through it in Week 16'),
}
# Role changes: weeks to leave out of a player's history because they came in a role he no longer has.
DROP = {
    ('S. Perine', 'CIN'): [16],   # 30.1 as the starter while Chase Brown (ankle) sat; Brown expected back Thursday
}


def best(by_pos, n):
    def top(pos, k):
        m = np.sort(np.stack(by_pos[pos] or [np.zeros(n)]), axis=0)[::-1]
        m = np.vstack([m, np.zeros((max(0, k + 1 - m.shape[0]), n))])
        return m[:k].sum(0), m[k]
    qb, _ = top('QB', 1); rb, rb_n = top('RB', 2); wr, wr_n = top('WR', 3); te, te_n = top('TE', 1)
    return qb + rb + wr + te + np.maximum(np.maximum(rb_n, wr_n), te_n)


def run(quiet=False):
    d = json.load(open('data/scores.json'))
    sched = json.load(open('data/schedule.json'))
    rng = np.random.default_rng(SEED)
    T = {t['name'].strip(): t for t in d['teams']}
    shared, notes = {}, {}
    full, pre_mnf, player_draws = {}, {}, {}
    for nm in FINAL:
        t = T[nm]
        cur = {p['i'] for p in (t['rosters'][WEEK - 1] or t['rosters'][HIST - 1])}
        players = {}
        for w in range(HIST):
            for p in t['rosters'][w]:
                o = players.setdefault(p['i'], dict(id=p['i'], n=p['n'], pos=p['p'], weekly=[0.0] * HIST))
                o['weekly'][w] = p['pts']; o['nfl'] = p['t']
        by_pos = {k: [] for k in ('QB', 'RB', 'WR', 'TE')}
        by_pos_pre = {k: [] for k in ('QB', 'RB', 'WR', 'TE')}
        for pid, o in players.items():
            if pid not in cur or o['pos'] not in by_pos:
                continue
            key = (o['n'], o['nfl'])
            drop = set(DROP.get(key, []))
            games = [(w, x) for w, x in enumerate(o['weekly']) if x != 0 and (w + 1) not in drop]
            played = [w for w in range(HIST) if (sched.get(str(w + 1)) or {}).get(o['nfl'], {}).get('opp')]
            streak = 0
            for w in reversed(played):
                if o['weekly'][w] != 0:
                    break
                streak += 1
            if key in AVAIL:
                av, why = AVAIL[key]
            elif not games:
                av, why = 0.0, 'no 2026 points'
            elif streak >= 4:
                av, why = 0.03, f'zero in each of the last {streak} weeks his team played'
            elif streak >= 2:
                av, why = 0.25, f'zero the last {streak} weeks his team played'
            elif o['weekly'][HIST - 1] == 0 and (HIST - 1) in played:
                av, why = 0.85, 'zero in Week 16'
            else:
                av, why = DEFAULT_AVAIL, None
            if why and games:
                notes.setdefault(nm, []).append(f"{o['n']}: {why} ({av:.0%})")
            if pid not in shared:
                x = np.zeros(N)
                if games and (sched.get(str(WEEK)) or {}).get(o['nfl'], {}).get('opp'):
                    vals = np.array([v for _, v in games])
                    wts = np.array([0.5 ** ((HIST - 1 - w) / HALF_LIFE) for w, _ in games]); wts /= wts.sum()
                    pick = rng.choice(vals, size=N, p=wts)
                    noise = np.exp(rng.normal(0, NOISE, N) - NOISE ** 2 / 2)
                    x = np.where(rng.random(N) < av, pick * noise, 0.0)
                shared[pid] = x
                player_draws[pid] = dict(n=o['n'], nfl=o['nfl'], pos=o['pos'], draws=x)
            by_pos[o['pos']].append(shared[pid])
            by_pos_pre[o['pos']].append(np.zeros(N) if o['nfl'] in MNF else shared[pid])
        full[nm] = best(by_pos, N)
        pre_mnf[nm] = best(by_pos_pre, N)

    S = np.stack([full[n] for n in FINAL]) + rng.random((3, N)) * 1e-6
    P = np.stack([pre_mnf[n] for n in FINAL]) + rng.random((3, N)) * 1e-6
    order = np.argsort(-S, axis=0)
    place = np.zeros((3, 3))
    for k in range(3):
        np.add.at(place[:, k], order[k], 1)
    place /= N
    top = np.sort(S, axis=0)[::-1]
    win_score = top[0]; margin = top[0] - top[1]
    flip = (np.argmax(S, 0) != np.argmax(P, 0)).mean()
    i_ct, i_fj, i_bw = 0, 1, 2

    def prop(p):
        return dict(p=float(p), yes=fmt(american(p, HOLD_PROP)), no=fmt(american(1 - p, HOLD_PROP)))
    ws_line = float(np.floor(np.median(win_score)) + 0.5)
    out = dict(
        n_sims=N, seed=SEED, news_as_of=NEWS_AS_OF, history_through=HIST,
        teams={n: dict(
            win=float(place[i, 0]), second=float(place[i, 1]), third=float(place[i, 2]),
            win_odds=fmt(american(place[i, 0], HOLD_WIN)),
            proj=float(S[i].mean()), p10=float(np.percentile(S[i], 10)), p90=float(np.percentile(S[i], 90)),
            take=float(240 * place[i, 0] + 100 * place[i, 1] + 60 * place[i, 2]),
            availability_notes=notes.get(n, [])) for i, n in enumerate(FINAL)},
        props=dict(
            winning_score_line=ws_line, winning_score_over=prop((win_score > ws_line).mean()),
            margin_under_5=prop((margin < 5).mean()),
            ct_over_bow=dict(p=float((S[i_ct] > S[i_bw]).mean()),
                             ct=fmt(american((S[i_ct] > S[i_bw]).mean(), HOLD_PROP)),
                             bow=fmt(american((S[i_bw] > S[i_ct]).mean(), HOLD_PROP))),
            mnf_flips_leader=prop(flip),
            someone_under_100=prop((S.min(0) < 100).mean()),
        ),
    )
    json.dump(out, open(os.path.join(HERE, 'finals-odds.json'), 'w'), indent=1)
    if not quiet:
        for n in sorted(FINAL, key=lambda n: -out['teams'][n]['win']):
            o = out['teams'][n]
            print(f"{n:20s} win {o['win']:.3f} {o['win_odds']:>6}  2nd {o['second']:.3f}  3rd {o['third']:.3f}  "
                  f"proj {o['proj']:.1f} ({o['p10']:.0f}-{o['p90']:.0f})  take ${o['take']:.0f}")
        print(json.dumps(out['props'], indent=1))
        for n in FINAL:
            print(n, out['teams'][n]['availability_notes'])
    return out


def bijan_scenarios():
    """Win odds if Bijan Robinson plays and if he sits (his status is the biggest open question)."""
    global AVAIL
    base, res = dict(AVAIL), {}
    for k, v in (('plays', 1.0), ('sits', 0.0)):
        AVAIL = dict(base); AVAIL[('B. Robinson', 'ATL')] = (v, '')
        res[k] = {n: t['win_odds'] for n, t in run(quiet=True)['teams'].items()}
    AVAIL = base
    return res


if __name__ == '__main__':
    scen = bijan_scenarios()
    out = run()
    out['bijan'] = scen
    json.dump(out, open(os.path.join(HERE, 'finals-odds.json'), 'w'), indent=1)
    print('bijan', scen)
