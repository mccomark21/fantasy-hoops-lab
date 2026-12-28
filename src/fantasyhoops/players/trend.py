"""The minutes and usage trend of the player card (#318): each shown game against his recent games.

- Shown games: his last chart_games games played ([players.value], the same games as the Value bars). A row of
  categories.played_rows() is a game played. A box-score row with played False is a DNP.
- Baseline of a game: the average of the window games that he played before it. For usage, only games of usage_min
  minutes or more count. A game with fewer than need earlier games has no baseline.
- Spread: the SD of his season, with the shown games left out. With fewer than need such games, the spread mixes his
  own spread with the league spread, which counts as prior_games games (as players/role.py band()).
- Flag: "up" for a game cut SDs or more above its baseline, "down" for cut SDs or more below. Else None. A game with
  no baseline gets no flag. A game under usage_min minutes gets no usage flag.
- Slots: the shown games by date, with a DNP slot for each run of DNPs after the first shown game.
The minutes are the box-score minutes. The settings are in [players.trend] in config.toml.
core/profile_role.py draws the minutes and core/card_value.py draws the usage from the "trend" field of a record.
read_trends() reads data/box_scores.csv. The module writes no files.
"""

import math

import pandas as pd

from fantasyhoops.core import common
from fantasyhoops.core.common import name_key
from fantasyhoops.core.identity import yahoo_keys
from fantasyhoops.players.categories import played_rows
from fantasyhoops.players.role import league_spread


def settings(cfg):
    """[players.trend] of config.toml as a dict, with shown: [players.value] chart_games."""
    return {**cfg["players"]["trend"], "shown": cfg["players"]["value"]["chart_games"]}


def baseline(pairs, at, window, need):
    """The mean of the last window values of the (index, value) pairs before index at. None with fewer than need."""
    before = [v for i, v in pairs if i < at][-window:]
    return sum(before) / len(before) if before and len(before) >= need else None


def spread(values, prior_sd, s):
    """The SD of values (n - 1). With fewer than need values, the mix with prior_sd, which counts as prior_games.

    None when neither gives a number.
    """
    n = len(values)
    mean = sum(values) / n if n else 0.0
    squares = sum((v - mean) ** 2 for v in values)
    if n >= s["need"] and n > 1:
        return math.sqrt(squares / (n - 1))
    if prior_sd is None or n - 1 + s["prior_games"] <= 0:
        return None
    return math.sqrt((squares + s["prior_games"] * prior_sd**2) / (n - 1 + s["prior_games"]))


def flag(value, base, sd, cut):
    """ "up" when value is cut SDs or more above base, "down" when cut SDs or more below. Else None."""
    if value is None or base is None or not sd:
        return None
    z = (value - base) / sd
    return "up" if z >= cut else "down" if z <= -cut else None


def _r(value, digits=1):
    return None if value is None else round(float(value), digits)


def _number(value):
    return None if value is None or pd.isna(value) else float(value)


def _label(date):
    return f"{date:%b} {date.day}"


def trend_record(rows, prior, s):
    """The "trend" field of one player from his box-score rows (played and DNP), in date order. None with no game.

    prior: (the league spread of the minutes, the league spread of the usage).
    """
    played = played_rows(rows)
    if played.empty:
        return None
    minutes = [_number(m) for m in played["min"]]
    usage = [_number(u) for u in played["usg"]] if "usg" in played else [None] * len(minutes)
    n, k = len(minutes), min(s["shown"], len(minutes))
    shown = range(n - k, n)
    # The minutes: the games with a minutes value. The usage: the games of usage_min minutes or more with a usage.
    # A low game (under usage_min) has a usage baseline for the line, but no usage flag.
    m_at = [(i, minutes[i]) for i in range(n) if minutes[i] is not None]
    u_at = [(i, usage[i]) for i, m in m_at if m >= s["usage_min"] and usage[i] is not None]
    m_sd = spread([v for i, v in m_at if i < n - k], prior[0], s)
    u_sd = spread([v for i, v in u_at if i < n - k], prior[1], s)
    busy = {i for i, _ in u_at}
    games = []
    for i in shown:
        r = played.iloc[i]
        mb, ub = (baseline(pairs, i, s["window"], s["need"]) for pairs in (m_at, u_at))
        games.append(
            {
                "date": pd.Timestamp(r["date"]),
                "d": _label(pd.Timestamp(r["date"])),
                "opp": str(r["opponent"]),
                "min": _r(minutes[i]),
                "mb": _r(mb, 2),
                "mf": flag(minutes[i], mb, m_sd, s["cut"]),
                "usg": _r(usage[i]),
                "ub": _r(ub, 2),
                "uf": flag(usage[i], ub, u_sd, s["cut"]) if i in busy else None,
            }
        )
    return {
        "window": s["window"],
        "cut": s["cut"],
        "need": s["need"],
        "usage_min": s["usage_min"],
        "msd": _r(m_sd, 2),
        "usd": _r(u_sd, 2),
        "slots": slots(games, dnp_dates(rows, played, games[0]["date"])),
    }


def dnp_dates(rows, played, first):
    """The dates of his DNP rows from first on. A DNP row has played False (a row of 0 minutes is not a DNP)."""
    dnp = rows[rows.played.astype(str).str.lower() != "true"]
    dnp = dnp[~dnp.index.isin(played.index)]
    return sorted(d for d in pd.to_datetime(dnp["date"]) if d >= first)


def slots(games, dnps):
    """The games and one DNP slot for each run of DNPs with no game between them, by date.

    A DNP slot: {"d": the date of the first DNP, "dnp": the number of DNPs}.
    """
    out, at = [], 0
    for g in games:
        run = [d for d in dnps[at:] if d < g["date"]]
        if run:
            out.append({"d": _label(run[0]), "dnp": len(run)})
            at += len(run)
        out.append({k: v for k, v in g.items() if k != "date"})
    if dnps[at:]:
        out.append({"d": _label(dnps[at]), "dnp": len(dnps) - at})
    return out


def trends(box, overrides, cfg):
    """{Yahoo name key: the "trend" field} of each player of box (data/box_scores.csv as a table).

    The names match as in value.box_games(). Two ESPN IDs with one key: the ID with more games played stays.
    """
    if box.empty:
        return {}
    s = settings(cfg)
    box = box.assign(date=pd.to_datetime(box["date"])).sort_values(["date", "game_id"], kind="stable")
    played = played_rows(box)
    played = played[pd.to_numeric(played["min"], errors="coerce").notna()]
    minutes = [list(g["min"].astype(float)) for _, g in played.groupby("player_id")]
    busy = played[(played["min"].astype(float) >= s["usage_min"]) & played["usg"].notna()]
    prior = (league_spread(minutes), league_spread([list(g.usg.astype(float)) for _, g in busy.groupby("player_id")]))
    to_yahoo = yahoo_keys(overrides)
    out, counts = {}, {}
    for _, rows in box.groupby("player_id", sort=False):
        found = trend_record(rows, prior, s)
        if found is None:
            continue
        key = name_key(rows.iloc[-1].player)
        key = to_yahoo.get(key, key)
        n = len(played_rows(rows))
        if counts.get(key, -1) >= n:
            continue
        counts[key] = n
        out[key] = found
    return out


def read_trends(cfg, overrides):
    """trends() of data/box_scores.csv. {} with no box-score file."""
    path = common.DATA / "box_scores.csv"
    if not path.exists():
        return {}
    return trends(pd.read_csv(path, dtype={"game_id": str, "player_id": str}), overrides, cfg)
