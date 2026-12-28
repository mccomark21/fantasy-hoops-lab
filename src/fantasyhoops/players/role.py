"""The data of the Role quadrant of the player card (#187, #280): the rotation lanes and the Minutes signal.

The lanes are his last SHOWN games played. Each game has his time on the floor, his fouls, a start or the bench, a
close game, a close (core/rotation.py player_games()) and the start of the garbage time (garbage_start()).
A game with 0 box-score minutes is not a game played, as in the Value quadrant (categories.played_rows()).
The Minutes signal uses the minutes of all his games: a rolling average and a band of the normal range. The band is
the season mean plus or minus band_sd x spread / the square root of window. The spread mixes the sample spread of his
own games with the league spread (league_spread()), which counts as prior_games games. A range exit is a rolling
point outside the band. The settings are in [players.role] in config.toml: window, band_min (the games that a band
needs), flag_min (the games that a range exit and its signal need), prior_games and band_sd.
band_exit() is the signal rule of the quadrant (players/data.py SIGNAL_RULES).
The minutes of a game with a box-score row are the box-score minutes (#318). core/profile_role.py draws the minutes
columns from the "trend" field (players/trend.py), with the lanes of the "role" field for the parts of each column.
The module reads data/rotation_log.csv, data/rotation_scores.csv, data/rotation_fouls.csv and data/box_scores.csv
in read_roles(). It writes no files.
"""

import math

import pandas as pd

from fantasyhoops.core import common
from fantasyhoops.core.common import name_key
from fantasyhoops.core.identity import yahoo_keys
from fantasyhoops.core.rotation import garbage_start, player_fouls, player_games, read_fouls, read_log, read_scores
from fantasyhoops.players.categories import played_rows

QUADRANT = "role"  # the quadrant key of profile.QUADRANTS
SIGNAL_KIND = "Minutes"  # the kind of the band-exit signal chip
SHOWN = 10  # the lanes: his last games played


def settings(cfg):
    """The [players.role] settings of cfg as a dict: window, band_min, flag_min, prior_games and band_sd."""
    role = cfg["players"]["role"]
    return {k: role[k] for k in ("window", "band_min", "flag_min", "prior_games", "band_sd")}


def rolling(values, window):
    """The rolling mean of the last window values at each index. None before the window has its values."""
    return [None if i + 1 < window else sum(values[i + 1 - window : i + 1]) / window for i in range(len(values))]


def league_spread(minutes_by_player):
    """The pooled spread of the minutes of one player from game to game, across players.

    minutes_by_player: a list with the minutes of each player. A player with fewer than 2 games adds nothing.
    The result is the square root of the sum of the squared deviations / the sum of (games - 1). None if no player
    has 2 games.
    """
    squares = dof = 0.0
    for values in minutes_by_player:
        if len(values) < 2:
            continue
        mean = sum(values) / len(values)
        squares += sum((v - mean) ** 2 for v in values)
        dof += len(values) - 1
    return math.sqrt(squares / dof) if dof else None


def band(values, prior_sd, cfg):
    """(low, high) of the normal range of values, or None with fewer than band_min values or no prior_sd.

    The spread: the square root of (the sum of the squared deviations + prior_games x prior_sd²) /
    (games - 1 + prior_games). The range: the mean ± band_sd x the spread / the square root of window.
    """
    s = settings(cfg)
    n = len(values)
    if n < s["band_min"] or prior_sd is None:
        return None
    mean = sum(values) / n
    squares = sum((v - mean) ** 2 for v in values)
    spread = math.sqrt((squares + s["prior_games"] * prior_sd**2) / (n - 1 + s["prior_games"]))
    half = s["band_sd"] * spread / math.sqrt(s["window"])
    return mean - half, mean + half


def exits(roll, low_high, games, cfg):
    """The range exits: [(index, "up" or "down")] of each rolling point outside the band.

    No band, or fewer than flag_min games, gives [].
    """
    if low_high is None or games < settings(cfg)["flag_min"]:
        return []
    low, high = low_high
    return [(i, "up" if v > high else "down") for i, v in enumerate(roll) if v is not None and (v > high or v < low)]


def _r(value, digits=1):
    return None if value is None else round(float(value), digits)


def _sec(value):
    """Seconds with 1 decimal at most. A whole number is an int, so the player file stays small."""
    value = round(float(value), 1)
    return int(value) if value.is_integer() else value


def floor_time(stints):
    """His time on the floor in one game as a flat list: [in, out, in, out, ...], in seconds from the start.

    Two stints with no time between them are one, also across a period break.
    """
    out = []
    for start, stop in sorted(zip(stints.in_sec, stints.out_sec)):
        if out and out[-1] == start:
            out[-1] = stop
        else:
            out += [start, stop]
    return [_sec(v) for v in out]


def lane(r):
    """One game of the lanes from a row of game_table(). min: his minutes. end: the length of the game in seconds.

    on: floor_time(). garbage: the second at which the garbage time starts. fouls: the second of each foul.
    A game with no garbage time has no garbage key. A game with no foul data has no fouls key.
    """
    out = {
        "d": f"{r.date:%b} {r.date.day}",
        "opp": r.opponent,
        "min": _r(r.minutes),
        "start": bool(r.started),
        "close": bool(r.close_game),
        "closed": bool(r.closed),
        "end": _sec(r.end),
        "on": r.on,
    }
    if r.garbage is not None:
        out["garbage"] = _sec(r.garbage)
    if r.fouls is not None:
        out["fouls"] = r.fouls
    return out


def role_record(rows, prior_sd, cfg):
    """The "role" field of a player record from his player games (game_table()), in date order. None with no game.

    n: all his games. games: the lanes of the last SHOWN games, the oldest first. last, lo, hi and exit: the last
    rolling average, the normal range and the range exit of that average ("up", "down" or None).
    """
    if rows.empty:
        return None
    s = settings(cfg)
    minutes = [float(m) for m in rows.minutes]
    roll = rolling(minutes, s["window"])
    low_high = band(minutes, prior_sd, cfg)
    return {
        "n": len(minutes),
        "window": s["window"],
        "flag_min": s["flag_min"],
        "late": cfg["rotation"]["close_minutes"],
        "games": [lane(r) for r in rows.tail(SHOWN).itertuples()],
        "last": _r(roll[-1], 2),
        "lo": _r(max(0.0, low_high[0]), 2) if low_high else None,  # no minutes below 0
        "hi": _r(low_high[1], 2) if low_high else None,
        "exit": dict(exits(roll, low_high, len(minutes), cfg)).get(len(minutes) - 1),
    }


def game_table(stints, scores, fouls, cfg, box=None):
    """The player games of the Role quadrant, by date: player_games() with the columns end, on, garbage and fouls.

    fouls: read_fouls(). box: data/box_scores.csv as a table, or None. A game that categories.played_rows() leaves out
    is not in the result. A game with no box-score row is in it.
    Only the last SHOWN games of each player have on, garbage and fouls. The others have None.
    """
    games = player_games(stints, scores, cfg).sort_values(["date", "game_id"], kind="stable")
    if box is not None:
        ids = ["game_id", "player_id"]
        out = pd.MultiIndex.from_frame(box.drop(played_rows(box).index)[ids])
        games = games[~pd.MultiIndex.from_frame(games[ids]).isin(out)]
        # The box-score minutes are the one minutes source of the card (#318). A stint that the log misses or keeps
        # too long changes the log minutes, for example 38.6 for 35 (Jalen Suggs, 2026-12-23).
        found = pd.to_numeric(box.set_index(ids)["min"], errors="coerce").dropna()
        found = found[~found.index.duplicated()]
        at = pd.MultiIndex.from_frame(games[ids].astype(str))
        games = games.assign(minutes=found.reindex(at).fillna(games.minutes.set_axis(at)).to_numpy())
    games = games.reset_index(drop=True)
    ends = stints.groupby("game_id").out_sec.max().to_dict()
    shown = games.groupby("player_id").tail(SHOWN)
    scores_of, fouls_of = (dict(list(t.groupby("game_id"))) for t in (scores, fouls))
    stints_of = dict(list(stints.groupby(["game_id", "player_id"])))
    garbage = {g: garbage_start(scores_of.get(g, scores.iloc[:0]), ends[g], cfg) for g in shown.game_id.unique()}
    found = {}
    for i, game, player in zip(shown.index, shown.game_id, shown.player_id):
        own = player_fouls(fouls_of.get(game, fouls.iloc[:0]), game, player)
        own = None if own is None else [_sec(f["sec"]) for f in own]
        found[i] = (floor_time(stints_of[game, player]), garbage[game], own)
    games["end"] = games.game_id.map(ends)
    for k, name in enumerate(("on", "garbage", "fouls")):
        games[name] = pd.Series([found[i][k] if i in found else None for i in games.index], dtype=object)
    return games


def roles(games, overrides, cfg):
    """{Yahoo name key: the "role" field} of each player in games (game_table()).

    The key is the name key of his ESPN name in his last game, mapped to the Yahoo name key by the override rows, as
    in players/data.played_players(). Two players with one key: the player with more games.
    """
    if games.empty:
        return {}
    prior_sd = league_spread([list(g.minutes) for _, g in games.groupby("player_id")])
    to_yahoo = yahoo_keys(overrides)
    out, counts = {}, {}
    for _, rows in games.groupby("player_id", sort=False):
        key = name_key(rows.iloc[-1].player)
        key = to_yahoo.get(key, key)
        if counts.get(key, -1) >= len(rows):
            continue
        counts[key] = len(rows)
        out[key] = role_record(rows, prior_sd, cfg)
    return out


def read_roles(cfg, overrides):
    """roles() of the data files. No rotation log or no score file gives {}. No foul file: no game has foul data.

    No box-score file: each game of the log is a game played.
    """
    log, scores, fouls = (common.DATA / f"rotation_{n}.csv" for n in ("log", "scores", "fouls"))
    if not log.exists() or not scores.exists():
        return {}
    stints = read_log(log)
    if stints.empty:
        return {}
    path = common.DATA / "box_scores.csv"
    box = pd.read_csv(path, dtype={"game_id": str, "player_id": str}) if path.exists() else None
    return roles(game_table(stints, read_scores(scores), read_fouls(fouls), cfg, box), overrides, cfg)


def band_exit(record):
    """The signal of a range exit: the last rolling point of the minutes is outside the band. Else None.

    The exit needs flag_min games (role_record() gives no exit with fewer). Above the band is a good sign.
    """
    from fantasyhoops.players.data import Signal

    role = record.get("role")
    if not role or not role["exit"]:
        return None
    up = role["exit"] == "up"
    where = "above" if up else "below"
    text = f"{role['window']}-game {role['last']:.1f} min, {where} the range {role['lo']:.1f}–{role['hi']:.1f}"
    return Signal(SIGNAL_KIND, QUADRANT, up, text)
