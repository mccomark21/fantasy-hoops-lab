"""Tests of bluesky/x_post.py (#326): the week, the composer address and what the command opens. No test opens a window."""

from datetime import date
from urllib.parse import parse_qs, urlsplit

import pytest

from fantasyhoops.bluesky import x_post
from fantasyhoops.bluesky.post import MissingDays

TEXT = "Schedule Skyline · Jan 4–10, 2027\n\nA line & more.\n\n#FantasyBasketball #MahhhkDraft"


@pytest.fixture
def calls(monkeypatch, tmp_path):
    """Replace each step that uses the network, Chromium or a window. Return the list of the steps that ran."""
    calls = []

    def write(post, folder):
        folder.mkdir(parents=True, exist_ok=True)
        calls.append(("write", folder))

    monkeypatch.setattr(x_post.common, "OUT", tmp_path)
    monkeypatch.setattr(x_post.common, "load_config", dict)
    monkeypatch.setattr(x_post, "read_schedule", lambda: None)
    monkeypatch.setattr(x_post.espn, "main", lambda: calls.append(("fetch",)))
    monkeypatch.setattr(x_post, "build", lambda sched, start, cfg: {"text": TEXT, "start": start})
    monkeypatch.setattr(x_post, "write_post", write)
    monkeypatch.setattr(x_post, "open_folder", lambda folder: calls.append(("folder", folder)))
    monkeypatch.setattr(x_post.webbrowser, "open", lambda url: calls.append(("browser", url)) or True)
    return calls


@pytest.mark.parametrize("day", [4, 5, 10])
def test_a_late_run_gives_the_current_week(day):
    assert x_post.this_week_start(date(2027, 1, day)) == date(2027, 1, 4)


def test_the_composer_address_keeps_the_text():
    url = x_post.composer_url(TEXT)
    assert url.startswith("https://x.com/intent/post?text=")
    assert "+" not in url  # a space is %20
    assert parse_qs(urlsplit(url).query)["text"] == [TEXT]


def test_a_text_over_the_x_limit_is_an_error():
    x_post.composer_url("a" * 280)
    with pytest.raises(ValueError, match="281 characters"):
        x_post.composer_url("a" * 281)


def test_the_command_fetches_writes_and_opens(calls, tmp_path):
    x_post.main([], today=date(2027, 1, 5))
    folder = tmp_path / "bluesky" / "2027-01-04"
    assert calls == [("fetch",), ("write", folder), ("folder", folder), ("browser", x_post.composer_url(TEXT))]


def test_no_fetch_and_week(calls, tmp_path):
    x_post.main(["--no-fetch", "--week", "2027-01-11"])
    assert calls[0] == ("write", tmp_path / "bluesky" / "2027-01-11")


def test_a_scheduled_run_opens_the_composer_once_a_week(calls):
    x_post.main(["--scheduled"], today=date(2027, 1, 4))
    assert len(calls) == 4
    x_post.main(["--scheduled"], today=date(2027, 1, 5))
    assert len(calls) == 4
    x_post.main(["--scheduled"], today=date(2027, 1, 11))
    assert len(calls) == 8


def test_a_scheduled_run_after_wednesday_does_nothing(calls):
    x_post.main(["--scheduled"], today=date(2027, 1, 7))
    assert calls == []
    x_post.main(["--scheduled"], today=date(2027, 1, 6))
    assert len(calls) == 4


def test_no_browser_is_an_error_and_leaves_no_mark(calls, monkeypatch, tmp_path):
    monkeypatch.setattr(x_post.webbrowser, "open", lambda url: False)
    with pytest.raises(SystemExit, match="No browser opened"):
        x_post.main([], today=date(2027, 1, 4))
    assert not (tmp_path / "bluesky" / "2027-01-04" / x_post.MARK).exists()


def test_missing_days_open_nothing(calls, monkeypatch):
    def missing(sched, start, cfg):
        raise MissingDays("No post for this week.")

    monkeypatch.setattr(x_post, "build", missing)
    with pytest.raises(SystemExit, match="No post for this week"):
        x_post.main(["--no-fetch"])
    assert calls == []
