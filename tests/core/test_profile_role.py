import json
import re
import shutil
import subprocess

import pandas as pd
import pytest

from fantasyhoops.core import chart, profile, profile_role
from fantasyhoops.core.publish import shell
from fantasyhoops.players import page, role

CFG = {
    "league": {"teams": 14},
    "players": {"role": {"window": 3, "band_min": 3, "flag_min": 5, "prior_games": 4, "band_sd": 2}},
}
SPREAD = 5.37

# Node runs the card script and the Role script with no DOM, then prints the SVG of each role.
DRIVER = r"""
globalThis.window = globalThis;
globalThis.document = { addEventListener() {}, getElementById() { return null; } };
globalThis.addEventListener = () => {};
const src = require("fs").readFileSync(0, "utf8");
const [code, roles] = src.split("@@ROLES@@");
eval(code);
console.log(JSON.stringify(JSON.parse(roles).map(r => ({ svg: LabCard.role.draw(r).svg, heads: LabCard.role.heads(r) }))));
"""


def series(minutes, close_every=0, gcomp=44.0):
    n = len(minutes)
    rows = pd.DataFrame(
        {
            "date": pd.date_range("2026-10-21", periods=n, freq="2D"),
            "opponent": ["SA"] * n,
            "started": [i % 2 == 0 for i in range(n)],
            "minutes": minutes,
            "close_game": [bool(close_every) and i % close_every == 0 for i in range(n)],
            "competitive_minutes": [m - (i % 4) * 2.5 for i, m in enumerate(minutes)],
            "game_competitive": [gcomp] * n,
            "usg": [18.0 + i % 7 for i in range(n)],
        }
    )
    return role.role_record(rows, SPREAD, CFG)


ACE = [24.3, 21.7, 29.2, 34.1, 39.5]
ROLES = {
    "one": series([31.0]),
    "two": series(ACE[:2]),
    "three": series(ACE[:3]),
    "four": series([10.0, 10.0, 40.0, 40.0]),
    "five": series(ACE, close_every=2),
    "up": series([20.0] * 8 + [40.0] * 3, close_every=3),
    "back": series([30.0] * 6 + [12.0] * 3 + [30.0] * 3),
    "down": series([40.0] * 8 + [20.0] * 3),
    "season": series([28 + 9 * ((i * 7) % 5 - 2) / 2 for i in range(82)], close_every=4),
    "low": series([2.0, 3.0, 8.0]),
    "overflow": series([30.0, 34.0], gcomp=31.5),
    "no length": series([30.0], gcomp=float("nan")),
}


def draw(roles):
    if shutil.which("node") is None:
        pytest.skip("node is not on PATH")
    code = profile.card_script() + "\n" + profile_role.script()
    out = subprocess.run(
        ["node", "-e", DRIVER],
        input=code + "\n@@ROLES@@" + json.dumps(roles),
        capture_output=True,
        text=True,
        check=True,
        encoding="utf-8",
    ).stdout
    return json.loads(out)


@pytest.fixture(scope="module")
def drawn():
    return dict(zip(ROLES, draw(list(ROLES.values()))))


def texts(svg):
    return [re.sub(r"<[^>]+>", "", t) for t in re.findall(r"<text\b[^>]*>(.*?)</text>", svg)]


@pytest.mark.parametrize("name", list(ROLES))
def test_each_chart_passes_the_style_check_and_the_label_overlap_check(drawn, name):
    svg = drawn[name]["svg"]
    assert chart.style_problems(svg) == []
    assert chart.label_overlaps(svg) == []


def percents(svg):
    """(class, text) of the percent of each glass."""
    return re.findall(r'<text class="(lab-c-(?:on|label))"[^>]*>(\d+%)</text>', svg)


def test_each_game_is_a_glass_with_the_percent_that_he_played(drawn):
    svg = drawn["five"]["svg"]
    for cls in ("glass", "base", "fill", "hit"):
        assert svg.count(f'class="lab-c-{cls}"') == 5, cls
    assert svg.count('class="lab-c-late"') == 3  # games 2 to 4 have minutes after the decided point
    assert svg.count('class="lab-c-cross"') == 1
    # 24.3, 19.2, 24.2, 26.6 and 39.5 of 44 competitive minutes.
    assert percents(svg) == [("lab-c-on", t) for t in ("55%", "44%", "55%", "60%", "90%")]
    labels = texts(svg)
    assert "game 44.0 min" in labels and "played 39.5" in labels
    assert not any("USG" in t for t in labels)
    assert [t for t in labels if t.startswith("Oct")] == ["Oct 21", "Oct 23", "Oct 25", "Oct 27", "Oct 29"]


def test_in_a_low_fill_the_percent_sits_above_the_level(drawn):
    assert percents(drawn["low"]["svg"]) == [("lab-c-label", "5%"), ("lab-c-label", "1%"), ("lab-c-label", "7%")]


def test_total_minutes_above_the_rim_draw_an_overflow(drawn):
    """Game 2: 34 minutes, 31.5 of them competitive, in a game with 31.5 competitive minutes."""
    assert percents(drawn["overflow"]["svg"])[1] == ("lab-c-on", "100%")
    assert drawn["overflow"]["svg"].count('class="lab-c-late"') == 1


def test_a_game_with_no_length_has_no_percent(drawn):
    assert percents(drawn["no length"]["svg"]) == [] and "Played <b>–</b>" in drawn["no length"]["heads"]


def test_the_chart_shows_the_last_10_games(drawn):
    svg = drawn["season"]["svg"]
    assert svg.count('class="lab-c-glass"') == 10
    dates = [t for t in texts(svg) if re.match(r"[A-Z][a-z]{2} \d", t)]
    assert dates[-1] == ROLES["season"]["games"][-1]["d"]


def test_the_head_gives_the_share_of_the_competitive_minutes(drawn):
    five = ROLES["five"]
    assert f"Played <b>{round(five['share'])}%</b> of competitive min ▲ +" in drawn["five"]["heads"]
    assert "last 3" not in drawn["two"]["heads"] and "USG" not in drawn["five"]["heads"]


# The chart in the browser: the Players page and the modal


def record(name, found):
    return {
        "slug": profile.slug(name),
        "name": name,
        "team": "UTAH",
        "pos": "SF/PF",
        "owner": None,
        "mine": False,
        "val": 1.0,
        "games": len(found["games"]) if found else 0,
        "role": found,
        "signals": [],
    }


def test_the_players_page_draws_the_role_quadrant_with_its_tooltip(modal_site):
    records = [record("Ace Bailey", ROLES["five"]), record("No Games", None), record("Up Guy", ROLES["up"])]
    pg = modal_site.open("players", page.render(CFG, {"rostered": 0, "free_agents": 3}), records=records)
    pg.locator("#pc-q-role svg.lab-chart").wait_for()
    head = pg.locator("#pc-h-role").inner_text()
    assert head.lower().startswith("role") and "of competitive min" in head and "USG" not in head
    state = pg.locator("#pc-q-role .lab-c-state").inner_text()
    assert state.startswith("Light fill: after the game was decided.") and "Close games 3 of 5: " in state
    assert "Total min: 3-game 34.3, normal range " in state
    # The methods note has the Role line of METHODS.
    assert "Role. A glass is the competitive minutes of a game" in pg.locator("#pp-card .lc-pop").text_content()
    assert chart.style_problems(pg.content()) == [] and chart.label_overlaps(pg.content()) == []
    # At 1440 x 900, the card still fits with no page scroll.
    assert pg.evaluate("document.documentElement.scrollHeight") <= 900
    # A mouse on a game column shows the shared tooltip card and the crosshair.
    hit = pg.locator("#pc-q-role .lab-c-hit").nth(4)
    hit.hover()
    tip = pg.locator("#lab-tt-page")
    assert tip.is_visible()
    assert tip.locator(".lab-tt-ctx").inner_text() == "Oct 29 vs SA · start · close game"
    assert tip.locator(".lab-tt-num").inner_text() == "90%"
    assert tip.locator(".lab-tt-lab").inner_text() == "of competitive minutes"
    assert tip.locator(".lab-tt-rows dt").all_inner_texts() == ["Competitive", "Total"]
    assert tip.locator(".lab-tt-rows dd").all_inner_texts() == ["39.5 of 44.0 min", "39.5 min"]
    assert pg.locator("#pc-q-role .lab-c-cross").get_attribute("visibility") == "visible"
    tb, hb = tip.bounding_box(), hit.bounding_box()
    assert tb["x"] + tb["width"] <= hb["x"] + hb["width"] / 2 or tb["x"] >= hb["x"] + hb["width"] / 2  # beside it
    pg.mouse.move(5, 5)
    assert tip.is_hidden()
    # Focus shows the card, and Esc hides it.
    pg.locator("#pc-q-role .lab-c-hit").first.focus()
    assert tip.locator(".lab-tt-rows dd").nth(1).inner_text() == "24.3 min"
    assert pg.locator("#pc-q-role .lab-c-hit").first.get_attribute("aria-describedby") == "lab-tt-page"
    pg.keyboard.press("Escape")
    assert tip.is_hidden()
    # A player with no games gets the dashed box.
    pg.evaluate("location.hash = 'no-games'")
    pg.locator("#pc-q-role .lab-c-empty").wait_for()
    assert "No games in the rotation log" in pg.locator("#pc-q-role").inner_text()
    pg.evaluate("location.hash = 'up-guy'")
    pg.locator("#pc-q-role svg.lab-chart").wait_for()
    assert "Last 10 of 11 games." in pg.locator("#pc-q-role .lab-c-state").inner_text()


def test_in_the_modal_the_first_esc_hides_the_tooltip_and_the_second_closes_the_modal(modal_site):
    links = f"<p><b>{profile.name_link('Ace Bailey')}</b></p>"
    template = '<html><head><meta charset="utf-8"><title>Test</title>__HEAD__</head><body class="lab">__MENU__'
    body = f"<main class='lab-main'>{links}</main>__PLAYER_MODAL__\n__SCRIPT__</body></html>"
    pg = modal_site.open("roster", shell(template + body, "roster", CFG), records=[record("Ace Bailey", ROLES["five"])])
    pg.locator('a.lab-pname[data-player="ace-bailey"]:visible').first.click()
    pg.locator("#lab-pm-q-role svg.lab-chart").wait_for()
    pg.locator("#lab-pm-q-role .lab-c-hit").nth(2).focus()
    assert pg.locator("#lab-tt").is_visible()
    pg.keyboard.press("Escape")
    assert pg.locator("#lab-tt").is_hidden() and pg.evaluate("document.getElementById('lab-pmodal').open")
    assert pg.locator("#lab-pm-q-role .lab-c-cross").get_attribute("visibility") == "hidden"
    pg.keyboard.press("Escape")
    pg.wait_for_function("!document.getElementById('lab-pmodal').open")
    assert chart.style_problems(pg.content()) == []


def test_the_crosshair_function_is_shared_and_the_role_script_keeps_no_copy():
    """LabCard.bindCrosshair() is the one crosshair function of the trend charts (core/profile.py)."""
    modal = profile.modal()
    assert modal.count("out.bindCrosshair = ") == 1 and profile.CARD_SCRIPT.count("out.bindCrosshair = ") == 1
    role_script = profile_role.script()
    assert "LC.bindCrosshair(" in role_script
    assert not re.search(r"setAttribute\(\"visibility\"|bindCrosshair\s*=|hideCross|showCross", role_script)
