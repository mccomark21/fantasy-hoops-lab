import copy
from dataclasses import replace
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


def _il_league():
    league = _league()
    league["A"] = [*league["A"][:2], _p("Athree", "BOS", ("C",), slot="IL")]
    return league


def test_the_drops_are_active_players_who_are_not_untouchable():
    assert pc.drop_candidates(_il_league()["A"], ["aone"]) == ["Atwo"]
    assert pc.drop_candidates(_league()["A"]) == ["Aone", "Atwo", "Athree"]


def test_best_drop_never_drops_an_il_or_untouchable_player():
    board = pc.playoff_board(_il_league(), LINES, RANKS, _days(), CFG, "A")
    fa = board.ranked(_p("FA", "BOS", ("C",)))
    drop, change = pc.best_drop(board, fa, ["Aone"])
    assert drop == "Atwo" and change.mean == board.after(give=["Atwo"], get=[fa]).mean
    assert pc.best_drop(board, fa, ["Aone", "Atwo"]) is None


def test_best_drop_picks_the_drop_with_the_best_mean_playoff_win_chance():
    board = _board()
    fa = board.ranked(_p("FA", "BOS", ("C",)))
    drop, change = pc.best_drop(board, fa)
    assert change.mean == max(board.after(give=[d], get=[fa]).mean for d in ("Aone", "Atwo", "Athree"))
    assert drop in ("Aone", "Atwo", "Athree")


def test_the_week_board_adds_the_current_score_to_the_games_left():
    board = pc.playoff_board(_il_league(), LINES, RANKS, _days(), CFG, "A")
    days = pc.week_days([date(2027, 1, 4), date(2027, 1, 5)], {date(2027, 1, 4): {"BOS", "NYK"}})
    week = pc.week_board(board, _league()["B"], days, {"pts": 100.0}, {"pts": 90.0})
    assert [p.name for p in week.mine] == ["Aone", "Atwo"]
    assert all(p.rank is not None for p in week.theirs)
    mine = week.totals(week.mine, week.score_mine)
    assert mine["pts"] == pytest.approx(100.0 + 20.0 * (1.0 + 0.6))
    assert mine["blk"] == pytest.approx(1.0 * (1.0 + 0.6))
    fa = board.ranked(_p("FA", "BOS", ("C",)))
    assert week.after("Atwo", fa) > 0
    assert week.after("Atwo", board.ranked(_p("Done", "MIA", ("C",)))) < 0


def test_a_far_lead_in_the_current_score_leaves_little_change_in_the_week():
    board = _board()
    days = pc.week_days([date(2027, 1, 4)], {date(2027, 1, 4): {"BOS"}})
    lead = {k: 1000.0 for k in ("pts", "reb", "ast", "threes", "stl", "blk")}
    week = pc.week_board(board, _league()["B"], days, lead, {})
    assert week.base > 0.99
    assert abs(week.after("Athree", board.ranked(_p("FA", "BOS", ("C",))))) < 0.01


def test_best_drop_counts_a_move_only_if_the_free_agent_makes_the_playoff_pool():
    league = _league()
    league["A"] = [*league["A"], _p("Bthree", "BOS", ("PF",), slot="IL")]  # 4 players for 3 spots
    board = pc.playoff_board(league, LINES, RANKS, _days(), CFG, "A")
    assert pc.best_drop(board, board.ranked(_p("Done", "BOS", ("C",)))) is None
    drop, change = pc.best_drop(board, board.ranked(_p("FA", "BOS", ("C",))))
    assert "FA" in {p.name for p in change.pool.players}


# Games out (#310) ------------------------------------------------------------------------------------------------


def replace_status(player, status):
    return replace(player, status=status)


def _sched(rows):
    return pd.DataFrame(rows, columns=["date", "team"])


def test_games_missed_follows_the_status_rule():
    assert pc.games_missed(RosterPlayer("X", "BOS", ("C",), status="O"), 4) == 4
    assert pc.games_missed(RosterPlayer("X", "BOS", ("C",), status="NA"), 4) == 4
    assert pc.games_missed(RosterPlayer("X", "BOS", ("C",), status_name="Suspended"), 4) == 4
    assert pc.games_missed(RosterPlayer("X", "BOS", ("C",), status="OFS"), 4) is None
    assert pc.games_missed(RosterPlayer("X", "BOS", ("C",), status_name="Out For Season"), 4) is None
    for status in ("", "GTD", "DTD", "Q", "INJ"):
        assert pc.games_missed(RosterPlayer("X", "BOS", ("C",), status=status), 4) == 0


def test_back_day_is_the_game_after_the_missed_games_from_today():
    sched = _sched([("2026-12-15", "BOS"), ("2026-12-16", "BOS"), ("2026-12-18", "BOS"), ("2026-12-20", "BOS")])
    games = pc.team_games(sched, date(2026, 12, 16))
    assert games == {"BOS": [date(2026, 12, 16), date(2026, 12, 18), date(2026, 12, 20)]}
    out = RosterPlayer("X", "BOS", ("C",), status="O")
    assert pc.back_day(out, games, 2) == date(2026, 12, 20)
    assert pc.back_day(out, games, 3) == pc.NEVER
    assert pc.back_day(replace_status(out, "OFS"), games, 0) == pc.NEVER
    assert pc.back_day(replace_status(out, "Q"), games, 2) is None


def _all_days_from(start):
    """A team_games() map where each team of _days() plays each day from start to the last playoff day."""
    days = pd.date_range(start, date(2027, 3, 17)).date
    return {t: list(days) for t in ("BOS", "NYK", "MIA", "LAL")}


def test_an_out_player_does_not_count_at_full_strength_in_the_playoffs():
    league = _league()
    league["A"][0] = replace_status(league["A"][0], "O")
    full = pc.playoff_board(league, LINES, RANKS, _days(), CFG, "A")
    # Back on the second playoff day: he misses 1 of his 6 playoff games.
    cfg = copy.deepcopy(CFG)
    cfg["team_value"]["games_out"] = (date(2027, 3, 8) - date(2027, 1, 1)).days + 1
    games = _all_days_from(date(2027, 1, 1))
    part = pc.playoff_board(league, LINES, RANKS, _days(), cfg, "A", games)
    assert sum(g["Aone"] for g in full.pools["A"].games.values()) == 6
    assert sum(g["Aone"] for g in part.pools["A"].games.values()) == 5
    assert part.base.mean < full.base.mean


def test_an_out_player_who_is_back_before_the_playoffs_counts_in_full():
    league = _league()
    league["A"][0] = replace_status(league["A"][0], "O")
    full = pc.playoff_board(_league(), LINES, RANKS, _days(), CFG, "A")
    cfg = copy.deepcopy(CFG)
    cfg["team_value"]["games_out"] = 10
    back = pc.playoff_board(league, LINES, RANKS, _days(), cfg, "A", _all_days_from(date(2027, 1, 1)))
    assert back.base.mean == pytest.approx(full.base.mean)


def test_an_added_free_agent_who_is_out_gets_his_back_day():
    games = _all_days_from(date(2027, 1, 1))
    board = pc.playoff_board(_league(), LINES, RANKS, _days(), CFG, "A", games)
    fa = RosterPlayer("FA", "BOS", ("C",), status="OFS")
    healthy = board.after(give=("Athree",), get=(RosterPlayer("FA", "BOS", ("C",)),))
    out = board.after(give=("Athree",), get=(fa,))
    assert sum(g.get("FA", 0) for g in out.pool.games.values()) == 0
    assert out.mean < healthy.mean
