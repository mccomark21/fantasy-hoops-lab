"""The Value quadrant of the player card (#189, #281): the value of each ESPN game, the dud rate and the spike rate.

- The value of a game: the per-game value (core/valuation.py) of his box-score line, minus the replacement value of
  the planning run. So 0 is the replacement free agent, as for the Val of the header (players/data.py).
- A dud: a game with a value below 0 (below the replacement free agent).
- A spike: a game with a value at the top-30 level or more. The top-30 level is the Val of the player at rank
  spike_rank by Val on the page.
- consistency_signal() gives the "Consistency" chip of the header when the duds or the spikes are rate_flag of his
  games or more, from consistency_min_games games (owner decision of 2026-10-30: 10).
- The tier bars of the quadrant come from players/tiers.py.
attach() adds the "value" block of each player of the player file. core/card_value.py draws it in the browser.
read_games() reads data/box_scores.csv, data/rotation_log.csv and data/rotation_scores.csv. The module writes no files.
"""

from dataclasses import dataclass

import pandas as pd

from fantasyhoops.core import common
from fantasyhoops.core.common import name_key
from fantasyhoops.core.identity import yahoo_keys
from fantasyhoops.core.rotation import close_games, read_log, read_scores
from fantasyhoops.players import tiers
from fantasyhoops.players.categories import BOX_COLUMNS

SECTION = "value"  # the settings of the quadrant: [players.value] in config.toml
SHOT_COLUMNS = ("fgm", "fga", "fg3m", "fg3a", "ftm", "fta")


def settings(cfg):
    """[players.value] of config.toml as a dict: the settings of the duds, the spikes and the tier bars."""
    return cfg["players"][SECTION]


@dataclass(frozen=True)
class Game:
    """One ESPN game of a player: the game ID, the date, the opponent, a start, a close game and the stat line.

    shots: {kind of shot: (makes, attempts)} with the kinds of luck.SHOTS, or None. minutes, usage: None if missing.
    """

    game_id: str
    date: object
    opponent: str
    started: bool
    close: bool
    line: dict
    shots: dict | None = None
    minutes: float | None = None
    usage: float | None = None


def _number(row, column):
    """The number in a column of a box-score row, or None when it is missing or blank."""
    value = getattr(row, column, None)
    return None if value is None or pd.isna(value) else float(value)


def _shots(row):
    """The shots of a box-score row, or None when a shot column is missing or blank."""
    numbers = [_number(row, c) for c in SHOT_COLUMNS]
    if None in numbers:
        return None
    fgm, fga, fg3m, fg3a, ftm, fta = numbers
    return {"threes": (fg3m, fg3a), "twos": (fgm - fg3m, fga - fg3a), "ft": (ftm, fta)}


def box_games(box, close, overrides, minutes=None):
    """{Yahoo name key: [Game] by date} of the box-score rows of the games that a player played.

    box: data/box_scores.csv as a table. close: {game_id: True for a close game}. overrides: data/name_overrides.csv.
    minutes: {(game_id, player_id): the minutes of the rotation log}. A game with no entry has the box-score minutes.
    The names match as in data.played_players(). Two ESPN IDs with one key: the ID with more games stays.
    """
    if box.empty:
        return {}
    to_yahoo = yahoo_keys(overrides)
    minutes = minutes or {}
    played = box[box.played.astype(str) == "True"]
    out = {}
    for _, rows in played.sort_values(["date", "game_id"]).groupby("player_id", sort=False):
        key = name_key(rows.iloc[-1].player)
        key = to_yahoo.get(key, key)
        games = [
            Game(
                str(r.game_id),
                pd.Timestamp(r.date).date(),
                str(r.opponent),
                str(r.starter) == "True",
                bool(close.get(str(r.game_id), False)),
                {cat: float(getattr(r, col)) for cat, col in BOX_COLUMNS.items()},
                _shots(r),
                minutes.get((str(r.game_id), str(r.player_id)), _number(r, "min")),
                _number(r, "usg"),
            )
            for r in rows.itertuples()
        ]
        if key not in out or len(games) > len(out[key]):
            out[key] = games
    return out


def read_games(cfg, overrides):
    """box_games() of data/box_scores.csv, with the close games of the rotation log. {} with no box-score file."""
    path = common.DATA / "box_scores.csv"
    if not path.exists():
        return {}
    box = pd.read_csv(path, dtype={"game_id": str, "player_id": str})
    close, minutes = {}, {}
    log_path, scores_path = common.DATA / "rotation_log.csv", common.DATA / "rotation_scores.csv"
    if log_path.exists() and scores_path.exists():
        log = read_log(log_path)
        found = close_games(log, read_scores(scores_path), cfg)
        close = dict(zip(found.game_id.astype(str), found.close))
        seconds = (log.out_sec - log.in_sec).groupby([log.game_id.astype(str), log.player_id.astype(str)]).sum()
        minutes = (seconds / 60).round(1).to_dict()
    return box_games(box, close, overrides, minutes)


def spike_level(vals, rank):
    """The top-30 level: the Val at rank (1 = best) of vals. With fewer Vals, the last one. None with no Val."""
    found = sorted((v for v in vals if v is not None), reverse=True)
    return found[min(rank, len(found)) - 1] if found else None


def kind(value, spike):
    """ "dud" below 0, "spike" at spike or more, else "normal"."""
    if value < 0:
        return "dud"
    return "spike" if spike is not None and value >= spike else "normal"


def value_block(key, found, pool, base, spike, scale, cfg):
    """The "value" block of a player in the player file: n, consistency_min, rate_flag, duds, spikes and the fields of
    tiers.tier_block(). key: his name key in the games. found: his tiers.Valued."""
    s = settings(cfg)
    kinds = [kind(round(v, 2), spike) for v in found.values]
    return {
        "n": len(kinds),
        "consistency_min": s["consistency_min_games"],
        "rate_flag": s["rate_flag"],
        "duds": kinds.count("dud"),
        "spikes": kinds.count("spike"),
        **tiers.tier_block(key, found, pool, base, scale, cfg, s),
    }


NO_VAL = "No Val in this run: no value chart."
NO_GAMES = "No games in the box scores: no value chart."


def attach(records, games, overrides, scale, replacement, cfg, base=None):
    """Add the "value" block to each record of data.player_records(). Return the meta of the quadrant, or None.

    games: read_games(). overrides: data/name_overrides.csv. scale, replacement: the category scale and the
    replacement value of the planning run. With replacement None, each block has only the text of the empty box.
    base: tiers.shot_baselines(). None: no normal shooting.
    The meta has the settings, spike (the top-30 level), tiers (the tier lines), pool_games (the games that the pool
    needs, None when it is too early), pool (its players) and past_season.
    """
    if replacement is None or scale is None:
        for r in records:
            r["value"] = {"n": 0, "empty": NO_VAL}
        return None
    s = settings(cfg)
    to_yahoo = yahoo_keys(overrides)
    valued = tiers.valued_games(games, base, scale, replacement, cfg)
    pool = tiers.make_pool(valued, s)
    spike = spike_level([r["val"] for r in records], s["spike_rank"])
    for r in records:
        name = name_key(r["name"])
        key = next((k for k in (to_yahoo.get(name, name), name) if k in valued), None)
        if key is None:
            r["value"] = {"n": 0, "empty": NO_GAMES}
        else:
            r["value"] = value_block(key, valued[key], pool, base, spike, scale, cfg)
    return {
        **s,
        "spike": spike,
        "tiers": tiers.tier_lines(pool, s["tier_ranks"]),
        "pool_games": pool.need,
        "pool": len(pool.actual),
        "past_season": None if base is None else base.season,
    }


def consistency_signal(record):
    """The Consistency signal of a record with a "value" block, or None.

    From the consistency_min games of the block: the duds (a warning) when they are rate_flag of the games or more,
    else the spikes.
    """
    from fantasyhoops.players.data import Signal

    block = record.get("value") or {}
    n = block.get("n", 0)
    if not n or n < block["consistency_min"]:
        return None
    if block["duds"] >= block["rate_flag"] * n:
        return Signal("Consistency", "value", False, f"Duds: {block['duds']} of {n} games")
    if block["spikes"] >= block["rate_flag"] * n:
        return Signal("Consistency", "value", True, f"Spikes: {block['spikes']} of {n} games")
    return None
