from datetime import date
from itertools import product

import pytest

from fantasyhoops.core import team_value as tv
from fantasyhoops.core.common import load_config
from fantasyhoops.core.roster import Day, RosterPlayer

CFG = load_config()
MDL = tv.model(CFG)
SLOTS = ["PG", "SG", "SF", "PF", "C"]


def _line(**changes):
    base = {"pts": 100.0, "reb": 40.0, "ast": 25.0, "threes": 12.0, "stl": 8.0, "blk": 5.0, "to": 14.0}
    base |= {"fgm": 38.0, "fga": 80.0, "ftm": 16.0, "fta": 20.0}
    return base | changes


def test_the_model_reads_the_9_categories_and_the_pts_spread_of_the_config():
    assert MDL.cats.win_line == 5
    assert MDL.spread == {"pts": 2.0}
    assert MDL.stat_keys() == ["pts", "reb", "ast", "threes", "stl", "blk", "fgm", "fga", "ftm", "fta", "to"]
    assert CFG["team_value"]["opponents"] == CFG["league"]["playoff_teams"] - 1


def test_two_equal_teams_give_one_half_for_each_category_and_for_the_matchup():
    m = tv.matchup(_line(), _line(), MDL)
    assert m.categories == pytest.approx(dict.fromkeys(MDL.cats.head_to_head, 0.5))
    assert m.win == pytest.approx(0.5)
    assert m.expected_wins == pytest.approx(4.5)


def test_more_of_each_counting_category_wins_each_with_a_chance_above_one_half():
    more = _line(**{k: v * 1.2 for k, v in _line().items() if k in ("pts", "reb", "ast", "threes", "stl", "blk")})
    cats = tv.category_win_chances(more, _line(), MDL)
    for c in ("pts", "reb", "ast", "threes", "stl", "blk"):
        assert cats[c] > 0.5


def test_the_lower_to_total_wins_to():
    assert tv.category_win_chances(_line(to=10.0), _line(to=16.0), MDL)["to"] > 0.5
    assert tv.category_win_chances(_line(to=16.0), _line(to=10.0), MDL)["to"] < 0.5


def test_the_ratio_uses_makes_over_attempts_with_fixed_attempts():
    # FG%: .5 of 80 against .45 of 80. Var = p(1 - p) / attempts for each team.
    cats = tv.category_win_chances(_line(fgm=40.0), _line(fgm=36.0), MDL)
    var = 0.5 * 0.5 / 80 + 0.45 * 0.55 / 80
    assert cats["fg_pct"] == pytest.approx(tv._phi(0.05 / var**0.5))
    # More makes at more attempts can be a lower ratio.
    assert tv.category_win_chances(_line(fgm=40.0, fga=100.0), _line(), MDL)["fg_pct"] < 0.5


def test_a_pts_lead_is_less_sure_than_the_same_lead_in_a_category_with_spread_1():
    mdl1 = tv.Model(MDL.cats, {})
    a, b = _line(pts=110.0), _line()
    assert 0.5 < tv.category_win_chances(a, b, MDL)["pts"] < tv.category_win_chances(a, b, mdl1)["pts"]


def test_poisson_binomial_matches_a_hand_count():
    ps = [0.2, 0.5, 0.9]
    hand = [0.0] * 4
    for wins in product([0, 1], repeat=3):
        q = 1.0
        for w, p in zip(wins, ps):
            q *= p if w else 1 - p
        hand[sum(wins)] += q
    assert tv.poisson_binomial(ps) == pytest.approx(hand)
    assert tv.poisson_binomial(ps)[0] == pytest.approx(0.8 * 0.5 * 0.1)


def test_the_matchup_win_chance_is_the_chance_of_win_line_or_more_categories():
    a, b = _line(pts=110.0, reb=45.0, to=20.0), _line()
    m = tv.matchup(a, b, MDL)
    assert m.win == pytest.approx(sum(tv.poisson_binomial(m.categories.values())[5:]))


def test_no_attempts_and_no_variance_give_a_tie_or_a_sure_result():
    empty = dict.fromkeys(MDL.stat_keys(), 0.0)
    assert tv.matchup(empty, empty, MDL).categories["fg_pct"] == 0.5
    assert tv.category_win_chances(_line(), empty, MDL)["fg_pct"] == 1.0


def test_weekly_totals_sum_the_lines_times_the_starts():
    lines = {"A": {"pts": 20.0, "fgm": 8.0, "fga": 16.0}, "B": {"pts": 10.0, "fgm": 4.0, "fga": 10.0}}
    total = tv.weekly_totals(lines, {"A": 3, "B": 2, "C": 4}, MDL)
    assert total["pts"] == 80.0 and total["fgm"] == 32.0 and total["fga"] == 68.0 and total["reb"] == 0.0


# Playoff mode --------------------------------------------------------------------------------------------------------


def _days():
    """2 weeks of 2 days. BOS plays all 4 days. NYK plays on day 2 of each week, a back-to-back night."""
    out = []
    for w, d0 in (("wk19", 8), ("wk20", 15)):
        out.append(Day(date(2027, 3, d0), w, teams=frozenset({"BOS"})))
        out.append(Day(date(2027, 3, d0 + 1), w, teams=frozenset({"BOS", "NYK"}), b2b=frozenset({"NYK"})))
    return out


def _p(name, rank, team="BOS", pos=("C",), slot="", rests=False):
    return RosterPlayer(name, team, pos, slot=slot, rank=rank, rests_b2b=rests)


def test_playoff_starts_use_the_lineup_engine_with_the_rests_b2b_rule():
    players = [_p("Big1", 1), _p("Big2", 2), _p("Guard", 3, team="NYK", pos=("PG",), rests=True)]
    starts = tv.playoff_starts(players, _days(), SLOTS)
    # 2 C players: one gets C, the other Util. The guard rests on the back-to-back night.
    assert starts == {"wk19": {"Big1": 2, "Big2": 2, "Guard": 0}, "wk20": {"Big1": 2, "Big2": 2, "Guard": 0}}


def test_the_playoff_pool_keeps_the_best_spots_players_with_il_players():
    players = [_p("A", 3), _p("IL", 1, slot="IL"), _p("B", 2), _p("C", 4)]
    pool, cut = tv.playoff_pool(players, 3)
    assert [p.name for p in pool] == ["IL", "B", "A"]
    assert [p.name for p in cut] == ["C"]


def _league():
    """4 teams of one C each. Team t has t times the stat line of team 1."""
    rosters = {t: [_p(f"P{t}", 1)] for t in (1, 2, 3, 4)}
    lines = {f"P{t}": {k: v * (1 + 0.15 * t) for k, v in _line().items()} for t in (1, 2, 3, 4)}
    for t in (1, 2, 3, 4):
        lines[f"P{t}"]["to"] = 14.0  # TO and the ratios stay equal
        lines[f"P{t}"]["fgm"], lines[f"P{t}"]["fga"] = 38.0, 80.0
        lines[f"P{t}"]["ftm"], lines[f"P{t}"]["fta"] = 16.0, 20.0
    return rosters, lines


def test_the_opponents_are_the_other_teams_with_the_best_baseline_playoff_win_chance():
    rosters, lines = _league()
    totals = tv.team_playoff_totals(rosters, lines, _days(), SLOTS, 10, MDL)
    chances = tv.baseline_chances(totals, MDL)
    assert chances[4] > chances[3] > chances[2] > chances[1]
    assert tv.pick_opponents(totals, 3, 2, MDL) == [4, 2]


def test_the_playoff_outlook_gives_each_week_and_opponent_the_mean_and_all_weeks():
    rosters, lines = _league()
    totals = tv.team_playoff_totals(rosters, lines, _days(), SLOTS, 10, MDL)
    out = tv.playoff_outlook_of(totals, 1, [2, 3], MDL)
    assert set(out.chances) == {(w, o) for w in ("wk19", "wk20") for o in (2, 3)}
    assert out.mean == pytest.approx(sum(out.chances.values()) / 4)
    assert out.weeks["wk19"] == pytest.approx((out.chances[("wk19", 2)] + out.chances[("wk19", 3)]) / 2)
    assert out.all_weeks == pytest.approx(out.weeks["wk19"] * out.weeks["wk20"])
    assert out.mean < 0.5
    assert out.expected_wins[3] > out.expected_wins[2] > 4.5 * 2


def test_a_trade_changes_the_totals_of_the_other_team_in_the_opponent_set():
    rosters, lines = _league()
    days = _days()
    base = tv.team_playoff_totals(rosters, lines, days, SLOTS, 10, MDL)
    opponents = tv.pick_opponents(base, 1, 3, MDL)
    after = tv.trade(rosters, 1, 4, ["P1"], ["P4"])
    assert [p.name for p in after[1]] == ["P4"] and [p.name for p in after[4]] == ["P1"]
    totals = tv.team_playoff_totals(after, lines, days, SLOTS, 10, MDL)
    old = tv.playoff_outlook_of(base, 1, opponents, MDL)
    new = tv.playoff_outlook_of(totals, 1, opponents, MDL)
    assert new.mean > old.mean
    # Team 4 plays with P1 after the trade, so team 1 beats it.
    assert new.chances[("wk19", 4)] > 0.5 > old.chances[("wk19", 4)]


def test_a_trade_of_a_player_who_is_not_on_the_team_raises_an_error():
    rosters, _ = _league()
    with pytest.raises(ValueError, match="P3"):
        tv.trade(rosters, 1, 2, ["P1"], ["P3"])
