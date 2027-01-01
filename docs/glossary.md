# Glossary

The terms that more than one tool uses. Each term has one meaning in the code, the docs and the conversation. The terms that only one tool uses are in the guide of that tool, for example [the weekly adds planner](adds/README.md#terms).

## Roster

| Term | Meaning |
|---|---|
| Core | The players that you keep all season, about 7. You list them in `config.toml`. The tools never drop a core player. |
| Stream spot | A roster spot that does not hold a core player. Stream spots = 10 − the core players on the active roster, usually 3. A player on IL does not take a roster spot, so his spot is a stream spot. |
| Starting slot | One of the 6 daily lineup slots: PG, SG, SF, PF, C and Util. |
| IL | Injured list: 3 spots that are not roster spots. |
| Kept set | The players of a team that its playoff starts count in the trade builder: the top 8 by value (`[trade] kept`). The untouchable players and the IL players are always in. See the [trade guide](trade/README.md#kept-set). |
| Playoff starts | The started games of a team in the playoff weeks, with the Roster page rules (`core/roster.py` `lineup_fit()`). A rest night on a back-to-back is not a start. |
| Open slot | An empty starting slot of the core on a day with NBA games. A stream player can fill it. The Playoffs and League pages count them with `valueStarted()` of `core/starts.js`. |
| Light night, heavy night | A light night has `[quality_games] max_games_per_day` (6) or fewer NBA games. A heavy night has more. On the Playoffs and League pages, a start on a light night counts `[quality_games] bonus` (10%) more. In the adds team plan and the Skyline ladder (adds page and Bluesky post), a game on a light night scores `[quality_games] light_night_weight` (1.25). |
| Filled heavy, filled light | The open slots on heavy nights and on light nights that the stream spots can fill with the adds of each week (`streamFill()` of `core/starts.js`, League page, #218). |
| Stream games | Filled heavy + filled light × (1 + `[quality_games] bonus`). Stream value = stream games × v. See the [League page guide](league/README.md). |
| Fill rate | Stream games ÷ (open heavy + open light × (1 + `[quality_games] bonus`)), as a percent. |
| Unused slots | (Open heavy − filled heavy) + (open light − filled light): the open slots that the streams do not fill. |
| v | The value of one streamed game: the mean Val of the best `[league_page] v_free_agents` (10) free agents of the planning run. |
| Weekly Total | The value started of one playoff week + the stream games of that week × v. The League page ranks the teams by it in each week (`weekTotals()` of `core/starts.js`, #229). |
| Volume | The games started in one week: core starts + filled heavy + filled light. |
| Value per start | The weekly Total ÷ Volume. Weekly Total = Volume × value per start. |
| Vulnerable week | A playoff week with a weekly Total rank in `[league_page] weak_rank_band` (10 to 14) and a weekly Total at least `[league_page] weak_below_mean` (7%) below the mean week of the team. A team with a rank in the band in each week is "weak all 3 weeks" (`weekRanks()` of `core/starts.js`, #229). |
| Weakest week | The playoff week with the worst weekly Total rank of a team. With equal ranks, the week with the lower Total, then the first week. The League page and the Playoffs page use it (`weekRanks()` of `core/starts.js`, #229, #230). |
| Floor | The lowest weekly Total of a core. The trend of the Playoffs page shows it for each planning run (`trendPoints()` of `core/starts.js`, #230). |
| Spread | The best weekly Total of a core − its worst weekly Total. |

## Schedule Skyline

`core/skyline.py` `week_facts()` gives these facts for one week of the NBA schedule. The adds page and the Bluesky image use them (#234). All counts are NBA games per night: the rows of `data/schedule.csv` ÷ 2.

| Term | Meaning |
|---|---|
| Leg | A day window that one team holds in one stream spot. The best team of a leg has the most games, then the most light-night games. |
| Rung | The plan for one stream spot, open each day, with 1 to `[skyline] max_adds` (4) adds. A rung with n adds has n legs. A rung keeps the legs of the rung above and splits one leg. If no split keeps the best total, the rung takes the best plan and gets a RE-PLAN flag. |
| Zero-gain rung | A rung with no more games than the rung above. |
| Scarce leg | A leg with `[skyline] scarce_teams` (5) or fewer best teams. The poster names the teams of a scarce leg. For another leg, it gives the count. |
| Anchor night | A light night with `[skyline] anchor_max_games` (4) or fewer games that a scarce leg uses. A week has 2 anchor nights or fewer. |
| Decisive back-to-back | A back-to-back that each team of a scarce leg needs, when 5 or fewer teams have a back-to-back in that leg. Only a decisive back-to-back gets a written callout. |
| Week type | Dead-day, anchor, heavy-team or stream every day. The first match in this order sets the type. See the [schedule map wiki page](wiki/schedule-map-2026-11-04.md#week-types-2026-11-04). |

## League

| Term | Meaning |
|---|---|
| Fantasy week | Usually Monday to Sunday. Yahoo gives the dates of each week. The first week of the season can be longer. |
| Add | One free-agent pickup. The league gives 5 adds each fantasy week. The count resets at the start of each week. |
| Add delay | The days between an add and the first day that the player can start. This league: 0 (same day). |
| Free agent | A player with Yahoo status FA. You can add him right away. A player on waivers (W) is not a free agent. |
| Status | The Yahoo injury status of a player, from the official NBA designations: blank (healthy), O (out), Q (questionable), D (doubtful), P (probable) and others. Only players who are Out or Out for Season can go on IL. |
| Trade target | A player on the roster of another fantasy team, from Yahoo's list of rostered players. The trade tool suggests trades for trade targets. |

## Value

| Term | Meaning |
|---|---|
| Per-game value | The value of a player per game on the 6 ranked categories, with the category weights in `config.toml` (`core/valuation.py`). The stat line can change: the draft tools use the season projections file. |
| Playoff win chance | Your mean matchup win chance in the playoff weeks against the opponents of the baseline (`core/playoff_chance.py`, #293). The Trades page ranks trades by its change. The Free agents page shows its change for an add and drop as Playoff win % (#294). See [Win-chance rank](trade/README.md#win-chance-rank). |
| Free-agent drop | The player that an add of a free agent drops: an active player who is not in `[trade] untouchable`. A drop of an IL player does not open an active spot. The Free agents page names the drop of each row (#294). |
| Games out | The games of his NBA team that a player who is out misses in the win chance, from the day of the run (`core/playoff_chance.py`, #310). O, NA and SUSP: `[team_value] games_out`. OFS: all games. Other statuses: none. One estimate for all players. See [Matchup win chance](trade/README.md#matchup-win-chance). |
| This week win % | The change of your matchup win chance in the current week for an add and drop: the current score plus the games left (`core/playoff_chance.py` WeekBoard, #294). It replaced the Match column. |
| Matchup win chance | The chance to win 5 or more of the 9 categories of a head-to-head week (`core/team_value.py`, #292). See [Matchup win chance](trade/README.md#matchup-win-chance). |
| Projected value | The per-game value of Yahoo's projection for the next 7 days (from Rotowire). |
| Recent value | The per-game value of a player's averages in the last 14 days, from Yahoo. |
| Blended value | The per-game value of a blend of the projected line and the recent line. The weight of the recent line = games in the last 14 days ÷ 14. |
| Season value | The custom per-game value (`core/valuation.py`) of the newest Basketball Monster (BBM) projection, the rest-of-season projections in `data/Projections_<date>.csv`. `fetch/bbm.py` reads them from the BBM projections page (#301). Before 2026-12-16, the owner downloaded the export by hand. The box scores do not feed Season value (owner decision of 2026-11-18, #248). The category scale is the scale of the projections file. `core/season_value.py` gives it (#222, #248). |
| Val | The Season value above the replacement free agent: the free agent at rank 15 by Season value among the free agents of the planning run. A Val above 0 is multiplied by the games factor of the draft formula, (share of games) ^ `[games] power`. The share of games is his projected rest-of-season games ÷ the remaining games of his NBA team, at most 1 (#248). The remaining games are the games of `data/schedule.csv` on and after the date of the projections file. A player with no team gets the mean remaining games of all teams. Each page that shows Val, and the terminal of each planning run, names the date of the projections file. They warn when the file is older than `[season_value] stale_days` (7) days. The Players, Free agents, Roster, Trades and Playoffs pages and the Adds plan show this Val (#222, #223). The Trades page takes the replacement value from the player file of the planning run of the same day. |
| Next 7 | The blended value above a replacement free agent: the Val of the Free agents page before #222. The column for streaming on the Free agents page. |
| Game value | The per-game value of one box-score line minus the replacement value of the planning run. 0 is the replacement free agent (`players/value.py`). |
| Normal shooting | The real shots of a player at his normal rates: the baseline of the luck model, mixed with his other games this season (`players/tiers.py`, #281). |
| Tier line | The season average game value of the player at rank 10, 30, 60 or 100, among the players with enough games (10, or fewer early in the season). |
| Tier bar | The bar of one game on the tier lines of the player card. Gray is the value at normal shooting. Red is the value that hot shooting added. Blue is the value that cold shooting lost. |
| Usual usage | The season usage rate of a player, weighted by his minutes. |

## Rotation

The rotation log (`data/rotation_log.csv`) gives these terms. `core/rotation.py` reads it.

| Term | Meaning |
|---|---|
| Stint | The time from a check-in of a player to his next check-out, in one period. A stint of 0 seconds is not in the log. |
| Start | The player is in the starting lineup of the game, from the ESPN box score. |
| Close game | At some moment in the last 5:00 of the fourth quarter or of an overtime period, the margin is 5 points or fewer. A game with an overtime period is always a close game. The settings are `close_minutes` and `close_margin` in `[rotation]`. |
| Close | The player plays at least half of the last 5:00 of the final period of a close game. The final period is the fourth quarter or the last overtime period. He does not have to be on the floor at the end. The setting `close_minutes` gives the 5:00. The closes of a player are counted against the close games of his team. |
| Decided | The lead is the lead needed or more. Lead needed = 2.33 × 0.313 × √(seconds left): about 28 points at the start of the third quarter, 20 with 12:00 left and 14 with 6:00 left. In an overtime period, the seconds left go to the end of that period. A comeback makes the game not decided again. The settings are `decided_sigma` and `decided_win_chance` (99%) in `[rotation]`. |
| Garbage time | The final stretch of a game, to its end. It starts at a lead of 10 or more in decided time. After that, the game stays decided and the lead never returns to 5 or less. `core/rotation.py` `garbage_start()` gives its start. The settings are `garbage_lead` and `close_margin` in `[rotation]`. |
| Rotation lane | One game of the Role quadrant of the player card: his time on the floor on the game clock. See the [players guide](players/README.md#role-quadrant). |
| Personal foul | A foul that ESPN counts in the `pf` of the box score. Offensive, loose-ball, take and flagrant fouls count. Technical fouls do not count. `data/rotation_fouls.csv` has one row for each. See the [fetch guide](fetch/README.md#personal-fouls). |
| Foul number | The running number of personal fouls of a player in a game: 1 for his first foul. |
| No foul data | The game has no rows in `data/rotation_fouls.csv`. This is not the same as a player with no fouls. `core/rotation.py` `player_fouls()` gives `None` for no foul data and `[]` for no fouls. |
| Close-game minutes | The mean minutes of a player in the close games that he played. |
| Starter flag | New, Regular or Inconsistent, from his starts in his last 10 games that he played. No flag with fewer than 5 games. `core/role_flags.py` gives it. The settings are in `[adds.flags]`. See the [adds guide](adds/README.md#starter-flag-and-closer-flag). |
| Closer flag | New, Regular or Inconsistent, from his closes in the last 8 close games of his NBA team. A close game that he did not play counts as not closed. No flag with fewer than 4 close games. |
| New (flag) | He started (closed) each of the last 3 games (2 close games), and fewer than half of the earlier games in the window. |
| Regular (flag) | He started (closed) 70% or more of the window. |
| Inconsistent (flag) | He started (closed) 20% or more of the window, but less than 70%. |

## Box scores

`python -m fantasyhoops.fetch.rotation` reads the ESPN game summary of each new game. It writes the rotation log and `data/box_scores.csv` from the same summary. The file has one row for each player on the box score of each game. A player who did not play has a row with `played` = False and no stats.

To add the box scores of the games that are in the rotation log but not in `data/box_scores.csv`, run `python -m fantasyhoops.fetch.rotation --box-scores`. A second run adds no rows. `--rebuild` writes the file again with the rotation log.

| Column | Meaning |
|---|---|
| `game_id`, `date`, `team`, `opponent` | The ESPN event ID, the US date of the game, the team of the player and the other team. |
| `player_id`, `player` | The ESPN ID and the name of the player. |
| `starter`, `played` | True if he started. True if the box score gives him stats. |
| `min`, `pts` | Minutes (a whole number, as ESPN gives them) and points. |
| `fgm`, `fga`, `fg3m`, `fg3a`, `ftm`, `fta` | Field goals, three-pointers and free throws: made and attempted. |
| `oreb`, `dreb`, `reb`, `ast`, `stl`, `blk`, `tov`, `pf` | Rebounds (offensive, defensive, total), assists, steals, blocks, turnovers and personal fouls. |
| `plus_minus` | The points of his team minus the points of the other team while he is on the floor. |
| `usg` | Usage rate, in percent. Blank for a player with 0 minutes. |

| Term | Meaning |
|---|---|
| Usage rate (USG%) | The percent of the team plays that a player uses while he is on the floor. A play is a field-goal attempt, 0.44 of a free-throw attempt, or a turnover. USG% = 100 × (FGA + 0.44 × FTA + TOV) × (team MIN ÷ 5) ÷ (MIN × (team FGA + 0.44 × team FTA + team TOV)). The team values are the sums of the players of the team in that game. `fetch/rotation.py` `usage_rate()` computes it. |

## Schedule

| Term | Meaning |
|---|---|
| Back-to-back | Two games of one NBA team on two days in a row. |
| Second night | The second game of a back-to-back. |
| Rest list | The players with `rests_b2b` = 1 in the `[risk] file` of `config.toml`. They can rest on a second night. In the draft tools, the list changes only the playoff game counts, never the season games or the value. In the adds planner, a game of a player on the list on a second night counts `1 - [adds] rest_chance` started games. |
