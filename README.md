<p align="center">
  <a href="https://mccomark21.github.io/fantasy-hoops-lab/">
    <img src="docs/images/logo.svg" alt="Fantasy Hoops Lab logo: a white basketball on a blue square" width="88">
  </a>
</p>

<h1 align="center">Fantasy Hoops Lab</h1>

<p align="center">
  Custom fantasy basketball tools for one league, published as a small website.
</p>

<p align="center">
  <a href="https://mccomark21.github.io/fantasy-hoops-lab/"><b>Open the site</b></a>
  &nbsp;·&nbsp;
  <a href="#documentation">Documentation</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/mccomark21/fantasy-hoops-lab/issues">Planned work</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/mccomark21/fantasy-hoops-lab/actions/workflows/tests.yml"><img src="https://github.com/mccomark21/fantasy-hoops-lab/actions/workflows/tests.yml/badge.svg?branch=main" alt="Tests status" align="absmiddle"></a>
</p>

<p align="center">
  <img src="docs/images/jordan-dunk.svg" alt="Animated ASCII art of Michael Jordan dunking from the free-throw line, seen from the side" width="622">
</p>

## About

Fantasy basketball is one of my favorite hobbies, and this repo is where I play with it. Fantasy Hoops Lab started as a set of custom draft rankings for my league. It grew into a site with one page for each big decision of the season:

- who is on my roster,
- how to use my adds this week,
- which free agents fit,
- which trades help in the playoffs,
- what each player does well and badly,
- which players to keep for the playoffs,
- how my playoff weeks compare with the other teams,
- which players are lucky or unlucky.

The public apps rank players on all 9 categories. My team punts 3 of them (FG%, FT% and TO). I wanted rankings and plans built for the 6 categories that I try to win. Each tool reads my real league and does the math in Python. Then it puts the result on a page that I can open at my desk or on my phone.

These are the tools for one person's team in one league. The settings, the punted categories and the strategy are mine. The site is public, but it is not a general product, and it does not explain itself to new visitors. You are welcome to read the code and take ideas from it.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="#home"><img src="docs/images/home.png" alt="The Home page"></a>
      <br><b>Home</b>: what each page does, and the league.
    </td>
    <td width="50%" valign="top">
      <a href="#roster"><img src="docs/images/roster.png" alt="The Roster page"></a>
      <br><b>Roster</b>: the team in rank order by Val, with playoff starts.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="#adds-plan"><img src="docs/images/adds.png" alt="The Adds plan page"></a>
      <br><b>Adds plan</b>: the Schedule Skyline and the best plans with 1 to 4 adds.
    </td>
    <td width="50%" valign="top">
      <a href="#free-agents"><img src="docs/images/free-agents.png" alt="The Free agents page"></a>
      <br><b>Free agents</b>: the player for each add, with filters.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="#trades"><img src="docs/images/trade.png" alt="The Trades page"></a>
      <br><b>Trades</b>: 1-for-1 trades for playoff weeks 19 to 21.
    </td>
    <td width="50%" valign="top">
      <a href="#players"><img src="docs/images/players.png" alt="The Players page"></a>
      <br><b>Players</b>: a report card for each player of the league.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="#playoffs"><img src="docs/images/playoffs.png" alt="The Playoffs page"></a>
      <br><b>Playoffs</b>: a model of my playoff core.
    </td>
    <td width="50%" valign="top">
      <a href="#league"><img src="docs/images/league.png" alt="The League page"></a>
      <br><b>League</b>: all 14 teams in playoff weeks 19 to 21.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="#luck"><img src="docs/images/luck.png" alt="The Luck page"></a>
      <br><b>Luck</b>: makes against the makes that the chances expect.
    </td>
  </tr>
</table>

The images show the live site at the last publish. To take them again, see [Screenshots](#screenshots).

## The league

| Setting | Value |
| --- | --- |
| Format | Head-to-head, 14 teams |
| Draft | Auction, $200 budget |
| Roster | 10 spots: PG, SG, SF, PF, C, Util and 4 bench |
| Adds | 5 each week |
| Categories | PTS, REB, AST, 3PM, BLK, STL (FG%, FT% and TO are punted) |
| Fantasy playoffs | Weeks 19 to 21 |

## The site

### Home

The Home page at [`/`](https://mccomark21.github.io/fantasy-hoops-lab/) says what each page of the site does, tells the story of the project and lists the league settings.

### Roster

The Roster page at [`/roster/`](https://mccomark21.github.io/fantasy-hoops-lab/roster/) shows my roster in rank order by Val, with the season stats of each player from public NBA stats. For each playoff week, it shows how many games each player can start in the best lineup. It also shows how close the team is to the ideal count.

### Adds plan

The planner finds the open starting slots of each day of the fantasy week. It then recommends which NBA teams and positions to add in each stream spot, and on which day. The Schedule Skyline shows the games of each night and a ladder of the best plans with 1 to 4 adds (`[skyline] max_adds`). A click on an add opens the Free agents page with the filters of that add. Below the Skyline, the page shows the category totals of this week's matchup.

### Free agents

This page lists the free agents with their value, their recent stats, their luck and their games on each day. Use the filters for day, position and team to find the player for an add. A click on an add in the Adds plan opens this page with those filters set. The page also lists the waiver players and the role-up marks: the free agents at the positions of absent starters.

### Trades

The trade tool suggests 1-for-1 trades with the other teams. In each suggestion, the Val of the player I get is in the value band of the player I give (`[trade] value_band`). The suggestions rank by the gain in my started games in playoff weeks 19 to 21. A trade that does not raise my starts can also show, with a note on the conflict. The page also shows the trade deadline. A trade builder under the table checks a custom trade, for example 2-for-1, in the browser.

### Players

The Players page at [`/players/`](https://mccomark21.github.io/fantasy-hoops-lab/players/) is a report card for one player of the league. It has 3 quadrants: Role, Value, and Categories and Luck. A search box picks the player. A player name on the Roster, Free agents and Trades pages opens the same card over the page.

### Playoffs

The Playoffs page at [`/playoffs/`](https://mccomark21.github.io/fantasy-hoops-lab/playoffs/) models my playoff core: the players who start in weeks 19 to 21. I pick the core from my team, the free agents and the players of other teams. The page shows the value that the core starts, the starts lost, the open slots for streams and the best swaps. The browser keeps a saved core.

### League

The League page at [`/league/`](https://mccomark21.github.io/fantasy-hoops-lab/league/) compares the 14 teams in playoff weeks 19 to 21. Each team gets one row: its record, its playoff core, the value that the core starts, and the open slots that its stream spots can fill. A rank for each playoff week shows a weak week.

### Luck

The Luck page shows which players are lucky or unlucky in PTS, STL, BLK, AST, REB and 3PM. It compares the makes of each player with the makes that his chances expect, from NBA.com stats. A filter shows my team, the other teams or the free agents.

### Local only

The draft tools (rankings, the draft board, an auction simulator and a keeper report) are local pages. They are not on the site.

The Bluesky tool makes the images and the text of a weekly Schedule Skyline post from the NBA schedule only. It is not on the site. See [docs/bluesky/README.md](docs/bluesky/README.md).

## How it works

1. **Data.** The tools read my league from the league site with Playwright and a saved sign-in in Microsoft Edge. The NBA rosters, the schedule and the season stats come from public NBA stats. A rotation log of each check-in and check-out comes from the public play-by-play of each game. The luck numbers come from the NBA.com hustle and tracking stats. A season projections file gives the projected stats. It comes from the Basketball Monster projections page. A Playwright script reads the page with a saved sign-in (#301).
2. **Analysis.** The Python package `fantasyhoops` computes player values, lineups, plans and trades. It has one subpackage for each tool and a `core` package for the shared code.
3. **Publish.** The adds planner and the trade tool write static HTML pages and push them to the `gh-pages` branch. GitHub Pages serves the site. The planning run publishes the Roster, Adds plan, Free agents, Players, Playoffs, League and Luck pages. The trade run publishes the Trades page. Each publish also writes the Home page at `/`.

## Getting started

### Prerequisites

- Python 3.11 or later.
- Microsoft Edge, for the league site sign-in of the adds planner and the trade tool.
- Chromium for Playwright, for the page tests, the Bluesky images and the screenshots. Install step 2 installs it.
- Node.js, for the tests that run the JavaScript of the pages and of the draft board. Without Node, pytest skips those tests. The planning run also uses Node for the row of the Playoffs history (`playoffs/history.py`). Without Node, the run prints a warning and adds no row.
- `git` on the `PATH`. The publish step and its tests use it.
- A season projections file. Git does not track CSV files, so a new clone does not include it.

### Install

1. Install the package and the test dependencies in editable mode:

   ```sh
   python -m pip install -e ".[test]"
   ```

   To also install ruff for the lint check, use `".[test,lint]"`.

2. Install Chromium for Playwright. The page tests, the Bluesky images, the screenshots and the read of the public draft pages use it. The league reads use Microsoft Edge, so they do not need it.

   ```sh
   python -m playwright install chromium
   ```

3. Get the season projections. Run `python -m fantasyhoops.fetch.bbm`, or run `refresh`. The script reads the Basketball Monster projections page and writes `data/Projections_YYYY-MM-DD.csv` with the date of the run. The tools use the newest file. The first run opens an Edge window. Sign in to Basketball Monster by hand in that window. Later runs use the saved session in `.auth/bbm/`.

All settings are in [`config.toml`](config.toml). The `[league]` section applies to all tools.

### Run the tools

To get fresh data and pages, run one command in the venv:

```sh
refresh                # Run the 6 steps below in order and publish the pages
refresh --no-publish   # Write the pages, but do not publish them
```

`python -m fantasyhoops.refresh` is the same command. The install step 1 adds `refresh` to the venv. An install from before the command needs step 1 again. The command prints one line for each step and the total time. If a step fails, the command stops and gives the command to run that step again by itself. The Basketball Monster step and the NBA.com stats step are optional. If one fails, the command keeps the last good file and continues.

To run one tool, run it from the repo root with `python -m`:

```sh
python -m fantasyhoops.fetch.bbm        # Read the Basketball Monster projections page and write the projections and [risk] files
python -m fantasyhoops.fetch.espn       # Download the NBA rosters and the schedule (public NBA stats)
python -m fantasyhoops.fetch.rotation   # Add the finished games to the rotation log and the box scores
python -m fantasyhoops.fetch.nba_stats  # Download the NBA.com hustle and tracking stats, with a dated copy
python -m fantasyhoops.adds.plan        # Plan the adds, write the pages and publish the site
python -m fantasyhoops.trade            # Suggest trades and publish the Trades page
python -m fantasyhoops.draft.board      # Write the local draft board
python -m fantasyhoops.bluesky          # Write the images and the text of the weekly Bluesky post
```

The first run that reads the league site opens an Edge window. Sign in to the league site by hand in that window. Later runs use the saved session in `.auth/yahoo/`.

To write the pages with no publish, add `--no-publish` to the adds or trade command.

### Screenshots

The images in `docs/images/` come from the live site. To take them again, run this command from the repo root:

```sh
python -m fantasyhoops.docs.screenshots
```

The command opens the Home page and each page of the site menu in Playwright Chromium, in a 1280x800 window and the light theme. It writes one PNG for each page to `docs/images/`. It needs no league sign-in and no local data. The images show the site as the last publish left it. So publish first if a change must show in the images. Add `--out <folder>` to write the images to another folder.

### Test

CI runs these 3 checks:

```sh
python -m pytest
ruff check src tests
ruff format --check src tests
```

The page tests need Chromium for Playwright, and the JavaScript tests need Node.js. Without them, pytest skips those tests.

## Releases

The project uses [Semantic Versioning](https://semver.org/). [release-please](https://github.com/googleapis/release-please) makes the releases from the Conventional Commits on `main`. The first version is `0.1.0`, from `pyproject.toml`.

1. Give each PR a Conventional Commits title, for example `fix(adds): keep the saved plan`. The `pr-title` check fails on other titles. A squash merge uses the PR title as the commit message when the repo default for squash commits is the PR title.
2. After each push to `main`, the `release-please` workflow opens or updates one release PR, `chore(main): release X.Y.Z`. The PR changes the version in `pyproject.toml` and `.release-please-manifest.json`, and adds the new entries to `CHANGELOG.md`.
3. Review and merge the release PR like any other PR. CI does not start by itself on this PR, because the workflow opens it with `GITHUB_TOKEN`. To start CI, close the PR and open it again.
4. When the release PR merges, release-please makes the tag `vX.Y.Z` and the GitHub release.

A `feat` commit raises the minor version. A `fix` commit raises the patch version. A `!` after the type, or a `BREAKING CHANGE:` footer, raises the minor version while the version is below `1.0.0`, and the major version after that. To release `1.0.0`, add a `Release-As: 1.0.0` footer to a commit on `main`. `docs`, `test`, `ci` and `chore` commits alone do not start a release. Do not change the version by hand. The settings are in [`release-please-config.json`](release-please-config.json).

## Documentation

| Document | Contents |
| --- | --- |
| [Adds planner](docs/adds/README.md), [trade tool](docs/trade/README.md), [Players page](docs/players/README.md), [Playoffs page](docs/playoffs/README.md), [League page](docs/league/README.md), [Luck page](docs/luck/README.md), [draft tools](docs/draft/README.md), [Bluesky tool](docs/bluesky/README.md), [NBA.com stats collector](docs/fetch/README.md) | One guide for each tool: its goal, usage, data and decisions. |
| [Glossary](docs/glossary.md) | The terms that more than one tool uses, for example core, stream spot and kept set. |
| [Architecture decisions](docs/adr/) | The architecture decision records. |
| [Wiki](docs/wiki/index.md) | The dated history and the decisions of the project. |
| [PRODUCT.md](PRODUCT.md), [DESIGN.md](DESIGN.md) | Who the site is for and how it looks. |
| [GitHub issues](https://github.com/mccomark21/fantasy-hoops-lab/issues) | The planned work. |
