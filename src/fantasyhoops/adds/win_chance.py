"""The win chance columns of the Free agents page (#294), and the WeekBoard of the stream spots (#312). The module
writes no files.

The planning run (adds/plan.py) calls read_chances(). For each free agent, it scores the add of the free agent with
the drop of one of your players (core/playoff_chance.py):
1. Playoff win %: best_drop() gives the drop with the largest change of your mean playoff win chance against the
   likely playoff opponents (#292). The drop is an active player who is not in [trade] untouchable.
2. This week win %: the WeekBoard gives the change of your win chance in the current matchup, for the same add and
   drop: the current matchup score plus the starts in the days left of the week.

read_week_board() gives a WeekBoard of the same matchup before the team plan. drops.choose_stream_spots() uses it to choose the
holders of the stream spots (#312).

Limits:
- The matchup page gives the score of the 6 counting categories only (adds/readers.py STAT_COLUMNS). FG%, FT% and
  TO count only the games left.
- The other teams come from data/team_rosters.csv (trade/team_rosters.py). Their players have no IL mark and no
  status, so they play each game. Your players and the free agents miss games when they are out (#310).
- The free agent starts on the first day of the window. The column does not count [adds] add_delay_days.
"""

from dataclasses import dataclass, replace

from fantasyhoops.core import playoff_chance as pc
from fantasyhoops.core.common import name_key
from fantasyhoops.core.roster import RosterPlayer, playoff_days

KEEP_RANK = 0  # the rank of an added free agent: before rank 1, so the playoff pool always keeps him


@dataclass(frozen=True)
class Chance:
    """The win chance columns of one free agent. drop: the name of the player that the numbers drop.

    playoff: the change of your mean playoff win chance (0.132 = +13.2 points). week: the change of your win chance
    in the current matchup, or None with no matchup score.
    """

    drop: str
    playoff: float
    week: float | None = None


def roster_player(player):
    """The core/roster.py RosterPlayer of an adds/readers.py Player, with no rank."""
    return RosterPlayer(
        player.name, player.team, tuple(player.positions), player.slot, player.status, player.status_name
    )


def chances(board, week, players, untouchable=()):
    """{name: Chance} of each free agent of players (adds/readers.py Players).

    board: the PlayoffBoard. week: the WeekBoard, or None. The added free agent gets KEEP_RANK, so the playoff pool
    keeps him and cuts by Val among your other players. A free agent with no stat line gets no Chance. No Chance at
    all if no player of your roster can go.
    """
    out = {}
    if not pc.drop_candidates(board.rosters[board.own], untouchable):
        return out
    for p in players:
        if name_key(p.name) not in board.lines:
            continue
        # You add a free agent to play him: he takes the first place of your playoff pool (Decision on #294).
        add = replace(roster_player(p), rank=KEEP_RANK)
        best = pc.best_drop(board, add, untouchable)
        if best is None:
            continue
        drop, change = best
        out[p.name] = Chance(drop, round(change.mean, 4), None if week is None else round(week.after(drop, add), 4))
    return out


def read_chances(cfg, roster, players, ranks, sched, dates, games, matchup, rosters, today=None):
    """({name: Chance}, None) of the free agents of the planning run, or (None, the reason) if the run cannot score them.

    roster: your Players (adds/readers.py, with the IL slot). players: the free agents. ranks: {name key: rank by Val}.
    sched: data/schedule.csv. dates, games: the days left in the week and {date: NBA teams}. matchup: the
    adds/matchup.py Matchup, or None. rosters: trade/team_rosters.read(). Your players come from roster.
    today: the day of the run. A player who is out then misses games from today (#310). None: no player misses games.
    """
    board, week, reason = _boards(cfg, roster, ranks, sched, dates, games, matchup, rosters, today)
    if board is None:
        return None, reason
    return chances(board, week, players, cfg.get("trade", {}).get("untouchable", ())), None


def read_week_board(cfg, roster, ranks, sched, dates, games, matchup, rosters, today=None):
    """(WeekBoard, None) of the current matchup, or (None, the reason) if the run has no WeekBoard.

    The arguments are the arguments of read_chances() with no free agents. The WeekBoard is the board of This week
    win %. The planning run uses it to choose the holders of the stream spots (#312, drops.choose_stream_spots()).
    """
    board, week, reason = _boards(cfg, roster, ranks, sched, dates, games, matchup, rosters, today)
    if board is not None and week is None:
        reason = "The run has no matchup opponent in the team rosters."
    return week, reason


def _boards(cfg, roster, ranks, sched, dates, games, matchup, rosters, today):
    """(PlayoffBoard, WeekBoard or None, None), or (None, None, the reason) with no team rosters or stat lines.

    The WeekBoard is None if the run has no matchup or the team rosters have no team with the name of the opponent.
    """
    if not rosters.ok:
        return None, None, f"data/team_rosters.csv is {rosters.status}."
    lines = pc.read_stat_lines(cfg)
    if not lines:
        return None, None, "The run found no projections file for the stat lines."
    own = cfg["adds"]["team"]
    teams = {t: list(r.players) for t, r in rosters.teams.items() if t != own}
    teams[own] = [roster_player(p) for p in roster]
    out = pc.team_games(sched, today) if today is not None else None
    board = pc.playoff_board(teams, lines, ranks, playoff_days(sched, cfg), cfg, own, out)
    week = None
    opponent = next(
        (r for t, r in rosters.teams.items() if t != own and matchup and r.team_name == matchup.opponent), None
    )
    if opponent is not None:
        days = pc.week_days(dates, games)
        week = pc.week_board(board, opponent.players, days, matchup.mine, matchup.theirs)
    return board, week, None
