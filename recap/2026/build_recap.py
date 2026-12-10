"""Build the 2026 Season Recap + Playoff Preview (HTML), then render PNG/PDF.

Run from the repo root:
    python3 recap/2026/build_player_table.py   # refresh player-table.json
    python3 recap/2026/build_recap.py          # writes recap.html + recap-numbers.json
    NODE_PATH=$(npm root -g) node recap/2026/render.js <outdir>

Numbers in the board, the form table and recap-numbers.json are computed here
from data/scores.json and player-table.json. The written blurbs (BLURB, TRENDS,
WATCH) are hand-written from research-notes.md and need a pass after Week 14.
"""
import json, html, statistics as st, os

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open('data/scores.json'))
P = json.load(open(os.path.join(HERE, 'player-table.json')))['rows']
pre = json.load(open(os.path.join(HERE, 'preseason-board.json')))
W = 13
RENAMED = {'Free Josh Jacobs': 'Tractorcito', 'My Njigba Allen': 'BeardedLegend'}

# Bow's two J. Williams share one stored pick (see research-notes data notes)
for o in P:
    if o['team'] == 'BowB4MePeasant777' and o['n'] == 'J. Williams':
        o['pick'], o['rd'] = (23, 2) if o['p'] == 'RB' else (50, 5)

STATUS = {  # after Week 13
    'tonymonster': 'IN', 'calebjbauer': 'IN', 'Dilliams44': 'IN', 'calebterry': 'IN', 'WPlummer': 'IN',
    'Free Josh Jacobs': 'ALIVE', 'ptomp': 'ALIVE', 'BowB4MePeasant777': 'ALIVE', 'Stout870': 'ALIVE',
    'jsjoslin18': 'ALIVE', 'troytan': 'LONG SHOT', 'danodell': 'LONG SHOT', 'mbrashear': 'LONG SHOT',
}

# ---------------------------------------------------------------- team numbers
T = d['teams']
by = {(t['leagueId'], t['rosterId']): t for t in T}
teams = {}
for t in T:
    s = t['scores'][:W]
    w = l = 0
    for k in range(W):
        o = by[(t['leagueId'], t['opp'][k])]['scores'][k]
        w += s[k] > o; l += s[k] < o
    ap = 0
    for k in range(W):
        others = [x['scores'][k] for x in T if x is not t]
        ap += sum(s[k] > z for z in others) + 0.5 * sum(s[k] == z for z in others)
    nm = t['name'].strip()
    p = pre[RENAMED.get(nm, nm)]
    teams[nm] = dict(name=nm, lg=t['leagueIdx'] + 1, w=w, l=l, pw=st.mean(s), pts=sum(s), sd=st.pstdev(s),
                     first9=st.mean(s[:9]), last4=st.mean(s[9:W]), best=max(s), best_wk=s.index(max(s)) + 1,
                     big=sum(x >= 130 for x in s), ap=ap / (23 * W), exp_w=ap / 23,
                     pre_rank=p[0], proj=p[2], old=RENAMED.get(nm), status=STATUS.get(nm, 'OUT'))
order = sorted(teams.values(), key=lambda r: -r['pw'])
for i, r in enumerate(order):
    r['rank'] = i + 1
for lg in (1, 2):
    for i, r in enumerate(sorted([r for r in order if r['lg'] == lg], key=lambda r: -r['pw'])):
        r['lg_rank'] = i + 1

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
uniq = {o['id']: o for o in P}
numbers = dict(
    through_week=W,
    avg_pts_by_round=rounds, under_60_pts_rounds_1_to_5=under60,
    qbs_rounds_1_to_6=qb_early,
    same_first_round_players=len(r1['League 1'] & r1['League 2']),
    top36_avg_pick_gap=round(st.mean(abs(v['League 1'] - v['League 2']) for v in both36), 1),
    weekly_high_avg=round(st.mean(sorted([t['scores'][k] for t in T])[-1] for k in range(W)), 1),
    weekly_3rd_avg=round(st.mean(sorted([t['scores'][k] for t in T])[-3] for k in range(W)), 1),
    teams={r['name']: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in order},
)
json.dump(numbers, open(os.path.join(HERE, 'recap-numbers.json'), 'w'), indent=1)

# ---------------------------------------------------------------- player ranks
# now_rank: season points rank at the position across every rostered player (both leagues)
# draft_rank: order the position came off the board in that league's draft
import re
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


def find(team, short, pos=None):
    c = [o for o in rows_by_team[team] if o['n'] == short and (pos is None or o['p'] == pos)]
    assert len(c) == 1, (team, short, pos, len(c))
    return c[0]


def pick_lab(o):
    r = o['rd']
    return f"{r}.{o['pick'] - (r - 1) * 12:02d}"


def dr(team, short, pos=None):  # drafted rank label, e.g. WR8
    o = find(team, short, pos); return f"{o['p']}{draft_rank[(o['league'], o['id'])]}"


def nr(team, short, pos=None):  # current rank label, e.g. WR87
    o = find(team, short, pos); return f"{o['p']}{now_rank[o['id']]}"


TOK = re.compile(r'\[\[(!?)([^|\]]+)(?:\|([^\]]+))?\]\]')


def render(text, team=None):
    """[[Name|short]] -> gold name + 'pick · drafted rank -> current rank' tag.
    [[!Name|short]] -> blue (missed or hurt). short may carry ':POS' and '@team'.
    [[Name]] with no short -> name only."""
    def sub(m):
        el = 'em' if m.group(1) == '!' else 'b'
        name, ref = m.group(2), m.group(3)
        if not ref:
            return f'<{el}>{name}</{el}>'
        tm = team
        if '@' in ref:
            ref, tm = ref.split('@')
        pos = None
        if ':' in ref:
            ref, pos = ref.split(':')
        o = find(tm, ref, pos)
        tag = (f"{pick_lab(o)} · {o['p']}{draft_rank[(o['league'], o['id'])]} &rarr; {o['p']}{now_rank[o['id']]}")
        return f'<{el}>{name}</{el}> <span class="tg">{tag}</span>'
    return TOK.sub(sub, text)


# ---------------------------------------------------------------- hand-written text
TRENDS = [
    ("Round 2 was a minefield",
     f"Round 1 averaged {rounds[1]:.0f} points. Round 2 averaged {rounds[2]:.0f}, about what round 5 did ({rounds[5]:.0f}). "
     "Five second-rounders have under 60 points: [[!De'Von Achane]] twice (torn ACL), [[!A.J. Brown]] twice and [[!Jeremiyah Love]]. "
     f"A.J. Brown went 2.08 in both leagues, as the {dr('prettyboypierce870','A. Brown')} and the {dr('Stout265','A. Brown')}. "
     f"He is the {nr('Stout265','A. Brown')}. That is not a typo."),
    ("League 2 went QB early. It didn't pay.",
     "League 2 took eight QBs in the first six rounds; League 1 took four. Six teams used a round 2 to 4 pick on a QB, and "
     "all six are out. The top three scorers in each league all waited until round 6 or later. Consider this the annual "
     "reminder that QB is the deepest position in best ball. Everyone will ignore it again next August."),
    ("The QBs that won came late",
     f"[[Joe Burrow]] went as the {dr('Dilliams44','J. Burrow')} and {dr('WPlummer','J. Burrow')} and is the {nr('WPlummer','J. Burrow')}. "
     f"[[Dak Prescott]] (drafted {dr('tonymonster','D. Prescott')} and {dr('BowB4MePeasant777','D. Prescott')}) is the {nr('tonymonster','D. Prescott')}, "
     f"[[Brock Purdy]] ({dr('troytan','B. Purdy')}, {dr('Jumb0Sm00th','B. Purdy')}) the {nr('troytan','B. Purdy')} and "
     f"[[C.J. Stroud]] ({dr('troytan','C. Stroud')}, {dr('My Njigba Allen','C. Stroud')}) the {nr('troytan','C. Stroud')}. "
     f"[[!Lamar Jackson]] went as the {dr('Jumb0Sm00th','L. Jackson')} in both leagues. He is the {nr('Jumb0Sm00th','L. Jackson')}."),
    ("The steals were in the back half",
     f"[[Chuba Hubbard]] went as the {dr('prettyboypierce870','C. Hubbard')} and {dr('caleb028','C. Hubbard')} and is the {nr('caleb028','C. Hubbard')}. "
     f"[[Matthew Golden]]: {dr('Dilliams44','M. Golden')} and {dr('jsjoslin18','M. Golden')}, now {nr('jsjoslin18','M. Golden')}. "
     f"[[Isaiah Likely]]: {dr('calebjbauer','I. Likely')} and {dr('My Njigba Allen','I. Likely')}, now {nr('calebjbauer','I. Likely')}. "
     f"Rookie [[Emmett Johnson]] went as the {dr('tonymonster','E. Johnson')} and {dr('calebterry','E. Johnson')} to tonymonster and calebterry, "
     "who now lead the tournament in points. Coincidence? Probably. Still."),
    ("Two leagues, one board",
     f"{numbers['same_first_round_players']} of the 12 first-round picks were the same players in both leagues, and the top 36 "
     f"picks landed {numbers['top36_avg_pick_gap']:.1f} spots apart on average. Great minds, etc. So the same disasters hit a team "
     "in each league: Achane went 2.04 in both, A.J. Brown 2.08 in both, Puka Nacua in round 1 in both."),
    ("The schedule picked some winners",
     "danodell, the autodraft, is 7-6 with a .365 all-play: the scores of a five-win team. BowB4MePeasant777 is 7-6 with a "
     ".669 all-play, closer to nine. WPlummer (.555) is 9-4 and in; My Njigba Allen (.552) is 6-7 and out. Nobody said this was fair."),
]

BLURB = {
    # League 1
    'tonymonster': "The preseason board had you 20th of 24 at +4950. The board would like to apologize. [[Bucky Irving|B. Irving]], [[Trey McBride|T. McBride]], [[Dak Prescott|D. Prescott]] and [[Jordan Love|J. Love]] all blew past their draft slots, and rookie [[Emmett Johnson|E. Johnson]] put up 72 points in the three weeks Kenneth Walker was out. [[!De'Zhaun Stribling|D. Stribling]] has zero points all season. Not barely any. Zero. Didn't matter.",
    'calebjbauer': "The preseason No. 1, and it held. [[CeeDee Lamb|C. Lamb]] delivered, [[Rhamondre Stevenson|R. Stevenson]] was a round-6 bargain and [[Isaiah Likely|I. Likely]] was a 10th-round home run. Then there's the QB room. You drafted four, which looked like overkill in August and looks like not nearly enough now: [[!Kyler Murray|K. Murray]] got hurt and lost his job to Kirk Cousins, [[!Tyler Shough|T. Shough]] separated his throwing shoulder in Week 12, and [[!Malik Willis|M. Willis]] is just back at practice from a core injury. [[Geno Smith|G. Smith]], the floor is yours.",
    'Dilliams44': "[[Jahmyr Gibbs|J. Gibbs]] did exactly what a 1.01 is supposed to do, which almost never happens: 325 points, most in the tournament. [[Joe Burrow|J. Burrow]] and [[Matthew Golden|M. Golden]] were the steals. Round 3 and 4 running backs [[!Jeremiyah Love|J. Love]] and [[!David Montgomery|D. Montgomery]] combined for 116 points. Gibbs and Burrow didn't notice.",
    'Free Josh Jacobs': "Formerly Tractorcito. Renaming your team after your seventh-round running back is a bold move: [[!Josh Jacobs|J. Jacobs]] played three games, broke a finger, and came back with 9.2 in Week 13. Meanwhile [[!Terry McLaurin|T. McLaurin]] (patellar tendon), [[!Davante Adams|D. Adams]] (hamstring) and [[!Jayden Reed|J. Reed]] (neck) all went down. Put up the season high (183.5) in Week 2, then 125.5 a week through Week 9 and 95.2 since. Beat ptomp and all is forgiven.",
    'ptomp': "15th on the preseason board and one win from the playoffs. [[Javonte Williams|J. Williams]] is one of the best picks in League 1, and [[George Kittle|G. Kittle]] has been great. [[!Drake Maye|D. Maye]] was the QB4 through Week 9, then broke his fibula in Munich, so it's Bo Nix's world now and we're all just living in it. Beat Free Josh Jacobs and you're in.",
    'BW(B)BS': "Had the WR1 in [[Jaxon Smith-Njigba|J. Smith-Njigba]] and the QB3 in [[Josh Allen|J. Allen]] and still went 6-7. [[!TreVeyon Henderson|T. Henderson]] gave you 31 points in 13 weeks, and [[!Courtland Sutton|C. Sutton]] didn't do much better. The .505 all-play says you got exactly what you deserved, which is somehow worse than bad luck.",
    'prettyboypierce870': "The RB2 and the RB3 on one roster: [[Christian McCaffrey|C. McCaffrey]], and [[Chuba Hubbard|C. Hubbard]]. Meanwhile [[!A.J. Brown|A. Brown]], [[!Lamar Jackson|L. Jackson]] and [[!Michael Pittman Jr.|M. Pittman Jr.]] combined for 115 points. Two great backs can only carry so much. 6-7, out.",
    'troytan': "Drafted three QBs who are all top 10: [[Brock Purdy|B. Purdy]], [[C.J. Stroud|C. Stroud]] and [[Bryce Young|B. Young]]. Best ball counts one a week. The other two mostly watched. [[Christian Watson|C. Watson]] was a fifth-round steal. [[!Brock Bowers|B. Bowers]] and [[!Jaylen Waddle|J. Waddle]] were not what you paid for. Alive only with a win and about 70 points of help.",
    'danodell': "The autodraft is 7-6 and has a better record than 11 human beings. Let that sit. The software took [[Bijan Robinson|B. Robinson]] and [[Drake London|D. London]], found [[Blake Corum|B. Corum]], and then got lucky: a .365 all-play is about five wins of scoring. [[!Jalen Hurts|J. Hurts]] was lost to blood clots in October. 20th of 24 in points and still alive. Technically.",
    'Gonedge': "Four QBs drafted: [[!Jaxson Dart|J. Dart]] (knee, done in Week 2), [[!Justin Herbert|J. Herbert]] (a concussion, on a 1-9 team), Marcus Mariota, and Tua Tagovailoa, who has negative 0.6 points. Negative. [[James Cook|J. Cook III]], [[Tetairoa McMillan|T. McMillan]] and [[Tony Pollard|T. Pollard]] all hit, and [[!De'Von Achane|D. Achane]] tore his ACL in Week 3. 4-9.",
    'tteague': "[[!Puka Nacua|P. Nacua]] missed Weeks 2 and 3, was still the WR4 by Week 9, then hurt his knee on the last play of that game. [[!Colston Loveland|C. Loveland]] and [[!Omarion Hampton|O. Hampton]] never got going. 3-10, 14 points a week under projection, and owner of the lowest winning score of the season: 73.84 over troytan in Week 11. A win's a win.",
    'Aray': "The board had you 22nd. We knew it might be rough, but holy shit, you exceeded expectations: last in points, 2-11, and the lowest score of the week five times. [[!Saquon Barkley|S. Barkley]] fought a stinger, a hamstring and his back, and [[!Jadarian Price|J. Price]] and [[!Alec Pierce|A. Pierce]] combined for 51 points. [[Harold Fannin|H. Fannin Jr.]] was the one thing that went right. Then you dropped 127.8 on ptomp in Week 13 to wreck their week. Respect.",
    # League 2
    'calebterry': "Boring in the best way: the steadiest team in the tournament, 10-3, first in League 2. Waited until round 9 for a QB, then found [[Jordan Love|J. Love]]. [[Tony Pollard|T. Pollard]], [[Blake Corum|B. Corum]], [[Travis Kelce|T. Kelce]] and [[Emmett Johnson|E. Johnson]] all outran their draft slots. Nothing to roast here. Annoying.",
    'BowB4MePeasant777': "Scored like a nine-win team (.669 all-play) and went 7-6, the unluckiest record in the tournament. The schedule owes you an apology. [[Bijan Robinson|B. Robinson]], [[Javonte Williams|J. Williams:RB]] and [[Dak Prescott|D. Prescott]] have 630 counted points between them. [[!Jayden Reed|J. Reed]] and [[!Jaxson Dart|J. Dart]] were done by Week 2. Best last month in League 2, and a 4.5-point lead on Stout870 for the points spot.",
    'Stout870': "Best team in the tournament through Week 9 at 132 a week. Then the training room took over: [[!Puka Nacua|P. Nacua]] (missed Weeks 2 and 3, done after Week 9), [[!Brock Bowers|B. Bowers]] (ankle), and for the last two weeks [[!Tee Higgins|T. Higgins]], [[!Bhayshul Tuten|B. Tuten]] and [[!Parker Washington|P. Washington]]. Also lost a Week 3 game by 0.36 points. Trails Bow by 4.5 for the points spot. This is fine. Everything is fine.",
    'My Njigba Allen': "21st on the preseason board, 4th in League 2 in points. [[Jaxon Smith-Njigba|J. Smith-Njigba]] and [[Josh Allen|J. Allen]] did their jobs, and [[Isaiah Likely|I. Likely]] and [[C.J. Stroud|C. Stroud]] were late-round gems. And you're out at 6-7. WPlummer has the same all-play (.555 to your .552) and is 9-4. Your Gold Participation Trophy is on the awards page.",
    'WPlummer': "Took the RB1 and the QB1 with your first and fifth picks, then let them cook: [[Jahmyr Gibbs|J. Gibbs]] and [[Joe Burrow|J. Burrow]] have 597 counted points. The .555 all-play says about seven wins. The record says nine. Nobody's giving them back. Clinched with a 15-point Monday night comeback.",
    'jsjoslin18': "Opened RB, RB, RB: [[!Omarion Hampton|O. Hampton]], [[Kenneth Walker|K. Walker III]] and [[!Travis Etienne|T. Etienne Jr.]]. One of three worked, and he missed three weeks with a groin. [[Matthew Golden|M. Golden]] bailed you out. QB room: Shough (shoulder), Willis (core) and Brissett, who keeps the job until Lamar comes back. Beat Jumb0Sm00th and none of that matters yet.",
    'Jumb0Sm00th': "[[Christian McCaffrey|C. McCaffrey]], [[Christian Watson|C. Watson]] and [[Brock Purdy|B. Purdy]] were great. Then there's [[!Lamar Jackson|L. Jackson]]. The tag says it all. Your 141.16 in Week 1 is the highest losing score of the season, and that kind of tells the story. Spoiler role against jsjoslin18 in Week 14.",
    'mbrashear': "[[CeeDee Lamb|C. Lamb]], [[George Pickens|G. Pickens]], [[Harold Fannin|H. Fannin Jr.]] and [[Jared Goff|J. Goff]] all hit. [[!De'Von Achane|D. Achane]] and [[!Colston Loveland|C. Loveland]] have 95 points combined. Needs a win over calebterry and a small miracle.",
    'Stout265': "The preseason board had you dead last at +10250. We figured it'd be ass. It was not ass! 17th of 24, ahead of seven teams. Somebody check on the board. [[Jonathan Taylor|J. Taylor]], [[Trey McBride|T. McBride]] and rookie [[Jonah Coleman|J. Coleman]] held up. [[!A.J. Brown|A. Brown]] and [[!Terry McLaurin|T. McLaurin]] combined for 57 points, and [[!Drake Maye|D. Maye]] broke his fibula.",
    'Justintime85': "4th on the preseason board, 18th in points: the biggest fall in the tournament. [[James Cook|J. Cook III]] and [[Bucky Irving|B. Irving]] were great. Then [[!Jalen Hurts|J. Hurts]] counted for exactly zero weeks before blood clots ended his season, [[!Michael Pittman Jr.|M. Pittman Jr.]] scored 18 points, and [[!Kyler Murray|K. Murray]] got hurt twice. [[Bryce Young|B. Young]] saved the QB spot, which is a sentence nobody expected to write.",
    'caleb028': "Landed one of the steals of League 2 with [[Chuba Hubbard|C. Hubbard]], then gave it right back with [[!Justin Herbert|J. Herbert]] and [[!Saquon Barkley|S. Barkley]]. [[Matthew Stafford|M. Stafford]] counted 11 times. 23rd on the preseason board, 19th in points. A moral victory, if you squint.",
    'nnjrh': "[[Ja'Marr Chase|J. Chase]], [[Chris Olave|C. Olave]] and [[D'Andre Swift|D. Swift]] showed up. Then came [[!Jeremiyah Love]], [[!David Montgomery]], [[!Alec Pierce]], [[!De'Zhaun Stribling]] and [[!Jalen McMillan]]: five picks in the first 16 rounds, 125 points combined, and two of them have zero. 12th on the preseason board, 23rd in points, and the second-lowest all-play in the tournament (.197).",
}

WATCH = {
    'tonymonster': "Tee Higgins (hamstring) missed Weeks 12 and 13. Emmett Johnson had 4.5 in Week 13, Walker's first game back.",
    'calebjbauer': "QB room is thin: Tyler Shough separated his throwing shoulder in Week 12 (about six weeks), Kirk Cousins has replaced Kyler Murray, and Malik Willis is just back at practice. Geno Smith (18.03) is the other option.",
    'Dilliams44': "Joe Burrow played through an ankle injury in Week 13 and had his low of the year (10.2). Gibbs has 92.5 points the last three weeks.",
    'calebterry': "Steadiest team in the tournament. Emmett Johnson had 4.5 in Week 13, Walker's first game back.",
    'WPlummer': "Same Gibbs and Burrow core as Dilliams44. Burrow's ankle is the one to watch.",
    'BowB4MePeasant777': "Best last-four average in League 2, and a 175.4 in Week 12.",
    'Stout870': "Higgins, Tuten and Washington all missed Weeks 12 and 13; Bowers hasn't played since Week 10.",
    'Free Josh Jacobs': "Kenneth Walker (17.5) and Josh Jacobs (9.2) both played in Week 13. Davante Adams hasn't played since Week 6.",
    'ptomp': "Drake Maye is out (fibula). Bo Nix is the QB.",
    'jsjoslin18': "Kenneth Walker is back (17.5 in Week 13). QBs Tyler Shough (shoulder) and Malik Willis (core) are hurt, and Jacoby Brissett starts only until Lamar Jackson returns.",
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
.card p{font-size:12.2px;line-height:1.5}
.card p b{color:var(--gold);font-weight:bold}
.card p em,.team p em{color:var(--blue-l);font-style:normal;font-weight:bold}
.lede em{color:var(--blue-l);font-style:normal;font-weight:bold}
.team{background:var(--up);border-radius:6px;padding:10px 13px;margin-bottom:8px;border-left:3px solid transparent}
.team.in{border-left-color:var(--gold)}
.team.alive{border-left-color:rgba(224,168,60,.45)}
.team .hd{display:flex;align-items:center;gap:10px;margin-bottom:5px}
.team .nm{font-size:15px;font-weight:bold}
.team .meta{margin-left:auto;font-size:11px;color:var(--muted);letter-spacing:.03em}
.team .meta b{color:var(--concrete)}
.team p{font-size:12.2px;line-height:1.5}
.team p b{color:var(--gold);font-weight:bold}
.fmt{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:6px}
.fmt div{background:var(--well);border-radius:5px;padding:9px 11px;text-align:center}
.fmt .w{font-size:10px;letter-spacing:.2em;color:var(--gold);font-weight:bold}
.fmt .x{font-size:20px;font-weight:bold;margin:3px 0 2px}
.fmt .y{font-size:11px;color:var(--muted)}
.field{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.field .card ul{list-style:none;font-size:12.2px;line-height:1.5}
.field .card li{padding-left:12px;position:relative;margin-top:3px}
.field .card li:before{content:"";position:absolute;left:0;top:7px;width:5px;height:5px;background:var(--gold)}
.field .card li b{color:var(--gold)}
table.form{width:100%;border-collapse:collapse;font-size:11.8px}
table.form th{font-size:9.5px;letter-spacing:.12em;color:var(--muted);text-align:left;padding:5px 6px;border-bottom:1px solid rgba(195,183,160,.35)}
table.form td{padding:6px 6px;border-bottom:1px solid rgba(195,183,160,.08);vertical-align:top}
table.form .r{text-align:right;white-space:nowrap}
table.form .tm{font-weight:bold;white-space:nowrap}
table.form .w{color:var(--muted);font-size:11.2px;line-height:1.4;white-space:normal}
table.form tr.grp td{font-size:9.5px;letter-spacing:.2em;color:var(--gold);font-weight:bold;padding-top:10px;border-bottom:none}
.tg{font-size:10.5px;color:var(--muted);white-space:nowrap;letter-spacing:.02em;font-weight:normal}
.aw{background:var(--up);border-radius:6px;padding:11px 13px;border-top:3px solid var(--gold)}
.aw .t{font-size:10.5px;letter-spacing:.18em;color:var(--gold);font-weight:bold}
.aw .who{font-size:17px;font-weight:bold;margin:5px 0 2px}
.aw .num{font-size:11.5px;color:var(--muted);margin-bottom:6px}
.aw p{font-size:12.2px;line-height:1.45}
footer{margin-top:12px;font-size:10px;color:var(--muted);opacity:.85;text-align:center}
"""


def header(title, sub):
    return (f'<header><div class="k">BIG DAM INVITATIONAL</div><h1>{title}</h1><div class="sub">{sub}</div>'
            f'<div class="draft">THROUGH WEEK {W}</div></header>')


def chip(st_):
    cls = {'IN': 'in', 'ALIVE': 'alive', 'LONG SHOT': 'long', 'OUT': 'out'}[st_]
    return f'<span class="st {cls}">{st_}</span>'


def page_board():
    h = [header('2026 SEASON RECAP', 'The preseason board against what happened')]
    h.append('<p class="lede">Every team, ranked by points per week through Week 13. <b>PRE</b> is the spot on the preseason odds board '
             'and how far the team moved from it. <b>PROJ</b> is the board\'s weekly projection; <b>+/-</b> is the gap to what the team actually scored.</p>')
    h.append('<table class="board"><tr><th class="n">#</th><th>TEAM</th><th>LG</th><th class="r">PRE</th><th class="r">PROJ</th>'
             '<th class="r">PTS/WK</th><th class="r">+/-</th><th class="r">W-L</th><th class="r">AP</th><th class="r">STATUS</th></tr>')
    for i, r in enumerate(order):
        dlt = r['pw'] - r['proj']
        mv = r['pre_rank'] - r['rank']
        mvs = f'+{mv}' if mv > 0 else (f'&minus;{-mv}' if mv < 0 else '0')
        aka = f'<span class="aka">was {E(r["old"])}</span>' if r['old'] else ''
        ap_s = f'{r["ap"]:.3f}'.lstrip('0')
        dlt = round(dlt, 1) + 0.0
        dsign = f'+{dlt:.1f}' if dlt > 0 else (f'&minus;{-dlt:.1f}' if dlt < 0 else '0.0')
        h.append(f'<tr class="{"alt" if i % 2 else ""}"><td class="n">{r["rank"]}</td><td class="tm">{E(r["name"])}{aka}</td>'
                 f'<td class="lgc">L{r["lg"]}</td>'
                 f'<td class="r mut">#{r["pre_rank"]}<span class="mv {"up" if mv > 0 else "dn" if mv < 0 else ""}">{mvs}</span></td>'
                 f'<td class="r mut">{r["proj"]:.1f}</td><td class="r b">{r["pw"]:.1f}</td>'
                 f'<td class="r {"up" if dlt >= 0 else "dn"}">{dsign}</td><td class="r">{r["w"]}-{r["l"]}</td>'
                 f'<td class="r mut">{ap_s}</td><td class="r">{chip(r["status"])}</td></tr>')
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
    h.append('<p class="lede">How to read the tags: <span class="tg">1.08 · WR5 &rarr; WR55</span> means picked 1.08 as the fifth WR off the board in that league, and now the WR55 in points across both leagues. <b>Gold</b>: picks that hit. <em>Blue</em>: picks that missed or got hurt.</p>')
    for r in sorted([r for r in order if r['lg'] == lg], key=lambda r: -r['pw']):
        cls = {'IN': 'in', 'ALIVE': 'alive'}.get(r['status'], '')
        pre_ = f'preseason #{r["pre_rank"]} &rarr; #{r["rank"]}'
        h.append(f'<div class="team {cls}"><div class="hd"><span class="nm">{E(r["name"])}</span>{chip(r["status"])}'
                 f'<span class="meta"><b>{r["w"]}-{r["l"]}</b> · {r["pw"]:.1f}/wk · {pre_}</span></div>'
                 f'<p>{render(BLURB[r["name"]], r["name"])}</p></div>')
    return ''.join(h)


def page_preview():
    h = [header('PLAYOFF PREVIEW', 'Eight teams, three single-week rounds')]
    h.append('<div class="fmt">'
             '<div><div class="w">WEEK 15</div><div class="x">8 &rarr; 5</div><div class="y">top five scores advance</div></div>'
             '<div><div class="w">WEEK 16</div><div class="x">5 &rarr; 3</div><div class="y">top three scores advance</div></div>'
             '<div><div class="w">WEEK 17</div><div class="x">1 · 2 · 3</div><div class="y">$240 · $100 · $60</div></div></div>')
    h.append(f'<p class="foot" style="margin-bottom:10px">Every round starts from zero. Nothing from the regular season carries in. '
             f'This season the week\'s best score averaged {numbers["weekly_high_avg"]:.0f} and the third-best {numbers["weekly_3rd_avg"]:.0f}.</p>')
    h.append('<div class="sec">THE FIELD</div><div class="field">'
             '<div class="card"><div class="t">League 1</div><ul>'
             '<li><b>In:</b> tonymonster, calebjbauer, Dilliams44</li>'
             '<li><b>Free Josh Jacobs vs ptomp:</b> win and in.</li>'
             '<li>troytan needs a win over Aray and to pass the winner on season points (about 70 behind).</li></ul></div>'
             '<div class="card"><div class="t">League 2</div><ul>'
             '<li><b>In:</b> calebterry, WPlummer</li>'
             '<li><b>BowB4MePeasant777 vs Stout870</b> for the 2nd points spot: Bow leads by 4.5.</li>'
             '<li><b>jsjoslin18</b> is in with a win over Jumb0Sm00th. If it loses, the points-race loser can take the spot with a win.</li>'
             '<li>mbrashear needs a win over calebterry and help.</li></ul></div></div>')
    h.append('<div class="sec">FORM AND HEALTH</div>')
    h.append('<table class="form"><tr><th>TEAM</th><th class="r">LAST 4</th><th class="r">SEASON</th><th class="r">BEST</th>'
             '<th class="r">130+</th><th>WATCH</th></tr>')

    def row(n):
        r = teams[n]
        return (f'<tr><td class="tm">{E(n)}</td><td class="r b">{r["last4"]:.1f}</td><td class="r">{r["pw"]:.1f}</td>'
                f'<td class="r">{r["best"]:.1f}</td><td class="r">{r["big"]}</td><td class="w">{WATCH[n]}</td></tr>')
    locks = sorted([n for n, s in STATUS.items() if s == 'IN'], key=lambda n: -teams[n]['last4'])
    bubble = sorted([n for n, s in STATUS.items() if s == 'ALIVE'], key=lambda n: -teams[n]['last4'])
    h.append('<tr class="grp"><td colspan="6">IN</td></tr>' + ''.join(row(n) for n in locks))
    h.append('<tr class="grp"><td colspan="6">PLAYING FOR A SPOT IN WEEK 14</td></tr>' + ''.join(row(n) for n in bubble))
    h.append('</table>')
    h.append('<p class="foot">LAST 4 is Weeks 10 to 13. 130+ counts weeks at 130 or more; tonymonster\'s six are the most in the tournament.</p>')
    h.append('<div class="sec">STORYLINES</div><div class="grid">'
             '<div class="card"><div class="t">The longest shot made it</div><p><b>tonymonster</b> went off at +4950, 20th of 24 on the preseason board, and '
             'enters as the hottest team in the field: 133.6 a week over the last four. Someone screenshot that board.</p></div>'
             '<div class="card"><div class="t">Gibbs and Burrow, twice</div><p><b>Dilliams44</b> and <b>WPlummer</b> are both built on the same '
             'RB1 and QB1. That is the top-scoring RB and QB in the tournament, so Burrow\'s ankle matters twice.</p></div>'
             '<div class="card"><div class="t">The favorite needs a QB</div><p><b>calebjbauer</b>, the preseason No. 1 at +625, '
             'is 10-3 and locked in, with Geno Smith as the last healthy-ish QB standing. Every round is a single week. Good luck.</p></div>'
             '<div class="card"><div class="t">The preseason No. 2 is hanging on</div><p><b>Stout870</b> led the tournament through Week 9. It now '
             'trails BowB4MePeasant777 by 4.5 for the points spot, with Higgins, Tuten and Washington hurt.</p></div></div>')
    return ''.join(h)




# ---------------------------------------------------------------- awards (computed, with hand-written jokes)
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
from collections import Counter
lows = Counter(min(T, key=lambda t: t['scores'][k])['name'].strip() for k in range(W))
low_team, low_n = lows.most_common(1)[0]
out_best = max([r for r in order if r['status'] == 'OUT'], key=lambda r: r['pw'])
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

def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


AWARDS = [
    ("The Gold Participation Trophy", out_best['name'],
     f"{out_best['pw']:.1f} a week, {ordinal(out_best['lg_rank'])} in League {out_best['lg']} in points, {out_best['w']}-{out_best['l']}",
     "Best team not playing in the playoffs. Hang it next to the rings you didn't win."),
    ("Autopilot of the Year", "danodell",
     f"{auto['w']}-{auto['l']} with a {auto['ap']:.3f}".replace('0.', '.') + " all-play",
     f"The autodraft has a better record than {worse_than_auto} people who actually showed up to draft. Think about that."),
    ("The Schedule Owes You Money", unlucky['name'],
     f"{unlucky['ap']:.3f}".replace('0.', '.') + f" all-play, about {unlucky['exp_w']:.0f} wins of scoring, {unlucky['w']}-{unlucky['l']}",
     "Scored like a contender, got the record of a coin flip. The schedule had other plans. Still alive, at least."),
    ("So Close", closest[1],
     f"Lost {closest[2]:.2f} to {closest[4]:.2f} to {closest[3]}, Week {closest[0]}",
     f"Lost by {closest[4] - closest[2]:.2f}. One more catch would have done it. One. Now trailing by 4.5 for a playoff spot. Cool cool cool."),
    ("Wrong Week, Buddy", hi_loss[1],
     f"{hi_loss[2]:.2f} and a loss to {hi_loss[3]} ({hi_loss[4]:.2f}), Week {hi_loss[0]}",
     f"The highest losing score of the season, better than {sum(x[0] < hi_loss[2] for x in all_scores)} of the {len(all_scores)} scores posted all year. Just not that one."),
    ("Ugly Win of the Year", lo_win[3],
     f"Won {lo_win[4]:.2f} to {lo_win[2]:.2f} over {lo_win[1]}, Week {lo_win[0]}",
     "The lowest winning score of the season. Nobody remembers how. Nobody wants to."),
    ("Put It Away", blowout[3],
     f"{blowout[4]:.2f} to {blowout[2]:.2f} over {blowout[1]}, Week {blowout[0]}",
     f"Biggest margin of the season: {blowout[4] - blowout[2]:.1f} points. The margin alone outscored {blowout[1]}."),
    ("Peaked Early", season_hi[2],
     f"{season_hi[0]:.2f} in Week {season_hi[1]}, the season high",
     f"Then {teams[season_hi[2]]['last4']:.1f} a week over the last four. The Week 2 tape still slaps, though."),
    ("The Basement", low_team,
     f"Lowest score of the week {low_n} times; season low {season_lo[0]:.2f} in Week {season_lo[1]}",
     "Someone had to do it. You volunteered."),
    ("Less Than Nothing", "Tua Tagovailoa",
     f"{tua[0]['pts']:+.1f}".replace("-", "&minus;") + " points, drafted " + " and ".join(f"{pick_lab(o)} by {o['team']}" for o in tua),
     "Two people spent a draft pick on a player with negative points. That is hard to do. Tip of the cap."),
    ("Have You Seen This Man?", "De'Zhaun Stribling",
     f"{strib[0]['pts']:.1f} points, drafted " + " and ".join(f"{pick_lab(o)} by {o['team']}" for o in strib),
     "Hurt his deltoid in Week 1 and has not been heard from since. If found, please return to tonymonster or nnjrh."),
    ("The Hospital Wing", " and ".join(hosp_teams),
     f"{hosp_top} zero weeks each from their first six picks",
     "Most missed weeks from early picks. The training staff has a reserved parking spot."),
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
       f'<section class="page" id="p5">{page_preview()}<footer>Through Monday night of Week 13. Injury notes as of Dec 10. · bigdaminvitational.com</footer></section>'
       '</body></html>')
open(os.path.join(HERE, 'recap.html'), 'w').write(doc)
print('wrote recap.html and recap-numbers.json')
