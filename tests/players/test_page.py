import json
import re
from datetime import date

import pandas as pd
import pytest

from fantasyhoops.adds.readers import Player
from fantasyhoops.core import chart, common, profile, tokens
from fantasyhoops.core import publish as site
from fantasyhoops.players import categories, data, page, value
from fantasyhoops.players.data import Played, Projected
from fantasyhoops.trade.rostered import RosteredPlayer, RosteredRead

CFG = {"league": {"teams": 14, "projections": "data/Projections_*.csv"}, "weights": {"pts": 1.0, "reb": 1.0}}
# The cats of Ace Bailey on the data of 2026-10-29 (players/categories.py), with the REB gap. He has no box
# scores, so the fields of players/spread.py are empty.
CATS = {
    "n": 5,
    "pool": 140,
    "games": 0,
    "swing_note": {"most": None, "least": None},
    "rows": [
        {
            "cat": "PTS",
            "w": 1.0,
            "k": 4,
            "proj": 33.2,
            "now": 35.4,
            "line": 15.56,
            "raw": 14.2,
            "shrunk": 14.81,
            "nw": 0.56,
            "top": 45,
            "box": None,
            "dots": [],
            "avg": None,
            "sd": None,
            "low": None,
            "high": None,
            "swing": None,
        },
        {
            "cat": "REB",
            "w": 1.0,
            "k": 4,
            "proj": 25.4,
            "now": 63.2,
            "line": 4.01,
            "raw": 8.0,
            "shrunk": 6.23,
            "nw": 0.56,
            "top": 20,
            "box": None,
            "dots": [],
            "avg": None,
            "sd": None,
            "low": None,
            "high": None,
            "swing": None,
        },
    ],
    "gap": {"cat": "REB", "now": 63, "proj": 25},
}
OWNERS = [
    RosteredPlayer(Player("Ace Bailey", "UTAH", ("SF", "PF")), 0, {}, 1, "Lamb Chops"),
    RosteredPlayer(Player("Karl-Anthony Towns", "NY", ("PF", "C")), 0, {}, 3, "Doncic Go"),
]


def write(monkeypatch, root=None):
    """write_site() with fixture owners, projections and games. root: the repo root of the data files (common.ROOT).

    No root: a folder with no data files, so the page has no box scores and no projections file.
    """
    root = root or common.OUT / "no-data"
    monkeypatch.setattr(common, "ROOT", root)
    monkeypatch.setattr(common, "DATA", root / "data")
    projected = {"ace bailey": Projected("Ace Bailey", "UTAH", ("SF",), 0.52)}
    monkeypatch.setattr(data, "read_projected", lambda cfg: (projected, "Projections_2026-10-12.csv"))
    played = {"fa five": Played("Fa Five", "BOS", 5)}
    monkeypatch.setattr(data, "read_played", lambda: (played, "2026-10-20", "2026-10-28"))
    monkeypatch.setattr(categories, "read_categories", lambda cfg: {"ace bailey": CATS})
    read = RosteredRead(OWNERS, [], {}, [], True)
    return page.write_site(read, 1, CFG, date(2026, 10, 30), replacement=None)


def test_write_site_writes_the_page_the_player_file_and_the_font(monkeypatch):
    index, files = write(monkeypatch)
    assert index == common.OUT / "players" / "index.html" and files == (common.OUT / "players" / "players.json",)
    content = json.loads(files[0].read_text(encoding="utf-8"))
    assert content["meta"] == {
        "made": "2026-10-30",
        "rostered": 2,
        "free_agents": 1,
        "min_games": 5,
        "projections": "Projections_2026-10-12.csv",
        "log_first": "2026-10-20",
        "log_last": "2026-10-28",
        "replacement_rank": 15,
        "has_val": False,
        "val_basis": None,
        "season_replacement": None,
        "value": None,
        "luck": None,
    }
    assert [p["slug"] for p in content["players"]] == ["ace-bailey", "fa-five", "karl-anthony-towns"]
    ace = content["players"][0]
    assert ace["cats"] == CATS and "cats" not in content["players"][1]
    assert ace["signals"] == [
        {"kind": "Projection gap", "quadrant": "cats", "up": True, "text": "REB above projection: percentile 63 vs 25"}
    ]
    assert content["bands"]["UTAH"] == site.band_style("UTAH") and content["bands"][""] == site.band_style(None)
    assert (index.parent / "fonts" / "archivo-latin.woff2").exists()
    html = index.read_text(encoding="utf-8")
    assert "3 players: 2 rostered and 1 free agents." in html
    assert html.count(chart.CHART_STYLE) == 1 and html.count('id="lab-pmodal"') == 1
    assert '<a href="../players/" aria-current="page">Players</a>' in html
    assert '"min_games"' not in html  # the page reads the shared file, it does not hold the players


def test_the_player_file_has_the_team_the_positions_rests_b2b_and_the_proj_val(monkeypatch):
    """#213: the fields of the playoffs page. A player with no Val has the projection-based Val of the run."""
    root = common.OUT / "no-data"
    monkeypatch.setattr(common, "ROOT", root)
    monkeypatch.setattr(common, "DATA", root / "data")
    projected = {
        "ace bailey": Projected("Ace Bailey", "UTAH", ("SF",), 0.52, 2.0),
        "karl anthony towns": Projected("Karl-Anthony Towns", "NY", ("C",), 4.65, 4.0),
    }
    monkeypatch.setattr(data, "read_projected", lambda cfg: (projected, "Projections_2026-10-12.csv"))
    monkeypatch.setattr(data, "read_played", lambda: ({}, None, None))
    monkeypatch.setattr(data, "read_resters", lambda cfg: {"karl anthony towns"})
    ace = data.Valued(Player("Ace Bailey", "UTAH", ("SF", "PF")), 0.52)
    monkeypatch.setattr(data, "market_values", lambda *args: {"ace bailey": ace})
    monkeypatch.setattr(page, "add_quadrants", lambda *args: (None, None))
    monkeypatch.setattr(categories, "read_categories", lambda cfg: {})
    read = RosteredRead(OWNERS, [], {}, [], True)
    _, files = page.write_site(read, 1, CFG, date(2026, 10, 30), replacement=1.5, scale=None)
    players = {p["slug"]: p for p in json.loads(files[0].read_text(encoding="utf-8"))["players"]}
    got = {s: (p["team"], p["pos"], p["rests_b2b"], p["val"], p["proj_val"]) for s, p in players.items()}
    assert got == {
        "ace-bailey": ("UTAH", "SF/PF", 0, 0.52, None),
        "karl-anthony-towns": ("NY", "PF/C", 1, None, 2.5),  # 4.0 - the replacement value 1.5
    }


def test_the_menu_and_the_page_head_describe_the_players_page():
    assert site.TOOLS["players"][0] == "Players" and "report card" in site.TOOLS["players"][1]
    html = page.render(CFG, {"rostered": 1, "free_agents": 0})
    assert "<title>Players</title>" in html and site.page_meta("players", "Players") in html
    assert re.findall(r"<li><a[^>]*>([^<]*)</a></li>", html.split("</nav>")[0])[-4] == "Players"


def records():
    out = []
    for n, (name, owner) in enumerate([("Ace Bailey", "Lamb Chops"), ("Karl-Anthony Towns", None), ("Fa Five", None)]):
        out.append(
            {
                "slug": profile.slug(name),
                "name": name,
                "team": "NY",
                "pos": "C",
                "owner": owner,
                "mine": False,
                "val": 3.0 - n,
                "games": 5,
                "signals": [],
            }
        )
    return out


def test_at_1440_by_900_the_header_and_the_3_quadrants_fit_with_no_page_scroll(modal_site):
    pg = modal_site.open("players", page.render(CFG, {"rostered": 1, "free_agents": 2}), records=records())
    pg.locator("#pc-name").wait_for()
    assert pg.evaluate("location.hash") == "#ace-bailey"  # no hash: the first player
    assert pg.evaluate("document.documentElement.scrollHeight") <= 900
    quads = [q.bounding_box() for q in pg.locator("#pp-card .lc-q").all()]
    role, cats, worth = quads  # Categories and Luck: the right column, the full height of Role plus Value
    assert role["x"] == worth["x"] < cats["x"] and role["y"] == cats["y"] < worth["y"]
    assert cats["y"] + cats["height"] == pytest.approx(worth["y"] + worth["height"], abs=1)
    assert max(q["y"] + q["height"] for q in quads) <= 900
    assert chart.style_problems(pg.content()) == []


def test_below_800px_the_quadrants_stack(modal_site):
    modal_site.page.set_viewport_size({"width": 390, "height": 844})
    pg = modal_site.open("players", page.render(CFG, {"rostered": 1, "free_agents": 2}), records=records())
    pg.locator("#pc-name").wait_for()
    quads = [q.bounding_box() for q in pg.locator("#pp-card .lc-q").all()]
    assert len({round(q["x"]) for q in quads}) == 1 and [q["y"] for q in quads] == sorted(q["y"] for q in quads)
    assert pg.evaluate("document.documentElement.scrollWidth") <= 390


def test_the_search_finds_a_player_and_the_hash_keeps_the_pick_on_load_back_and_forward(modal_site):
    pg = modal_site.open(
        "players", page.render(CFG, {"rostered": 1, "free_agents": 2}), records=records(), hash="#fa-five"
    )
    pg.locator("#pc-name").wait_for()
    assert pg.locator("#pc-name").text_content() == "Fa Five"
    assert pg.title() == "Fa Five · Players · Fantasy Hoops Lab"
    pg.fill("#pp-q", "towns")
    pg.press("#pp-q", "Enter")
    pg.wait_for_function("document.getElementById('pc-name').textContent === 'Karl-Anthony Towns'")
    assert pg.evaluate("location.hash") == "#karl-anthony-towns"
    pg.go_back()
    pg.wait_for_function("document.getElementById('pc-name').textContent === 'Fa Five'")
    pg.go_forward()
    pg.wait_for_function("document.getElementById('pc-name').textContent === 'Karl-Anthony Towns'")
    pg.fill("#pp-q", "nobody")
    pg.press("#pp-q", "Enter")
    assert pg.locator("#pp-msg").text_content() == "No player on this page has that name."
    assert pg.evaluate("location.hash") == "#karl-anthony-towns"


class FailingReader:
    def __init__(self, error):
        self.error = error

    def get(self, path):
        raise self.error


def test_each_failed_owner_read_gives_none_and_a_warning(capsys):
    from playwright.sync_api import TimeoutError as PlaywrightTimeout

    from fantasyhoops.adds.session import PageNotReady

    for error in (PlaywrightTimeout("Timeout"), ConnectionError("down"), PageNotReady("no table"), OSError("reset")):
        assert page.read_owners(FailingReader(error), True) is None
        assert f"({type(error).__name__}: " in capsys.readouterr().out


def test_the_players_page_has_its_own_tooltip_card_outside_the_closed_dialog(modal_site):
    """The modal tooltip sits in the dialog (build note 3). A closed dialog hides it, so the page has its own."""
    pg = modal_site.open("players", page.render(CFG, {"rostered": 1, "free_agents": 2}), records=records())
    pg.locator("#pc-name").wait_for()
    assert pg.evaluate("LabCard.tip(document.getElementById('pp-card')).id") == "lab-tt-page"
    pg.evaluate(
        "(() => { const t = LabCard.tip(document.getElementById('pp-card'));"
        " t.textContent = 'Oct 28 vs SA'; t.style.left = '300px'; t.style.top = '300px'; t.hidden = false; })()"
    )
    assert pg.locator("#lab-tt-page").is_visible()
    pg.goto(modal_site.url + "players/#player=ace-bailey")
    pg.locator("#lab-pm-name").wait_for()
    assert pg.evaluate("LabCard.tip(document.getElementById('lab-pm-card')).id") == "lab-tt"


def test_a_yahoo_block_in_the_owner_read_is_not_caught():
    """#107: a Yahoo block stops the planning run."""
    import pytest

    from fantasyhoops.adds.session import YahooBlocked

    with pytest.raises(YahooBlocked):
        page.read_owners(FailingReader(YahooBlocked("HTTP 999")), True)


STAT_KEYS = ["pts", "reb", "ast", "threes", "stl", "blk"]
# The config of the repo (the valuation pool of categories.projected_lines() needs all of it), with the Consistency
# signal from 5 games.
QUAD_CFG = common.load_config()
QUAD_CFG["players"] = {**QUAD_CFG["players"], "value": {**QUAD_CFG["players"]["value"], "consistency_min_games": 5}}
SCALE = pd.DataFrame({c: [1.0, 1.0] for c in STAT_KEYS}, index=["mean", "std"])


def quadrant_data(root, names, games):
    """data/box_scores.csv with games games of each name, and a projections file with each name and 200 more rows.

    The more rows fill the valuation pool (140 players) of categories.projected_lines().
    """
    (root / "data").mkdir(parents=True)
    box = [
        {
            "game_id": str(100 + g),
            "date": f"2026-10-{20 + g}",
            "team": "NY",
            "opponent": "SA",
            "player_id": str(i),
            "player": name,
            "starter": True,
            "played": True,
            **{"pts": 2 + i + g % 3, "reb": 1, "ast": 1, "fg3m": 1, "stl": 1, "blk": 1},
        }
        for i, name in enumerate(names)
        for g in range(games)
    ]
    pd.DataFrame(box).to_csv(root / "data" / "box_scores.csv", index=False)
    rows = [
        {"player_id": i, "first_name": n.split()[0], "last_name": n.split()[1], "games": 10, "minutes": 300 - i}
        for i, n in enumerate(names)
    ]
    rows += [
        {"player_id": 1000 + i, "first_name": "Filler", "last_name": f"P{i}", "games": 10, "minutes": 100}
        for i in range(200)
    ]
    stats = {"field_goals": 40, "threes": 10, "free_throws": 10, "offensive_rebounds": 10, "defensive_rebounds": 10}
    stats |= {"assists": 10, "steals": 10, "blocks": 10}
    projections = pd.DataFrame(rows).assign(**stats)
    projections.to_csv(root / "data" / "Projections_2026-10-12.csv", index=False)


def test_the_quadrants_add_the_value_block_and_the_consistency_signal(monkeypatch, tmp_path):
    names = ["Ace Bailey", "Bo Two", "Cy Three", "Di Four", "Ed Five", "Fa Six", "Gu Seven"]
    root = tmp_path / "repo"
    quadrant_data(root, names, 5)
    monkeypatch.setattr(common, "ROOT", root)
    monkeypatch.setattr(common, "DATA", root / "data")
    found = [{"slug": profile.slug(n), "name": n, "val": 1.0 + i, "signals": []} for i, n in enumerate(names)]
    meta, luck_meta = page.add_quadrants(found, QUAD_CFG, SCALE, 0.0)
    assert luck_meta is None and found[0]["luck"] is None  # no data/nba_stats.csv
    assert meta["spike"] == 1.0 and meta["pool_games"] is None  # 7 Vals: the top-30 level is the last one
    ace = found[0]
    assert ace["value"]["n"] == 5 and len(ace["value"]["games"]) == 5 and ace["value"]["past"] is None
    assert ace["signals"] == [{"kind": "Consistency", "quadrant": "value", "up": True, "text": "Spikes: 5 of 5 games"}]


def test_with_no_val_the_value_quadrant_says_so(monkeypatch, tmp_path):
    root = tmp_path / "repo"
    quadrant_data(root, ["Ace Bailey", "Bo Two"], 2)
    monkeypatch.setattr(common, "ROOT", root)
    monkeypatch.setattr(common, "DATA", root / "data")
    found = [{"slug": profile.slug(n), "name": n, "val": None, "signals": []} for n in ("Ace Bailey", "Bo Two")]
    for scale in (SCALE, None):  # None: a run with no projections file
        assert page.add_quadrants(found, QUAD_CFG, scale, None) == (None, None)
        assert found[0]["value"] == {"n": 0, "empty": value.NO_VAL}


def test_a_bad_stats_file_gives_a_warning_and_no_luck(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(common, "ROOT", tmp_path)
    monkeypatch.setattr(common, "DATA", tmp_path)
    (tmp_path / "nba_stats.csv").write_text("nba_id\n1\n", encoding="utf-8")
    found = [{"slug": "ace-bailey", "name": "Ace Bailey", "val": None, "signals": []}]
    assert page.add_quadrants(found, QUAD_CFG, None, None) == (None, None)
    assert found[0]["luck"] is None and "Warning: the player cards have no luck" in capsys.readouterr().out


VALUE_META = {
    **common.load_config()["players"]["value"],
    "spike": 4.0,
    "tiers": [[10, 7.19], [30, 4.81], [60, 3.42], [100, 1.78]],
    "pool_games": 10,
    "pool": 367,
    "past_season": "2025-26",
}
# (the value, the value at normal shooting, the rank) of the 10 games. Game 7 is above the cap.
BARS = [(3.8, 3.5, 55), (0.8, 2.2, 130), (-4.0, -3.2, 305), (1.3, 1.8, 113), (-2.3, -3.6, 237)]
BARS += [(3.2, 0.5, 65), (11.5, 8.9, 3), (5.5, 4.6, 18), (-0.2, 0.8, 161), (6.1, 2.7, 17)]
WHY = {"min": [20.3, 28.5], "usg": [23.2, 23.4], "shooting": "hot", "other": "down"}


def value_record(bars=BARS, **changes):
    """The "value" block of a player with bars as his last games, in the shape of players/tiers.py tier_block()."""
    games = [
        {"d": f"Nov {i + 1}", "opp": "SA", "start": i % 2 == 0, "close": i == 1, "v": v, "x": x, "place": place}
        | {"reb": 7, "ast": 5, "stl": 1, "blk": 0}
        | {"pts": 20, "tpm": 2, "xpts": None if x is None else 18.4, "xtpm": None if x is None else 1.6}
        | {"usg": 29.0 if i == 3 else 22.0}
        for i, (v, x, place) in enumerate(bars)
    ]
    block = {"n": 18, "duds": 3, "spikes": 5, "consistency_min": 10, "rate_flag": 0.4, "games": games, "l5": 5.22}
    block |= {"last": 15, "normal": 49, "season": 26, "heat": "hot", "usual": 23.2, "why": WHY, "past": True}
    return block | changes


def quadrant_records():
    """The records() players and 2 more, each with a Value block."""
    extra = [("bo-two", "Bo Two"), ("cy-three", "Cy Three")]
    out = records() + [
        {"slug": s, "name": n, "team": "BOS", "pos": "PG", "owner": None, "mine": False, "val": 0.5, "games": 5}
        for s, n in extra
    ]
    for r in out:
        r["value"] = value_record()
    return out


def open_value(site, meta=VALUE_META, **changes):
    """(The Players page, its Value quadrant) for a player with value_record(**changes)."""
    found = quadrant_records()
    found[0]["value"] = value_record(**changes)
    text = page.render(CFG, {"rostered": 1, "free_agents": 4})
    pg = site.open("players", text, records=found, value_meta=meta)
    pg.locator("#pc-name").wait_for()
    return pg, pg.locator("#pc-q-value")


def svg_texts(quadrant):
    return quadrant.locator("svg text").evaluate_all("ns => ns.map(n => n.textContent)")


def test_the_value_quadrant_draws_the_tier_bars(modal_site):
    pg, q = open_value(modal_site)
    assert (
        q.locator("h3 .lc-lab").inner_text() == "Last 5: playing like #15 · #49 with normal shooting (hot) · season #26"
    )
    assert q.locator(".lc-why").inner_text() == "Why: minutes 20 → 29 · usage flat · shooting hot · other stats down"
    texts = svg_texts(q)
    assert {"Top 10", "Top 30", "Top 60", "Top 100", "replacement", "usual 23%", "usage %"} <= set(texts)
    assert "last 5 games: average #15 (dashed line)" in texts
    # A word from an effect of 2.0, and on the largest effect. The bar above the cap has its rank and a slash.
    assert [t for t in texts if t.startswith(("hot", "cold"))] == ["hot #3", "hot", "hot", "cold"]
    assert q.locator(".lab-c-cut").count() == 1 and "Slash:" in q.locator(".lab-c-state").last.inner_text()
    assert q.locator(".lab-c-normal").count() == q.locator(".lab-c-actual").count() == 10
    assert q.locator("rect.lab-c-hot").count() == 6 and q.locator(".lab-c-lost").count() == 4
    content = pg.content()
    assert chart.style_problems(content) == [] and chart.label_overlaps(content) == []


def test_a_bar_below_replacement_hangs_from_the_replacement_line(modal_site):
    _, q = open_value(modal_site)
    line = float(q.locator(".lab-c-tier").last.get_attribute("y1"))
    gray = q.locator(".lab-c-normal").evaluate_all(
        "ns => ns.map(n => [+n.getAttribute('y'), +n.getAttribute('height')])"
    )
    tick = q.locator(".lab-c-actual").evaluate_all("ns => ns.map(n => +n.getAttribute('y1'))")
    assert gray[2][0] == pytest.approx(line, abs=0.02) and tick[2] > line  # a game at -4.0
    assert gray[0][0] < line and gray[0][0] + gray[0][1] == pytest.approx(line, abs=0.02)  # a game at +3.8
    assert gray[8][1] == 0  # normal shooting above 0, the game below 0: the lost part crosses the line
    assert tick[6] < tick[9] < tick[0] < line < tick[8] < tick[4] < tick[2]


@pytest.mark.parametrize("theme, colors", [("light", tokens.LIGHT), ("dark", tokens.DARK)])
def test_red_is_only_hot_in_the_value_quadrant(modal_site, theme, colors):
    pg, q = open_value(modal_site)
    pg.evaluate("t => { document.documentElement.dataset.theme = t; }", theme)

    def rgb(name):
        return f"rgb({', '.join(str(int(colors[name][i : i + 2], 16)) for i in (1, 3, 5))})"

    red = q.locator("*").evaluate_all(
        "(ns, c) => [...new Set(ns.filter(n => c.includes(getComputedStyle(n)[n.closest('svg') ? 'fill' : 'color'])).map(n => n.textContent || n.getAttribute('class')))]",
        [rgb("lab-hot"), rgb("lab-red")],
    )
    assert sorted(red) == ["Red ▲", "hot", "lab-c-hot"]
    ground = "n => getComputedStyle(n.closest('.lab-card')).backgroundColor"
    assert q.evaluate(ground) == rgb("lab-stock")  # lab-cold text has 4.5:1 on lab-stock
    assert q.locator(".lab-c-halo").first.evaluate("n => getComputedStyle(n).stroke") == rgb("lab-stock")


def test_a_game_column_shows_the_tooltip_card_and_the_crosshair(modal_site):
    pg, q = open_value(modal_site)
    q.locator(".lab-c-hit").nth(1).hover()
    tip = pg.locator("#lab-tt-page")
    tip.wait_for(state="visible")
    assert tip.locator(".lab-tt-ctx").inner_text() == "Nov 2 vs SA · bench · close game"
    assert tip.locator(".lab-tt-num").inner_text() == "#130"
    assert tip.locator(".lab-tt-lab").inner_text() == "level · usage 22%"
    assert tip.locator("dt").all_inner_texts() == [
        "Value · normal shooting",
        "PTS · 3PM",
        "REB · AST",
        "STL · BLK",
        "Normal PTS · 3PM",
    ]
    assert tip.locator("dd").all_inner_texts() == ["+0.80 · +2.20", "20 · 2", "7 · 5", "1 · 0", "18.4 · 1.6"]
    assert q.locator(".lab-c-cross").get_attribute("visibility") == "visible"
    pg.mouse.move(5, 5)
    tip.wait_for(state="hidden")
    assert q.locator(".lab-c-cross").get_attribute("visibility") == "hidden"
    # The keyboard: each game column is a tab stop with the card text as its aria-label.
    first = q.locator(".lab-c-hit").first
    assert first.get_attribute("tabindex") == "0" and first.get_attribute("aria-describedby") == "lab-tt-page"
    assert first.get_attribute("aria-label").startswith("Nov 1 vs SA · start. #55 level · usage 22%. Value · normal")
    first.focus()
    tip.wait_for(state="visible")
    pg.keyboard.press("Escape")
    tip.wait_for(state="hidden")


def test_a_player_with_few_games_gets_a_clear_state(modal_site):
    few = {"n": 3, "l5": None, "last": None, "normal": None, "season": None, "heat": None, "why": None}
    _, q = open_value(modal_site, bars=BARS[:3], **few)
    assert q.locator("h3 .lc-lab").inner_text() == "Last 5: needs 5 games"
    assert q.locator(".lc-why").inner_text() == "Too few games to compare: 3 of 10."
    assert q.locator(".lab-c-hit").count() == 3 and q.locator(".lab-c-bracket").count() == 0


def test_no_baseline_and_no_usage_get_a_clear_state(modal_site):
    plain = [(v, None, place) for v, _, place in BARS]
    why = {**WHY, "usg": [None, None], "shooting": None}
    _, q = open_value(modal_site, bars=plain, normal=None, heat=None, past=None, usual=None, why=why)
    assert q.locator("h3 .lc-lab").inner_text() == "Last 5: playing like #15 · season #26"
    assert q.locator(".lc-why").inner_text() == "Why: minutes 20 → 29 · usage – · shooting – · other stats down"
    assert "No shooting baseline:" in q.locator(".lab-c-state").last.inner_text()
    assert q.locator("rect.lab-c-hot, .lab-c-lost").count() == 0
    assert not [t for t in svg_texts(q) if t.startswith("usual")]


def test_no_shots_in_the_past_season_get_a_clear_state(modal_site):
    _, q = open_value(modal_site, past=False)
    assert (
        "No 2025-26 shots: his normal shooting starts at the league rate."
        in q.locator(".lab-c-state").last.inner_text()
    )


def test_early_in_the_season_the_chart_has_no_tier_lines_and_says_so(modal_site):
    early = {**VALUE_META, "tiers": [], "pool_games": None, "pool": 0}
    bars = [(v, x, None) for v, x, _ in BARS[:6]]
    none = {"last": None, "normal": None, "season": None, "why": None}
    _, q = open_value(modal_site, meta=early, bars=bars, n=6, **none)
    assert q.locator("h3 .lc-lab").inner_text() == "Last 5: average +5.22"
    assert q.locator(".lc-why").inner_text() == "Too early in the season for ranks."
    state = q.locator(".lab-c-state").last.inner_text()
    assert "Too early for tier lines: they need 150 players with 5 games." in state
    assert "replacement" in svg_texts(q) and not [t for t in svg_texts(q) if t.startswith("Top")]


def test_the_value_quadrant_fits_in_the_modal_and_the_page_at_1440_by_900(modal_site):
    pg, _ = open_value(modal_site)
    assert pg.evaluate("document.documentElement.scrollHeight") <= 900
    pg.goto(modal_site.url + "players/#player=ace-bailey")
    pg.locator("#lab-pm-name").wait_for()
    fit = pg.evaluate(
        "(() => { const d = document.getElementById('lab-pmodal'); return [d.scrollHeight, d.clientHeight]; })()"
    )
    assert fit[0] <= fit[1], fit
    pg.locator("#lab-pm-q-value .lab-c-hit").first.hover()
    pg.locator("#lab-tt").wait_for(state="visible")
    pg.keyboard.press("Escape")  # the first Escape hides the card, and the modal stays open
    pg.locator("#lab-tt").wait_for(state="hidden")
    assert pg.evaluate("document.getElementById('lab-pmodal').open")
    assert pg.locator("#lab-pm-q-value .lab-c-cross").get_attribute("visibility") == "hidden"


def test_a_phone_gets_its_own_drawing_with_text_at_full_size(modal_site):
    pg, q = open_value(modal_site)
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.wait_for_function("document.querySelector('#pc-q-value svg').viewBox.baseVal.width < 500")
    svg = q.locator("svg")
    width = svg.evaluate("n => n.viewBox.baseVal.width")
    assert svg.bounding_box()["width"] == pytest.approx(width, abs=1)  # 1 SVG unit is 1px
    assert "repl." in svg_texts(q) and "last 5: avg #15 (dashed)" in svg_texts(q)
    assert q.locator("h3 .lc-lab").count() == 1
    assert pg.evaluate("document.documentElement.scrollWidth") <= 390
    assert chart.label_overlaps(svg.evaluate("n => n.outerHTML")) == []


def test_a_player_with_no_block_gets_the_empty_boxes(modal_site):
    found = records()
    found[0]["value"] = {"n": 0, "empty": value.NO_GAMES}
    found[0]["luck"] = None
    pg = modal_site.open("players", page.render(CFG, {"rostered": 1, "free_agents": 2}), records=found)
    pg.locator("#pc-name").wait_for()
    assert pg.locator("#pc-q-value .lab-c-empty").inner_text() == value.NO_GAMES
    assert pg.locator("#pc-q-cats .lc-verdict").inner_text().split("\n") == [
        "No luck yet",
        "No tracking stats for this player.",
    ]


def test_the_player_file_keeps_the_season_replacement_for_the_trade_run(monkeypatch, tmp_path):
    """#223: the meta has season_replacement. read_season_replacement() gives it only for a file of the same day."""
    monkeypatch.setattr(common, "OUT", tmp_path)
    assert page.read_season_replacement(date(2026, 11, 1)) is None  # no player file
    content = page.player_file([], date(2026, 11, 1), None, replacement=0.5, season_replacement=0.5)
    (tmp_path / "players").mkdir()
    (tmp_path / "players" / "players.json").write_text(json.dumps(content), encoding="utf-8")
    assert page.read_season_replacement(date(2026, 11, 1)) == 0.5
    assert page.read_season_replacement(date(2026, 11, 2)) is None
    (tmp_path / "players" / "players.json").write_text("{", encoding="utf-8")
    assert page.read_season_replacement(date(2026, 11, 1)) is None
