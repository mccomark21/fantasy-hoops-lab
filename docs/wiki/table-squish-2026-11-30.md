# Table squish of 2026-11-30

On 2026-11-30, the owner reported that the columns of the Free agents table were "super squished horizontally".

## Cause

- Week 7 (Mon 11/30 to Sun 12/13) has 14 days, so the free-agent table had 14 day columns.
- As of `mccomark21/fantasy-hoops-lab@141c25a`, the table had no scroll box. `table.lab-t` had `width: 100%` in a 720 px sheet. The rule `.fa th.pl { overflow-wrap: anywhere; }` let the Player column shrink to 48 px at 1280 px. At 390 px, the page scrolled sideways.
- An agent checked the other generated pages at 1280 px and 390 px. Only the free-agent table had the fault. Tables that show only after a click were not checked.

## Fix

- PR #261 (branch `fix/table-squish`, commit `f5709cd`) adds a shared `.lab-scroll` box and a `scroll_table()` helper in `core/publish.py`. In the box, the name column is at least 120 px. Only the free-agent table uses it.
- Side effect: in a 7-day week on a 390 px phone, the table scrolls 31 px in its box.
- Guards: a static test (runs in CI) and a Playwright test of a 14-day week (skips without Chromium).
- The owner saw the compare page `.impeccable/review/table-squish-compare.html` and said "yes go ahead" to the push and PR on 2026-11-30.

## Follow-ups

- Tables in the player pop-up and closed sections were not checked.
- Other tables can use `scroll_table()` when they get wide columns.
