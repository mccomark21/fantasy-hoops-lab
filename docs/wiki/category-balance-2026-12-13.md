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

## Follow-ups

- Prototype of team-aware value and a trade search for a center (started 2026-12-13).
- Owner decision: balanced roster or guard build.

Related: [Rankings across pages of 2026-11-01](rankings-across-pages-2026-11-01.md), [Trade fit notes of 2026-11-13](trade-fit-notes-2026-11-13.md), [Hold vs stream study of 2026-11-24](hold-vs-stream-study-2026-11-24.md), [index](index.md).
