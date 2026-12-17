# Agent guide

Read this file before you build or review a ticket in this repo. The [README](README.md) says what the project does.

## Rules

- [CODING_STANDARDS.md](CODING_STANDARDS.md) holds the rules that a reviewer checks: tickets, tests, lint, docs, code and prose.
- Each ticket gets one branch and one PR. The PR body contains "Closes #N".
- Each PR title is a Conventional Commit. [docs/releases.md](docs/releases.md) gives the release steps.
- Do not change the version, `CHANGELOG.md` or `.release-please-manifest.json` by hand.
- A commit that changes only files in `docs/wiki/` can go straight to `main`, with no ticket and no PR.
- A run of `refresh`, `adds.plan` or `trade` without `--no-publish` pushes the pages to the live site.
- Git does not track `*.csv`, `output/` or `.auth/`. A new clone has no data and no sign-in.

## Commands

```sh
python -m pip install -e ".[test,lint]"
python -m pytest
ruff check src tests
ruff format --check src tests
```

The page tests need Playwright Chromium (`python -m playwright install chromium`). The JavaScript tests need Node.js. Without them, pytest skips those tests.

## Package map

Each tool is one subpackage of `src/fantasyhoops/`. Its tests are in `tests/<subpackage>/`.

| Subpackage | Contents |
| --- | --- |
| `core` | Shared code: paths, config, player identity, valuation, the NBA schedule, the publish step and the Home page. It does not import a tool subpackage. |
| `fetch` | Download scripts. Each one writes its files in `data/`. |
| `refresh` | The `refresh` command. `STEPS` in `run.py` lists the steps in order. |
| `adds` | The adds planner: the Adds plan, Free agents and Roster pages. |
| `trade` | The trade tool and the Trades page. |
| `players` | The Players page and the player file of the player card. |
| `playoffs` | The Playoffs page. |
| `league` | The League page. |
| `luck` | The Luck page. |
| `draft` | Local draft tools: rankings, the draft board, the auction simulator and the keeper report. |
| `bluesky` | The weekly Schedule Skyline post for Bluesky. |
| `docs` | The README screenshots of the live site. |

## Docs

- `docs/<tool>/README.md`: the guide for each tool.
- [docs/glossary.md](docs/glossary.md): the terms that more than one tool uses.
- [docs/adr/](docs/adr/): the architecture decision records.
- [docs/wiki/](docs/wiki/index.md): the dated history and the decisions. Read it before you change a design that the owner approved.
