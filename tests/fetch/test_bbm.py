from datetime import date

import pytest

from fantasyhoops.fetch import bbm
from fantasyhoops.fetch.bbm import PageChanged, number, projection_row, read_table, read_yahoo_names, risk_row

LABELS = ["Own", "Name", "Team", "Inj Risk", "Conf", "g", "Playoff", "b2b", "min", "pts", "3", "reb", "ast", "stl"]
LABELS += ["blk", "fg%", "fga", "ft%", "fta", "to"]
BED = '<span title="Some b2b"><i aria-hidden="true" class="fa-solid fa-bed"></i></span>'


def row(pid, name, cells):
    """A table row in the shape of the live page of 2026-12-16."""
    tds = [f"<td>{c}</td>" for c in cells]
    tds.insert(1, f'<td class="text-left"><a href="playerinfo.aspx?i={pid}">{name}</a></td>')
    return "<tr>" + "".join(tds) + "</tr>"


def page(labels=LABELS):
    head = "".join(f"<th>{label}</th>" for label in labels)
    flagg = ["", "DAL", "med", "6", "52", "12 <small>444</small>", "\xa012", "1,872.0", "1,340", "89", "363", "355"]
    flagg += ["94", "50", ".466", "965", ".870", "405", "154"]
    cade = ["IR", "DET", "high", "9", "49", "11", f"{BED}10", "1,666.0", "1,250", "80", "300", "450"]
    cade += ["60", "40", ".470", "900", ".800", "350", "180"]
    rows = row(7159, "Cooper Flagg", flagg) + row(4800, "Cade Cunningham", cade)
    # The live page repeats the header row in the body. It has no player link.
    rows += "<tr>" + "".join(f"<td>{label}</td>" for label in labels) + "</tr>"
    return f'<table class="modern-stats-table"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>'


def test_number_reads_commas_and_spaces():
    assert number("1,872.0") == 1872.0
    assert number("\xa012") == 12
    assert number(".466") == 0.466
    assert number("") is None


def test_read_table_reads_each_player_and_skips_header_rows():
    players = read_table(page())
    assert [p["player_id"] for p in players] == ["7159", "4800"]
    flagg = players[0]
    assert flagg["name"] == "Cooper Flagg"
    assert flagg["team"] == "DAL"
    assert flagg["inj_risk"] == "med"
    assert (flagg["games"], flagg["minutes"], flagg["points"], flagg["b2b"]) == (52, 1872.0, 1340, 12)
    assert flagg["rests_b2b"] == 0
    assert players[1]["rests_b2b"] == 1
    assert players[1]["b2b"] == 10


def test_read_table_names_a_missing_column():
    with pytest.raises(PageChanged, match="pts"):
        read_table(page([label for label in LABELS if label != "pts"]))


def test_read_table_needs_the_table():
    with pytest.raises(PageChanged):
        read_table("<html><body>Sign in</body></html>")


def test_projection_row_keeps_the_points_of_the_page():
    out = projection_row(read_table(page())[0])
    assert (out["player_id"], out["first_name"], out["last_name"]) == ("7159", "Cooper", "Flagg")
    assert (out["games"], out["minutes"], out["field_goals_attempted"]) == (52, 1872, 965)
    assert out["free_throws"] == round(405 * 0.870)
    assert 2 * out["field_goals"] + out["threes"] + out["free_throws"] == 1340
    assert (out["offensive_rebounds"], out["defensive_rebounds"]) == (0, 363)
    assert out["threes_attempted"] == "" and out["fouls"] == ""
    assert list(out) == bbm.EXPORT_COLUMNS


def test_projection_row_splits_a_long_last_name():
    player = dict(read_table(page())[0], name="Shai Gilgeous-Alexander Jr.")
    out = projection_row(player)
    assert (out["first_name"], out["last_name"]) == ("Shai", "Gilgeous-Alexander Jr.")


def test_risk_row_uses_the_yahoo_name():
    cade = read_table(page())[1]
    assert risk_row(cade, {"4800": "Cade Cunningham Jr."})["name"] == "Cade Cunningham Jr."
    out = risk_row(cade, {})
    assert out == {"name": "Cade Cunningham", "team": "DET", "conf": 9, "inj_risk": "high", "b2b": 10, "rests_b2b": 1}


def test_read_yahoo_names(tmp_path):
    path = tmp_path / "name_overrides.csv"
    path.write_text("player_id,name,espn_name,yahoo_name,team\n6935,Alexandre Sarr,Alex Sarr,Alex Sarr,\n1,A,B,,\n")
    assert read_yahoo_names(path) == {"6935": "Alex Sarr"}
    assert read_yahoo_names(tmp_path / "none.csv") == {}


def test_write_files(tmp_path, monkeypatch):
    monkeypatch.setattr(bbm, "DATA", tmp_path)
    risk = tmp_path / "risk.csv"
    out = bbm.write_files(read_table(page()), date(2026, 12, 16), risk, {})
    assert out.name == "Projections_2026-12-16.csv"
    lines = out.read_text(encoding="utf-8").splitlines()
    assert lines[0] == ",".join(bbm.EXPORT_COLUMNS)
    assert lines[1].startswith("7159,Flagg,Cooper,52,1872,965,")
    assert risk.read_text(encoding="utf-8").splitlines()[2] == "Cade Cunningham,DET,9,high,10,1"
