import pytest

from fantasyhoops.core import card_cats, chart, profile, tokens
from fantasyhoops.players import page

CFG = {"league": {"teams": 14}}
META = {"rostered": 1, "free_agents": 1}
G = card_cats.GEOMETRY
Q = "#pc-q-cats"
CHANCES = {"PTS": 80, "STL": 20, "BLK": 25, "AST": 40, "REB": 40, "3PM": 20}
LUCK_META = {"zones": [1, 2, 2.5], "players": 366, "min_games": 5, "min_chances": CHANCES}
KEY = (
    "Dot: his average ± SD. Box: the middle half of his games. Line in the box: the median. Gray tick: the expected "
    "value. Red or blue bar: the part from luck. Gray bar: within 1 SD.\n"
    "Right: luck in SD from expected, on one scale for all categories. A real change of skill also moves luck."
)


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


def luck_row(cat, z, pct, act, exp):
    """A category row of players/luck.py card_record()."""
    return {"cat": cat, "act": act, "exp": exp, "ch": 6.9, "n": 12, "z": z, "pct": pct}


# The order is not that of ACE: the script joins the rows by category.
LUCK_ROWS = [
    luck_row("STL", None, None, 0.0, 0.5),
    luck_row("PTS", -2.48, 1, 14.2, 17.75),
    luck_row("REB", -0.73, 28, 8.0, 8.4),
    luck_row("AST", -9.0, 2, 2.4, 5.0),  # beyond the scale
    luck_row("3PM", 2.2, 98, 1.6, 0.9),
    luck_row("BLK", 1.4, 91, 1.5, 1.1),  # the game-log average is 1.6
]
UNLUCKY = {"gp": 5, "z": -3.11, "verdict": "Underperforming", "pct": 1, "rank": 365, "rows": LUCK_ROWS}
NO_LUCK = {"z": None, "verdict": None, "pct": None, "rank": None}


def record(name="Ace Bailey", cats=None, luck=None, signals=()):
    out = {"slug": profile.slug(name), "name": name, "team": "UTAH", "pos": "SF", "owner": None, "mine": False}
    out |= {"val": 1.0, "games": 5, "signals": list(signals), "luck": luck}
    return out if cats is None else out | {"cats": cats}


def open_card(site, *records, hash="", meta=LUCK_META):
    pg = site.open("players", page.render(CFG, META), records=list(records), hash=hash, luck_meta=meta)
    pg.locator("#pc-name").wait_for()
    return pg


def pick(pg, name):
    """Show the card of the player name of the open page."""
    pg.evaluate("hash => { location.hash = hash; }", profile.slug(name))
    pg.wait_for_function("n => document.getElementById('pc-name').textContent === n", arg=name)


def viewbox(pg, root=Q):
    return pg.eval_on_selector(f"{root} svg", "n => n.viewBox.baseVal.width")


def at(pg, v, top):
    """The x of the value v on the stat scale of a wide chart."""
    size = G["wide"]
    return size["L"] + (viewbox(pg) - size["R"] - size["GAP"] - size["L"]) * v / top


def texts(pg, root=Q):
    return pg.locator(f"{root} svg text").all_text_contents()


def state(pg):
    return pg.locator(f"{Q} .lab-c-state").inner_text()


def test_the_modal_adds_each_fill_of_the_fills_list_once():
    assert card_cats in profile.FILLS
    text = profile.modal()
    for fill in profile.FILLS:
        assert text.count(fill.STYLE) == 1 and text.count(fill.script()) == 1


def test_the_tooltip_card_is_one_shared_function_of_the_card_script():
    """#188 review: the fills use LabCard.bindTip() of core/profile.py and keep no tooltip code of their own."""
    assert "out.bindTip = " in profile.CARD_SCRIPT and ".lab-tt .lab-tt-num" in profile.MODAL_STYLE
    assert "C.bindTip(" in card_cats.script()
    for fill in profile.FILLS:
        assert "lab-tt" not in fill.STYLE and "replaceChildren" not in fill.script()


def test_the_modal_of_each_page_has_the_categories_fill():
    text = profile.modal()
    assert "C.fill.cats = " in text and card_cats.STYLE in text
    assert text.index("window.LabCard = ") < text.index("C.fill.cats = ") < text.index('getElementById("lab-pmodal")')


def test_each_row_has_the_percentile_the_box_plot_and_the_average(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY))
    assert pg.locator(f"{Q} h3").text_content() == "Categories and Luck5 games · actual vs expected, per game"
    for cls in ("lab-c-track", "lab-c-box", "lab-c-median", "lab-c-avg", "lab-c-hit", "lab-c-cat", "lab-c-pct"):
        assert pg.locator(f"{Q} svg .{cls}").count() == 6, cls
    labels = texts(pg)
    assert ["×1.00", "×1.00", "×1.00", "×0.70", "×0.65", "×0.50"] == [t for t in labels if t.startswith("×")]
    assert {"PTS", "REB", "AST", "3PM", "BLK", "STL", "14.20 ± 4.9", "35th", "45"} <= set(labels)
    # The REB row: the box from 6 to 9, the outlier game at 14, the average at 8 and the percentile bar at 63.2.
    box = pg.locator(f"{Q} svg .lab-c-box").nth(1)
    assert float(box.get_attribute("x")) == pytest.approx(at(pg, 6, 20), abs=0.01)
    assert float(box.get_attribute("width")) == pytest.approx(at(pg, 9, 20) - at(pg, 6, 20), abs=0.02)
    assert pg.locator(f"{Q} svg .lab-c-game").count() == 1
    assert float(pg.locator(f"{Q} svg .lab-c-game").get_attribute("cx")) == pytest.approx(at(pg, 14, 20), abs=0.01)
    assert float(pg.locator(f"{Q} svg .lab-c-avg").nth(1).get_attribute("cx")) == pytest.approx(at(pg, 8, 20), abs=0.01)
    assert pg.locator(f'{Q} svg rect[x="0"][height="6"].lab-c-normal').nth(1).get_attribute("width") == "39.18"
    content = pg.content()
    assert chart.style_problems(content) == [] and chart.label_overlaps(content) == []


def test_the_bar_goes_from_the_expected_value_to_the_average(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY))
    bars = pg.eval_on_selector_all(
        f'{Q} svg rect[height="8"]', "ns => ns.map(n => [n.getAttribute('class'), +n.getAttribute('x')])"
    )
    assert [b[0] for b in bars] == ["lab-c-cold", "lab-c-normal", "lab-c-cold", "lab-c-hot", "lab-c-hot"]
    assert bars[0][1] == pytest.approx(at(pg, 14.2, 45), abs=0.01)  # cold: from the average up to the expected value
    assert bars[3][1] == pytest.approx(at(pg, 0.9, 8), abs=0.01)  # hot: from the expected value up to the average
    ticks = pg.locator(f"{Q} svg .lab-c-expected")
    assert ticks.count() == 5 and float(ticks.first.get_attribute("x1")) == pytest.approx(at(pg, 17.75, 45), abs=0.01)
    assert {"expected 17.75", "−3.55 cold", "−0.40", "+0.70 hot"} <= set(texts(pg))


def test_a_category_that_is_not_ready_says_what_it_needs(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY))
    assert texts(pg)[-2:] == ["no luck yet", "12 of 20 chances"]  # STL
    assert "0.00 ± 0.0" in texts(pg)  # the game-log average


def test_the_average_of_a_ready_category_is_from_the_tracking_stats_and_a_note_gives_the_log_average(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY))
    assert "1.50 ± 1.1" in texts(pg) and "+0.40 hot" in texts(pg)
    note = "The average is from the tracking stats. The game log, the source of the box, has a different average: BLK 1.60."
    assert state(pg) == f"{KEY}\n{note}"


def test_each_number_has_the_games_of_its_source_when_the_counts_differ(modal_site):
    same = [{**r, "act": 1.6} if r["cat"] == "BLK" else r for r in LUCK_ROWS]
    found = [record(cats=ACE, luck={**UNLUCKY, "gp": 7}), record("Bo Two", ACE, {**UNLUCKY, "gp": 7, "rows": same})]
    pg = open_card(modal_site, *found)
    assert pg.locator(f"{Q} h3 .lc-lab").inner_text() == "5 logged games, 7 tracked · actual vs expected, per game"
    note = "Average: tracking stats, 7 games. Box: game log, 5 games. Game-log average: BLK 1.60."
    assert state(pg) == f"{KEY}\n{note}"
    hits = pg.locator(f"{Q} .lab-c-hit")
    assert hits.nth(1).get_attribute("aria-label") == (
        "REB · punt weight 1.00. 8.00 a game · 7 tracked games. Percentile 63rd. Expected 8.40 (−0.40). "
        "Luck z · percentile −0.73 · 28th. Rebound chances 6.9 a game. Logged games 5. SD ± 3.1. Middle half 6.0 to 9.0. "
        "Low to high 5 to 14. Projection 4.0 (25th pct)"
    )
    assert hits.last.get_attribute("aria-label").startswith(
        "STL · 5 logged games · punt weight 0.50. 0.00 ± 0.0 a game. Percentile 5th. Luck not ready. Reason 12 of 20 chances. "
        "Tracked games 7. Deflections 6.9 a game."
    )
    pick(pg, "Bo Two")  # the same averages
    assert state(pg) == f"{KEY}\nAverage: tracking stats, 7 games. Box: game log, 5 games."


def test_a_new_width_keeps_the_focused_row_and_its_tooltip_card(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY))
    pg.locator(f"{Q} .lab-c-hit").nth(2).focus()
    tip, width = pg.locator("#lab-tt-page"), viewbox(pg)
    for size in (1300, 1200):
        pg.set_viewport_size({"width": size, "height": 900})
        pg.wait_for_function("([q, w]) => document.querySelector(q + ' svg').viewBox.baseVal.width < w", arg=[Q, width])
        width = viewbox(pg)
        assert pg.evaluate("document.activeElement.getAttribute('aria-label')").startswith("AST")
        assert tip.is_visible() == (size == 1300)
        pg.keyboard.press("Escape")  # a closed card stays closed


def test_the_verdict_line_shows_the_percentile_and_the_rank(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY))
    verdict = pg.locator(f"{Q} .lc-verdict")
    assert verdict.locator("b").inner_text() == "Underperforming"
    assert verdict.locator("b").get_attribute("class") == "cold"
    text = verdict.locator("span").inner_text()
    assert text == "1st percentile luck · 2nd unluckiest of 366 players from 5 of 6 categories"


@pytest.mark.parametrize(
    "rank, text", [(1, "luckiest of"), (40, "40th luckiest of"), (366, "unluckiest of"), (363, "4th unluckiest of")]
)
def test_the_rank_counts_from_the_nearer_end(modal_site, rank, text):
    pg = open_card(modal_site, record(cats=ACE, luck={**UNLUCKY, "rank": rank}))
    assert f"percentile luck · {text} 366 players" in pg.locator(f"{Q} .lc-verdict span").inner_text()


def test_the_zones_do_not_overlap_and_the_color_starts_at_1_sd(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY))
    zones = pg.eval_on_selector_all(
        f'{Q} svg rect[height="18"]',
        "ns => ns.slice(0, 7).map(n => [+n.getAttribute('x'), +n.getAttribute('width'), n.getAttribute('class')])",
    )
    zones.sort()
    assert [z[2] for z in zones] == [
        "lab-c-cold lab-c-far",
        "lab-c-cold lab-c-two",
        "lab-c-cold lab-c-one",
        "lab-c-even",
        "lab-c-hot lab-c-one",
        "lab-c-hot lab-c-two",
        "lab-c-hot lab-c-far",
    ]
    for left, right in zip(zones, zones[1:]):
        assert left[0] + left[1] < right[0]
    dots = pg.eval_on_selector_all(
        f"{Q} svg circle.lab-c-ring",
        "ns => ns.map(n => [n.getAttribute('class').split(' ')[0], +n.getAttribute('cx')])",
    )
    assert [d[0] for d in dots] == ["lab-c-cold", "lab-c-near", "lab-c-cold", "lab-c-hot", "lab-c-hot"]
    assert dots[2][1] == viewbox(pg) - G["wide"]["R"] + 14  # a z beyond the scale sits at its end


def rgb(color):
    """The computed CSS text of a color "#rrggbb"."""
    return f"rgb({', '.join(str(int(color[i : i + 2], 16)) for i in (1, 3, 5))})"


@pytest.mark.parametrize("theme, colors", [("light", tokens.LIGHT), ("dark", tokens.DARK)])
def test_hot_is_red_and_cold_is_blue_in_both_themes(modal_site, theme, colors):
    hot, cold = rgb(colors["lab-hot"]), rgb(colors["lab-cold"])
    read = "(ns, name) => [...new Set(ns.map(n => getComputedStyle(n)[name]))]"
    lucky = record("Bo Two", ACE, {**UNLUCKY, "z": 3.11, "verdict": "Overperforming"})
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY), lucky)
    pg.evaluate("t => { document.documentElement.dataset.theme = t; }", theme)
    for name, verdict in (("Ace Bailey", cold), ("Bo Two", hot)):
        pick(pg, name)
        expected = {".lc-verdict b": ("color", verdict), "circle.lab-c-avg": ("fill", rgb(colors["lab-ink"]))}
        for side, color in (("hot", hot), ("cold", cold)):
            for mark in (f"rect.lab-c-{side}", f"circle.lab-c-{side}", f"text.lab-c-{side}-text"):
                expected[mark] = ("fill", color)
            expected[f"line.lab-c-{side}-line"] = ("stroke", color)
            expected[f".lab-c-state b.{side}"] = ("color", color)
        for mark, (name, color) in expected.items():
            assert pg.eval_on_selector_all(f"{Q} {mark}", read, name) == [color], mark


@pytest.mark.parametrize("colors", [tokens.LIGHT, tokens.DARK])
def test_the_hot_and_cold_text_has_4_5_to_1(colors):
    assert all(tokens.contrast(colors[name], colors["lab-stock"]) >= 4.5 for name in ("lab-hot", "lab-cold"))


def test_the_state_line_names_the_category_that_swings_most_and_the_steadiest(modal_site):
    note = {"most": ["PTS", 1.52], "least": ["AST", 0.6]}
    pg = open_card(modal_site, record(cats={**ACE, "swing_note": note}))
    assert state(pg) == f"{KEY}\nSD vs usual for his average: PTS swings more (1.5×), AST is steadier (0.6×)."


def test_under_5_games_each_game_is_a_dot_with_no_box(modal_site):
    rows = [{**r, "box": None, "sd": None, "dots": [1, 3]} for r in ACE["rows"]]
    luck = {**UNLUCKY, **NO_LUCK, "gp": 2, "rows": [{**r, "z": None, "pct": None} for r in LUCK_ROWS]}
    pg = open_card(modal_site, record(cats={**ACE, "games": 2, "rows": rows}, luck=luck))
    assert state(pg) == f"{KEY}\nToo few games for a box: 2 of 5. Each small dot is a game."
    assert pg.locator(f"{Q} .lab-c-box").count() == 0 and pg.locator(f"{Q} .lab-c-game").count() == 12
    assert texts(pg).count("no luck yet") == texts(pg).count("2 of 5 games") == 6


def test_a_player_with_no_luck_gets_the_reason_and_keeps_the_box_plots(modal_site):
    few = {**UNLUCKY, **NO_LUCK, "rows": [{**r, "z": None, "pct": None} for r in LUCK_ROWS]}
    cases = [
        ("Ace Bailey", {**few, "gp": 2}, "Too few games for luck: 2 of 5."),
        ("Bo Two", {**few, "gp": 9}, "Too few chances for luck in each category."),
        ("Cy Three", None, "No tracking stats for this player."),
    ]
    pg = open_card(modal_site, *(record(name, ACE, luck) for name, luck, _ in cases))
    for name, _, why in cases:
        pick(pg, name)
        assert pg.locator(f"{Q} .lc-verdict b").inner_text() == "No luck yet"
        assert pg.locator(f"{Q} .lc-verdict span").inner_text() == why
        assert pg.locator(f"{Q} .lab-c-box").count() == 6 and pg.locator(f"{Q} .lab-c-ring").count() == 0
    assert texts(pg).count("no tracking stats") == 6


def test_a_file_with_no_luck_meta_shows_the_box_plots(modal_site):
    """With no data/nba_stats.csv, no player has luck and the file has no luck meta."""
    pg = open_card(modal_site, record(cats=ACE), meta=None)
    assert pg.locator(f"{Q} .lc-verdict span").inner_text() == "No tracking stats for this player."
    assert pg.locator(f"{Q} .lab-c-box").count() == 6


def test_a_player_with_no_game_has_no_marks(modal_site):
    none = {"box": None, "avg": None, "sd": None, "dots": [], "low": None, "high": None}
    rows = [{**r, "now": r["proj"], **none} for r in ACE["rows"]]
    pg = open_card(modal_site, record(cats={**ACE, "n": 0, "games": 0, "rows": rows, "gap": None}))
    assert state(pg) == f"{KEY}\nNo games yet: the percentile ranks his projection."
    assert pg.locator(f"{Q} svg circle").count() == 0 and pg.locator(f"{Q} .lab-c-hit").count() == 6
    assert chart.label_overlaps(pg.content()) == []


def test_a_player_with_no_projection_shows_the_verdict_and_the_no_data_box(modal_site):
    found = [record(), record("Bo Two", luck=UNLUCKY)]
    pg = open_card(modal_site, *found)
    box = pg.locator(f"{Q} .lab-c-empty")
    assert box.inner_text() == card_cats.NO_DATA == "No projection: no category ranks."
    assert pg.locator(f"{Q} svg").count() == 0 and pg.locator(f"{Q} h3").text_content() == "Categories and Luck"
    # With luck and no cats, the box says where his luck in each category is.
    pick(pg, "Bo Two")
    assert pg.locator(f"{Q} .lc-verdict b").inner_text() == "Underperforming"
    assert box.inner_text() == f"{card_cats.NO_DATA} The Luck page has his luck in each category."
    assert box.locator("a").get_attribute("href") == "../luck/"


def test_a_row_shows_the_tooltip_card_on_hover_and_on_focus(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY))
    hit = pg.locator(f"{Q} .lab-c-hit").nth(1)
    hit.hover()
    tip = pg.locator("#lab-tt-page")
    tip.wait_for(state="visible")
    assert tip.locator(".lab-tt-ctx").inner_text() == "REB · 5 games · punt weight 1.00"
    assert tip.locator(".lab-tt-num").inner_text() == "8.00"
    assert tip.locator(".lab-tt-lab").inner_text() == "± 3.1 a game"
    assert tip.locator("dt").all_inner_texts() == [
        "Expected",
        "Luck z · percentile",
        "Rebound chances",
        "Middle half",
        "Low to high",
        "Projection",
    ]
    assert tip.locator("dd").all_inner_texts() == [
        "8.40 (−0.40)",
        "−0.73 · 28th",
        "6.9 a game",
        "6.0 to 9.0",
        "5 to 14",
        "4.0 (25th pct)",
    ]
    # The card sits beside the marks of the row, not over them.
    card, mark = tip.bounding_box(), pg.locator(f"{Q} .lab-c-avg").nth(1).bounding_box()
    assert card["x"] >= mark["x"] + mark["width"] or card["x"] + card["width"] <= mark["x"]
    assert hit.get_attribute("aria-describedby") == "lab-tt-page"
    aria = hit.get_attribute("aria-label")
    assert aria.startswith(
        "REB · 5 games · punt weight 1.00. 8.00 ± 3.1 a game. Percentile 63rd. Expected 8.40 (−0.40)."
    )
    pg.mouse.move(5, 5)
    tip.wait_for(state="hidden")
    pg.locator(f"{Q} .lab-c-hit").last.focus()  # STL is not ready
    tip.wait_for(state="visible")
    assert tip.locator("dt").all_inner_texts()[:3] == ["Luck", "Reason", "Deflections"]
    assert tip.locator("dd").all_inner_texts()[:2] == ["not ready", "12 of 20 chances"]
    assert tip.locator("dl").evaluate("n => n.scrollWidth <= n.clientWidth")
    aria = pg.locator(f"{Q} .lab-c-hit").last.get_attribute("aria-label")
    assert "Luck not ready. Reason 12 of 20 chances." in aria and "Expected" not in aria
    pg.keyboard.press("Escape")
    tip.wait_for(state="hidden")


def test_in_the_modal_the_first_escape_hides_the_card_and_the_next_closes_the_modal(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY), hash="#player=ace-bailey")
    pg.locator("#lab-pm-q-cats .lab-c-hit").nth(4).focus()
    tip = pg.locator("#lab-tt")
    tip.wait_for(state="visible")
    assert tip.locator(".lab-tt-ctx").inner_text() == "BLK · 5 games · punt weight 0.65"
    pg.keyboard.press("Escape")
    tip.wait_for(state="hidden")
    assert pg.evaluate("document.getElementById('lab-pmodal').open")
    pg.keyboard.press("Escape")
    pg.wait_for_function("!document.getElementById('lab-pmodal').open")


def test_the_projection_gap_chip_goes_to_the_quadrant(modal_site):
    gap = {"kind": "Projection gap", "quadrant": "cats", "up": True, "text": "REB above projection"}
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY, signals=[gap]))
    pg.locator("#pp-card .lc-sigs a").click()
    assert pg.evaluate("document.activeElement.id") == "pc-h-cats"


@pytest.mark.parametrize("hash, root", [("", Q), ("#player=ace-bailey", "#lab-pm-q-cats")])
def test_the_chart_draws_at_its_real_width_and_again_on_resize(modal_site, hash, root):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY), hash=hash)
    pg.locator(f"{root} svg").wait_for()
    for width, slim in ((1440, False), (900, True), (390, True), (320, True)):
        pg.set_viewport_size({"width": width, "height": 900})
        pg.wait_for_function(
            "r => { const b = document.querySelector(r + ' .lc-body');"
            " return b.querySelector('svg').viewBox.baseVal.width === b.clientWidth; }",
            arg=root,
        )
        assert pg.locator(f"{root} svg").bounding_box()["width"] == pytest.approx(viewbox(pg, root), abs=1)
        assert ("exp. 17.75" in texts(pg, root)) == slim
        sizes = "ns => Math.min(...ns.map(n => parseFloat(getComputedStyle(n).fontSize)))"
        assert pg.eval_on_selector_all(f"{root} svg text, {root} p", sizes) >= 11
        assert chart.label_overlaps(pg.locator(f"{root} svg").evaluate("n => n.outerHTML")) == []
        assert pg.evaluate("document.documentElement.scrollWidth") <= width
    assert pg.locator(f"{root} h3 .lc-lab").count() == 1


def test_with_the_chart_the_card_fits_at_1440_by_900(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY), hash="#player=ace-bailey")
    pg.locator("#lab-pm-q-cats svg").wait_for()
    assert pg.evaluate("document.documentElement.scrollHeight") <= 900
    fit = pg.eval_on_selector("#lab-pmodal", "d => [d.scrollHeight, d.clientHeight]")
    assert fit[0] <= fit[1], fit


def test_the_methods_note_has_the_categories_line_and_the_luck_line(modal_site):
    assert card_cats.METHODS in profile.card_script()
    pg = open_card(modal_site, record(cats=ACE), record("Fa Five"), hash="#fa-five")
    pg.locator("#pp-card .lc-info summary").click()
    items = pg.locator("#pp-card .lc-pop li").all_inner_texts()
    cats, luck = items[-3:-1]
    assert cats.startswith("Categories.") and "top 140 players" in cats  # Fa Five has no cats: a player of the file
    assert "k in games: PTS 4, REB 4, AST 4, 3PM 10, BLK 10, STL 15." in cats
    assert luck.startswith("Luck.") and "A category needs 5 games and these chances: PTS 80, STL 20," in luck
    assert items[-1].startswith("Signals.") and "overall luck of" not in luck


def test_the_methods_note_gives_the_overall_luck(modal_site):
    pg = open_card(modal_site, record(cats=ACE, luck=UNLUCKY))
    assert "The overall luck of Ace Bailey: −3.11." in pg.locator("#pp-card .lc-pop").text_content()
