# Categories and Luck panel of 2026-12-07

On 2026-12-07, the owner asked to combine the Categories and Luck panels of the player card, and to see three samples first.

## Samples

- A, spread and expected: box plots in real stats, the expected value on the same axis, and a luck strip in SD.
- B, percentile bars: one pool percentile scale, with the grammar of the Value tier bars.
- C, luck map: luck against percentile, with a table below.

## Owner decision of 2026-12-07

- The owner chose A. The chief of staff recommended B. The agent that built the samples recommended A.

## Agent choices that the owner saw in the samples

- The average dot is ink, because blue means cold in this panel.
- A category that is ready for luck shows the NBA.com average. A note gives the ESPN average when the two differ.

## Facts found on the data of 2026-12-07

- `luck.rows[].act` and `cats.rows[].avg` differed in 188 category rows. 89 of them were ready for luck.
- 9 players with luck had different game counts in ESPN and NBA.com. The review found this, not the builder.

## Lessons

- The brief said that `act` equals `avg`, from a check of two players. The builder found that this was wrong.
- An agent ran a script of another session from the shared `/tmp` folder. The script failed before it wrote a file. Use a scratch folder of the session.

## Merge and publish

On 2026-12-07, the owner asked to ship the panel and to refresh the site. PR #288 merged as `mccomark21/fantasy-hoops-lab@fbf35bc`, and the publish of that day included it. The release PR #285 stayed with the owner.

## Open on 2026-12-07

- 6 tests of `tests/adds/test_plan.py` failed on a machine with the real `data/` folder, at `499536c` and with the change of #288. Their test config has no `rotation` section, but the code under test read the real data. CI has no `data/`, so it passed.
- `docs/images/players.png` showed the old card until the next publish.
- The sample page and its source are untracked, in `.impeccable/review/` (`cats-luck-combined.html`, `cats-luck-source/`).

## Update on 2026-12-07

PR #289 fixed the 6 tests. It merged as `mccomark21/fantasy-hoops-lab@c6dee2f`.

Related: [Player card redesign of 2026-12-06](player-card-redesign-2026-12-06.md). This work answers its open item on the small text of Categories and Luck at 390px.
