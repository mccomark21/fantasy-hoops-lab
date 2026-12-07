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
    "rotation": {"close_minutes": 5},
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
console.log(JSON.stringify(JSON.parse(roles).map(r => ({ svg: LabCard.role.draw(r, 574).svg,
  slim: LabCard.role.draw(r, 336).svg, heads: LabCard.role.heads(r), state: LabCard.role.state(r) }))));
"""


def game(on, close=False, closed=False, end=2880, garbage=None, fouls=None, start=True):
    """One game of role.game_table(). on: his time on the floor, [in, out, in, out, ...] in seconds."""
    return {
        "opponent": "UTAH",
        "started": start,
        "minutes": round((sum(on[1::2]) - sum(on[::2])) / 60, 1),
        "close_game": close,
        "closed": closed,
        "end": end,
        "on": on,
        "garbage": garbage,
        "fouls": fouls,
    }


def series(*games):
    """The role field of the games, one game each 2 days from 2026-10-21. The last game is the newest."""
    rows = pd.DataFrame(games, dtype=object)
    rows.insert(0, "date", pd.date_range("2026-10-21", periods=len(games), freq="2D"))
    return role.role_record(rows, SPREAD, CFG)


FULL = [0, 500, 900, 2160, 2400, 2880]
CLOSED = game(FULL, close=True, closed=True)  # 37.3 minutes: 8.3, 9, 12 and 8
LEFT = game([0, 600, 2160, 2622], close=True, start=False)  # 0.7 of the last 5 minutes
BLOWOUT = game([0, 720, 2000, 2640], garbage=2400)  # 22.7 minutes, 4 of them in garbage time
FOULS = game(FULL, fouls=[100, 101, 102, 2300, 2500, 2879])
NO_FOULS = game(FULL, fouls=[])
OT = game([0, 720, 2400, 3480], close=True, closed=True, end=3480)  # 2 overtimes
ROLES = {
    "one": series(BLOWOUT),
    "two": series(CLOSED, LEFT),
    "five": series(CLOSED, LEFT, BLOWOUT, NO_FOULS, FOULS),
    "season": series(*[CLOSED, LEFT, BLOWOUT] * 4),
    "ot": series(CLOSED, OT, BLOWOUT),
    "only ot": series(OT),
    "just under": series(game([2580, 2729], close=True)),
    "new fouls": series(*[CLOSED] * 5, *[FOULS] * 5),
    "gap": series(*[FOULS] * 7, CLOSED, *[FOULS] * 2),
    "all fouls": series(*[FOULS] * 10),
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


@pytest.mark.parametrize("drawing", ["svg", "slim"])
@pytest.mark.parametrize("name", list(ROLES))
def test_each_chart_passes_the_style_check_and_the_label_overlap_check(drawn, name, drawing):
    svg = drawn[name][drawing]
    assert chart.style_problems(svg) == []
    assert chart.label_overlaps(svg) == []


def rects(svg, cls):
    """(x, y, width) of each rect with exactly the class text cls."""
    found = re.findall(rf'<rect class="{cls}" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"', svg)
    return [tuple(map(float, r)) for r in found]


def test_each_game_is_a_lane_with_the_newest_on_top(drawn):
    svg = drawn["season"]["svg"]
    dates = [t for t in texts(svg) if re.match(r"[A-Z][a-z]{2} \d", t)]
    assert len(dates) == 10 == svg.count('class="lab-c-hit"') == svg.count('class="lab-c-track"')
    assert dates == [g["d"] for g in reversed(ROLES["season"]["games"])]
    assert drawn["one"]["svg"].count('class="lab-c-track"') == 1


def test_each_quarter_has_its_color_and_its_average_minutes(drawn):
    svg = drawn["two"]["svg"]
    # A stint from the second quarter to the end of the third is 2 bars. Each color has its key square too.
    counts = [len(rects(svg, f"lab-c-{q}")) for q in ("qone", "qtwo", "qthree", "qfour")]
    assert counts == [3, 2, 2, 3]
    labels = texts(svg)
    assert [labels[labels.index(q) + 1] for q in ("Q1", "Q2", "Q3", "Q4")] == ["9.2", "4.5", "6.0", "7.8"]
    assert "OT" not in labels and "lab-c-ot" not in svg


def test_the_box_marks_the_last_5_minutes_of_a_close_game(drawn):
    svg = drawn["two"]["svg"]
    assert len(rects(svg, "lab-c-bracket")) == 2
    labels = texts(svg)
    assert "last 5 min, close game" in labels and "closed" in labels and "0.7 of 5 min" in labels
    assert "2.4 of 5 min" in texts(drawn["just under"]["svg"])  # 2:29 is 2.48 minutes. The row rounds down.
    assert "Last 5 minutes 2.4 min" in drawn["just under"]["svg"]
    assert "lab-c-bracket" not in drawn["one"]["svg"] and "last 5 min, close game" not in texts(drawn["one"]["svg"])


def test_garbage_time_is_a_faint_bar_with_no_label_in_the_chart(drawn):
    svg = drawn["one"]["svg"]
    (faint,) = rects(svg, "lab-c-qfour lab-c-faint")
    assert faint[2] == pytest.approx(384 * 240 / 2880, abs=0.01)  # 4 minutes of 48
    assert not any("garbage" in t.lower() for t in texts(svg))
    assert "Faint bar: garbage time." in drawn["one"]["state"]


def test_each_foul_has_its_number_and_5_and_6_are_bold(drawn):
    svg = drawn["five"]["svg"]
    found = re.findall(r'<text class="lab-c-(foul|trouble) lab-c-halo" x="([\d.]+)"[^>]*>(\d)</text>', svg)
    assert [(c, n) for c, _, n in found] == [("foul", n) for n in "1234"] + [("trouble", n) for n in "56"]
    xs = [float(x) for _, x, _ in found]
    assert all(b - a >= 8.9 for a, b in zip(xs, xs[1:]))  # 3 fouls in 3 seconds do not touch


def test_the_note_says_which_games_have_foul_data(drawn):
    key = "Small numbers: his fouls, in order."
    assert drawn["two"]["state"].endswith("<br>No foul data for these games.")
    assert drawn["five"]["state"].endswith(f"{key} <b>Foul data only for Oct 29 and Oct 27.</b>")
    assert drawn["new fouls"]["state"].endswith(f"{key} <b>Foul data only from Oct 31 on.</b>")
    assert drawn["gap"]["state"].endswith(f"{key} <b>No foul data for Nov 4.</b>")
    assert drawn["all fouls"]["state"].endswith(key)


def test_an_overtime_game_is_longer_and_has_its_box_in_the_last_overtime(drawn):
    svg = drawn["ot"]["svg"]
    assert "OT" in texts(svg) and len(rects(svg, "lab-c-ot")) == 1
    boxes = sorted(rects(svg, "lab-c-bracket"))
    plot = 384 / 3480
    assert [b[0] for b in boxes] == pytest.approx([80 + 2580 * plot, 80 + 3180 * plot], abs=0.01)
    assert "OT game: the box is in the last OT." in drawn["ot"]["state"]
    assert "OT game" not in drawn["two"]["state"]
    # With no close game in regulation, the bracket sits over the OT box.
    assert f'd="M{80 + 3180 * plot:.2f}'.rstrip("0") in drawn["only ot"]["svg"]


def test_the_head_gives_the_starts_the_closes_and_the_minutes(drawn):
    def head(name):
        return re.sub(r"<[^>]+>", "", drawn[name]["heads"])

    assert head("season") == "Started 7 of 10 · Closed 3 of 6 close games · 25.6 min"
    assert head("two") == "Started 1 of 2 · Closed 1 of 2 close games · 27.5 min"
    assert head("one") == "Started 1 of 1 · No close games · 22.7 min"
    assert "Closed <b>1 of 1</b> close game ·" in drawn["only ot"]["heads"]


def test_under_5_games_the_note_gives_the_number_of_games(drawn):
    assert drawn["two"]["state"].startswith("<b>Few games:</b> 2 played. The Minutes signal needs 5.<br>")
    assert "Few games" not in drawn["five"]["state"]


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
    records = [record("Ace Bailey", ROLES["five"]), record("No Games", None), record("Ot Guy", ROLES["ot"])]
    pg = modal_site.open("players", page.render(CFG, {"rostered": 0, "free_agents": 3}), records=records)
    pg.locator("#pc-q-role svg.lab-chart").wait_for()
    head = pg.locator("#pc-h-role").inner_text()
    assert head.lower().startswith("role") and "Closed 1 of 2 close games" in head
    state = pg.locator("#pc-q-role .lab-c-state").inner_text()
    assert state.startswith("Faint bar: garbage time. Closed: he played half or more of the boxed 5 minutes.")
    # The methods note has the Role line of METHODS.
    assert "Role. His last 10 games played. Garbage time:" in pg.locator("#pp-card .lc-pop").text_content()
    assert chart.style_problems(pg.content()) == [] and chart.label_overlaps(pg.content()) == []
    # A mouse on a lane shows the shared tooltip card beside the lane.
    hit = pg.locator("#pc-q-role .lab-c-hit").nth(3)
    hit.hover()
    tip = pg.locator("#lab-tt-page")
    assert tip.is_visible()
    assert tip.locator(".lab-tt-ctx").inner_text() == "Oct 23 vs UTAH · bench · close game"
    assert tip.locator(".lab-tt-num").inner_text() == "17.7"
    assert tip.locator(".lab-tt-lab").inner_text() == "min"
    assert tip.locator(".lab-tt-rows dt").all_inner_texts() == ["Q1 · Q2 · Q3 · Q4", "Garbage time", "Last 5 minutes"]
    assert tip.locator(".lab-tt-rows dd").all_inner_texts() == ["10.0 · 0.0 · 0.0 · 7.7", "0.0 min", "0.7 min"]
    pg.mouse.move(5, 5)
    assert tip.is_hidden()
    # Focus shows the card, and Esc hides it. A game with foul data gives the fouls.
    pg.locator("#pc-q-role .lab-c-hit").first.focus()
    assert tip.locator(".lab-tt-rows dd").nth(2).inner_text() == "6"
    assert pg.locator("#pc-q-role .lab-c-hit").first.get_attribute("aria-describedby") == "lab-tt-page"
    pg.keyboard.press("Escape")
    assert tip.is_hidden()
    # A player with no games gets the dashed box.
    pg.evaluate("location.hash = 'no-games'")
    pg.locator("#pc-q-role .lab-c-empty").wait_for()
    assert "No games in the rotation log" in pg.locator("#pc-q-role").inner_text()
    # An overtime game: the second row adds the OT minutes.
    pg.evaluate("location.hash = 'ot-guy'")
    pg.locator("#pc-q-role svg.lab-chart").wait_for()
    pg.locator("#pc-q-role .lab-c-hit").nth(1).hover()
    assert tip.locator(".lab-tt-rows dt").nth(1).inner_text() == "OT · garbage time"
    assert tip.locator(".lab-tt-rows dd").all_inner_texts()[:2] == ["12.0 · 0.0 · 0.0 · 8.0", "10.0 · 0.0 min"]


def test_the_lanes_fit_the_window_and_a_phone_gets_its_own_drawing(modal_site):
    text = page.render(CFG, {"rostered": 0, "free_agents": 1})
    pg = modal_site.open("players", text, records=[record("Ace Bailey", ROLES["season"])])
    svg = pg.locator("#pc-q-role svg.lab-chart")
    svg.wait_for()
    assert pg.evaluate("document.documentElement.scrollHeight") <= 900  # 1440 x 900 with no page scroll
    assert svg.get_attribute("viewBox") == "0 0 580 264"
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.wait_for_function("document.querySelector('#pc-q-role svg').viewBox.baseVal.width < 400")
    width = pg.evaluate("document.querySelector('#pc-q-role svg').getBoundingClientRect().width")
    assert width == pytest.approx(pg.evaluate("document.querySelector('#pc-q-role svg').viewBox.baseVal.width"), abs=1)
    assert pg.evaluate("document.documentElement.scrollWidth") <= 390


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
    pg.keyboard.press("Escape")
    pg.wait_for_function("!document.getElementById('lab-pmodal').open")
    assert chart.style_problems(pg.content()) == []


def test_the_crosshair_function_is_shared():
    """LabCard.bindCrosshair() is the one crosshair function of the trend charts (core/profile.py)."""
    assert profile.modal().count("out.bindCrosshair = ") == 1 == profile.CARD_SCRIPT.count("out.bindCrosshair = ")
