from dataclasses import replace
from datetime import date, timedelta

import pytest

from fantasyhoops.core import roster as roster_page
from fantasyhoops.trade.suggest import (
    Suggestion,
    TradePlayer,
    TradeSettings,
    in_band,
    kept_set,
    week_starts,
)

SLOTS = ["PG", "SG", "SF", "PF", "C"]
WEEKS = ["wk19", "wk20", "wk21"]
CFG = {
    "trade": {
        "untouchable": ["Star Keeper"],
        "value_band": [0.95, 1.10],
        "kept": 8,
    }
}
SETTINGS = TradeSettings.from_config(CFG)


def days(plays=("ALL",), per_week=2, b2b=()):
    """per_week days in each playoff week. plays: the NBA teams that play each day. b2b: back-to-back teams."""
    out, start = [], date(2027, 3, 8)
    for w, name in enumerate(WEEKS):
        for d in range(per_week):
            out.append(
                roster_page.Day(start + timedelta(days=7 * w + d), name, False, frozenset(plays), frozenset(b2b))
            )
    return out


def me(name, value, pos="PG", team="ALL", slot="BN", **kw):
    return TradePlayer(name, team, (pos,) if isinstance(pos, str) else pos, slot=slot, value=value, team_id=1, **kw)


def them(name, value, pos="PG", team="ALL", team_id=2, **kw):
    return TradePlayer(name, team, (pos,) if isinstance(pos, str) else pos, value=value, team_id=team_id, **kw)


# The kept set ------------------------------------------------------------------------------------------------------


def test_the_kept_set_has_8_players_with_the_untouchable_and_the_il_players_always_in():
    roster = [me(f"Player {i}", 3.0 - i * 0.3) for i in range(10)]
    roster += [me("Star Keeper", -5.0), me("Hurt Guard", -4.0, slot="IL"), me("Hurt Wing", -4.5, slot="IL+")]
    kept = kept_set(roster, SETTINGS)
    assert len(kept) == 8
    names = {p.name for p in kept}
    assert {"Star Keeper", "Hurt Guard", "Hurt Wing"} <= names
    assert names - {"Star Keeper", "Hurt Guard", "Hurt Wing"} == {f"Player {i}" for i in range(5)}


def test_a_player_with_no_value_comes_after_the_players_with_a_value():
    roster = [me("No Value", None)] + [me(f"Player {i}", -i) for i in range(8)]
    assert "No Value" not in {p.name for p in kept_set(roster, SETTINGS)}


# The value band ----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "give, get, inside",
    [
        (1.0, 0.95, True),
        (1.0, 0.9499, False),
        (1.0, 1.10, True),
        (1.0, 1.1001, False),
        (2.0, 1.90, True),
        (2.0, 2.20, True),
        (-2.0, -2.10, True),  # below 0: the low edge is give - 5% of |give|
        (-2.0, -2.1001, False),
        (-2.0, -1.80, True),  # below 0: the high edge is give + 10% of |give|
        (-2.0, -1.7999, False),
        (0.0, 0.0, True),
        (0.0, 0.01, False),
    ],
)
def test_the_value_band_holds_both_edges_also_below_0(give, get, inside):
    assert in_band(give, get, SETTINGS.band) is inside


# The starts --------------------------------------------------------------------------------------------------------


def test_the_starts_of_a_fixed_roster_equal_the_result_of_lineup_fit():
    roster = [
        me("Guard", 1.0, pos=("PG", "SG"), team="AAA", rank=3),
        me("Wing", 0.8, pos=("SF",), team="BBB", rank=1),
        me("Big", 0.6, pos=("PF", "C"), team="AAA", rank=2, rests_b2b=True),
        me("Center", 0.4, pos=("C",), team="CCC", slot="IL"),
        me("Forward", 0.2, pos=("SF", "PF"), team="AAA"),
    ]
    playoff = days(plays=("AAA", "BBB"), per_week=3, b2b=("AAA",))
    fit = roster_page.lineup_fit([p.roster_player() for p in roster], playoff, SLOTS)
    assert week_starts(roster, playoff, SLOTS, WEEKS) == tuple(fit.team_week(w)[0] for w in WEEKS)
    assert sum(week_starts(roster, playoff, SLOTS, WEEKS)) > 0


# Your roster: 4 players of the team ALL (plays each day), and one C of the team NONE (no game). kept = 5.
FIVE = TradeSettings(SETTINGS.untouchable, SETTINGS.band, 5)
MINE = [
    me("Star Keeper", 0.1, pos="SF"),
    me("Point", 2.0, pos="PG"),
    me("Shooter", 1.5, pos="SG"),
    me("Power", 1.2, pos="PF"),
    me("Idle Center", 1.0, pos="C", team="NONE"),
    me("Bench Big", 0.8, pos="C", team="NONE"),
]


def test_the_band_floor_gives_a_value_near_0_a_band():
    settings = TradeSettings.from_config({"trade": {**CFG["trade"], "band_floor": 0.30}})
    assert settings.band == (0.95, 1.10, 0.30)
    assert in_band(-0.66, -0.96, settings.band) and in_band(-0.66, -0.36, settings.band)
    assert not in_band(-0.66, -0.9601, settings.band) and not in_band(-0.66, -0.3599, settings.band)
    assert in_band(10.0, 9.5, settings.band) and not in_band(10.0, 9.0, settings.band)  # the percent side is wider


# The settings and the deals ----------------------------------------------------------------------------------------


def test_the_settings_come_from_the_trade_section():
    assert SETTINGS.kept == 8 and SETTINGS.band == (0.95, 1.10)
    assert SETTINGS.is_untouchable(replace(me("x", 0), name="Star  Keeper"))


def test_a_deal_knows_its_size_and_the_active_spots_that_it_opens():
    a, b, hurt, x, y = me("A", 1.0), me("B", 1.0), me("C", 1.0, slot="IL"), them("X", 1.0), them("Y", 1.0)
    sizes = [
        Suggestion(g, r, (), (), 0.0) for g, r in (((a,), (x,)), ((a, b), (x,)), ((a, b), (x, y)), ((hurt, a), (x,)))
    ]
    assert [s.size for s in sizes] == ["1-for-1", "2-for-1", "2-for-2", "2-for-1"]
    assert [s.open_spots for s in sizes] == [0, 1, 0, 0]  # an IL player that you give opens no active spot


# The offer list (#170) ---------------------------------------------------------------------------------------------


def offer(*names, settings=FIVE):
    return replace(settings, offer=names)


def test_the_offer_list_comes_from_the_trade_section_and_an_empty_list_offers_each_player_but_the_untouchable():
    assert SETTINGS.offer == ()
    assert TradeSettings.from_config({"trade": {**CFG["trade"], "offer": ["Point"]}}).offer == ("Point",)
    assert [p.name for p in MINE if SETTINGS.is_offered(p)] == [p.name for p in MINE[1:]]


def test_the_names_of_the_offer_list_that_are_not_on_your_roster():
    assert offer("Point", "Gone Guy", "Other Gone").not_on_roster(MINE) == ["Gone Guy", "Other Gone"]
