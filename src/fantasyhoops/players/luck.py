"""The luck of each player in each category (#254): his makes this season against the makes that his chances expect.

Chances and makes come from the NBA.com stats files (fetch/nba_stats.py, docs/fetch/README.md):
STL = steals of deflections, BLK = blocks of contested 2-point shots, AST = assists of potential assists,
REB = rebounds of rebound chances, 3PM = 3-pointers made of 3-pointers attempted.
PTS = his points of his shots (SHOTS): 3-point, 2-point and free throw attempts. points_luck() gives each kind of shot
its own baseline rate as in step 1. The expected points and the variance are the sums over the 3 kinds.

For each category, with n = chances this season and y = makes this season:
1. The baseline rate p0 comes from his row of the past season. p0 = (y_prev + k x league_prev) / (n_prev + k),
   multiplied by league_now / league_prev. The ratio removes a change of the league rate between the seasons,
   for example the new count of rebound chances in 2026-27. With no row of the past season, p0 = league_now.
2. Expected = n x p0.
3. Luck z = (y - n x p0) / sd. sd is the beta-binomial spread: n x p0 x (1 - p0) x (w + n) / (w + 1), square root,
   with w = n_prev + k (or k with no past row). The (w + n) / (w + 1) part is the doubt about p0. A negative z is
   unlucky.
4. A category is ready with min_games games or more and min_chances[category] chances or more. Only a ready
   category gets a z.
5. Overall luck = the sum of the ready z / the square root of their count (Stouffer). No ready category gives none.
   A made 3-pointer is in PTS and in 3PM, so these two z move together. With both ready, the count gets + 2 x their
   correlation, so that the overall luck does not count a 3-pointer two times.

The settings are in [players.luck] in config.toml: k, min_games and min_chances.
by_name_key() gives the luck row of a player by name_key(). The Luck page and the Free agents page (#255) use it,
so that both pages show the same value for one player. z_text() gives the text of a z on both pages.
read_luck() reads data/nba_stats.csv and data/nba_stats_<past season>.csv. The module writes no files.
"""

import math

import pandas as pd

from fantasyhoops.core import common
from fantasyhoops.core.identity import yahoo_keys

CATEGORIES = ("pts", "stl", "blk", "ast", "reb", "threes")  # the keys of [weights] in config.toml
# The kinds of shot of PTS: (the points, the k of [players.luck], the makes and the attempts of a stats row).
SHOTS = (
    (3, "threes", lambda r: r["base_fg3m"], lambda r: r["base_fg3a"]),
    (2, "twos", lambda r: r["base_fgm"] - r["base_fg3m"], lambda r: r["base_fga"] - r["base_fg3a"]),
    (1, "ft", lambda r: r["base_ftm"], lambda r: r["base_fta"]),
)
SHOT_COLUMNS = ("base_fgm", "base_fga", "base_fg3m", "base_fg3a", "base_ftm", "base_fta")
LABELS = {"pts": "PTS", "stl": "STL", "blk": "BLK", "ast": "AST", "reb": "REB", "threes": "3PM"}
CHANCE_CATEGORIES = CATEGORIES[1:]  # the categories with one <cat>_makes and one <cat>_chances column: all but PTS
RATE_LIMITS = (0.001, 0.999)  # p0 stays in this range, so that the spread is above 0
MINUS = "−"
ZONES = (1, 2, 2.5)  # the shaded zones of the luck strip on the player card, in z (SD of chance) from 0
EXPECTED_Z = 1.0  # an overall luck nearer to 0 than this is "As expected"
STRONG_Z = 2.0  # from here on, the verdict has no "Slightly". The Luck page shows such a z in bold.


def settings(cfg):
    """The [players.luck] settings of cfg as a dict: k, min_games and min_chances."""
    luck = cfg["players"]["luck"]
    return {"k": dict(luck["k"]), "min_games": luck["min_games"], "min_chances": dict(luck["min_chances"])}


def nba_season(espn_season):
    """The NBA.com season text from the ESPN season (the year that the season ends): 2027 -> "2026-27"."""
    return f"{espn_season - 1}-{espn_season % 100:02d}"


def league_rates(frame):
    """{category: the makes / the chances of all players}, without PTS. A row with no chances adds nothing."""
    rates = {}
    for cat in CHANCE_CATEGORIES:
        rows = frame[frame[f"{cat}_chances"].notna() & frame[f"{cat}_makes"].notna()]
        chances = rows[f"{cat}_chances"].sum()
        rates[cat] = rows[f"{cat}_makes"].sum() / chances if chances > 0 else None
    return rates


def _missing(value):
    return value is None or (isinstance(value, float) and math.isnan(value))


def baseline(prev_makes, prev_chances, k, league_prev, league_now):
    """(p0, w): the baseline rate and its weight in chances.

    prev_makes, prev_chances: his row of the past season, or None (or NaN) when he has no row.
    p0 = (prev_makes + k x league_prev) / (prev_chances + k) x league_now / league_prev, and w = prev_chances + k.
    With no past row, or no league rate of the past season, p0 = league_now and w = k.
    """
    if _missing(prev_makes) or _missing(prev_chances) or not league_prev:
        p0, weight = league_now, k
    else:
        p0 = (prev_makes + k * league_prev) / (prev_chances + k) * league_now / league_prev
        weight = prev_chances + k
    return min(max(p0, RATE_LIMITS[0]), RATE_LIMITS[1]), weight


def luck_z(makes, chances, p0, weight):
    """(makes - chances x p0) / the beta-binomial spread. weight: the w of baseline(). None with no chances."""
    if _missing(chances) or _missing(makes) or chances <= 0:
        return None
    variance = chances * p0 * (1 - p0) * (weight + chances) / (weight + 1)
    return (makes - chances * p0) / math.sqrt(variance)


def is_ready(games, chances, min_games, min_chances):
    """True with min_games games or more and min_chances chances or more."""
    if _missing(games) or _missing(chances):
        return False
    return games >= min_games and chances >= min_chances


def overall(zs, shared=0.0):
    """Stouffer: the sum of the z / the square root of their count. None values do not count. None if none.

    shared: the correlation of two of the z, here PTS and 3PM. The count gets + 2 x shared.
    """
    values = [z for z in zs if not _missing(z)]
    return sum(values) / math.sqrt(len(values) + 2 * shared) if values else None


def add_points(frame):
    """frame with the makes and the chances of each kind of shot, or None when frame has no shot columns."""
    if frame is None or not set(SHOT_COLUMNS) <= set(frame.columns):
        return None
    return frame[["nba_id", *SHOT_COLUMNS]].assign(
        **{f"shot_{k}_makes": makes(frame) for _, k, makes, _ in SHOTS},
        **{f"shot_{k}_chances": chances(frame) for _, k, _, chances in SHOTS},
    )


def shot_rates(frame):
    """{kind of shot: the league rate} of add_points(). None with no frame or no attempts."""
    out = {}
    for _, kind, _, _ in SHOTS:
        chances = 0 if frame is None else frame[f"shot_{kind}_chances"].sum()
        out[kind] = frame[f"shot_{kind}_makes"].sum() / chances if chances > 0 else None
    return out


def points_luck(row, prev, k, now, before):
    """(points, shots, expected points, variance, the part of the variance from 3-pointers) of a player.

    row, prev: his rows of add_points() this season and in the past season (None with no row). k: the k of
    [players.luck]. now, before: shot_rates() of the two seasons.
    """
    points = shots = expected = variance = threes = 0.0
    for worth, kind, _, _ in SHOTS:
        made, n = row[f"shot_{kind}_makes"], row[f"shot_{kind}_chances"]
        if now[kind] is None or not n:
            continue
        past = (None, None) if prev is None else (prev[f"shot_{kind}_makes"], prev[f"shot_{kind}_chances"])
        p0, weight = baseline(*past, k[kind], before[kind], now[kind])
        part = worth**2 * n * p0 * (1 - p0) * (weight + n) / (weight + 1)
        points, shots, expected = points + worth * made, shots + n, expected + worth * n * p0
        variance += part
        threes += part if kind == "threes" else 0.0
    return points, shots, expected, variance, threes


def luck_table(current, previous, cfg):
    """One row for each player of current: the luck of each category and the overall luck.

    current, previous: frames in the shape of data/nba_stats.csv. previous can be None (no file of the past season).
    The columns: nba_id, name, name_key, team, gp, then for each category <cat>_chances_pg, <cat>_makes_pg,
    <cat>_expected_pg, <cat>_p0, <cat>_ready and <cat>_z (NaN when not ready), then luck (NaN with no ready
    category) and luck_count (the number of ready categories).
    """
    s = settings(cfg)
    now = league_rates(current)
    before = league_rates(previous) if previous is not None else dict.fromkeys(CATEGORIES)
    past = previous.set_index("nba_id") if previous is not None else None
    shots, shots_past = add_points(current), add_points(previous)
    shot_now, shot_before = shot_rates(shots), shot_rates(shots_past)
    shots_past = None if shots_past is None else shots_past.set_index("nba_id")
    out = []
    for i, row in enumerate(current.itertuples(index=False)):
        rec = {key: getattr(row, key) for key in ("nba_id", "name", "name_key", "team", "gp")}
        prev = past.loc[row.nba_id] if past is not None and row.nba_id in past.index else None
        games = row.gp if row.gp else math.nan
        zs, corr = [], 0.0
        if shots is None:
            y = n = expected = variance = math.nan
        else:
            old = shots_past.loc[row.nba_id] if shots_past is not None and row.nba_id in shots_past.index else None
            y, n, expected, variance, threes = points_luck(shots.iloc[i], old, s["k"], shot_now, shot_before)
            corr = math.sqrt(threes / variance) if variance else 0.0  # the correlation of the PTS z and the 3PM z
        ready = shots is not None and variance > 0 and is_ready(row.gp, n, s["min_games"], s["min_chances"]["pts"])
        z = (y - expected) / math.sqrt(variance) if ready else None
        rec["pts_chances_pg"], rec["pts_makes_pg"], rec["pts_expected_pg"] = n / games, y / games, expected / games
        rec["pts_p0"] = expected / n if n else math.nan  # the expected points of a shot
        rec["pts_ready"], rec["pts_z"] = ready, math.nan if z is None else z
        zs.append(z)
        for cat in CHANCE_CATEGORIES:
            makes, chances = getattr(row, f"{cat}_makes"), getattr(row, f"{cat}_chances")
            prev_makes = prev[f"{cat}_makes"] if prev is not None else None
            prev_chances = prev[f"{cat}_chances"] if prev is not None else None
            if now[cat] is None:  # no player has chances in this category
                p0, weight = math.nan, None
            else:
                p0, weight = baseline(prev_makes, prev_chances, s["k"][cat], before[cat], now[cat])
            ready = weight is not None and is_ready(row.gp, chances, s["min_games"], s["min_chances"][cat])
            z = luck_z(makes, chances, p0, weight) if ready else None
            rec[f"{cat}_chances_pg"] = chances / games
            rec[f"{cat}_makes_pg"] = makes / games
            rec[f"{cat}_expected_pg"] = chances * p0 / games
            rec[f"{cat}_p0"] = p0
            rec[f"{cat}_ready"] = ready
            rec[f"{cat}_z"] = math.nan if z is None else z
            zs.append(z)
        luck = overall(zs, corr if rec["pts_ready"] and rec["threes_ready"] else 0.0)
        rec["luck"] = math.nan if luck is None else luck
        rec["luck_count"] = sum(z is not None for z in zs)
        out.append(rec)
    return pd.DataFrame(out)


def by_name_key(table):
    """{name_key: the row of table as a dict}. table: luck_table() or read_luck(). None gives {}.

    A fantasy name finds its luck row by common.name_key(). With two rows of one key, the first row stays.
    A value that is NaN in table is None in the dict.
    """
    if table is None:
        return {}
    out = {}
    for rec in table.to_dict("records"):
        out.setdefault(rec["name_key"], {k: None if _missing(v) else v for k, v in rec.items()})
    return out


def verdict(luck):
    """The words for an overall luck: within EXPECTED_Z of 0 he plays as expected, from STRONG_Z it is clear."""
    if abs(luck) < EXPECTED_Z:
        return "As expected"
    side = "Overperforming" if luck > 0 else "Underperforming"
    return side if abs(luck) >= STRONG_Z else f"Slightly {side.lower()}"


def standing(value, population):
    """(percentile, rank) of value in population. The percentile is mid-rank, from 1 to 99. Rank 1 is the luckiest."""
    below, equal = sum(v < value for v in population), sum(v == value for v in population)
    pct = round(100 * (below + equal / 2) / len(population))
    return min(99, max(1, pct)), len(population) - below - equal + 1


def card_record(row, cats, zs):
    """The "luck" field of a player record from his row of by_name_key(), or None with no row.

    cats: the categories in card order. zs: {category or "luck": the values of all players}, for standing().
    The field has gp, z (the overall luck, or None with no ready category), verdict, pct and rank (or None), and rows.
    Each row has cat, act, exp and ch (a game), z and pct (None when not ready) and n (chances).
    """
    if row is None:
        return None

    def num(value, digits):
        return None if value is None else round(float(value), digits)

    gp = int(row["gp"] or 0)
    rows = [
        {
            "cat": LABELS[c],
            "act": num(row[f"{c}_makes_pg"], 2),
            "exp": num(row[f"{c}_expected_pg"], 2),
            "ch": num(row[f"{c}_chances_pg"], 1),
            "n": round((row[f"{c}_chances_pg"] or 0) * gp),
            "z": num(row[f"{c}_z"], 2),
            "pct": None if row[f"{c}_z"] is None else standing(row[f"{c}_z"], zs[c])[0],
        }
        for c in cats
        if c in CATEGORIES
    ]
    z = num(row["luck"], 2)
    pct, rank = (None, None) if z is None else standing(row["luck"], zs["luck"])
    words = None if z is None else verdict(z)
    return {"gp": gp, "z": z, "verdict": words, "pct": pct, "rank": rank, "rows": rows}


def attach(records, table, overrides, cfg):
    """Add the "luck" field of card_record() to each record of data.player_records(). table: read_luck(), or None.

    Return the luck meta of the player file: zones (ZONES), players (the players with an overall luck), min_games and
    min_chances by category label. No table: each "luck" is None and so is the meta.
    """
    if table is None:
        for r in records:
            r["luck"] = None
        return None
    found, to_yahoo = {}, yahoo_keys(overrides)
    for key, row in by_name_key(table).items():
        found.setdefault(to_yahoo.get(key, key), row)
    every = list(by_name_key(table).values())
    zs = {c: [r[f"{c}_z"] for r in every if r[f"{c}_z"] is not None] for c in CATEGORIES}
    zs["luck"] = [r["luck"] for r in every if r["luck"] is not None]
    for r in records:
        r["luck"] = card_record(found.get(common.name_key(r["name"])), list(cfg["weights"]), zs)
    s = settings(cfg)
    return {
        "zones": list(ZONES),
        "players": len(zs["luck"]),
        "min_games": s["min_games"],
        "min_chances": {LABELS[c]: n for c, n in s["min_chances"].items()},
    }


def z_text(z):
    """The z with its sign and 2 decimals, for example "+1.23" or "−0.40". None (or NaN) gives an en dash."""
    if _missing(z):
        return "–"
    sign = "+" if z > 0 else MINUS if z < 0 else ""
    return f"{sign}{abs(z):.2f}"


def read_luck(cfg, data_dir=None):
    """luck_table() of the files in data_dir (default data/). None when data/nba_stats.csv is missing.

    The past season comes from [league] espn_season: 2027 reads data/nba_stats_2025-26.csv. A missing file of the
    past season gives each player the league rate of this season as p0.
    """
    folder = data_dir or common.DATA
    current_file = folder / "nba_stats.csv"
    if not current_file.exists():
        return None
    past_file = folder / f"nba_stats_{nba_season(cfg['league']['espn_season'] - 1)}.csv"
    previous = pd.read_csv(past_file) if past_file.exists() else None
    return luck_table(pd.read_csv(current_file), previous, cfg)
