import pytest

from fantasyhoops.core import card_value, chart, profile
from fantasyhoops.players import page
from tests.core.test_card_cats import ACE, LUCK_META, UNLUCKY, record
from tests.core.test_profile_role import SEASON, trend_of
from tests.players.test_page import CFG, VALUE_META, value_record


def test_the_value_fill_is_one_entry_of_fills_and_the_modal_adds_it_once():
    assert card_value in profile.FILLS
    html = profile.modal()
    assert html.count(card_value.script()) == 1 and html.count(card_value.STYLE) == 1
    assert html.index("window.LabCard = ") < html.index(card_value.script())  # LabCard exists before the fills
    assert card_value.METHODS in profile.card_script()


def test_the_script_fills_only_the_value_slot_with_the_shared_tooltip():
    s = card_value.script()
    assert "C.fill.value = " in s
    assert s.count("C.fill.") == 1
    assert s.count("C.bindTip(") == 1 and "lab-tt-" not in s  # the card text comes from profile.bindTip()


def test_the_methods_give_a_value_line():
    assert "<li><b>Value.</b>" in card_value.METHODS


def test_the_style_has_no_inline_chart_sizes_no_tooltip_text_and_no_external_url():
    assert "stroke-width" not in card_value.STYLE and "http" not in card_value.script() + card_value.STYLE
    assert ".lab-tt" not in card_value.STYLE
    assert chart.RAW_COLOR.search(card_value.STYLE) is None


# The text of the open tooltip card that is outside the card, as [text, pixels].
OUTSIDE = """tip => {
  const card = tip.getBoundingClientRect(), walk = document.createTreeWalker(tip, NodeFilter.SHOW_TEXT), out = [];
  while (walk.nextNode()) {
    const node = walk.currentNode, range = document.createRange();
    if (node.parentElement.closest(".lab-tt-ctx")) continue;  // one line, cut with an ellipsis
    range.selectNodeContents(node);
    for (const b of range.getClientRects()) {
      const px = Math.max(b.right - card.right, card.left - b.left, b.bottom - card.bottom, card.top - b.top);
      if (px > 0.5) out.push([node.textContent, px]);
    }
  }
  return out;
}"""


@pytest.mark.parametrize("width", [1440, 390])
def test_the_text_of_each_tooltip_stays_in_the_card(modal_site, width):
    """#324: the long rows of the baselines left the card, and the Value tooltip said "undefined"."""
    found_trend, lanes = trend_of(SEASON, {3: "up", 9: "down"}), SEASON
    value = value_record()
    for slot, g in zip(found_trend["slots"], value["games"]):
        g["d"] = slot["d"]
    slots = found_trend["slots"]
    slots[4]["uf"], slots[5]["uf"] = "up", "down"
    slots[6]["min"] = 12  # under usage_min
    one = record("Ace Bailey", cats=ACE, luck=UNLUCKY) | {"trend": found_trend, "role": lanes, "value": value}
    text = page.render(CFG, {"rostered": 0, "free_agents": 1})
    pg = modal_site.open("players", text, records=[one], value_meta=VALUE_META, luck_meta=LUCK_META)
    pg.set_viewport_size({"width": width, "height": 900})
    pg.locator("#pc-q-value svg.lab-chart").wait_for()
    pg.wait_for_timeout(100)  # a new panel width draws the charts again
    focus = "hit => hit.focus({ preventScroll: true })"  # a scroll hides the card
    tip = pg.locator("#lab-tt-page")
    for quadrant, count in (("role", 10), ("value", 10), ("cats", 6)):
        hits = pg.locator(f"#pc-q-{quadrant} .lab-c-hit")
        assert hits.count() == count
        for i in range(count):
            hits.nth(i).evaluate(focus)
            assert tip.is_visible()
            assert tip.evaluate(OUTSIDE) == [], f"{quadrant} {i}"
            assert "undefined" not in tip.inner_text() + hits.nth(i).get_attribute("aria-label")
    # The usage rows read the settings of the trend. A game under usage_min has the pale bar and no color.
    said = []
    for i in (3, 4, 5, 6):
        pg.locator("#pc-q-value .lab-c-hit").nth(i).evaluate(focus)
        assert tip.locator(".lab-tt-rows dt").nth(5).inner_text() == "Usage · 10 before"
        said.append(tip.locator(".lab-tt-rows dd").last.inner_text())
    assert said == ["near the baseline", "▲ 1.5+ SD above", "▼ 1.5+ SD below", "under 15 min"]
    assert pg.locator("#pc-q-value .lab-c-use").count() == 1
