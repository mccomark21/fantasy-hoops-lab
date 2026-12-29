# Project wiki

This wiki records the history and the decisions of Fantasy Hoops Lab. It does not explain how a tool works. For a tool, read `docs/<tool>/README.md`. For the shared terms, read the [glossary](../glossary.md).

Each page records dated facts. A claim about code cites a commit as `mccomark21/fantasy-hoops-lab@<sha>`.

## Projects

- [Run of 2026-12-28](run-2026-12-28.md): the run to complete #318 and #312 (PRs #319 and #315), the owner merge rule for that run, and the `.python-version` pin.
- [Run of 2026-12-16](run-2026-12-16.md): the run to complete #290 to #294 and PRs #297, #298 and #300, with the owner merge rule for that run.
- [Category balance of 2026-12-13](category-balance-2026-12-13.md): the owner losing REB, STL and BLK, why Val leans to PTS and AST, the position and category-group numbers, the team against the league, and the team-aware value proposal.
- [Categories and Luck panel of 2026-12-07](categories-luck-panel-2026-12-07.md): the three samples, the owner choice of sample A, and the ESPN and NBA.com differences.
- [Player card redesign of 2026-12-06](player-card-redesign-2026-12-06.md): the rotation lanes, the tier bars, red for hot and blue for cold, the foul file and the new `closed` rule (PRs #282 to #284, #286 and #287), with the owner decisions and the open follow-ups.

- [Hold vs stream study of 2026-11-24](hold-vs-stream-study-2026-11-24.md): when a player of rank 65 to 100 is worth his spot, the break-even games, the diminishing returns of each stream spot with 5 adds, and a verdict for each owner player.

- [Run of 2026-11-20](run-2026-11-20.md): the ticket pipeline run that merged #252, #254, #255 and #253 (PRs #257 to #260), the owner decisions on the luck sample and the AST/REB/3PM target, and the open follow-ups.
- [NBA hustle and tracking stats of 2026-11-18](nba-stats-2026-11-18.md): the sample of NBA.com hustle and tracking stats, the owner decisions, and issues #251 to #255. On 2026-11-18, the luck plan replaced the signal issues (#252 to #255 rewritten), and the collector scope became 5 tables (Advanced and Defense dropped, basic stats added).
- [NBA metrics inventory of 2026-11-18](nba-metrics-inventory-2026-11-18.md): each column of `data/nba_stats.csv` with its unit, tag and correlation with the categories, the role-change columns and the due-for-more tables.
- [Trade fit notes of 2026-11-13](trade-fit-notes-2026-11-13.md): the owner request of 2026-11-13 for trade suggestions outside the playoff core with a fit note for each, the four recommendations the owner accepted, PR #247 (open on 2026-11-15), the live run of 2026-11-15 and the open follow-ups.
- [Run of 2026-10-30](run-2026-10-30.md): the session of 2026-10-30 (player pop-up, font fix PR #195, the ticket pipeline wave plan for #181 to #194).
- [Trade tool build](trade-tool-build.md): the builds of #148 and #150 to #153 (PRs #154 to #158), the edge states of #153 and its live run of 2026-10-29.
- [Run of 2026-10-28](run-2026-10-28.md): the session of 2026-10-28 that merged PR #121 (closes #116) as `e740820`, with its follow-ups.
- [Home page sample of 2026-10-27](home-page-sample-2026-10-27.md): the Impeccable home-page work of the evening of 2026-10-27 (surface brief, 5 candidate mocks, Card Back picked over Center-Hung, static samples), not approved and not committed as of 2026-10-28.
- [Run of 2026-10-27](run-2026-10-27.md): the session of 2026-10-27 that closed #94, #95, #101, #104, #107, #108, #110 and #111, made the repo public and turned on Pages, with the state at the shutdown and the next steps.
- [Run of 2026-10-26](run-2026-10-26.md): the planning run speed work of 2026-10-26 (#85 to #103), the open risk of a 5-add full week, and the next steps at the end of that day.
- [Adds planner build](adds-planner-build.md): the history of epic #42 and sub-issues #43 to #53, and the state of PR #54 on 2026-10-21.
- [Run of issues #59 to #65](run-issues-59-to-65.md): the owner decisions of 2026-10-21 for the build of #59 to #65 (rotation log layout, merges, open questions, order).
- [Run of issues #73 to #76](run-issues-73-to-76.md): the owner decisions of 2026-10-21 for #73 to #76 (features must show on the page, sample first for #75).
- [Review of issue #85](review-issue-85.md): the review of 2026-10-26 of #85 (time each step of a planning run), the defaults the owner accepted, the additions in the rewrite, and the build and merge of PR #86 (`131fdc0`).
- [Planning run timings](planning-run-timings.md): the step times of the first two live planning runs with timers on 2026-10-26, the crash of the first run on a non-UTF-8 stdout, and the equal counts of the schedule and aggressive searches.
- [Yahoo reads study](yahoo-reads-study.md): the study of 2026-10-26 of the Yahoo reads step by three agents (page depth, the two views, page loads), with a correction of a claim about page depth.

- [Basketball Monster terms of 2026-11-18](bbm-terms-2026-11-18.md): the BBM terms forbid scraping and republishing; the page map and the `.auth/bbm` sign-in; the owner decision of 2026-12-16 to read the page with Playwright (#301).

## Ideas

- [Role trend options of 2026-12-27](role-trend-options-2026-12-27.md): the owner question of 2026-12-27 on minutes and usage trends in the player card, why the Role and Value quadrants hide them, 4 options (trend chips, now-vs-season rows, season sparklines, slope arrow) and the recommendation of chips first.
- [Player pop-up of 2026-10-30](player-profile-design-2026-10-30-popup.md): the owner decision of 2026-10-30 to open the player profile as a modal from Roster, Free agents and Trade, with the `/players/` page kept.
- [Playoffs page design of 2026-11-01](playoffs-page-design-2026-11-01.md): the grilling session of 2026-11-01 for a `/playoffs/` sandbox of the playoff core.
- [Rankings across pages of 2026-11-01](rankings-across-pages-2026-11-01.md): the four numbers that rank players, the three core rules, two bugs and the proposed fixes.
- [Player profile design of 2026-10-29](player-profile-design-2026-10-29.md): the grilling session of 2026-10-29 for a `/players/` page (trends with bands, competitive minutes, category percentiles, signals), the 10 owner decisions and the sample-first plan.
- [About home page of 2026-10-29](about-home-page-2026-10-29.md): the owner request for a Home page with an about section and a page guide; Roster moves to /roster/.
- [README rewrite of 2026-10-29](readme-rewrite-2026-10-29.md): the owner request for a welcoming README with the logo and screenshots, and its order after the joint publish.
- [Site icon of 2026-10-29](site-icon-2026-10-29.md): the icon prototype rounds of 2026-10-29, the pick of A2 and issue #166.
- [Free agents page of 2026-10-29](free-agents-page-2026-10-29.md): the owner decisions of 2026-10-29 to move Free agents, Waiver players and Role-up to a `/free-agents/` tab.
- [Trade tool design of 2026-10-28](trade-tool-design-2026-10-28.md): the grilling session of 2026-10-28 for a trade tool tab, the 13 owner decisions and the next steps.

- [Bluesky streaming posts](bluesky-streaming-posts.md) (paused on 2026-10-26, resumed on 2026-11-04): the owner idea of 2026-10-26 for weekly streaming images on Bluesky, the owner decisions, and the studies of that day (feasibility, sources without login, an availability estimate, platform defaults, general ranks, terms-safe sources, an own projection check), and the owner decision on the terms question.

- [One-spot adds study of 2026-11-30](one-spot-adds-study-2026-11-30.md): 5 adds through one spot in the 14-day week 7, why Monday had no add, hold vs churn.
- [Table squish of 2026-11-30](table-squish-2026-11-30.md): the 14-day week squished the free-agent table; the shared scroll box of PR #261.

## Decisions

- [Schedule map of 2026-11-04](schedule-map-2026-11-04.md): the owner decisions of 2026-11-04 for the adds page redesign (one data source for the adds page and a Monday Bluesky image, a schedule map with weight on light nights, a scoped "Poster" mode), and the four-concept compare page as the next step. On 2026-11-05, the build of #235 to #238 (PRs #241 to #244) and the owner decisions on the top-to-bottom phone and post layout, the Mahhhk Draft tag and the long weeks.

- [Team plan of 2026-10-28](team-plan-2026-10-28.md): the owner decision to recommend teams and positions, not players (#140), the prototype rounds and the approved C3 week grid.

- [Architecture refactors of 2026-10-28](architecture-refactors-2026-10-28.md): the 7 refactor issues #127 to #133 from the architecture scan, the owner decisions, the waves, 6 merges (#131 closed as not planned) and the lessons of the run.

- [Adds build decisions](adds-build-decisions.md): the decisions of 2026-10-20 in the adds build (aggressive score, NA and suspended players, next week on the last day, 3 stream spots), with links to the guide.
- [Page redesign kept](decision-page-redesign-kept.md): on 2026-10-21, the owner kept the plan page redesign of `a73ee76`, which changed the scope of #52.
- [Owner follow-ups on #45, #46 and #49](decision-owner-follow-ups.md): on 2026-10-21, these tickets closed with two kinds of owner step left (live-run checks and the core list).
- [Owner merges PR #54](decision-owner-merges-pr-54.md): on 2026-10-21, the owner decided that the owner merges PR #54. An agent does not merge it.
- [The pr-flow skill](decision-pr-flow-skill.md): on 2026-10-21, a user-level skill for builder, reviewer and merger roles, made from the problems of the runs of #59 to #76.
- [Wiki location](decision-wiki-location.md): on 2026-10-21, the owner put the wiki in `docs/wiki/`.
- [Site redesign of 2026-10-27](decision-site-redesign-2026-10-27.md): on 2026-10-27, the Impeccable setup, the critique of the adds page (21/40), the owner decisions (GitHub Pages, keep three plan rows) and issues #114 to #118.
- [Push wiki commits](decision-push-wiki-commits.md): on 2026-10-26, the owner allowed the chief of staff to push commits that change only `docs/wiki/` to `main` without asking.

## Recurring problems

- [Ticket workflow](ticket-workflow.md): how the project closed tickets, and how the #42 build skipped the per-ticket PRs and comments.

## Environment

- [Environment gaps](environment-gaps.md): dated observations of missing standards, CI checks and agent docs.
