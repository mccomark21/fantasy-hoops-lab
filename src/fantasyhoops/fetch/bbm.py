"""Read the rest-of-season projections of Basketball Monster (BBM) from its Projections page with Playwright (#301).

The page is Members > Projections (basketballmonster.com/projections.aspx). The script opens Microsoft Edge with the
saved sign-in in .auth/bbm/. When the session has expired, a window opens: sign in by hand in that window.
Before the read, the script clears each row filter of the page, so that the table has all players. It also shows
Total Stats. After the read, it puts the original filters back. The projection source stays as the owner set it.
The script reads the page HTML, not the CSV or Excel export (owner decision of 2026-12-16, #301).
The page has no made field goals, no made free throws and no rebound split. The script calculates made free throws
from the attempts and the percentage, and made field goals (1 decimal) from the points. All rebounds go in defensive_rebounds.
If the table has fewer than MIN_PLAYERS players, the script writes no file, so the last good files stay.
The refresh run runs this script.
Run it with: python -m fantasyhoops.fetch.bbm
Output:
  data/Projections_<YYYY-MM-DD>.csv - the columns of the BBM export (EXPORT_COLUMNS), one row for each player.
    The columns that the page does not have are empty.
  The [risk] file of config.toml (data/projection_risk.csv) - name, team, conf, inj_risk, b2b, rests_b2b.
"""

import csv
import re
import sys
import time
from datetime import date

from bs4 import BeautifulSoup

from fantasyhoops.core.common import DATA, ROOT, load_config
from fantasyhoops.core.console import use_utf8_output

PROFILE = ROOT / ".auth" / "bbm"
SITE = "https://basketballmonster.com"
PAGE = f"{SITE}/projections.aspx"
SIGN_IN = f"{SITE}/login.aspx"
SIGN_IN_MINUTES = 5  # time that you have to sign in by hand when the session has expired
SIGN_IN_CHECK_SECONDS = 5
POSTBACK_TIMEOUT_MS = 120000  # the page with all players is about 1.3 MB. Each filter change loads it again
# The live run of 2026-12-16 read 552 players. A smaller table probably means that a filter stayed on.
MIN_PLAYERS = 400

# The select filters of the page and the value that shows all rows, by the CSS selector of the select element.
# StatDisplayType is not a row filter: "Total" shows the rest-of-season totals that the export has.
SELECTS = {
    "select[name=PlayerFilterControl]": "AllPlayers",
    "select[name=TeamFilterControl]": "0",
    "select[name$=StatusDropDownList]": "0",
    "select[name=BoxScoreTagFilterControlId]": "-1",
    "select[name=StatDisplayType]": "Total",
}
POSITIONS = "input[name^=pos_]"  # one checkbox for each position. All checked shows all positions
POSITIONS_ALL = "#PositionsFilterControl-all"
REFRESH = "#RefreshButton"
TABLE = "table.modern-stats-table"
PLAYER_LINK = re.compile(r"playerinfo\.aspx\?i=(\d+)")
NUMBER = re.compile(r"-?\d[\d,]*\.?\d*|-?\.\d+")

# The columns of the BBM export, in its order. The projections file keeps them, so the readers do not change.
EXPORT_COLUMNS = [
    "player_id",
    "last_name",
    "first_name",
    "games",
    "minutes",
    "field_goals_attempted",
    "field_goals",
    "free_throws_attempted",
    "free_throws",
    "threes",
    "threes_attempted",
    "offensive_rebounds",
    "defensive_rebounds",
    "assists",
    "blocks",
    "steals",
    "turnovers",
    "fouls",
    "technicals",
    "double_doubles",
    "triple_doubles",
    "comments",
]
RISK_COLUMNS = ["name", "team", "conf", "inj_risk", "b2b", "rests_b2b"]
# {key in the result of read_table(): the column label of the page with Total Stats}
LABELS = {
    "name": "Name",
    "team": "Team",
    "inj_risk": "Inj Risk",
    "conf": "Conf",
    "games": "g",
    "b2b": "b2b",
    "minutes": "min",
    "points": "pts",
    "threes": "3",
    "rebounds": "reb",
    "assists": "ast",
    "steals": "stl",
    "blocks": "blk",
    "fg_pct": "fg%",
    "field_goals_attempted": "fga",
    "ft_pct": "ft%",
    "free_throws_attempted": "fta",
    "turnovers": "to",
}
TEXT_KEYS = {"name", "team", "inj_risk"}


class PageChanged(RuntimeError):
    """The page does not have the table or a column that the reader needs."""


def number(text):
    """The first number in a cell, for example 1872.0 from "1,872.0". None for a cell with no number."""
    found = NUMBER.search(text)
    return float(found.group().replace(",", "")) if found else None


def read_table(html):
    """One dict for each player of the projections table, with the keys of LABELS, player_id and rests_b2b.

    rests_b2b is 1 when the b2b cell has the bed icon. A row with no player link (a repeated header row) is skipped.
    """
    table = BeautifulSoup(html, "html.parser").select_one(TABLE)
    if table is None or table.thead is None or table.tbody is None:
        raise PageChanged(f"The page has no projections table ({TABLE}).")
    labels = [cell.get_text(strip=True) for cell in table.thead.find_all(["th", "td"])]
    missing = [label for label in LABELS.values() if label not in labels]
    if missing:
        raise PageChanged(f"The projections table has no column {', '.join(missing)}. Show Total Stats.")
    where = {key: labels.index(label) for key, label in LABELS.items()}
    players = []
    for row in table.tbody.find_all("tr"):
        cells = row.find_all("td")
        link = row.find("a", href=PLAYER_LINK)
        if link is None or len(cells) != len(labels):
            continue
        player = {"player_id": PLAYER_LINK.search(link["href"]).group(1)}
        for key, at in where.items():
            text = cells[at].get_text(" ", strip=True)
            player[key] = text if key in TEXT_KEYS else number(text)
        player["rests_b2b"] = int(cells[where["b2b"]].find("i", class_="fa-bed") is not None)
        players.append(player)
    return players


def _count(value):
    """A count for a CSV cell: a rounded int, or "" for no value."""
    return "" if value is None else round(value)


def projection_row(player):
    """The row of the projections file for one player of read_table(), with the columns of EXPORT_COLUMNS."""
    first, _, last = player["name"].partition(" ")
    attempts = player["free_throws_attempted"] or 0
    free_throws = round(attempts * (player["ft_pct"] or 0))
    threes = player["threes"] or 0
    # points = 2 x field goals + threes + free throws (core/valuation.py). Field goals keep 1 decimal (x.5 for odd
    # points), so the points stay the same as on the page.
    field_goals = max(round(((player["points"] or 0) - threes - free_throws) / 2, 1), 0)
    row = dict.fromkeys(EXPORT_COLUMNS, "")
    row.update(
        player_id=player["player_id"],
        last_name=last,
        first_name=first,
        games=_count(player["games"]),
        minutes=_count(player["minutes"]),
        field_goals_attempted=_count(player["field_goals_attempted"]),
        field_goals=field_goals,
        free_throws_attempted=_count(player["free_throws_attempted"]),
        free_throws=free_throws,
        threes=_count(player["threes"]),
        offensive_rebounds=0,
        defensive_rebounds=_count(player["rebounds"]),
        assists=_count(player["assists"]),
        blocks=_count(player["blocks"]),
        steals=_count(player["steals"]),
        turnovers=_count(player["turnovers"]),
    )
    return row


def risk_row(player, yahoo_names):
    """The row of the [risk] file for one player. The name is the Yahoo name of data/name_overrides.csv, if it has
    one, because the readers match the Yahoo names."""
    return {
        "name": yahoo_names.get(player["player_id"]) or player["name"],
        "team": player["team"],
        "conf": _count(player["conf"]),
        "inj_risk": player["inj_risk"],
        "b2b": _count(player["b2b"]),
        "rests_b2b": player["rests_b2b"],
    }


def read_yahoo_names(path=DATA / "name_overrides.csv"):
    """{BBM player_id: Yahoo name} of data/name_overrides.csv. {} with no file."""
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as f:
        return {row["player_id"]: row["yahoo_name"] for row in csv.DictReader(f) if row.get("yahoo_name")}


def write_csv(path, columns, rows):
    """Write rows (dicts) to path with the columns in order."""
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def write_files(players, today, risk_path, yahoo_names):
    """Write the projections file of today and the [risk] file. Return the path of the projections file."""
    out = DATA / f"Projections_{today.isoformat()}.csv"
    write_csv(out, EXPORT_COLUMNS, [projection_row(p) for p in players])
    write_csv(risk_path, RISK_COLUMNS, [risk_row(p, yahoo_names) for p in players])
    return out


# The browser part. A live run checks it. The tests check the readers above.


def _signed_in(context):
    """True when the projections page opens with the cookies of the context, and does not go to another page."""
    response = context.request.get(PAGE, timeout=POSTBACK_TIMEOUT_MS)
    return response.ok and "projections.aspx" in response.url.lower()


def _sign_in(playwright):
    """A context of Edge with the saved sign-in. Open a window for a manual sign-in when the session has expired."""
    context = playwright.chromium.launch_persistent_context(PROFILE, channel="msedge", headless=True)
    if _signed_in(context):
        return context
    context.close()
    context = playwright.chromium.launch_persistent_context(PROFILE, channel="msedge", headless=False)
    page = context.pages[0] if context.pages else context.new_page()
    page.goto(SIGN_IN)
    print(f"Sign in to Basketball Monster in the Edge window. You have {SIGN_IN_MINUTES} minutes.", flush=True)
    end = time.monotonic() + SIGN_IN_MINUTES * 60
    while time.monotonic() < end:
        time.sleep(SIGN_IN_CHECK_SECONDS)
        if _signed_in(context):
            print("Signed in.", flush=True)
            return context
    context.close()
    raise TimeoutError(f"No Basketball Monster sign-in in {SIGN_IN_MINUTES} minutes.")


def _postback(page, action):
    """Do action (a select or a click that sends the page form), and wait for the new page."""
    with page.expect_navigation(wait_until="domcontentloaded", timeout=POSTBACK_TIMEOUT_MS):
        action()


def _filters(page):
    """The current filters: ({select selector: value}, {position checkbox name: checked})."""
    selects = {sel: page.eval_on_selector(sel, "e => e.value") for sel in SELECTS}
    positions = dict(page.eval_on_selector_all(POSITIONS, "es => es.map(e => [e.name, e.checked])"))
    return selects, positions


def _set_filters(page, selects, positions):
    """Set each select to its value and each position checkbox to its state, with one page load for each change."""
    for sel, value in selects.items():
        if page.eval_on_selector(sel, "e => e.value") != value:
            _postback(page, lambda sel=sel, value=value: page.select_option(sel, value))
    if all(positions.values()):
        if not all(_filters(page)[1].values()):
            _postback(page, lambda: page.click(POSITIONS_ALL))
        return
    if _filters(page)[1] != positions:
        for name, checked in positions.items():
            page.set_checked(f"input[name={name}]", checked)
        _postback(page, lambda: page.click(REFRESH))


def read_page(playwright):
    """The HTML of the projections page with all players and Total Stats. The original filters are put back."""
    context = _sign_in(playwright)
    try:
        page = context.new_page()
        page.goto(PAGE, wait_until="domcontentloaded", timeout=POSTBACK_TIMEOUT_MS)
        selects, positions = _filters(page)
        try:
            _set_filters(page, SELECTS, dict.fromkeys(positions, True))
            return page.content()
        finally:
            _set_filters(page, selects, positions)
    finally:
        context.close()


def main():
    """Read the page, then write the projections file of today and the [risk] file. Return the exit code."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        html = read_page(playwright)
    players = read_table(html)
    if len(players) < MIN_PLAYERS:
        print(f"The table has {len(players)} players, fewer than {MIN_PLAYERS}. A filter is probably on. No file.")
        return 1
    risk_path = ROOT / load_config()["risk"]["file"]
    out = write_files(players, date.today(), risk_path, read_yahoo_names())
    print(f"Wrote {out} ({len(players)} players)")
    print(f"Wrote {risk_path} ({len(players)} players)")
    return 0


if __name__ == "__main__":
    use_utf8_output()
    sys.exit(main())
