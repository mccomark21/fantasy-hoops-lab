# Role trend options of 2026-12-27

On 2026-12-27, the owner said: "In the player profile view it's hard for me to visualize whether a player is trending up in minutes or usage between the current Role and Value visualizations. How could we make these trends more apparent?" An agent read the code and the docs and wrote this page. It proposes options. Nothing is built.

The code is `mccomark21/fantasy-hoops-lab@bb232d1`. The agent did not see the live card. Python could not run on 2026-12-27 (Windows Application Control blocked `_ctypes`), so the page has no numbers from real data.

## Why the trend is hard to see (2026-12-27)

1. **No comparison in Role.** The Role head says "Started X of 10 · Closed Y of Z close games · N min" (`heads()` in `core/profile_role.py`). N is the average of the 10 lanes shown. Nothing on the quadrant gives his season minutes, so N has no reference.
2. **The band is computed, not drawn.** `role_record()` in `players/role.py` writes `last` (the rolling 3-game average), `lo` and `hi` (the normal range) to the player file. The JS of Role does not draw them. The docs say: "The chart does not draw the range."
3. **The Minutes chip shows only an exit.** The chip shows only when the rolling 3-game average leaves the band, after 5 games. A rise that stays in the band gives no mark. The chip is neutral by design (#279), so it does not stand out.
4. **The minutes are a column of numbers.** Each lane has its minutes at the right. To see a trend, the owner must read 10 numbers top to bottom and compare them. The lanes show the game clock, so their bar lengths are not a minutes scale.
5. **Time runs in two directions.** In Role, the newest game is on top. In Value, the newest game is at the right (`card_value.py`, the `x5` position). The eye cannot carry one trend from one quadrant to the other.
6. **Usage is small and far from minutes.** The usage bars are 36 px high (`GEOMETRY["UH"]` in `core/card_value.py`) at the foot of Value, under the tier bars. They show each game against his usual usage. They do not show a direction.
7. **The only trend words are in Value.** The Why line ("minutes 28 → 32 · usage 22% → 26% …", `whyText()`) is the one place that states a minutes or usage trend. It is 12 px text in the Value quadrant, not in Role. It rounds to whole numbers and says "flat" under a change of 2 (`flat_cut`). It needs enough games for the ranks, so early in the season it is empty.
8. **Three windows.** The lanes and the head use 10 games. The Minutes signal uses a rolling 3. The Why line uses the last 5. Each gives a different "now".

## Data that exists (2026-12-27)

- `data/box_scores.csv` has one row for each player game, with `min` and `usg` (usage rate). It holds 11,981 rows. This is the source of each option below.
- `data/rotation_log.csv` has the stints of each game. The lanes use it.
- `data/nba_stats.csv` has season totals only (`base_min`, the `adv_*` columns of the [metrics inventory](nba-metrics-inventory-2026-11-18.md)). It has no per-game rows, so it cannot give a trend.
- The player file has the 10 lanes (`role.games`), `role.last`, `role.lo`, `role.hi`, the season usage (`value.usual`), the usage of the last 10 games (`value.games[].usg`), and the pairs `value.why.min` and `value.why.usg` (season, last 5). It has no per-game minutes or usage before the last 10 games.

## Options

### 1. Trend chips in the quadrant heads

A short text chip for each stat, for example "MIN 33.1 ▲ +4.1 vs season" and "USG 26% ▲ +3.2 vs season". Both chips go in the Role head, because Role is where the owner looks for the role. "Flat" shows a change of less than `flat_cut`.

- **Data:** the season and last-5 pairs of `value.why`. These exist today. `why` is null until the ranks are ready, so the chips need the pairs on their own (a small change in `players/tiers.py` `why()` or a new pair in `role_record()`).
- **Files:** `core/profile_role.py` (`heads()`), `players/role.py` or `players/tiers.py`, `DESIGN.md` (the chip), the tests of the head.
- **Size:** small. About 1 issue. No new chart.
- **Phone:** good. It is text, and the head wraps.
- **Trade-offs:** it gives a number, not a shape. One window (the last 5) hides the path inside it. Color: the Hot and Cold Rule of `DESIGN.md` gives red and blue to "actual above expected". More minutes is not luck, so the chip should use ink with ▲ and ▼, as the Neutral Signal Rule does. Red for up would stretch the 2026-12-06 decision "red means hot" to a new meaning. That is an owner choice.

### 2. Now against season rows (dot on a track)

Two thin rows in Role, under the lanes: MIN and USG. Each row is a track. A shaded band is the normal range. A tick is the season average. A dot is the last 5 average, with a short arrow from the tick to the dot.

- **Data:** minutes: `role.lo`, `role.hi` and the season mean exist. The dot needs the last 5 mean (`why.min[1]`), or the chart can use `role.last` (rolling 3). Usage: the season usage and the last 5 usage exist. A usage band is new. It can reuse `band()` of `players/role.py` on the usage of each game.
- **Files:** `players/role.py` (the usage band), `core/profile_role.py` (the rows), `DESIGN.md` (a mark row in the Charts table), the Node tests of the Role draw.
- **Size:** medium. About 1 to 2 issues.
- **Phone:** good. Two rows are about 40 px high and need no detail at 360 px.
- **Trade-offs:** it draws the band that the 2026-10-29 decision asked for, and it reuses the "dot-on-track" look that the owner approved on 2026-10-29. It shows where he is now, not the path. The card must stay without a page scroll at 1440 x 900, so the lanes may lose a few pixels.

### 3. Season sparklines with a band

Two small trend charts, MIN and USG, for all his games of the season: a faint dot for each game, a rolling line, and the band of the normal range. The newest game is at the right. This is decision 2 of [2026-10-29](player-profile-design-2026-10-29.md), which the card never drew.

- **Data:** the minutes and usage of each game of the season. The player file does not hold them. `players/role.py` must add them from `data/box_scores.csv`. The agent estimates about 2 numbers a game for each player, so the file size grows. Measure it before a build.
- **Files:** `players/role.py`, `players/page.py` (the file), `core/profile_role.py` or a new `core/card_trend.py`, `core/profile.py` (`FILLS`), `DESIGN.md`, tests. If the usage sparkline replaces the usage bars of Value, `core/card_value.py` changes too.
- **Size:** large. About 2 to 3 issues.
- **Phone:** fair. 60 games at 360 px is about 5 px a game. The line reads well. A tap on one game is hard.
- **Trade-offs:** it shows the full shape, and a change of role mid-season is plain. It needs height. On 2026-12-06, the owner chose the rotation lanes over a minutes chart, and removed usage from Role (#274). A sparkline in Role partly reverses that choice. A sparkline in place of the Value usage bars reverses the usage bars of #281.

### 4. Slope arrow

An arrow in the Role head from the slope of a line fit to the minutes of the last 10 games, for example "MIN ↗ +0.5 a game". The same for usage.

- **Data:** the last 10 minutes and usage values exist in the player file. The slope can be computed in the JS.
- **Files:** `core/profile_role.py`, `DESIGN.md`, tests.
- **Size:** small.
- **Phone:** good.
- **Trade-offs:** a slope over 10 games is noisy. One blowout or one foul-out game can turn it. It is harder to explain than "last 5 against season". The 2026-10-29 page puts change-point detection off until about 20 games. A slope is a weaker form of the same idea. The agent does not recommend it alone.

## Recommendation

Build option 1 first. It is small, it uses data that exists, and it puts the minutes and usage trend in Role with a reference (the season). It reverses no owner decision if it uses ink and arrows, not red and blue. Use one window for the chips, the Why line and the Minutes signal text, so that "now" means one thing on the card.

Then show the owner a sample of option 2 with real data. Option 2 draws the band of 2026-10-29 and costs little height. Keep option 3 as a sample only, because it costs the most height and partly reverses the choices of 2026-12-06.

## Open on 2026-12-27

- The owner has not chosen an option.
- The color of the chips (ink, or red and blue) is an owner choice.
- No option has a sample with real data, because Python could not run on 2026-12-27.

## Owner direction and samples (2026-12-27)

- On 2026-12-27, the owner proposed two changes: put the minutes stints end to end with no off-floor gaps, so the bars show the trend, and color the usage bars when usage rises well above normal. The owner was not sure that 1 SD is the right cutoff.
- The chief of staff added: a normal-range band and a season tick behind the minutes bars, a fixed 0 to 48 scale, DNP slots, a 4th-quarter shade, a usage baseline that leaves out the games shown, a 15-minute gate, a mark for drops too, and one role-change color that is not hot red or cold blue.
- On 2026-12-27, an agent built the samples A0 to A2 (minutes) and B1 to B4 (usage) in the untracked file `.impeccable/review/role-trend-compare.html`, with Coby White, Craig Porter Jr. and Jalen Suggs. Its color pick was a new amber token, #c27c0e light and #f0a531 dark. That token is not in `DESIGN.md`.
- The agent's count over 305 players and 6,987 games of 15 minutes or more (each game against the mean and SD of the player's other games): 1 SD flagged 16.9% above and 16.9% below. 1.5 SD flagged 8.7% above and 7.2% below. 2 SD flagged 3.8% above and 2.6% below.
- Caveats from the agent: a bench player who rises can have only a few baseline games of 15 minutes or more, and box-score usage in a short game is extreme (51.9% in 3 minutes).
- No owner pick yet as of 2026-12-27.

## Owner decisions later on 2026-12-27

- The owner chose green (the A0 Q1 color, `lab-q1`) for a game at 1.5 SD or more above the baseline, and amber for 1.5 SD or more below. This supersedes the single amber of the first samples.
- The owner asked why Suggs's 12/23 usage bar (17%) was strong green. The 3-game average (33, 29 and 17, so 26.3%) was above the top of his range (25.9%), so the rolling rule tinted a game that was below his baseline. The owner chose fix 1: each bar is colored only by its own game, and the 3-game signal is a thin strip beside or under the run of games. It never tints a bar.
- The owner asked to see whole profile pages. The agent rebuilt the sample from the local build `output/players/index.html` of 2026-12-26 (the same build as gh-pages `ffb4d19`), with A1 and A2 for each of the 3 players.
- Open as of 2026-12-27: A1 or A2. A green that is the Q1 color can read as "first quarter". Coby White gets green on 7 of 10 games while his trend falls, because his baseline from earlier games is 22.4 minutes.

## Rolling baseline (2026-12-27)

- The owner said that the 7 green bars of Coby White under the season baseline were "very misleading" and asked for a smaller window than the season.
- The sample now compares each game with the average of the N games he played before it (N = 10 or 20, a switch on the page). The SD stays the season SD with the shown games left out. 1.5 SD, green above, amber below. The 3-game strip uses the same rolling average.
- The agent's counts (green / amber of 10 shown games, minutes): White 1 / 1 at N = 10 and 5 / 1 at N = 20. At N = 10 his last game (13 minutes) is amber, so his fall reads as a fall. At N = 20 the window reaches back to his lower early-season minutes.
- Data finding: the box score gave Suggs 35 minutes on 12/23, but the rotation stints of the card gave 38.6. Such gaps can move a game across the 1.5 SD line. The source of the gap was not checked.
- No owner pick of N or of A1/A2 as of 2026-12-27.
- Later on 2026-12-27, the owner said "lets get rid of the bold underlines". The chief of staff read this as the 3-game strips, and the agent removed them. This supersedes fix 1's strip: the sample has no 3-game signal. Each bar is colored only by its own game against the rolling average.
- Later on 2026-12-27, the owner chose A2 with a 10-game window, and asked for an Impeccable polish. The chief of staff opened issue #318 and started a builder in a worktree. The builder runs the tests with the system Python 3.11 because of the `_ctypes` block (see [Environment gaps](environment-gaps.md)).
- On 2026-12-27, the builder opened PR #319 for #318 (head `6fbc01c`, CI green, not merged). Its report: the minutes source is the box score. The Suggs gap came from `rotation_log.csv`, which had 7 Orlando players on the floor for the whole 2nd quarter of the 12/23 game, because the play-by-play missed substitutions. Of 10,056 player games in both sources, 32 differed by more than 1 minute. The builder kept the close-game squares, the "5F"/"6F" marks, and the 4th-quarter, OT and garbage-time parts of each column. It dropped the stint clock, the quarter colors, the foul times and the "N of 5 min" text.
- Open as of 2026-12-27: on a phone, Categories sits between Role and Value, so the minutes columns line up over the usage columns only at 800 px and wider. The rotation log error can also affect the other uses of the log (for example the close-game count). No issue for it yet.
