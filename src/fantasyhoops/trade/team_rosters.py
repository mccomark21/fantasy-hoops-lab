"""The players of every fantasy team, your team included, in one data file (#291). It writes data/team_rosters.csv.

The planning run (adds/plan.py) calls save() after its Yahoo reads. It makes no extra Yahoo read for the file:
- The players of the other teams come from the rostered list (players/page.py read_owners(), trade/rostered.py),
  in the projected view.
- Your players come from your team page (adds/readers.py read_roster()). The team page gives the slot of each player,
  so the il column is 1 or 0 for your players. The rostered list gives no slot, so the il column is empty for the
  players of the other teams.
- A row of your team in the rostered list is not kept. The team page gives your players.

Columns: read_at (the time of the read of the rostered list, ISO 8601 with the UTC offset), team_id, team_name,
name (the Yahoo name), name_key (core/common.py name_key(), the key that the projections file and the other data
files use to join), positions (the Yahoo positions, joined with "/"), nba_team and il.
A failed or skipped read of the rostered list writes no file. The run then prints a warning and the last good file
stays.

read() reads the file back for core/team_value.py (#292): the players of each team as roster.RosterPlayer, grouped by
team. A missing or empty file gives no teams and a status that says why.
"""

import csv
import os
from dataclasses import dataclass, field

from fantasyhoops.core import common
from fantasyhoops.core.common import name_key
from fantasyhoops.core.roster import RosterPlayer

FILE_NAME = "team_rosters.csv"
COLUMNS = ["read_at", "team_id", "team_name", "name", "name_key", "positions", "nba_team", "il"]


def path():
    """The path of the file: data/team_rosters.csv (common.DATA at the time of the call)."""
    return common.DATA / FILE_NAME


def rows(rostered, roster, own_team, own_name, read_at):
    """The rows of the file, as a list of dicts with the keys of COLUMNS.

    rostered: the RosteredRead of the rostered list. roster: your players (a list of readers.Player) from your team
    page. own_team: your team ID ([adds] team). own_name: the name of your team, or None. With None, the name comes
    from a row of your team in the rostered list, or is empty. read_at: the time of the read (a datetime).
    """
    stamp = read_at.isoformat(timespec="seconds")
    others = [r for r in rostered.projected if r.team_id != own_team]
    if not own_name:
        own_name = next((r.team_name for r in rostered.projected if r.team_id == own_team), "")

    def row(player, team, team_name, il):
        return {
            "read_at": stamp,
            "team_id": team,
            "team_name": team_name,
            "name": player.name,
            "name_key": name_key(player.name),
            "positions": "/".join(player.positions),
            "nba_team": player.team,
            "il": il,
        }

    mine = [row(p, own_team, own_name, int(p.on_il)) for p in roster]
    theirs = [row(r.player, r.team_id, r.team_name, "") for r in others]
    return sorted(mine + theirs, key=lambda r: (r["team_id"], r["name_key"]))


def save(rostered, roster, own_team, own_name, read_at):
    """Write the file from the rostered list and your roster. Return the path, or None if the run wrote no file.

    rostered: the RosteredRead of read_owners(), or None if the read failed or the run skipped it. Then the function
    prints a warning and writes no file, so that the last good file stays. A read with no player of another team
    counts as a failed read. The other arguments: as in rows().
    The function writes a temporary file first and then replaces the file, so that a stopped run leaves no half file.
    """
    if rostered is None or not any(r.team_id != own_team for r in rostered.projected):
        print(f"Warning: the run has no rostered list of the other teams. It keeps the old {path()}.")
        return None
    out = path()
    out.parent.mkdir(parents=True, exist_ok=True)
    temporary = out.with_name("team_rosters.tmp.csv")  # *.csv: .gitignore covers a left temporary file
    with temporary.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows(rostered, roster, own_team, own_name, read_at))
    os.replace(temporary, out)
    return out


OK, MISSING, EMPTY = "ok", "missing", "empty"  # the status of read()


@dataclass(frozen=True)
class TeamRoster:
    """The players of one fantasy team in the file.

    players: roster.RosterPlayer for each row, with slot "IL" for an IL player and no rank. The caller sets the rank,
    for example with dataclasses.replace(). name_keys: {name: name_key}, to join the projections.
    il_known: True if the file gives the IL mark of each player of the team (only your team, see the docstring above).
    """

    team_id: int
    team_name: str
    players: tuple
    name_keys: dict
    il_known: bool


@dataclass(frozen=True)
class TeamRosters:
    """The file read back. status: OK, MISSING (no file) or EMPTY (no player rows). teams: {team_id: TeamRoster}.

    read_at: the read_at value of the file (ISO 8601 text), or None with no rows.
    """

    status: str
    teams: dict = field(default_factory=dict)
    read_at: str | None = None

    @property
    def ok(self):
        return self.status == OK


def read(file=None):
    """The TeamRosters of the file (path() if file is None). A missing or empty file gives no teams, with no error."""
    file = path() if file is None else file
    if not file.exists():
        return TeamRosters(MISSING)
    with file.open(encoding="utf-8", newline="") as f:
        records = list(csv.DictReader(f))
    if not records:
        return TeamRosters(EMPTY)
    groups = {}
    for r in records:
        groups.setdefault(int(r["team_id"]), []).append(r)
    teams = {}
    for team_id, rs in groups.items():
        players = tuple(
            RosterPlayer(
                r["name"],
                r["nba_team"],
                tuple(p for p in r["positions"].split("/") if p),
                slot="IL" if r["il"] == "1" else "",
            )
            for r in rs
        )
        teams[team_id] = TeamRoster(
            team_id,
            rs[0]["team_name"],
            players,
            {r["name"]: r["name_key"] for r in rs},
            all(r["il"] in ("0", "1") for r in rs),
        )
    return TeamRosters(OK, teams, max(r["read_at"] for r in records))
