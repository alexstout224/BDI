"""Finals preview page (Week 17), in the same style as the season recap.

    python3 recap/2026/finals_odds.py      # odds and props -> finals-odds.json
    python3 recap/2026/build_finals.py     # -> finals.html
    NODE_PATH=$(npm root -g) node recap/2026/render_finals.js <outdir>   # PNG + PDF

Scores and odds come from the data; the storylines are hand-written around them and assert the facts they
lean on, so a rerun with different numbers fails loudly instead of printing something stale.
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape
d = json.load(open('data/scores.json'))
O = json.load(open(os.path.join(HERE, 'finals-odds.json')))
pre = json.load(open(os.path.join(HERE, 'preseason-board.json')))
wk14 = json.load(open(os.path.join(HERE, 'playoff-odds.json')))['teams']
T = {t['name'].strip(): t for t in d['teams']}
CT, FJ, BW = 'calebterry', 'Free Josh Jacobs', 'BowB4MePeasant777'
FINAL = [CT, FJ, BW]
FIELD8 = [CT, BW, FJ, 'tonymonster', 'Dilliams44', 'calebjbauer', 'WPlummer', 'jsjoslin18']
sc = lambda n, w: T[n]['scores'][w - 1]
w15 = sorted(FIELD8, key=lambda n: -sc(n, 15))
w16 = sorted(w15[:5], key=lambda n: -sc(n, 16))
assert sorted(w16[:3]) == sorted(FINAL), w16
season = sorted(d['teams'], key=lambda t: -sum(t['scores'][:14]))
srank = {t['name'].strip(): i + 1 for i, t in enumerate(season)}
rec = {n: f"{T[n]['race']['w']}-{T[n]['race']['l']}" for n in FINAL}
PRE = {CT: pre[CT][4], BW: pre[BW][4], FJ: pre['Tractorcito'][4]}
o = O['teams']; P = O['props']


def ordinal(k):
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"


def opt(r, zero=()):
    by = {'QB': [], 'RB': [], 'WR': [], 'TE': []}
    for p in r:
        if p['p'] in by:
            by[p['p']].append(0 if p['n'] in zero else p['pts'])
    for k in by:
        by[k].sort(reverse=True); by[k] += [0] * 4
    return by['QB'][0] + sum(by['RB'][:2]) + sum(by['WR'][:3]) + by['TE'][0] + max(by['RB'][2], by['WR'][3], by['TE'][1])


def pts(n, w, name):
    return next(p['pts'] for p in T[n]['rosters'][w - 1] if p['n'] == name)


# ---- facts the storylines lean on
fj_wo = opt(T[FJ]['rosters'][15], {'S. Perine'}); ct_wo = opt(T[CT]['rosters'][15], {'S. Perine'})
perine = pts(FJ, 16, 'S. Perine'); assert perine == pts(CT, 16, 'S. Perine') and perine >= 25
assert fj_wo < sc('tonymonster', 16) < sc(BW, 16) and ct_wo > sc('tonymonster', 16)
h2h = [w + 1 for w in range(14) if T[CT]['opp'][w] == T[BW]['rosterId']]
assert h2h == [9] and sc(CT, 9) > sc(BW, 9)
assert srank[CT] == 1 and srank[BW] == 2
assert w15.index(CT) < 2 and w16.index(CT) < 2 and not (w15.index(BW) < 2 and w16.index(BW) < 2)
assert w15[0] == BW and w15.index(FJ) == 4 and w16.index(BW) == 2
fav = max(FINAL, key=lambda n: o[n]['win'])
two_wk = {n: sc(n, 15) + sc(n, 16) for n in FINAL}
assert max(two_wk, key=two_wk.get) == CT


def fmt_odds(p, hold=0.05):
    import sys; sys.path.insert(0, HERE)
    from playoff_odds import american, fmt
    return fmt(american(p, hold))


CSS = re.search(r'<style>(.*?)</style>', open(os.path.join(HERE, 'recap.html')).read(), re.S).group(1)
CSS += """
table.path{width:100%;border-collapse:collapse;font-size:12px}
table.path th{font-size:9.5px;letter-spacing:.12em;color:var(--muted);text-align:right;padding:5px 6px;border-bottom:1px solid rgba(195,183,160,.35)}
table.path th:first-child,table.path td:first-child{text-align:left}
table.path td{padding:6px 6px;border-bottom:1px solid rgba(195,183,160,.08);text-align:right;white-space:nowrap}
table.path td.tm{font-weight:bold}
table.path .rk{color:var(--muted);font-size:10.5px;margin-left:4px}
table.path td.now{color:var(--gold);font-weight:bold}
.props{display:grid;grid-template-columns:1fr;gap:2px;margin-top:10px}
.props div{display:flex;justify-content:space-between;gap:10px;font-size:11.8px;border-bottom:1px dotted rgba(195,183,160,.25);padding:4px 0}
.props span:last-child{color:var(--gold);font-weight:bold;white-space:nowrap}
table.when{width:100%;border-collapse:collapse;font-size:11.5px;table-layout:fixed}
table.when th{font-size:9.5px;letter-spacing:.12em;color:var(--muted);text-align:left;padding:5px 6px;border-bottom:1px solid rgba(195,183,160,.35)}
table.when td{padding:6px 6px;border-bottom:1px solid rgba(195,183,160,.08);vertical-align:top;line-height:1.4}
table.when td.slot{font-weight:bold;white-space:nowrap}
table.when td.slot span{display:block;font-weight:normal;color:var(--muted);font-size:10.5px}
table.when td.nobody{color:rgba(195,183,160,.45)}
table.when td .two{color:var(--blue-l);font-weight:bold}
table.when td .p{white-space:nowrap}
"""


def header():
    return ('<header><div class="k">BIG DAM INVITATIONAL</div><h1>THE FINAL</h1>'
            '<div class="sub">Week 17 · three teams, one week, everybody starts at zero</div>'
            f'<div class="draft">ODDS AND INJURY NOTES AS OF {O["news_as_of"].upper()}</div></header>')


def path_table():
    rows = []
    for n in sorted(FINAL, key=lambda n: -o[n]['win']):
        lg = f"L{T[n]['leagueIdx'] + 1}"
        rows.append(
            f'<tr class="{"fav" if n == fav else ""}"><td class="tm">{E(n)} <span class="lgc">{lg}</span></td>'
            f'<td>{rec[n]} · {sum(T[n]["scores"][:14]):,.1f}<span class="rk">{ordinal(srank[n])}</span></td>'
            f'<td>{sc(n, 15):.2f}<span class="rk">{ordinal(w15.index(n) + 1)} of 8</span></td>'
            f'<td>{sc(n, 16):.2f}<span class="rk">{ordinal(w16.index(n) + 1)} of 5</span></td>'
            f'<td class="pre">{PRE[n]}</td><td class="pre">{wk14[n]["title_odds"]}</td><td class="now">{o[n]["win_odds"]}</td></tr>')
    return ('<div class="sec">HOW THEY GOT HERE</div>'
            '<table class="path"><tr><th>TEAM</th><th>SEASON (POINTS RANK OF 24)</th><th>WEEK 15</th><th>WEEK 16</th>'
            '<th>PRESEASON</th><th>AFTER WK 14</th><th>NOW</th></tr>' + ''.join(rows) + '</table>'
            '<p class="foot">Title odds at three points in the season. Free Josh Jacobs was Tractorcito on the preseason board.</p>')


def odds():
    rows = []
    for n in sorted(FINAL, key=lambda n: -o[n]['win']):
        t = o[n]
        rows.append(f'<tr class="{"fav" if n == fav else ""}"><td class="tm">{E(n)}</td><td>{t["proj"]:.1f}</td>'
                    f'<td class="pre">{t["p10"]:.0f}&ndash;{t["p90"]:.0f}</td><td class="ti">{t["win_odds"]}</td>'
                    f'<td>{fmt_odds(t["second"])}</td><td>{fmt_odds(t["third"])}</td><td>${t["take"]:.0f}</td></tr>')
    ws = P['winning_score_over']
    props = [
        (f'Winning score, over or under {P["winning_score_line"]:.1f}', f'over {ws["yes"]} / under {ws["no"]}'),
        ('Title decided by fewer than 5 points', P['margin_under_5']['yes']),
        ('Monday night changes who is in first', P['mnf_flips_leader']['yes']),
        ('League 2 head to head', f'{CT} {P["ct_over_bow"]["ct"]} / {BW} {P["ct_over_bow"]["bow"]}'),
    ]
    return ('<div class="sec">THE ODDS</div>'
            f'<p class="lede"><b>{E(fav)}</b> is a slight favorite at {o[fav]["win_odds"]}, and the top two are close enough that '
            'one Wednesday injury report could flip them. PROJ is the average simulated score; RANGE is where it lands in eight of '
            'ten simulations. EXPECTED TAKE is the payout each team averages across the simulations.</p>'
            '<table class="odds"><tr><th>TEAM</th><th>PROJ</th><th>RANGE</th><th>WIN</th><th>2ND</th><th>3RD</th><th>EXPECTED TAKE</th></tr>'
            + ''.join(rows) + '</table>'
            '<div class="props">' + ''.join(f'<div><span>{E(a)}</span><span>{b}</span></div>' for a, b in props) + '</div>')


sched17 = json.load(open('data/schedule.json'))['17']
NOON_GAMES = f"{sum(1 for g in sched17.values() if g['slot'] == 'SUN 12P') // 2} games"
# Who plays when (Central time). Names are the finalists' likely contributors; blue = on two finalists' rosters.
TWO = {'S. Perine', 'A. St. Brown', 'J. Jacobs', 'D. Schultz'}
WHEN = [
    ('THU', 'Dec 31, 7:15 pm', 'BAL at CIN', {CT: ['D. Henry', 'S. Perine', 'E. Sarratt'], FJ: ['S. Perine'], BW: []}),
    ('SAT', 'Jan 2, 3:30 and 7 pm', 'WAS at JAX · KC at LAC', {CT: ['T. Kelce', 'E. Johnson'], FJ: ['K. Walker III', 'T. Lawrence'], BW: ['J. Meyers', 'A. Williams']}),
    ('SUN', 'Jan 3, noon', NOON_GAMES, {CT: ['T. Pollard', 'B. Corum', 'M. Nabers', 'G. Smith'], FJ: ['C. Olave', 'T. Etienne Jr.', 'T. Hockenson'],
                                    BW: ['D. Prescott', 'C. Ward', 'B. Robinson', 'J. Williams (RB)', 'D. Moore', 'J. Coker']}),
    ('SUN', '3:05 and 3:25 pm', 'DET at CHI · PHI at SF · LV at ARI', {CT: ['A. St. Brown', 'L. Burden III', 'S. LaPorta'], FJ: ['A. St. Brown', 'J. Goff', 'T. Tucker'],
                                                                    BW: ['D. Smith', 'J. Williams (WR)']}),
    ('SNF', 'Jan 3, 7:20 pm', 'DEN at NE', {CT: ['B. Nix', 'J. Waddle'], FJ: ['T. Franklin'], BW: ['P. Bryant']}),
    ('MNF', 'Jan 4, 7:15 pm', 'HOU at GB', {CT: ['J. Love'], FJ: ['J. Jacobs', 'D. Schultz'], BW: ['J. Jacobs', 'D. Schultz']}),
]
# every listed player must be on that roster for Week 17
for _, _, _, m in WHEN:
    for n, names in m.items():
        have = {p['n'] for p in T[n]['rosters'][16]}
        for x in names:
            assert re.sub(r' \((RB|WR)\)$', '', x) in have, (n, x)


def when():
    rows = []
    for day, time, games, m in WHEN:
        cells = []
        for n in FINAL:
            names = m[n]
            cells.append('<td class="nobody">nobody</td>' if not names else
                         '<td>' + ', '.join(f'<span class="p two">{E(x)}</span>' if x in TWO else f'<span class="p">{E(x)}</span>' for x in names) + '</td>')
        rows.append(f'<tr><td class="slot">{day} {time}<span>{games}</span></td>{"".join(cells)}</tr>')
    return ('<div class="sec">WHEN IT HAPPENS</div>'
            '<table class="when"><colgroup><col style="width:22%"><col style="width:26%"><col style="width:26%"><col style="width:26%"></colgroup>'
            f'<tr><th>CENTRAL TIME</th><th>{CT.upper()}</th><th>{FJ.upper()}</th><th>{BW.upper()}</th></tr>'
            + ''.join(rows) + '</table>'
            '<p class="foot">Names in blue are on two finalists\' rosters, so they score for both. Week 17 opens on New Year\'s Eve.</p>')


def storylines():
    bij = O.get('bijan')
    cards = [
        ("The Samaje Perine game",
         f"With Chase Brown out, <b>Samaje Perine</b> scored {perine:.1f} in Week 16 for both <b>{CT}</b> and <b>{FJ}</b>. "
         f"{CT} would have advanced anyway at {ct_wo:.2f}. {FJ} would have scored {fj_wo:.2f} and finished fourth, and "
         f"<b>tonymonster</b> would be in this final. Brown was a full participant on Monday's estimated practice report, so "
         "Perine is probably back to the bench role."),
        (f"{FJ} has Josh Jacobs. So does {BW}",
         f"The team renamed after him still rosters him, and so does <b>{BW}</b>. They get the same points for him; "
         f"it only matters if one team uses him and the other doesn't. He plays Monday night against Houston, in the same game as "
         f"<b>{CT}</b>'s quarterback, <b>Jordan Love</b>. Monday night changes who is in first at {P['mnf_flips_leader']['yes']}."),
        ("Nothing to roast here. Still annoying.",
         f"<b>{CT}</b> scored the most points in the tournament ({sum(T[CT]['scores'][:14]):,.1f}), went {rec[CT]}, and is the only "
         f"finalist to finish top two in both playoff weeks ({ordinal(w15.index(CT) + 1)}, then {ordinal(w16.index(CT) + 1)}). "
         f"Preseason, the board had it {ordinal(pre[CT][0])} of 24 at {PRE[CT]}."),
        ("League 1's last stand",
         f"<b>{FJ}</b> is the only League 1 team left. It needed a Week 14 win to get in, was {wk14[FJ]['title_odds']} after "
         f"that, finished fifth of eight in Week 15 with {sc(FJ, 15) - sc(w15[5], 15):.2f} points to spare over {w15[5]}, "
         f"then got the Perine game. It's the long shot again, at {o[FJ]['win_odds']}."),
        ("The favorite got a scare",
         f"<b>{BW}</b> was the favorite after Week 14 at {wk14[BW]['title_odds']} and posted the best playoff score yet, "
         f"{sc(BW, 15):.2f} in Week 15. Then came {sc(BW, 16):.2f} in Week 16 and a {sc(BW, 16) - sc('tonymonster', 16):.2f}-point "
         "escape over tonymonster. <b>Bijan Robinson</b> (knee) is day-to-day, with an update due Wednesday: "
         + (f"if he plays, {BW} is {bij['plays'][BW]}; if he sits, it's {bij['sits'][BW]} and {CT} becomes the favorite at "
            f"{bij['sits'][CT]}." if bij else "")),
        ("League 2, again",
         f"The final has both of League 2's points qualifiers, who finished first and second in points across all 24 teams. "
         f"They met once, in Week 9, and <b>{CT}</b> won {sc(CT, 9):.2f} to {sc(BW, 9):.2f}. Head to head this week: "
         f"{CT} {P['ct_over_bow']['ct']}, {BW} {P['ct_over_bow']['bow']}."),
    ]
    return ('<div class="sec">STORYLINES</div><div class="grid">'
            + ''.join(f'<div class="card"><div class="t">{E(t)}</div><p>{p}</p></div>' for t, p in cards) + '</div>')


WATCH = {
    CT: "<b>Derrick Henry</b> ran 17 times for 24 yards and lost a fumble in Week 16 while Justice Hill ran for 102. "
        "<b>Samaje Perine</b> is likely back to backup duty with Chase Brown returning. <b>Amon-Ra St. Brown</b> played through a "
        "rib injury in Week 16. <b>Jordan Love</b> is healthy, and the Packers are playing to stay alive.",
    FJ: "<b>Davante Adams</b> could play for the first time since Week 6, but Sean McVay called it \"less likely than likely.\" "
        "<b>Pat Freiermuth</b> missed Week 16 (knee, hamstring). <b>Terry McLaurin</b> and <b>Jayden Reed</b> are out. If Bijan sits, "
        "<b>Brian Robinson Jr.</b> starts for Atlanta again.",
    BW: "<b>Bijan Robinson</b> (knee) missed his first career game in Week 16 and is day-to-day for a Falcons team that has been "
        "eliminated. <b>DJ Moore</b> hyperextended his left knee on Christmas, then came back to catch the winning touchdown. "
        "<b>Tucker Kraft</b> and <b>Jayden Reed</b> are on injured reserve. Most of the lineup plays Sunday at noon.",
}


def watch():
    return ('<div class="sec">INJURY WATCH</div><table class="form"><tr><th>TEAM</th><th>WATCH</th></tr>'
            + ''.join(f'<tr><td class="tm">{E(n)}</td><td class="w">{WATCH[n]}</td></tr>' for n in FINAL) + '</table>')


foot = (f'How the odds work: {O["n_sims"]:,} simulated Week 17s with the same player-level model as the playoff preview, now '
        f'using every 2026 game through Week {O["history_through"]}. Each player\'s score is drawn from his own games, recent ones '
        'counting a little more, and injured players sit at rates set from the news above. A player on two rosters scores the same '
        'for both. Perine\'s Week 16 is left out of his history because it came as the starter. Prices include a sportsbook-style hold.')

doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>BDI 2026 Final Preview</title><style>{CSS}</style></head><body>'
       f'<section class="page" id="f1">{header()}'
       '<div class="fmt"><div><div class="w">1ST</div><div class="x">$240</div><div class="y">champion</div></div>'
       '<div><div class="w">2ND</div><div class="x">$100</div><div class="y">runner-up</div></div>'
       '<div><div class="w">3RD</div><div class="x">$60</div><div class="y">nobody leaves empty-handed</div></div></div>'
       f'{path_table()}{odds()}{when()}{storylines()}{watch()}<p class="foot">{foot}</p>'
       '<footer>bigdaminvitational.com</footer></section></body></html>')
assert '{' not in re.sub(r'<style>.*?</style>', '', doc, flags=re.S), 'unrendered brace'
open(os.path.join(HERE, 'finals.html'), 'w').write(doc)
print('wrote finals.html')
