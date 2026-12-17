# trade

The trade tool: trades with the other fantasy teams of the league. The guide is [docs/trade/README.md](../../../docs/trade/README.md).

## Contents

| Entry | Purpose |
| --- | --- |
| [`__init__.py`](__init__.py) | Marks the trade subpackage. |
| [`__main__.py`](__main__.py) | The command `python -m fantasyhoops.trade`. |
| [`builder.py`](builder.py) | The rules of a custom trade, for example 2-for-1. |
| [`deadline.py`](deadline.py) | Reads the trade deadline from the Yahoo league settings page. |
| [`page.py`](page.py) | Writes the trade page. |
| [`reads.py`](reads.py) | The Yahoo reads of the trade tool. |
| [`rostered.py`](rostered.py) | Reads the Yahoo list of rostered players, the trade targets. |
| [`run.py`](run.py) | The trade run: read Yahoo, score trades, write and publish the page. |
| [`suggest.py`](suggest.py) | Scores the 1-for-1 trade suggestions. |
| [`team_rosters.py`](team_rosters.py) | Writes the players of every fantasy team to `data/team_rosters.csv`. |
| [`trade_builder.js`](trade_builder.js) | Trade builder engine of the browser. |
| [`win_rank.py`](win_rank.py) | Ranks the trade suggestions by the change of your playoff win chance. |
