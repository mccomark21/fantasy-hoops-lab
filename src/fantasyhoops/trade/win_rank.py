"""The deals of the Trades page, ranked by the change of your playoff win chance (#293, #329). It writes no file.

suggest() gives a suggest.Block for each of your players that you can trade, the highest Val first. Each block has his
best deals. trade/page.py shows them. core/playoff_chance.py scores each trade: your mean playoff win chance against
the opponents of the baseline, after the trade.
The rank: the change of your mean playoff win chance, then the change of P(win all weeks).

The search scores every trade of the sizes in SIZES, with one other team. So it also finds a 2-for-2 trade with a half
that fails alone. The filters, the cheap ones first:
1. You give only offered players (suggest.TradeSettings.is_offered()). Untouchable players never go. A player with no
   Val is not in a trade, because the Val limit cannot check him.
2. Each player you get has [trade] min_week_games games or more in each playoff week of his NBA team.
3. Val limit (owner, 2027-01-01, #329): your Val gain of the whole trade is at most [trade] max_val_gain.
4. Roster rule (owner, 2026-12-13): the players you get are not more than the active players you give. An IL player
   can go only as an extra player. The rostered list of the other teams gives no IL slot, so each player you get
   counts as healthy.
5. The trade raises your mean playoff win chance.
6. Clash rule: no untouchable player of your playoff pool loses a start in a playoff week.
7. Fairness: the other team loses at most [trade] fairness expected category wins (playoff_chance.Change.other_wins).
Filters 6 and 7 are slow. So they run only on the trades that can get a row, in the order of the rank.

A 2-for-1 trade changes the size of both rosters. Your open spot stays empty: it adds no Val and no win chance. The
other team drops its player with the lowest Val, by the rule of the trade builder (builder.partner_drops()).
"""

from dataclasses import dataclass, replace
from itertools import combinations

from fantasyhoops.trade.builder import partner_drops
from fantasyhoops.trade.suggest import EDGE, Block, Suggestion, Suggestions

SIZES = ((1, 1), (2, 1), (2, 2))  # (players you give, players you get): the owner decision of 2027-01-01 (#329)
NO_VAL = "He has no Val, so the page cannot check the Val limit."
NO_DEAL = "No deal raises your win chance and passes the filters."


@dataclass(frozen=True)
class WinSettings:
    """The limits of the deals in [trade]: min_week_games, fairness, max_val_gain and deals (for each block)."""

    min_week_games: int
    fairness: float
    max_val_gain: float
    deals: int

    @classmethod
    def from_config(cls, cfg):
        t = cfg["trade"]
        return cls(int(t["min_week_games"]), float(t["fairness"]), float(t["max_val_gain"]), int(t["deals"]))


@dataclass(frozen=True)
class Candidate:
    """A trade that raises your mean playoff win chance. give, get, drops: tuples of suggest.TradePlayer."""

    give: tuple
    get: tuple
    drops: tuple
    d_mean: float
    d_all: float


def team_games(team, days):
    """{week: the games of the NBA team} in the playoff days."""
    out = {}
    for d in days:
        out[d.week] = out.get(d.week, 0) + (team in d.teams)
    return out


def legal(give, get):
    """The roster rule: the players you get (all healthy) are not more than the active players you give."""
    return len(get) <= sum(not p.on_il for p in give)


def val_gain(give, get):
    """Your Val gain: the Val sum of the players you get minus the Val sum of the players you give."""
    return sum(p.value for p in get) - sum(p.value for p in give)


def clash(change, untouchable):
    """True if an untouchable player of your pool loses a start in a playoff week. untouchable: a set of names."""
    for w, before in change.base_pool.starts.items():
        after = change.pool.starts.get(w, {})
        if any(after.get(n, 0) < k for n, k in before.items() if n in untouchable):
            return True
    return False


def by_val(players):
    """The players, the highest Val first. A player with no Val goes last."""
    return sorted(players, key=lambda p: (p.value is None, -(p.value or 0.0), p.name))


def trades(offered, teams, win):
    """Each (give, get, team) that passes the Val limit and the roster rule. give, get: tuples, the highest Val first.

    offered: your players that can go. teams: {team_id: the players that you can get}. All players have a Val.
    """
    for n_give, n_get in SIZES:
        for give in combinations(by_val(offered), n_give):
            for team, players in teams.items():
                for get in combinations(players, n_get):
                    if val_gain(give, get) <= win.max_val_gain + EDGE and legal(give, get):
                        yield give, get, team


def _names(players):
    return [p.name for p in players]


def _on_board(board, get):
    """The RosterPlayers of the board for the players you get. They have a rank and a back day."""
    theirs = {p.name: p for p in board.rosters[get[0].team_id]}
    return [theirs[p.name] for p in get]


def search(offered, others, board, win):
    """(the Candidates in the order of the rank, the count of the scored trades)."""
    rosters, teams = {}, {}
    for p in others:
        rosters.setdefault(p.team_id, []).append(p)
    for team, players in rosters.items():
        full = [p for p in players if min(team_games(p.team, board.days).values(), default=0) >= win.min_week_games]
        teams[team] = by_val(p for p in full if p.value is not None)
    found, checked = [], 0
    for give, get, team in trades([p for p in offered if p.value is not None], teams, win):
        checked += 1
        drops = partner_drops(rosters[team], get, len(give) - len(get))
        mean, all_weeks = board.trade_gain(_names(give), _on_board(board, get), team, _names(drops))
        if mean > EDGE:
            found.append(Candidate(give, get, drops, mean, all_weeks))
    return sorted(found, key=rank_key), checked


def rank_key(c):
    """The rank: the change of your mean playoff win chance, then the change of P(win all weeks)."""
    return (-c.d_mean, -c.d_all, _names(c.give), _names(c.get))


def score(board, c, settings, win):
    """The Suggestion of a Candidate, or None if the clash rule or the fairness limit drops it."""
    give = set(_names(c.give))
    change = board.after(give, _on_board(board, c.get), c.get[0].team_id, _names(c.drops))
    untouchable = {p.name for p in board.rosters[board.own] if settings.is_untouchable(p)}
    if clash(change, untouchable) or change.other_wins < -win.fairness:
        return None

    def total(weeks, name):
        return sum(w.get(name, 0) for w in weeks.values())

    lost = []
    for p in change.base_pool.players:
        fewer = total(change.base_pool.starts, p.name) - total(change.pool.starts, p.name)
        if p.name not in give and fewer > 0:
            lost.append((p.name, fewer))
    return Suggestion(
        c.give,
        c.get,
        change.base_pool.team_starts(),
        change.pool.team_starts(),
        val_gain(c.give, c.get),
        starts=sum(total(change.pool.starts, n) for n in _names(c.get)),
        games=sum(total(change.pool.games, n) for n in _names(c.get)),
        lost=tuple(sorted(lost, key=lambda x: -x[1])),
        d_mean=change.mean,
        d_all=change.all_weeks,
        their_wins=change.other_wins,
        partner_before=change.other_base.team_starts(),
        partner_after=change.other_pool.team_starts(),
        drops=c.drops,
    )


def pick(player, found, check, n):
    """The best n deals of your player from the ranked Candidates found, with him first in give.

    check(candidate) gives the Suggestion, or None if a filter drops it. Each player you get is in at most 1 deal of
    the block, the best one for him. So the same set of players cannot show two times in a block.
    """
    deals, got = [], set()
    for c in found:
        if len(deals) == n:
            break
        if player not in c.give or got & set(_names(c.get)):
            continue
        s = check(c)
        if s is None:
            continue
        got |= set(_names(c.get))
        deals.append(replace(s, give=(player, *(p for p in c.give if p != player))))
    return tuple(deals)


def suggest(mine, others, board, settings, win):
    """The Suggestions: a Block for each of your offered players, the highest Val first.

    A two-player trade can be in the blocks of both players you give, because each block answers "what can I get for
    him" on its own.
    mine, others: suggest.TradePlayer of your team and of the other teams (with team_id). board: the
    playoff_chance.PlayoffBoard of the league. settings: suggest.TradeSettings. win: WinSettings.
    """
    offered = by_val(p for p in mine if settings.is_offered(p))
    found, checked = search(offered, others, board, win)
    scored = {}

    def check(c):
        if c not in scored:
            scored[c] = score(board, c, settings, win)
        return scored[c]

    blocks = []
    for p in offered:
        deals = pick(p, found, check, win.deals)
        blocks.append(Block(p, deals, "" if deals else NO_VAL if p.value is None else NO_DEAL))
    missed = tuple(p.name for p in mine if settings.listed(p) and settings.is_untouchable(p))
    return Suggestions(board.pools[board.own].team_starts(), tuple(blocks), checked, len(found), missed)
