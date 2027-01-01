# Players page and player modal

The Players page at `/players/` is a report card for one player of the league. A player name on the Roster, Free agents and Trades pages opens the same card in a modal over the page. Issue #186 built the page, the header, the empty quadrants and the modal. Issues #187 to #189 filled the quadrants. Issue #274 changed Role and Categories, and replaced Comps with Luck. Issue #280 put the rotation lanes in Role. Issue #318 replaced them with minutes columns over the usage bars of Value. On 2026-12-07, the owner chose one quadrant for Categories and Luck.

## The card

The card has a header and 3 quadrants. It is not a scrolling page: at 1440 x 900, the header and the 3 quadrants fit with no page scroll. Below 800 px wide, the quadrants stack in the order Role, Categories and Luck, Value.

- **Header:** the NBA team band, the name, the positions, the owner (or FA), Val and up to 3 signal chips.
  - Val is the Val of the Free agents page (owner decision of 2026-10-30). Since #222 (2026-11-01) it is the Season value of the [glossary](../glossary.md) (`core/season_value.py`): the custom value of the newest Basketball Monster projection (#248), above the replacement free agent of the planning run (0 = the free agent at rank 15 by Season value). The players of the free-agent lists and of the rostered list of the run get a Val. A player in no Yahoo list of the run, or with no season line, has no Val ("–"). The count line of the page and the Methods list of the card state this basis (`meta.val_basis` of the player file). The basis names the date of the projections file and warns when the file is older than `[season_value] stale_days` (7) days. `fetch/bbm.py` writes the file (#301).
  - A signal comes from a rule of a quadrant, for example a band exit, a projection gap or consistency. Each chip links to its quadrant. A warning chip is neutral, not red (#279). Its ▼ and its text show the warning. With no signal, the header says "No signals: playing to projection". The rules are in `SIGNAL_RULES` in `players/data.py`. The Categories and Luck quadrant gives the projection-gap rule (#188). The Role quadrant gives the band-exit rule, the Minutes signal (#187). The Value quadrant gives the Consistency signal (#189).
- **Quadrants:** Role (top left), Value (bottom left), and Categories and Luck (the right column, the full height of Role plus Value). A quadrant with no chart shows a dashed box that says what is missing.
- **Methods:** the "i" icon in the header opens the methods and data notes.

## The Categories and Luck quadrant

The Categories and Luck quadrant (#188, #274, `core/card_cats.py`) answers these questions for each weighted category (PTS, REB, AST, 3PM, BLK, STL). How good is he, and how much does he move from game to game? Does he do better or worse than his chances expect? On 2026-12-07, the owner chose this design ("Spread and expected"). It replaces the Categories quadrant and the Luck quadrant. The luck numbers are those of the luck model ("Luck" below).

### The verdict line

- **Verdict:** "As expected" when the overall luck is less than 1 from 0. From 1, "Slightly overperforming" or "Slightly underperforming". From 2, the verdict has no "Slightly".
- **Luck percentile and rank:** his place among all players with an overall luck. 99th is the luckiest and 1st is the unluckiest. The rank counts from the nearer end, for example "2nd unluckiest of 366 players".
- **No luck:** the verdict is "No luck yet", with the reason.

### A category row

- **Left:** the category, the percentile of his season line ("now" below) with a small bar, and the punt weight from `[weights]` (for example ×0.70).
- **Box plot:** the box is the middle half of his games. The line in the box is the median. A whisker ends at his last game within 1.5 box widths of the box. A small dot is a game outside the whiskers. The games come from `data/box_scores.csv` (`players/spread.py`).
- **Average:** the large dot, with the text "average ± SD" above it. An average to the right of the median shows that a few large games raise it.
- **Scale:** linear from 0, with the same end for each player (`TOP` in `players/spread.py`). A game above the end sits at the end.
- **Expected:** the gray tick below the box is the expected value. The bar from the tick to the average is the part from luck. It is red (`lab-hot`) for actual above expected, blue (`lab-cold`) for actual below expected, and gray within 1 SD (#279).
- **Luck strip (right):** the dot is the luck z, on one scale for all categories. The center line is the expected value. The zones change at 1, 2 and 2.5 SD from expected (`ZONES`). They do not overlap. A z beyond 3.5 sits at the end. The text below gives the difference per game, with "hot" or "cold" from 1 SD.
- **Tooltip card:** a mouse, a tap or the focus on a row shows the average, the SD, the expected value with the difference, the luck z with its percentile, his chances a game, the middle half, the low to high and the projection. A category that is not ready says "not ready" and what it needs. The methods note gives the overall luck z.
- **Two sources:** the average of a ready category comes from NBA.com (`act`), so average − expected is the difference. The box and the SD come from ESPN. The card names no data provider, because the owner shares screenshots of it. It says "tracking stats" or "tracked" for NBA.com, and "game log" or "logged" for ESPN. When the two averages differ, a note gives the game-log average. A category that is not ready shows the game-log average. When the two sources have a different number of games, the head, the note and the tooltip card give both.
- **Width:** the chart draws at the real width of its panel, so the text keeps its size (11 px or more). A new width draws it again.

### Thin data

- **Not ready:** the row has no expected value and no strip. It says "no luck yet", and gives the chances (or the games) that he has and that it needs.
- **Under 5 games:** a box and an SD need 5 games. With fewer games, each game is a small dot.
- **No games:** a row with no luck has no marks. The percentile ranks his projection.
- **No projection:** the quadrant shows the verdict line and the box "No projection: no category ranks." If he has luck, the box links to the Luck page.
- With no `data/nba_stats.csv`, no player has luck. A stats file that the module cannot read prints a warning, and no player has luck.

### Swing, percentile and signal

- **Swing:** his SD / the usual SD of a player with his average. It needs 10 games. The state line names a category with a swing of 1.4 or more, or 0.7 or less. Nearer to 1, the swing is mostly noise.
- **now** (the percentile of the row): his season line, shrunk toward a target, ranked among the shrunk lines of the pool.
- **proj** (for the Projection gap): the per-game projection of the player, ranked among the projections of the pool.
- **Pool:** the valuation pool of `core/valuation.py`, the top 140 players by projected value (14 teams x 10 spots). A pool player with no game has his target as his shrunk line.
- **Shrinkage:** now = (n x season + k x target) / (n + k). n is the number of games that he played in `data/box_scores.csv`. k is in `[players.categories] shrink` of `config.toml`: PTS, REB, AST 4. 3PM, BLK 10. STL 15. The owner approved these values on 2026-10-30.
- **Target** (#253): for AST, REB and 3PM, the expected makes per game of the luck model ("Luck" below) when the category is ready there. Else the target is the projection per game. PTS, STL and BLK always use the projection (owner decision of 2026-11-20). `[players.categories] expected` in `config.toml` lists the categories that use the expected value. A stats file that the module cannot read prints a warning, and each target is then the projection. A player with no NBA.com row uses the projection. With no `data/nba_stats.csv`, each target is the projection.
- **Percentile:** 100 x (pool players below + half of the pool players equal) / 140.
- **Projection gap:** a header signal when a category has 5 or more games and a gap of 25 or more percentile points between now and proj (`gap_games` and `gap_points`). The largest gap gives the chip, for example "REB above projection: percentile 63 vs 25".
- A real change of skill also moves the luck. Results spread wider than chance alone.
- The methods note (the "i" icon) gives the pool, the k values and the luck rules.

## Value

The Value quadrant (#189, #281, `players/value.py`, `players/tiers.py`, `core/card_value.py`) answers two questions. At what level does the player play now? How much of it is hot or cold shooting? The owner approved the look on 2026-12-06.

- **Game value:** the per-game value of his box-score line minus the replacement value of the planning run (the per-game Season value of the replacement free agent, #222). So 0 is the replacement free agent, as for Val. The games come from `data/box_scores.csv`.
- **Normal shooting:** his real 2-point, 3-point and free throw attempts of the game at his normal rates. The other stats do not change.
- **Normal rate:** (w × p0 + M) ÷ (w + A). p0 and w are the baseline rate and its weight of the luck model ("Luck" below). M and A are the makes and the attempts of his other games this season. A hot game does not raise its own normal rate.
- **Bars:** one for each of his last 10 games played. Gray is the value at normal shooting. Red is the value that hot shooting added. Blue is the value that cold shooting lost. A black tick (white in the dark theme) marks the game. The color gets stronger from 0.5 to 2.5 of value.
- **Words:** "hot" or "cold" marks each effect of 2.0 or more, and the largest effect of 1.0 or more.
- **Tier lines:** Top 10, Top 30, Top 60, Top 100 and replacement. A line is the season average game value of the player at that rank, among the players with 10 or more games.
- **Early season:** with fewer than 150 such players, the minimum falls from 10 games to 5 at the lowest. With fewer than 150 players with 5 games, the chart has no tier lines and no ranks, and the state line says so.
- **Cap:** above +9, the scale is compressed. A bar above the cap has a slash and the rank of the game.
- **Usage:** the bars below the games show his usage rate (#318). Each bar has the slot of its game in the Role chart. A dashed step is the average usage of his 10 games of 15 or more minutes before the game. The shade is that average ± 1.5 SD. Green ▲ or amber ▼: 1.5 SD or more above or below, as in Role. A game of less than 15 minutes is pale and has no color. A DNP has an empty slot. With no trend field, a line marks his usual usage (his season average, weighted by minutes).
- **Head:** "Last 5: playing like #15 · #49 with normal shooting · season #26".
  1. The place of his last 5 average among the season averages of the other players.
  2. The same place at normal shooting, for him and for the other players.
  3. His season rank.
- **Why:** his season (with the last 5) against his last 5. Minutes or usage points that change by less than 2 are "flat". Shooting is "hot" or "cold" when it moves the last 5 average by 1.0 or more. The other stats (REB, AST, STL and BLK a minute) are "up" or "down" from 1.0 of value.
- **Few games:** with fewer than 5 games, the head says "needs 5 games". With fewer than 10, the Why line says "Too few games to compare", and there is no season rank.
- **No baseline:** a player with no shots in the past season starts at the league rate, and the state line says so. With no `data/nba_stats.csv`, the bars are gray only, and the state line says "No shooting baseline".
- **No usage:** a game with no usage rate has no usage bar and the text "–".
- **0 minutes:** a box-score row with 0 minutes is not a game played. The quadrants and the Consistency and Minutes signals leave it out (`played_rows()` in `players/categories.py`, decision of 2026-12-06).
- **Dud:** a game below 0. **Spike:** a game at the top-30 level or more. The top-30 level is the Val of the player at rank 30 by Val on the page. The chart does not mark them. The header signal uses them.
- **Signal:** "Consistency" when the duds or the spikes are 40% or more of 10 or more games (owner decision of 2026-10-30, `consistency_min_games`). The dud signal is a warning.
- **Phone:** a panel less than 500 px wide gets its own drawing, so the chart text keeps its size.
- The cutoffs are in `[players.value]` of `config.toml`.
- A run with no Val has no value chart. A player with no game in the box scores has none either.

## The players

The page and the modal have these players (`players/data.py`):

1. Each rostered player of the league, from the Yahoo rostered list of all teams.
2. Each free agent with a Val above 0: above the replacement free agent of the Free agents page.
3. Each free agent with 5 or more games in `data/rotation_log.csv`.

The owner chose this rule on 2026-10-30.

The names match after `name_key()`. `data/name_overrides.csv` gives the Yahoo name of a projection or ESPN name that does not match.

## The shared player file

The players are in one file, `/players/players.json`. The Players page and the modal read it. The modal reads it on the first open. No page holds its own copy of the players.

Each player has these fields for the playoffs page (#213):

- `team` and `pos`: the NBA team and the positions, for example `"PG/SG"`.
- `rests_b2b`: 1 if the player rests on the second night of a back-to-back, from the `[risk]` file of `config.toml`. Else 0.
- `proj_val`: for a player with no Val (he is in no Yahoo list of the run), the Val of the same Season value (#222). A run with no Season value gives the projection-based Val: the per-game value of his projection minus the replacement value of the run. The playoffs page shows it with a "proj" mark. A player with a Val, or with no projection, has `null`. The Players page and the modal do not show it.

The planning run (`python -m fantasyhoops.adds.plan`) writes the page and the file in `output/players/` and publishes them at `/players/`:

- The planning run reads the rostered list in its Yahoo reads step, after the free-agent lists, in the same views as those lists. A run that reads no free-agent list has no Val, so it reads the projected view only. The read uses the same-day cache of the trade run. With `--no-publish`, the run skips the read and the page.
- If the read fails (a changed page, a Yahoo timeout, a network error), the run prints a warning, the plan publishes and the publish keeps the `/players/` folder of the site. A Yahoo block stops the run, as for each other Yahoo read (#107).
- The trade run (`python -m fantasyhoops.trade`) does not write the page, because it reads no free-agent list. It reads `season_replacement` from the meta of the player file of the same day, so the Trades page gives the Val of this page (#223). Its publish keeps the `/players/` folder.

## The Players page

- A search box finds a player by name. The URL hash keeps the pick, for example `/players/#ace-bailey`. The hash opens that player on load and on Back or Forward.
- With no hash, the page shows the first player of the file: the highest Val.

## Role quadrant

The Role quadrant (top left) shows if his minutes go up or down (#187, #280, #318). On 2026-12-27, the owner chose sample A2 with a 10-game window. It replaces the rotation lanes of #280. The history is in [Role trend options of 2026-12-27](../wiki/role-trend-options-2026-12-27.md).

- **Column:** one for each of his last 10 games played, the oldest at the left. The height is his box-score minutes, on a scale of 0 to 48 (more for an OT game). The columns use the same slots as the Value chart, so on a desktop each column sits over the usage bar of its game.
- **Minutes source:** the box score (`data/box_scores.csv`), for the chart, the head, the Minutes signal and the Why line. The rotation log gives only the parts of a column, the close games and the fouls. On 2026-12-23 the log gave Jalen Suggs 38.6 minutes and the box score gave 35. The log had 7 Orlando players on the floor for most of the 2nd quarter, so it kept 2 players on the floor too long.
- **Baseline:** for each game, the average of the 10 games that he played before it. A dashed step shows it. The shade is the baseline ± 1.5 SD. The SD is his season SD with the 10 shown games left out. With fewer than 5 such games, the SD mixes in the league spread, worth 4 games.
- **Color:** green (`lab-q1`) with ▲ for a game 1.5 SD or more above its baseline. Amber (`lab-amber`) with ▼ for 1.5 SD or more below. A game with fewer than 5 earlier games has no baseline and no color. The minutes of a colored game are bold. The trend never uses red or blue (DESIGN.md "The Trend Color Rule").
- **DNP:** each run of DNPs after the first shown game is one empty slot with "DNP", and "×n" for a run of n. A DNP is a box-score row with played False. A row with 0 minutes is not a game and not a DNP.
- **Parts of a column** (from the rotation log, at most the box-score minutes): the shaded top is the 4th quarter and OT. The faint top is garbage time.
- **Close game:** a square under the column. A filled square: he closed it. The [glossary](../glossary.md) defines a close game and a close.
- **Fouls:** "5F" or "6F" on a column. The fouls of each game are in the tooltip card.
- **Head:** "Started X of 10 · Closed Y of Z close games · N min". N is the average of the box-score minutes. With no rotation log, the head gives the games and the minutes.
- **Tooltip card** (`LabCard.bindTip()`): the date, the opponent, a start or the bench, a close game, the minutes, the baseline, the color, the 4th quarter and the garbage time, the last 5 minutes of a close game and the fouls.
- **Phone:** a panel less than 500 px wide gets its own drawing at its real width. The chart text is 13 px. Below 800 px, Categories and Luck sits between Role and Value, so the columns are not over the usage bars.
- **Minutes signal:** the header shows it when the last 3-game average of his minutes is outside the normal range. It is up above the range and a warning below it. It needs 5 games. The chart does not draw this range.
- **Normal range:** the season mean ± 2 × spread / √3. The spread mixes his own spread with the league spread, which counts as 4 games. The league spread pools the minutes of each logged player with 2 or more games.
- `config.toml` `[players.trend]` holds the window (10), the games for a baseline (5), the cut (1.5 SD), the usage gate (15 minutes) and the weight of the league spread (4 games). `[players.role]` holds the settings of the Minutes signal, approved on 2026-10-30. `[rotation]` holds the settings of a close game and of garbage time.
- The player file holds the "trend" field (`players/trend.py`) and the lanes of the last 10 games (`players/role.py`).
- Dropped on 2026-12-27: the game clock of each lane, the quarter colors, the time of each foul and the "N of 5 min" text of a close game. The tooltip card keeps the minutes in the last 5 minutes and the number of fouls.

## Luck

`players/luck.py` (#254) gives the luck of each player in 6 categories: his makes this season against the makes that his chances expect. The Luck page (`/luck/`, [docs/luck/README.md](../luck/README.md)) shows it.

| Category | Chances | Makes |
| --- | --- | --- |
| PTS | Shots: 3-point, 2-point and free throw attempts | Points |
| STL | Deflections | Steals |
| BLK | Contested 2-point shots | Blocks |
| AST | Potential assists | Assists |
| REB | Rebound chances | Rebounds |
| 3PM | 3-point attempts | 3-pointers made |

1. The baseline rate p0 is his rate of 2025-26, shrunk toward the league rate with k chances. The module then multiplies it by the league rate now / the league rate of 2025-26. With no 2025-26 row, p0 is the league rate now.
2. Expected = chances x p0.
3. Luck z = (makes - expected) / the beta-binomial spread. A negative z is unlucky.
4. A category gets a z only when it is ready: 5 games or more and enough chances.
5. Overall luck = the sum of the ready z / the square root of their count.

PTS (#274) gives each kind of shot its own baseline rate, as in step 1. The expected points and the variance are the sums over the 3 kinds. So PTS measures shooting luck only, not a change in the number of shots. It needs 80 shots.

A made 3-pointer is in PTS and in 3PM, so the two z move together. The overall luck corrects for this: the count in step 5 gets + 2 × the correlation of the two z.

`config.toml` `[players.luck]` holds k, the minimum games and the minimum chances. The module docstring has the full math. The [wiki](../wiki/nba-stats-2026-11-18.md) records the choices.

## The player modal

A player name on the Roster, Free agents and Trades pages is a link. The Adds plan page has no name links.

- A click on a name opens the modal and changes the URL hash, for example `/free-agents/#player=ace-bailey`.
- The browser Back button closes the modal. A copied link with the hash opens the modal on load.
- Esc, the Close button and a click on the backdrop close the modal.
- The focus stays in the modal while it is open. On close, the focus goes back to the player name.
- "Open full profile" goes to `/players/#<player>`.
- Below 800 px wide, the modal is a full-screen sheet with stacked quadrants.

## Code

- `core/profile.py`: the one shared card and modal (CSS and JS), `slug()` and `name_link()`. `publish.shell()` puts the modal in place of `__PLAYER_MODAL__` in a page template. The card styles have the scope `.lab-card`, so the rules of a page do not change the card.
- `players/data.py`: the player rule, Val, the games and the signal rules.
- `players/trend.py`: the baseline, the SD and the color of each shown game, for the minutes and the usage (#318).
- `players/role.py`: the lanes of the Role quadrant and its signal rule. `core/profile_role.py`: the Role chart in the browser.
- `players/page.py`: the Players page and the player file.
- `players/categories.py`: the percentiles of the Categories and Luck quadrant and its signal rule. `core/card_cats.py`: the chart of the quadrant (`LabCard.fill.cats`). Its quadrant key is `cats`.
- `profile.FILLS` lists the quadrant fills. Each fill module has `STYLE`, `script()` (it sets `LabCard.fill.<quadrant>`) and `METHODS` (its lines of the methods note). A quadrant adds one entry.
- `LabCard.bindTip(target, root, spec, markAt)` in `core/profile.py` is the one tooltip function of the fills. It shows the tooltip card of DESIGN.md "Tooltips" on a mouse, a tap or the focus.
- `LabCard.bindCrosshair(target, cross, x)` in `core/profile.py` is the one crosshair function of the trend charts. It shows the `lab-c-cross` line of a game column with the show and hide rules of `bindTip()`.
- `players/luck.py`: the luck z of each category and the overall luck. It reads `data/nba_stats.csv` and `data/nba_stats_2025-26.csv`. `attach()` gives the luck data of the card.
- `players/spread.py`: the box plots, the averages and the swings of the Categories and Luck quadrant.
- `players/value.py`: the data and the chart of the Value quadrant. `core/card_value.py`: its browser script, styles and tooltips.
- The card uses the shared chart style of `core/chart.py` (DESIGN.md "Charts").
