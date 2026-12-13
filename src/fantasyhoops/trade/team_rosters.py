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
"""

import csv
import os

from fantasyhoops.core import common
from fantasyhoops.core.common import name_key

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
