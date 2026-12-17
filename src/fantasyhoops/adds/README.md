# adds

The weekly adds planner. A planning run reads your Yahoo league, plans the adds of the fantasy week and writes the Adds plan and Free agents pages. The guide is [docs/adds/README.md](../../../docs/adds/README.md).

## Contents

| Entry | Purpose |
| --- | --- |
| [`__init__.py`](__init__.py) | Marks the adds subpackage. |
| [`blend.py`](blend.py) | Blended value of a free agent: his projected line moved toward his recent line. |
| [`cache.py`](cache.py) | The same-day cache of Yahoo pages, in `output/adds/cache/`. |
| [`drops.py`](drops.py) | The core list, the stream spots and the drops. |
| [`grid.py`](grid.py) | The text and the links of the team plan adds. |
| [`lists.py`](lists.py) | The free-agent list reads of one planning run. |
| [`matchup.py`](matchup.py) | Matchup weights from the state of the current matchup. |
| [`name_check.py`](name_check.py) | Checks the name match between the projections and the ESPN names. |
| [`page.py`](page.py) | Renders the Adds plan page and the Free agents page. |
| [`plan.py`](plan.py) | Entry point of the planner: one planning run. |
| [`planner.py`](planner.py) | The shared types and the team ranking of the planner. |
| [`readers.py`](readers.py) | Readers for the Yahoo league pages: HTML in, data out. |
| [`rest.py`](rest.py) | Rest risk on back-to-backs in the planning window. |
| [`role_up.py`](role_up.py) | Marks free agents who can get more minutes when a starter is absent. |
| [`roles.py`](roles.py) | The role of each free agent from the rotation log. |
| [`roster.py`](roster.py) | The data of the Roster page at the end of a planning run. |
| [`session.py`](session.py) | The Yahoo session in Microsoft Edge with the saved sign-in. |
| [`skyline_plan.py`](skyline_plan.py) | The Schedule Skyline of the Adds plan page. |
| [`slots.py`](slots.py) | Open starting slots on each day of the planning window. |
| [`team_plan.py`](team_plan.py) | The team plan: the adds of the week as NBA teams and open slots. |
| [`teams.py`](teams.py) | Yahoo NBA team codes and their ESPN codes. |
| [`timing.py`](timing.py) | The run time of each step of a planning run. |
| [`trends.py`](trends.py) | The add trend of each free agent across all Yahoo leagues. |
| [`value.py`](value.py) | The per-game value of a Yahoo stat line. |
| [`week_file.py`](week_file.py) | The week file: the adds that the runs of one fantasy week recommended. |
| [`win_chance.py`](win_chance.py) | The win chance columns of the Free agents page. |
