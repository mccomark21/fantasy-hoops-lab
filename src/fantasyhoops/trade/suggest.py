"""The players, the settings, the trades and the kept set of the trade tool. It writes no file. The guide is
docs/trade/README.md.

trade/win_rank.py finds the deals and ranks them. trade/builder.py and trade/trade_builder.js compute a custom trade.
The value of a player is his Val, the Season value of core/season_value.py (#223). It is the Val of the Players page.

The kept set is the rule of the trade builder: its playoff starts count the top [trade] kept players by value. The
untouchable players ([trade] untouchable) and the IL players are always in it. The deals do not use the kept set. They
use the playoff pool of core/playoff_chance.py.
"""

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
    offer: tuple = ()

    @classmethod
    def from_config(cls, cfg):
        t = cfg["trade"]
        return cls(
            untouchable=frozenset(name_key(n) for n in t["untouchable"]),
            band=tuple(t["value_band"]) + ((float(t["band_floor"]),) if "band_floor" in t else ()),
            kept=int(t["kept"]),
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
    """One deal: 1-for-1, 2-for-1 or 2-for-2. give, get: tuples of TradePlayers. All players of get are on one team.

    In a Block, the player of the block is the first player of give.
    before, after: your team starts of each playoff week. partner_before, partner_after: the same for the other team,
    an estimate, because the rostered list does not show its IL slots.
    dv: your Val gain, sum(get) - sum(give). An open roster spot adds 0, the Val of the replacement free agent.
    starts, games: the playoff starts and the games of the players you get, in your playoff pool.
    lost: (name, starts) of each player you keep who loses playoff starts, most first.
    d_mean, d_all: the change of your mean playoff win chance and of P(win all weeks).
    their_wins: the change of the expected category wins of the other team in one matchup.
    drops: the players that the other team drops to make room in a 2-for-1, an estimate (builder.partner_drops()).
    """

    give: tuple
    get: tuple
    before: tuple
    after: tuple
    dv: float
    starts: int = 0
    games: int = 0
    lost: tuple = ()
    d_mean: float = 0.0
    d_all: float = 0.0
    their_wins: float = 0.0
    partner_before: tuple = ()
    partner_after: tuple = ()
    drops: tuple = ()

    @property
    def size(self):
        """The size of the deal, for example "2-for-1" (give two, get one)."""
        return f"{len(self.give)}-for-{len(self.get)}"

    @property
    def open_spots(self):
        """The active roster spots that the deal opens on your team. An IL player that you give opens none."""
        return max(0, sum(not p.on_il for p in self.give) - len(self.get))


@dataclass(frozen=True)
class Block:
    """The deals of one of your players, best first. reason: why he has no deal, or "" with 1 deal or more."""

    player: TradePlayer
    deals: tuple = ()
    reason: str = ""


@dataclass(frozen=True)
class Suggestions:
    """The result of win_rank.suggest(). base: your team starts of each week now.

    blocks: a Block for each player that the suggestions can give, the highest Val first.
    checked: the trades within the Val limit that the search scored. gains: those that raise your mean win chance.
    missed: the names on the [trade] offer list that are untouchable, so they have no block.
    """

    base: tuple
    blocks: tuple = ()
    checked: int = 0
    gains: int = 0
    missed: tuple = ()

    @property
    def deals(self):
        """The deals of all blocks, in the order of the page."""
        return [s for b in self.blocks for s in b.deals]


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
