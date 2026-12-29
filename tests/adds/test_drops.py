from datetime import date, timedelta


from fantasyhoops.adds.drops import (
    SeasonValue,
    choose_stream_spots,
    kept_roster,
    value_warnings,
)
from fantasyhoops.adds.planner import Option
from fantasyhoops.adds.readers import Player
from fantasyhoops.adds.slots import open_slots_by_day
from fantasyhoops.adds.team_plan import TeamAdd, team_plan
from fantasyhoops.core.common import name_key

SLOTS = ["PG", "SG", "SF", "PF", "C"]
MON = date(2027, 1, 4)
WEEK = [MON + timedelta(days=i) for i in range(7)]


def player(name, team="BOS", positions=("SF",), slot="BN", status=""):
    return Player(name, team, tuple(positions), slot=slot, status=status)


def fa(name, team, value=1.0):
    return Option(Player(name, team, ("SF",)), value)


def config(roster_spots, core=(), stream_spots=3):
    return {"league": {"roster_spots": roster_spots}, "adds": {"core": list(core), "stream_spots": stream_spots}}


def values(**ranks):
    """{name_key(name): SeasonValue} from name=(rank, value)."""
    return {name_key(name): SeasonValue(*rv) for name, rv in ranks.items()}


def run(roster, games, cfg, vals, adds=5):
    """The stream spots and the team plan for a roster."""
    spots = choose_stream_spots(roster, cfg, vals)
    days = open_slots_by_day(kept_roster(roster, spots), games, SLOTS)
    plan = team_plan(days, games, spots, adds, SLOTS)
    return spots, plan


def test_the_stream_spots_are_the_empty_spots_then_the_lowest_non_core_players():
    # 10 roster spots. 8 players take a spot, 1 is on IL: 2 spots are empty. The setting gives 3 stream spots,
    # so one player is in a stream spot: Nobody, who is not in the projections file. Low is core.
    roster = [player(n) for n in ["Star", "Good", "Mid", "Low", "Lower", "Nobody", "A", "B"]]
    roster.append(player("Hurt", slot="IL", status="O"))
    vals = values(
        Star=(5, 2.0),
        Good=(30, 1.0),
        Mid=(60, 0.5),
        Low=(150, -1.0),
        Lower=(120, -0.5),
        A=(40, 0.8),
        B=(50, 0.7),
        Hurt=(200, -2.0),
    )
    cfg = config(10, core=["Low"])
    spots = choose_stream_spots(roster, cfg, vals)
    assert [s.holder.player.name if s.holder else None for s in spots] == [None, None, "Nobody"]
    # With 4 stream spots, the next holder is Lower: Low is core and Hurt is on IL.
    spots = choose_stream_spots(roster, config(10, core=["Low"], stream_spots=4), vals)
    assert [s.holder.player.name for s in spots[2:]] == ["Nobody", "Lower"]


def test_the_plan_never_drops_a_core_player_also_when_he_is_out():
    # Core is Out and has the lowest value. A PHI free agent plays all week. The roster is full.
    games = {d: {"PHI"} for d in WEEK}
    roster = [player("Core", "BOS", status="O"), player("Bench", "DEN")]
    vals = values(Core=(300, -3.0), Bench=(100, 0.0))
    spots, plan = run(roster, games, config(2, core=["Core"], stream_spots=1), vals)
    assert [s.holder.player.name for s in spots] == ["Bench"]
    assert [a.spot for a in plan.adds] == [0]  # the add drops Bench, the holder of spot 0
    # All players are core: no stream spots, so no plan can drop a player.
    spots = choose_stream_spots(roster, config(2, core=["Core", "Bench"], stream_spots=1), vals)
    assert spots == []


def test_an_out_holder_has_no_games():
    # The holder is Out. His team plays all week, but he gives no started games. The plan drops him on Mon.
    games = {d: {"BOS", "PHI"} for d in WEEK}
    roster = [player("Hurt", "BOS", status="O")]
    spots, plan = run(roster, games, config(1, stream_spots=1), values())
    assert (plan.started_games, len(plan.adds)) == (7, 1)


def test_no_drop_when_the_holder_gives_the_same_started_games():
    # Quickley plays all days. A drop gains nothing, so the plan keeps him and uses no add.
    games = {d: {"TOR", "PHX"} for d in WEEK}
    spots, plan = run([player("Quickley", "TOR")], games, config(1, stream_spots=1), values(Quickley=(90, -0.52)))
    assert (plan.started_games, plan.adds) == (7, ())


def test_a_warning_shows_for_a_streamer_with_a_higher_value_than_the_lowest_core_player():
    games = {d: {"PHI"} for d in WEEK}
    roster = [player("Core", "BOS"), player("Star", "BOS")]
    # #222: the free agents and the roster compare by Val (season_ranks()), not by the Option value (Next 7).
    vals = values(Core=(130, 0.1), Star=(10, 2.0), Good=(100, 0.5), Weak=(300, -1.0), Guard=(5, 4.0))
    vals[name_key("Other team")] = SeasonValue(1, 3.0)
    # #140: the streamers are the free agents of the teams of the team plan who fit the slots of an add.
    # Their Option values (Next 7) are the reverse of their Val, so the order shows that the warnings use Val.
    fas = [fa("Good", "PHI", value=-9.0), fa("Weak", "PHI", value=9.0), fa("Other team", "DEN", value=3.0)]
    guard = Option(Player("Guard", "PHI", ("PG",)), -8.0)
    cfg = config(3, core=["Core", "Star"])
    spots, plan = run(roster, games, cfg, vals)
    assert [(a.teams, a.slots) for a in plan.adds] == [(("PHI",), ("Util",))]
    sf_only = [TeamAdd(0, WEEK[0], WEEK[6], ("SF",), ("PHI",), (WEEK[0],))]
    assert value_warnings(fas + [guard], sf_only, roster, spots, cfg, vals) == [
        "Warning: Good (PHI) has a Val of +0.50. Your lowest core player, Core, has a Val of +0.10. "
        "You can make Good core."
    ]
    # Util takes all positions, so the PHI guard fits too. The best value comes first.
    names = [w.split(" (")[0] for w in value_warnings(fas + [guard], plan.adds, roster, spots, cfg, vals)]
    assert names == ["Warning: Guard", "Warning: Good"]
    # With no core list, the comparison uses the lowest kept player.
    cfg = config(3)
    assert value_warnings(fas, plan.adds, roster, spots, cfg, vals)[0].startswith("Warning: Good (PHI)")
    assert "lowest kept player, Core," in value_warnings(fas, plan.adds, roster, spots, cfg, vals)[0]


class FakeWeek:
    """A WeekBoard stand-in (core/playoff_chance.py): each player has a cost, and chance() is the base minus the cost
    of each player who is not in the list."""

    def __init__(self, roster, cost, base=0.6):
        self.mine, self.cost, self.base = [p for p in roster if not p.on_il], cost, base

    def chance(self, players):
        names = {p.name for p in players}
        return self.base - sum(c for n, c in self.cost.items() if n not in names)


def test_with_a_week_board_the_holders_are_the_players_whose_drop_costs_the_least_win_chance():
    # #312: Low has the lowest Val, but his drop costs the most win chance this week. Mid and High cost less.
    roster = [player(n) for n in ["Core", "Low", "Mid", "High"]] + [player("Hurt", slot="IL")]
    vals = values(Core=(1, 3.0), Low=(90, -1.0), Mid=(60, 0.5), High=(10, 2.0), Hurt=(200, -2.0))
    week = FakeWeek(roster, {"Core": 0.0, "Low": 0.20, "Mid": 0.05, "High": 0.01})
    spots = choose_stream_spots(roster, config(4, core=["Core"], stream_spots=2), vals, week)
    assert [s.holder.player.name for s in spots] == ["High", "Mid"]  # Core is core, Hurt is on IL
    assert spots[0].holder.value == 2.0  # the holder keeps his Val
    # With no week board, Val gives the holders.
    spots = choose_stream_spots(roster, config(4, core=["Core"], stream_spots=2), vals)
    assert [s.holder.player.name for s in spots] == ["Low", "Mid"]


def test_with_the_same_loss_of_win_chance_the_lower_val_holds_the_stream_spot():
    # Neither drop changes the win chance, for example because neither player has a game left this week.
    roster = [player("Better"), player("Worse"), player("Nobody")]
    vals = values(Better=(20, 1.0), Worse=(80, -0.5))
    week = FakeWeek(roster, {"Better": 0.0, "Worse": 0.0, "Nobody": 0.1})
    spots = choose_stream_spots(roster, config(3, stream_spots=2), vals, week)
    assert [s.holder.player.name for s in spots] == ["Worse", "Better"]
