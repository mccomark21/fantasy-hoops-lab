import importlib.util
from dataclasses import replace
from pathlib import Path

from fantasyhoops.trade import win_rank
from fantasyhoops.trade.suggest import Suggestion, TradePlayer, TradeSettings

_spec = importlib.util.spec_from_file_location("league", Path(__file__).parents[1] / "core" / "test_playoff_chance.py")
league = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(league)

WIN = win_rank.WinSettings(min_week_games=3, fairness=99.0, pair_seeds=30)


def _settings(untouchable=(), offer=()):
    return TradeSettings(frozenset(league.name_key(n) for n in untouchable), (0.95, 1.1), 8, 3, 20, tuple(offer))


def _players(board):
    def tp(p, team):
        return TradePlayer(
            p.name, p.team, p.positions, slot=p.slot, value=league.SCALES[p.name], rank=p.rank, team_id=team
        )

    mine = [tp(p, "A") for p in board.rosters["A"]]
    others = [tp(p, t) for t, ps in board.rosters.items() if t != "A" for p in ps]
    return mine, others


def test_the_rows_rank_by_the_change_of_your_mean_playoff_win_chance():
    board = league._board()
    mine, others = _players(board)
    got = win_rank.suggest(mine, others, board, _settings(), WIN)
    assert got.rows
    means = [s.d_mean for s in got.rows]
    assert means == sorted(means, reverse=True)
    assert got.rows[0].get.name in ("Bone", "Btwo") and got.rows[0].d_mean > 0


def test_untouchable_players_never_go_and_the_offer_list_limits_the_rest():
    board = league._board()
    mine, others = _players(board)
    got = win_rank.suggest(mine, others, board, _settings(untouchable=["Athree"]), WIN)
    assert all(s.give.name != "Athree" and all(p.name != "Athree" for p in s.extra_give) for s in got.rows)
    got = win_rank.suggest(mine, others, board, _settings(offer=["Atwo"]), WIN)
    assert {s.give.name for s in got.rows} == {"Atwo"}


def test_a_player_with_a_short_playoff_week_is_not_a_candidate():
    board = league._board()
    mine, others = _players(board)
    others = [replace(p, team="LAL") if p.name == "Bone" else p for p in others]
    got = win_rank.suggest(mine, others, board, _settings(), WIN)
    assert all(s.get.name != "Bone" for s in got.rows)


def test_the_fairness_limit_drops_a_trade_where_the_other_team_loses_too_much():
    board = league._board()
    mine, others = _players(board)
    strict = replace(WIN, fairness=0.0)
    got = win_rank.suggest(mine, others, board, _settings(), strict)
    assert all(s.their_wins >= 0 for s in got.rows)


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


def test_2_for_2_trades_are_in_the_rows_with_their_extra_players():
    board = league._board()
    mine, others = _players(board)
    got = win_rank.suggest(
        mine, others, board, replace(_settings(), per_player=20, rows=100), replace(WIN, per_target=20)
    )
    doubles = [s for s in got.rows if s.extra_give]
    assert doubles and all(len(s.extra_get) == 1 for s in doubles)
    assert all(s.get.team_id == s.extra_get[0].team_id for s in doubles)


def _row(give, get, d_mean):
    """A Suggestion of pick(). give, get: player names, the first one and then the extra one."""
    give, get = ([TradePlayer(n, "BOS", ("C",)) for n in names] for names in (give, get))
    return Suggestion(
        give[0], get[0], (), (), 0, 0, 0.0, 0.0, d_mean=d_mean, extra_give=tuple(give[1:]), extra_get=tuple(get[1:])
    )


def _names(rows):
    return [
        ("".join(p.name for p in (s.give, *s.extra_give)), "".join(p.name for p in (s.get, *s.extra_get))) for s in rows
    ]


def test_each_player_you_get_is_in_one_row_the_best_trade_for_him():
    """The same two pairs, in the other order, give the same trade. It shows once."""
    found = [
        _row("ab", "XY", 0.9),
        _row("ba", "XY", 0.9),
        _row("c", "X", 0.8),
        _row("c", "Y", 0.7),
        _row("c", "Z", 0.6),
    ]
    assert _names(win_rank.pick(found, 3, 1, 20)) == [("ab", "XY"), ("c", "Z")]


def test_the_limit_of_the_players_you_give_counts_the_extra_players():
    found = [_row("ab", "XY", 0.9), _row("b", "Z", 0.8), _row("b", "W", 0.7), _row("a", "W", 0.6)]
    assert _names(win_rank.pick(found, 2, 1, 20)) == [("ab", "XY"), ("b", "Z"), ("a", "W")]
    assert len(win_rank.pick(found, 2, 1, 1)) == 1


def test_a_trade_that_does_not_raise_your_win_chance_is_not_a_row():
    found = [_row("a", "X", 0.1), _row("b", "Y", 0.0), _row("c", "Z", -0.1)]
    assert _names(win_rank.pick(found, 3, 1, 20)) == [("a", "X")]


def test_the_clash_rule_drops_a_trade_that_costs_an_untouchable_player_a_start():
    board = league._board()
    mine, others = _players(board)
    # Two more PGs would push Aone (PG) to the bench if the lineup had no room. The pool has 3 spots and 5 slots,
    # so no start is lost here: the rule keeps all trades.
    got = win_rank.suggest(mine, others, board, _settings(untouchable=["Aone"]), WIN)
    for s in got.rows:
        assert "Aone" not in dict(s.lost)


def test_clash_is_true_when_an_untouchable_player_loses_a_start_in_one_week():
    from types import SimpleNamespace as NS

    before = NS(starts={"wk19": {"U": 3, "X": 3}, "wk20": {"U": 3, "X": 3}})
    after = NS(starts={"wk19": {"U": 3, "X": 1}, "wk20": {"U": 2, "X": 3}})
    assert win_rank.clash(NS(base_pool=before, pool=after), {"U"})
    assert not win_rank.clash(NS(base_pool=before, pool=after), {"Z"})
