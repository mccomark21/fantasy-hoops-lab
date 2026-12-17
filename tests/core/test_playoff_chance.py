import copy
from datetime import date

import pandas as pd
import pytest

from fantasyhoops.core import playoff_chance as pc
from fantasyhoops.core import team_value as tv
from fantasyhoops.core.common import load_config, name_key
from fantasyhoops.core.roster import Day, RosterPlayer

CFG = copy.deepcopy(load_config())
CFG["league"]["roster_spots"] = 3
CFG["team_value"]["opponents"] = 2


def _days():
    """2 weeks of 3 days. BOS, NYK and MIA play each day. LAL plays 1 day of each week."""
    out = []
    for w, d0 in (("wk19", 8), ("wk20", 15)):
        for k in range(3):
            teams = {"BOS", "NYK", "MIA"} | ({"LAL"} if k == 0 else set())
            out.append(Day(date(2027, 3, d0 + k), w, teams=frozenset(teams)))
    return out


def _line(scale):
    base = {"pts": 20.0, "reb": 8.0, "ast": 5.0, "threes": 2.0, "stl": 1.0, "blk": 1.0, "to": 2.0}
    out = {k: v * scale for k, v in base.items()}
    return out | {"fgm": 8.0 * scale, "fga": 17.0 * scale, "ftm": 3.0 * scale, "fta": 4.0 * scale}


def _p(name, team="BOS", pos=("C",), slot=""):
    return RosterPlayer(name, team, pos, slot=slot)


# name_key() drops digits, so the names use words.
SCALES = {
    "Aone": 1.0,
    "Atwo": 0.6,
    "Athree": 0.5,
    "Bone": 1.4,
    "Btwo": 1.3,
    "Bthree": 0.4,
    "Cone": 0.9,
    "Ctwo": 0.8,
    "Cthree": 0.7,
}
SCALES |= {"Done": 0.3, "Dtwo": 0.3, "Dthree": 0.3, "FA": 1.5}
TEAMS = {"BOS": ("A", "B"), "NYK": ("C",), "MIA": ("D",)}


def _league():
    pos = {"one": ("PG",), "two": ("SF",), "three": ("C",)}
    team_of = {"A": "BOS", "B": "NYK", "C": "MIA", "D": "BOS"}
    return {t: [_p(f"{t}{k}", team_of[t], pos[k]) for k in pos] for t in "ABCD"}


LINES = {name_key(n): _line(s) for n, s in SCALES.items()}
RANKS = {name_key(n): r for r, n in enumerate(sorted(SCALES, key=lambda n: -SCALES[n]), 1)}


def _board():
    return pc.playoff_board(_league(), LINES, RANKS, _days(), CFG, "A")


def test_stat_lines_give_per_game_keys_of_the_model_by_the_yahoo_name_key():
    proj = pd.DataFrame(
        [
            dict(
                player_id=1,
                first_name="Al",
                last_name="Horford",
                games=10,
                field_goals=50,
                field_goals_attempted=100,
                free_throws=20,
                free_throws_attempted=25,
                threes=10,
                offensive_rebounds=10,
                defensive_rebounds=40,
                assists=30,
                steals=5,
                blocks=8,
                turnovers=12,
            ),
            dict(
                player_id=2,
                first_name="No",
                last_name="Games",
                games=0,
                field_goals=0,
                field_goals_attempted=0,
                free_throws=0,
                free_throws_attempted=0,
                threes=0,
                offensive_rebounds=0,
                defensive_rebounds=0,
                assists=0,
                steals=0,
                blocks=0,
                turnovers=0,
            ),
        ]
    )
    overrides = pd.DataFrame({"player_id": ["1"], "yahoo_name": ["Al Horford Jr."]})
    lines = pc.stat_lines(proj, overrides)
    assert list(lines) == [name_key("Al Horford Jr.")]
    line = lines[name_key("Al Horford Jr.")]
    assert set(tv.model(CFG).stat_keys()) <= set(line)
    assert line["pts"] == pytest.approx((2 * 50 + 10 + 20) / 10)
    assert (line["fgm"], line["fga"], line["to"]) == pytest.approx((5.0, 10.0, 1.2))


def test_the_board_ranks_the_rosters_and_picks_the_best_other_teams_as_opponents():
    board = _board()
    assert {p.name: p.rank for p in board.rosters["A"]}["Aone"] == RANKS[name_key("Aone")]
    assert board.opponents[0] == "B" and len(board.opponents) == 2
    assert 0 <= board.base.mean <= 1


def test_a_free_agent_add_scores_against_the_opponents_of_the_baseline():
    board = _board()
    change = board.after(give=["Athree"], get=[_p("FA", "BOS", ("C",))])
    assert change.other_wins is None and change.other_pool is None
    assert change.mean > 0 and change.outlook.mean == pytest.approx(board.base.mean + change.mean)
    assert "FA" in {p.name for p in change.pool.players}
    assert change.base_pool.players == board.pools["A"].players


def test_a_trade_changes_both_rosters_and_gives_the_other_team_change_of_expected_wins():
    board = _board()
    theirs = {p.name: p for p in board.rosters["B"]}
    change = board.after(give=["Athree"], get=[theirs["Bone"]], other="B")
    assert "Athree" in {p.name for p in change.other_pool.players}
    assert change.mean > 0 and change.other_wins < 0
    assert board.opponents == _board().opponents


def test_the_pool_keeps_il_players_and_cuts_the_rest():
    board = _board()
    pool = board.pool([board.ranked(_p("FA", slot="IL")), *board.rosters["A"]])
    assert [p.name for p in pool.players] == ["FA", "Aone", "Atwo"] and [p.name for p in pool.cut] == ["Athree"]


def test_no_opponents_and_no_other_teams_give_a_clear_error():
    with pytest.raises(ValueError, match="1 or more opponents"):
        tv.playoff_outlook({"wk19": {}}, {}, tv.model(CFG))
    with pytest.raises(ValueError, match="1 or more other teams"):
        tv.expected_category_wins({"A": {}}, "A", [], tv.model(CFG))
    with pytest.raises(ValueError):
        pc.playoff_board({"A": []}, LINES, RANKS, _days(), CFG, "A")
