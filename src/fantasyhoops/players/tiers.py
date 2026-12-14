"""The tier bars of the Value quadrant (#281): each game at his normal shooting, his ranks and the tier lines.

- The value of a game: the per-game value (core/valuation.py) of his box-score line minus the replacement value.
- Normal shooting: his real 2-point, 3-point and free throw attempts of the game at his normal rates. The value at
  normal shooting is the value of the same line with these PTS and 3PM.
- A normal rate = (w x p0 + M) / (w + A). p0 and w are the baseline rate and its weight (players/luck.py baseline()).
  M and A are his makes and his attempts in his other games of this season.
- The pool: the players with enough games (pool_games()). A tier line is the season average of the pool player at that
  rank. "Playing like #n" is the place of an average or of a game among the season averages of the other pool players.
  The rank at normal shooting uses the averages at normal shooting, for him and for the other players.
- Why: his last games against his season: the minutes, the usage, the shooting and the other stats a minute.
The settings are in [players.value] in config.toml.
shot_baselines() reads data/nba_stats.csv and the stats file of the past season. The module writes no files.
"""

from dataclasses import dataclass

import pandas as pd

from fantasyhoops.core import common
from fantasyhoops.core.identity import yahoo_keys
from fantasyhoops.core.valuation import pg_value
from fantasyhoops.players import luck

OTHER_STATS = ("reb", "ast", "stl", "blk")  # the stats of "other stats" in the Why line


@dataclass(frozen=True)
class Baselines:
    """The baseline (p0, w) of each kind of shot: rates by Yahoo name key, and league for a player with no row.

    past: the name keys of the players with shots in the past season. season: the past season, for example "2025-26".
    """

    rates: dict
    league: dict
    past: frozenset
    season: str


def baselines(current, previous, overrides, cfg):
    """The Baselines of two frames in the shape of data/nba_stats.csv. previous can be None.

    None when current has no shot columns or has no attempts of a kind of shot.
    """
    now, before = luck.add_points(current), luck.add_points(previous)
    rates_now, rates_before = luck.shot_rates(now), luck.shot_rates(before)
    if None in rates_now.values():
        return None
    k, to_yahoo = luck.settings(cfg)["k"], yahoo_keys(overrides)
    ids = {}
    for frame in (current, previous):
        if frame is not None:
            for nba_id, key in zip(frame.nba_id, frame.name_key):
                ids.setdefault(to_yahoo.get(key, key), nba_id)
    old = {} if before is None else before.drop_duplicates("nba_id").set_index("nba_id").to_dict("index")

    def rates(row):
        past = {s: (row[f"shot_{s}_makes"], row[f"shot_{s}_chances"]) if row else (None, None) for s in rates_now}
        return {s: luck.baseline(*past[s], k[s], rates_before[s], rates_now[s]) for s in rates_now}

    found = {key: old.get(nba_id) for key, nba_id in ids.items()}
    return Baselines(
        {key: rates(row) for key, row in found.items()},
        rates(None),
        frozenset(key for key, row in found.items() if row and sum(row[f"shot_{s}_chances"] for s in rates_now) > 0),
        luck.nba_season(cfg["league"]["espn_season"] - 1),
    )


def shot_baselines(cfg, overrides):
    """baselines() of the stats files in data/. None when data/nba_stats.csv is missing."""
    path = common.DATA / "nba_stats.csv"
    if not path.exists():
        return None
    past = common.DATA / f"nba_stats_{luck.nba_season(cfg['league']['espn_season'] - 1)}.csv"
    return baselines(pd.read_csv(path), pd.read_csv(past) if past.exists() else None, overrides, cfg)


def line_values(lines, scale, replacement, cfg):
    """The value above replacement of each stat line of lines, as a list of floats."""
    if not lines:
        return []
    return [float(v) - replacement for v in pg_value(pd.DataFrame(lines), scale, cfg)]


def normal_lines(games, rates):
    """The stat line of each game at normal shooting. rates: {kind of shot: (p0, w)}, or None.

    The normal rates of a game come from his other games, so a hot game does not raise its own normal rate.
    The result is None with no rates, or when a game has no shots.
    """
    if rates is None or any(g.shots is None for g in games):
        return None
    total = {s: [sum(g.shots[s][i] for g in games) for i in (0, 1)] for s in rates}
    out = []
    for g in games:
        makes = {}
        for s, (p0, w) in rates.items():
            made, tried = g.shots[s]
            makes[s] = tried * (w * p0 + total[s][0] - made) / (w + total[s][1] - tried)
        points = sum(worth * makes[s] for worth, s, _, _ in luck.SHOTS)
        out.append({**g.line, "pts": points, "threes": makes["threes"]})
    return out


@dataclass(frozen=True)
class Valued:
    """The games of a player with the value of each game (values), and the line and the value of each game at normal
    shooting (lines, normal). lines and normal are None with no baseline."""

    games: list
    values: list
    lines: list | None
    normal: list | None


def valued_games(games, base, scale, replacement, cfg):
    """{name key: Valued} of games ({name key: [Game]}, players/value.py). base: the Baselines, or None."""
    lines = {
        key: normal_lines(mine, None if base is None else base.rates.get(key, base.league))
        for key, mine in games.items()
    }
    real = iter(line_values([g.line for mine in games.values() for g in mine], scale, replacement, cfg))
    other = iter(line_values([x for found in lines.values() for x in found or ()], scale, replacement, cfg))
    out = {}
    for key, mine in games.items():
        values = [next(real) for _ in mine]
        out[key] = Valued(mine, values, lines[key], None if lines[key] is None else [next(other) for _ in mine])
    return out


def mean(values):
    """The mean of values, or None with no value."""
    return sum(values) / len(values) if values else None


def pool_games(counts, s):
    """The games that the pool needs: tier_games, or fewer early in the season. None: too early for a pool.

    counts: the games of each player. The result is the largest number from tier_games down to tier_games_low that
    tier_players players or more have.
    """
    for need in range(s["tier_games"], s["tier_games_low"] - 1, -1):
        if sum(n >= need for n in counts) >= s["tier_players"]:
            return need
    return None


@dataclass(frozen=True)
class Pool:
    """The pool: need (the games that it needs, None when it is too early), and the season average of each pool player
    by name key: actual, and normal (at normal shooting)."""

    need: int | None
    actual: dict
    normal: dict


def make_pool(valued, s):
    """The Pool of valued ({name key: Valued}). s: the [players.value] settings."""
    need = pool_games([len(v.games) for v in valued.values()], s)
    if need is None:
        return Pool(None, {}, {})
    members = {key: v for key, v in valued.items() if len(v.games) >= need}
    return Pool(
        need,
        {key: mean(v.values) for key, v in members.items()},
        {key: mean(v.normal) for key, v in members.items() if v.normal is not None},
    )


def place(value, averages, key):
    """The place of value among averages ({name key: average}) without the player key. None with no averages."""
    if value is None or not averages:
        return None
    return 1 + sum(v > value for k, v in averages.items() if k != key)


def tier_lines(pool, ranks):
    """[[rank, the season average of the pool player at that rank]] for ranks. [] when it is too early."""
    order = sorted(pool.actual.values(), reverse=True)
    return [[r, round(order[r - 1], 2)] for r in ranks if r <= len(order)]


def heat(effect, cut):
    """ "hot" when shooting added cut or more to a value, "cold" when it lost cut or more, else "normal"."""
    if effect is None:
        return None
    return "hot" if effect >= cut else "cold" if effect <= -cut else "normal"


def _usage(games):
    """The usage of games, weighted by minutes, or None."""
    rows = [(g.usage, g.minutes) for g in games if g.usage is not None and g.minutes]
    return sum(u * m for u, m in rows) / sum(m for _, m in rows) if rows else None


def _round(value, digits=1):
    return None if value is None else round(value, digits)


def why(games, effect, scale, cfg, s):
    """The Why block: min and usg (each [season, last games], None when missing), shooting and other.

    effect: the value that shooting added to the average of his last games, or None. other: "up", "down" or "flat",
    the change of value from REB, AST, STL and BLK a minute, at the minutes of his last games. None with no minutes.
    """
    last = games[-s["recent"] :]
    minutes = [None if any(g.minutes is None for g in part) else sum(g.minutes for g in part) for part in (games, last)]
    other = None
    if all(minutes):
        line = {c: mean([g.line[c] for g in last]) for c in last[0].line}
        usual = {c: sum(g.line[c] for g in games) / minutes[0] * minutes[1] / len(last) for c in OTHER_STATS}
        now, before = line_values([line, {**line, **usual}], scale, 0.0, cfg)
        change = now - before
        other = "up" if change >= s["other_cut"] else "down" if change <= -s["other_cut"] else "flat"
    return {
        # The browser rounds these numbers. 6 decimals remove only the float error, so no number rounds two times.
        "min": [None if m is None else round(m / len(part), 6) for m, part in zip(minutes, (games, last))],
        "usg": [_round(_usage(games), 6), _round(_usage(last), 6)],
        "shooting": heat(effect, s["heat_cut"]),
        "other": other,
    }


def tier_block(key, found, pool, base, scale, cfg, s):
    """The tier fields of the "value" block of a player. found: his Valued.

    games: his last chart_games games. last, normal and season: his three ranks, or None. l5: the average value of his
    last games, or None with fewer than recent games. heat: heat() of his last games. why: why(), or None with too few
    games to compare. usual: his season usage. past: False when his normal shooting starts at the league rate, None
    with no normal shooting.
    """
    games, n, recent = found.games, len(found.games), s["recent"]
    ready = n >= recent
    l5 = mean(found.values[-recent:]) if ready else None
    x5 = mean(found.normal[-recent:]) if ready and found.normal else None
    effect = None if x5 is None else l5 - x5
    rows = []
    for i in range(max(0, n - s["chart_games"]), n):
        g, line = games[i], found.lines[i] if found.lines else None
        rows.append(
            {
                "d": f"{g.date:%b} {g.date.day}",
                "opp": g.opponent,
                "start": g.started,
                "close": g.close,
                "v": round(found.values[i], 2),
                "x": None if line is None else round(found.normal[i], 2),
                "pts": round(g.line["pts"]),
                "tpm": round(g.line["threes"]),
                **{cat: round(g.line[cat]) for cat in ("reb", "ast", "stl", "blk")},
                "xpts": None if line is None else round(line["pts"], 1),
                "xtpm": None if line is None else round(line["threes"], 1),
                "usg": _round(g.usage),
                "place": place(found.values[i], pool.actual, key),
            }
        )
    compare = key in pool.actual and n > recent
    return {
        "games": rows,
        "l5": _round(l5, 2),
        "last": place(l5, pool.actual, key),
        "normal": place(x5, pool.normal, key),
        "season": place(pool.actual.get(key), pool.actual, key),
        "heat": heat(effect, s["heat_cut"]),
        "usual": _round(_usage(games), 6),
        "why": why(games, effect, scale, cfg, s) if compare else None,
        "past": None if found.normal is None else key in base.past,
    }
