# Agent guide

Read this file before you build or review a ticket. The [README](README.md) says what the project does.

- Rules: [CODING_STANDARDS.md](CODING_STANDARDS.md) holds the rules that a reviewer checks. [docs/releases.md](docs/releases.md) holds the release and version rules.
- Packages: [src/fantasyhoops/README.md](src/fantasyhoops/README.md) maps the subpackages. The tests of each subpackage are in `tests/<subpackage>/`.
- Docs: [docs/README.md](docs/README.md) lists the tool guides and the glossary. [docs/wiki/](docs/wiki/index.md) holds the dated decisions.
- A commit that changes only files in `docs/wiki/` can go straight to `main`, with no ticket and no PR.
- A run of `refresh`, `adds.plan` or `trade` without `--no-publish` pushes the pages to the live site.
- Git does not track `*.csv`, `output/` or `.auth/`. A new clone has no data and no sign-in.

## Commands

When `.venv` exists, run each command with `.venv\Scripts\python.exe`. Do not use the bare `python` or `ruff`. On the owner's machine, the bare `python` is a global Python without the project.

```sh
.venv\Scripts\python.exe -m pytest
.venv\Scripts\python.exe -m ruff check src tests
.venv\Scripts\python.exe -m ruff format --check src tests
```

Without Playwright Chromium and Node.js, pytest skips the page tests and the JavaScript tests.
