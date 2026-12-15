"""Build the per-player season table used by the 2026 recap.

Run from the repo root:  python3 recap/2026/build_player_table.py
Writes recap/2026/player-table.json: one row per (league, team, player),
keyed by Sleeper player id so two players with the same short name
(e.g. Javonte and Jameson "J. Williams") never merge.
"""
import json, collections
d = json.load(open('data/scores.json'))
sched = json.load(open('data/schedule.json'))
FINAL = d['race']['finalWeeks'] if d['weekConcluded'] is False else d['currentWeek']
# BDI_FINAL_WEEK=14 treats a week as final before the site does (it waits 5h after the last kickoff)
import os
FINAL = int(os.environ.get('BDI_FINAL_WEEK') or FINAL)
rows = []
for lg in d['leagues']:
    dr = d['drafts'][lg['id']]
    T = [t for t in d['teams'] if t['leagueId'] == lg['id']]
    lgrows = []
    for t in T:
        st = {}
        for w in range(FINAL):
            for p in t['rosters'][w]:
                o = st.setdefault(p['i'], dict(id=p['i'], n=p['n'], p=p['p'], nfl=p['t'], pts=0.0,
                                               counted=0, counted_pts=0.0, zero_wks=0, weekly=[]))
                o['pts'] += p['pts']; o['weekly'].append(round(p['pts'], 1))
                if p['s']: o['counted'] += 1; o['counted_pts'] += p['pts']
                g = (sched.get(str(w + 1)) or {}).get(p['t']) or {}
                if p['pts'] == 0 and g.get('opp'): o['zero_wks'] += 1
        # draft picks are stored by short name; resolve same-name players by
        # matching the pick order to the order the ids appear in week 1
        picks = dr['picks'][str(t['rosterId'])]
        for o in st.values():
            pk = picks.get(o['n'])
            o.update(league=lg['name'], team=t['name'].strip(), pick=pk[0] if pk else None, rd=pk[1] if pk else None)
            lgrows.append(o)
    # same-name collision: two ids on one team share a name -> only one pick survived
    byteam = collections.defaultdict(list)
    for o in lgrows: byteam[(o['team'], o['n'])].append(o)
    for (tm, n), lst in byteam.items():
        if len(lst) > 1:
            for o in lst: o['pick'] = None; o['rd'] = None; o['name_collision'] = True
    for pos in ['QB', 'RB', 'WR', 'TE']:
        for i, o in enumerate(sorted([o for o in lgrows if o['p'] == pos], key=lambda o: -o['pts'])): o['pos_rank'] = i + 1
        for i, o in enumerate(sorted([o for o in lgrows if o['p'] == pos and o['pick']], key=lambda o: o['pick'])): o['draft_pos_rank'] = i + 1
    rows += lgrows
for o in rows: o['pts'] = round(o['pts'], 1); o['counted_pts'] = round(o['counted_pts'], 1)
json.dump({'through_week': FINAL, 'rows': rows}, open('recap/2026/player-table.json', 'w'), indent=0)
print('weeks', FINAL, 'rows', len(rows), 'collisions', [(o['team'], o['n'], o['pts']) for o in rows if o.get('name_collision')])
