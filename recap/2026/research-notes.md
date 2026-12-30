# 2026 season research log

Everything looked up for the 2026 recap, so the refresh after Week 14 and
next year's preseason board can build on it instead of searching again.
Each entry: what happened, the BDI impact (from `player-table.json`, through
Week 13), and sources. "BDI" numbers are 0.5 PPR points from the site data.

Last updated: Dec 10, 2026 (through Week 13).

Computed numbers used in the recap (round averages, QB draft counts, all-play,
form, preseason board deltas) are in `recap-numbers.json`, rebuilt by
`build_recap.py`. The preseason board values are in `preseason-board.json`
(`[rank, league, projected pts/wk, playoff odds, title odds]`).

## Data notes
- Draft picks in `data/scores.json` are stored by short name, so two players
  with the same short name on one team collapse to one pick. 2026 case:
  BowB4MePeasant777 drafted both Javonte Williams (RB, DAL) and Jameson
  Williams (WR, DET). The surviving pick is #50 (5.02). By League 1 ADP
  (Javonte 3.03, Jameson 5.09) we infer Javonte went #23 (2.11) and Jameson
  #50. Inferred, not confirmed. Fix for 2027: key draft picks by player id.
- "zero weeks" = weeks a player scored 0.0 while his current NFL team played.
  Uses the player's current team, so a midseason trade can miscount a week.

## Busts (early picks that didn't deliver)

### De'Von Achane, RB, MIA: torn ACL, out for season (Week 3)
- Tore his ACL early in the Week 3 loss to the Chiefs (Sept 27); placed on
  season-ending IR Sept 28. Had 127 rushing yards on 34 carries before the injury.
- Came off a 2025 Pro Bowl year (1,350 rushing yards) and a 4-year, $64M extension.
- BDI: 2nd-round pick in both leagues (Gonedge 2.04, mbrashear 2.04). 21.1 pts all season.
- Sources: https://www.nfl.com/news/dolphins-rb-devon-achane-miss-2026-season-acl-tear ·
  https://www.ksl.com/article/51629525/dolphins-rb-devon-achane-acl-out-for-season ·
  https://www.tsn.ca/nfl/article/report-dolphins-achane-acl-out-for-the-season/

### A.J. Brown, WR, NE: high ankle sprain Week 1, then knee and hamstring
- New to the Patriots. High ankle sprain in the Week 1 opener at Seattle (Sept 9),
  IR for four games. Returned, then a knee issue flared up (late Oct) and a hamstring
  injury in November. Had appeared in 4 of 10 games as of Nov 18.
- BDI: 2nd-round pick in both leagues (prettyboypierce870 2.08, Stout265 2.08).
  18.3 pts all season.
- Sources: https://www.wbur.org/news/2026/09/11/aj-brown-high-ankle-sprain-patriots ·
  https://bleacherreport.com/articles/25526950-aj-brown-injury-update-latest-news-patriots-wrs-status-game-vs-dolphins ·
  https://www.boston.com/sports/new-england-patriots/2026/11/18/new-england-patriots-injury-update-a-j-brown-hamstring-nfl-football/

### Lamar Jackson, QB, BAL: ankle (Week 4), then broken thumb (Week 8)
- Ankle injury late in the first half vs Tennessee (Oct 4); missed games after.
  Came back, then broke and dislocated his thumb on the first series vs Buffalo in
  Week 8. On IR; Ravens said 6 to 10 weeks to heal, surgery required.
- BDI: QB2 off the board in both leagues, behind Josh Allen (Jumb0Sm00th 3.08,
  prettyboypierce870 4.08). 79.1 pts all season, 8 zero weeks.
- Sources: https://www.ajc.com/news/2026/10/after-an-impressive-1st-half-lamar-jackson-leaves-baltimores-game-against-titans-with-ankle-injury/ ·
  https://www.foxsports.com/stories/nfl/baltimore-ravens-jesse-minter-lamar-jackson-injury ·
  https://clutchpoints.com/nfl/baltimore-ravens/ravens-news-lamar-jackson-gruesome-photo-injured-thumb

### Jalen Hurts, QB, PHI: blood clots, out for season (Oct 19)
- Took a cleat to the calf vs the Rams Oct 4; a blood clot was found before the
  London game. Diagnosed with deep vein thrombosis and clots in both lungs; ruled
  out for the season Oct 19. Expected to make a full recovery.
- BDI: Justintime85 6.03, danodell 7.02 (autodraft). 80.0 pts all season.
- Sources: https://www.foxsports.com/stories/nfl/philadelphia-eagles-jalen-hurts-blood-clots-lungs ·
  https://abc7news.com/post/jalen-hurts-season-blood-clots-discovered-eagles-qbs-lungs-nfl-network-espn-say/19955107/

### Other notes picked up along the way
- Saquon Barkley (PHI) missed time with a hamstring injury in October (Eagles injury
  report, Week 6). Source: the Fox Sports Hurts article above.
- Drake Maye (NE) ankle injury, status uncertain heading into NE's bye (Nov 18).
  Source: the boston.com A.J. Brown article above.
- De'Zhaun Stribling (SF) deltoid ligament injury in Week 1, out at least a month.
  Source: https://www.boston.com/sports/new-england-patriots/2026/09/13/new-england-patriots-a-j-brown-injury-update-ir-timeline-ankle-sprain/
- Justin Jefferson (MIN) ankle injury in Week 3; missed Week 4 only (the earlier note said
  "projected return Week 8", which was wrong).
  Source: https://www.nbcsports.com/fantasy/football/player-news/2026-09-27/addison-pops-off-with-jefferson-sidelined

### Jeremiyah Love, RB, ARI (rookie, No. 3 overall pick): three separate ankle injuries
- High ankle sprain in his preseason debut (Aug 13). Played Week 1 but missed two games
  in October with a lingering ankle injury, then a new right high ankle sprain in the
  Week 8 overtime win over Dallas; IR Nov 3, expected out four to five weeks. Had 268
  rushing yards on 76 carries in six games before IR.
- BDI: nnjrh 2.10, Dilliams44 3.01. 47.9 pts, 7 zero weeks.
- Sources: https://www.tsn.ca/nfl/article/report-cards-to-place-love-ankle-on-ir/ ·
  https://arizonasports.com/?p=3637214 · https://www.nbcsports.com/nfl/profootballtalk/rumor-mill/news/jeremiyah-love-has-a-high-ankle-sprain

### Puka Nacua, WR, LAR: hip/groin (Weeks 2-3), then PCL + MCL, out for season
- Psoas (core muscle) injury in camp. Hurt his hip/groin in the practice before Week 2
  (listed as hip; McVay called it a groin issue) and was inactive for Weeks 2 and 3.
  Sources: https://www.nfl.com/news/rams-puka-nacua-doubtful-to-play-sunday-night-broncos ·
  https://www.nbcsports.com/fantasy/football/player-news/2026-09-27/puka-nacua-inactive-for-week-3-vs-broncos
- Hurt his knee
  (PCL and MCL) on the final play of the Week 9 win at Washington, a game where he had
  14 catches for 150 yards. IR, then MCL surgery in late November; four-to-five-month
  recovery, out for the season. Also handed a three-game personal-conduct suspension
  right before the surgery news. 70 catches, 715 yards, 4 TD before the injury.
- BDI: first-round pick in both leagues (tteague 1.06, Stout870 1.04). 138.6 pts, 0 since Week 9.
- Sources: https://www.si.com/nfl/rams/onsi/rams-puka-nacua-out-season-knee-surgery ·
  https://www.yardbarker.com/r/20261121/0/as/44599419_14819 ·
  https://bleacherreport.com/articles/25501963-puka-nacua-injury-update-new-timeline-return-rams-after-missing-week-2-vs-giants

### Brock Bowers, TE, LV: meniscus trim before Week 1, then right ankle (Week 10)
- Meniscus trim Sept 8, missed the first two games. Right ankle (and quad) injury on the
  opening drive vs Seattle Nov 15; missed the Denver game and was unlikely vs Cleveland.
  No structural damage reported.
- BDI: TE1 off the board in both leagues (troytan 2.02, Stout870 2.09). 124.8 pts, 4 zero weeks.
- Sources: https://www.tsn.ca/nfl/article/raiders-bowers-questionable-again-with-ankle-injury-ahead-of-browns/ ·
  https://fieldlevelmedia.com/news/raiders-te-brock-bowers-injures-ankle-returns-against-seahawks/ ·
  https://abc30.com/post/sources-raiders-believe-brock-bowers-could-play-week-2/19826704/

### Josh Jacobs, RB, GB: Commissioner's Exempt List, then a broken finger
- Began the season on the Commissioner's Exempt List after misdemeanor charges (battery,
  criminal damage to property). Cleared before Week 7. Fractured his right ring finger in
  the Week 9 win at New England; surgery, out about three weeks. Three games played:
  80 rushing yards, 68 receiving yards as of late November.
- BDI: Free Josh Jacobs (the team name) took him 7.08 in League 1; BowB4MePeasant777 12.11 in League 2.
  47.5 pts, 8 zero weeks.
- Sources: https://bleacherreport.com/articles/25530880-josh-jacobs-injured-latest-packers-rbs-status-after-fractured-finger-diagnosis ·
  https://www.newsweek.com/sports/nfl/packers-rb-room-takes-another-big-hit-1-day-before-crucial-bears-matchup-12551946 ·
  https://clutchpoints.com/nfl/green-bay-packers/packers-news-josh-jacobs-injury-update-not-good-sign-thanksgiving-eve-vs-rams

### Saquon Barkley, RB, PHI: stinger, hamstring, back
- Stinger in Week 2, hamstring on his second carry in Week 4 (Oct 4), missed games,
  returned Week 7. Back locked up in the Monday night loss to Dallas later. No rushing TD
  through four games.
- BDI: first-round pick in both leagues (Aray 1.12, caleb028 1.11). 92.7 pts (RB28).
- Sources: https://6abc.com/post/eagles-rb-saquon-barkley-leaves-game-hamstring-injury/19907776/ ·
  https://clutchpoints.com/nfl/philadelphia-eagles/eagles-news-saquon-barkley-looks-forward-playing-week-8-dwindling-playoff-odds ·
  https://www.nbcphiladelphia.com/news/local/saquon-barkley-injury-cowboys-eagles-jalen-hurts/4485982/

### Terry McLaurin, WR, WAS: hamstring (Week 4), torn patellar tendon (Week 6)
- Missed Week 4 in London with a hamstring. Tore his left patellar tendon on Monday night
  vs San Francisco in Week 6, carted off; season-ending surgery. 15 catches, 230 yards.
- BDI: FJJ 5.08, Stout265 5.05. 38.5 pts.
- Sources: https://www.commanders.com/news/terry-mclaurin-knee-injury-commanders ·
  https://www.tsn.ca/nfl/article/commanders-confirm-mclaurin-knee-set-to-miss-rest-of-season/

### Jayden Reed, WR, GB: neck injury Week 2, season-ending surgery
- Stretchered off on the second play vs the Jets (Sept 20). Season-ending neck surgery
  announced Sept 30; not considered career-ending. Signed a 3-year, $50M extension in April.
- BDI: FJJ 8.05, BowB4MePeasant777 8.11. 4.4 pts all season.
- Sources: https://www.packers.com/news/packers-ready-to-pull-together-to-fill-jayden-reed-s-void-oct-2-2026 ·
  https://bleacherreport.com/articles/25505018-jayden-reed-injury-update-packers-wrs-status-revealed-new-nfl-rumors

### Other notes
- Matthew Golden (GB) and Christian Watson (GB) were planned as part of Green Bay's top
  four targets with Reed and Tucker Kraft (packers.com article above).
- Mike Evans (SF) also left Week 6 with an injury (CBS McLaurin page).

### Davante Adams, WR, LAR: ruptured hamstring (Week 6)
- Non-contact ruptured hamstring (semitendinosus) in the Oct 18 loss to Arizona; out 6 to
  10 weeks. Had 30 catches, 480 yards, 4 TD in six games. Hamstring issues in 2024 and 2025 too.
- BDI: FJJ 6.05, jsjoslin18 5.12. 87.0 pts, 6 zero weeks.
- Sources: https://www.cbssports.com/nfl/news/rams-davante-adams-to-miss-6-10-weeks-ruptured-hamstring/ ·
  https://fieldlevelmedia.com/news/rams-wr-davante-adams-hamstring-out-6-10-weeks/

### TreVeyon Henderson, RB, NE: ankle, high ankle sprain, then hospitalized
- Ankle injury in practice Aug 24, missed Week 1. High ankle sprain vs the Raiders (Oct 11),
  out multiple weeks. Hospitalized in early November for "neurological symptoms." Diminished
  role behind Rhamondre Stevenson: 203 yards on 52 carries.
- BDI: BW(B)BS 5.07, Jumb0Sm00th 6.05. 31.3 pts.
- Sources: https://www.boston.com/sports/new-england-patriots/2026/11/06/treveyon-henderson-illness-injury-news/ ·
  https://www.boston.com/sports/new-england-patriots/2026/10/13/patriots-treveyon-henderson-high-ankle-sprain-injury-timeline/

### Jaxson Dart, QB, NYG: MCL, PCL and meniscus, out for season (Week 2)
- Hurt on the Giants' first series of the Week 2 Monday night loss to the Rams (Sept 21).
  Surgery Sept 25; out for the regular season. Jameis Winston took over.
- BDI: Gonedge 10.04, BowB4MePeasant777 9.02. 27.4 pts.
- Sources: https://abc7ny.com/post/sources-jaxson-dart-have-season-ending-knee-surgery/19861584/ ·
  https://www.foxnews.com/outkick-sports/jaxson-dart-tore-mcl-meniscus-require-surgery-ends-2026-season-new-york-giants.amp

### Drake Maye, QB, NE: broken right fibula (Week 10, Munich)
- Sacked by Aidan Hutchinson on the opening drive of the Nov 15 loss to Detroit in Munich
  (Week 10). Broken right fibula, no surgery; out at least six weeks, with a slim chance of a
  return in the last week or two. Tommy DeVito started in his place. 2025 MVP runner-up.
- BDI: ptomp 5.03, Stout265 4.08 (QB3 and QB4 off the board). 182.2 pts (QB13); 3.0 in
  Week 10, NE bye Week 11, zeros Weeks 12 and 13.
- Sources: https://www.yardbarker.com/nfl/articles/patriots_qb_drake_maye_fractures_fibula_avoids_surgery/s1_17256_44595370 ·
  https://www.boston.com/sports/new-england-patriots/2026/11/22/new-england-patriots-drake-maye-nfl-football-injury-update-fibula/ ·
  https://www.thescore.com/nfl/news/3656720

## Steals (players who beat their draft slot)

### Joe Burrow, QB, CIN: midseason MVP favorite
- Midseason (Nov 10): led the NFL in completion % (74%), passer rating (114.8) and passing
  TDs (23); 2nd in passing yards. Bengals 7-2 and first in the AFC North by mid-November.
  Only injury-report appearance: back tightness after Week 1.
- BDI: QB1 in both leagues (281.6 pts). Drafted as the 4th QB in League 1 (Dilliams44 6.12)
  and the 5th in League 2 (WPlummer 5.01).
- Sources: https://foxsports.com/stories/nfl/nfl-midseason-awards-mvp-joe-burrow-josh-allen-brock-purdy ·
  https://www.foxnews.com/outkick-sports/time-bengals-star-joe-burrow-wins-first-mvp-award.amp

### Bucky Irving, RB, TB: bounce-back after an injury-marred 2025
- 2025 was cut short by foot and shoulder (AC joint) injuries; FantasyPros ADP about #35
  entering 2026. Called the Bucs' most impactful offensive player and a case for the NFL's
  best RB in 2026 (late Nov). Team log: 185 carries, 893 yards, 8 TD at time of lookup.
- BDI: tonymonster 5.04, Justintime85 5.10. RB6, 213.6 pts.
- Sources: https://atozsports.com/?p=518985 · https://www.buccaneers.com/team/players-roster/bucky-irving/logs/2026/reg/ ·
  https://www.fantasypros.com/nfl/players/bucky-irving.php?week=draft

### Chuba Hubbard, RB, CAR: bounce-back, workhorse role
- Coming off a down 2025 (511 yards). In 2026: 5th-best PFF grade among RBs (Oct 31) and
  70.8% of Carolina's carries (Nov 15).
- BDI: prettyboypierce870 8.08, caleb028 10.02. RB3/RB4, 244.5 pts.
- Sources: https://www.pff.com/nfl/players/chuba-hubbard/57373?mm-view=app ·
  https://abc11.com/post/is-chuba-hubbard-biggest-factor-spark-panthers-turnaround/20037921/

### Javonte Williams, RB, DAL
- Signed 3 years, $24M after a 2025 breakout (1,201 rushing yards, 11 TD). Lead back again
  in 2026; 75% of team snaps by late October.
- BDI: ptomp 3.03 in League 1; BowB4MePeasant777 in League 2 (inferred 2.11). RB5, 215.3 pts.
- Sources: https://www.si.com/nfl/cowboys/onsi/top-10-dallas-cowboys-2026-javonte-williams-primed-another-big-season ·
  https://www.rotowire.com/football/player.php?id=15306&nid=495869

### Jonah Coleman, RB, DEN (rookie, 4th round, No. 108 overall)
- Started the year on IR; the Broncos designated him to return in late October. Took over as
  the lead back (21 touches to J.K. Dobbins' 5 in one game) with RJ Harvey (knee) on IR.
- BDI: danodell 13.02, Stout265 14.08. 116.3 pts (RB24), 32.9 in Week 11.
- Sources: https://www.denverbroncos.com/news/broncos-designate-rb-jonah-coleman-for-return-from-ir ·
  https://www.cbssports.com/nfl/players/28877250/jonah-coleman/ ·
  https://www.espn.com/nfl/player/_/id/4702555/jonah-coleman

## Context

### Kenneth Walker III, RB, KC: OPOY candidate at midseason
- Named alongside Jaxon Smith-Njigba in Fox's midseason Offensive Player of the Year debate.
- BDI: FJJ 2.05, jsjoslin18 2.01. RB8, 200.9 pts, but three zero weeks right before Week 13.
- Source: https://foxsports.com/stories/nfl/nfl-midseason-awards-mvp-joe-burrow-josh-allen-brock-purdy

### Kenneth Walker III, RB, KC: groin, missed Weeks 10 to 12
- Reigning Super Bowl LX MVP (Seattle beat New England), signed with KC as the feature back.
  Groin injury in practice before Week 10; missed Atlanta (Wk 10), Arizona (Wk 11) and the
  Thanksgiving game vs Buffalo (Wk 12). Was leading the NFL at 5.5 yards per carry.
- Rookie Emmett Johnson (5th round, Nebraska) filled in: 22 and 23 carries in his first two
  starts, 105 yards and a TD vs Arizona, 314 scrimmage yards in two starts.
- BDI: Walker FJJ 2.05, jsjoslin18 2.01. Emmett Johnson: tonymonster 14.09, calebterry 13.06,
  the two top point scorers in the tournament. 130.3 pts (RB19).
- Sources: https://foxsports.com/stories/nfl/kansas-city-chiefs-buffalo-bills-kenneth-walker-injury ·
  https://www.yardbarker.com/r/20261126/0/ar/44617544_13132 ·
  https://www.newsweek.com/sports/nfl/chiefs-reveal-concerning-kenneth-walker-iii-injury-update-12366365

## Heading into the BDI playoffs (as of Dec 10)

### Tee Higgins, WR, CIN: hamstring, missed Weeks 12 and 13
- Missed the Week 12 win over New Orleans with a hamstring injury. Listed questionable for
  Week 13 at Cleveland and expected to play, but the hamstring tightened up in warmups and
  he was made inactive. Zac Taylor said he doesn't think it's long-term. Last played Week 11.
- BDI: tonymonster 4.09 (in the playoffs), Stout870 4.09. 156.2 pts (WR7 overall, and WR6
  through Week 9).
- Sources: https://www.fox19.com/2026/12/04/burrow-higgins-questionable-sundays-game-injury-report/ ·
  https://clutchpoints.com/nfl/cincinnati-bengals/bengals-news-zac-taylor-optimistic-tee-higgins-injury-setback-before-browns ·
  https://atozsports.com/nfl/cincinnati-bengals-news/tee-higgins-hamstring-injury-update-zac-taylor-demetrius-knight-jr/

### Joe Burrow, QB, CIN: ankle (Week 12), played Week 13
- Hurt his ankle in the Week 12 win over New Orleans; limited in practice, questionable, and
  played at Cleveland in Week 13. 10.2 BDI points, his lowest game of the season.
- BDI: Dilliams44 6.12 and WPlummer 5.01, both in the playoffs.
- Sources: https://www.fox19.com/2026/12/04/burrow-higgins-questionable-sundays-game-injury-report/ ·
  https://clutchpoints.com/nfl/cincinnati-bengals/bengals-news-joe-burrow-practices-ankle-injury-but-tee-higgins-absent

### Bhayshul Tuten, RB, JAX: ankle/foot, missed Weeks 12 and 13
- Played through a foot/ankle issue, then missed the Week 12 win over Tennessee and was ruled
  out for Week 13 at Chicago.
- BDI: tteague 4.07, Stout870 5.04. 145.3 pts (RB18).
- Sources: https://www.thefantasyfootballers.com/news/651044/bhayshul-tuten-misses-practice-wednesday/ ·
  https://www.jaguars.com/news/friday-quick-hits-tuten-out-sunday ·
  https://baynews9.com/fl/tampa/ap-online/2026/12/04/jaguars-rule-out-offensive-trio-wr-parker-washington-rb-bhayshul-tuten-and-te-brenton-strange

### Parker Washington, WR, JAX: shoulder, missed Weeks 12 and 13
- Hurt his shoulder in practice the week of Thanksgiving; ruled out for Week 12 against
  Tennessee, called week-to-week. Ian Rapoport reported he could miss "multiple weeks." Out
  again in Week 13 at Chicago. JAX hosts Pittsburgh on Monday night in Week 14.
- BDI: troytan 6.02, Stout870 6.09. 134.1 pts (WR16).
- Sources: https://fieldlevelmedia.com/%25news_cat%25/jaguars-wr-parker-washington-shoulder-out-vs-titans/ ·
  https://www.complex.com/bets/a/matt-burke/parker-washington-fantasy-football-injury-update ·
  https://baynews9.com/fl/tampa/ap-online/2026/12/04/jaguars-rule-out-offensive-trio-wr-parker-washington-rb-bhayshul-tuten-and-te-brenton-strange

### Jonathan Taylor, RB, IND: no 2026 injury found
- His 0.0 in Week 13 was the Colts' bye. The thumb surgery story that came up in searches
  (ruled out "Week 13 at Tennessee") is from 2023, not 2026. Don't use it.

### Search traps
- Searches for these players mix 2025 and earlier seasons in with 2026 (Higgins concussions,
  Tuten finger surgery vs the Jets, Taylor thumb). Check the date on every result.

## Zero-week scrub (Dec 10)

Every rostered player with a 0.0 in a week his team played is in `zero-weeks.md`
(built by `zero_scrub.py`; reasons and sources in `zero-explanations.json`). Through
Week 13: 83 full-time players with a zero week; 57 explained, 11 partly explained,
12 not researched (all late picks or single weeks), 3 depth players.

Corrections the scrub turned up:
- Puka Nacua also missed Weeks 2 and 3 (hip/groin), not just the knee in Week 9.
- "J. Price" (SEA) is Jadarian Price, the No. 32 overall pick, not "Jacob Price". Chest/
  shoulder Week 2, IR for four games, then a torn ACL in practice before Week 13.
- Justin Jefferson missed one game (Week 4), not four.

New findings that matter for the BDI playoffs:
- Tyler Shough (NO): separated throwing shoulder (AC joint) in Week 12, out roughly six
  weeks, not on IR; Spencer Rattler starts. calebjbauer (13.10, IN) and jsjoslin18 (11.12).
  calebjbauer's other QBs: Kyler Murray (Kirk Cousins has started for MIN since Week 10),
  Malik Willis (MIA, core muscle, practice window opened before Week 14) and Geno Smith.
- Jacoby Brissett (BAL) starts until Lamar Jackson returns; Lamar has said he plans to
  come back this season. jsjoslin18 (16.01) and prettyboypierce870.
- Aaron Rodgers was benched and then released by PIT (tonymonster 17.04, Stout870 17.04).
- Brock Purdy (left ankle) missed Week 12 and returned Week 13.
- Wan'Dale Robinson (TEN) is out for the season (ankle, Week 10).

## Not yet researched (candidates for the Week 14 refresh)
- Single zero weeks in `zero-weeks.md` marked "unresearched" (Rachaad White, Deshaun Watson,
  Colston Loveland, Xavier Worthy, MarShawn Lloyd, Courtland Sutton, Jalen Coker, Tre Tucker,
  Kyle Pitts, Kenneth Gainwell, Chris Godwin, Quentin Johnston).
- Christian Watson / Matthew Golden (GB) breakouts; Trey McBride TE1; Isaiah Likely TE2.
- Michael Pittman Jr. (now PIT), Tyreek Hill (no team in Sleeper data).
- Kenneth Walker III status after his Week 13 return (17.5 pts).

## Recap v3 (Dec 10, afternoon)
- Winless Bowl: Week 8, tteague (0-7) beat Aray (0-7) 124.68 to 86.28. Computed in build_recap.py, not typed.
- Correction: v2 said WPlummer had clinched. The site's odds after Week 13 are 0.998, not 1: it misses only if
  calebterry falls out of the top two in points and jsjoslin18 wins and outscores WPlummer by about 43.
- Correction: v2 called danodell alive. Site odds after Week 13 are 0 (it would need about 200 points on the FJJ/ptomp winner).
- Playoff status now comes from data (race odds before Week 14, the site's rule after). Bubble teams carry IN and OUT endings.

## Final refresh after Week 14 (Dec 14, night)
Week 14 scores stopped changing by 04:11 UTC Dec 15; built with BDI_FINAL_WEEK=14 before the site's 5-hour cutoff.
Field: L1 tonymonster, Dilliams44 (points), calebjbauer, Free Josh Jacobs (record). L2 calebterry, BowB4MePeasant777 (points), WPlummer, jsjoslin18 (record).
- Jahmyr Gibbs: inactive Week 14 (low ankle sprain from the Week 13 Atlanta game). Lions optimistic he plays Week 15 at MIN (SNF). [Yahoo, NFL.com, Athlon, The Big Lead]
- DeVonta Smith: not hurt. Off the injury report, 0 catches on 4 targets in a 27-0 loss to the Colts. [Eagles.com recap, Inquirer]
- Joe Burrow: ankle since Week 12, played Week 14 in a win over KC. Tee Higgins returned Week 14. [Cincy Jungle, Heavy]
- Tyler Shough: did not play Week 14; Kellen Moore says he won't play Week 15 either. Hasn't practiced since Week 12. [NBC Sports]
- Malik Willis: practice window opened Dec 9, not activated for Week 14; Kyle McCord started. [RotoWire, PFR]
- Lamar Jackson: still on IR (thumb surgery); Brissett 303 yds, 3 TD in Week 14. Return not ruled out, only if BAL is alive. [NBC Sports, RotoBaller]
- Tucker Kraft (Bow): carted off Week 14 SNF with a knee injury; LaFleur says not the ACL, may miss the rest of the season. [NBC Sports/PFT, FantasyPros]
  Trap: several results are his 2025 torn ACL (Week 9 vs Carolina). Sources disagree on which knee; left out.
- Mike Evans (jsjoslin18): playing through Achilles tendinitis, 1-18 in Week 14, DNP Monday. [NBC Sports]
- Search trap: "Steelers Jaguars MNF" returned old box scores; confirmed the game was over from the score feed instead.

## Week 17 final preview (looked up Dec 29, 2026)

Finalists: calebterry, Free Josh Jacobs, BowB4MePeasant777 (from data/scores.json, Weeks 15 and 16).

- Bijan Robinson (ATL, knee): missed Week 16, his first career missed game; Stefanski on Dec 28: day-to-day, "better update" Wednesday, will play if healthy; Falcons eliminated. Modeled at 45%.
  - rotowire.com/football/headlines/bijan-robinson-injury-deemed-day-to-day-by-head-coach-655690
  - nbcsports.com/fantasy/football/player-news/2026-12-28/stefanski-bijan-and-london-will-play-if-healthy
  - newsminimalist.com (Saints-Falcons line moved to NO -3; Falcons eliminated)
- Samaje Perine (CIN): 20-137-1 rushing, 3-29-1 receiving in Week 16 with Chase Brown (ankle) out. Brown full participant on Monday's estimated report and expected back Thursday. Perine's Week 16 left out of his history in finals_odds.py.
  - nbcsports.com/nfl/samaje-perine/5368/news; thefantasyfootballers.com/news/655384
  - nbcsports.com/fantasy/football/news/nfl-week-17-injury-report-updates-on-bijan-robinson-drake-london-davante-adams-and-jahmyr-gibbs (Dec 29)
- Derrick Henry (BAL): 17 carries, 24 yards, lost fumble returned for a TD in Week 16; Justice Hill ran for 102.
  - nbcsports.com/fantasy/football/player-news/2026-12-27/henry-loses-fumble-late-in-24-yard-outing
- Davante Adams (LAR): IR after hamstring tendon surgery; McVay "less likely than likely" for Week 17. Modeled at 30%. (NBC Week 17 injury report, Dec 29)
- Pat Freiermuth (PIT): out Week 16, knee/hamstring; no Week 17 update yet. Modeled at 50%.
  - foxsports.com/articles/nfl/steelers-te-pat-freiermuth-will-miss-sundays-game-against-carolina-with-kneehamstring-injuries
- DJ Moore (BUF): hyperextended left knee on Christmas at DEN, returned and caught the winning TD; status for Week 17 at MIA open. Modeled at 80%.
  - thefantasyfootballers.com/news/655248/dj-moore-discusses-knee-injury/; ibtimes.co.uk DJ Moore injury update
- Jordan Love (GB): healthy; 21-of-37, 270 yards, 2 TD, 2 INT in the Week 16 loss at CHI. Packers 8-7, host HOU on MNF Jan 4.
  - nbcsports.com/fantasy/football/player-news/2026-12-25/jordan-love-throws-2-tds-2-ints-in-loss-to-bears; yardbarker (GB -3.5)
- Tucker Kraft and Jayden Reed (GB): injured reserve. clutchpoints.com Texans vs. Packers Week 17 predictions
- Terry McLaurin (WAS): season-ending patellar tendon rupture (NBC Week 17 injury report)
- Amon-Ra St. Brown (DET): ribs, played through it in Week 16 (NBC Week 17 injury report)
- Dalton Schultz (HOU): healthy, 0 catches on 1 target in a rainy Week 16. cbssports.com texans-dalton-schultz-catchless-on-christmas-eve

### Dec 30 update (Wednesday practice)
- Bijan Robinson practiced Wednesday, said he's "ready to go" (bursa sac issue in the knee), may not be 100 percent. Modeled at 92%.
  - espn.com/nfl/story/_/id/50921171/falcons-bijan-robinson-says-play-week-17-vs-saints; cbssports.com falcons-bijan-robinson-back-practicing-trending-up-for-week-17; nbcsports.com 2026-12-30
- DJ Moore sat out Wednesday's walkthrough; Joe Brady said tests were "good news." Modeled at 75%.
  - sports.yahoo.com/nfl/articles/dj-moore-wont-practice-wednesday-180550078.html; si.com bills injuries-week-17-dj-moore
- Davante Adams: IR with practice window open, still feeling the hamstring, unlikely for Week 17. Modeled at 20%.
  - statchasers.com/fantasy-football-injury-report/; sports.yahoo.com Week 17 injury report
- Pat Freiermuth: questionable, hamstring. smartdraftboard.com/nfl-injuries; sportsbookreview.com Week 17 injury report
- Preview trimmed per Alex: one title line per finalist, no props or odds table.
