import pandas as pd
import pytest

from fantasyhoops.core import common
from fantasyhoops.players import trend

CFG = {
    "players": {
        "trend": {"window": 10, "need": 5, "cut": 1.5, "usage_min": 15, "prior_games": 4},
        "value": {"chart_games": 10},
    }
}
S = trend.settings(CFG)
NO_OVERRIDES = pd.DataFrame(columns=["player_id", "name", "espn_name", "yahoo_name", "team"])


def box(minutes, usage=None, played=None, player="Ace Bailey", pid="9"):
    """Box-score rows of one player, one game each day from 2026-10-21. None in played: a DNP row."""
    usage = usage or [20.0] * len(minutes)
    rows = []
    for i, (m, u) in enumerate(zip(minutes, usage)):
        dnp = m is None
        rows.append(
            {
                "game_id": str(100 + i),
                "date": f"{pd.Timestamp('2026-10-21') + pd.Timedelta(days=i):%Y-%m-%d}",
                "opponent": "UTAH",
                "player_id": pid,
                "player": player,
                "played": not dnp,
                "min": None if dnp else m,
                "usg": None if dnp else u,
            }
        )
    return pd.DataFrame(rows)


def one(minutes, usage=None, prior=(5.0, 5.0)):
    return trend.trend_record(box(minutes, usage), prior, S)


def games(found):
    return [s for s in found["slots"] if "dnp" not in s]


def test_the_baseline_is_the_average_of_the_last_window_games_before_the_game():
    pairs = list(enumerate([10, 20, 30, 40, 50, 60]))
    assert trend.baseline(pairs, 5, 10, 5) == 30  # the 5 games before index 5
    assert trend.baseline(pairs, 5, 3, 3) == 40  # only the last 3 of them
    assert trend.baseline(pairs, 4, 10, 5) is None  # 4 earlier games: fewer than need


def test_the_rolling_baseline_moves_with_each_game():
    found = one([20.0] * 10 + [30.0] * 10)
    assert [g["mb"] for g in games(found)] == [20 + i for i in range(10)]


def test_a_game_1_5_sd_or_more_from_its_baseline_has_the_flag():
    assert trend.flag(27.5, 20, 5, 1.5) == "up"
    assert trend.flag(27.4, 20, 5, 1.5) is None
    assert trend.flag(12.5, 20, 5, 1.5) == "down"
    assert trend.flag(12.6, 20, 5, 1.5) is None
    assert trend.flag(40, None, 5, 1.5) is None and trend.flag(40, 20, None, 1.5) is None


def test_the_sd_is_the_season_sd_with_the_shown_games_left_out():
    early = [20.0, 22.0, 24.0, 26.0, 28.0, 20.0, 22.0, 24.0, 26.0, 28.0]
    found = one(early + [40.0] * 10)
    assert found["msd"] == pytest.approx(pd.Series(early).std(), abs=0.01)


def test_with_fewer_than_5_games_left_out_the_sd_mixes_the_league_spread():
    found = one([20.0, 30.0] + [25.0] * 10, prior=(6.0, 5.0))
    assert found["msd"] == pytest.approx(((50 + 4 * 36) / (1 + 4)) ** 0.5, abs=0.01)
    assert trend.spread([], None, S) is None


def test_a_game_with_fewer_than_5_earlier_games_gets_no_baseline_and_no_color():
    found = one([5.0, 5.0, 5.0, 5.0, 40.0, 40.0], prior=(3.0, 3.0))
    g = games(found)
    assert [x["mb"] for x in g] == [None] * 5 + [12.0]
    assert [x["mf"] for x in g] == [None] * 5 + ["up"]


def test_usage_counts_only_games_of_15_minutes_or_more():
    minutes = [30.0] * 10 + [14.0, 30.0]
    usage = [20.0] * 10 + [60.0, 20.0]
    g = games(one(minutes, usage))
    low, after = g[-2], g[-1]
    assert low["uf"] is None and low["ub"] == 20  # a low game has a baseline for the line, but no color
    assert after["ub"] == 20  # the low game is not in the baseline of the next game


def test_a_usage_flag_needs_5_earlier_games_of_15_minutes_or_more():
    minutes = [10.0] * 8 + [30.0] * 4 + [30.0]
    usage = [20.0] * 12 + [60.0]
    g = games(one(minutes, usage))
    assert g[-1]["ub"] is None and g[-1]["uf"] is None


def test_the_shown_games_are_the_last_10_games_played_with_a_slot_for_each_run_of_dnps():
    minutes = [30.0] * 6 + [None] + [30.0] * 3 + [None, None] + [30.0] * 4 + [None]
    found = one(minutes)
    assert len(games(found)) == 10
    # The 10 games start on day 4. The DNP of day 7 is in the window, then a run of 2 DNPs, then 1 DNP at the end.
    assert [s.get("dnp") for s in found["slots"]] == [None] * 3 + [1] + [None] * 3 + [2] + [None] * 4 + [1]
    assert [found["slots"][i]["d"] for i in (3, 7, 12)] == ["Oct 27", "Oct 31", "Nov 6"]


def test_a_row_of_0_minutes_is_not_a_game_and_not_a_dnp():
    rows = box([30.0] * 6 + [0.0] + [30.0])
    found = trend.trend_record(rows, (5.0, 5.0), S)
    assert len(found["slots"]) == 7 and not any("dnp" in s for s in found["slots"])


def test_trends_key_each_player_by_his_yahoo_name():
    rows = pd.concat([box([30.0] * 3), box([20.0] * 2, player="Lu Dort", pid="7")])
    found = trend.trends(rows, NO_OVERRIDES, CFG)
    assert set(found) == {"ace bailey", "lu dort"} and len(found["lu dort"]["slots"]) == 2
    assert trend.trends(pd.DataFrame(), NO_OVERRIDES, CFG) == {}


def test_on_the_data_of_2026_12_26_coby_whites_last_game_is_amber():
    """Acceptance check of #318. It needs the untracked data/box_scores.csv of 2026-12-26 or later."""
    path = common.DATA / "box_scores.csv"
    if not path.exists():
        pytest.skip("no data/box_scores.csv")
    rows = pd.read_csv(path, dtype={"game_id": str, "player_id": str})
    rows = rows[rows.date <= "2026-12-26"]
    mine = rows[rows.player == "Coby White"]
    if mine.empty or mine.date.max() != "2026-12-23":
        pytest.skip("the box scores do not match the data of 2026-12-26")
    cfg = common.load_config()
    found = trend.trends(rows, NO_OVERRIDES, cfg)["coby white"]
    shown = games(found)
    assert shown[-1]["min"] == 13 and shown[-1]["mf"] == "down"
    assert sum(g["mf"] == "up" for g in shown) <= 1
