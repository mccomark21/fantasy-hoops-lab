# Category balance of 2026-12-13

On 2026-12-13, the owner said that the ranking leans too far into too few categories for a head-to-head category league. The owner loses REB, STL and BLK more than they want, and has a large lead in PTS and AST that is "basically overkill". The owner then said: "I think we need to find a way to balance out the roster better and account for positional scarcity."

The facts below are true as of `mccomark21/fantasy-hoops-lab@f76f8fc`. The data is the projections file of 2026-12-07 and the League page of the refresh of 2026-12-13.

## Why Val leans toward PTS and AST

- Val is a linear sum of weighted z-scores (`core/valuation.py`, `pg_value`). One more unit of PTS z counts the same at a lead of 200 or at a deficit of 5. A category win has no extra worth past the win line, so Val cannot see overkill.
- The `[weights]` of `config.toml` come from the draft study in [category_weights.md](../draft/category_weights.md): PTS, REB and AST 1.00, 3PM 0.70, BLK 0.65, STL 0.50. They measure scarcity and noise across the league. They do not use the state of one team.
- `adds/matchup.py` lowers the weight of a category with a large lead or deficit. It uses only the opponent of the current week, and only the Match column of the Free agents page uses it. Roster, Trades, Adds stream spots and Playoffs use plain Val.

## Positions and category groups

The chief of staff measured the 140-player pool by Yahoo position. 95 projected players had no Yahoo position match and were left out.

- The categories form two groups. Correlations of z in the pool: REB–BLK +0.61, PTS–3PM +0.44, PTS–AST +0.33, REB–3PM −0.59, BLK–3PM −0.38, BLK–AST −0.32.
- The weights give the guard group (PTS, AST, 3PM, STL) 3.2 and the big group (REB, BLK) 1.65. A ranking by Val fills a roster with guards.
- 36 of the 140 pool players are C-eligible. Their mean weighted z is REB +1.23 and BLK +0.66.
- The C value curve drops the fastest: the 28th C is −2.01, the 28th PG is +0.05. But the best player outside the top 140 is about −3 at each position (PG −3.30, SF −2.90, C −2.96). A replacement level for each position would change the ranks only a little. The scarcity is in the REB and BLK categories, not in the slots.

## The owner's team against the league

Per-game totals of the top 10 players by Val of each team. This ignores games played, IL and streaming. Treat the ranks as direction.

| Cat | Owner total | Rank of 14 | Teams beaten on paper |
|---|---|---|---|
| PTS | 191.1 | 1 | 13 |
| AST | 50.4 | 1 | 13 |
| STL | 11.4 | 2 | 12 |
| 3PM | 20.3 | 4 | 10 |
| REB | 51.8 | 12 | 2 |
| BLK | 5.0 | 12 | 2 |

- On paper the roster is a guard build that wins 4 of 6. STL is the weak link: the whole league is between 8.4 and 11.6 steals a game, so the weekly STL result is likely noise. This agrees with the STL signal-to-noise of 0.53 in the weights study.
- The PTS lead over the next team is 3.5 a game (Papa Squat 187.6). The AST lead is 4.4 (Doncic Go Breaking My Heart 46.0). The surplus is large against the average team and small against the best teams.
- The owner is about 7 to 8 rebounds a game below the median team. Of 12 owner players, only Okongwu and Draymond Green are C-eligible.

## Proposal (not decided)

- The chief of staff proposed a team-aware value: for each category, the chance that the owner's weekly total beats the other teams. A player's value is how much he raises the expected number of category wins. A category with a large lead gets a flat slope. A noisy category gets a wider spread and also a flatter slope.
- Positions stay a constraint through `core/lineup.py`, not a weight.
- The draft `[weights]` stay for the draft tools.
- On 2026-12-13, the owner did not choose between a balanced roster and the guard build. The chief of staff started a prototype trade search for a C-eligible player, ranked by expected category wins. See the follow-ups below.

## Environment notes of 2026-12-13

- No data file lists the players of each fantasy team. The chief of staff read them from the JSON inside `output/league/index.html`. That is a workaround. A planning run could write the rostered players to a file under `data/`.
- The refresh of 2026-12-13 read a local, uncommitted change in `config.toml`: `[adds] stream_spots = 1` (committed value 3).
- On 2026-12-13, `uv run` in the project venv imported pandas with no Application Control error. Compare [Environment gaps](environment-gaps.md).

## Prototype result of 2026-12-13

On 2026-12-13, a subagent built the prototype in the session scratchpad (`tav-trade.py`, `tav-trades.csv`). It changed no repo file. Its model is the noise model of `draft/matchups.py`: weekly total = per-game sum of the top 10 by Val x 3.5, variance = k x mean (k = 2 for PTS, 1 for the others), P(win) = normal CDF of the difference. Expected wins = sum over 6 categories and 13 opponents.

- Owner baseline, expected wins of 13: PTS 10.82, REB 2.12, AST 12.20, 3PM 9.19, BLK 3.41, STL 8.80. Total 46.5 of 78, rank 3 of 14.
- The raw best 1-for-1 trades are superstar swaps (Wembanyama, Dončić, Jokić) that cost the other team 10 to 16 expected wins. Not realistic.
- With the other team limited to a loss of 0.25 expected wins or less, the best trades that bring a C-eligible player were: Coby White for Joel Embiid (+1.65 owner, +0.20 other team), Coby White for Evan Mobley (+1.41, −0.22), Ajay Mitchell for Jarrett Allen (+0.54, +0.11).
- The chief of staff checked the projections file of 2026-12-07: Embiid has 33 projected rest-of-season games, Mobley 46, Coby White 49. The model ignores games played, so it overstates Embiid.
- Limits: no games played, no IL, no streaming, no position-slot check.

## Correction of 2026-12-13: 9 categories

Later on 2026-12-13, the owner said: "reminder, this is a 9 category league. We are punting FG% FT% & TO but it's still a 9 category league."

- This supersedes the "wins 4 of 6" claims above. A matchup has 9 categories, and a team needs 5 to win. If the owner loses all 3 punted categories, the owner must win 5 of the 6 counting categories. The guard build of 4 counting categories then loses 4–5.
- The prototype above scored 6 categories only. Its expected wins and trade ranks do not include FG%, FT% or TO. A 9-category rerun started on 2026-12-13.
- Cause of the mistake: [category_weights.md](../draft/category_weights.md) says "Head-to-head categories: PTS, REB, AST, 3PM, STL, BLK" and lists FG%, FT% and TO as punted. The chief of staff read that as a 6-category league.

## 9-category rerun of 2026-12-13

On 2026-12-13, the subagent reran the prototype with 9 categories (`tav9-trade.py`, `tav9-trades.csv` in the session scratchpad). FG% and FT%: p = M/A, Var(p) = p(1−p)/A, attempts fixed. TO: variance = mean, lower wins. Matchup win chance: P(5 or more of 9), Poisson-binomial over independent categories.

- Owner baseline, expected wins of 13: PTS 10.82, REB 2.12, AST 12.20, 3PM 9.19, STL 8.80, BLK 3.41, FG% 3.12, FT% 9.14, TO 3.18. Mean matchup win chance 0.604, rank 5 of 14. So the owner wins FT% often, a punted category.
- Coby White for Evan Mobley fails the filter in this run: the other team loses 1.50 expected wins. This supersedes the 6-category pick of that trade.
- Realistic trades (other team loses at most 0.25 expected wins), by change in matchup win chance: Mitchell for Embiid +.044, D. White for Embiid +.034, D. White for Şengün +.026, C. White for Podziemski +.017, D. White for Bane +.015, Mitchell for Jaren Jackson Jr. +.014.
- The chief of staff checked the Şengün row: dVal = Val in − Val out = +3.24, so the other team gives up 3.24 Val. The subagent report said the opposite. A manager who judges by Val would likely refuse.
- The model uses per-game lines x 3.5 games. It does not discount a player for missed games. Embiid has 33 projected games in the projections file of 2026-12-07, which `core/season_value.py` describes as a rest-of-season export.
- Idea from this run: the trades most likely to happen raise the owner's win chance and cost the other team little or no Val (dVal near 0 or below). The model and a Val-minded manager judge different things.

## Playoff mode of 2026-12-13

On 2026-12-13, the owner asked if the value considers the chance to win across the season, and asked to tune it to the playoffs. The owner set two rules:
- "I don't want to trade for a Center who has a conflict with my top 6/7 players."
- "I don't want a center who plays 2 games in playoffs etc."

The chief of staff answered that the earlier runs scored one generic week (per-game x 3.5 games), with no schedule and no lineup slots.

The subagent then built a playoff run (`tav-po-trade.py`, `tav-po-trades.csv` in the session scratchpad). It uses `lineup_fit` and `playoff_days` of `core/roster.py` (which call `best_lineup` of `core/lineup.py`) on weeks 19 to 21, with the rests_b2b rule of the Playoffs page. Weekly total = per-game line x starts.

- Core 7 (top 7 by Val, not confirmed by the owner): Flagg, Fears, Banchero, B. Miller, D. Murray, Okongwu, Quickley.
- Filters: 0 core starts lost, no playoff week with 2 or fewer games, the other team loses at most 0.25 expected wins.
- Opponents: the 7 teams with the highest baseline playoff win chance, led by Protect Ya Net (.818).
- Owner baseline: starts of games wk19 34/37, wk20 33/36, wk21 29/38. Win chance wk21 .249, the other weeks .576 and .685. Mean .503, P(win all 3) .098.
- Best trades, all give Coby White (CHI starts 2, 3, 2 in weeks 19 to 21): Neemias Queta (C, BOS, 4-3-4 games, +.155 mean win chance, dVal −1.62), Collin Murray-Boyles (PF/C, TOR, +.143), Caleb Wilson (+.139), Lendeborg (+.137), P.J. Washington (+.128).
- The filters removed Peyton Watson (4-3-2), Jarrett Allen (4-3-2) and Gobert (4-2-4).
- The chief of staff checked the game counts in `data/schedule.csv`: BOS 4-3-4, TOR 3-4-4, CHI 3-3-4. They match.
- Limit seen by the chief of staff: the opponent set keeps its baseline lines. Queta's team (Shady McGrady) and Murray-Boyles' team (Protect Ya Net) are both in the opponent set, and the model does not give them Coby White after the trade. Murray-Boyles' team gains 2.97 expected wins.

## Untouchable players and the wider search of 2026-12-13

On 2026-12-13, the owner said: "lets be more open to trade options. Lets keep only Cooper Flagg, Jeremiah Fears, Paolo Banchero, and Dejounte Murray as "no-trade" players. For the rest, I'm open to considering trades as long as it improves my chances of winning in playoffs."

- The chief of staff set `[trade] untouchable` to those 4 players and `offer = []` in the local `config.toml`. Not committed on 2026-12-13.
- On 2026-12-13, a subagent filed #290 to #293 for the build (9 categories in config, a rosters data file, a `core/team_value.py` module with a playoff mode, and the Trades page). #293 holds 3 open owner questions: the Val band, the 0.25 fairness filter, and which players the clash rule protects.
- The subagent reran the playoff search (`tav-po2-trade.py`, `tav-po2-trades.csv` in the session scratchpad): 8 offer players, clash rule on the 4 untouchable players only, 1-for-1 and 2-for-2, and the other team's lines recomputed after each trade.
- Best 2-for-2: Coby White + Ajay Mitchell for Bam Adebayo + Paul Reed (both of A Team Has No Name). Mean playoff win chance +.215 from .503, P(win all 3) +.252. Weekly win chance .805 / .819 / .531 against the baseline .576 / .685 / .249. dVal −1.01. The other team gains 1.12 expected wins and is not in the playoff opponent set.
- The chief of staff checked this row: both players are on A Team Has No Name in the League page data, MIA plays 4-3-3 and DET 4-3-4 in weeks 19 to 21, and Paul Reed's Val is 0.22.
- Next best 2-for-2: Miller + C. White for Boozer + Hunter (+.205), C. White + Mitchell for Lendeborg + Jaren Jackson Jr. (+.195). Best 1-for-1 is unchanged: C. White for Queta (+.155).
- Limits: no injury risk, no streaming, opponent set fixed at the baseline.

## Free agents in playoff mode of 2026-12-13

On 2026-12-13, the owner asked to see the new values for free agents too: "Alex Sarr is a FA. Could he improve my chances to win in playoffs given his blocks and C position?"

- The subagent ran add/drop moves (`tav-fa-moves.py`, `tav-fa-moves.csv` in the session scratchpad) with the same baseline, opponents and untouchable rule. The pool was the 132 players on `output/adds/free_agents.html` of the refresh of 2026-12-13. That page does not separate free agents from waiver players. 226 more projected players on no fantasy team were skipped, because they had no position or Val on that page.
- Alex Sarr ranked 1 of 132 adds. Add Sarr, drop Coby White: mean playoff win chance +.132, P(win all 3) +.110, weekly .764 / .799 / .342. The chief of staff checked the projections of 2026-12-07 (49 games, 26.0 min, 9.4 pts, 6.3 reb, 1.27 blk) and `data/schedule.csv` (WSH 3-3-4).
- Sarr for Draymond Green, Mitchell or Buzelis gives +.065 each. Sarr for Okongwu gives −.099.
- The best add 2 / drop 2 is Sarr + Keegan Murray (SAC 4-4-3, marked Q) for Coby White + one of Green, Mitchell or Buzelis: +.137.
- The subagent said that Sarr and the trade of Coby White + Mitchell for Adebayo + Reed "do not exclude each other". Both moves give up Coby White, so the chief of staff corrected this: with the trade, Sarr must replace another player, for example Draymond Green. The combination was not tested on 2026-12-13.

## IL roster rule of 2026-12-13

On 2026-12-13, the owner said: "Some of these suggestion don't work. I have 10 roster spots and then IL spots. I have 2 players on IL. I can't drop an IL player and add a healthy one."

- The Roster page of the refresh of 2026-12-13 marks Paolo Banchero and Draymond Green as IL. The active 10: Flagg, Fears, D. Murray, B. Miller, Okongwu, Quickley, Coby White, Derrick White, Mitchell, Buzelis.
- `config.toml` has `roster_spots = 10` and no IL count. Only [category_weights.md](../draft/category_weights.md) says 3 IL spots.
- The chief of staff added the rule to #293 as acceptance criteria (comment of 2026-12-13): an add drops an active player, the healthy players received are not more than the active players given, and the playoff pool is the best 10 with IL players.
- The subagent reran the searches with the rule (`tav-il-search.py`, `tav-il-moves.csv`, `tav-il2-combos.py` in the session scratchpad). 3 free-agent rows of the earlier run dropped Draymond Green and were illegal. All earlier trades were legal.
- Legal results: trade C. White + Mitchell for Adebayo + Reed +.215 (unchanged), add Sarr / drop C. White +.132, 2-for-1 C. White + Green for Queta +.163.
- Each combination of a trade with a Sarr add did worse than the trade alone: Adebayo trade + Sarr for Buzelis +.179, + Sarr for Quickley +.117, Queta 2-for-1 + Sarr for Buzelis +.093. More bigs lose starts to slot clashes (5 to 7 against 2).
- The chief of staff said the 2-for-1 with Green frees an active spot. The subagent corrected this: Green is on IL, so the trade frees an IL spot only.
- Limit: the prototype picks the March 10 by Val. It does not pick the cut that gives the best win chance.

## Free agents in the build

- On 2026-12-13, the owner asked if the win chance value would cover free-agent adds as well as trades. #293 had put the Free agents page out of scope. The owner chose to file an issue with two columns: playoff win chance and this-week win chance.
- On 2026-12-13, a subagent filed #294 (blocked by #292). It replaces the Match column with the weekly column. The stream-plan change is an open question in #294, because as of `mccomark21/fantasy-hoops-lab@14710d4` the stream spots rank by blended value, not by the Match weights.

## Builds of 2026-12-13

- On 2026-12-13, the owner said "start #290 and #291 in parallel". Two builder agents opened PR #297 (closes #290, `[categories]` block with 9 categories, `core/categories.py`) and PR #298 (closes #291, `trade/team_rosters.py` writes `data/team_rosters.csv`). CI passed on both. Neither was merged on 2026-12-13. The owner merges code PRs.
- PR #298: the IL mark comes only for the owner's team. The rostered list of the other teams gives no slot, so their `il` column stays empty. A live run must check the file.
- On 2026-12-13, the owner reported that the Value tooltip of the player card lost REB, AST, STL and BLK. The cause was the rewrite of PR #286 (`mccomark21/fantasy-hoops-lab@0eda9d6`). A builder filed #295 and opened PR #296. It raised the `DESIGN.md` tooltip limit from 3 rows to 5 for a Value game. The owner had not approved the 5 rows on 2026-12-13.
- The owner's main checkout has uncommitted `config.toml` changes (`stream_spots`, `untouchable`, `offer`). A merge of #297 makes `git pull` stop on `config.toml` until they are committed or stashed.

## Owner decisions of the evening of 2026-12-13

The owner said "yes please do all" to four questions of the chief of staff:
- The 5 tooltip rows of PR #296: approved. The chief of staff squash-merged PR #296 as `mccomark21/fantasy-hoops-lab@8eea655`.
- A config PR for the local settings: PR #299 (`stream_spots = 1`, 4 untouchable players, `offer = []`). Not merged on 2026-12-13.
- The 3 recommendations for #293: accepted. The Decision comment on #293 records them (Val band as a column only, the fairness filter with its limit in config, the clash rule on the untouchable players only).
- Two schedules:
  - Monday refresh: the Windows Task Scheduler task "Fantasy Hoops Lab Monday refresh" runs `C:\Users\mccom\.fantasy-hoops-lab\monday-refresh.cmd` each Monday at 07:00, local time. The script runs `uv run refresh` in the main checkout and writes `monday-refresh.log` beside it. It runs only while the owner is signed in to Windows, because the refresh needs the saved Yahoo sign-in. First run: 2026-12-14.
  - Weekly wiki lint: the cloud scheduled task "fantasy-hoops-lab weekly wiki lint" (`trig_01452wqzFkmgysmvGg7MomHi`) runs each Sunday at 18:00 America/New_York on Sonnet 5.5. It fixes orphan index entries and broken links, writes other findings to `lint-<date>.md`, and pushes wiki-only commits to `main`. First run: 2026-12-20.

## Follow-ups

- Prototype of team-aware value and a trade search for a center: done on 2026-12-13 (above).
- Owner decision: balanced roster or guard build.

Related: [Rankings across pages of 2026-11-01](rankings-across-pages-2026-11-01.md), [Trade fit notes of 2026-11-13](trade-fit-notes-2026-11-13.md), [Hold vs stream study of 2026-11-24](hold-vs-stream-study-2026-11-24.md), [index](index.md).
