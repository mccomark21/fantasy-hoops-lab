"""Matchup win chance of two teams, and a playoff mode over the [playoffs] weeks (#292). The module writes no files.

The model (docs/trade/README.md, "Matchup win chance"):
- A counting category: the weekly total is normal, with variance = spread x mean ([team_value] spread, 1 if not set).
  P(win) = the normal CDF of the difference of the two means over the root of the summed variances.
- A ratio category ([categories] ratios): p = makes / attempts of the week. Var(p) = p(1 - p) / attempts, with the
  attempts fixed.
- A category of [categories] lower_wins: the lower total wins.
- Matchup win chance: P(win_line or more categories won), a Poisson-binomial over independent categories.

A stat line (per game) and a weekly total are dicts with the keys of the counting categories and the makes and
attempts keys of the ratio categories, for example {"pts": 20.1, ..., "fgm": 7.2, "fga": 15.0, ...}.

Playoff mode: the weekly totals are the per-game lines x the starts of each player in the playoff lineup of each
[playoffs] week. The starts come from core/roster.py lineup_fit() (the rules of core/lineup.py, with the rests_b2b
rule of the Playoffs page). The caller gives the rosters as lists of roster.RosterPlayer with a rank (1 = best).
"""

import math
from dataclasses import dataclass
from statistics import mean

from fantasyhoops.core.categories import MatchupCategories, matchup_categories
from fantasyhoops.core.roster import lineup_fit, rank_order


@dataclass(frozen=True)
class Model:
    """The categories of a matchup and the variance / mean of each counting category (default 1)."""

    cats: MatchupCategories
    spread: dict

    def stat_keys(self):
        """The keys of a stat line: the counting categories, then the makes and attempts keys of each ratio."""
        ratios = {r[0]: r[1:] for r in self.cats.ratios}
        keys = []
        for c in self.cats.head_to_head:
            keys.extend(ratios.get(c, (c,)))
        return keys


def model(cfg):
    """The Model of [categories] and [team_value] in cfg."""
    return Model(matchup_categories(cfg), dict(cfg["team_value"].get("spread", {})))


@dataclass(frozen=True)
class Matchup:
    """The result of one matchup. categories: {category: your win chance}. win: your matchup win chance.

    expected_wins: the expected number of categories that you win.
    """

    categories: dict
    win: float
    expected_wins: float


def _phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _chance(diff, var):
    """P(X > 0) for a normal X with mean diff and variance var. With no variance: 1, 0 or 0.5 at a tie."""
    if var <= 0:
        return 0.5 if diff == 0 else float(diff > 0)
    return _phi(diff / math.sqrt(var))


def _ratio(total, makes, attempts):
    """(p, Var(p)) of a ratio category. No attempts: p = 0 with no variance."""
    a = total.get(attempts, 0.0)
    if a <= 0:
        return 0.0, 0.0
    p = total.get(makes, 0.0) / a
    return p, p * (1 - p) / a


def category_win_chances(mine, theirs, mdl):
    """{category: the chance that mine wins it} for two weekly totals."""
    ratios = {r[0]: r[1:] for r in mdl.cats.ratios}
    out = {}
    for c in mdl.cats.head_to_head:
        if c in ratios:
            (pa, va), (pb, vb) = _ratio(mine, *ratios[c]), _ratio(theirs, *ratios[c])
            diff, var = pa - pb, va + vb
        else:
            a, b = mine.get(c, 0.0), theirs.get(c, 0.0)
            diff, var = a - b, mdl.spread.get(c, 1.0) * (a + b)
        out[c] = _chance(-diff if c in mdl.cats.lower_wins else diff, var)
    return out


def poisson_binomial(chances):
    """The list of P(k wins) for k = 0 to len(chances), for independent events with these chances."""
    dist = [1.0]
    for p in chances:
        nxt = [0.0] * (len(dist) + 1)
        for k, q in enumerate(dist):
            nxt[k] += q * (1 - p)
            nxt[k + 1] += q * p
        dist = nxt
    return dist


def matchup(mine, theirs, mdl):
    """The Matchup of two weekly totals: the chance of each category and P(win_line or more categories)."""
    cats = category_win_chances(mine, theirs, mdl)
    dist = poisson_binomial(cats.values())
    return Matchup(cats, sum(dist[mdl.cats.win_line :]), sum(cats.values()))


def weekly_totals(lines, starts, mdl):
    """The weekly total of a team: the sum of per-game line x starts.

    lines: {name: per-game stat line}. starts: {name: starts in the week}. A player with no line adds 0.
    """
    keys = mdl.stat_keys()
    total = dict.fromkeys(keys, 0.0)
    for name, n in starts.items():
        line = lines.get(name)
        if line is None or not n:
            continue
        for k in keys:
            total[k] += n * line.get(k, 0.0)
    return total


# Playoff mode -----------------------------------------------------------------------------------------------------


def playoff_pool(players, spots):
    """(pool, cut): the best spots players by rank, IL players included, and the players that do not fit.

    The IL players count, because they will likely be back by the playoffs (owner rule of 2026-12-13, #293).
    """
    ordered = rank_order(players)
    return ordered[:spots], ordered[spots:]


def playoff_starts(players, days, slots):
    """{week: {name: starts}} of the players in the playoff days (core/roster.py lineup_fit)."""
    fit = lineup_fit(players, days, slots)
    return {w: {p.name: fit.player_week(i, w)[0] for i, p in enumerate(fit.players)} for w in fit.weeks}


def playoff_totals(players, lines, days, slots, mdl):
    """{week: weekly total} of a roster in the playoff weeks."""
    return {w: weekly_totals(lines, s, mdl) for w, s in playoff_starts(players, days, slots).items()}


@dataclass(frozen=True)
class PlayoffOutlook:
    """Your playoff win chance against a set of opponents.

    chances: {(week, opponent): matchup win chance}. weeks: {week: the mean win chance of the week over the
    opponents}. mean: the mean of all chances. all_weeks: P(win all weeks) = the product of the weekly means.
    expected_wins: {opponent: the expected category wins of the opponent against you, summed over the weeks}.
    """

    chances: dict
    weeks: dict
    mean: float
    all_weeks: float
    expected_wins: dict


def playoff_outlook(mine, opponents, mdl):
    """The PlayoffOutlook of your weekly totals against the weekly totals of each opponent.

    mine: {week: weekly total}. opponents: {opponent: {week: weekly total}}. All teams have the same weeks.
    Raises ValueError with no opponents.
    """
    if not opponents:
        raise ValueError("The playoff outlook needs 1 or more opponents. Set [team_value] opponents to 1 or more.")
    chances, their_wins = {}, {o: 0.0 for o in opponents}
    for o, theirs in opponents.items():
        for w, total in mine.items():
            m = matchup(total, theirs[w], mdl)
            chances[(w, o)] = m.win
            their_wins[o] += len(m.categories) - m.expected_wins
    weeks = {w: mean(chances[(w, o)] for o in opponents) for w in mine}
    return PlayoffOutlook(chances, weeks, mean(chances.values()), math.prod(weeks.values()), their_wins)


def team_playoff_totals(rosters, lines, days, slots, spots, mdl):
    """{team: {week: weekly total}} of each roster: the playoff pool of spots players (playoff_pool), in the days."""
    return {t: playoff_totals(playoff_pool(ps, spots)[0], lines, days, slots, mdl) for t, ps in rosters.items()}


def baseline_chances(totals, mdl):
    """{team: the mean playoff win chance of the team against each other team}, from team_playoff_totals()."""
    out = {}
    for t, mine in totals.items():
        others = {o: v for o, v in totals.items() if o != t}
        out[t] = playoff_outlook(mine, others, mdl).mean if others else 0.0
    return out


def expected_category_wins(totals, team, others, mdl):
    """The mean expected category wins of team in one matchup, over each week and each team of others.

    totals: team_playoff_totals(). others: the other teams. The fairness filter of the Trades page (#293) compares
    this number before and after a trade. Raises ValueError with no other teams.
    """
    if not others:
        raise ValueError("The expected category wins need 1 or more other teams.")
    wins = [matchup(total, totals[o][w], mdl).expected_wins for o in others for w, total in totals[team].items()]
    return mean(wins)


def pick_opponents(totals, own, n, mdl):
    """The n other teams with the best baseline playoff win chance, best first. n: [team_value] opponents."""
    chances = baseline_chances(totals, mdl)
    others = sorted((t for t in chances if t != own), key=lambda t: -chances[t])
    return others[:n]


def trade(rosters, own, other, give, get):
    """The rosters after a trade: own gives the players named in give to other and gets the players named in get.

    rosters: {team: list of players with a name}. The other teams do not change. Raises ValueError for a name that is
    not on its team.
    """
    out = dict(rosters)
    mine = {p.name: p for p in rosters[own]}
    theirs = {p.name: p for p in rosters[other]}
    missing = [n for n in give if n not in mine] + [n for n in get if n not in theirs]
    if missing:
        raise ValueError(f"These players are not on the team of the trade: {missing}")
    out[own] = [p for p in rosters[own] if p.name not in give] + [theirs[n] for n in get]
    out[other] = [p for p in rosters[other] if p.name not in get] + [mine[n] for n in give]
    return out


def playoff_outlook_of(totals, own, opponents, mdl):
    """The PlayoffOutlook of own against the opponents, from team_playoff_totals().

    For a trade, give the totals of the rosters after the trade (trade()) and the opponents of the baseline
    (pick_opponents()). An opponent in the trade then plays with its roster after the trade.
    """
    return playoff_outlook(totals[own], {o: totals[o] for o in opponents}, mdl)
