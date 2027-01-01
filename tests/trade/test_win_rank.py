import importlib.util
from dataclasses import replace
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace

import pytest

from fantasyhoops.trade import win_rank
from fantasyhoops.trade.suggest import Suggestion, TradePlayer, TradeSettings

_spec = importlib.util.spec_from_file_location("league", Path(__file__).parents[1] / "core" / "test_playoff_chance.py")
league = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(league)

WIN = win_rank.WinSettings(min_week_games=3, fairness=99.0, max_val_gain=99.0, deals=3)


def _settings(untouchable=(), offer=()):
    return TradeSettings(frozenset(league.name_key(n) for n in untouchable), (0.95, 1.1), 8, tuple(offer))


def _players(board):
    def tp(p, team):
        return TradePlayer(
            p.name, p.team, p.positions, slot=p.slot, value=league.SCALES[p.name], rank=p.rank, team_id=team
        )

    mine = [tp(p, "A") for p in board.rosters["A"]]
    others = [tp(p, t) for t, ps in board.rosters.items() if t != "A" for p in ps]
    return mine, others


def _suggest(settings=None, win=WIN, change=None):
    board = league._board()
    mine, others = _players(board)
    if change:
        mine, others = change(mine, others)
    return win_rank.suggest(mine, others, board, settings or _settings(), win)


def _names(players):
    return [p.name for p in players]


def test_each_offered_player_has_a_block_and_the_highest_val_is_first():
    got = _suggest()
    assert _names(b.player for b in got.blocks) == ["Aone", "Atwo", "Athree"]
    for b in got.blocks:
        means = [s.d_mean for s in b.deals]
        assert means == sorted(means, reverse=True) and all(m > 0 for m in means)
        assert all(s.give[0] == b.player for s in b.deals)  # the player of the block is first in each deal
        assert b.deals or b.reason
    assert got.deals and got.gains <= got.checked


def test_untouchable_players_never_go_and_the_offer_list_limits_the_rest():
    got = _suggest(_settings(untouchable=["Athree"]))
    assert _names(b.player for b in got.blocks) == ["Aone", "Atwo"]
    assert all("Athree" not in _names(s.give) for s in got.deals)
    got = _suggest(_settings(offer=["Atwo"]))
    assert _names(b.player for b in got.blocks) == ["Atwo"]
    assert all(_names(s.give) == ["Atwo"] for s in got.deals)
    got = _suggest(_settings(untouchable=["Athree"], offer=["Atwo", "Athree"]))
    assert got.missed == ("Athree",)  # untouchable wins over offer


def test_the_search_has_1_for_1_2_for_1_and_2_for_2_trades_only():
    board = league._board()
    found, _ = win_rank.search(*_players(board), board, WIN)
    assert {(len(c.give), len(c.get)) for c in found} == {(1, 1), (2, 1), (2, 2)}
    assert all(len({p.team_id for p in c.get}) == 1 for c in found)


def test_the_val_limit_counts_the_whole_trade_and_holds_its_edge():
    limit = replace(WIN, max_val_gain=0.4, deals=100)
    got = _suggest(win=limit)
    assert got.deals and all(s.dv <= 0.4 + 1e-9 for s in got.deals)
    give, get = [TradePlayer("A", "BOS", ("C",), value=1.1)], [TradePlayer("B", "BOS", ("C",), value=1.5)]
    assert len(list(win_rank.trades(give, {"B": get}, limit))) == 1  # 1.5 - 1.1 is a bit more than 0.4 in float math
    assert not list(win_rank.trades(give, {"B": get}, replace(limit, max_val_gain=0.39)))


def test_a_2_for_2_with_a_half_that_fails_alone_is_found():
    """#329: Athree for Bone is +0.9 Val, over the limit. With Aone for Bthree, the whole trade is +0.3."""
    board = league._board()
    mine, others = _players(board)
    found, _ = win_rank.search(mine, others, board, replace(WIN, max_val_gain=0.5))
    sets = {(frozenset(_names(c.give)), frozenset(_names(c.get))) for c in found}
    assert (frozenset({"Athree"}), frozenset({"Bone"})) not in sets
    assert (frozenset({"Aone", "Athree"}), frozenset({"Bone", "Bthree"})) in sets


def test_the_search_gives_the_same_gain_as_the_full_score_for_each_trade():
    board = league._board()
    mine, others = _players(board)
    found, checked = win_rank.search(mine, others, board, WIN)
    want = 0
    for n_give, n_get in win_rank.SIZES:
        for give in combinations(mine, n_give):
            want += sum(1 for t in "BCD" for _ in combinations([p for p in others if p.team_id == t], n_get))
    assert checked == want
    for c in found:
        s = win_rank.score(board, c, _settings(), WIN)
        assert (s.d_mean, s.d_all) == pytest.approx((c.d_mean, c.d_all))


def test_in_a_2_for_1_the_other_team_drops_its_lowest_val_and_your_open_spot_adds_nothing():
    board = league._board()
    mine, others = _players(board)
    found, _ = win_rank.search(mine, others, board, WIN)
    c = next(c for c in found if len(c.give) == 2 and _names(c.get) == ["Bone"])
    assert _names(c.drops) == ["Bthree"]  # not one of the players that he gets
    s = win_rank.score(board, c, _settings(), WIN)
    assert s.drops == c.drops and s.open_spots == 1
    assert s.dv == pytest.approx(c.get[0].value - sum(p.value for p in c.give))
    change = board.after(_names(c.give), [p for p in board.rosters["B"] if p.name == "Bone"], "B", ["Bthree"])
    assert "Bthree" not in _names(change.other_pool.players) and len(change.pool.players) == 2
    assert all(not c.drops for c in found if len(c.give) == len(c.get))


def test_a_player_with_a_short_playoff_week_or_no_val_is_not_a_candidate():
    def lal_and_no_val(mine, others):
        others = [replace(p, team="LAL") if p.name == "Bone" else p for p in others]
        return mine, [replace(p, value=None) if p.name == "Btwo" else p for p in others]

    got = _suggest(win=replace(WIN, deals=100), change=lal_and_no_val)
    assert got.deals and not {"Bone", "Btwo"} & {n for s in got.deals for n in _names(s.get)}


def test_a_player_of_yours_with_no_val_has_a_block_with_the_reason():
    got = _suggest(change=lambda mine, others: ([replace(mine[0], value=None), *mine[1:]], others))
    assert got.blocks[-1].player.name == "Aone" and got.blocks[-1].reason == win_rank.NO_VAL
    assert all("Aone" not in _names(s.give) for s in got.deals)


def test_a_player_with_no_deal_has_an_empty_block_with_the_reason():
    got = _suggest(win=replace(WIN, max_val_gain=-50.0))
    assert got.deals == [] and [b.reason for b in got.blocks] == [win_rank.NO_DEAL] * 3


def test_the_fairness_limit_drops_a_trade_that_hurts_the_other_team():
    got = _suggest(win=replace(WIN, fairness=0.0, deals=100))
    assert all(s.their_wins >= 0 for s in got.deals)
    assert len(got.deals) < len(_suggest(win=replace(WIN, deals=100)).deals)


def test_the_roster_rule_lets_an_il_player_go_only_as_an_extra_player():
    il, active, healthy = (
        TradePlayer("I", "BOS", ("C",), slot="IL"),
        TradePlayer("X", "BOS", ("C",)),
        TradePlayer("Y", "BOS", ("C",)),
    )
    assert not win_rank.legal([il], [healthy])
    assert not win_rank.legal([il, active], [healthy, healthy])
    assert win_rank.legal([il, active], [healthy])
    assert win_rank.legal([active], [healthy])


def test_the_search_gives_an_il_player_only_as_an_extra_player():
    board = league._board()
    mine, others = _players(board)
    mine = [replace(p, slot="IL") if p.name == "Athree" else p for p in mine]
    found, _ = win_rank.search(mine, others, board, WIN)
    sizes = {(len(c.give), len(c.get)) for c in found if "Athree" in _names(c.give)}
    assert sizes == {(2, 1)}
    assert {(len(c.give), len(c.get)) for c in found} == {(1, 1), (2, 1), (2, 2)}  # the active players have all sizes


def _tp(name):
    return TradePlayer(name, "BOS", ("C",), value=1.0)


def _pick(player, found, n=3, drop=()):
    """pick() for the trades found: (players you give, players you get) as letters. drop: the trades that fail."""
    cands = [win_rank.Candidate(tuple(map(_tp, g)), tuple(map(_tp, r)), (), 0.1, 0.1) for g, r in found]

    def check(c):
        key = ("".join(_names(c.give)), "".join(_names(c.get)))
        return None if key in drop else Suggestion(c.give, c.get, (), (), 0.0)

    return [("".join(_names(s.give)), "".join(_names(s.get))) for s in win_rank.pick(_tp(player), cands, check, n)]


def test_each_player_you_get_is_in_one_deal_of_a_block_the_best_one():
    found = [("ab", "XY"), ("ab", "YX"), ("a", "X"), ("c", "Z"), ("ca", "ZW"), ("a", "W"), ("a", "V"), ("a", "U")]
    assert _pick("a", found) == [("ab", "XY"), ("ac", "ZW"), ("a", "V")]


def test_a_two_player_trade_is_in_the_blocks_of_both_players_you_give():
    found = [("ab", "XY"), ("b", "Z")]
    assert _pick("a", found) == [("ab", "XY")]
    assert _pick("b", found) == [("ba", "XY"), ("b", "Z")]


def test_a_trade_that_a_slow_filter_drops_does_not_use_a_row_or_its_players():
    found = [("a", "X"), ("ab", "X"), ("a", "Y")]
    assert _pick("a", found, n=1, drop={("a", "X")}) == [("ab", "X")]


def test_the_clash_rule_drops_a_trade_that_costs_an_untouchable_player_a_start():
    """One PG slot and one Util slot: Aone (PG) and Atwo (SF) start. With Bone (PG), Aone goes to Util and Atwo sits."""
    cfg = {**league.CFG, "league": {**league.CFG["league"], "slots": ["PG"]}}
    board = league.pc.playoff_board(league._league(), league.LINES, league.RANKS, league._days(), cfg, "A")
    mine, others = _players(board)
    win = replace(WIN, deals=100)

    def deals(settings):
        got = win_rank.suggest(mine, others, board, settings, win)
        return {(tuple(_names(s.give)), tuple(_names(s.get))): dict(s.lost) for s in got.deals}

    free = deals(_settings(offer=["Athree"]))
    assert free[("Athree",), ("Bone",)]["Atwo"] > 0  # the trade is a deal if Atwo is not untouchable
    kept = deals(_settings(untouchable=["Atwo"], offer=["Athree"]))
    assert (("Athree",), ("Bone",)) not in kept
    assert all("Atwo" not in lost for lost in kept.values())


def test_clash_is_true_when_an_untouchable_player_loses_a_start_in_one_week():
    before = SimpleNamespace(starts={"wk19": {"U": 3, "X": 3}, "wk20": {"U": 3, "X": 3}})
    after = SimpleNamespace(starts={"wk19": {"U": 3, "X": 1}, "wk20": {"U": 2, "X": 3}})
    assert win_rank.clash(SimpleNamespace(base_pool=before, pool=after), {"U"})
    assert not win_rank.clash(SimpleNamespace(base_pool=before, pool=after), {"Z"})
