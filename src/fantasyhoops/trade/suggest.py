"""The scorer of the 1-for-1 trade suggestions (#150). It writes no file. The design is in docs/trade/README.md.

The value of a player is his Val, the Season value of core/season_value.py (#223). It is the Val of the Players page.
The playoff starts of a team count its kept set: the top [trade] kept players by value. The untouchable players
([trade] untouchable) and the IL players are always in it. In a trade, the player you get takes the spot of the
player you give in the kept set. If the player you give is not in the kept set, the player you get takes the spot of
the kept player with the lowest value who is not untouchable and not on the IL (2026-11-13). The run does not rank
the kept set again after the trade (Decision comment on #150).
The starts use the Roster page rules: core/roster.py lineup_fit() on the playoff days of roster_page.playoff_days().
The lineup order is the rank by Val (TradePlayer.rank), as on the Roster page.
A pair is a suggestion if the value of the player you get is in the value band of the player you give. A trade that
does not raise your playoff starts is also a suggestion (2026-11-13). Its fit note shows the conflict: the starts
that your kept players lose to him. The suggestions give only the players of the [trade] offer list (#170). An empty
list offers each player who is not untouchable. The rank: the gain in total starts, then the gain of your weakest
week, then your value change. So the conflicts come last.
"""

from collections import Counter
from dataclasses import dataclass

from fantasyhoops.core import roster as roster_page
from fantasyhoops.core.common import name_key

EDGE = 1e-9  # a value on an edge of the value band is in the band, also with a rounding error of the float math


@dataclass(frozen=True)
class TradePlayer:
    """One player on your team or on the team of a partner.

    name, team, positions, slot, status, rests_b2b: as in roster_page.RosterPlayer. slot is "" for a player of a
    partner team, because the rostered list does not show the roster slots.
    value: his Val (core/season_value.SeasonValues.val()), or None with no season line.
    rank: his rank by Val (SeasonValues.ranks()), the lineup order. None with no season line: he goes last.
    team_id, team_name: his fantasy team.
    """

    name: str
    team: str
    positions: tuple
    slot: str = ""
    status: str = ""
    value: float | None = None
    rank: int | None = None
    rests_b2b: bool = False
    team_id: int | None = None
    team_name: str = ""

    @property
    def on_il(self):
        return self.slot.startswith("IL")

    def roster_player(self):
        """The roster_page.RosterPlayer of the player, for lineup_fit()."""
        return roster_page.RosterPlayer(
            name=self.name,
            team=self.team,
            positions=tuple(self.positions),
            slot=self.slot,
            status=self.status,
            rank=self.rank,
            rests_b2b=self.rests_b2b,
        )


@dataclass(frozen=True)
class TradeSettings:
    """The [trade] section of config.toml. untouchable: a frozenset of name keys (common.name_key()).

    offer: the names of the [trade] offer list, in the config order (#170). An empty tuple offers each player who
    is not untouchable.
    """

    untouchable: frozenset
    band: tuple  # (low, high) of [trade] value_band, and [trade] band_floor as a third item if the config has it
    kept: int
    per_player: int
    rows: int
    offer: tuple = ()

    @classmethod
    def from_config(cls, cfg):
        t = cfg["trade"]
        return cls(
            untouchable=frozenset(name_key(n) for n in t["untouchable"]),
            band=tuple(t["value_band"]) + ((float(t["band_floor"]),) if "band_floor" in t else ()),
            kept=int(t["kept"]),
            per_player=int(t["per_player"]),
            rows=int(t["rows"]),
            offer=tuple(t.get("offer", ())),
        )

    def is_untouchable(self, player):
        return name_key(player.name) in self.untouchable

    def is_offered(self, player):
        """True if the suggestions can give the player: he is not untouchable, and the offer list is empty or has him."""
        if self.is_untouchable(player):
            return False
        return not self.offer or self.listed(player)

    def listed(self, player):
        """True if the player is on the offer list, by common.name_key()."""
        return name_key(player.name) in {name_key(n) for n in self.offer}

    def not_on_roster(self, mine):
        """The names of the offer list that are not on your roster (mine: your TradePlayers), in the config order."""
        have = {name_key(p.name) for p in mine}
        return [n for n in self.offer if name_key(n) not in have]


@dataclass(frozen=True)
class Suggestion:
    """One 1-for-1 trade. before, after: your team starts of each playoff week. gain: the change of the total.

    min_gain: min(after) - min(before). dv: your value change (get - give). partner_dv: the value change of the
    partner (give - get). partner_before, partner_after: the team starts of the partner in each week, an estimate,
    because the rostered list does not show the IL slots of the partner.
    The fit note (2026-11-13): out is the kept player whose spot the player you get takes (give, or your lowest kept
    value if give is not kept), or None if no spot is free. starts, games: the playoff starts and the games of the
    player you get in your kept set. lost: (name, starts) of each kept player who loses starts to him, most first.
    """

    give: TradePlayer
    get: TradePlayer
    before: tuple
    after: tuple
    gain: int
    min_gain: int
    dv: float
    partner_dv: float
    partner_before: tuple = ()
    partner_after: tuple = ()
    out: TradePlayer | None = None
    starts: int = 0
    games: int = 0
    lost: tuple = ()
    d_mean: float = 0.0
    d_all: float = 0.0
    their_wins: float = 0.0
    extra_give: tuple = ()
    extra_get: tuple = ()


@dataclass(frozen=True)
class Suggestions:
    """The result of suggest(). base: your team starts of each week now. kept: your kept set now.

    rows: the Suggestions to show, best first. pairs: the 1-for-1 pairs. in_band: the pairs in the value band.
    gains: the pairs in the band with a gain of 1 start or more.
    offered: the names of your players that the suggestions can give, in the roster order (#170).
    missed: (name, reason) of each player on the [trade] offer list with no row. Empty if the offer list is empty.
    """

    base: tuple
    kept: list
    rows: list
    pairs: int
    in_band: int
    gains: int
    offered: tuple = ()
    missed: tuple = ()


def kept_set(players, settings):
    """The kept set of a team: the untouchable and IL players, then the highest values, settings.kept in all.

    A player with no value comes after all players with a value. The result keeps the order of players.
    """
    always = [p for p in players if settings.is_untouchable(p) or p.on_il]
    rest = sorted(
        (p for p in players if p not in always),
        key=lambda p: (p.value is None, -(p.value or 0.0)),
    )
    chosen = always + rest[: max(0, settings.kept - len(always))]
    return [p for p in players if p in chosen]


def swap(kept, give, get):
    """The kept set after a trade: get takes the spot of give. If give is not in the kept set, it does not change."""
    return [get if p == give else p for p in kept]


def spot_for(kept, give, settings):
    """The kept player whose spot the player you get takes: give if he is kept. Else the kept player with the lowest
    value who is not untouchable and not on the IL. None if each kept player is untouchable or on the IL."""
    if give in kept:
        return give
    free = [p for p in kept if not settings.is_untouchable(p) and not p.on_il]
    return min(free, key=lambda p: (p.value is not None, p.value or 0.0)) if free else None


def player_starts(players, days, slots):
    """{name: (starts, games)} of each player in all playoff weeks, with the Roster page rules."""
    fit = roster_page.lineup_fit([p.roster_player() for p in players], days, slots)
    return {p.name: fit.player_week(i)[:2] for i, p in enumerate(fit.players)}


def week_starts(players, days, slots, weeks):
    """The team starts of players in each week of weeks, with the Roster page rules (roster_page.lineup_fit())."""
    fit = roster_page.lineup_fit([p.roster_player() for p in players], days, slots)
    return tuple(fit.team_week(w)[0] for w in weeks)


def in_band(give, get, band):
    """True if the value get is in the value band of the value give: give - (1 - band[0]) x |give| to
    give + (band[1] - 1) x |give|. The band works for values below 0 too.
    band[2], if there is one, is [trade] band_floor: each side of the band is at least that wide (2026-11-13), so a
    value near 0 still has a band."""
    floor = band[2] if len(band) > 2 else 0.0
    low = give - max((1 - band[0]) * abs(give), floor)
    high = give + max((band[1] - 1) * abs(give), floor)
    return low - EDGE <= get <= high + EDGE


def rank_key(s):
    """The rank of a Suggestion: the gain, then the gain of the weakest week, then your value change."""
    return (-s.gain, -s.min_gain, -s.dv, s.give.name, s.get.name)


def limit(rows, per_player, total):
    """The first rows, at most per_player rows for each player you give and total rows in all."""
    out, per = [], Counter()
    for s in rows:
        if per[s.give.name] >= per_player:
            continue
        per[s.give.name] += 1
        out.append(s)
        if len(out) == total:
            break
    return out


def suggest(mine, others, days, slots, weeks, settings):
    """Score each 1-for-1 pair of your players and the players of the other teams. Give Suggestions.

    mine: your TradePlayers. others: the TradePlayers of the other teams (each with team_id). days: the playoff
    days (roster_page.playoff_days()). slots: [league] slots. weeks: the names of the playoff weeks.
    A pair with no value on either side is not a suggestion. The suggestions give only the offered players
    (settings.is_offered()). The untouchable players are never in a trade.
    """
    kept = kept_set(mine, settings)
    base = week_starts(kept, days, slots, weeks)
    base_starts = player_starts(kept, days, slots)
    pairs = scored = 0
    found = []
    band_hits, gain_hits = Counter(), Counter()
    for give in mine:
        if not settings.is_offered(give):
            continue
        for get in others:
            pairs += 1
            if give.value is None or get.value is None or not in_band(give.value, get.value, settings.band):
                continue
            scored += 1
            band_hits[give.name] += 1
            out = spot_for(kept, give, settings)
            core = swap(kept, out, get) if out is not None else list(kept)
            after = week_starts(core, days, slots, weeks)
            gain = sum(after) - sum(base)
            if gain >= 1:
                gain_hits[give.name] += 1
            now = player_starts(core, days, slots)
            starts, games = now.get(get.name, (0, 0)) if out is not None else (0, 0)
            lost = sorted(
                ((n, base_starts[n][0] - now[n][0]) for n in now if n in base_starts and now[n][0] < base_starts[n][0]),
                key=lambda x: -x[1],
            )
            found.append(
                Suggestion(
                    give,
                    get,
                    base,
                    after,
                    gain,
                    min(after) - min(base),
                    get.value - give.value,
                    give.value - get.value,
                    out=out,
                    starts=starts,
                    games=games,
                    lost=tuple(lost),
                )
            )
    found.sort(key=rank_key)
    rows = [
        partner_side(s, others, days, slots, weeks, settings) for s in limit(found, settings.per_player, settings.rows)
    ]
    offered = tuple(p.name for p in mine if settings.is_offered(p))
    shown = {s.give.name for s in rows}
    missed = tuple(
        (p.name, no_row_reason(p, kept, band_hits[p.name], gain_hits[p.name], settings))
        for p in mine
        if settings.listed(p) and p.name not in shown
    )
    return Suggestions(base, kept, rows, pairs, scored, sum(gain_hits.values()), offered, missed)


def no_row_reason(player, kept, band, gains, settings):
    """The reason that a player on the offer list has no row (#170). The first check that applies gives the reason.

    kept: your kept set. band: his pairs in the value band. gains: his pairs in the band with a gain.
    """
    if settings.is_untouchable(player):
        return "he is on the [trade] untouchable list, and untouchable wins over offer."
    if player.value is None:
        return "he has no value."
    if not band:
        return "no player of another team has a value in his value band."
    return f"his trades rank below the {settings.rows} trade{'' if settings.rows == 1 else 's'} that the page shows."


def partner_side(s, others, days, slots, weeks, settings):
    """The Suggestion s with the team starts of the partner before and after, by the same rule as your side."""
    team = [p for p in others if p.team_id == s.get.team_id]
    kept = kept_set(team, settings)
    before = week_starts(kept, days, slots, weeks)
    after = week_starts(swap(kept, s.get, s.give), days, slots, weeks)
    return Suggestion(**{**s.__dict__, "partner_before": before, "partner_after": after})
