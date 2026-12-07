# Player card redesign of 2026-12-06

On 2026-12-06, the owner asked for a better Role panel and a better Value panel on the player card. The run merged 5 PRs and published the site that evening.

## PRs

| Issue | PR | Merge | Change |
| --- | --- | --- | --- |
| #278 | #282 | `mccomark21/fantasy-hoops-lab@0e982e0` | `closed` needs half of the last 5 minutes |
| #279 | #283 | `mccomark21/fantasy-hoops-lab@b686cf6` | Luck: red for hot, blue for cold |
| #277 | #284 | `mccomark21/fantasy-hoops-lab@c10d26f` | `data/rotation_fouls.csv` |
| #281 | #286 | `mccomark21/fantasy-hoops-lab@0eda9d6` | Value: tier bars |
| #280 | #287 | `mccomark21/fantasy-hoops-lab@d46b34b` | Role: rotation lanes |

## Owner decisions of 2026-12-06

- Rotation lanes replace the minutes glasses of #274. Each quarter has its own color. Foul numbers replace dots.
- The first Value sample (actual and expected dots) left the owner "fairly underwhelmed". It said too little about a top X player, and it did not include usage well. The owner chose the tier bars.
- Red means hot and blue means cold, in Value and in Luck.
- The collector saves fouls from now on. There is no backfill.
- The new `closed` rule applies to the adds plan too. The closer flag of 28 players changed on the data of that day.
- The owner let the chief of staff merge the PRs of this run after green CI and a clean review. The release PR #285 stayed with the owner.

## Agent choices that the owner did not choose

- A box row with 0 minutes is not a game played on the player card. On the data of 2026-12-06, this changed 17 header signals (#281).
- Early in a season, the ranks need 150 players. The minimum of 10 games falls to 5 at the lowest (#281).
- The Minutes and Projection gap warning chips are neutral too, not only Consistency (#279).

## Lessons

- Three rounds of samples with real data found the faults of the old `closed` rule before the build.
- Separate reviewers found two faults that the builders missed: a lost foul message (#284) and the 0-minute games (#286).
- A local edit in `config.toml` stopped `git pull`. `git pull --ff-only --autostash` kept the edit.

## Open on 2026-12-06

- The text of Categories and Luck is very small at 390px.
- `.impeccable/design.json` is older than `DESIGN.md`.
- The sample pages and their source are untracked, in `.impeccable/review/` (`role-lanes-value-*.html`, `v3-source/`).

Related: [Player profile design of 2026-10-29](player-profile-design-2026-10-29.md), [Player pop-up of 2026-10-30](player-profile-design-2026-10-30-popup.md).
