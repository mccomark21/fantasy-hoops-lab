"""The spread of each category of the player card: his average, his SD and the box plot of his games.

attach() adds these fields to each row of the "cats" field of a player (players/categories.py):
- top: the end of the scale of the category (TOP).
- box: [low whisker, first quartile, median, third quartile, high whisker], or None with fewer than MIN_GAMES games.
  A whisker ends at his last game within 1.5 x the box width of the box.
- dots: the games outside the whiskers, each value once. With no box, the value of each game.
- avg and sd: the mean and the sample SD of his games. sd is None with fewer than MIN_GAMES games.
- low and high: his lowest and his highest game.
- swing: his SD / the usual SD of a player with his average, or None. The usual SD is a straight-line fit of log SD on
  log average, over the players of the page with SWING_GAMES or more games. 1 is usual, above 1 swings more.
It also adds swing_note to "cats": {"most": [category, swing] or None, "least": the same}. A category is there only
with a swing of SWING_HIGH or more, or SWING_LOW or less.
The games come from value.read_games() (data/box_scores.csv). The module writes no files.
"""

import math
import statistics

from fantasyhoops.core.common import name_key
from fantasyhoops.core.identity import yahoo_keys
from fantasyhoops.players.categories import LABELS

# The end of the scale of each category, the same for each player. 9 or fewer games of the 7120 to 2026-12-02 are above
# it in each category. The chart puts such a game at the end of the scale.
TOP = {"pts": 45, "reb": 20, "ast": 16, "threes": 8, "blk": 6, "stl": 6}
MIN_GAMES = 5  # an SD needs this number of games
SWING_GAMES = 10  # a swing needs this number of games
SWING_HIGH, SWING_LOW = 1.4, 0.7  # nearer to 1, the swing of about 20 games is mostly noise
MIN_AVG = 0.3  # a lower average gives no swing: nearly all of his games are 0


def box_plot(values):
    """(box, dots) of values, as the module docstring says."""
    if len(values) < MIN_GAMES:
        return None, sorted({int(v) for v in values})
    q1, median, q3 = statistics.quantiles(values, n=4, method="inclusive")
    reach = 1.5 * (q3 - q1)
    inside = [v for v in values if q1 - reach <= v <= q3 + reach]
    low, high = min(inside), max(inside)
    # A quartile between two games can pass the last game inside the reach. The whisker then ends at the box.
    box = [round(v, 2) for v in (min(low, q1), q1, median, q3, max(high, q3))]
    return box, sorted({int(v) for v in values if v < low or v > high})


def usual_sd(pairs):
    """(intercept, slope) of the least-squares fit of log SD on log average, or None. pairs: [(average, SD)]."""
    logs = [(math.log(avg), math.log(sd)) for avg, sd in pairs if avg >= MIN_AVG and sd > 0]
    if len(logs) < 3 or len({x for x, _ in logs}) < 2:
        return None
    fit = statistics.linear_regression(*zip(*logs))
    return fit.intercept, fit.slope


def attach(records, games, overrides, cfg):
    """Add the spread to the "cats" of each record. games: value.read_games(). A player with no game gets no box and no dots."""
    to_yahoo = yahoo_keys(overrides)
    labels = {LABELS.get(c, c.upper()): c for c in cfg["weights"]}
    for r in records:
        if not r.get("cats"):
            continue
        key = name_key(r["name"])
        own = games.get(to_yahoo.get(key, key)) or games.get(key) or []
        for row in r["cats"]["rows"]:
            cat = labels[row["cat"]]
            values = [g.line[cat] for g in own]
            row["top"] = TOP[cat]
            row["box"], row["dots"] = box_plot(values)
            row["avg"] = round(statistics.fmean(values), 2) if values else None
            row["sd"] = round(statistics.stdev(values), 2) if len(values) >= MIN_GAMES else None
            row["low"], row["high"] = (int(min(values)), int(max(values))) if values else (None, None)
        r["cats"]["games"] = len(own)
    _add_swings([r["cats"] for r in records if r.get("cats")])


def _add_swings(all_cats):
    ready = [c for c in all_cats if c["games"] >= SWING_GAMES]
    fits = {}
    for cats in all_cats:
        swings = []
        for i, row in enumerate(cats["rows"]):
            if i not in fits:
                fits[i] = usual_sd([(c["rows"][i]["avg"], c["rows"][i]["sd"]) for c in ready])
            row["swing"] = None
            if fits[i] and cats["games"] >= SWING_GAMES and row["avg"] >= MIN_AVG:
                usual = math.exp(fits[i][0] + fits[i][1] * math.log(row["avg"]))
                row["swing"] = round(row["sd"] / usual, 2)
                swings.append([row["cat"], row["swing"]])
        most = max(swings, key=lambda s: s[1], default=None)
        least = min(swings, key=lambda s: s[1], default=None)
        cats["swing_note"] = {
            "most": most if most and most[1] >= SWING_HIGH else None,
            "least": least if least and least[1] <= SWING_LOW else None,
        }
