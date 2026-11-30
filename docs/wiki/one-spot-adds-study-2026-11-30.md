# One-spot adds study of 2026-11-30

On 2026-11-30, the owner asked how to use 5 adds through one stream spot in week 7 (Mon 11/30 to Sun 12/13, 14 days), and why the plan of that day had no add on Mon 11/30. An agent answered with the planner's own functions. It changed no files. The study script was in the session scratchpad and was not kept.

## Why Monday had no add

- As of `mccomark21/fantasy-hoops-lab@6cfb06d`, `src/fantasyhoops/adds/slots.py:36-39` starts the window at `max(today, week.start)`, so Mon 11/30 was in the window. It was not a bug.
- On Mon 11/30, C was the only open slot, and none of the 3 stream holders (Joe, Buzelis, D. White) can play C. A Monday add bought 1 C game on a night that was not light. With 3 spots, the search spent the 5 adds on better days. With 1 spot, the same search put add 1 on Mon 11/30 (HOU C).

## Result

| Plan | Team starts | Gain |
|---|---|---|
| No adds | 38 | 0 |
| 3 spots, 5 adds (the plan of that day; drops Joe and D. White) | 47 | +9 |
| 1 spot, 5 adds (drops Joe) | 46 | +8 |
| 1 spot, 1 add (CHI C on Tue 12/1, held) | 42 | +4 |

- The one-spot plan: Mon 11/30 C HOU (2 starts); Thu 12/3 Util POR (2); Sun 12/6 Util, 14 teams (1); Mon 12/7 C CHA/GS/MIA (3); Sun 12/13 C, 8 teams (1).
- Add 1 bought +4 starts. Adds 2 to 5 bought +1 each.
- By the [hold vs stream study](hold-vs-stream-study-2026-11-24.md), a held free agent needs about 1.8 times a streamer's value to match the full churn. No such free agent was available.

## Limits

- Yahoo same-day adds were not checked against the live league. The HOU add counts only before the 7:30 PM ET tip.
- The schedule had no NBA Cup knockout games (0 games on 12/8, 12/9 and 12/11). Both plans change when they are added.
- Starts were counted without player value.

## Follow-ups (not filed as issues)

- `add_delay_days = 0` in `config.toml:70` is not read by any code in `src/` as of `6cfb06d`. The planner always assumes same-day adds and does not check tip times.
- The planner has no setting to show a one-spot plan on the adds page.

## Blank Monday on the page, and PR #262

- On 2026-11-30, Claude set `[adds] stream_spots = 1` in the local `config.toml` (not committed as of `ae9ed3e`) and published the adds page. The planner printed the Mon 11/30 HOU add, but the page showed Mon 11/30 blank.
- Cause: the Skyline ladder had rungs 1 to `[skyline] max_adds` (4). The saved 5-add plan was drawn only when a rung had n = adds left, so with 5 adds left it was never drawn. Each smaller plan had no Monday add.
- PR #262 (merged by the owner as `ae9ed3e`) puts the saved plan on the last rung, with its true add count ("5 ADDS"). The Bluesky post does not change. Claude published the page again after the merge.
- On 2026-11-30, the owner said "keep it to 1 for now". The value stays in the local `config.toml` only; it is not committed.
