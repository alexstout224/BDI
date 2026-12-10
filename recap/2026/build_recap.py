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

# ---------------------------------------------------------------- hand-written text
TRENDS = [
    ("Round 2 was a minefield",
     f"Round 1 averaged {rounds[1]:.0f} points. Round 2 averaged {rounds[2]:.0f}, about the same as round 5 ({rounds[5]:.0f}), "
     "and five of its 24 picks have under 60 points: <b>De'Von Achane</b> twice (torn ACL, Week 3), <b>A.J. Brown</b> twice "
     "(high ankle sprain in Week 1, then knee and hamstring) and <b>Jeremiyah Love</b> (three separate ankle injuries as a rookie)."),
    ("League 2 went QB early. It didn't pay.",
     "League 2 took eight QBs in the first six rounds; League 1 took four. Six teams used a round 2 to 4 pick on a QB, and "
     "all six are out of the playoffs. The top three scoring teams in each league all waited until round 6 or later."),
    ("The QBs that won came late",
     "<b>Joe Burrow</b> (QB1) went 5.01 and 6.12. <b>Dak Prescott</b> (QB2) went in round 7 in both leagues, "
     "<b>Brock Purdy</b> (QB4) in round 10 in both and <b>C.J. Stroud</b> (QB5) in rounds 14 and 15. Meanwhile "
     "Lamar Jackson (ankle, then a broken thumb), Jalen Hurts (blood clots) and Drake Maye (broken fibula) went down."),
    ("The steals were in the back half",
     "<b>Chuba Hubbard</b> was drafted as the RB35 and RB37 and is the RB3. <b>Matthew Golden</b>: drafted WR50 and WR47, now WR6. "
     "<b>Isaiah Likely</b>: TE12 and TE15, now TE2. Rookie <b>Emmett Johnson</b> went 14.09 and 13.06, to the two teams that lead "
     "the tournament in points, and filled in for Kenneth Walker in Kansas City."),
    ("Two leagues, one board",
     f"{numbers['same_first_round_players']} of the 12 first-round picks were the same players in both leagues, and the top 36 "
     f"picks landed {numbers['top36_avg_pick_gap']:.1f} spots apart on average. So the same injuries hit a team in each league: "
     "Achane went 2.04 in both, A.J. Brown 2.08 in both, Puka Nacua in round 1 in both."),
    ("The schedule picked some winners",
     "danodell, the autodraft, is 7-6 with a .365 all-play: the scores of a five-win team. BowB4MePeasant777 is 7-6 with a "
     ".669 all-play, closer to nine. WPlummer (.555) is 9-4 and in; My Njigba Allen (.552) is 6-7 and out."),
]

BLURB = {
    # League 1
    'tonymonster': "20th on the preseason board, first in the tournament in points. <b>Bucky Irving</b> (5.04) is the RB6, <b>Trey McBride</b> (3.04) the TE1, <b>Dak Prescott</b> (7.04) the QB2 and <b>Jordan Love</b> (12.09) the QB6. Rookie <b>Emmett Johnson</b> (14.09) scored 72 points in Weeks 10 to 12 while Kenneth Walker was out. The misses: Brian Thomas Jr. (6.09, 43 points) and De'Zhaun Stribling (9.04), zero points after a Week 1 deltoid injury.",
    'calebjbauer': "The preseason No. 1, and it held. <b>CeeDee Lamb</b> (1.10) is the WR2, and the value came later: <b>Rhamondre Stevenson</b> (6.03, RB15), <b>Isaiah Likely</b> (10.03, TE2) and <b>Tyler Shough</b> (13.10, QB12). Chase Brown (2.03) is only the RB21 and Jonathon Brooks (8.03) has 10 points, and it didn't matter.",
    'Dilliams44': "<b>Jahmyr Gibbs</b> (1.01) leads the tournament with 325 points. <b>Joe Burrow</b> came at 6.12 as the fourth QB taken and is the QB1, and <b>Matthew Golden</b> (11.01) is the WR6. That covered for Jeremiyah Love (3.01, 48 points) and David Montgomery (4.12, 68).",
    'Free Josh Jacobs': "The new name says it. <b>Josh Jacobs</b> (7.08) opened the year on the Commissioner's Exempt List, came back in Week 7 and broke a finger in Week 9. <b>Terry McLaurin</b> (5.08) tore a patellar tendon, <b>Davante Adams</b> (6.05) ruptured a hamstring and <b>Jayden Reed</b> (8.05) had neck surgery. 125.5 a week through Week 9, 95.2 since.",
    'ptomp': "15th on the preseason board. <b>Javonte Williams</b> (3.03) is the RB5 and <b>George Kittle</b> (7.03) the TE3, with Ja'Marr Chase and Ashton Jeanty steady. <b>Drake Maye</b> (5.03) was the QB4 through Week 9, then broke his fibula in Week 10; Bo Nix (10.10) has the job now.",
    'BW(B)BS': "<b>Jaxon Smith-Njigba</b> (1.07) is the WR1 and <b>Josh Allen</b> (3.07) the QB3. <b>TreVeyon Henderson</b> (5.07) has 31 points after an ankle injury, a high ankle sprain and a hospital stay. A .505 all-play and a 6-7 record that matches it.",
    'prettyboypierce870': "<b>Christian McCaffrey</b> (1.05) is the RB2 and <b>Chuba Hubbard</b> (8.08), drafted as the RB35, is the RB3. It wasn't enough: <b>A.J. Brown</b> (2.08) has 18 points, <b>Lamar Jackson</b> (4.08) 79 and Michael Pittman (9.05) 18.",
    'troytan': "Took three QBs who are now top 10: <b>Brock Purdy</b> (10.02, QB4), <b>C.J. Stroud</b> (14.02, QB5) and <b>Bryce Young</b> (16.02, QB10). Best ball only starts one. <b>Christian Watson</b> (5.11) is the WR4. Brock Bowers (2.02) and Justin Jefferson (1.11) both lost time to injuries.",
    'danodell': "The autodraft: 17th on the preseason board, 9th in League 1 in points, and 7-6 anyway. Its .365 all-play is worth about five wins, the luckiest record in the tournament. <b>Bijan Robinson</b> (1.02) and <b>Drake London</b> (2.11) carried it. Jalen Hurts (7.02) was lost to blood clots in October.",
    'Gonedge': "<b>James Cook</b> (1.09, RB7), <b>Tetairoa McMillan</b> (3.09, WR9) and <b>Tony Pollard</b> (7.09, RB13) all hit. <b>De'Von Achane</b> (2.04) tore his ACL in Week 3 and <b>Jaxson Dart</b> (10.04) was lost for the year in Week 2.",
    'tteague': "<b>Puka Nacua</b> (1.06) missed Weeks 2 and 3 with a hip/groin injury and was still the WR4 through Week 9, then hurt his knee on the last play of that game; his season is over. Colston Loveland (3.06) is the TE18 and Omarion Hampton (2.07) the RB25. 14 points a week under its preseason projection.",
    'Aray': "<b>Saquon Barkley</b> (1.12) fought a stinger, a hamstring and his back and is the RB28. Jadarian Price (4.01) has 41 points and Alec Pierce (7.12) 10. <b>Harold Fannin</b> (6.01) is the TE6. 23 points a week under its projection, the furthest of any team. Got its spoiler win in Week 13: 127.8 against ptomp.",
    # League 2
    'calebterry': "8th on the preseason board, first in League 2 in points, and the steadiest team in the tournament. It waited until round 9 for a QB and found <b>Jordan Love</b> at 12.07 (QB6). <b>Amon-Ra St. Brown</b> (1.06) is the WR5, and Tony Pollard (7.06), Blake Corum (8.07), Travis Kelce (11.06) and Emmett Johnson (13.06) all paid off.",
    'BowB4MePeasant777': "<b>Bijan Robinson</b> (1.02), <b>Javonte Williams</b> (round 2) and <b>Dak Prescott</b> (7.02, QB2) have 630 counted points between them. 130 a week over the last four, the best in League 2. Its .669 all-play is worth almost nine wins; it has seven, the unluckiest record in the tournament. Jayden Reed (8.11) and Jaxson Dart (9.02) were gone by Week 2.",
    'Stout870': "Preseason No. 2, and the best team in the tournament through Week 9 at 132 a week. Then <b>Puka Nacua</b> (1.04), who had already missed Weeks 2 and 3, was lost in Week 9 and <b>Brock Bowers</b> (2.09) hurt his ankle in Week 10. <b>Tee Higgins</b> (hamstring), <b>Bhayshul Tuten</b> (ankle/foot) and <b>Parker Washington</b> (shoulder) all missed Weeks 12 and 13. 96 a week since Week 9.",
    'My Njigba Allen': "21st on the preseason board, 4th in League 2 in points. <b>Jaxon Smith-Njigba</b> (1.07) is the WR1, <b>Josh Allen</b> (2.06) the QB3, <b>Isaiah Likely</b> (12.06) the TE2 and <b>C.J. Stroud</b> (15.07) the QB5. Its .552 all-play matches WPlummer's .555. WPlummer is 9-4 and in; My Njigba Allen is 6-7 and out.",
    'WPlummer': "<b>Jahmyr Gibbs</b> (1.01) and <b>Joe Burrow</b> (5.01): the RB1 and the QB1, 597 counted points between them. Clinched in Week 13 by coming back from 15 down on Monday night against jsjoslin18.",
    'jsjoslin18': "Opened RB, RB, RB: Omarion Hampton (1.12), <b>Kenneth Walker</b> (2.01) and Travis Etienne (3.12). Walker was an Offensive Player of the Year candidate at midseason, missed Weeks 10 to 12 with a groin injury, and came back with 17.5 in Week 13. <b>Matthew Golden</b> (10.01) is the WR6.",
    'Jumb0Sm00th': "<b>Christian McCaffrey</b> (1.08, RB2), <b>Ashton Jeanty</b> (2.05) and <b>Christian Watson</b> (5.08, WR4) delivered, and <b>Brock Purdy</b> (10.05) took over at QB after Lamar Jackson (3.08) got hurt. TreVeyon Henderson (6.05) has 31 points.",
    'mbrashear': "<b>CeeDee Lamb</b> (1.09) and <b>George Pickens</b> (3.09) delivered, and so did <b>Harold Fannin</b> (9.09, TE6) and <b>Jared Goff</b> (10.04, QB8). De'Von Achane (2.04, torn ACL), Colston Loveland (4.04) and Jadarian Price (5.09) did not.",
    'Stout265': "Last on the preseason board, 17th in points. <b>Jonathan Taylor</b> (1.05) and <b>Trey McBride</b> (3.05, TE1) held up, and rookie <b>Jonah Coleman</b> (14.08) took over in Denver and added 116. <b>A.J. Brown</b> (2.08) and <b>Terry McLaurin</b> (5.05) have 57 points combined, and Drake Maye (4.08) broke his fibula in Week 10.",
    'Justintime85': "4th on the preseason board, 18th in points: the biggest drop in the tournament. <b>James Cook</b> (1.10) and <b>Bucky Irving</b> (5.10) are top-seven backs. <b>Jalen Hurts</b> (6.03) never counted before blood clots ended his season, Michael Pittman (9.10) has 18 points and Kyler Murray (11.10) 74. Bryce Young (15.10) saved the QB spot.",
    'caleb028': "<b>Chuba Hubbard</b> (10.02) was drafted as the RB37 and is the RB3. <b>Matthew Stafford</b> (9.11) counted 11 times at QB. <b>Justin Herbert</b> (4.02, QB22) and <b>Saquon Barkley</b> (1.11, RB28) were the problem.",
    'nnjrh': "<b>Ja'Marr Chase</b> (1.03), <b>Chris Olave</b> (3.03) and <b>D'Andre Swift</b> (5.03, RB10) all scored. Jeremiyah Love (2.10), David Montgomery (4.10), Alec Pierce (7.03), De'Zhaun Stribling (8.10) and Jalen McMillan (16.10) have 125 points combined. 12th on the preseason board, 23rd in points.",
}

# Picks that missed or got hurt are shown in blue instead of gold.
MISSES = {
    'tonymonster': ["Brian Thomas Jr.", "De'Zhaun Stribling"],
    'calebjbauer': ["Chase Brown", "Jonathon Brooks"],
    'Dilliams44': ["Jeremiyah Love", "David Montgomery"],
    'Free Josh Jacobs': ["Josh Jacobs", "Terry McLaurin", "Davante Adams", "Jayden Reed"],
    'ptomp': ["Drake Maye"],
    'BW(B)BS': ["TreVeyon Henderson"],
    'prettyboypierce870': ["A.J. Brown", "Lamar Jackson", "Michael Pittman"],
    'troytan': ["Brock Bowers", "Justin Jefferson"],
    'danodell': ["Jalen Hurts"],
    'Gonedge': ["De'Von Achane", "Jaxson Dart"],
    'tteague': ["Puka Nacua", "Colston Loveland", "Omarion Hampton"],
    'Aray': ["Saquon Barkley", "Jadarian Price", "Alec Pierce"],
    'BowB4MePeasant777': ["Jayden Reed", "Jaxson Dart"],
    'Stout870': ["Puka Nacua", "Brock Bowers", "Tee Higgins", "Bhayshul Tuten", "Parker Washington"],
    'Jumb0Sm00th': ["Lamar Jackson", "TreVeyon Henderson"],
    'mbrashear': ["De'Von Achane", "Colston Loveland", "Jadarian Price"],
    'Stout265': ["A.J. Brown", "Terry McLaurin", "Drake Maye"],
    'Justintime85': ["Jalen Hurts", "Michael Pittman", "Kyler Murray"],
    'caleb028': ["Justin Herbert", "Saquon Barkley"],
    'nnjrh': ["Jeremiyah Love", "David Montgomery", "Alec Pierce", "De'Zhaun Stribling", "Jalen McMillan"],
    '_trend0': ["De'Von Achane", "A.J. Brown", "Jeremiyah Love"],
    '_trend2': ["Lamar Jackson", "Jalen Hurts", "Drake Maye"],
}


def mark(key, text):
    for n in MISSES.get(key, []):
        if f'<b>{n}</b>' in text:
            text = text.replace(f'<b>{n}</b>', f'<em>{n}</em>', 1)
        else:
            assert n in text, (key, n)
            text = text.replace(n, f'<em>{n}</em>', 1)
    return text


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
    for i, (t, p) in enumerate(TRENDS):
        h.append(f'<div class="card"><div class="t">{t}</div><p>{mark("_trend" + str(i), p)}</p></div>')
    h.append('</div>')
    return ''.join(h)


def page_league(lg):
    h = [header(f'LEAGUE {lg}', 'Where each team drafted well, and what went wrong')]
    h.append('<p class="lede">Picks shown as round.pick. Positional ranks are season points across both leagues. <b>Gold</b>: picks that hit. <em>Blue</em>: picks that missed or got hurt.</p>')
    for r in sorted([r for r in order if r['lg'] == lg], key=lambda r: -r['pw']):
        cls = {'IN': 'in', 'ALIVE': 'alive'}.get(r['status'], '')
        pre_ = f'preseason #{r["pre_rank"]} &rarr; #{r["rank"]}'
        h.append(f'<div class="team {cls}"><div class="hd"><span class="nm">{E(r["name"])}</span>{chip(r["status"])}'
                 f'<span class="meta"><b>{r["w"]}-{r["l"]}</b> · {r["pw"]:.1f}/wk · {pre_}</span></div>'
                 f'<p>{mark(r["name"], BLURB[r["name"]])}</p></div>')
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
             '<div class="card"><div class="t">The longest shot made it</div><p><b>tonymonster</b> was 20th of 24 on the preseason board and '
             'enters as the hottest team in the field: 133.6 a week over the last four.</p></div>'
             '<div class="card"><div class="t">Gibbs and Burrow, twice</div><p><b>Dilliams44</b> and <b>WPlummer</b> are both built on the same '
             'RB1 and QB1. That is the top-scoring RB and QB in the tournament, so Burrow\'s ankle matters twice.</p></div>'
             '<div class="card"><div class="t">The board\'s favorite is in</div><p><b>calebjbauer</b>, the preseason No. 1 at +625, '
             'is 10-3 and locked in. calebterry, 8th on the board, is the steadiest team in the tournament.</p></div>'
             '<div class="card"><div class="t">The preseason No. 2 is hanging on</div><p><b>Stout870</b> led the tournament through Week 9. It now '
             'trails BowB4MePeasant777 by 4.5 for the points spot, with Higgins, Tuten and Washington hurt.</p></div></div>')
    return ''.join(h)


doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>BDI 2026 Season Recap</title><style>{CSS}</style></head><body>'
       f'<section class="page" id="p1">{page_board()}<footer>bigdaminvitational.com</footer></section>'
       f'<section class="page" id="p2">{page_league(1)}<footer>bigdaminvitational.com</footer></section>'
       f'<section class="page" id="p3">{page_league(2)}<footer>bigdaminvitational.com</footer></section>'
       f'<section class="page" id="p4">{page_preview()}<footer>Through Monday night of Week 13. Injury notes as of Dec 10. · bigdaminvitational.com</footer></section>'
       '</body></html>')
open(os.path.join(HERE, 'recap.html'), 'w').write(doc)
print('wrote recap.html and recap-numbers.json')
