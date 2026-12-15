"""Build the 2026 Season Recap + Playoff Preview (HTML), then render PNG/PDF.

Run from the repo root, after the Week 14 Monday game is final and fetch-scores has run:
    python3 recap/2026/build_player_table.py   # player-table.json, same weeks as scores.json
    python3 recap/2026/build_recap.py          # recap.html + recap-numbers.json, prints REFRESH CHECKS
    NODE_PATH=$(npm root -g) node recap/2026/render.js <outdir>
Before the site marks the last week final (5 hours after the last kickoff), prefix both python
commands with BDI_FINAL_WEEK=14 once the Monday game is over.

What updates by itself
  * The week (race.finalWeeks), every record, points figure, rank tag and award winner.
  * Playoff status: race odds while Week 14 is pending; the site's rule (top 2 in points,
    then 2 by record, points break ties) once the regular season is final.
  * Text for bubble teams: each has an IN and an OUT ending. Before Week 14 both show,
    boxed; after Week 14 only the right one does, with the Week 14 score filled in.
  * Superlatives ("most in the tournament", "steadiest team") are checked against the data.
    A claim that stopped being true is dropped or swapped, and listed under REFRESH CHECKS.

  * Playoff odds (THE ODDS on the preview page): playoff_odds.py runs once the field is final.
    Method and backtest: odds-methodology.md.

What still needs a person after Week 14
  * WATCH (injury notes on the preview page) and NEWS lines: news, dated NEWS_AS_OF.
  * The injury table (AVAIL) in playoff_odds.py, before each playoff week.
  * Anything printed under REFRESH CHECKS.
"""
import json, html, statistics as st, os, re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open('data/scores.json'))
PT = json.load(open(os.path.join(HERE, 'player-table.json')))
P = PT['rows']
pre = json.load(open(os.path.join(HERE, 'preseason-board.json')))
REG = d['race'].get('regularSeasonWeeks', 14)
W = min(int(os.environ.get('BDI_FINAL_WEEK') or d['race']['finalWeeks']), REG)  # override: see build_player_table.py
FORCED = W > d['race']['finalWeeks']
FINAL = W == REG
NEWS_AS_OF = 'Dec 14'
RENAMED = {'Free Josh Jacobs': 'Tractorcito', 'My Njigba Allen': 'BeardedLegend'}
WARN = []


def warn(msg):
    WARN.append(msg)


if PT['through_week'] != W:
    warn(f"player-table.json is through Week {PT['through_week']} but scores are through Week {W}: "
         "rerun build_player_table.py")

# Bow's two J. Williams share one stored pick (see research-notes data notes)
for o in P:
    if o['team'] == 'BowB4MePeasant777' and o['n'] == 'J. Williams':
        o['pick'], o['rd'] = (23, 2) if o['p'] == 'RB' else (50, 5)

NUMW = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen'.split()


def nw(n):  # number word
    n = int(round(n))
    return NUMW[n] if 0 <= n < len(NUMW) else str(n)


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def apf(x):
    return f'{x:.3f}'.lstrip('0')


# ---------------------------------------------------------------- team numbers
T = d['teams']
by = {(t['leagueId'], t['rosterId']): t for t in T}
hist_in = d.get('raceHistory', {}).get(str(REG - 1), {})  # odds going into the last regular-season week
teams = {}
for t in T:
    s = t['scores'][:W]
    w = l = ti = 0
    for k in range(W):
        o = by[(t['leagueId'], t['opp'][k])]['scores'][k]
        w += s[k] > o; l += s[k] < o; ti += s[k] == o
    ap = 0
    for k in range(W):
        others = [x['scores'][k] for x in T if x is not t]
        ap += sum(s[k] > z for z in others) + 0.5 * sum(s[k] == z for z in others)
    nm = t['name'].strip()
    p = pre[RENAMED.get(nm, nm)]
    prev = hist_in.get(f"{t['leagueId']}:{t['rosterId']}", {}).get('odds')
    teams[nm] = dict(name=nm, lg=t['leagueIdx'] + 1, lid=t['leagueId'], rid=t['rosterId'], w=w, l=l, t=ti,
                     rec=f'{w}-{l}' + (f'-{ti}' if ti else ''), pw=st.mean(s), pts=sum(s), sd=st.pstdev(s),
                     first9=st.mean(s[:9]), last4=st.mean(s[W - 4:W]), best=max(s), best_wk=s.index(max(s)) + 1,
                     big=sum(x >= 130 for x in s), ap=ap / (23 * W), exp_w=ap / 23,
                     pre_rank=p[0], proj=p[2], pre_title=p[4], old=RENAMED.get(nm),
                     odds=t['race']['odds'], odds_in=prev, scores=s)
order = sorted(teams.values(), key=lambda r: -r['pw'])
for i, r in enumerate(order):
    r['rank'] = i + 1
for lg in (1, 2):
    for i, r in enumerate(sorted([r for r in order if r['lg'] == lg], key=lambda r: -r['pw'])):
        r['lg_rank'] = i + 1


def rule_field(over=None):
    """The site's rule: top 2 in points, then the next 2 by record (ties count half), points break ties.
    over: {(team, week index): score} to ask "what if" (used for the spoiler check)."""
    over = over or {}
    sc = lambda t, k: over.get((t['name'].strip(), k), t['scores'][k])
    f = {}
    for lg in (0, 1):
        rec = {}
        for t in [t for t in T if t['leagueIdx'] == lg]:
            o = lambda k: sc(by[(t['leagueId'], t['opp'][k])], k)
            rec[t['name'].strip()] = (sum((sc(t, k) > o(k)) + 0.5 * (sc(t, k) == o(k)) for k in range(W)),
                                      sum(sc(t, k) for k in range(W)))
        bp = sorted(rec, key=lambda n: -rec[n][1])
        for n in bp[:2]:
            f[n] = 'points'
        for n in sorted(bp[2:], key=lambda n: (-rec[n][0], -rec[n][1]))[:2]:
            f[n] = 'record'
    return f


if FINAL:
    rf = rule_field()
    race_in = {n for n, r in teams.items() if r['odds'] >= 0.5}
    if len(race_in) == 8 and race_in != set(rf) and not FORCED:
        warn(f"Site race field {sorted(race_in)} differs from the rule {sorted(rf)}; using the site's.")
    field = race_in if len(race_in) == 8 and not FORCED else set(rf)
    for n, r in teams.items():
        r['status'] = 'IN' if n in field else 'OUT'
        r['via'] = rf.get(n)
        r['lean'] = r['status']
else:
    for r in teams.values():
        o = r['odds']
        r['status'] = 'IN' if o >= 1 else 'OUT' if o <= 0 else 'LONG SHOT' if o < 0.1 else 'ALIVE'
        r['lean'] = 'IN' if o >= 0.95 else 'OUT' if o <= 0.05 else None
        r['via'] = None
        r['odds_in'] = o
STATUS = {n: r['status'] for n, r in teams.items()}
ODDS = None
if FINAL:
    import sys
    sys.path.insert(0, HERE)
    from playoff_odds import run as run_odds
    ODDS = run_odds([n for n, s_ in STATUS.items() if s_ == 'IN'], quiet=True)


def wk_game(name, wk):
    r = teams[name]
    t = by[(r['lid'], r['rid'])]
    o = by[(r['lid'], t['opp'][wk - 1])]
    return t['scores'][wk - 1], o['name'].strip(), o['scores'][wk - 1]


def wk14(name):
    a, opp, b = wk_game(name, REG)
    verb = 'beat' if a > b else 'lost to' if a < b else 'tied'
    return f'{name} {verb} {opp} {a:.2f} to {b:.2f} in Week {REG}'


def pts_spot_gap(name):  # lead over 3rd if top 2 in points, otherwise deficit to 2nd
    lt = sorted([r for r in order if r['lg'] == teams[name]['lg']], key=lambda r: -r['pts'])
    i = [r['name'] for r in lt].index(name)
    return lt[i]['pts'] - lt[2]['pts'] if i < 2 else lt[1]['pts'] - lt[i]['pts']


# ---------------------------------------------------------------- draft numbers
rounds = {r: round(st.mean(o['pts'] for o in P if o.get('rd') == r), 1) for r in range(1, 9)}
under60 = {r: sorted(f"{o['n']} ({o['team']})" for o in P if o.get('rd') == r and o['pts'] < 60) for r in range(1, 6)}
qb_early = {lg: sorted((o['pick'], o['n'], o['team']) for o in P if o['league'] == lg and o['p'] == 'QB' and o.get('rd', 99) <= 6)
            for lg in ('League 1', 'League 2')}
r1 = {lg: {o['id'] for o in P if o['league'] == lg and o.get('rd') == 1} for lg in ('League 1', 'League 2')}
picks = {}
for o in P:
    if o.get('pick'):
        picks.setdefault(o['id'], {})[o['league']] = o['pick']
both36 = [v for v in picks.values() if len(v) == 2 and min(v.values()) <= 36]

# ---------------------------------------------------------------- player ranks
# now_rank: season points rank at the position across every rostered player (both leagues)
# draft_rank: order the position came off the board in that league's draft
uniq_p = {}
for o in P:
    uniq_p.setdefault(o['id'], o)
now_rank = {}
for pos in ('QB', 'RB', 'WR', 'TE'):
    for i, o in enumerate(sorted([o for o in uniq_p.values() if o['p'] == pos], key=lambda o: -o['pts'])):
        now_rank[o['id']] = i + 1
draft_rank = {}
for lg in ('League 1', 'League 2'):
    seen = {}
    for o in sorted([o for o in P if o['league'] == lg and o.get('pick')], key=lambda o: o['pick']):
        seen[o['p']] = seen.get(o['p'], 0) + 1
        draft_rank[(lg, o['id'])] = seen[o['p']]
rows_by_team = {}
for o in P:
    rows_by_team.setdefault(o['team'], []).append(o)


def short_of(full):  # "Kenneth Walker III" -> "K. Walker III", "A.J. Brown" -> "A. Brown"
    a = full.split()
    return f'{a[0][0]}. ' + ' '.join(a[1:])


def pl(team, name, pos=None):
    """A player row on a team, by Sleeper short name or full name (suffixes like Jr./III are optional)."""
    rows = rows_by_team[team]
    c = [o for o in rows if o['n'] == name and (pos is None or o['p'] == pos)]
    if not c:
        s = short_of(name)
        c = [o for o in rows if (o['n'] == s or o['n'].startswith(s + ' ')) and (pos is None or o['p'] == pos)]
    assert len(c) == 1, (team, name, pos, [o['n'] for o in c])
    return c[0]


def pick_lab(o):
    r = o['rd']
    return f"{r}.{o['pick'] - (r - 1) * 12:02d}"


def dr(team, name, pos=None):  # drafted rank label, e.g. WR8
    o = pl(team, name, pos); return f"{o['p']}{draft_rank[(o['league'], o['id'])]}"


def nr(team, name, pos=None):  # current rank label, e.g. WR87
    o = pl(team, name, pos); return f"{o['p']}{now_rank[o['id']]}"


def rk(team, name, pos=None):  # current rank number
    return now_rank[pl(team, name, pos)['id']]


def pts(team, *names):  # season points, summed, as a whole number
    return f"{sum(pl(team, n)['pts'] for n in names):.0f}"


def cpts(team, *names):  # counted (started) points, summed
    return f"{sum(pl(team, n)['counted_pts'] for n in names):.0f}"


def claim(cond, text, alt=''):
    """Use text only while the data still backs it up; otherwise use alt and flag it."""
    if cond:
        return text
    warn(f'Claim no longer true, replaced: "{re.sub("<[^>]+>", "", text).strip()}"')
    return alt


# [[flags Name:POS@team|ref]]  flags: ! = missed/hurt (blue), + = show the draft pick in the tag
# ref: '-' = name only, or an explicit Sleeper short name. Without a team (trend cards) it is name only.
TOK = re.compile(r"\[\[([!+]*)([^|\]@:]+?)(?::(QB|RB|WR|TE))?(?:@([^|\]]+))?(?:\|([^\]]+))?\]\]")


def render(text, team=None):
    def sub(m):
        flags, name, pos, tm, ref = m.groups()
        el = 'em' if '!' in flags else 'b'
        tm = tm or team
        if ref == '-' or not tm:
            return f'<{el}>{name}</{el}>'
        o = pl(tm, ref or name, pos)
        now = f"{o['p']}{now_rank[o['id']]}"
        if not o.get('pick'):
            tag = f'waivers &rarr; {now}'
        else:
            tag = f"{o['p']}{draft_rank[(o['league'], o['id'])]} &rarr; {now}"
            if '+' in flags:
                tag = f'{pick_lab(o)} · {tag}'
        return f'<{el}>{name}</{el}> <span class="tg">{tag}</span>'
    return TOK.sub(sub, text)


def made(name):  # status phrase for prose
    s = teams[name]['status']
    return {'IN': 'made the playoffs', 'OUT': 'missed the playoffs', 'ALIVE': f'still had Week {REG} to play for',
            'LONG SHOT': f'needed a miracle in Week {REG}'}[s]


# ---------------------------------------------------------------- computed storylines
# the Winless Bowl: two winless teams meeting late
def record_before(name, wk):
    r = teams[name]; t = by[(r['lid'], r['rid'])]; w = l = 0
    for k in range(wk - 1):
        o = by[(r['lid'], t['opp'][k])]['scores'][k]
        w += t['scores'][k] > o; l += t['scores'][k] < o
    return w, l


bowls = []
for n, r in teams.items():
    t = by[(r['lid'], r['rid'])]
    for wk in range(4, W + 1):
        opp = by[(r['lid'], t['opp'][wk - 1])]['name'].strip()
        if record_before(n, wk)[0] == 0 and record_before(opp, wk)[0] == 0 and t['scores'][wk - 1] > by[(r['lid'], t['opp'][wk - 1])]['scores'][wk - 1]:
            bowls.append((wk, n, opp))
bowl = max(bowls) if bowls else None  # the latest one is the funniest
if bowl:
    bw_wk, bw_win, bw_lose = bowl
    bw_a, _, bw_b = wk_game(bw_win, bw_wk)
    after = [wk_game(bw_win, k)[0] > wk_game(bw_win, k)[2] for k in range(bw_wk + 1, W + 1)]
    bw_after = f'{sum(after)}-{len(after) - sum(after)}'


def start_streak(name):  # losses before the first win
    r = teams[name]; t = by[(r['lid'], r['rid'])]; n = 0
    for k in range(W):
        if t['scores'][k] > by[(r['lid'], t['opp'][k])]['scores'][k]:
            break
        n += 1
    return n


# ---------------------------------------------------------------- awards (computed)
games = []  # (week, loser, loser score, winner, winner score)
for t in T:
    for k in range(W):
        o = by[(t['leagueId'], t['opp'][k])]
        if t['scores'][k] < o['scores'][k]:
            games.append((k + 1, t['name'].strip(), t['scores'][k], o['name'].strip(), o['scores'][k]))
closest = min(games, key=lambda g: g[4] - g[2])
hi_loss = max(games, key=lambda g: g[2])
lo_win = min(games, key=lambda g: g[4])
blowout = max(games, key=lambda g: g[4] - g[2])
all_scores = [(t['scores'][k], k + 1, t['name'].strip()) for t in T for k in range(W)]
season_hi, season_lo = max(all_scores), min(all_scores)
lows = Counter(min(T, key=lambda t: t['scores'][k])['name'].strip() for k in range(W))
low_team, low_n = lows.most_common(1)[0]
missed = [r for r in order if r['status'] == 'OUT' or (not FINAL and r['lean'] != 'IN' and r['odds'] < 0.5)]
out_best = max(missed, key=lambda r: r['pw'])
unlucky = max(order, key=lambda r: r['exp_w'] - r['w'])
auto = teams['danodell']
worse_than_auto = sum(r['w'] < auto['w'] for r in order)
hosp = Counter()
for o in P:
    if (o.get('rd') or 99) <= 6:
        hosp[o['team']] += o['zero_wks']
hosp_top = hosp.most_common(1)[0][1]
hosp_teams = [t for t, v in hosp.items() if v == hosp_top]
tua = [o for o in P if o['n'] == 'T. Tagovailoa']
strib = [o for o in P if o['n'] == 'D. Stribling']
miss10 = {n: sum(o['zero_wks'] for o in rows_by_team[n] if (o.get('rd') or 99) <= 10) for n in teams}
no_exc = min([r['name'] for r in order if r['rank'] > 16], key=lambda n: miss10[n])
ne_rank = 1 + sum(v < miss10[no_exc] for v in miss10.values())
ne_tied = sum(v == miss10[no_exc] for v in miss10.values()) > 1
ne_r1 = min([o for o in rows_by_team[no_exc] if o.get('rd')], key=lambda o: o['pick'])
peaked = season_hi[1] <= 4 and teams[season_hi[2]]['last4'] < teams[season_hi[2]]['pw']

# ---------------------------------------------------------------- facts used in the text
gibbs_top = max(uniq_p.values(), key=lambda o: o['pts'])['n'] == 'J. Gibbs'
steadiest = min(order, key=lambda r: r['sd'])['name']
fall = max(order, key=lambda r: r['rank'] - r['pre_rank'])['name']
by_ap = sorted(order, key=lambda r: r['ap'])
last4_lg2 = max([r for r in order if r['lg'] == 2], key=lambda r: r['last4'])['name']
first9_top = max(order, key=lambda r: r['first9'])['name']
qb_r24_teams = sorted({o['team'] for o in P if o['p'] == 'QB' and o.get('rd') in (2, 3, 4)})
qb_r24_in = [n for n in qb_r24_teams if STATUS[n] == 'IN']
qb_r24_open = [n for n in qb_r24_teams if STATUS[n] in ('ALIVE', 'LONG SHOT')]
top3_waited = all(min([o['rd'] for o in rows_by_team[r['name']] if o['p'] == 'QB' and o.get('rd')] or [99]) >= 6
                  for lg in (1, 2) for r in sorted([r for r in order if r['lg'] == lg], key=lambda r: -r['pts'])[:3])
top2_pts = [r['name'] for r in sorted(order, key=lambda r: -r['pts'])[:2]]

FULL = {'D. Achane': "De'Von Achane", 'A. Brown': 'A.J. Brown', 'J. Love': 'Jeremiyah Love'}
NOTE = {'D. Achane': ' (torn ACL)'}
r2_bust = Counter(o['n'] for o in P if o.get('rd') == 2 and o['pts'] < 60)
for n in r2_bust:
    if n not in FULL:
        warn(f'New round-2 player under 60 points: {n}. Add a display name to FULL.')
r2_list = [f"[[!{FULL.get(n, n)}]]" + (' twice' if c == 2 else '') + NOTE.get(n, '') for n, c in r2_bust.most_common()]
r2_text = ', '.join(r2_list[:-1]) + ' and ' + r2_list[-1] if len(r2_list) > 1 else ''.join(r2_list)
qb_line = (f"and all {nw(len(qb_r24_teams))} missed the playoffs" if not qb_r24_in and not qb_r24_open else
           f"and none of them is in yet" if not qb_r24_in else
           f"and {'only ' if len(qb_r24_in) < len(qb_r24_teams) / 2 else ''}{nw(len(qb_r24_in))} made the playoffs")
if len(qb_r24_in) >= len(qb_r24_teams) / 2:
    warn('Trend card "League 2 went QB early. It didn\'t pay." no longer fits: half the early-QB teams made it.')

# ---------------------------------------------------------------- hand-written text
TRENDS = [
    ("Round 2 was a minefield",
     f"Round 1 averaged {rounds[1]:.0f} points. Round 2 averaged {rounds[2]:.0f}"
     + claim(abs(rounds[2] - rounds[5]) < 10, f", about what round 5 did ({rounds[5]:.0f})", '') + ". "
     f"{nw(sum(r2_bust.values())).capitalize()} second-rounders finished under 60 points: {r2_text}. "
     f"A.J. Brown went 2.08 in both leagues, as the {dr('prettyboypierce870', 'A. Brown')} and the {dr('Stout265', 'A. Brown')}. "
     f"He finished as the {nr('Stout265', 'A. Brown')}." + claim(rk('Stout265', 'A. Brown') > 60, " That is not a typo.")),
    ("League 2 went QB early. It didn't pay.",
     f"League 2 took {nw(len(qb_early['League 2']))} QBs in the first six rounds; League 1 took {nw(len(qb_early['League 1']))}. "
     f"{nw(len(qb_r24_teams)).capitalize()} teams used a round 2 to 4 pick on a QB, {qb_line}. "
     + claim(top3_waited, "The top three scorers in each league all waited until round 6 or later. ")
     + "Consider this the annual reminder that QB is the deepest position in best ball. Everyone will ignore it again next August."),
    ("The QBs that won weren't the first ones taken",
     f"[[Joe Burrow]] went as the {dr('Dilliams44', 'J. Burrow')} and {dr('WPlummer', 'J. Burrow')} and finished as the {nr('WPlummer', 'J. Burrow')}. "
     f"[[Dak Prescott]] (drafted {dr('tonymonster', 'D. Prescott')} and {dr('BowB4MePeasant777', 'D. Prescott')}) finished as the {nr('tonymonster', 'D. Prescott')}, "
     f"[[Brock Purdy]] ({dr('troytan', 'B. Purdy')}, {dr('Jumb0Sm00th', 'B. Purdy')}) the {nr('troytan', 'B. Purdy')} and "
     f"[[C.J. Stroud]] ({dr('troytan', 'C. Stroud')}, {dr('My Njigba Allen', 'C. Stroud')}) the {nr('troytan', 'C. Stroud')}. "
     f"[[!Lamar Jackson]] went as the {dr('Jumb0Sm00th', 'L. Jackson')} in both leagues and finished as the {nr('Jumb0Sm00th', 'L. Jackson')}."),
    ("The steals were in the back half",
     f"[[Chuba Hubbard]] went as the {dr('prettyboypierce870', 'C. Hubbard')} and {dr('caleb028', 'C. Hubbard')} and finished as the {nr('caleb028', 'C. Hubbard')}. "
     f"[[Matthew Golden]] went as the {dr('Dilliams44', 'M. Golden')} and {dr('jsjoslin18', 'M. Golden')} and finished as the {nr('jsjoslin18', 'M. Golden')}. "
     f"[[Isaiah Likely]] went as the {dr('calebjbauer', 'I. Likely')} and {dr('My Njigba Allen', 'I. Likely')} and finished as the {nr('calebjbauer', 'I. Likely')}. "
     f"Rookie [[Emmett Johnson]] went as the {dr('tonymonster', 'E. Johnson')} and {dr('calebterry', 'E. Johnson')} to tonymonster and calebterry"
     + claim(set(top2_pts) == {'tonymonster', 'calebterry'}, ", the top two scorers in the tournament,", '')
     + f" and finished as the {nr('calebterry', 'E. Johnson')}."),
    ("Two leagues, one board",
     f"{len(r1['League 1'] & r1['League 2'])} of the 12 first-round picks were the same players in both leagues, and the top 36 "
     f"picks landed {st.mean(abs(v['League 1'] - v['League 2']) for v in both36):.1f} spots apart on average. So the same disasters "
     "hit a team in each league: Achane went 2.04 in both, A.J. Brown 2.08 in both, Puka Nacua in round 1 in both."),
    ("The schedule picked some winners",
     f"danodell, the autodraft, went {auto['rec']} with a {apf(auto['ap'])} all-play: the scores of a {nw(auto['exp_w'])}-win team. "
     f"BowB4MePeasant777 went {teams['BowB4MePeasant777']['rec']} with a {apf(teams['BowB4MePeasant777']['ap'])}, "
     f"closer to {nw(teams['BowB4MePeasant777']['exp_w'])}. WPlummer ({apf(teams['WPlummer']['ap'])}) went {teams['WPlummer']['rec']} and "
     f"{made('WPlummer')}; My Njigba Allen ({apf(teams['My Njigba Allen']['ap'])}) went {teams['My Njigba Allen']['rec']} and {made('My Njigba Allen')}."),
]

# Blurbs: a string, or a dict with 'body' plus 'IN' and 'OUT' endings for teams the last week decides.
# Written about the team and its players, in full sentences (no "You did..."; the awards page talks to the winner).
# %END% marks where the ending goes (default: the end). %WK14% becomes "<team> beat/lost to X a to b in Week 14",
# %SCORE% "a to b", %OPP% the Week 14 opponent, %VIA% "on points"/"on record", %GAP% the margin around the second points spot.
# Players: [[Name]] gets a tag (positional ranks), [[+Name]] adds the pick, [[!Name]] is blue.
tm, cb, dw = teams['tonymonster'], teams['calebterry'], teams['danodell']
ar, jt, s265 = teams['Aray'], teams['Justintime85'], teams['Stout265']
fj = teams['Free Josh Jacobs']
BLURB = {
    # League 1
    'tonymonster':
        f"The preseason board had tonymonster {ordinal(tm['pre_rank'])} of 24 at {tm['pre_title']}. The board would like to apologize. "
        "[[Bucky Irving]], [[Trey McBride]], [[Dak Prescott]] and [[Jordan Love]] all beat their draft slots, and rookie "
        "[[+Emmett Johnson]] put up 72 points in Weeks 10 to 12 while Kenneth Walker was out. [[!De'Zhaun Stribling]] "
        + claim(pl('tonymonster', 'D. Stribling')['pts'] == 0, "finished with zero points, and it didn't matter.",
                f"finished with {pts('tonymonster', 'D. Stribling')} points, and it didn't matter."),
    'calebjbauer':
        "The preseason No. 1 held up. [[CeeDee Lamb]] delivered, and [[+Rhamondre Stevenson]] and [[+Isaiah Likely]] "
        "were late bargains. The QB room is another story. Drafting four QBs looked like overkill in August and not nearly "
        "enough by December: [[!Kyler Murray]] got hurt and lost his job to Kirk Cousins, [[!Tyler Shough]] separated his throwing "
        "shoulder in Week 12, and [[!Malik Willis]] has been on IR with a core injury since early November. [[+Geno Smith]], the floor is yours.",
    'Dilliams44':
        f"[[Jahmyr Gibbs]] did what a 1.01 is supposed to do, which almost never happens: {pts('Dilliams44', 'J. Gibbs')} points"
        + claim(gibbs_top, ", the most in the tournament") + ". [[Joe Burrow]] and [[Matthew Golden]] were the steals. "
        f"At the other end, [[!+Jeremiyah Love]] and [[!+David Montgomery]] combined for {pts('Dilliams44', 'J. Love', 'D. Montgomery')} points.",
    'Free Josh Jacobs': {
        'body': "This was Tractorcito on the preseason board. Renaming the team after a seventh-round running back was a bold move: "
                "[[!Josh Jacobs]] missed six games on the exempt list, played three, broke a finger, and didn't return until Week 13. "
                "[[!Terry McLaurin]] (patellar tendon), [[!Davante Adams]] (hamstring) and [[!Jayden Reed]] (neck) all went down too. "
                f"The Week {fj['best_wk']} score of {fj['best']:.1f} "
                + claim(season_hi[2] == 'Free Josh Jacobs', 'was the season high', 'was the team best') +
                f", but the team averaged {st.mean(fj['scores'][fj['best_wk']:9]):.1f} from Weeks {fj['best_wk'] + 1} to 9 and "
                f"{st.mean(fj['scores'][9:W]):.1f} from Week 10 on.",
        'IN': "%WK14% to take the last League 1 spot.",
        'OUT': "%WK14% with the last League 1 spot on the line."},
    'ptomp': {
        'body': "The preseason board had ptomp 15th. [[Javonte Williams]] was one of the best picks in League 1, and [[George Kittle]] "
                "was great. [[!Drake Maye]] was the QB4 through Week 9 before he broke his fibula in Munich, and it was Bo Nix from there.",
        'IN': "%WK14% to take the last League 1 spot.",
        'OUT': "%WK14% with the last League 1 spot on the line."},
    'BW(B)BS':
        f"Even with [[Jaxon Smith-Njigba]] and [[Josh Allen]], BW(B)BS went {teams['BW(B)BS']['rec']}. [[!TreVeyon Henderson]] scored "
        f"{pts('BW(B)BS', 'T. Henderson')} points all season, and [[!Courtland Sutton]] wasn't much better. "
        + claim(abs(teams['BW(B)BS']['exp_w'] - teams['BW(B)BS']['w']) < 1,
                f"A {apf(teams['BW(B)BS']['ap'])} all-play says that record is exactly what the team deserved, which is somehow worse than bad luck."),
    'prettyboypierce870':
        "Two of the best backs in the tournament were on this roster: [[Christian McCaffrey]] and [[+Chuba Hubbard]]. "
        f"[[!+A.J. Brown]], [[!Lamar Jackson]] and [[!Michael Pittman Jr.]] combined for "
        f"{pts('prettyboypierce870', 'A. Brown', 'L. Jackson', 'M. Pittman Jr.')} points.",
    'troytan': {
        'body': "troytan drafted three QBs"
                + claim(max(rk('troytan', n) for n in ('B. Purdy', 'C. Stroud', 'B. Young')) <= 10, " who all finished in the top 10") +
                ": [[Brock Purdy]], [[C.J. Stroud]] and [[+Bryce Young]]. Best ball counts one a week, so the other two mostly watched. "
                "[[+Christian Watson]] was a steal. "
                f"[[!+Brock Bowers]] missed {nw(pl('troytan', 'B. Bowers')['zero_wks'])} games, and [[!Jaylen Waddle]] was not what anyone paid for.",
        'IN': "troytan needed a win and about 70 points of help in Week 14 and got both.",
        'OUT': "troytan needed a win and about 70 points of help in Week 14 and lost to %OPP%, %SCORE%."},
    'danodell':
        "danodell let the autodraft pick. It took [[Bijan Robinson]] and [[Drake London]], found [[+Blake Corum]] late, and lost "
        f"[[!Jalen Hurts]] to blood clots in October. A {apf(dw['ap'])} all-play is about {nw(dw['exp_w'])} wins of scoring, "
        f"and the autodraft won {nw(dw['w'])}. More on that on the awards page.",
    'Gonedge':
        "Gonedge drafted four QBs: [[!Jaxson Dart]] (knee, done after Week 2), [[!Justin Herbert]] (concussion), Marcus Mariota, and "
        f"[[!Tua Tagovailoa]], who finished {claim(pl('Gonedge', 'T. Tagovailoa')['pts'] < 0, 'with negative points', 'with ' + pts('Gonedge', 'T. Tagovailoa') + ' points')}. "
        "[[James Cook]], [[Tetairoa McMillan]] and [[Tony Pollard]] all hit. [[!+De'Von Achane]] tore his ACL in Week 3.",
    'tteague':
        "[[!+Puka Nacua]] missed Weeks 2 and 3, was still the WR4 by Week 9, and hurt his knee on the last play of that game. "
        "[[!Colston Loveland]] and [[!Omarion Hampton]] never got going. "
        + (claim(bowl and bowl[1] == 'tteague',
                 f"The highlight was the Week {bowl[0]} Winless Bowl, 0-{bowl[0] - 1} against 0-{bowl[0] - 1} {bowl[2]}: "
                 f"tteague won it {bw_a:.2f} to {bw_b:.2f} and went {bw_after} the rest of the way.") if bowl else ''),
    'Aray':
        f"The board had Aray {ordinal(ar['pre_rank'])}. We knew it might be rough, but holy shit, you exceeded expectations: "
        + claim(ar['rank'] == 24, 'last in points, ', f"{ordinal(ar['rank'])} in points, ")
        + f"0-{start_streak('Aray')} to start"
        + (f" (including a loss in the Winless Bowl)" if bowl and bowl[2] == 'Aray' else '')
        + f", and the lowest score of the week {nw(lows['Aray'])} times. [[!Saquon Barkley]] fought a stinger, a hamstring and his back, "
        f"and [[!Jadarian Price]] and [[!Alec Pierce]] combined for {pts('Aray', 'J. Price', 'A. Pierce')} points. "
        "[[Harold Fannin Jr.]], [[Rome Odunze]] and [[+Khalil Shakir]] were the bright spots. "
        + (f"The season ended with two straight wins, both against teams playing for a spot: a season-high {wk_game('Aray', 13)[0]:.1f} "
           f"over ptomp in Week 13 (ptomp missed the playoffs by one win) and {wk_game('Aray', 14)[0]:.1f} over troytan in Week 14."
           if FINAL and wk_game('Aray', 13)[1] == 'ptomp' and wk_game('Aray', 13)[0] > wk_game('Aray', 13)[2]
           and wk_game('Aray', 14)[0] > wk_game('Aray', 14)[2] and ar['best_wk'] == 13 and STATUS['ptomp'] == 'OUT'
           and teams['ptomp']['w'] == teams['Free Josh Jacobs']['w'] - 1
           else claim(ar['best_wk'] == 13, f"A season-high {ar['best']:.1f} in Week 13 beat ptomp in the middle of their playoff push.",
                      "A Week 13 win over ptomp came in the middle of their playoff push.")),
    # League 2
    'calebterry':
        "Boring in the best way: "
        + claim(steadiest == 'calebterry', 'the steadiest team in the tournament', 'steady all year')
        + claim(cb['lg_rank'] == 1, ' and the top scorer in League 2') + ". Waiting on QB paid off with [[+Jordan Love]]. "
        "[[Tony Pollard]], [[Blake Corum]], [[Travis Kelce]] and [[+Emmett Johnson]] all beat their draft slots. "
        "Nothing to roast here. Annoying.",
    'BowB4MePeasant777': {
        'body': f"A {apf(teams['BowB4MePeasant777']['ap'])} all-play says this was a {nw(teams['BowB4MePeasant777']['exp_w'])}-win team"
                + claim(unlucky['name'] == 'BowB4MePeasant777', ', the unluckiest in the tournament')
                + f"; the record says {teams['BowB4MePeasant777']['rec']}. "
                "[[Bijan Robinson]], [[+Javonte Williams:RB]] and [[Dak Prescott]] counted for "
                f"{sum(pl('BowB4MePeasant777', n, p)['counted_pts'] for n, p in (('B. Robinson', None), ('J. Williams', 'RB'), ('D. Prescott', None))):.0f} "
                "points between them. [[!Jayden Reed]] and [[!Jaxson Dart]] were done by Week 2.",
        'IN': "%WK14% and got in %VIA%.",
        'OUT': "%WK14% and missed the second points spot by %GAP%."},
    'Stout870': {
        'body': claim(first9_top == 'Stout870', 'Stout870 was the best team in the tournament through Week 9', 'Stout870 was rolling through Week 9')
                + f" at {teams['Stout870']['first9']:.0f} a week. After that, the training room took over: [[!+Puka Nacua]] (missed Weeks 2 and 3, "
                "done after Week 9), [[!Brock Bowers]] (ankle), and late in the year [[!Tee Higgins]], [[!Bhayshul Tuten]] and "
                "[[!Parker Washington]]. There was also a Week 3 loss to Justintime85 by 0.36 points. %END% This is fine. Everything is fine.",
        'IN': "%WK14% and still got in %VIA%.",
        'OUT': ("Week 14 brought another loss to Justintime85, %SCORE%, and a miss on the second points spot by %GAP%."
                if FINAL and wk_game('Stout870', REG)[1] == 'Justintime85' and wk_game('Stout870', REG)[0] < wk_game('Stout870', REG)[2]
                else "%WK14% and missed the second points spot by %GAP%.")},
    'My Njigba Allen': {
        'body': f"The preseason board had My Njigba Allen 21st, and it finished {ordinal(teams['My Njigba Allen']['lg_rank'])} in League 2 in points. "
                "[[Jaxon Smith-Njigba]] and [[Josh Allen]] did their jobs, and [[+Isaiah Likely]] and [[+C.J. Stroud]] were "
                "late-round gems. "
                + (f"WPlummer had about the same all-play ({apf(teams['WPlummer']['ap'])} to "
                   f"{apf(teams['My Njigba Allen']['ap'])}) and went {teams['WPlummer']['rec']}."
                   if abs(teams['WPlummer']['ap'] - teams['My Njigba Allen']['ap']) < 0.01 else
                   f"Its all-play was better than WPlummer's ({apf(teams['My Njigba Allen']['ap'])} to "
                   f"{apf(teams['WPlummer']['ap'])}), and WPlummer went {teams['WPlummer']['rec']}."
                   if teams['My Njigba Allen']['ap'] > teams['WPlummer']['ap'] else ''),
        'IN': "%WK14% and snuck in %VIA%.",
        'OUT': ("The Gold Participation Trophy is on the awards page." if out_best['name'] == 'My Njigba Allen' else
                "The Schedule Owes You Money award is on the awards page." if unlucky['name'] == 'My Njigba Allen' else "")},
    'WPlummer': {
        'body': "[[Jahmyr Gibbs]] and [[Joe Burrow]] went with the first and fifth picks, and WPlummer let them cook: "
                f"{cpts('WPlummer', 'J. Gibbs', 'J. Burrow')} counted points between them. A {apf(teams['WPlummer']['ap'])} all-play "
                f"says about {nw(teams['WPlummer']['exp_w'])} wins. The record says {nw(teams['WPlummer']['w'])}.",
        'IN': "",
        'OUT': "%WK14% and missed anyway."},
    'jsjoslin18': {
        'body': "The draft opened RB, RB, RB: [[!+Omarion Hampton]], [[Kenneth Walker]] and [[!Travis Etienne Jr.]]. One of the three worked, "
                "and he missed three weeks with a groin injury. [[Matthew Golden]] bailed them out. At QB, Shough (shoulder) and Willis (core) "
                "are hurt, so it's Jacoby Brissett while Lamar Jackson sits on IR.",
        'IN': "%WK14% and got in %VIA%.",
        'OUT': "%WK14% and missed the playoffs."},
    'Jumb0Sm00th':
        "[[Christian McCaffrey]], [[+Christian Watson]] and [[Brock Purdy]] were great. [[!+Lamar Jackson]] was not, "
        "and the tag says it all.",
    'mbrashear': {
        'body': "[[CeeDee Lamb]], [[George Pickens]], [[Harold Fannin Jr.]] and [[Jared Goff]] all hit. [[!+De'Von Achane]] and "
                f"[[!Colston Loveland]] had {pts('mbrashear', 'D. Achane', 'C. Loveland')} points combined.",
        'IN': "%WK14% and got the help it needed.",
        'OUT': "mbrashear needed a win and help in Week 14 and lost to %OPP%, %SCORE%."},
    'Stout265':
        f"The preseason board had Stout265 dead last at {s265['pre_title']}. We figured it'd be ass. "
        + ("It was not ass! " if s265['rank'] <= 17 else "It was only a little ass: " if s265['rank'] <= 21 else "It was ass: ")
        + f"{ordinal(s265['rank'])} of 24 in points, ahead of {nw(24 - s265['rank'])} teams. "
        + "[[Jonathan Taylor]], [[Trey McBride]] and rookie [[+Jonah Coleman]] held up. [[!+A.J. Brown]] and [[!Terry McLaurin]] "
        f"combined for {pts('Stout265', 'A. Brown', 'T. McLaurin')} points, and [[!Drake Maye]] broke his fibula.",
    'Justintime85':
        f"Justintime85 was {ordinal(jt['pre_rank'])} on the preseason board and finished {ordinal(jt['rank'])} in points"
        + claim(fall == 'Justintime85', ', the biggest fall in the tournament') + ". [[James Cook]] and [[Bucky Irving]] were great. "
        + claim(pl('Justintime85', 'J. Hurts')['counted'] == 0, "[[!+Jalen Hurts]] counted for exactly zero weeks before blood clots ended his season",
                "[[!+Jalen Hurts]] was lost to blood clots")
        + f", [[!Michael Pittman Jr.]] scored {pts('Justintime85', 'M. Pittman Jr.')} points, and [[!Kyler Murray]] got hurt twice. "
        "[[+Bryce Young]] saved the QB spot, which is a sentence nobody expected to write."
        + (f" The consolation: two wins over Stout870, one by {closest[4] - closest[2]:.2f} points."
           if closest[3] == 'Justintime85' and closest[1] == 'Stout870' and wk_game('Justintime85', REG)[1] == 'Stout870'
           and wk_game('Justintime85', REG)[0] > wk_game('Justintime85', REG)[2] else ''),
    'caleb028':
        "[[+Chuba Hubbard]] was one of League 2's steals, but [[!Justin Herbert]] and [[!Saquon Barkley]] gave it right back. "
        f"[[Matthew Stafford]] counted {nw(pl('caleb028', 'M. Stafford')['counted'])} times."
        + (" The No Excuses award is on the awards page." if no_exc == 'caleb028' else ''),
    'nnjrh':
        "[[Ja'Marr Chase]], [[Chris Olave]] and [[D'Andre Swift]] showed up. [[!Jeremiyah Love|-]], [[!David Montgomery|-]], "
        "[[!Alec Pierce|-]], [[!De'Zhaun Stribling|-]] and [[!Jalen McMillan|-]] did not: five picks in the first 16 rounds, "
        f"{pts('nnjrh', 'J. Love', 'D. Montgomery', 'A. Pierce', 'D. Stribling', 'J. McMillan')} points combined, and "
        f"{nw(sum(pl('nnjrh', n)['pts'] == 0 for n in ('J. Love', 'D. Montgomery', 'A. Pierce', 'D. Stribling', 'J. McMillan')))} "
        "of them scored zero. "
        + (lambda tie, k: (f"nnjrh finished tied with {' and '.join(tie)} for the " if tie else "nnjrh finished with the ")
           + {1: 'lowest', 2: 'second-lowest', 3: 'third-lowest'}.get(k, '') + f" all-play in the tournament ({apf(teams['nnjrh']['ap'])})."
           if k <= 3 else f"nnjrh's all-play was {apf(teams['nnjrh']['ap'])}.")(
            [r['name'] for r in order if r['name'] != 'nnjrh' and abs(r['ap'] - teams['nnjrh']['ap']) < 1e-9],
            1 + sum(r['ap'] < teams['nnjrh']['ap'] - 1e-9 for r in order)),
}
for n in ('nnjrh',):
    assert all(pl(n, x).get('rd', 99) <= 16 for x in ('J. Love', 'D. Montgomery', 'A. Pierce', 'D. Stribling', 'J. McMillan'))

# News (injuries, depth charts). Dated NEWS_AS_OF: redo after Week 14.
def wkpts(team, name, week):  # a player's points in one week
    return pl(team, name)['weekly'][week - 1]


WATCH = {  # news as of NEWS_AS_OF; numbers come from the data
    'tonymonster': f"Tee Higgins (hamstring) came back in Week {REG} ({wkpts('tonymonster', 'T. Higgins', REG):.1f}). With Kenneth Walker back, "
                   f"Emmett Johnson has {wkpts('tonymonster', 'E. Johnson', REG - 1) + wkpts('tonymonster', 'E. Johnson', REG):.1f} points the last two weeks.",
    'calebjbauer': "QB room: Tyler Shough (shoulder) is already ruled out for Week 15, Malik Willis (core) is still on IR, and Kyler Murray "
                   f"lost his job to Kirk Cousins. That leaves Geno Smith, who had {wkpts('calebjbauer', 'G. Smith', REG):.1f} in Week {REG}.",
    'Dilliams44': f"Jahmyr Gibbs (low ankle sprain) sat out Week {REG}; the Lions are optimistic he plays Week 15 at Minnesota on Sunday night. "
                  f"Joe Burrow is playing through his ankle ({wkpts('Dilliams44', 'J. Burrow', REG):.1f} in Week {REG}).",
    'calebterry': claim(steadiest == 'calebterry', 'Steadiest team in the tournament. ')
                  + f"Emmett Johnson's role shrank with Kenneth Walker back ({wkpts('calebterry', 'E. Johnson', REG):.1f} in Week {REG}).",
    'WPlummer': f"Same Gibbs and Burrow core as Dilliams44. Gibbs (ankle) missed Week {REG} and is expected back for Week 15.",
    'BowB4MePeasant777': f"Tucker Kraft was carted off with a knee injury in Week {REG}; the Packers say it isn't his ACL, but he may miss the rest of the season. "
                         + claim(last4_lg2 == 'BowB4MePeasant777', 'Best last-four average in League 2.'),
    'Stout870': "Higgins, Tuten and Washington all missed Weeks 12 and 13; Bowers hasn't played since Week 10.",
    'Free Josh Jacobs': f"Kenneth Walker ({wkpts('Free Josh Jacobs', 'K. Walker III', REG):.1f}) and Josh Jacobs ({wkpts('Free Josh Jacobs', 'J. Jacobs', REG):.1f}) "
                        f"both played in Week {REG}. Davante Adams hasn't played since Week 6.",
    'ptomp': "Drake Maye is out (fibula). Bo Nix is the QB.",
    'jsjoslin18': f"QBs Tyler Shough (shoulder) and Malik Willis (core) are out, so it's Jacoby Brissett ({wkpts('jsjoslin18', 'J. Brissett', REG):.1f} "
                  f"in Week {REG}) while Lamar Jackson stays on IR. Mike Evans is playing through Achilles tendinitis.",
}

# Before Week 14 only: what each bubble team needs (hand-written from the race odds and matchups)
DRAFT_SCENARIOS = {
    1: ['<b>Free Josh Jacobs vs ptomp:</b> win and in.',
        'troytan needs to beat Aray and finish ahead of the winner on season points (about 70 behind).'],
    2: ['<b>BowB4MePeasant777</b> (vs Stout265) and <b>Stout870</b> (vs Justintime85) are 4.5 apart for the second points spot.',
        '<b>jsjoslin18</b> is in with a win over Jumb0Sm00th.',
        '<b>WPlummer</b> is in unless calebterry drops out of the top two in points and jsjoslin18 passes it with a win.',
        'mbrashear needs to beat calebterry and get help.'],
}

# ---------------------------------------------------------------- html
E = html.escape
CSS = """
:root{--ground:#142334;--up:#1a2d40;--well:#0f1b29;--concrete:#F2EDE3;--muted:#C3B7A0;--gold:#E0A83C;--blue:#4A7CA6;--blue-l:#8DB3D6}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b1520;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;color:var(--concrete)}
.page{width:820px;background:var(--ground);padding:28px 32px 20px;margin:0 auto 24px}
header{text-align:center;padding-bottom:12px;border-bottom:2px solid var(--gold);margin-bottom:12px}
.k{font-size:11px;letter-spacing:.32em;color:var(--gold);font-weight:bold}
h1{font-size:28px;letter-spacing:.12em;margin:6px 0 4px}
.sub{font-size:12.5px;color:var(--muted);letter-spacing:.05em}
.draft{display:inline-block;margin-top:8px;font-size:10px;letter-spacing:.2em;color:var(--gold);border:1px solid var(--gold);padding:3px 8px;border-radius:3px}
.sec{font-size:12px;letter-spacing:.24em;color:var(--gold);font-weight:bold;margin:16px 0 8px}
.lede{font-size:12.5px;line-height:1.5;color:var(--concrete);margin-bottom:10px}
.lede b{color:var(--gold)}
table.board{width:100%;border-collapse:collapse;font-size:12px}
table.board th{font-size:9.5px;letter-spacing:.14em;color:var(--muted);font-weight:bold;text-align:left;padding:5px 6px;border-bottom:1px solid rgba(195,183,160,.35)}
table.board td{padding:5px 6px;border-bottom:1px solid rgba(195,183,160,.08);white-space:nowrap}
table.board tr.alt td{background:rgba(255,255,255,.025)}
table.board .r{text-align:right}
table.board .n{color:var(--muted);width:22px}
table.board .tm{font-weight:bold}
.aka{font-weight:normal;color:var(--muted);font-size:10.5px;margin-left:6px}
.lgc{font-size:10px;color:var(--muted);letter-spacing:.08em}
.mut{color:var(--muted)}
.b{font-weight:bold}
.mv{display:inline-block;width:30px;text-align:right;font-size:11px}
.up{color:var(--gold)} .dn{color:var(--blue-l)}
.st{display:inline-block;font-size:9px;letter-spacing:.12em;font-weight:bold;padding:2px 6px;border-radius:3px;min-width:62px;text-align:center}
.st.in{background:var(--gold);color:var(--ground)}
.st.alive{border:1px solid var(--gold);color:var(--gold)}
.st.long{border:1px solid rgba(195,183,160,.45);color:var(--muted)}
.st.out{color:rgba(195,183,160,.55)}
.team .st.out{min-width:0;padding-left:0}
.foot{font-size:10.5px;color:var(--muted);margin-top:8px;line-height:1.5}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.card{background:var(--up);border-radius:6px;padding:11px 13px}
.card .t{font-size:11px;letter-spacing:.14em;color:var(--gold);font-weight:bold;margin-bottom:6px;text-transform:uppercase}
.card .t .if{color:var(--muted);font-weight:normal}
.card p{font-size:12.2px;line-height:1.5}
.card p b{color:var(--gold);font-weight:bold}
.card p em,.team p em,.ifs em{color:var(--blue-l);font-style:normal;font-weight:bold}
.lede em{color:var(--blue-l);font-style:normal;font-weight:bold}
.team{background:var(--up);border-radius:6px;padding:10px 13px;margin-bottom:8px;border-left:3px solid transparent}
.team.in{border-left-color:var(--gold)}
.team.alive{border-left-color:rgba(224,168,60,.45)}
.team .hd{display:flex;align-items:center;gap:10px;margin-bottom:5px}
.team .nm{font-size:15px;font-weight:bold}
.team .meta{margin-left:auto;font-size:11px;color:var(--muted);letter-spacing:.03em}
.team .meta b{color:var(--concrete)}
.team p{font-size:12.2px;line-height:1.5}
.team p b,.ifs b{color:var(--gold);font-weight:bold}
.ifs{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:7px}
.ifs div{border:1px dashed rgba(195,183,160,.4);border-radius:4px;padding:5px 8px;font-size:11.5px;line-height:1.45;color:var(--concrete)}
.ifs .ifk{display:block;font-size:9px;letter-spacing:.16em;color:var(--muted);font-weight:bold;margin-bottom:2px}
.ph{color:var(--muted);font-style:italic}
.fmt{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:6px}
.fmt div{background:var(--well);border-radius:5px;padding:9px 11px;text-align:center}
.fmt .w{font-size:10px;letter-spacing:.2em;color:var(--gold);font-weight:bold}
.fmt .x{font-size:20px;font-weight:bold;margin:3px 0 2px}
.fmt .y{font-size:11px;color:var(--muted)}
.field{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.field .card ul{list-style:none;font-size:12.2px;line-height:1.5}
.field .card li{padding-left:12px;position:relative;margin-top:3px}
.field .card li:before{content:"";position:absolute;left:0;top:7px;width:5px;height:5px;background:var(--gold)}
.field .card li.miss:before{background:rgba(195,183,160,.5)}
.field .card li.miss{color:var(--muted)}
.field .card li b{color:var(--gold)}
.field .card li .x{color:var(--muted);font-size:11px}
table.form{width:100%;border-collapse:collapse;font-size:11.8px}
table.form th{font-size:9.5px;letter-spacing:.12em;color:var(--muted);text-align:left;padding:5px 6px;border-bottom:1px solid rgba(195,183,160,.35)}
table.form td{padding:6px 6px;border-bottom:1px solid rgba(195,183,160,.08);vertical-align:top}
table.form .r{text-align:right;white-space:nowrap}
table.form .tm{font-weight:bold;white-space:nowrap}
table.form .w{color:var(--muted);font-size:11.2px;line-height:1.4;white-space:normal}
table.odds{width:100%;border-collapse:collapse;font-size:12px}
table.odds th{font-size:9.5px;letter-spacing:.12em;color:var(--muted);text-align:right;padding:5px 6px;border-bottom:1px solid rgba(195,183,160,.35)}
table.odds th:first-child,table.odds td:first-child{text-align:left}
table.odds td{padding:6px 6px;border-bottom:1px solid rgba(195,183,160,.08);text-align:right;white-space:nowrap}
table.odds td.tm{font-weight:bold}
table.odds td.ti{color:var(--gold);font-weight:bold;font-size:13px}
table.odds td.pre{color:var(--muted)}
table.odds tr.fav td{background:rgba(224,168,60,.08)}
table.form tr.grp td{font-size:9.5px;letter-spacing:.2em;color:var(--gold);font-weight:bold;padding-top:10px;border-bottom:none}
.tg{font-size:10.5px;color:var(--muted);white-space:nowrap;letter-spacing:.02em;font-weight:normal}
.aw{background:var(--up);border-radius:6px;padding:11px 13px;border-top:3px solid var(--gold)}
.aw .t{font-size:10.5px;letter-spacing:.18em;color:var(--gold);font-weight:bold}
.aw .who{font-size:17px;font-weight:bold;margin:5px 0 2px}
.aw .num{font-size:11.5px;color:var(--muted);margin-bottom:6px}
.aw p{font-size:12.2px;line-height:1.45}
footer{margin-top:12px;font-size:10px;color:var(--muted);opacity:.85;text-align:center}
"""

BADGE = 'REGULAR SEASON FINAL' if FINAL else f'DRAFT · THROUGH WEEK {W} OF {REG}'


def header(title, sub):
    return (f'<header><div class="k">BIG DAM INVITATIONAL</div><h1>{title}</h1><div class="sub">{sub}</div>'
            f'<div class="draft">{BADGE}</div></header>')


def chip(st_):
    cls = {'IN': 'in', 'ALIVE': 'alive', 'LONG SHOT': 'long', 'OUT': 'out'}[st_]
    return f'<span class="st {cls}">{st_}</span>'


def fill(s, name):
    r = teams[name]
    if FINAL:
        s = s.replace('%WK14%', wk14(name)).replace('%VIA%', f"on {r['via'] or 'record'}")
        s = s.replace('%GAP%', f'{abs(pts_spot_gap(name)):.2f}')
        a, _, b = wk_game(name, REG)  # _ is the opponent
        s = s.replace('%SCORE%', f'{a:.2f} to {b:.2f}').replace('%OPP%', E(_))
    else:
        s = (s.replace('%WK14%', f'<span class="ph">[Week {REG} result]</span>')
              .replace('%VIA%', '<span class="ph">[on points / on record]</span>')
              .replace('%GAP%', '<span class="ph">[margin]</span>'))
    return s


def blurb_html(name):
    b = BLURB[name]
    if isinstance(b, str):
        return f'<p>{render(b, name)}</p>'
    body, lean = b['body'], teams[name]['lean']
    if lean in ('IN', 'OUT'):
        end = fill(b[lean], name)
        txt = body.replace('%END%', end) if '%END%' in body else (body + ' ' + end)
        return f'<p>{render(re.sub(" +", " ", txt).strip(), name)}</p>'
    txt = body.replace('%END%', '')
    alts = ''.join(f'<div><span class="ifk">IF {k}</span>{render(fill(b[k], name), name) or "<span class=ph>(nothing added)</span>"}</div>'
                   for k in ('IN', 'OUT'))
    return f'<p>{render(re.sub(" +", " ", txt).strip(), name)}</p><div class="ifs">{alts}</div>'


def page_board():
    span = f'over the {REG}-week regular season' if FINAL else f'through Week {W}'
    h = [header('2026 SEASON RECAP', 'The preseason board against what happened')]
    h.append(f'<p class="lede">Every team, ranked by points per week {span}. <b>PRE</b> is the spot on the preseason odds board '
             'and how far the team moved from it. <b>PROJ</b> is the board\'s weekly projection; <b>+/-</b> is the gap to what the team actually scored.</p>')
    h.append('<table class="board"><tr><th class="n">#</th><th>TEAM</th><th>LG</th><th class="r">PRE</th><th class="r">PROJ</th>'
             '<th class="r">PTS/WK</th><th class="r">+/-</th><th class="r">W-L</th><th class="r">AP</th><th class="r">PLAYOFFS</th></tr>')
    for i, r in enumerate(order):
        mv = r['pre_rank'] - r['rank']
        mvs = f'+{mv}' if mv > 0 else (f'&minus;{-mv}' if mv < 0 else '0')
        aka = f'<span class="aka">was {E(r["old"])}</span>' if r['old'] else ''
        dlt = round(r['pw'] - r['proj'], 1) + 0.0
        dsign = f'+{dlt:.1f}' if dlt > 0 else (f'&minus;{-dlt:.1f}' if dlt < 0 else '0.0')
        h.append(f'<tr class="{"alt" if i % 2 else ""}"><td class="n">{r["rank"]}</td><td class="tm">{E(r["name"])}{aka}</td>'
                 f'<td class="lgc">L{r["lg"]}</td>'
                 f'<td class="r mut">#{r["pre_rank"]}<span class="mv {"up" if mv > 0 else "dn" if mv < 0 else ""}">{mvs}</span></td>'
                 f'<td class="r mut">{r["proj"]:.1f}</td><td class="r b">{r["pw"]:.1f}</td>'
                 f'<td class="r {"up" if dlt >= 0 else "dn"}">{dsign}</td><td class="r">{r["rec"]}</td>'
                 f'<td class="r mut">{apf(r["ap"])}</td><td class="r">{chip(r["status"])}</td></tr>')
    h.append('</table>')
    h.append('<p class="foot">AP is tournament-wide all-play: how often a team\'s weekly score beat each of the other 23. '
             'Free Josh Jacobs was Tractorcito and My Njigba Allen was BeardedLegend on the preseason board.</p>')
    h.append('<div class="sec">WHAT DECIDED IT</div><div class="grid">')
    for t, p in TRENDS:
        h.append(f'<div class="card"><div class="t">{t}</div><p>{render(p)}</p></div>')
    h.append('</div>')
    return ''.join(h)


def page_league(lg):
    h = [header(f'LEAGUE {lg}', 'Where each team drafted well, and what went wrong')]
    h.append('<p class="lede">How to read the tags: <span class="tg">WR8 &rarr; WR87</span> means the eighth WR taken in that league\'s draft, '
             'now the WR87 in points across both leagues. Where the draft slot is the story, the pick comes first: '
             '<span class="tg">2.08 · WR8 &rarr; WR87</span>. <b>Gold</b>: picks that hit. <em>Blue</em>: picks that missed or got hurt.'
             + ('' if FINAL else f' Teams still playing for a spot show both endings; the right one goes in after Week {REG}.') + '</p>')
    for r in sorted([r for r in order if r['lg'] == lg], key=lambda r: -r['pw']):
        cls = {'IN': 'in', 'ALIVE': 'alive'}.get(r['status'], '')
        pre_ = f'preseason #{r["pre_rank"]} &rarr; #{r["rank"]}'
        h.append(f'<div class="team {cls}"><div class="hd"><span class="nm">{E(r["name"])}</span>{chip(r["status"])}'
                 f'<span class="meta"><b>{r["rec"]}</b> · {r["pw"]:.1f}/wk · {pre_}</span></div>{blurb_html(r["name"])}</div>')
    return ''.join(h)


def field_card(lg):
    lt = [r for r in order if r['lg'] == lg]
    li = []
    if FINAL:
        q = sorted([r for r in lt if r['status'] == 'IN'], key=lambda r: (r['via'] != 'points', -r['pts']))
        for r in q:
            li.append(f'<li><b>{E(r["name"])}</b> {r["rec"]} · {r["pts"]:,.1f} pts <span class="x">in on {r["via"]}</span></li>')
        bp = sorted(lt, key=lambda r: -r['pts'])
        rest = sorted([r for r in lt if r['status'] != 'IN'], key=lambda r: (-(r['w'] + r['t'] / 2), -r['pts']))
        rec_q = [r for r in q if r['via'] == 'record']
        last = min(rec_q, key=lambda r: (r['w'] + r['t'] / 2, r['pts'])) if rec_q else None
        fo = rest[0]
        msgs = {}
        if last:
            dwins = (last['w'] + last['t'] / 2) - (fo['w'] + fo['t'] / 2)
            msgs.setdefault(fo['name'], {})['record'] = (
                f"lost the record tiebreak to {E(last['name'])} by {last['pts'] - fo['pts']:.2f} points" if dwins == 0 else
                f"{nw(dwins) if dwins == int(dwins) else dwins} win{'s' if dwins != 1 else ''} behind {E(last['name'])} for the last record spot")
        third = bp[2]
        if third['status'] != 'IN':
            msgs.setdefault(third['name'], {})['points'] = f"{bp[1]['pts'] - third['pts']:.2f} points short of the second points spot"
        for n, m in msgs.items():
            lab = 'First out' if len(msgs) == 1 else f"First out on {' and '.join(m)}"
            li.append(f'<li class="miss">{lab}: <b>{E(n)}</b> {teams[n]["rec"]}, {" and ".join(m.values())}</li>')
    else:
        ins = [r['name'] for r in lt if r['status'] == 'IN']
        li.append(f'<li><b>In:</b> {", ".join(E(n) for n in ins)}</li>')
        li += [f'<li>{s}</li>' for s in DRAFT_SCENARIOS[lg]]
    return f'<div class="card"><div class="t">League {lg}</div><ul>{"".join(li)}</ul></div>'


def storylines():
    field_ = [r for r in order if (r['status'] == 'IN' if FINAL else r['status'] in ('IN', 'ALIVE'))]
    hottest = max(field_, key=lambda r: r['last4'])['name']
    most_big = max(r['big'] for r in order)
    cards = []

    def card(title, text, needs=()):  # needs: teams that must make it; shown as IF in the draft
        if any(teams[n]['status'] == 'OUT' or (FINAL and teams[n]['status'] != 'IN') for n in needs):
            return
        pend = [n for n in needs if teams[n]['status'] not in ('IN',) and teams[n]['lean'] != 'IN']
        lab = f' <span class="if">· if {" and ".join(pend)} get{"s" if len(pend) == 1 else ""} in</span>' if pend else ''
        cards.append(f'<div class="card"><div class="t">{title}{lab}</div><p>{render(text)}</p></div>')

    last2 = tm['scores'][W - 2:W]
    card("The longest shot made it",
         f"<b>tonymonster</b> went off at {tm['pre_title']}, {ordinal(tm['pre_rank'])} of 24 on the preseason board, and comes in "
         + claim(hottest == 'tonymonster', 'as the hottest team in the field: ', 'at ') + f"{tm['last4']:.1f} a week over the last four"
         + claim(tm['big'] == most_big, f", with a tournament-high {nw(tm['big'])} weeks over 130") + "."
         + (f" It did cool off at the end: {last2[0]:.1f} and {last2[1]:.1f} the last two weeks." if max(last2) < tm['pw'] - 20 else "")
         + " Someone screenshot that board.",
         needs=('tonymonster',))
    card("Gibbs and Burrow, twice",
         "<b>Dilliams44</b> and <b>WPlummer</b> are both built on the same RB1 and QB1"
         + claim(rk('WPlummer', 'J. Gibbs') == 1 and rk('WPlummer', 'J. Burrow') == 1,
                 ", the top-scoring RB and QB in the tournament")
         + f". Gibbs sat out Week {REG} with a low ankle sprain and is expected back for Week 15; Burrow is playing through his ankle. "
         "Both teams need both.",
         needs=('Dilliams44', 'WPlummer'))
    card("The preseason favorite needs a QB",
         f"<b>calebjbauer</b>, the preseason No. 1 at {teams['calebjbauer']['pre_title']}, is in at {teams['calebjbauer']['rec']}, "
         "with Geno Smith as the last healthy-ish QB standing. Every round is a single week. Good luck.",
         needs=('calebjbauer',))
    card("The preseason No. 2 held on",
         f"<b>Stout870</b> led the tournament through Week 9, lost Puka Nacua, Brock Bowers, Tee Higgins, Bhayshul Tuten and "
         "Parker Washington, and still made it.", needs=('Stout870',))
    if FINAL:
        fj = teams['Free Josh Jacobs']
        a_, opp_, b_ = wk_game('Free Josh Jacobs', REG)
        since = max([k + 1 for k in range(REG - 1) if fj['scores'][k] >= a_] or [0])
        if fj['status'] == 'IN' and fj['odds_in'] not in (None, 0, 1) and a_ > b_:
            card("Win and in, and they won",
                 f"<b>Free Josh Jacobs</b> needed to beat {E(opp_)} in Week {REG} and did it with {a_:.2f}"
                 + (f", its best score since Week {since}" if since and since < REG - 3 else "")
                 + f". Josh Jacobs himself chipped in {wkpts('Free Josh Jacobs', 'J. Jacobs', REG):.1f}. The team named after him is in.",
                 needs=('Free Josh Jacobs',))
        lg2 = sorted([r for r in order if r['lg'] == 2], key=lambda r: -r['pts'])
        r2, r3 = lg2[1], lg2[2]
        if r2['status'] == 'IN' and r2['odds_in'] not in (None, 0, 1):
            before = sum(r2['scores'][:REG - 1]) - sum(r3['scores'][:REG - 1])
            wk_best = max([r for r in order if r['lg'] == 2], key=lambda r: r['scores'][REG - 1])['name'] == r2['name']
            if 0 < before < 25:
                card("The points race",
                     f"<b>{E(r2['name'])}</b> led {E(r3['name'])} by {before:.2f} points for League 2's second points spot going into "
                     f"Week {REG} and put up {r2['scores'][REG - 1]:.2f}" + (", the best score in League 2 that week" if wk_best else "")
                     + f". The final margin was {r2['pts'] - r3['pts']:.2f}.", needs=(r2['name'],))
    if FINAL:  # spoilers: already-out teams that knocked a bubble team out in the last week
        for n, r in teams.items():
            a, opp, b = wk_game(n, REG)
            o = teams[opp]
            if r['odds_in'] == 0 and a > b and o['status'] == 'OUT' and opp in rule_field({(opp, REG - 1): a + 0.01}):
                cards.append(f'<div class="card"><div class="t">Spoiler</div><p><b>{E(n)}</b> was already out and beat '
                             f'<b>{E(opp)}</b> {a:.2f} to {b:.2f} in Week {REG}. A win would have put {E(opp)} in.</p></div>')
    return cards


def odds_board():
    o = ODDS['teams']
    rows = sorted(o, key=lambda n: -o[n]['title'])
    fav, long_ = rows[0], rows[-1]
    h = ['<div class="sec">THE ODDS</div>',
         f'<p class="lede"><b>{E(fav)}</b> is the favorite at {o[fav]["title_odds"]}. <b>{E(long_)}</b> is the longest shot at '
         f'{o[long_]["title_odds"]}. PROJ is the average weekly score in the simulation; RANGE is what the team scores in eight of '
         'ten simulated weeks.</p>',
         '<table class="odds"><tr><th>TEAM</th><th>PROJ</th><th>RANGE</th><th>SURVIVE WK 15</th><th>TOP 3</th><th>TITLE</th>'
         '<th>PRESEASON</th></tr>']
    for i, n in enumerate(rows):
        t = o[n]
        h.append(f'<tr class="{"fav" if i == 0 else ""}"><td class="tm">{E(n)}</td><td>{t["proj"]:.1f}</td>'
                 f'<td class="pre">{t["p10"]:.0f}&ndash;{t["p90"]:.0f}</td><td>{t["adv15_odds"]}</td><td>{t["top3_odds"]}</td>'
                 f'<td class="ti">{t["title_odds"]}</td><td class="pre">{teams[n]["pre_title"]}</td></tr>')
    h.append('</table>')
    h.append(f'<p class="foot">How the odds work: {ODDS["n_sims"]:,} simulated playoffs. Each week, every player\'s score is drawn from '
             'his own 2026 games, with recent games counting a little more, and hurt players sit out at rates set from this week\'s '
             'news. A player on two rosters gets the same score for both. Each team plays its best lineup, same as the site, and the '
             'bracket plays out: top five of eight, then top three, then the final. Prices include a sportsbook-style hold. Tested '
             'on Weeks 7 to 14, the same model beat each team\'s own average and caught the actual score inside its range about four '
             'times in five.</p>')
    return ''.join(h)


def page_preview():
    h = [header('PLAYOFF PREVIEW', 'Eight teams, three single-week rounds')]
    h.append('<div class="fmt">'
             '<div><div class="w">WEEK 15</div><div class="x">8 &rarr; 5</div><div class="y">top five scores advance</div></div>'
             '<div><div class="w">WEEK 16</div><div class="x">5 &rarr; 3</div><div class="y">top three scores advance</div></div>'
             '<div><div class="w">WEEK 17</div><div class="x">1 · 2 · 3</div><div class="y">$240 · $100 · $60</div></div></div>')
    hi = st.mean(sorted([t['scores'][k] for t in T])[-1] for k in range(W))
    third = st.mean(sorted([t['scores'][k] for t in T])[-3] for k in range(W))
    h.append(f'<p class="foot" style="margin-bottom:10px">Every round starts from zero. Nothing from the regular season carries in. '
             f'This season the week\'s best score averaged {hi:.0f} and the third-best {third:.0f}.</p>')
    h.append(f'<div class="sec">THE FIELD</div><div class="field">{field_card(1)}{field_card(2)}</div>')
    if ODDS:
        h.append(odds_board())
    h.append('<div class="sec">FORM AND HEALTH</div>')
    h.append('<table class="form"><tr><th>TEAM</th><th class="r">LAST 4</th><th class="r">SEASON</th><th class="r">BEST</th>'
             '<th class="r">130+</th><th>WATCH</th></tr>')

    def row(n):
        r = teams[n]
        if n not in WATCH:
            warn(f'No WATCH note for playoff team {n}.')
        return (f'<tr><td class="tm">{E(n)}</td><td class="r b">{r["last4"]:.1f}</td><td class="r">{r["pw"]:.1f}</td>'
                f'<td class="r">{r["best"]:.1f}</td><td class="r">{r["big"]}</td><td class="w">{WATCH.get(n, "&mdash;")}</td></tr>')
    if FINAL:
        q = sorted([n for n, s in STATUS.items() if s == 'IN'], key=lambda n: -teams[n]['last4'])
        h.append('<tr class="grp"><td colspan="6">THE FIELD, HOTTEST FIRST</td></tr>' + ''.join(row(n) for n in q))
    else:
        locks = sorted([n for n, s in STATUS.items() if s == 'IN'], key=lambda n: -teams[n]['last4'])
        bubble = sorted([n for n, s in STATUS.items() if s == 'ALIVE'], key=lambda n: -teams[n]['last4'])
        h.append('<tr class="grp"><td colspan="6">IN</td></tr>' + ''.join(row(n) for n in locks))
        h.append(f'<tr class="grp"><td colspan="6">PLAYING FOR A SPOT IN WEEK {REG}</td></tr>' + ''.join(row(n) for n in bubble))
    h.append('</table>')
    h.append(f'<p class="foot">LAST 4 is Weeks {W - 3} to {W}. 130+ counts weeks at 130 or more. WATCH notes are as of {NEWS_AS_OF}.</p>')
    h.append('<div class="sec">STORYLINES</div><div class="grid">' + ''.join(storylines()) + '</div>')
    return ''.join(h)


FULLNAME = {'S. Barkley': 'Saquon Barkley', 'J. Jefferson': 'Justin Jefferson', 'C. Lamb': 'CeeDee Lamb', "J. Chase": "Ja'Marr Chase",
            'J. Gibbs': 'Jahmyr Gibbs', 'B. Robinson': 'Bijan Robinson', 'C. McCaffrey': 'Christian McCaffrey', 'J. Taylor': 'Jonathan Taylor'}
if no_exc and FULLNAME.get(min([o for o in rows_by_team[no_exc] if o.get('rd')], key=lambda o: o['pick'])['n']) is None:
    warn(f'No Excuses: add a full name for {no_exc}\'s first-round pick to FULLNAME.')
AWARDS = [
    ("The Gold Participation Trophy", out_best['name'],
     f"{out_best['pw']:.1f} a week, {ordinal(out_best['lg_rank'])} in League {out_best['lg']} in points, {out_best['rec']}",
     "The best team that missed the playoffs. Hang it next to the rings you didn't win."),
    ("Autopilot of the Year", "danodell",
     f"{auto['rec']} with a {apf(auto['ap'])} all-play",
     f"The autodraft finished with a better record than {nw(worse_than_auto)} people who actually showed up to draft."),
    ("The Schedule Owes You Money", unlucky['name'],
     f"{apf(unlucky['ap'])} all-play, about {nw(unlucky['exp_w'])} wins of scoring, {unlucky['rec']}",
     ("You scored like a contender and got the record of a coin flip." if abs(unlucky['w'] / W - 0.5) <= 0.1 else
      "You scored like a contender. The record didn't.")
     + {'IN': " You made the playoffs anyway.", 'OUT': " You also missed the playoffs."}.get(unlucky['status'], '')),
    ("So Close", closest[1],
     f"Lost {closest[2]:.2f} to {closest[4]:.2f} to {closest[3]}, Week {closest[0]}",
     f"You lost by {closest[4] - closest[2]:.2f}. One more catch would have done it."),
    ("Wrong Week, Buddy", hi_loss[1],
     f"{hi_loss[2]:.2f} and a loss to {hi_loss[3]} ({hi_loss[4]:.2f}), Week {hi_loss[0]}",
     f"The highest losing score of the season beat {sum(x[0] < hi_loss[2] for x in all_scores)} of the "
     f"{len(all_scores)} scores posted all year. It just didn't beat that one."),
    ("Put It Away", blowout[3],
     f"{blowout[4]:.2f} to {blowout[2]:.2f} over {blowout[1]}, Week {blowout[0]}",
     f"It was the biggest margin of the season: {blowout[4] - blowout[2]:.1f} points."
     + claim(blowout[4] - blowout[2] > blowout[2], f" The margin alone outscored {blowout[1]}.")),
    ("Peaked Early" if peaked else "Season High", season_hi[2],
     f"{season_hi[0]:.2f} in Week {season_hi[1]}, the season high",
     (f"You averaged {teams[season_hi[2]]['last4']:.1f} a week over the last four weeks"
      + (" and still made the playoffs." if teams[season_hi[2]]['status'] == 'IN' else ".")) if peaked
     else "It was the best single week anyone had."),
    ("The Basement", low_team,
     f"Lowest score of the week {nw(low_n)} times; low of {min(teams[low_team]['scores']):.2f} in Week "
     f"{teams[low_team]['scores'].index(min(teams[low_team]['scores'])) + 1}"
     + (", the season low" if min(teams[low_team]['scores']) == season_lo[0] else ""),
     "Someone had to do it. You volunteered."),
    ("Less Than Nothing", "Tua Tagovailoa",
     f"{tua[0]['pts']:+.1f}".replace("-", "&minus;") + " points, drafted " + " and ".join(f"{pick_lab(o)} by {o['team']}" for o in tua),
     claim(tua[0]['pts'] < 0, "Two people spent a draft pick on a player with negative points. That is hard to do.",
           "Two people spent a draft pick on him.")),
    ("Have You Seen This Man?", "De'Zhaun Stribling",
     f"{strib[0]['pts']:.1f} points, drafted " + " and ".join(f"{pick_lab(o)} by {o['team']}" for o in strib),
     claim(strib[0]['pts'] == 0, "He hurt his deltoid in Week 1 and was never heard from again. If found, please return to tonymonster or nnjrh.",
           "He hurt his deltoid in Week 1.")),
    ("The Hospital Wing", " and ".join(hosp_teams),
     f"{hosp_top} zero weeks each from their first six picks" if len(hosp_teams) > 1 else f"{hosp_top} zero weeks from their first six picks",
     "Nobody lost more games from their first six picks."),
    ("No Excuses", no_exc,
     f"{ordinal(teams[no_exc]['rank'])} of 24 in points; {miss10[no_exc]} missed weeks from its first ten picks, "
     f"{'tied for ' if ne_tied else ''}{ordinal(ne_rank)}-fewest",
     f"The roster stayed healthy. It just wasn't good. Your first-round pick, {FULLNAME.get(ne_r1['n'], ne_r1['n'])}, "
     f"missed {nw(ne_r1['zero_wks'])} games and scored {ne_r1['pts']:.0f} points."),
]


def page_awards():
    h = [header('THE 2026 BDI AWARDS', 'Honoring the achievements nobody asked for')]
    h.append('<div class="grid">')
    for t, who, num, joke in AWARDS:
        h.append(f'<div class="aw"><div class="t">{E(t.upper())}</div><div class="who">{E(who)}</div>'
                 f'<div class="num">{num}</div><p>{joke}</p></div>')
    h.append('</div>')
    return ''.join(h)


doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>BDI 2026 Season Recap</title><style>{CSS}</style></head><body>'
       f'<section class="page" id="p1">{page_board()}<footer>bigdaminvitational.com</footer></section>'
       f'<section class="page" id="p2">{page_league(1)}<footer>bigdaminvitational.com</footer></section>'
       f'<section class="page" id="p3">{page_league(2)}<footer>bigdaminvitational.com</footer></section>'
       f'<section class="page" id="p4">{page_awards()}<footer>bigdaminvitational.com</footer></section>'
       f'<section class="page" id="p5">{page_preview()}<footer>Regular season through Week {W}. Injury notes as of {NEWS_AS_OF}. · bigdaminvitational.com</footer></section>'
       '</body></html>')
assert '[[' not in doc and '%WK14%' not in doc and '%END%' not in doc, 'unrendered token'
open(os.path.join(HERE, 'recap.html'), 'w').write(doc)

if FINAL and NEWS_AS_OF in ('Dec 10',):
    warn('WATCH notes and the calebjbauer/jsjoslin18 QB lines are news from Dec 10: research and update, then bump NEWS_AS_OF.')
if not FINAL:
    warn(f'Draft mode: Week {REG} is not final, so bubble teams show both endings.')

json.dump(dict(
    through_week=W, final=FINAL,
    avg_pts_by_round=rounds, under_60_pts_rounds_1_to_5=under60, qbs_rounds_1_to_6=qb_early,
    status={n: dict(status=r['status'], via=r['via']) for n, r in teams.items()},
    teams={r['name']: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != 'scores'} for r in order},
    refresh_checks=WARN,
), open(os.path.join(HERE, 'recap-numbers.json'), 'w'), indent=1)
print(f'wrote recap.html and recap-numbers.json (through Week {W}, {"final" if FINAL else "draft"})')
print('REFRESH CHECKS:' if WARN else 'REFRESH CHECKS: none')
for m in WARN:
    print('  -', m)
