# core

Code that more than one tool uses. Code here does not import from a tool subpackage.

## Contents

| Entry | Purpose |
| --- | --- |
| [`fonts/`](fonts/) | The Archivo font files and their license, for the site pages. |
| [`icons/`](icons/README.md) | The site icons and the share card. |
| [`__init__.py`](__init__.py) | Marks the core subpackage. |
| [`card_cats.py`](card_cats.py) | The Categories and Luck quadrant of the player card. |
| [`card_value.py`](card_value.py) | The Value quadrant of the player card in the browser. |
| [`categories.py`](categories.py) | The head-to-head categories of the league, from `config.toml`. |
| [`chart.py`](chart.py) | The shared chart style of the site: CSS, SVG helpers and checks. |
| [`common.py`](common.py) | Paths, config, playoff week names and name helpers. |
| [`console.py`](console.py) | Sets up terminal output at the start of each command. |
| [`home.py`](home.py) | The Home page of the site. |
| [`identity.py`](identity.py) | Links each projection player to his ESPN team and his Yahoo row. |
| [`lineup.py`](lineup.py) | The daily lineup and the rules of the playoff lineup fit. |
| [`playoff_chance.py`](playoff_chance.py) | The playoff win chance of a trade or of an add and drop. |
| [`profile.py`](profile.py) | The shared player card and player modal of the site. |
| [`profile_role.py`](profile_role.py) | The Role quadrant of the player card: the minutes columns. |
| [`publish.py`](publish.py) | Publishes the site to GitHub Pages and makes the shell of each page. |
| [`role_flags.py`](role_flags.py) | The starter flag and the closer flag of a player. |
| [`roster.py`](roster.py) | The Roster page of the site. |
| [`rotation.py`](rotation.py) | Reads the rotation log: starts, minutes and closes of each game. |
| [`schedule.py`](schedule.py) | Playoff schedule: games, quality games and schedule score of each NBA team. |
| [`season_value.py`](season_value.py) | Season value of a player, from his Basketball Monster projection. |
| [`skyline.py`](skyline.py) | Schedule Skyline: the facts of one fantasy week of the NBA schedule. |
| [`skyline_svg.py`](skyline_svg.py) | Schedule Skyline: the SVG of one week. |
| [`starts.js`](starts.js) | The shared lineup-and-starts engine of the browser. |
| [`team_value.py`](team_value.py) | Matchup win chance of two teams, and a playoff mode. |
| [`tokens.py`](tokens.py) | The design tokens of the site: colors and font. |
| [`valuation.py`](valuation.py) | Player value from per-game category stats and `config.toml`. |
| [`weeks.py`](weeks.py) | The calendar of the fantasy weeks of the league. |
