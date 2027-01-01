"""The trade suggestions ranked by the change of your playoff win chance (#293). It writes no file.

The scorer gives suggest.Suggestions, so trade/page.py shows them. Each trade is scored with
core/playoff_chance.py: your mean playoff win chance against the opponents of the baseline, after the trade.
The rank: the change of your mean playoff win chance, then the change of P(win all weeks). Val is only a column
(owner decision of 2026-12-13 on #293: [trade] value_band does not filter).

The filters, in this order:
1. The suggestions give only offered players (suggest.TradeSettings.is_offered()). Untouchable players never go.
2. Roster rule (owner, 2026-12-13): the healthy players you get are not more than the active players you give. An IL
   player can go only as an extra player. The rostered list of the other teams gives no IL slot, so each player you
   get counts as healthy.
3. Each player you get has more than [trade] min_week_games - 1 games in each playoff week of his NBA team.
4. Clash rule: no untouchable player of your playoff pool loses a start in a playoff week.
5. Fairness: the other team loses at most [trade] fairness expected category wins (playoff_chance.Change.other_wins).
2-for-2 trades: each pair of two 1-for-1 trades that passed, with the same other team, among the best
[trade] pair_seeds 1-for-1 trades.

pick() chooses the rows from the ranked trades, so the list shows different players to get:
1. Each row raises your mean playoff win chance.
2. Each player you get is in at most [trade] per_target rows, and each player you give in at most [trade] per_player
   rows. The extra players of a 2-for-2 trade count too.
"""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations

from fantasyhoops.trade.suggest import Suggestion, Suggestions


@dataclass(frozen=True)
class WinSettings:
    """The cutoffs of the win-chance rank in [trade]: min_week_games, fairness, pair_seeds and per_target."""

    min_week_games: int
    fairness: float
    pair_seeds: int
    per_target: int = 1

    @classmethod
    def from_config(cls, cfg):
        t = cfg["trade"]
        return cls(int(t["min_week_games"]), float(t["fairness"]), int(t["pair_seeds"]), int(t["per_target"]))


def team_games(team, days):
    """{week: the games of the NBA team} in the playoff days."""
    out = {}
    for d in days:
        out[d.week] = out.get(d.week, 0) + (team in d.teams)
    return out


def legal(give, get):
    """The roster rule: the players you get (all healthy) are not more than the active players you give."""
    return len(get) <= sum(not p.on_il for p in give)


def clash(change, untouchable):
    """True if an untouchable player of your pool loses a start in a playoff week. untouchable: a set of names."""
    for w, before in change.base_pool.starts.items():
        after = change.pool.starts.get(w, {})
        if any(after.get(n, 0) < k for n, k in before.items() if n in untouchable):
            return True
    return False


def score(board, give, get, settings, win):
    """The Suggestion of a trade, or None if a filter drops it. give, get: lists of suggest.TradePlayer."""
    if not legal(give, get):
        return None
    games_floor = win.min_week_games
    if any(min(team_games(p.team, board.days).values() or [0]) < games_floor for p in get):
        return None
    other = get[0].team_id
    theirs = {p.name: p for p in board.rosters.get(other, ())}
    change = board.after([p.name for p in give], [theirs.get(p.name) or p.roster_player() for p in get], other)
    untouchable = {p.name for p in board.rosters[board.own] if settings.is_untouchable(p)}
    if clash(change, untouchable) or change.other_wins < -win.fairness:
        return None
    before, after = change.base_pool.team_starts(), change.pool.team_starts()
    new = {p.name for p in get}
    starts = sum(s.get(n, 0) for s in change.pool.starts.values() for n in new)
    games = sum(g.get(n, 0) for g in change.pool.games.values() for n in new)
    lost = []
    for p in change.base_pool.players:
        if p.name in {g.name for g in give}:
            continue
        b = sum(s.get(p.name, 0) for s in change.base_pool.starts.values())
        a = sum(s.get(p.name, 0) for s in change.pool.starts.values())
        if a < b:
            lost.append((p.name, b - a))
    dv = sum(p.value or 0.0 for p in get) - sum(p.value or 0.0 for p in give)
    return Suggestion(
        give[0],
        get[0],
        before,
        after,
        sum(after) - sum(before),
        min(after) - min(before),
        dv,
        -dv,
        partner_before=change.other_base.team_starts(),
        partner_after=change.other_pool.team_starts(),
        out=give[0],
        starts=starts,
        games=games,
        lost=tuple(sorted(lost, key=lambda x: -x[1])),
        d_mean=change.mean,
        d_all=change.all_weeks,
        their_wins=change.other_wins,
        extra_give=tuple(give[1:]),
        extra_get=tuple(get[1:]),
    )


def rank_key(s):
    """The rank: the change of your mean playoff win chance, then the change of P(win all weeks)."""
    return (-s.d_mean, -s.d_all, s.give.name, s.get.name)


def pick(found, per_player, per_target, total):
    """The rows of the page, from the ranked trades found. See the module docstring."""
    gives, gets, out = Counter(), Counter(), []
    for s in found:
        give = [p.name for p in (s.give, *s.extra_give)]
        get = [p.name for p in (s.get, *s.extra_get)]
        if s.d_mean <= 0 or any(gives[n] >= per_player for n in give) or any(gets[n] >= per_target for n in get):
            continue
        gives.update(give)
        gets.update(get)
        out.append(s)
        if len(out) == total:
            break
    return out


def suggest(mine, others, board, settings, win):
    """The Suggestions ranked by the change of your playoff win chance.

    mine, others: suggest.TradePlayer of your team and of the other teams (with team_id). board: the
    playoff_chance.PlayoffBoard of the league. settings: suggest.TradeSettings. win: WinSettings.
    """
    offered = [p for p in mine if settings.is_offered(p)]
    singles, pairs = [], 0
    for give in offered:
        for get in others:
            pairs += 1
            s = score(board, [give], [get], settings, win)
            if s is not None:
                singles.append(s)
    singles.sort(key=rank_key)
    doubles = []
    for a, b in combinations(singles[: win.pair_seeds], 2):
        if a.get.team_id != b.get.team_id or a.give.name == b.give.name or a.get.name == b.get.name:
            continue
        pairs += 1
        s = score(board, [a.give, b.give], [a.get, b.get], settings, win)
        if s is not None:
            doubles.append(s)
    found = sorted(singles + doubles, key=rank_key)
    rows = pick(found, settings.per_player, win.per_target, settings.rows)
    shown = {s.give.name for s in rows} | {p.name for s in rows for p in s.extra_give}
    missed = tuple(
        (p.name, "he is on the [trade] untouchable list, and untouchable wins over offer.")
        if settings.is_untouchable(p)
        else (
            p.name,
            "no trade of his passed the filters, raises your win chance and is the best one for a player you get.",
        )
        for p in mine
        if settings.listed(p) and p.name not in shown
    )
    gains = sum(s.d_mean > 0 for s in found)
    base = board.pools[board.own].team_starts()
    kept = list(board.pools[board.own].players)
    return Suggestions(base, kept, rows, pairs, len(found), gains, tuple(p.name for p in offered), missed)
