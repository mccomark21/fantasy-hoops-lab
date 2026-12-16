# Download scripts

## Basketball Monster projections

`fantasyhoops.fetch.bbm` reads the Basketball Monster (BBM) projections page (Members > Projections, rest of season) with Playwright (#301). The refresh run runs it as step 1. To run it by itself, run `python -m fantasyhoops.fetch.bbm` from the repo root.

The script opens Microsoft Edge with the saved sign-in in `.auth/bbm/`. When the session has expired, an Edge window opens. Sign in by hand in that window within 5 minutes.

Before the read, the script clears each row filter of the page: All Players, All Teams, all positions, no status and no box score tag. It also shows Total Stats. After the read, it puts the original filters back. The projection source stays as you set it on the page.

| File | Contents |
| --- | --- |
| `data/Projections_<YYYY-MM-DD>.csv` | The columns of the BBM export, one row for each player. A second run on the same day replaces the file of that day. |
| The `[risk]` file of `config.toml` (`data/projection_risk.csv`) | `name`, `team`, `conf`, `inj_risk`, `b2b` (rest-of-season back-to-backs) and `rests_b2b` (1 when the page shows the bed icon). The name is the Yahoo name of `data/name_overrides.csv`, if it has one. |

The page has no made field goals, no made free throws and no rebound split. The script calculates made free throws from the attempts and the percentage. It calculates made field goals (1 decimal) from the points, so the points stay the same as on the page. All rebounds go in `defensive_rebounds`, and `offensive_rebounds` is 0. The columns `threes_attempted`, `fouls`, `technicals`, `double_doubles`, `triple_doubles` and `comments` are empty. No tool reads them.

The script writes no file when the table has fewer than 400 players. Then the last good files stay.

The script reads the page and not the CSV or Excel export, by owner decision of 2026-12-16. The BBM terms forbid scraping. See the [wiki](../wiki/bbm-terms-2026-11-18.md).

# NBA.com stats collector

`fantasyhoops.fetch.nba_stats` downloads the hustle and tracking stats of a season from stats.nba.com (#251, #252). The luck module (#254) uses the makes and chances columns. The Luck page (`/luck/`) shows the result.

## Usage

The refresh run runs the collector as step 4. To run it by itself, run it from the repo root:

```sh
python -m fantasyhoops.fetch.nba_stats                    # The current season: data/nba_stats.csv and a dated copy
python -m fantasyhoops.fetch.nba_stats --season 2025-26   # A past season: data/nba_stats_2025-26.csv
```

`--out PATH` writes the output file to another path. The dated copy then goes in the `nba_stats/` folder next to that path.

The current season comes from `[league] espn_season` in `config.toml`. ESPN uses the year that the season ends, so `espn_season = 2027` gives the NBA.com season `2026-27`.

## Files

| File | Contents |
| --- | --- |
| `data/nba_stats.csv` | The current season. One row for each player that NBA.com lists. |
| `data/nba_stats/<YYYY-MM-DD>.csv` | A dated copy of `data/nba_stats.csv`. A second run on the same day replaces the copy of that day. |
| `data/nba_stats_<season>.csv` | A past season, for example `data/nba_stats_2025-26.csv`. A past season gets no dated copy. Collect 2025-26 one time. |

The collector writes no file when a request fails. Then the last good file stays. The refresh run prints the failure and continues with the next step.

## Tables

The collector reads 5 league-wide tables with the `nba_api` package, one request for each table. All stats are season totals, not per game. The table label is the prefix of its columns.

| Label | NBA.com table | Columns that the work uses |
| --- | --- | --- |
| `base` | `LeagueDashPlayerStats`, Base | STL, BLK, AST, REB, 3PM, 3PA |
| `hustle` | `LeagueHustleStatsPlayer` | Deflections, contested 2-point shots |
| `pass` | `LeagueDashPtStats`, Passing | Potential assists |
| `reb` | `LeagueDashPtStats`, Rebounding | Rebound chances |
| `touch` | `LeagueDashPtStats`, Possessions | Touches, time of possession. Kept for later role-change work. |

The owner chose these 5 tables on 2026-11-18. See the table decision in the [wiki](../wiki/nba-stats-2026-11-18.md).

## Columns

The first 16 columns are the same in each file:

| Column | Contents |
| --- | --- |
| `nba_id` | The NBA.com player id |
| `name`, `name_key`, `team` | The player name, the name for matching across sources, and the team |
| `gp` | Games played |
| `season` | The NBA.com season, for example `2025-26` |
| `stl_makes`, `stl_chances` | Steals and deflections |
| `blk_makes`, `blk_chances` | Blocks and contested 2-point shots |
| `ast_makes`, `ast_chances` | Assists and potential assists |
| `reb_makes`, `reb_chances` | Rebounds and rebound chances |
| `threes_makes`, `threes_chances` | 3-pointers made and 3-pointers attempted |

The category names are the keys of `[weights]` in `config.toml`. A makes column is a copy of a `base_` column. A chances column is a copy of a column of its table, for example `hustle_deflections`.

All other columns follow. Each column name is the table label and the NBA.com column name in lower case, for example `touch_time_of_poss`. The collector drops the id columns, the team record, the ranks and the work columns of each table.

A player who is missing from a table gets empty cells in the columns of that table. For example, on 2026-11-20, 6 of the 473 players had no hustle row.

## The rebound chances of the two seasons

On 2026-11-20, the league rate of rebounds for each rebound chance was 0.695 in 2025-26 and 0.543 in 2026-27. The other categories changed less. The check of #254 found that the rebounds for each minute did not change (0.190 in both seasons). The rebound chances for each minute went up from 0.273 to 0.352, in both the offensive and the defensive chances. NBA.com probably counts more rebound chances in 2026-27. The luck module (#254) multiplies each baseline rate by the league rate now / the league rate of 2025-26.

| Category | League rate 2025-26 | League rate 2026-27 (2026-11-20) |
| --- | --- | --- |
| STL | 0.484 | 0.475 |
| BLK | 0.193 | 0.218 |
| AST | 0.558 | 0.553 |
| REB | 0.695 | 0.543 |
| 3PM | 0.360 | 0.354 |

## Personal fouls

`python -m fantasyhoops.fetch.rotation` also writes `data/rotation_fouls.csv` (#277). The rows come from the ESPN game summary that the collector already downloads for the rotation log. The collector makes no added request.

The file has one row for each personal foul. Technical fouls do not count.

| Column | Contents |
| --- | --- |
| `game_id` | The ESPN event ID |
| `player_id`, `player` | The ESPN ID and the name of the player who made the foul |
| `period` | The period. 5 is the first overtime period. |
| `clock` | The time left in the period, as ESPN gives it: `8:11`, or `45.3` in the last minute |
| `sec` | The seconds from the start of the game, as `in_sec` and `out_sec` in the rotation log |
| `foul` | The foul number of the player in the game: 1 for his first foul |

A game has foul data if the file has one or more rows for it. A game with no rows has no foul data. It does not mean a game with no fouls.

Only the games that the collector adds from #277 on get foul data. `--box-scores` writes no fouls. `--rebuild` writes the fouls again only for the games that already have foul rows. If ESPN gives no fouls for such a game, `--rebuild` keeps the old rows and prints a message.

To read the fouls of a player in a game, call `player_fouls(read_fouls(), game_id, player_id)` from `core/rotation.py`. It gives `None` for no foul data and `[]` for no fouls.

The collector prints each player whose foul rows do not match the fouls on his box score. A new ESPN play type can cause this.
