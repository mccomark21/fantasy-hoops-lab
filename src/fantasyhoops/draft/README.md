# draft

The draft tools: rankings, the draft board, the auction simulator and the keeper report. The guide is [docs/draft/README.md](../../../docs/draft/README.md).

## Contents

| Entry | Purpose |
| --- | --- |
| [`__init__.py`](__init__.py) | Marks the draft subpackage. |
| [`auction.py`](auction.py) | Auction simulator: runs the league auction many times. |
| [`benchmark.py`](benchmark.py) | Category benchmark: the weighted z-scores of a strong team core. |
| [`board.py`](board.py) | Writes the Playoff Draft Board as Markdown and HTML. |
| [`category_data.py`](category_data.py) | Page data for the category balance panel. |
| [`category_need.js`](category_need.js) | Category need engine of the browser: the category gaps of your core. |
| [`market.py`](market.py) | The price of each player in the league auction. |
| [`matchups.py`](matchups.py) | Playoff face-offs: head-to-head category matchups of the top teams. |
| [`rankings.py`](rankings.py) | Builds the custom fantasy rankings. |
| [`report.py`](report.py) | Writes the keeper report page from the auction simulator results. |
| [`sim_results.py`](sim_results.py) | Tables from the auction simulator runs. |
| [`team_builder.js`](team_builder.js) | Team builder engine of the browser: the playoff game counts of your core. |
| [`team_score.py`](team_score.py) | Team score in the fantasy playoffs. |
