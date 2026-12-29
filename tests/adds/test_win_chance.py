import copy
from datetime import date

from fantasyhoops.adds import win_chance as wc
from fantasyhoops.adds.matchup import Matchup
from fantasyhoops.adds.readers import Player
from fantasyhoops.core import playoff_chance as pc
from fantasyhoops.core.common import load_config, name_key
from fantasyhoops.core.roster import Day
from fantasyhoops.trade import team_rosters

CFG = copy.deepcopy(load_config())
CFG["league"]["roster_spots"] = 3
CFG["team_value"]["opponents"] = 1
CFG["trade"]["untouchable"] = ["Aone"]


def _line(scale):
    base = {"pts": 20.0, "reb": 8.0, "ast": 5.0, "threes": 2.0, "stl": 1.0, "blk": 1.0, "to": 2.0}
    return {k: v * scale for k, v in base.items()} | {"fgm": 8 * scale, "fga": 17 * scale, "ftm": 3.0, "fta": 4.0}


# name_key() drops digits, so the names use words.
SCALES = {"Aone": 1.0, "Atwo": 0.6, "Athree": 0.5, "Bone": 1.2, "Btwo": 0.9, "Bthree": 0.8, "Free": 1.5}
LINES = {name_key(n): _line(s) for n, s in SCALES.items()}
RANKS = {name_key(n): r for r, n in enumerate(sorted(SCALES, key=lambda n: -SCALES[n]), 1)}
DAYS = [Day(date(2027, 3, 8 + k), "wk19", teams=frozenset({"BOS", "NYK"})) for k in range(3)]


def _roster():
    return [
        Player("Aone", "BOS", ("PG",)),
        Player("Atwo", "BOS", ("SF",)),
        Player("Athree", "BOS", ("C",), slot="IL"),
    ]


def _board():
    other = [wc.roster_player(Player(n, "NYK", (p,))) for n, p in (("Bone", "PG"), ("Btwo", "SF"), ("Bthree", "C"))]
    teams = {10: [wc.roster_player(p) for p in _roster()], 2: other}
    return pc.playoff_board(teams, LINES, RANKS, DAYS, CFG, 10), other


def test_each_free_agent_gets_the_best_legal_drop_and_both_columns():
    board, other = _board()
    days = pc.week_days([date(2027, 1, 4)], {date(2027, 1, 4): {"BOS", "NYK"}})
    week = pc.week_board(board, other, days, {"pts": 50.0}, {"pts": 60.0})
    free = [Player("Free", "BOS", ("C",)), Player("No Line", "BOS", ("C",))]
    out = wc.chances(board, week, free, CFG["trade"]["untouchable"])
    assert list(out) == ["Free"]
    assert out["Free"].drop == "Atwo"  # Aone is untouchable and Athree is on IL
    assert out["Free"].week is not None


def test_no_drop_gives_no_chances():
    board, _ = _board()
    assert wc.chances(board, None, [Player("Free", "BOS", ("C",))], ["Aone", "Atwo"]) == {}


def test_a_missing_team_rosters_file_gives_the_reason():
    rosters = team_rosters.TeamRosters(team_rosters.MISSING)
    matchup = Matchup("Rival", {}, {})
    got = wc.read_chances(CFG, _roster(), [], RANKS, None, [], {}, matchup, rosters)
    assert got == (None, "data/team_rosters.csv is missing.")


def _rosters():
    other = tuple(
        wc.roster_player(Player(n, "NYK", (p,))) for n, p in (("Bone", "PG"), ("Btwo", "SF"), ("Bthree", "C"))
    )
    rival = team_rosters.TeamRoster(2, "Rival", other, {}, False)
    return team_rosters.TeamRosters(team_rosters.OK, {2: rival})


def test_the_week_board_of_the_stream_spots_is_the_board_of_this_week_win_chance(monkeypatch):
    # #312: read_week_board() gives the WeekBoard that read_chances() uses for This week win %.
    monkeypatch.setattr(pc, "read_stat_lines", lambda cfg: LINES)
    monkeypatch.setattr(wc, "playoff_days", lambda sched, cfg: DAYS)
    day = date(2027, 1, 4)
    matchup = Matchup("Rival", {"pts": 50.0}, {"pts": 60.0})
    week, note = wc.read_week_board(CFG, _roster(), RANKS, None, [day], {day: {"BOS", "NYK"}}, matchup, _rosters())
    assert note is None
    assert [p.name for p in week.mine] == ["Aone", "Atwo"]  # Athree is on IL
    assert [p.name for p in week.theirs] == ["Bone", "Btwo", "Bthree"]
    assert 0.0 < week.base < 1.0


def test_with_no_opponent_or_no_projections_file_there_is_no_week_board(monkeypatch):
    monkeypatch.setattr(pc, "read_stat_lines", lambda cfg: LINES)
    monkeypatch.setattr(wc, "playoff_days", lambda sched, cfg: DAYS)
    day = date(2027, 1, 4)
    args = (CFG, _roster(), RANKS, None, [day], {day: {"BOS", "NYK"}})
    assert wc.read_week_board(*args, None, _rosters()) == (None, "The run has no matchup opponent in the team rosters.")
    other = Matchup("Somebody else", {}, {})
    assert wc.read_week_board(*args, other, _rosters())[0] is None
    monkeypatch.setattr(pc, "read_stat_lines", lambda cfg: {})
    matchup = Matchup("Rival", {}, {})
    assert wc.read_week_board(*args, matchup, _rosters()) == (
        None,
        "The run found no projections file for the stat lines.",
    )
    missing = team_rosters.TeamRosters(team_rosters.MISSING)
    assert wc.read_week_board(*args, matchup, missing) == (None, "data/team_rosters.csv is missing.")
