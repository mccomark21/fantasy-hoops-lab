# tests

The pytest suite. Each folder holds the tests of the subpackage of the same name in `src/fantasyhoops/`. CI runs `python -m pytest -q`.

## Contents

| Entry | Purpose |
| --- | --- |
| [`adds/`](adds/README.md) | Tests of `src/fantasyhoops/adds/`. |
| [`bluesky/`](bluesky/README.md) | Tests of `src/fantasyhoops/bluesky/`. |
| [`core/`](core/README.md) | Tests of `src/fantasyhoops/core/`. |
| [`docs/`](docs/) | Tests of `src/fantasyhoops/docs/`. |
| [`draft/`](draft/README.md) | Tests of `src/fantasyhoops/draft/`. |
| [`fetch/`](fetch/README.md) | Tests of `src/fantasyhoops/fetch/`. |
| [`league/`](league/) | Tests of `src/fantasyhoops/league/`. |
| [`luck/`](luck/) | Tests of `src/fantasyhoops/luck/`. |
| [`players/`](players/README.md) | Tests of `src/fantasyhoops/players/`. |
| [`playoffs/`](playoffs/) | Tests of `src/fantasyhoops/playoffs/`. |
| [`refresh/`](refresh/) | Tests of `src/fantasyhoops/refresh/`. |
| [`trade/`](trade/README.md) | Tests of `src/fantasyhoops/trade/`. |
| [`conftest.py`](conftest.py) | Shared pytest fixtures, for example a temp `output/` folder for each test. |
| [`test_release.py`](test_release.py) | Checks that the release-please files agree with `pyproject.toml`. |
