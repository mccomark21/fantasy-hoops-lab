"""Tests of trade/team_rosters.py (#291). Each test writes in tmp_path: common.DATA points there."""

import csv
from datetime import datetime, timedelta, timezone

import pytest

from fantasyhoops.adds.readers import Player
from fantasyhoops.core import common
from fantasyhoops.trade import team_rosters
from fantasyhoops.trade.rostered import RosteredPlayer, RosteredRead

READ_AT = datetime(2026, 12, 13, 9, 30, tzinfo=timezone(timedelta(hours=-5)))


@pytest.fixture(autouse=True)
def data_in_tmp(monkeypatch, tmp_path):
    """The file goes in tmp_path/data, never in the real data/ folder."""
    monkeypatch.setattr(common, "DATA", tmp_path / "data")


def rostered(*players):
    return RosteredRead(projected=list(players), recent=[], pages={}, no_link=[], skipped_recent=True)


def other(name, team_id, team_name, positions=("C",), nba="BOS"):
    return RosteredPlayer(Player(name, nba, positions), 10.0, {}, team_id=team_id, team_name=team_name)


def read_file():
    with team_rosters.path().open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


MINE = [
    Player("Cooper Flagg", "DAL", ("SF", "PF"), slot="SF"),
    Player("Paolo Banchero", "ORL", ("PF",), slot="IL"),
]
OTHERS = [
    other("Bam Adebayo", 4, "A Team Has No Name", ("PF", "C"), "MIA"),
    other("Neemias Queta", 7, "Shady McGrady", ("C",), "BOS"),
    # A row of your team in the rostered list: the team page gives your players, so the file does not keep it.
    other("Cooper Flagg", 1, "TradeMark™", ("SF", "PF"), "DAL"),
]


def test_the_file_has_the_players_of_every_team_with_your_team():
    path = team_rosters.save(rostered(*OTHERS), MINE, 1, "TradeMark™", READ_AT)
    assert path == common.DATA / "team_rosters.csv"
    found = read_file()
    assert [(r["team_id"], r["team_name"], r["name"]) for r in found] == [
        ("1", "TradeMark™", "Cooper Flagg"),
        ("1", "TradeMark™", "Paolo Banchero"),
        ("4", "A Team Has No Name", "Bam Adebayo"),
        ("7", "Shady McGrady", "Neemias Queta"),
    ]
    assert list(found[0]) == team_rosters.COLUMNS
    assert {r["read_at"] for r in found} == {"2026-12-13T09:30:00-05:00"}
    adebayo = found[2]
    assert (adebayo["positions"], adebayo["nba_team"], adebayo["name_key"]) == ("PF/C", "MIA", "bam adebayo")


def test_the_il_column_marks_your_il_players_and_is_empty_for_the_other_teams():
    team_rosters.save(rostered(*OTHERS), MINE, 1, "TradeMark™", READ_AT)
    il = {r["name"]: r["il"] for r in read_file()}
    assert il == {"Cooper Flagg": "0", "Paolo Banchero": "1", "Bam Adebayo": "", "Neemias Queta": ""}


def test_the_name_key_joins_a_name_with_an_accent_and_a_suffix():
    team_rosters.save(
        rostered(other("Alperen Şengün", 5, "X"), other("Jaren Jackson Jr.", 5, "X")), [], 1, "T", READ_AT
    )
    assert {r["name_key"] for r in read_file()} == {"alperen sengun", "jaren jackson"}


def test_with_no_team_name_the_name_comes_from_the_rostered_list():
    team_rosters.save(rostered(*OTHERS), MINE, 1, None, READ_AT)
    assert {r["team_name"] for r in read_file() if r["team_id"] == "1"} == {"TradeMark™"}


@pytest.mark.parametrize("failed", [None, rostered(), rostered(other("Cooper Flagg", 1, "TradeMark™"))])
def test_a_failed_or_skipped_read_keeps_the_last_good_file(capsys, failed):
    team_rosters.save(rostered(*OTHERS), MINE, 1, "TradeMark™", READ_AT)
    before = team_rosters.path().read_bytes()
    assert team_rosters.save(failed, MINE, 1, "TradeMark™", READ_AT) is None
    assert team_rosters.path().read_bytes() == before
    assert "Warning: the run has no rostered list of the other teams" in capsys.readouterr().out
    assert not list(team_rosters.path().parent.glob("*.tmp.csv"))


def test_read_groups_the_players_by_team_as_roster_players_with_the_il_slot():
    team_rosters.save(rostered(*OTHERS), MINE, 1, "TradeMark™", READ_AT)
    got = team_rosters.read()
    assert got.ok and got.read_at == READ_AT.isoformat(timespec="seconds")
    mine = got.teams[1]
    assert mine.team_name == "TradeMark™" and mine.il_known
    by_name = {p.name: p for p in mine.players}
    assert by_name["Paolo Banchero"].on_il and not by_name["Cooper Flagg"].on_il
    assert by_name["Cooper Flagg"].positions == ("SF", "PF") and by_name["Cooper Flagg"].team == "DAL"
    assert by_name["Cooper Flagg"].rank is None
    assert mine.name_keys["Cooper Flagg"] == common.name_key("Cooper Flagg")
    theirs = got.teams[4]
    assert not theirs.il_known and not any(p.on_il for p in theirs.players)
    assert set(got.teams) == {1} | {p.team_id for p in OTHERS}


def test_read_of_a_missing_file_gives_no_teams_and_the_missing_status():
    got = team_rosters.read()
    assert (got.status, got.teams, got.read_at, got.ok) == (team_rosters.MISSING, {}, None, False)


def test_read_of_a_file_with_only_the_header_gives_the_empty_status():
    team_rosters.path().parent.mkdir(parents=True)
    team_rosters.path().write_text(",".join(team_rosters.COLUMNS) + "\n", encoding="utf-8")
    got = team_rosters.read()
    assert (got.status, got.teams) == (team_rosters.EMPTY, {})
