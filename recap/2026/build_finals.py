"""Finals preview page (Week 17), in the same style as the season recap.

    python3 recap/2026/finals_odds.py      # the line -> finals-odds.json
    python3 recap/2026/build_finals.py     # -> finals.html
    NODE_PATH=$(npm root -g) node recap/2026/render_finals.js <outdir>   # PNG + PDF

Scores and the line come from the data; the storylines are hand-written around them and assert the facts they
lean on, so a rerun with different numbers fails loudly instead of printing something stale.
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape
d = json.load(open('data/scores.json'))
O = json.load(open(os.path.join(HERE, 'finals-odds.json')))
T = {t['name'].strip(): t for t in d['teams']}
CT, FJ, BW = 'calebterry', 'Free Josh Jacobs', 'BowB4MePeasant777'
FINAL = [CT, BW, FJ]   # display order: season points
FIELD8 = [CT, BW, FJ, 'tonymonster', 'Dilliams44', 'calebjbauer', 'WPlummer', 'jsjoslin18']
sc = lambda n, w: T[n]['scores'][w - 1]
w15 = sorted(FIELD8, key=lambda n: -sc(n, 15))
w16 = sorted(w15[:5], key=lambda n: -sc(n, 16))
assert sorted(w16[:3]) == sorted(FINAL), w16
assert FINAL == sorted(FINAL, key=lambda n: -sum(T[n]['scores'][:14]))
season = sorted(d['teams'], key=lambda t: -sum(t['scores'][:14]))
srank = {t['name'].strip(): i + 1 for i, t in enumerate(season)}
rec = {n: f"{T[n]['race']['w']}-{T[n]['race']['l']}" for n in FINAL}
o = O['teams']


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


# ---- facts the page leans on
fj_wo = opt(T[FJ]['rosters'][15], {'S. Perine'})
perine = pts(FJ, 16, 'S. Perine'); assert perine == pts(CT, 16, 'S. Perine') and perine >= 25
assert fj_wo < sc('tonymonster', 16) < sc(BW, 16)
assert [w + 1 for w in range(14) if T[CT]['opp'][w] == T[BW]['rosterId']] == [9] and sc(CT, 9) > sc(BW, 9)
assert srank[CT] == 1
assert w15.index(CT) < 2 and w16.index(CT) < 2 and not (w15.index(BW) < 2 and w16.index(BW) < 2)
assert w15[0] == BW and sc(BW, 15) == max(sc(n, w) for n in FIELD8 for w in (15, 16))
VIA = {n: ('points' if T[n]['race'].get('viaPts') else 'record') for n in FINAL}
assert VIA == {CT: 'points', BW: 'points', FJ: 'record'}
assert sum(1 for t in d['teams'] if t['leagueIdx'] == 0 and t['name'].strip() in FINAL) == 1

CSS = re.search(r'<style>(.*?)</style>', open(os.path.join(HERE, 'recap.html')).read(), re.S).group(1)
CSS += """
.page{padding:22px 30px 16px}
header{padding-bottom:10px;margin-bottom:4px}
h1{margin:4px 0 3px}
.draft{margin-top:6px}
.sec{margin:12px 0 6px}
.fins{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.fin{background:var(--up);border-radius:6px;padding:9px 12px 7px}
.fin .hd{display:flex;align-items:baseline;gap:6px}
.fin .nm{font-size:14.5px;font-weight:bold}
.fin .ln{margin-left:auto;font-size:9.5px;letter-spacing:.14em;color:var(--muted);font-weight:bold}
.fin .ln b{color:var(--gold);font-size:12.5px;letter-spacing:0;margin-left:5px}
.fin .tag{font-size:11px;color:var(--gold);margin:2px 0 5px}
.fin .row{display:flex;justify-content:space-between;font-size:11.8px;padding:3px 0;border-top:1px solid rgba(195,183,160,.1)}
.fin .row span:first-child{color:var(--muted)}
.fin .row .pl{color:var(--muted);font-size:10.5px;margin-left:6px}
.grid{gap:8px}
.card{padding:9px 12px}
.card .t{margin-bottom:4px}
.card p{font-size:12px;line-height:1.45}
table.when{width:100%;border-collapse:collapse;font-size:11.2px;table-layout:fixed}
table.when th{font-size:9.5px;letter-spacing:.12em;color:var(--muted);text-align:left;padding:4px 6px;border-bottom:1px solid rgba(195,183,160,.35)}
table.when td{padding:4px 6px;border-bottom:1px solid rgba(195,183,160,.08);vertical-align:top;line-height:1.35}
table.when td.slot{font-weight:bold;white-space:nowrap}
table.when td.slot span{display:block;font-weight:normal;color:var(--muted);font-size:10.5px}
table.when td.nobody{color:rgba(195,183,160,.45)}
table.when td .two{color:var(--blue-l);font-weight:bold}
table.when td .p{white-space:nowrap}
table.form td{padding:5px 6px}
table.form .w{font-size:11.2px;line-height:1.4}
.foot{margin-top:6px}
footer{margin-top:8px}
"""


def header():
    return ('<header><div class="k">BIG DAM INVITATIONAL</div><h1>THE FINAL</h1>'
            '<div class="sub">Week 17 · three teams, one week, everybody starts at zero · 1st $240 · 2nd $100 · 3rd $60</div>'
            f'<div class="draft">INJURY NOTES AS OF {O["news_as_of"].upper()}</div></header>')


TAG = {CT: 'Most points of all 24 teams', BW: f'Best playoff score so far: {sc(BW, 15):.2f}', FJ: "League 1's last team standing"}


def finalists():
    cards = []
    for n in FINAL:
        rows = [('Season', f"{rec[n]} · {sum(T[n]['scores'][:14]):,.1f} pts"),
                ('Got in on', VIA[n] + (', with a Week 14 win' if n == FJ else '')),
                ('Week 15', f'{sc(n, 15):.2f}<span class="pl">{ordinal(w15.index(n) + 1)} of 8</span>'),
                ('Week 16', f'{sc(n, 16):.2f}<span class="pl">{ordinal(w16.index(n) + 1)} of 5</span>')]
        cards.append(f'<div class="fin"><div class="hd"><span class="nm">{E(n)}</span><span class="lgc">L{T[n]["leagueIdx"] + 1}</span>'
                     f'<span class="ln">LINE<b>{o[n]["win_odds"]}</b></span></div><div class="tag">{TAG[n]}</div>'
                     + ''.join(f'<div class="row"><span>{k}</span><span>{v}</span></div>' for k, v in rows) + '</div>')
    return '<div class="sec">THE FINALISTS</div><div class="fins">' + ''.join(cards) + '</div>'


def storylines():
    cards = [
        ("The Samaje Perine game",
         f"With Chase Brown out, <b>Samaje Perine</b> scored {perine:.1f} in Week 16 for both <b>{CT}</b> and <b>{FJ}</b>. "
         f"Without him, {FJ} scores {fj_wo:.2f} and <b>tonymonster</b> is in this final instead. Brown is expected back "
         "Thursday, so Perine is probably headed back to the bench."),
        (f"{FJ} has Josh Jacobs. So does {BW}",
         "Same player, same points for both. He plays Monday night against Houston, in the same game as "
         f"<b>{CT}</b>'s quarterback, <b>Jordan Love</b>. If it's close going into Monday, Green Bay settles it."),
        ("Nothing to roast here. Still annoying.",
         f"<b>{CT}</b> led all 24 teams in points, went {rec[CT]}, and is the only finalist to finish top two in both "
         f"playoff weeks. It has already beaten <b>{BW}</b> once, {sc(CT, 9):.2f} to {sc(BW, 9):.2f} in Week 9."),
        ("The favorite got a scare",
         f"<b>{BW}</b> came in as the favorite and posted {sc(BW, 15):.2f} in Week 15, then needed all of a "
         f"{sc(BW, 16) - sc('tonymonster', 16):.2f}-point cushion over tonymonster in Week 16. <b>Bijan Robinson</b> missed that "
         'game with a knee injury. He practiced Wednesday and says he\'s "ready to go."'),
    ]
    return ('<div class="sec">STORYLINES</div><div class="grid">'
            + ''.join(f'<div class="card"><div class="t">{E(t)}</div><p>{p}</p></div>' for t, p in cards) + '</div>')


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
for _, _, _, m in WHEN:  # every listed player must be on that roster for Week 17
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
                         '<td>' + ', '.join(f'<span class="p two">{E(x)}</span>' if x in TWO else f'<span class="p">{E(x)}</span>'
                                            for x in names) + '</td>')
        rows.append(f'<tr><td class="slot">{day} {time}<span>{games}</span></td>{"".join(cells)}</tr>')
    return ('<div class="sec">WHEN IT HAPPENS</div>'
            '<table class="when"><colgroup><col style="width:22%"><col style="width:26%"><col style="width:26%"><col style="width:26%"></colgroup>'
            '<tr><th>CENTRAL TIME</th>' + ''.join(f'<th>{E(n.upper())}</th>' for n in FINAL) + '</tr>'
            + ''.join(rows) + '</table>'
            '<p class="foot">Names in blue are on two finalists\' rosters, so they score for both. Week 17 opens on New Year\'s Eve.</p>')


WATCH = {
    CT: "<b>Derrick Henry</b> ran 17 times for 24 yards and lost a fumble in Week 16. <b>Samaje Perine</b> likely goes back to "
        "backup duty with Chase Brown returning. <b>Amon-Ra St. Brown</b> played through a rib injury. <b>Jordan Love</b> is healthy.",
    FJ: "<b>Davante Adams</b> has a practice window open but is unlikely to play. <b>Pat Freiermuth</b> (hamstring) is "
        "questionable. <b>Terry McLaurin</b> and <b>Jayden Reed</b> are out.",
    BW: "<b>Bijan Robinson</b> (knee) practiced Wednesday and plans to play, though maybe not at 100 percent. <b>DJ Moore</b> (knee) "
        "sat out Wednesday's walkthrough after good news on his tests. <b>Tucker Kraft</b> and <b>Jayden Reed</b> are on injured reserve.",
}


def watch():
    return ('<div class="sec">INJURY WATCH</div><table class="form">'
            + ''.join(f'<tr><td class="tm">{E(n)}</td><td class="w">{WATCH[n]}</td></tr>' for n in FINAL) + '</table>')


foot = (f'The line comes from {O["n_sims"]:,} simulated Week 17s built from each player\'s 2026 games and the injury news '
        'above, with a sportsbook-style hold.')

doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>BDI 2026 Final Preview</title><style>{CSS}</style></head><body>'
       f'<section class="page" id="f1">{header()}{finalists()}{storylines()}{when()}{watch()}<p class="foot">{foot}</p>'
       '<footer>bigdaminvitational.com</footer></section></body></html>')
assert '{' not in re.sub(r'<style>.*?</style>', '', doc, flags=re.S), 'unrendered brace'
open(os.path.join(HERE, 'finals.html'), 'w').write(doc)
print('wrote finals.html')
