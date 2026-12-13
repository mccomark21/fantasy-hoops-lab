from datetime import date, timedelta

import pandas as pd
import pytest

from fantasyhoops.core.common import load_config
from fantasyhoops.players import tiers
from fantasyhoops.players.value import Game

CATS = ["pts", "reb", "ast", "threes", "stl", "blk"]
SCALE = pd.DataFrame({c: [0.0, 1.0] for c in CATS}, index=["mean", "std"])
CFG = load_config()
CFG = {**CFG, "weights": dict.fromkeys(CATS, 1.0)}  # the value of a line is the sum of its stats
S = {**CFG["players"]["value"], "tier_players": 3, "tier_games": 6, "tier_games_low": 5}
RATES = {"threes": (0.4, 10), "twos": (0.5, 10), "ft": (0.8, 10)}
NO_OVERRIDES = pd.DataFrame(columns=["player_id", "name", "espn_name", "yahoo_name", "team"])


def game(i=0, threes=(0, 0), twos=(0, 0), ft=(0, 0), minutes=30.0, usage=20.0, **other):
    """One game with its shots as (makes, attempts). The points and the 3-pointers come from the shots."""
    line = {
        **dict.fromkeys(CATS, 0.0),
        "pts": 3.0 * threes[0] + 2 * twos[0] + ft[0],
        "threes": float(threes[0]),
        **other,
    }
    shots = {"threes": threes, "twos": twos, "ft": ft}
    return Game(str(i), date(2026, 11, 1) + timedelta(i), "SA", True, False, line, shots, minutes, usage)


def base(rates=RATES, past=("ace",)):
    return tiers.Baselines({"ace": rates}, rates, frozenset(past), "2025-26")


def valued(games, with_base=True):
    return tiers.valued_games(games, base() if with_base else None, SCALE, 0.0, CFG)


def test_normal_shooting_uses_his_real_attempts_and_the_makes_of_his_other_games():
    games = [game(0, threes=(5, 5), twos=(2, 4), ft=(1, 2), reb=7.0), game(1, threes=(0, 10))]
    first, second = tiers.normal_lines(games, RATES)
    # 3-pointers of game 1: (10 x 0.4 + 0 makes) / (10 + 10 attempts) = 0.2. His 5 makes of game 1 do not count.
    assert first["threes"] == pytest.approx(5 * 0.2)
    assert first["pts"] == pytest.approx(3 * 1.0 + 2 * 4 * 0.5 + 2 * 0.8)
    assert first["reb"] == 7.0
    assert second["threes"] == pytest.approx(10 * (10 * 0.4 + 5) / 15)


def test_no_baseline_or_no_shots_gives_no_normal_shooting():
    assert tiers.normal_lines([game()], None) is None
    assert tiers.normal_lines([Game("1", date(2026, 11, 1), "SA", True, False, {})], RATES) is None
    found = valued({"ace": [game(i, twos=(5, 10)) for i in range(6)]}, with_base=False)["ace"]
    block = tiers.tier_block("ace", found, tiers.Pool(None, {}, {}), None, SCALE, CFG, S)
    assert block["past"] is None and block["normal"] is None and block["heat"] is None
    assert block["games"][0]["x"] is None and block["games"][0]["v"] == 10.0


def stats(nba_id, key, fg3=(40, 100), two=(50, 100), ft=(80, 100)):
    """A row in the shape of data/nba_stats.csv with the shots of one player."""
    return {
        "nba_id": nba_id,
        "name_key": key,
        "base_fgm": fg3[0] + two[0],
        "base_fga": fg3[1] + two[1],
        "base_fg3m": fg3[0],
        "base_fg3a": fg3[1],
        "base_ftm": ft[0],
        "base_fta": ft[1],
    }


def test_the_baselines_are_those_of_the_luck_model():
    now = pd.DataFrame([stats(1, "ace"), stats(2, "rookie")])
    before = pd.DataFrame([stats(1, "ace", fg3=(50, 100)), stats(3, "out")])
    found = tiers.baselines(now, before, NO_OVERRIDES, CFG)
    k = CFG["players"]["luck"]["k"]["threes"]
    # His 50 of 100 of the past season, shrunk to the league rate 0.45, x the league rate now / then.
    p0, weight = found.rates["ace"]["threes"]
    assert (p0, weight) == (pytest.approx((50 + k * 0.45) / (100 + k) * 0.4 / 0.45), 100 + k)
    assert found.rates["rookie"] == found.league and found.league["threes"] == (pytest.approx(0.4), k)
    assert found.past == {"ace", "out"} and found.season == "2025-26"
    assert tiers.baselines(now, None, NO_OVERRIDES, CFG).past == frozenset()
    assert tiers.baselines(now[["nba_id", "name_key"]], None, NO_OVERRIDES, CFG) is None


def test_the_pool_needs_fewer_games_early_in_the_season():
    assert tiers.pool_games([9, 6, 6, 5], S) == 6
    assert tiers.pool_games([9, 5, 5, 4], S) == 5
    assert tiers.pool_games([9, 9, 4, 4], S) is None
    early = tiers.make_pool(valued({"ace": [game()]}), S)
    assert early.need is None and tiers.tier_lines(early, [10, 30]) == []


def test_a_tier_line_is_the_season_average_at_its_rank_and_a_place_leaves_him_out():
    pool = tiers.Pool(10, {"a": 5.0, "b": 3.0, "c": 1.0}, {})
    assert tiers.tier_lines(pool, [1, 3, 10]) == [[1, 5.0], [3, 1.0]]
    assert tiers.place(4.0, pool.actual, "a") == 1  # his own average of 5.0 does not count
    assert tiers.place(4.0, pool.actual, "b") == 2
    assert tiers.place(-9.0, pool.actual, "new") == 4
    assert tiers.place(None, pool.actual, "a") is None and tiers.place(1.0, {}, "a") is None


def test_the_block_has_the_three_ranks_and_the_effect_of_hot_shooting():
    cold, hot = {"twos": (4, 10)}, {"twos": (9, 10)}
    games = {
        "ace": [game(i, **(cold if i < 5 else hot)) for i in range(10)],
        "high": [game(i, twos=(10, 20), reb=2.0) for i in range(10)],
        "mid": [game(i, twos=(7, 14), reb=1.0) for i in range(10)],
    }
    found = valued(games)
    pool = tiers.make_pool(found, S)
    block = tiers.tier_block("ace", found["ace"], pool, base(), SCALE, CFG, S)
    assert (block["last"], block["normal"], block["season"]) == (2, 3, 3)  # 18 a game, 12 or so when normal, 13
    assert block["heat"] == "hot" and block["why"]["shooting"] == "hot" and block["past"] is True
    assert block["l5"] == 18.0 and len(block["games"]) == 10
    last = block["games"][-1]
    assert last["v"] == 18.0 and last["x"] < 14 and (last["pts"], last["tpm"], last["place"]) == (18, 0, 2)
    assert last["d"] == "Nov 10"


def test_each_game_row_has_the_reb_ast_stl_and_blk_of_the_tooltip_card():
    stats = {"reb": 7.0, "ast": 5.0, "stl": 2.0, "blk": 1.0}
    games = {k: [game(i, twos=(5, 10), **stats) for i in range(6)] for k in ("ace", "b", "c")}
    found = valued(games)
    block = tiers.tier_block("ace", found["ace"], tiers.make_pool(found, S), base(), SCALE, CFG, S)
    last = block["games"][-1]
    assert (last["reb"], last["ast"], last["stl"], last["blk"]) == (7, 5, 2, 1)


def test_a_player_with_few_games_has_no_rank_and_no_why():
    games = {k: [game(i, twos=(5, 10)) for i in range(6)] for k in "abc"}
    games |= {"four": [game(i) for i in range(4)], "five": [game(i) for i in range(5)]}
    found = valued(games)
    pool = tiers.make_pool(found, S)
    four, five, six = (tiers.tier_block(k, found[k], pool, base(), SCALE, CFG, S) for k in ("four", "five", "a"))
    assert (four["l5"], four["last"], four["normal"], four["season"], four["why"]) == (None,) * 5
    assert five["last"] == 4 and five["season"] is None and five["why"] is None and five["past"] is False
    assert six["season"] == 1 and six["why"]["min"] == [30.0, 30.0]


def test_why_compares_the_last_5_games_with_the_season():
    games = [game(i, minutes=20.0, usage=30.0, reb=2.0) for i in range(5)]
    games += [game(i, minutes=30.0, usage=20.0, reb=6.0) for i in range(5, 10)]
    found = tiers.why(games, -1.0, SCALE, CFG, S)
    # Usage weighted by minutes: (100 x 30 + 150 x 20) / 250. REB: 40 / 250 a minute x 30 = 4.8 expected, 6 real.
    assert found == {"min": [25.0, 30.0], "usg": [24.0, 20.0], "shooting": "cold", "other": "up"}
    assert tiers.why(games, 0.99, SCALE, CFG, {**S, "other_cut": 1.3})["other"] == "flat"
    none = [game(i, minutes=None, usage=None) for i in range(6)]
    assert tiers.why(none, None, SCALE, CFG, S) == {
        "min": [None, None],
        "usg": [None, None],
        "shooting": None,
        "other": None,
    }
