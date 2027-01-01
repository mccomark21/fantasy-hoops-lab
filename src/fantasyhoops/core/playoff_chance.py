"""The playoff win chance of a roster change: a trade (#293) or a free-agent add and drop (#294). It writes no files.

The shared glue between the reads of a run and core/team_value.py:
1. stat_lines() makes the per-game stat line of each player (the keys of team_value.Model.stat_keys()) from a
   projections table, by the Yahoo name key. read_stat_lines() reads the newest projections file for it.
2. playoff_board() puts the ranks and the lines on the rosters of the league, picks the opponents of your team
   (team_value.pick_opponents()) and scores the baseline.
3. PlayoffBoard.after() scores one roster change against the opponents of the baseline: your PlayoffOutlook after
   the change, the change of your mean playoff win chance and of P(win all weeks), the starts of your playoff pool,
   and for a trade the change of the expected category wins of the other team. PlayoffBoard.trade_gain() gives only
   the change of your win chance, for the search of the Trades page (#329).
4. For a free-agent add and drop (#294): drop_candidates() gives the players that you can drop, and best_drop() scores
   the add with each of them. week_board() scores the same move in the current matchup (the "This week win %").

Games out (#310): playoff_board() with team_games() gives each player who is out a back day (back_dates()). An Out,
Not Active or suspended player misses the next [team_value] games_out games of his NBA team from today. An Out for
Season player misses all games. lineup_fit() gives him no game before his back day, in the playoff weeks and in the
days left of this week. A player who is back before the playoffs counts in full there. The estimate is one number for
all players: the tool has no model for return dates. Other statuses (for example GTD, DTD, Q, INJ) count in full.

A roster is a list of roster.RosterPlayer. The playoff pool of a team is its best [league] roster_spots players by
rank, IL players included (team_value.playoff_pool()). A player with no stat line adds 0 to the weekly totals.
"""

from dataclasses import dataclass, replace
from datetime import date

import pandas as pd

from fantasyhoops.core import common
from fantasyhoops.core import team_value as tv
from fantasyhoops.core.common import latest_projections, name_key
from fantasyhoops.core.roster import Day, lineup_fit

# The per-game key of the stat line -> its season total in a projections table (data/Projections_<date>.csv)
PROJECTION_TOTALS = {
    "pts": lambda d: 2 * d.field_goals + d.threes + d.free_throws,
    "reb": lambda d: d.offensive_rebounds + d.defensive_rebounds,
    "ast": lambda d: d.assists,
    "threes": lambda d: d.threes,
    "stl": lambda d: d.steals,
    "blk": lambda d: d.blocks,
    "to": lambda d: d.turnovers,
    "fgm": lambda d: d.field_goals,
    "fga": lambda d: d.field_goals_attempted,
    "ftm": lambda d: d.free_throws,
    "fta": lambda d: d.free_throws_attempted,
}


def stat_lines(projections, overrides=None):
    """{Yahoo name key: per-game stat line} of the rows of a projections table with games > 0.

    overrides: data/name_overrides.csv as text (player_id, yahoo_name), or None. A row gets its Yahoo name from it,
    as in core/season_value.py. Two rows with one key: the first row stays.
    """
    df = projections[projections.games > 0]
    names = {}
    if overrides is not None and len(overrides):
        names = {str(i): n for i, n in zip(overrides.player_id, overrides.yahoo_name) if n}
    out = {}
    for _, row in df.iterrows():
        shown = names.get(str(row.player_id)) or f"{row.first_name} {row.last_name}"
        line = {k: float(f(row) or 0.0) / row.games for k, f in PROJECTION_TOTALS.items()}
        out.setdefault(name_key(shown), line)
    return out


def read_stat_lines(cfg):
    """stat_lines() of the newest projections file and data/name_overrides.csv. {} with no projections file."""
    try:
        path = latest_projections(cfg)
    except FileNotFoundError:
        return {}
    overrides_path = common.DATA / "name_overrides.csv"
    overrides = pd.read_csv(overrides_path, dtype=str).fillna("") if overrides_path.exists() else None
    return stat_lines(pd.read_csv(path).fillna(0), overrides)


# Games out (#310) ----------------------------------------------------------------------------------------------

# The statuses of a player who is out for some games: Out, Not Active and suspended, as in adds/readers.py
# OUT_STATUSES. Out for Season is apart: he misses all games. The titles match when the code is not known.
OUT_STATUSES = frozenset({"O", "NA", "SUSP"})
OUT_TITLES = ("out", "not active", "suspen")
SEASON_STATUSES = frozenset({"OFS"})
SEASON_TITLES = ("out for season", "out for the season")
NEVER = date.max  # the back day of a player who misses all games


def games_missed(player, games_out):
    """The games of his NBA team that the player misses from today: 0, games_out, or None for all games.

    player: a RosterPlayer with a Yahoo status and status_name. games_out: [team_value] games_out.
    """
    title = player.status_name.lower()
    if player.status in SEASON_STATUSES or title.startswith(SEASON_TITLES):
        return None
    if player.status in OUT_STATUSES or title.startswith(OUT_TITLES):
        return games_out
    return 0


def team_games(sched, today):
    """{NBA team: the dates of its games on or after today, in order} from data/schedule.csv (columns date, team)."""
    dates = pd.to_datetime(sched.date).dt.date
    out = {}
    for d, team in sorted(zip(dates, sched.team)):
        if d >= today:
            out.setdefault(team, []).append(d)
    return out


def back_day(player, games, games_out):
    """The first day that the player can play, or None if he plays each day. games: team_games().

    A player who misses more games than his team has left gets NEVER.
    """
    missed = games_missed(player, games_out)
    if missed == 0:
        return None
    left = games.get(player.team, [])
    if missed is None or missed >= len(left):
        return NEVER
    return left[missed]


def games_out_of(cfg):
    """[team_value] games_out of the config: the games that an Out player misses from today (0 if not set)."""
    return int(cfg.get("team_value", {}).get("games_out", 0))


@dataclass(frozen=True)
class Pool:
    """The playoff pool of a team and its lineup fit.

    players: the pool (best spots by rank, IL included). cut: the players that do not fit in the pool.
    starts, games: {week: {name: starts}} and {week: {name: games}} in the playoff days. totals: {week: weekly total}.
    """

    players: tuple
    cut: tuple
    starts: dict
    games: dict
    totals: dict

    def team_starts(self):
        """The team starts of each week, in the week order."""
        return tuple(sum(s.values()) for s in self.starts.values())


@dataclass(frozen=True)
class Change:
    """The result of PlayoffBoard.after().

    outlook: your team_value.PlayoffOutlook after the change. mean, all_weeks: the change of outlook.mean and of
    outlook.all_weeks from the baseline. pool, base_pool: your Pool after and before. other_wins: the change of the
    expected category wins of the other team of a trade (team_value.expected_category_wins()), or None for a
    free-agent move. other_pool, other_base: the Pool of the other team after and before, or None.
    """

    outlook: tv.PlayoffOutlook
    mean: float
    all_weeks: float
    pool: Pool
    base_pool: Pool
    other_wins: float | None = None
    other_pool: Pool | None = None
    other_base: Pool | None = None


@dataclass
class PlayoffBoard:
    """The rosters of the league in playoff mode, and the baseline of your team. Make it with playoff_board().

    rosters: {team: list of RosterPlayer with a rank}. lines: {name key: stat line}. ranks: {name key: rank}.
    own: your team. opponents: the opponent set of the baseline. pools: {team: Pool}. base: your PlayoffOutlook.
    games: team_games() from today, or {} for no back days. games_out: [team_value] games_out.
    """

    rosters: dict
    lines: dict
    ranks: dict
    days: list
    slots: list
    spots: int
    mdl: tv.Model
    own: object
    opponents: list
    pools: dict
    base: tv.PlayoffOutlook
    _wins: dict
    games: dict
    games_out: int = 0

    def back(self, player):
        """The player with his back day (back_day()). With no games, the player does not change."""
        if not self.games:
            return player
        return replace(player, back=back_day(player, self.games, self.games_out))

    def ranked(self, player):
        """The player with his rank from ranks (None with no rank) and his back day, for a player who is not on a
        roster yet."""
        return self.back(replace(player, rank=self.ranks.get(name_key(player.name))))

    def pool(self, players):
        """The Pool of a roster."""
        chosen, cut = tv.playoff_pool(players, self.spots)
        fit = lineup_fit(chosen, self.days, self.slots)
        starts, games = {}, {}
        for w in fit.weeks:
            weeks = fit.starts_and_games(w)
            starts[w] = {p.name: x[0] for p, x in zip(fit.players, weeks)}
            games[w] = {p.name: x[1] for p, x in zip(fit.players, weeks)}
        lines = {p.name: self.lines.get(name_key(p.name)) for p in chosen}
        totals = {w: tv.weekly_totals(lines, s, self.mdl) for w, s in starts.items()}
        return Pool(tuple(chosen), tuple(cut), starts, games, totals)

    def other_wins(self, team, totals=None):
        """team_value.expected_category_wins() of team against the other teams. totals: {team: {week: total}}."""
        if totals is None:
            return self._wins.setdefault(team, self.other_wins(team, {t: p.totals for t, p in self.pools.items()}))
        return tv.expected_category_wins(totals, team, [t for t in totals if t != team], self.mdl)

    def my_pool(self, give, get):
        """Your Pool when you give the players named in give and get the RosterPlayers in get."""
        mine = [p for p in self.rosters[self.own] if p.name not in give]
        return self.pool(mine + [self.ranked(p) if p.rank is None else self.back(p) for p in get])

    def other_pool(self, give, get, other, other_drops=()):
        """The Pool of the team other of a trade: it gives get, gets your players named in give and drops other_drops."""
        gone = {p.name for p in get} | set(other_drops)
        mine = [p for p in self.rosters[self.own] if p.name in give]
        return self.pool([p for p in self.rosters[other] if p.name not in gone] + mine)

    def trade_gain(self, give, get, other, other_drops=()):
        """(mean, all_weeks) of after() for a trade, with no change of the other team. It is faster than after().

        It makes the pool of the other team only if that team is one of your opponents.
        """
        totals = {o: self.pools[o].totals for o in self.opponents}
        if other in totals:
            totals[other] = self.other_pool(give, get, other, other_drops).totals
        outlook = tv.playoff_outlook(self.my_pool(give, get).totals, totals, self.mdl)
        return outlook.mean - self.base.mean, outlook.all_weeks - self.base.all_weeks

    def after(self, give=(), get=(), other=None, other_drops=()):
        """The Change of your playoff outlook when you give the players named in give and get the players in get.

        get: RosterPlayers. For a trade, other is the team of the players you get, and that team gets your players.
        other_drops: the names of the players that the other team drops to make room.
        For a free-agent add and drop, other is None: get holds the free agents (ranked() gives them a rank).
        """
        pools = dict(self.pools)
        pools[self.own] = self.my_pool(give, get)
        if other is not None:
            pools[other] = self.other_pool(give, get, other, other_drops)
        totals = {t: p.totals for t, p in pools.items()}
        outlook = tv.playoff_outlook_of(totals, self.own, self.opponents, self.mdl)
        wins = None if other is None else self.other_wins(other, totals) - self.other_wins(other)
        return Change(
            outlook,
            outlook.mean - self.base.mean,
            outlook.all_weeks - self.base.all_weeks,
            pools[self.own],
            self.pools[self.own],
            wins,
            pools.get(other) if other is not None else None,
            self.pools.get(other) if other is not None else None,
        )


def playoff_board(rosters, lines, ranks, days, cfg, own, games=None):
    """The PlayoffBoard of the league.

    rosters: {team: iterable of RosterPlayer}, your team too (for example trade/team_rosters.read()).
    lines: {name key: per-game stat line} (read_stat_lines()). ranks: {name key: rank, 1 = best}, for example
    core/season_value.SeasonValues.ranks(). days: roster.playoff_days(). cfg: the config ([league] slots and
    roster_spots, [team_value] opponents and games_out, [categories]). own: your team. games: team_games() from
    today. Each player who is out then misses games (back_day()). None: each player plays each game of his team.
    Raises ValueError if own has no roster or the league has no other team.
    """
    if own not in rosters or len(rosters) < 2:
        raise ValueError("The playoff board needs your roster and 1 or more other rosters.")
    board = PlayoffBoard(
        {},
        lines,
        ranks,
        days,
        list(cfg["league"]["slots"]),
        int(cfg["league"]["roster_spots"]),
        tv.model(cfg),
        own,
        [],
        {},
        None,
        {},
        dict(games or {}),
        games_out_of(cfg),
    )
    ranked = {t: [board.ranked(p) for p in ps] for t, ps in rosters.items()}
    board.rosters = ranked
    board.pools = {t: board.pool(ps) for t, ps in ranked.items()}
    totals = {t: p.totals for t, p in board.pools.items()}
    board.opponents = tv.pick_opponents(totals, own, int(cfg["team_value"]["opponents"]), board.mdl)
    board.base = tv.playoff_outlook_of(totals, own, board.opponents, board.mdl)
    return board


# Free-agent add and drop (#294) ----------------------------------------------------------------------------------


def drop_candidates(players, untouchable=()):
    """The names of the players that a free-agent add can drop: active players who are not in untouchable.

    A drop of an IL player does not open an active spot (owner rule of 2026-12-13, #293). untouchable: names, for
    example [trade] untouchable. The names match after name_key().
    """
    keep = {name_key(n) for n in untouchable}
    return [p.name for p in players if not p.on_il and name_key(p.name) not in keep]


def best_drop(board, add, untouchable=()):
    """(drop name, Change) of the add of the free agent add with the drop that gives the best mean playoff win chance.

    add: a RosterPlayer. The drops come from drop_candidates() of your roster. A move counts only if the free agent
    is in your playoff pool after it: else the change comes from the drop alone. None if no move counts.
    """
    drops = drop_candidates(board.rosters[board.own], untouchable)
    scored = [(d, board.after(give=(d,), get=(add,))) for d in drops]
    kept = [(d, c) for d, c in scored if add.name in {p.name for p in c.pool.players}]
    return max(kept, key=lambda s: s[1].mean, default=None)


def week_days(dates, games):
    """A roster.Day for each date of dates. games: {date: the NBA teams that play}."""
    return [Day(d, "week", teams=frozenset(games.get(d, ()))) for d in dates]


@dataclass
class WeekBoard:
    """The current matchup in the days left of the week. Make it with week_board().

    mine: your active players (no IL), with a rank. theirs: the players of your opponent, with a rank.
    score_mine, score_theirs: the current score ({stat key: total}). base: your win chance with no change.
    """

    mine: list
    theirs: list
    lines: dict
    days: list
    slots: list
    mdl: tv.Model
    score_mine: dict
    score_theirs: dict
    base: float = 0.0

    def totals(self, players, score):
        """The weekly total of the players: the current score plus per-game line x starts in the days left."""
        fit = lineup_fit(players, self.days, self.slots)
        starts = {p.name: fit.player_week(i)[0] for i, p in enumerate(fit.players)}
        lines = {p.name: self.lines.get(name_key(p.name)) for p in fit.players}
        return {k: v + score.get(k, 0.0) for k, v in tv.weekly_totals(lines, starts, self.mdl).items()}

    def chance(self, players):
        """Your matchup win chance with these active players."""
        mine = self.totals(players, self.score_mine)
        return tv.matchup(mine, self.totals(self.theirs, self.score_theirs), self.mdl).win

    def after(self, drop, add):
        """The change of your matchup win chance when you drop the player named drop and add the RosterPlayer add."""
        return self.chance([p for p in self.mine if p.name != drop] + [add]) - self.base


def week_board(board, theirs, days, score_mine, score_theirs):
    """The WeekBoard of the current matchup, with your roster and the lines and ranks of the PlayoffBoard board.

    theirs: the RosterPlayers of your opponent. days: week_days() of the days left. score_mine, score_theirs: the
    current score of each team ({stat key: total}). A category with no score counts the days left only.
    """
    week = WeekBoard(
        [p for p in board.rosters[board.own] if not p.on_il],
        [board.ranked(p) for p in theirs],
        board.lines,
        list(days),
        board.slots,
        board.mdl,
        dict(score_mine),
        dict(score_theirs),
    )
    week.base = week.chance(week.mine)
    return week
