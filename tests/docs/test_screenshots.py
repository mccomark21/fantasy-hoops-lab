import functools
import http.server
import threading
from contextlib import contextmanager

import pytest

from fantasyhoops.core import publish
from fantasyhoops.docs import screenshots


def test_the_pages_are_the_home_page_and_each_tool_of_the_site():
    """#263: the images follow publish.TOOLS, so a new page of the site gets an image with no change here."""
    found = screenshots.pages()
    assert found[0] == ("home", publish.URL)
    assert found[1:] == [(tool, f"{publish.URL}{tool}/") for tool in publish.TOOLS]


def test_no_page_is_draft_output():
    """ADR 0002, note of 2026-10-28: the site does not show the draft board."""
    assert not [address for _, address in screenshots.pages() if "draft" in address]


@contextmanager
def local_site(root):
    """A local copy of the site layout at an http:// URL: root/index.html and root/<tool>/index.html."""
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/"
    finally:
        server.shutdown()
        server.server_close()


def chromium_or_skip():
    from playwright.sync_api import Error, sync_playwright

    with sync_playwright() as pw:
        try:
            pw.chromium.launch().close()
        except Error as e:
            pytest.skip(f"Chromium for Playwright is not installed: {str(e).splitlines()[0]}")


def test_take_writes_one_png_for_each_page(tmp_path):
    chromium_or_skip()
    site = tmp_path / "site"
    for folder in [site] + [site / tool for tool in publish.TOOLS]:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(f"<!doctype html><title>t</title><p>{folder.name}</p>", encoding="utf-8")
    out = tmp_path / "images"
    with local_site(site) as url:
        paths = screenshots.take(out, url)
    assert [p.name for p in paths] == ["home.png"] + [f"{tool}.png" for tool in publish.TOOLS]
    for path in paths:
        assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_take_stops_when_a_page_does_not_load(tmp_path):
    chromium_or_skip()
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text("<!doctype html><title>t</title>", encoding="utf-8")
    with local_site(site) as url, pytest.raises(RuntimeError, match="did not load"):
        screenshots.take(tmp_path / "images", url)
