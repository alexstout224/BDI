# BDI playoff odds: how they're made

Code: `playoff_odds.py` (called by `build_recap.py` once the regular season is final).
Backtest: `odds_backtest.py`. Output: `playoff-odds.json`.

## The idea

Best ball team scores come from player scores, so the model simulates players, not teams.
A team average misses things a playoff bettor cares about: who is hurt right now, how deep
the bench is when a starter sits, and that the playoffs have no bye weeks.

## Steps

1. **Player weeks.** Each simulated week, every player's score is drawn from his own 2026
   games (any week he scored something). Recent games count more: a game 12 weeks back
   counts half as much as the latest. Each draw is multiplied by a little random noise
   (log-normal, sd 0.20, mean-corrected) so a player with five games doesn't just repeat them.
2. **Availability.** Each player plays a given week with some probability:
   - Injury news, where there is any (table below, as of Dec 14).
   - Otherwise a rule based on recent zeros in weeks his NFL team played:
     zero in each of the last 4+ such weeks = out (3%);
     zero the last 2 to 3 = probably out (15%, 20%, 25% for Weeks 15, 16, 17);
     zero only in Week 14 = doubtful-ish (70%, 80%, 85%);
     everyone else 94% (about one missed week in 17 for a healthy player).
3. **One player, one score.** A player on two BDI rosters (Gibbs, Burrow, Geno Smith,
   Emmett Johnson...) gets one draw per simulated week, shared by both teams.
4. **Lineups.** Each team scores its best legal lineup: QB, 2 RB, 3 WR, TE, and one RB/WR/TE
   flex. Same rule as the site (`computeOptimalLineup` in `scripts/fetch-scores.js`).
5. **Bracket.** Week 15: top 5 of 8 advance. Week 16: top 3 of 5. Week 17: 1st, 2nd, 3rd by
   score. Every week starts from zero. Exact ties are broken at random.
6. **Prices.** 40,000 simulated playoffs give each team's chance of surviving Week 15, finishing
   top 3 and winning the title. Chances become American odds with a sportsbook-style hold
   (20% on the title board, 5% on the yes/no markets), rounded to the steps a book would post.
   A price of +100 / -100 is shown as EVEN.

## Injury news used (Dec 14)

| Player | NFL | Wk 15 | Wk 16 | Wk 17 | Why |
|---|---|---|---|---|---|
| Jahmyr Gibbs | DET | 75% | 90% | 90% | low ankle sprain, missed Week 14, Lions optimistic for Week 15 |
| Tucker Kraft | GB | 3% | 5% | 8% | knee, carted off Week 14, may miss rest of season |
| Tyler Shough | NO | 0% | 15% | 30% | AC joint, ruled out for Week 15, hasn't practiced |
| Malik Willis | MIA | 40% | 60% | 70% | core, on IR with practice window open |
| Kyler Murray | MIN | 3% | 3% | 3% | backup since Kirk Cousins took over |
| Lamar Jackson | BAL | 0% | 5% | 15% | thumb surgery, IR; return only if BAL alive |
| Jacoby Brissett | BAL | 95% | 90% | 85% | starter while Lamar is on IR |
| Davante Adams | LAR | 5% | 10% | 15% | hamstring, hasn't played since Week 6 |
| DeVonta Smith | PHI | 94% | 94% | 94% | healthy; 0 catches in Week 14 was not an injury |

Sources are in `research-notes.md` ("Final refresh after Week 14").
Before each playoff week, update this table in `playoff_odds.py` and rerun.

## Backtest (Weeks 7 to 14, all 24 teams, 192 team-weeks)

Each week was predicted using only the weeks before it, with the availability rule only
(no injury news), and compared with what the team actually scored.

| Model | CRPS (lower is better) | Bias (actual - predicted) | Avg miss | Actual inside 10th-90th range |
|---|---|---|---|---|
| This model (half-life 12, noise 0.20) | 11.97 | -0.3 | 16.8 | 79% (target 80%) |
| Team's own season average and spread | 13.93 | -4.1 | 19.3 | 63% |

The half-life and noise were chosen from a small grid (half-life 3, 6, 12, none; noise 0,
0.15, 0.25); differences between the better settings were small.

## Known gaps

- No correlation between teammates (a QB and his receivers) or game environment.
- No opponent or matchup adjustment.
- Injury chances are judgment calls from the news, not a model.
- A player's past games stand in for his role; a role change (Emmett Johnson after Walker
  returned) only shows up through the recency weighting.
