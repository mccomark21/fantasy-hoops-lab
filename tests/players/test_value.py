from datetime import date, timedelta

import pandas as pd

from fantasyhoops.core.common import load_config
from fantasyhoops.players import categories, value
from fantasyhoops.players.data import Signal

LINE = {"pts": 12, "reb": 5, "ast": 3, "threes": 2, "stl": 0, "blk": 3}
SHOTS = {"threes": (2, 5), "twos": (3, 6), "ft": (0, 0)}
CATS = ["pts", "reb", "ast", "threes", "stl", "blk"]
SCALE = pd.DataFrame({c: [1.0, 1.0] for c in CATS}, index=["mean", "std"])
CFG = {**load_config(), "weights": dict.fromkeys(CATS, 1.0)}
NO_OVERRIDES = pd.DataFrame(columns=["player_id", "name", "espn_name", "yahoo_name", "team"])


def games(n, line=LINE):
    return [
        value.Game(
            str(i), date(2026, 10, 20) + timedelta(i), "SA", i % 2 == 0, i == n - 1, dict(line), SHOTS, 30.0, 20.0
        )
        for i in range(n)
    ]


def test_a_dud_is_below_0_and_a_spike_is_at_the_top_30_level_or_more():
    assert [value.kind(v, 4.0) for v in (-0.01, 0, 3.99, 4.0, 7)] == ["dud", "normal", "normal", "spike", "spike"]
    assert value.kind(9, None) == "normal"  # no top-30 level: no spike


def test_the_top_30_level_is_the_val_at_rank_30():
    vals = [float(v) for v in range(40)] + [None]
    assert value.spike_level(vals, 30) == 10.0  # 39 is rank 1, 10 is rank 30
    assert value.spike_level([3.0, 1.0, None], 30) == 1.0  # fewer Vals: the last one
    assert value.spike_level([None], 30) is None


def test_the_consistency_signal_needs_10_games_and_a_rate_of_40_percent():
    def record(n, duds, spikes, least=10):
        return {"value": {"n": n, "consistency_min": least, "rate_flag": 0.4, "duds": duds, "spikes": spikes}}

    assert value.consistency_signal(record(9, 9, 0)) is None  # under 10 games: no signal
    assert value.consistency_signal(record(10, 4, 0)) == Signal("Consistency", "value", False, "Duds: 4 of 10 games")
    assert value.consistency_signal(record(10, 1, 4)) == Signal("Consistency", "value", True, "Spikes: 4 of 10 games")
    assert value.consistency_signal(record(10, 3, 3)) is None
    assert value.consistency_signal(record(5, 2, 0, least=5)) == Signal(
        "Consistency", "value", False, "Duds: 2 of 5 games"
    )
    assert value.consistency_signal({"value": {"n": 0, "empty": value.NO_VAL}}) is None
    assert value.consistency_signal({}) is None


def box_rows():
    base = {"team": "UTAH", "fgm": 0, "fga": 0, "fg3a": 0, "ftm": 0, "fta": 0, "oreb": 0, "dreb": 0, "tov": 0}
    rows = []
    for gid, day, opp, played in (("2", "2026-10-23", "NO", "True"), ("1", "2026-10-21", "MEM", "True")):
        rows.append(
            {
                **base,
                "game_id": gid,
                "date": day,
                "opponent": opp,
                "player_id": "9",
                "player": "Ace Bailey",
                "starter": "False",
                "played": played,
                **{col: 1 for col in value.BOX_COLUMNS.values()},
            }
        )
    rows.append({**rows[0], "game_id": "3", "date": "2026-10-25", "played": "False"})
    rows.append({**rows[0], "player_id": "8", "player": "Luguentz Dort"})
    return pd.DataFrame(rows)


def test_box_games_keep_the_played_games_by_date_with_the_yahoo_name():
    overrides = pd.DataFrame(
        [{"player_id": "1", "name": "Lu Dort", "espn_name": "Luguentz Dort", "yahoo_name": "Lu Dort", "team": "OKC"}]
    )
    found = value.box_games(box_rows(), {"2": True}, overrides)
    assert set(found) == {"ace bailey", "lu dort"}
    ace = found["ace bailey"]
    assert [g.game_id for g in ace] == ["1", "2"] and [g.close for g in ace] == [False, True]
    assert ace[0].opponent == "MEM" and ace[0].started is False and ace[0].line["threes"] == 1.0
    assert value.box_games(pd.DataFrame(), {}, overrides) == {}


def test_two_games_on_one_date_keep_the_order_of_the_game_id():
    """ESPN can list a traded player in two games of one date. The order must not change between two runs."""
    rows = box_rows().iloc[:2].assign(date="2026-10-21")
    assert [g.game_id for g in value.box_games(rows, {}, NO_OVERRIDES)["ace bailey"]] == ["1", "2"]


def test_box_games_have_the_shots_the_usage_and_the_minutes_of_the_log():
    rows = box_rows().iloc[:2].assign(fgm=5, fga=9, fg3m=2, fg3a=4, ftm=1, fta=2, min=20, usg=[None, 25.5])
    first, second = value.box_games(rows, {}, NO_OVERRIDES, {("1", "9"): 20.4})["ace bailey"]
    assert first.shots == {"threes": (2, 4), "twos": (3, 5), "ft": (1, 2)}
    assert (first.minutes, first.usage) == (20.4, 25.5)
    assert (second.minutes, second.usage) == (20, None)  # no log entry: the box-score minutes
    assert value.box_games(rows.drop(columns="fta"), {}, NO_OVERRIDES)["ace bailey"][0].shots is None


def test_attach_gives_each_record_a_block_or_an_empty_box_text():
    records = [
        {"slug": "ace-bailey", "name": "Ace Bailey", "val": 1.0},
        {"slug": "no-games", "name": "No Games", "val": 2.0},
    ]
    mine = games(2) + games(1, dict.fromkeys(CATS, 0.0))
    meta = value.attach(records, {"ace bailey": mine}, NO_OVERRIDES, SCALE, 0.0, CFG)
    block = records[0]["value"]
    assert (block["n"], block["duds"], block["spikes"]) == (3, 1, 2)
    assert [g["v"] for g in block["games"]] == [19.0, 19.0, -6.0]  # the sum of z, minus a replacement of 0
    assert records[1]["value"] == {"n": 0, "empty": value.NO_GAMES}
    assert meta["spike"] == 1.0 and meta["tiers"] == [] and meta["pool_games"] is None  # 1 player: too early
    assert meta["past_season"] is None and meta["cap"] == 9
    assert value.attach(records, {}, NO_OVERRIDES, SCALE, None, CFG) is None
    assert records[0]["value"] == {"n": 0, "empty": value.NO_VAL}


def test_config_toml_holds_the_settings_of_the_value_quadrant():
    """The numbers of the sample that the owner approved on 2026-12-06 (#281)."""
    s = value.settings(load_config())
    assert (s["chart_games"], s["recent"], s["tier_ranks"], s["tier_games"]) == (10, 5, [10, 30, 60, 100], 10)
    assert (s["heat_cut"], s["word_cut"], s["color_from"], s["color_full"]) == (1.0, 2.0, 0.5, 2.5)
    assert (s["flat_cut"], s["other_cut"], s["usage_cut"], s["cap"]) == (2, 1.0, 3, 9)
    assert (s["consistency_min_games"], s["rate_flag"], s["spike_rank"]) == (10, 0.4, 30)


def test_a_row_with_0_minutes_is_not_a_game_played():
    """#281: ESPN gives a 0-minute row to a player who was not on the floor. No number of the card counts it."""
    row = {**box_rows().iloc[0].to_dict(), "player": "Ace Bailey", "player_id": "9", "played": "True", "min": 30}
    days = [{**row, "game_id": str(i), "date": f"2026-11-{i + 1:02d}"} for i in range(11)]
    zero = {**row, "game_id": "99", "date": "2026-11-20", "min": 0, **dict.fromkeys(value.BOX_COLUMNS.values(), 0)}
    other = [{**r, "player": "Bo Two", "player_id": "8"} for r in days]
    cfg = {**CFG, "players": {**CFG["players"], "value": {**value.settings(CFG), "tier_players": 1}}}

    def block(rows):
        records = [{"slug": "ace-bailey", "name": "Ace Bailey", "val": 1.0}]
        found = value.box_games(pd.DataFrame(rows), {}, NO_OVERRIDES)
        meta = value.attach(records, found, NO_OVERRIDES, SCALE, 0.0, cfg)
        return records[0]["value"], meta["pool"]

    with_zero = block([*days, zero, *other])
    assert with_zero == block([*days, *other])  # the ranks, the last 5, the last 10, the duds and the pool
    assert with_zero[0]["n"] == 11 and with_zero[0]["games"][-1]["d"] == "Nov 11"
    assert block([*days[:9], zero, *other])[1] == 1  # 9 games and the 0-minute row: not in the 10-game pool
    lines = categories.season_lines(pd.DataFrame([*days, zero]), NO_OVERRIDES, CATS)
    assert lines.loc["ace bailey", "games"] == 11 and lines.loc["ace bailey", "pts"] == 1.0
    blank = [{**days[0], "min": None}]
    assert len(value.box_games(pd.DataFrame(blank), {}, NO_OVERRIDES)["ace bailey"]) == 1  # no minutes value: it counts
