import re

import pytest

from fantasyhoops.core import card_cats, chart, profile
from fantasyhoops.players import page

CFG = {"league": {"teams": 14}}
META = {"rostered": 1, "free_agents": 1}
G = card_cats.GEOMETRY


def row(cat, w, k, proj, now, line, top, box, avg, sd, dots=()):
    """A row of players/categories.py with the fields of players/spread.py."""
    out = {"cat": cat, "w": w, "k": k, "proj": proj, "now": now, "line": line, "top": top, "box": box}
    return out | {"avg": avg, "sd": sd, "dots": list(dots), "low": box[0], "high": max([box[4], *dots]), "swing": None}


ACE = {
    "n": 5,
    "pool": 140,
    "games": 5,
    "swing_note": {"most": None, "least": None},
    "rows": [
        row("PTS", 1.0, 4, 33.2, 35.4, 15.56, 45, [8, 11, 14, 17, 21], 14.2, 4.9),
        row("REB", 1.0, 4, 25.4, 63.2, 4.01, 20, [5, 6, 7, 9, 9], 8.0, 3.1, dots=[14]),
        row("AST", 1.0, 4, 11.1, 19.6, 2.1, 16, [1, 2, 2, 3, 4], 2.4, 1.1),
        row("3PM", 0.7, 10, 57.5, 58.9, 2.03, 8, [0, 1, 2, 2, 3], 1.6, 1.1),
        row("BLK", 0.65, 10, 67.5, 81.8, 0.81, 6, [0, 1, 1, 2, 3], 1.6, 1.1),
        row("STL", 0.5, 15, 22.5, 4.6, 0.84, 6, [0, 0, 0, 0, 0], 0.0, 0.0),
    ],
    "gap": {"cat": "REB", "now": 63, "proj": 25},
}


def record(name, cats=None, signals=()):
    out = {
        "slug": profile.slug(name),
        "name": name,
        "team": "UTAH",
        "pos": "SF",
        "owner": None,
        "mine": False,
        "val": 1.0,
        "games": 5,
        "signals": list(signals),
    }
    if cats is not None:
        out["cats"] = cats
    return out


def open_card(site, records, hash=""):
    pg = site.open("players", page.render(CFG, META), records=records, hash=hash)
    pg.locator("#pc-name").wait_for()
    return pg


def x(v, top):
    return G["L"] + (G["W"] - G["L"] - G["R"]) * v / top


def texts(pg, root="#pc-q-cats"):
    return pg.eval_on_selector_all(
        f"{root} svg text",
        "ns => ns.map(n => [n.textContent, +n.getAttribute('x'), +n.getAttribute('y'),"
        " n.getAttribute('text-anchor') || 'start', n.getAttribute('class')])",
    )


def test_the_modal_adds_each_fill_of_the_fills_list_once():
    assert card_cats in profile.FILLS
    text = profile.modal()
    for fill in profile.FILLS:
        assert text.count(fill.STYLE) == 1 and text.count(fill.script()) == 1


def test_the_tooltip_card_is_one_shared_function_of_the_card_script():
    """#188 review: the fills use LabCard.bindTip() of core/profile.py and keep no tooltip code of their own."""
    assert "out.bindTip = " in profile.CARD_SCRIPT and ".lab-tt .lab-tt-num" in profile.MODAL_STYLE
    assert "LabCard.bindTip(" in card_cats.script()
    for fill in profile.FILLS:
        assert "lab-tt" not in fill.STYLE and "replaceChildren" not in fill.script()


def test_the_modal_of_each_page_has_the_categories_fill():
    text = profile.modal()
    assert "LabCard.fill.cats = " in text and card_cats.STYLE in text
    assert (
        text.index("window.LabCard = ")
        < text.index("LabCard.fill.cats = ")
        < text.index('getElementById("lab-pmodal")')
    )


def test_the_chart_has_6_box_plots_and_passes_the_style_and_overlap_checks(modal_site):
    pg = open_card(modal_site, [record("Ace Bailey", ACE)])
    q = "#pc-q-cats"
    pg.locator(f"{q} svg").wait_for()
    assert "spread of 5 games" in pg.locator(f"{q} h3").inner_text()
    for cls in ("lab-c-track", "lab-c-box", "lab-c-median", "lab-c-hero-dot", "lab-c-hit"):
        assert pg.locator(f"{q} svg .{cls}").count() == 6, cls
    labels = [t[0] for t in texts(pg)]
    assert labels[:3] == ["avg", "± SD", "pct"]
    assert ["×1.00", "×1.00", "×1.00", "×0.70", "×0.65", "×0.50"] == [t for t in labels if t.startswith("×")]
    assert {"PTS", "REB", "AST", "3PM", "BLK", "STL", "14.2", "4.9", "35th", "45"} <= set(labels)
    # The REB row: the box from 6 to 9, the outlier game at 14 and the average at 8.
    box = pg.locator(f"{q} svg .lab-c-box").nth(1)
    assert float(box.get_attribute("x")) == pytest.approx(x(6, 20), abs=0.01)
    assert float(box.get_attribute("width")) == pytest.approx(x(9, 20) - x(6, 20), abs=0.02)
    assert pg.locator(f"{q} svg .lab-c-game").count() == 1
    assert float(pg.locator(f"{q} svg .lab-c-game").get_attribute("cx")) == pytest.approx(x(14, 20), abs=0.01)
    dot = pg.locator(f"{q} svg .lab-c-hero-dot").nth(1)
    assert float(dot.get_attribute("cx")) == pytest.approx(x(8, 20), abs=0.01)
    assert pg.locator(f"{q} .lab-c-state").inner_text() == (
        "Box: the middle half of his games. Line: the median. Blue dot: the average."
    )
    content = pg.content()
    assert chart.style_problems(content) == [] and chart.label_overlaps(content) == []
    assert not re.search(r"legend", pg.locator(q).inner_html())


def test_the_state_line_names_the_category_that_swings_most_and_the_steadiest(modal_site):
    note = {"most": ["PTS", 1.52], "least": ["AST", 0.6]}
    pg = open_card(modal_site, [record("Ace Bailey", {**ACE, "swing_note": note})])
    state = pg.locator("#pc-q-cats .lab-c-state").inner_text()
    assert state.endswith("SD vs usual for his average: PTS swings more (1.5×), AST is steadier (0.6×).")


def test_under_5_games_each_game_is_a_dot_with_no_box(modal_site):
    rows = [{**r, "box": None, "sd": None, "dots": [1, 3]} for r in ACE["rows"]]
    pg = open_card(modal_site, [record("Ace Bailey", {**ACE, "games": 2, "rows": rows})])
    state = pg.locator("#pc-q-cats .lab-c-state").inner_text()
    assert state == "Too few games for a box: 2 of 5. Each small dot is a game."
    assert pg.locator("#pc-q-cats .lab-c-box").count() == 0 and pg.locator("#pc-q-cats .lab-c-game").count() == 12


def test_a_player_with_no_projection_shows_the_no_data_box(modal_site):
    pg = open_card(modal_site, [record("Ace Bailey", ACE), record("Fa Five")], hash="#fa-five")
    box = pg.locator("#pc-q-cats .lc-body .lab-c-empty")
    assert box.inner_text() == card_cats.NO_DATA == "No projection: no category ranks."
    assert pg.locator("#pc-q-cats svg").count() == 0
    assert "spread of" not in pg.locator("#pc-q-cats h3").inner_text()


def test_a_player_with_no_game_has_no_marks(modal_site):
    none = {"box": None, "avg": None, "sd": None, "dots": [], "low": None, "high": None}
    rows = [{**r, "now": r["proj"], **none} for r in ACE["rows"]]
    pg = open_card(modal_site, [record("Ace Bailey", {**ACE, "n": 0, "games": 0, "rows": rows, "gap": None})])
    assert pg.locator("#pc-q-cats .lab-c-state").inner_text() == "No games yet: pct ranks the projection."
    assert pg.locator("#pc-q-cats svg circle").count() == 0 and "–" in [t[0] for t in texts(pg)]
    assert chart.label_overlaps(pg.content()) == []


def test_a_row_shows_the_tooltip_card_on_hover_and_on_focus(modal_site):
    pg = open_card(modal_site, [record("Ace Bailey", ACE)])
    hit = pg.locator("#pc-q-cats .lab-c-hit").nth(1)
    hit.hover()
    tip = pg.locator("#lab-tt-page")
    tip.wait_for(state="visible")
    assert tip.locator(".lab-tt-ctx").inner_text() == "REB · punt weight 1.00"
    assert tip.locator(".lab-tt-num").inner_text() == "8.0"
    assert tip.locator(".lab-tt-lab").inner_text() == "± 3.1 a game"
    assert tip.locator("dt").all_inner_texts() == ["Middle half", "Low to high", "Projection"]
    assert tip.locator("dd").all_inner_texts() == ["6.0 to 9.0", "5 to 14", "4.0 (25th pct)"]
    # The card sits beside the marks of the row, not over them.
    card, mark = tip.bounding_box(), pg.locator("#pc-q-cats .lab-c-hero-dot").nth(1).bounding_box()
    assert card["x"] >= mark["x"] + mark["width"] or card["x"] + card["width"] <= mark["x"]
    assert hit.get_attribute("aria-describedby") == "lab-tt-page"
    aria = hit.get_attribute("aria-label")
    assert aria.startswith("REB · punt weight 1.00. 8.0 ± 3.1 a game. Percentile 63rd. Middle half 6.0 to 9.0.")
    pg.mouse.move(5, 5)
    tip.wait_for(state="hidden")
    pg.locator("#pc-q-cats .lab-c-hit").first.focus()
    tip.wait_for(state="visible")
    assert tip.locator(".lab-tt-ctx").inner_text() == "PTS · punt weight 1.00"
    pg.keyboard.press("Escape")
    tip.wait_for(state="hidden")


def test_in_the_modal_the_first_escape_hides_the_card_and_the_next_closes_the_modal(modal_site):
    pg = open_card(modal_site, [record("Ace Bailey", ACE)], hash="#player=ace-bailey")
    pg.locator("#lab-pm-q-cats svg").wait_for()
    pg.locator("#lab-pm-q-cats .lab-c-hit").nth(4).focus()
    tip = pg.locator("#lab-tt")
    tip.wait_for(state="visible")
    assert tip.locator(".lab-tt-ctx").inner_text() == "BLK · punt weight 0.65"
    pg.keyboard.press("Escape")
    tip.wait_for(state="hidden")
    assert pg.evaluate("document.getElementById('lab-pmodal').open")
    pg.keyboard.press("Escape")
    pg.wait_for_function("!document.getElementById('lab-pmodal').open")


def test_with_the_chart_the_card_fits_at_1440_by_900(modal_site):
    pg = open_card(modal_site, [record("Ace Bailey", ACE)])
    pg.locator("#pc-q-cats svg").wait_for()
    assert pg.evaluate("document.documentElement.scrollHeight") <= 900
    modal_site.page.set_viewport_size({"width": 390, "height": 844})
    assert pg.evaluate("document.documentElement.scrollWidth") <= 390


def test_the_methods_note_has_the_categories_line_from_the_fills_list(modal_site):
    assert card_cats.METHODS in profile.card_script()
    pg = open_card(modal_site, [record("Ace Bailey", ACE), record("Fa Five")], hash="#fa-five")
    pg.locator("#pp-card .lc-info summary").click()
    items = pg.locator("#pp-card .lc-pop li").all_inner_texts()
    cats = [t for t in items if t.startswith("Categories.")]
    assert len(cats) == 1 and "top 140 players" in cats[0]  # Fa Five has no cats: the line uses a player of the file
    assert "k in games: PTS 4, REB 4, AST 4, 3PM 10, BLK 10, STL 15." in cats[0]
    assert items[-1].startswith("Signals.") and items.index(cats[0]) == len(items) - 2
