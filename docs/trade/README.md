# Trade tool

## Goal

The trade tool finds trades with the other fantasy teams of the league. The page has a block for each player that you can trade, the highest Val first. Each block has the best deals for him: 1-for-1, 2-for-1 (give two, get one) or 2-for-2. The best deals raise your mean playoff win chance the most (weeks 19 to 21). See [Deals](#deals). The first design is in [docs/wiki/trade-tool-design-2026-10-28.md](../wiki/trade-tool-design-2026-10-28.md).

## Usage

```sh
python -m fantasyhoops.trade                # Read Yahoo, score the trades, write the page and publish it to /trade/.
python -m fantasyhoops.trade --no-publish   # Write output/trade/index.html. Do not publish.
python -m fantasyhoops.trade --no-cache     # Read each rostered page from Yahoo again.
python -m fantasyhoops.trade.reads          # The live check of the Yahoo reads (#148). It writes only the cache.
```

The run opens Edge with the saved Yahoo sign-in of the adds planner. It is its own command, not part of the planning run.

The terminal shows:

1. The page path.
2. The count of deals and the best deal, or "No trade of an offered player passed the filters."
3. The offered players and one line for each offered player with no deal. See [Offer list](#offer-list).
4. The publish line: the URL of the page, or "Publish: skipped (--no-publish)."
5. The warnings: no trade deadline, rows of the rostered list with no team link, your players with no value, names of the offer list that are not on your roster, and the players with no match in a data file. See [Edge states](#edge-states).

## Publish

The run publishes the page to `/trade/` of the site, for example `https://mccomark21.github.io/fantasy-hoops-lab/trade/`. GitHub can take a few minutes to show the new page.

1. The site menu has the tab "Trades" after "Adds plan" (`publish.TOOLS`, #151).
2. The trade run does not make the Roster page. Its publish keeps the `/roster/` folder, because `roster` is in `publish.TOOLS` (#172). Each publish writes the Home page at `/`.
3. The planning run of the adds planner keeps the `/trade/` folder, because `trade` is in `publish.TOOLS`.
4. Each page carries its own site menu. The Roster page and the adds page show the Trades tab after their next run.

## Kept set

The [Builder](#builder) uses the kept set. The deals do not. They use the playoff pool (see [Deals](#deals)). The playoff starts of a team in the builder count only its kept set:

1. Before a trade, the kept set is the top 8 players of the team by value (`[trade] kept`).
2. The untouchable players (`[trade] untouchable`) and the IL players are always in your kept set.
3. In a trade, the player you get takes the spot of the player you give. The builder does not rank the kept set again after the trade (Decision comment of 2026-10-28 on #150).
4. If the player you give is not in your kept set, the player you get takes the spot of your kept player with the lowest value who is not untouchable and not on IL (2026-11-13). That player leaves the kept set.
5. The partner side uses only the plain swap of item 3. If the partner gives a bench player, the starts of the partner show no change. The rostered list does not show the IL slots of a partner, so the starts of a partner are an estimate.

The kept set belongs to the trade tool. It does not change the `stream_spots` of the adds planner.

## Deals

`trade/win_rank.py` finds the deals (#293, #329). The page shows a block for each offered player, the highest Val first. An offered player has a block also when he has no deal.

### Win-chance rank

1. `core/playoff_chance.py` makes a board of the league from the reads of the run: your team page (with the IL slots) and the rostered list. The stat lines come from the newest projections file. The rank of each player is his rank by Val.
2. The playoff pool of a team is its best `[league] roster_spots` (10) players by Val, IL players included. The page names the players that you must cut when your IL players come back.
3. Each trade gets the change of your mean playoff win chance against the opponents of the baseline (see [Matchup win chance](#matchup-win-chance)), and the change of P(win all 3 weeks).
4. The rank: the change of your mean playoff win chance, then the change of P(win all 3 weeks).

### Search and filters

The search scores every 1-for-1, 2-for-1 and 2-for-2 trade with one other team that passes filters 1 to 4. So it finds a 2-for-2 trade with a half that fails alone. The filters:

1. You give only offered players (see [Offer list](#offer-list)). A player with no Val is not in a trade.
2. Each player you get has `[trade] min_week_games` (3) or more games in each playoff week.
3. Val limit: the Val you get minus the Val you give is at most `[trade] max_val_gain` (+1.0). The limit counts the whole trade, not each half. The owner set this limit on 2027-01-01 (#329). He set no limit for a Val loss, so the tool has none.
4. Roster rule: the healthy players you get are not more than the active players you give. So an IL player can go only as an extra player. An IL player has 2-for-1 deals only.
5. The trade raises your mean playoff win chance.
6. Clash rule: no untouchable player loses a start in a playoff week.
7. Fairness: the other team loses at most `[trade] fairness` (0.25) expected category wins in one matchup.

Filters 6 and 7 are slow. The run checks them in the order of the rank, and only until each block is full. So the page gives the count of the trades within the Val limit and the count that raise your win chance. It does not count the trades that pass all filters.

### Rows of a block

1. A block has at most `[trade] deals` (3) deals, the best first.
2. Each player you get is in one deal of a block, the best one for him. So the same trade cannot show two times in a block. The limit does not count the other blocks, so one player can be in many blocks.
3. A trade of two of your players can be in the blocks of both, because each block answers "what can I get for him" on its own.
4. A player with no deal gets one quiet line with the reason.

The trade builder can check any other trade.

### Roster spots in a 2-for-1

A 2-for-1 trade changes the size of both rosters. The tool makes these assumptions:

1. **Your side:** your open roster spot stays empty. It adds no win chance. It adds 0 to your Val gain, because Val 0 is the replacement free agent. So the deal can be better than the page shows, if you add a good free agent. The deal shows "Opens 1 roster spot". An IL player that you give opens no active spot.
2. **The other side:** the tool counts the active roster of each other team as full. So the team drops its player with the lowest Val, but not a player that it gets from you. The rule is `partner_drops()` of `trade/builder.py`, as in the trade builder. The win chance and the fairness limit use the roster after the drop. The deal shows "Drops <name>, est.".
3. The Val column does not count the drop of the other team.
4. The rostered list gives no IL slot for the other teams. So the drop is an estimate: the real team can have an open spot, or can drop a different player. An IL player who goes to the other team counts as a normal player there.

Columns: You (the change of your mean playoff win chance, in percentage points), All 3 (the change of P(win all 3 weeks)), Val (the Val you get minus the Val you give) and Them, exp. wins (the change of the expected category wins of the other team).

Limit: the rostered list gives no IL slot for the other teams. Each player you get counts as healthy, and the page cannot check the IL rule of the other team.

### Fit note

Under the players you get, a fit note tells you how they fit your playoff pool in the playoff weeks. For example "Conflict: starts 11 of 11 · Onyeka Okongwu −2".

1. "Fits" or "Conflict". A deal is a conflict if your total starts go down, if a player you keep loses starts, or if a player you get sits in some of his own games. Else it fits.
2. "starts N of M": the playoff starts and the playoff games of the players you get, in your playoff pool.
3. Each player you keep who loses starts, with the count.

The playoff starts use the Roster page rules: `core/roster.py` `lineup_fit()` on the days of `roster.playoff_days()`. The slots are `[league] slots` and one Util slot. The lineup order is the rank by Val (`SeasonValues.ranks()`), and a player with no season line goes last (#223). A rest night on a back-to-back (`rests_b2b` of the `[risk] file`) is not a game.

## Offer list

The `[trade] offer` list in `config.toml` names the players that you are willing to trade (#170). Edit the list through the season.

1. The suggestions give only the players on the list. The match uses `common.name_key()`.
2. An empty list offers each player who is not untouchable.
3. `untouchable` wins over `offer`. A player on both lists is never given.
4. A name on the list that is not on your roster gives a warning in the terminal and on the page.
5. The trade builder still allows any player who is not untouchable. The list limits only the suggestions.

The page shows a line above the blocks, for example "Offered: Rudy Gobert, Matas Buzelis, Coby White (config [trade] offer)." The names are in the order of the blocks. With an empty list, the line says "Offered: each player who is not untouchable (config [trade] offer is empty)."

A player with no deal has one of these reasons:

| Reason | Line | Where |
|---|---|---|
| He is untouchable and on the offer list. | "He is on the [trade] untouchable list, and untouchable wins over offer." | Under the "Offered" line |
| He has no Val. | "He has no Val, so the page cannot check the Val limit." | His block |
| None of his trades passes the filters. | "No deal raises your win chance and passes the filters." | His block |

The terminal prints a "No deal for <name>" line for each of them.

## Value

The value of each player on both sides is his Val: the Season value of `core/season_value.py` above the replacement free agent (#223). It is the Val of the Players, Free agents and Roster pages and of the Playoffs page. See [Val](../glossary.md). The blocks, the Val limit, the Val column, the kept set and the value band use it.

1. The run reads the season lines (`read_season_lines()`) and matches each player by `common.name_key()` of his Yahoo name, as the Players page does.
2. The replacement value comes from the player file of the planning run of the same day: `season_replacement` in the meta of `output/players/players.json` (`players/page.py` `read_season_replacement()`). So the Trades page Val equals the Players page Val. The `refresh` command runs the planning run before the trade run.
3. With no player file of the same day, the run uses the estimate of `adds/value.py` `season_replacement()` with no free agents: the player at rank 15 after the rostered pool.
4. The foot under the blocks and the terminal show the basis line of Val and the source of the replacement value. The basis line names the date of the projections file and warns when the file is older than `[season_value] stale_days` (7) days (#248). The note under the builder tables says "Val: the Season value per game, the Val of the Players page."
5. A player with no season line has no Val and is not in a trade. The page has no Pre column and no "no blend" mark.

## Matchup win chance

`core/team_value.py` (#292) gives the chance that one team beats another team in a head-to-head week. The Trades page (#293) and the Free agents page (#294) use it through `core/playoff_chance.py`.

The model:

- A weekly total is the sum of per-game line x starts of each player.
- A counting category has a normal weekly total. The variance is `[team_value] spread` x mean (2 for PTS, 1 for the other categories, as in `draft/matchups.py`). The chance to win is the normal CDF of the difference of the two means over the root of the summed variances.
- FG% and FT% (`[categories] ratios`): p = makes / attempts of the week. Var(p) = p(1 - p) / attempts.
- The lower total wins each category in `[categories] lower_wins` (TO).
- The matchup win chance is the chance to win `[categories] win_line` (5) or more of the 9 categories. A Poisson-binomial adds the chances of the categories.

Playoff mode:

1. Each team keeps its playoff pool: its best `[league] roster_spots` players by rank, IL players included.
2. `core/roster.py` `lineup_fit()` gives the starts of each player in each `[playoffs]` week, with the real schedule and the rests_b2b rule.
3. The opponents are the `[team_value] opponents` (7) other teams with the best baseline playoff win chance. The baseline chance of a team is its mean win chance against each other team.
4. The outlook gives the win chance for each week and opponent, the mean of these chances, and P(win all 3 weeks).
5. P(win all 3 weeks) is the product of the 3 weekly means. The model does not know the opponent of each round.
6. After a trade, both teams use their rosters after the trade. The opponent set stays the set of the baseline.

Games out (#310):

1. A player with the Yahoo status O, NA or SUSP misses the next `[team_value] games_out` (10) games of his NBA team, from the day of the run.
2. A player with the status OFS (Out for Season) misses all games.
3. All other statuses (for example GTD, DTD, Q and INJ) count in full.
4. `lineup_fit()` gives the player no game before his back day. A player who is back before the playoffs counts in full there.
5. The rule sits in `core/playoff_chance.py`, so the Trades page and the Free agents columns both use it.

Limits:

- The categories are independent. In real games, REB and BLK move together, and PTS and 3PM move together.
- The attempts of FG% and FT% are fixed. Only the makes vary.
- The per-game lines do not discount a player for missed games. The starts assume that each player plays each game of his NBA team, except a player who is out (games out, #310).
- The games-out estimate is one number for all players. The tool has no model for return dates. With 10 games, a player who is out today is back long before the playoffs, so his playoff win chance does not change.
- A tie in a category has no weight. The normal model gives a tie a chance of 0.
- `data/team_rosters.csv` marks IL players only on your team. The playoff pool of another team takes its best players by rank.

## Data

| Data | Source | Reader |
|---|---|---|
| Your roster and IL slots | Your Yahoo team page, from Edge | `adds/readers.py` `read_roster()` |
| The rostered list, projected view (next 7 days) | `players?status=T&...&stat1=S_PS7` | `trade/rostered.py` |
| The trade deadline ("Trade End Date") | The league settings page, `settings` | `trade/deadline.py` |
| The playoff days | `data/schedule.csv` (`python -m fantasyhoops.fetch.espn`) | `core/roster.py` `playoff_days()` |
| The season lines | The newest projections file (from the Basketball Monster projections page, `fetch/bbm.py`, #301), `data/schedule.csv`, `data/rosters.csv` and `data/name_overrides.csv` | `core/season_value.py` `read_season_lines()` |
| The replacement value | `output/players/players.json` of the planning run of the same day | `players/page.py` `read_season_replacement()` |
| The rest list | `[risk] file` | `trade/run.py` `read_risk()`, with the rules of `draft/rankings.py` `load_risk()` |

Without `data/schedule.csv`, the run stops with a message that names the file and the fetch command.

The rostered list reader:

1. Reads all pages of each view, until a page has no "Next 25" link.
2. Takes the fantasy team of a row from the team link (`/nba/<league>/<team ID>`), not from the team name. A team name can change during the season.
3. Reads the name, the NBA team, the positions and the status with `read_player()` of `adds/readers.py`.
4. Reads only the projected view in the trade run, because Val does not use the Yahoo stat lines (#223). The planning run reads the recent view too while `[adds] recent_skip_weight` allows it (`lists.skips_recent_view()`).

The trade run keeps the rows of your team too, for the names, teams and positions of your players. The live check (`trade.reads`) drops them.

The trade deadline reader finds the label "Trade End Date" on the league settings page and reads the first date after it. If the page has no such date, the run continues with no deadline, and a warning names the cached page.

The fixtures in `tests/trade/fixtures/` are hand-made in the shape of the Yahoo players table. They hold no names of managers.

## Page cache

The run keeps the rostered pages and the league settings page in the same-day cache, kind "rostered" (`output/adds/cache/rostered/<YYYY-MM-DD>/`). A second run on the same day reads these pages from the cache. The team page never goes through the cache, because your roster can change during the day. `--no-cache` reads each rostered page from Yahoo again and writes it over the cached page.

The page shows the read time of the rostered pages under the blocks, for example "Rosters: 16 pages from the cache of 2026-10-28 09:14." If a fix of a reader is necessary, use the cached pages.

## Run time

The run times its steps in `output/trade/timings.csv` with `adds/timing.py`: "Local files", "Yahoo reads" (with the sub-steps "settings", "team page" and "rostered list"), "Score" and "Page". After the trade deadline, the steps are "Local files", "Yahoo reads" (only "settings") and "Page". The `days`, `open_days` and `adds_left` columns stay empty, because the trade run has no planning window.

The targets: 15 seconds or less with a full cache, 60 seconds or less with no cache.

On 2026-12-16, the live run with the win-chance rank (#293) scored 1,204 trades (1-for-1 and 2-for-2) in 1.62 seconds ("Score"). The Yahoo reads took 20.79 seconds.

On 2027-01-01, the search of all three sizes (#329) scored 26,080 trades in 10.9 seconds ("Score"), against 2.0 seconds before. Both numbers come from a run on a copy of the cached data. The live runs of that day took 3.8 seconds for the Yahoo reads with a full cache. So a full run is at about the 15-second target. Most of the time goes to `PlayoffBoard.trade_gain()`, about 0.4 ms for each trade.

## Page

`trade/page.py` writes `output/trade/index.html` in the look that the owner picked on #149 (look 3). The page uses `publish.shell()`, the `lab-t` table and `band_style()`.

1. The header shows the trade deadline and the days to it, your playoff starts now and the time of the run.
2. The line of the offered players sits above the blocks.
3. A filter row of your players with a deal sits above the blocks. A press on a chip shows only the block of that player.
4. Each block starts with your player: the team band, his name, positions and Val. The highest Val is first. A player with no deal has only this line, in a smaller size, with the reason.
5. Each deal shows its size ("2-for-1"), the other player you give, the players you get, the partner team, the playoff starts of each week and the total, and the win-chance columns. In a 2-for-1, it shows your open spot and the drop of the other team.
6. Each week cell shows the new count, the change and a small bar. A blue row above the blocks shows your starts now.
7. Below 940px of content, a row list replaces the table. It has the same blocks. The row list has one column for each playoff week in `[playoffs] weeks` and one for the total, as the table does.
8. The line under the blocks starts with "Starts count your playoff pool:". It also tells you the meaning of "Fits" and "Conflict", and the limits.
9. The trade builder sits under the blocks. See [Builder](#builder).

## Builder

The trade builder sits under the blocks (#152). It computes a custom trade in the browser, for example 2-for-1, and shows its effect on both teams.

1. Pick one partner team. A new partner clears the players you get.
2. Pick the players you give and the players you get. The untouchable players cannot be given. The players that are not on the offer list can be given.
3. When you get more players than you give, pick your drops. The builder first picks your lowest value players. It never offers an untouchable player.
4. When you give more players than you get, your open spot stays empty: "1 open roster spot: a free agent can fill it."
   When you give a player who is not in your kept set, a player you get with no freed spot takes the spot of your lowest-value kept player who is not untouchable and not on IL. (2026-11-13)
5. When the partner gets more players than he gives, he drops his lowest value players that are not on IL. A player with no value goes first. He never drops a player that he gets in the trade. The page names each drop.
6. When you get more players than you give, the partner has an open spot, and the page says so.
7. A click on a deal (or on its size button) loads that trade into the builder. The deal shows as selected until you change the trade.
8. The builder counts the starts of the kept set (8 players). The deals count the playoff pool (10 players). So the starts of a loaded deal can differ in the builder. The page says so.

The result table shows both teams: the playoff starts of each week and the total, now and after the trade, and the value change.

- The kept set rule is the rule of [Kept set](#kept-set). The players that a team gives and drops leave its kept set. The players that it gets take the freed spots, the highest value first. A freed spot with no player stays empty.
- Your value change is sum(get) − sum(give) − sum(your drops). An open spot adds 0. A player with no value adds 0.
- The band verdict (in the band, below the band, above the band) shows only for equal counts. It compares the value sums.
- The partner rows are marked "est.", because the rostered list does not show the IL slots of a partner.
- The line under the result states the partner rule: "Est.: the partner starts are an estimate, because the rostered list does not show the IL slots of a partner." The line under the blocks ends with the same text.

Each deal shows the partner starts too, marked "Est.", under the partner name: the starts of each week and the total, before (first line) and after (second line). The row list on a phone shows the same numbers on one line.

The page inlines `core/starts.js` (the shared lineup-and-starts engine, #213) and `trade/trade_builder.js`, as the draft board does. `trade_builder.js` holds the kept set and the drop rules, and calls `scoreCore()` of `core/starts.js` with value = −rank. rank is the rank by Val, so the engine starts the players in Val order, the lineup order of the Roster page. `core/starts.js` has no trade code. `trade/builder.py` has the same rules in Python. `tests/trade/test_parity.py` runs both in Node and Python on random rosters and compares the starts, the drops, the open spots and the value changes.

## Edge states

The run handles these states (#153):

1. **After the trade deadline.** The run reads the league settings first. If today is after the trade deadline, the run does not read your team page or the rostered list. It writes and publishes a short `/trade/` page: "The trade deadline was <date>. Yahoo accepts no more trades this season." The header shows the deadline with "passed" and the time of the run. The Trades tab stays. On the deadline day, the run still suggests trades.
2. **No trade deadline.** If the league settings page has no "Trade End Date" with a date, the run continues. The terminal prints one warning, and the page shows the same warning under the header. The header shows "Not found".
3. **A player with no match in a data file.** The run matches the names with `common.name_key()`. A player with no season line gets no Val and no rank, and goes last in the lineup order. A player with no match in the `[risk] file` gets `rests_b2b` 0. For each file, the terminal prints one warning line with the names of both sides, and the page shows the same lines under the header. A line with 3 players or fewer names all of them, for example "Lost A and Lost B". A line with more players gives the count and the first 3 names, for example "11 players, such as A, B and C".
4. **Yahoo read failure.** If the run cannot read Yahoo (`YahooBlocked`, `PageNotReady`, or any Playwright timeout of a Yahoo read, for example the sign-in wait or a page load), the run stops with the error. It does not write or publish a page, so the last good page stays on the site.

The page header always shows the date and time of the run ("Made").

## Configuration

The `[trade]` section of `config.toml`:

| Key | Default | Meaning |
|---|---|---|
| `untouchable` | `["Cooper Flagg", "Paolo Banchero", "Kyrie Irving"]` | The players that the tool never offers. They are always in your kept set. |
| `offer` | `[]` | The players that the suggestions can give. An empty list offers each player who is not untouchable. See [Offer list](#offer-list). |
| `value_band` | `[0.95, 1.10]` | The value band of the player you get, as parts of the value you give. The builder and the Playoffs page use it. The deals do not (#293). |
| `min_week_games` | `3` | Each player you get has this number of games or more in each playoff week (#293). |
| `fairness` | `0.25` | The other team loses at most this number of expected category wins in one matchup (#293). |
| `max_val_gain` | `1.0` | Your Val gain in a deal, at most: the Val you get minus the Val you give (#329). |
| `deals` | `3` | The deals in each block, at most (#329). |
| `kept` | `8` | The players of a team that the playoff starts of the builder count. |

The section has no deadline value. The run reads the trade deadline from Yahoo.

## Terms

| Term | Meaning |
|---|---|
| Block | The part of the page for one of your players, with his best deals. |
| Deal | A trade that the page suggests: 1-for-1, 2-for-1 or 2-for-2. |
| Val gain | The Val you get minus the Val you give, for the whole trade. |
| Kept set | The players of a team that its playoff starts count in the builder. See [Kept set](#kept-set). |
| Playoff starts | The started games of a team in the playoff weeks, with the Roster page rules. |
| Value band | The range of values of the player you get, from the value you give. |
| Untouchable | A player that the tool never offers in a trade. |
| Partner | The other fantasy team of a trade. |
| Offered player | A player on your roster that the suggestions can give: on the `[trade] offer` list (or any player if the list is empty), and not untouchable. |
| Val | The Season value above the replacement free agent. See the [glossary](../glossary.md). |

## Decisions

- On 2026-10-28, the owner decided: the trade targets come from the rostered list, the tool is its own command, and the value is the blended value with the preseason value next to it (owner decisions 1, 2 and 13 of the design page).
- On 2026-10-28, the owner decided: the playoff starts count the top 8 players by value, with Flagg and the IL players always in.
- On 2026-10-28, the owner decided: the player you get takes the spot of the player you give in the kept set. This supersedes "the top 8 after the trade" (Decision comment on #150).
- On 2026-10-28, the owner picked look 3 of the prototype round (#149).
- On 2026-10-28, the owner decided: the trade deadline comes from the Yahoo league settings, not from a config value.
- On 2026-10-29, the owner decided: the page shows the partner starts, marked "est.", for the suggestions and for a custom trade (Decision comment on #152).
- On 2026-10-29, the builder of #152 made the build choices of the builder (Decision comment on #152).
- On 2026-10-29, the builder of #153 made the choices of the edge states (Decision comments on #153).
- On 2026-10-29, the owner decided: a config list `[trade] offer` limits the players that the suggestions give. The kept set rule does not change (#170). The builder of #170 made the choices of the reason lines (Decision comments on #170).
- On 2026-11-01, the owner decided: the Trades page ranks by the Season value, as the other pages do (#222, #223). The builder of #223 made the choices of the replacement value, the Pre column and the value band (Decision comments on #223).
- On 2027-01-01, the owner decided: the page starts from the players that the owner can trade, by Val. The sizes are 1-for-1, 2-for-1 and 2-for-2. The Val gain is at most +1.0 (#329). This replaces the decision of 2026-12-13 that Val does not filter. An agent made the other choices of the blocks (Decision comments on #329).
