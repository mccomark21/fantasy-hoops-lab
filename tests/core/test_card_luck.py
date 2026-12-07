import pytest

from fantasyhoops.core import card_luck, chart, profile
from fantasyhoops.players import page

CFG = {"league": {"teams": 14}}
CHANCES = {"PTS": 80, "STL": 20, "BLK": 25, "AST": 40, "REB": 40, "3PM": 20}
META = {"zones": [1, 2, 2.5], "players": 366, "min_games": 5, "min_chances": CHANCES}


def row(cat, z, pct, act=2.0, exp=2.5):
    return {"cat": cat, "act": act, "exp": exp, "ch": 6.9, "n": 12, "z": z, "pct": pct}


ROWS = [
    row("PTS", -2.48, 1, 19.61, 23.2),
    row("REB", -0.73, 28),
    row("AST", -9.0, 2),  # beyond the scale
    row("3PM", 2.2, 98),
    row("BLK", 1.4, 91),
    row("STL", None, None),
]
UNLUCKY = {"gp": 18, "z": -3.11, "verdict": "Underperforming", "pct": 1, "rank": 365, "rows": ROWS}


def open_card(site, luck, meta=META):
    """The Players page with the Luck quadrant of a player. The player file of modal_site has no Luck meta, so the
    script of the quadrant draws it again with meta."""
    record = {"slug": "ace-bailey", "name": "Ace Bailey", "team": "UTAH", "pos": "SF", "owner": None, "mine": False}
    record |= {"val": 1.0, "games": 18, "signals": []}
    pg = site.open("players", page.render(CFG, {"rostered": 1, "free_agents": 0}), records=[record])
    pg.locator("#pc-name").wait_for()
    pg.evaluate(
        "([p, meta]) => LabCard.fill.luck(document.querySelector('#pc-q-luck .lc-body'), p, { meta: { luck: meta } })",
        [{**record, "luck": luck}, meta],
    )
    return pg


def test_the_luck_fill_is_one_entry_of_fills_and_the_modal_adds_it_once():
    assert card_luck in profile.FILLS
    html = profile.modal()
    assert html.count(card_luck.script()) == 1 and html.count(card_luck.STYLE) == 1
    assert card_luck.METHODS in profile.card_script()


def test_the_chart_shows_the_verdict_the_percentile_and_the_rank(modal_site):
    pg = open_card(modal_site, UNLUCKY)
    q = pg.locator("#pc-q-luck")
    assert q.locator(".lc-verdict b").inner_text() == "Underperforming"
    assert q.locator(".lc-verdict b").get_attribute("class") == "bad"
    text = q.locator(".lc-verdict span").inner_text()
    assert text == "1st percentile · 2nd unluckiest of 366 players from 5 of 6 categories"
    assert "Overall luck −3.11." in q.locator(".lab-c-state").inner_text()
    content = pg.content()
    assert chart.style_problems(content) == [] and chart.label_overlaps(content) == []
    assert pg.evaluate("document.documentElement.scrollHeight") <= 900


@pytest.mark.parametrize(
    "rank, text", [(1, "luckiest of"), (40, "40th luckiest of"), (366, "unluckiest of"), (363, "4th unluckiest of")]
)
def test_the_rank_counts_from_the_nearer_end(modal_site, rank, text):
    pg = open_card(modal_site, {**UNLUCKY, "rank": rank})
    assert f"percentile · {text} 366 players" in pg.locator("#pc-q-luck .lc-verdict span").inner_text()


def test_the_zones_do_not_overlap_and_the_color_starts_at_1_sd(modal_site):
    pg = open_card(modal_site, UNLUCKY)
    zones = pg.eval_on_selector_all(
        "#pc-q-luck svg rect:not(.lab-c-hit)",
        "ns => ns.map(n => [+n.getAttribute('x'), +n.getAttribute('width'), n.getAttribute('class')])",
    )
    zones.sort()
    assert [z[2] for z in zones] == [
        "lab-c-bad lab-c-far",
        "lab-c-bad lab-c-two",
        "lab-c-bad lab-c-one",
        "lab-c-even",
        "lab-c-good lab-c-one",
        "lab-c-good lab-c-two",
        "lab-c-good lab-c-far",
    ]
    for left, right in zip(zones, zones[1:]):
        assert left[0] + left[1] < right[0]
    dots = pg.eval_on_selector_all(
        "#pc-q-luck svg circle", "ns => ns.map(n => [n.getAttribute('class').split(' ')[0], +n.getAttribute('cx')])"
    )
    assert [d[0] for d in dots] == ["lab-c-bad", "lab-c-near", "lab-c-bad", "lab-c-good", "lab-c-good"]
    assert dots[2][1] == card_luck.GEOMETRY["L"]  # a z beyond the scale sits at its end
    assert "12 of 20 chances" in pg.locator("#pc-q-luck svg").text_content()  # STL is not ready


def test_a_row_shows_the_tooltip_card(modal_site):
    pg = open_card(modal_site, UNLUCKY)
    pg.locator("#pc-q-luck .lab-c-hit").first.hover()
    tip = pg.locator("#lab-tt-page")
    tip.wait_for(state="visible")
    assert tip.locator(".lab-tt-ctx").inner_text() == "PTS · 18 games"
    assert tip.locator(".lab-tt-num").inner_text() == "−2.48"
    assert tip.locator(".lab-tt-lab").inner_text() == "luck z · 1st percentile"
    assert tip.locator("dt").all_inner_texts() == ["Actual", "Expected", "Shots (FGA + FTA)"]
    assert tip.locator("dd").all_inner_texts()[:2] == ["19.61 a game", "23.20 a game"]


def test_a_player_with_no_luck_gets_the_empty_box(modal_site):
    few = {**UNLUCKY, "gp": 2, "z": None, "verdict": None, "pct": None, "rank": None}
    for luck, meta, text in (
        (few, META, "Too few games for luck: 2 of 5."),
        ({**few, "gp": 9}, META, "Too few chances for luck in each category."),
        (None, None, "No NBA.com stats for this player: no luck."),
    ):
        pg = open_card(modal_site, luck, meta)
        assert pg.locator("#pc-q-luck .lab-c-empty").inner_text() == text
