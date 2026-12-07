from datetime import date

import pandas as pd
import pytest

from fantasyhoops.players import spread
from fantasyhoops.players.value import Game

CFG = {"weights": {"pts": 1.0}}
NO_OVERRIDES = pd.DataFrame(columns=["player_id", "name", "espn_name", "yahoo_name", "team"])


def games(values):
    return [Game(str(i), date(2026, 10, 21), "SA", True, False, {"pts": v}) for i, v in enumerate(values)]


def attach(players):
    """The "cats" of each player after spread.attach(). players: {name: the points of his games}."""
    records = [{"name": n, "cats": {"rows": [{"cat": "PTS"}]}} for n in players] + [{"name": "No Cats"}]
    spread.attach(records, {n.lower(): games(v) for n, v in players.items()}, NO_OVERRIDES, CFG)
    assert "cats" not in records[-1]
    return [r["cats"] for r in records[:-1]]


def test_the_box_has_the_quartiles_and_an_outlier_is_a_dot():
    assert spread.box_plot([10, 11, 12, 13, 14]) == ([10, 11, 12, 13, 14], [])
    box, dots = spread.box_plot([10, 11, 12, 13, 14, 15, 16, 40, 40])
    assert box == [10, 12, 14, 16, 16] and dots == [40]  # two games of 40 give one dot


def test_a_whisker_never_ends_inside_the_box():
    # The third quartile (16) is between 10 and 34, and 34 is out of reach.
    box, dots = spread.box_plot([10, 10, 10, 10, 10, 34, 34])
    assert box[4] >= box[3] and box[0] <= box[1]
    assert dots in ([], [34])


def test_under_5_games_there_is_no_box_and_each_game_is_a_dot():
    assert spread.box_plot([7, 3, 7, 1]) == (None, [1, 3, 7])
    assert spread.box_plot([]) == (None, [])


def test_attach_adds_the_average_the_sd_and_the_range():
    five, two, none = attach({"A Five": [10, 12, 14, 16, 18], "B Two": [4, 8], "C None": []})
    row = five["rows"][0]
    assert five["games"] == 5 and row["top"] == spread.TOP["pts"]
    assert (row["avg"], row["sd"], row["low"], row["high"]) == (14, 3.16, 10, 18)
    assert (two["rows"][0]["avg"], two["rows"][0]["sd"], two["rows"][0]["dots"]) == (6, None, [4, 8])
    assert none["games"] == 0 and none["rows"][0]["avg"] is None and none["rows"][0]["low"] is None
    assert none["swing_note"] == {"most": None, "least": None}


def test_the_swing_is_the_sd_against_the_usual_sd_for_the_average():
    assert spread.usual_sd([(1, 1), (4, 2), (9, 3)]) == pytest.approx((0, 0.5))  # SD = the square root of the average
    assert spread.usual_sd([(1, 1), (4, 2)]) is None  # too few players for a fit
    usual = {f"Usual {chr(65 + i) * 4}": [a - 4, a + 4] * 5 for i, a in enumerate(range(10, 30))}
    found = attach({**usual, "Wild One": [2, 38] * 5, "Calm One": [19, 21] * 5, "Few Games": [2, 38] * 4})
    wild, calm, few = found[-3:]
    assert wild["swing_note"]["most"][0] == "PTS" and wild["swing_note"]["most"][1] > spread.SWING_HIGH
    assert calm["swing_note"]["least"][1] < spread.SWING_LOW and calm["swing_note"]["most"] is None
    assert few["rows"][0]["swing"] is None  # 8 games: a swing needs 10
