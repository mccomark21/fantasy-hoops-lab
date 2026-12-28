import json
import re
import shutil
import subprocess

import pandas as pd
import pytest

from fantasyhoops.core import card_value, chart, profile, profile_role, tokens
from fantasyhoops.core.publish import shell
from fantasyhoops.players import page, role

CFG = {
    "league": {"teams": 14},
    "players": {"role": {"window": 3, "band_min": 3, "flag_min": 5, "prior_games": 4, "band_sd": 2}},
    "rotation": {"close_minutes": 5},
}
SPREAD = 5.37

# Node runs the card script and the Role script with no DOM, then prints the SVG of each case.
DRIVER = r"""
globalThis.window = globalThis;
globalThis.document = { addEventListener() {}, getElementById() { return null; } };
globalThis.addEventListener = () => {};
const src = require("fs").readFileSync(0, "utf8");
const [code, cases] = src.split("@@CASES@@");
eval(code);
console.log(JSON.stringify(JSON.parse(cases).map(([t, r]) => ({ svg: LabCard.role.draw(t, r, 574).svg,
  slim: LabCard.role.draw(t, r, 336).svg, heads: LabCard.role.heads(t, r), state: LabCard.role.state(t, r) }))));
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


def trend_of(role_field, flags=(), base=30.0, dnp=None):
    """A trend field (players/trend.py) for the lanes of role_field. flags: {index: "up" or "down"} of the minutes.

    Each game has the baseline base from game 2 on. dnp: (index, count): a DNP slot before that game.
    """
    flags = dict(flags)
    slots = []
    for i, g in enumerate(role_field["games"]):
        if dnp and dnp[0] == i:
            slots.append({"d": "Oct 1", "dnp": dnp[1]})
        slots.append(
            {"d": g["d"], "opp": g["opp"], "min": g["min"], "mb": base if i else None, "mf": flags.get(i)}
            | {"usg": 22.0, "ub": 22.0 if i else None, "uf": None}
        )
    return {"window": 10, "cut": 1.5, "need": 5, "usage_min": 15, "msd": 4.0, "usd": 4.0, "slots": slots}


FULL = [0, 500, 900, 2160, 2400, 2880]
CLOSED = game(FULL, close=True, closed=True)  # 37.3 minutes: 8.3, 9, 12 and 8
LEFT = game([0, 600, 2160, 2622], close=True, start=False)  # 0.7 of the last 5 minutes
BLOWOUT = game([0, 720, 2000, 2640], garbage=2400)  # 22.7 minutes: 4 in garbage time, 4 more in the 4th quarter
FOULS = game(FULL, fouls=[100, 101, 102, 2300, 2500, 2879])
OT = game([0, 720, 2400, 3480], close=True, closed=True, end=3480)  # 2 overtimes: 30 minutes
SEASON = series(*[CLOSED, LEFT, BLOWOUT] * 3, FOULS)
CASES = {
    "season": (trend_of(SEASON, {3: "up", 9: "down"}), SEASON),
    "two": (trend_of(series(CLOSED, LEFT)), series(CLOSED, LEFT)),
    "blowout": (trend_of(series(BLOWOUT)), series(BLOWOUT)),
    "ot": (trend_of(series(CLOSED, OT)), series(CLOSED, OT)),
    "dnp": (trend_of(SEASON, dnp=(4, 3)), SEASON),
    "no log": (trend_of(SEASON), None),
}


def draw(cases):
    if shutil.which("node") is None:
        pytest.skip("node is not on PATH")
    code = profile.card_script() + "\n" + profile_role.script()
    out = subprocess.run(
        ["node", "-e", DRIVER],
        input=code + "\n@@CASES@@" + json.dumps(cases),
        capture_output=True,
        text=True,
        check=True,
        encoding="utf-8",
    ).stdout
    return json.loads(out)


@pytest.fixture(scope="module")
def drawn():
    return dict(zip(CASES, draw(list(CASES.values()))))


def texts(svg):
    return [re.sub(r"<[^>]+>", "", t) for t in re.findall(r"<text\b[^>]*>(.*?)</text>", svg)]


@pytest.mark.parametrize("drawing", ["svg", "slim"])
@pytest.mark.parametrize("name", list(CASES))
def test_each_chart_passes_the_style_check_and_the_label_overlap_check(drawn, name, drawing):
    svg = drawn[name][drawing]
    assert chart.style_problems(svg) == []
    assert chart.label_overlaps(svg) == []


def rects(svg, cls):
    """(x, y, width, height) of each rect with exactly the class text cls."""
    found = re.findall(rf'<rect class="{cls}" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', svg)
    return [tuple(map(float, r)) for r in found]


def columns(svg):
    """The minutes columns: the rects of the 3 column classes, by x."""
    return sorted(r for c in ("lab-c-normal", "lab-c-rise", "lab-c-drop") for r in rects(svg, c))


def test_each_game_is_a_column_with_the_oldest_at_the_left_in_the_slots_of_the_value_chart(drawn):
    svg = drawn["season"]["svg"]
    assert len(columns(svg)) == 10 == svg.count('class="lab-c-hit"')
    dates = [t for t in texts(svg) if re.match(r"[A-Z][a-z]{2} \d", t)]
    assert dates == [g["d"] for g in SEASON["games"]]
    g = card_value.GEOMETRY
    step = (g["W"] - g["RW"] - 2) / 10
    centers = [x + w / 2 for x, _, w, _ in columns(svg)]
    assert centers == pytest.approx([2 + step * (i + 0.5) for i in range(10)], abs=0.01)


def test_the_column_height_is_the_box_score_minutes(drawn):
    svg = drawn["two"]["svg"]
    heights = [h for _, _, _, h in columns(svg)]
    assert heights[0] / heights[1] == pytest.approx(37.3 / 17.7, abs=0.01)
    assert [t for t in texts(svg) if t in ("37", "18")] == ["37", "18"]


def test_a_game_far_from_its_baseline_is_green_up_or_amber_down_with_an_arrow(drawn):
    svg = drawn["season"]["svg"]
    assert len(rects(svg, "lab-c-rise")) == 1 and len(rects(svg, "lab-c-drop")) == 1
    assert texts(svg).count("▲") == 1 and texts(svg).count("▼") == 1
    # The trend never uses the hot and cold colors of luck.
    assert not re.search(r"lab-c-(hot|cold)|lab-hot|lab-cold|lab-red", svg)


def test_the_baseline_is_a_stepped_line_over_a_shade_of_1_5_sd(drawn):
    svg = drawn["season"]["svg"]
    (path,) = re.findall(r'<path class="lab-c-mean" d="([^"]+)"', svg)
    assert path.count("M") == 1 and path.count("H") == 9  # no step for the first game, which has no baseline
    bands = rects(svg, "lab-c-band")
    assert len(bands) == 9
    scale = (176 - 34) / 48
    assert bands[0][3] == pytest.approx(2 * 1.5 * 4.0 * scale, abs=0.01)


def test_the_dark_top_is_the_4th_quarter_and_the_faint_top_is_garbage_time(drawn):
    svg = drawn["blowout"]["svg"]
    scale = (176 - 34) / 48
    ((_, _, _, late),) = rects(svg, "lab-c-late")
    ((_, _, _, junk),) = rects(svg, "lab-c-normal lab-c-faint")
    assert late == pytest.approx(4 * scale, abs=0.01) and junk == pytest.approx(4 * scale, abs=0.01)
    assert "Shaded top: 4th quarter and OT. Faint top: garbage time." in drawn["blowout"]["state"]


def test_a_close_game_has_a_square_and_a_closed_game_a_filled_one(drawn):
    svg = drawn["two"]["svg"]
    assert len(rects(svg, "lab-c-closed")) == 1 and len(rects(svg, "lab-c-close")) == 1
    assert "Square: a close game. Filled: he closed it." in drawn["two"]["state"]
    assert "lab-c-close" not in drawn["blowout"]["svg"]


def test_5_or_6_fouls_show_over_the_column(drawn):
    assert "6F" in texts(drawn["season"]["svg"]) and "5F, 6F: his fouls." in drawn["season"]["state"]
    assert not any(t.endswith("F") for t in texts(drawn["two"]["svg"]))


def test_a_dnp_run_is_one_empty_labelled_slot(drawn):
    svg = drawn["dnp"]["svg"]
    assert texts(svg).count("DNP") == 1 and "×3" in texts(svg)
    assert len(columns(svg)) == 10 and svg.count('class="lab-c-hit"') == 10
    assert "DNP: on the roster, did not play." in drawn["dnp"]["state"]


def test_an_overtime_game_is_taller_than_48_minutes_on_its_own_scale(drawn):
    heights = [h for _, _, _, h in columns(drawn["ot"]["svg"])]
    assert heights[1] / heights[0] == pytest.approx(30 / 37.3, abs=0.01)


def test_the_chart_text_is_13px(drawn):
    for case in drawn.values():
        assert set(re.findall(r'<text class="([^"]+)"', case["slim"])) <= {
            "lab-c-ttick",
            "lab-c-tlabel",
            "lab-c-tlabel lab-c-halo",
        }
    assert chart.CLASS_RULES.count("font-size: var(--lab-c-fs-trend)") == 2
    assert tokens.CHART_TEXT["trend"] >= 13


def test_with_no_rotation_log_the_chart_has_the_columns_only(drawn):
    case = drawn["no log"]
    assert len(columns(case["svg"])) == 10 and "lab-c-late" not in case["svg"]
    assert re.sub(r"<[^>]+>", "", case["heads"]) == "10 games · 27.0 min"


def test_the_head_gives_the_starts_the_closes_and_the_minutes(drawn):
    def head(name):
        return re.sub(r"<[^>]+>", "", drawn[name]["heads"])

    assert head("season") == "Started 7 of 10 · Closed 3 of 6 close games · 27.0 min"
    assert head("two") == "Started 1 of 2 · Closed 1 of 2 close games · 27.5 min"
    assert head("blowout") == "Started 1 of 1 · No close games · 22.7 min"


def test_under_5_games_the_note_gives_the_number_of_games(drawn):
    assert drawn["two"]["state"].startswith("<b>Few games:</b> 2 played. The Minutes signal needs 5.<br>")
    assert "Few games" not in drawn["season"]["state"]


# The chart in the browser: the Players page and the modal


def record(name, case):
    found_trend, found_role = case if case else (None, None)
    return {
        "slug": profile.slug(name),
        "name": name,
        "team": "UTAH",
        "pos": "SF/PF",
        "owner": None,
        "mine": False,
        "val": 1.0,
        "games": len(found_trend["slots"]) if found_trend else 0,
        "role": found_role,
        "trend": found_trend,
        "signals": [],
    }


def test_the_players_page_draws_the_role_quadrant_with_its_tooltip(modal_site):
    records = [record("Ace Bailey", CASES["season"]), record("No Games", None), record("Ot Guy", CASES["ot"])]
    pg = modal_site.open("players", page.render(CFG, {"rostered": 0, "free_agents": 3}), records=records)
    pg.locator("#pc-q-role svg.lab-chart").wait_for()
    head = pg.locator("#pc-h-role").inner_text()
    assert head.lower().startswith("role") and "Closed 3 of 6 close games" in head
    state = pg.locator("#pc-q-role .lab-c-state").inner_text()
    assert state.startswith("Dashed step: the average of the 10 games before. Shade: ± 1.5 SD (SD 4.0 min).")
    # The methods note has the Role line of METHODS.
    assert "Role. His minutes in his last 10 games played" in pg.locator("#pp-card .lc-pop").text_content()
    assert chart.style_problems(pg.content()) == [] and chart.label_overlaps(pg.content()) == []
    # A mouse on a column shows the shared tooltip card beside it.
    hit = pg.locator("#pc-q-role .lab-c-hit").nth(1)
    hit.hover()
    tip = pg.locator("#lab-tt-page")
    assert tip.is_visible()
    assert tip.locator(".lab-tt-ctx").inner_text() == "Oct 23 vs UTAH · bench · close game"
    assert tip.locator(".lab-tt-num").inner_text() == "18"
    assert tip.locator(".lab-tt-lab").inner_text() == "min"
    names = ["Average of the 10 before", "This game", "4th quarter + OT · garbage", "Last 5 min of a close game"]
    assert tip.locator(".lab-tt-rows dt").all_inner_texts() == names
    assert tip.locator(".lab-tt-rows dd").all_inner_texts() == [
        "30.0 min",
        "near the baseline",
        "7.7 · 0.0 min",
        "0.7 min",
    ]
    pg.mouse.move(5, 5)
    assert tip.is_hidden()
    # Focus shows the card, and Esc hides it. A flagged game says so. A game with foul data gives the fouls.
    pg.locator("#pc-q-role .lab-c-hit").nth(3).focus()
    assert tip.locator(".lab-tt-rows dd").nth(1).inner_text() == "▲ 1.5 SD or more above"
    assert pg.locator("#pc-q-role .lab-c-hit").first.get_attribute("aria-describedby") == "lab-tt-page"
    pg.keyboard.press("Escape")
    assert tip.is_hidden()
    pg.locator("#pc-q-role .lab-c-hit").last.focus()
    assert tip.locator(".lab-tt-rows dt").last.inner_text() == "Fouls"
    # A player with no games gets the dashed box.
    pg.evaluate("location.hash = 'no-games'")
    pg.locator("#pc-q-role .lab-c-empty").wait_for()
    assert "No games in the box scores" in pg.locator("#pc-q-role").inner_text()


def test_the_chart_fits_the_window_and_a_phone_gets_its_own_drawing_with_13px_text(modal_site):
    text = page.render(CFG, {"rostered": 0, "free_agents": 1})
    pg = modal_site.open("players", text, records=[record("Ace Bailey", CASES["season"])])
    svg = pg.locator("#pc-q-role svg.lab-chart")
    svg.wait_for()
    assert pg.evaluate("document.documentElement.scrollHeight") <= 900  # 1440 x 900 with no page scroll
    assert svg.get_attribute("viewBox") == "0 0 580 226"
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.wait_for_function("document.querySelector('#pc-q-role svg').viewBox.baseVal.width < 400")
    width = pg.evaluate("document.querySelector('#pc-q-role svg').getBoundingClientRect().width")
    assert width == pytest.approx(pg.evaluate("document.querySelector('#pc-q-role svg').viewBox.baseVal.width"), abs=1)
    assert pg.evaluate("document.documentElement.scrollWidth") <= 390
    sizes = pg.evaluate(
        "[...document.querySelectorAll('#pc-q-role svg text')].map(t => parseFloat(getComputedStyle(t).fontSize))"
    )
    assert sizes and min(sizes) >= 13


def test_each_minutes_column_sits_over_the_usage_bar_of_its_game(modal_site):
    from tests.players.test_page import CFG as PAGE_CFG
    from tests.players.test_page import VALUE_META, value_record

    value = value_record()
    lanes = series(*[CLOSED] * 10)
    found_trend = trend_of(lanes, {2: "up"}, dnp=(5, 2))
    for slot, g in zip([s for s in found_trend["slots"] if "dnp" not in s], value["games"]):
        lanes["games"][[x["d"] for x in lanes["games"]].index(slot["d"])]["d"] = g["d"]
        slot["d"], slot["uf"] = g["d"], "down" if g["d"] == "Nov 4" else None
    one = record("Ace Bailey", (found_trend, lanes)) | {"value": value}
    for width in (1440, 390):
        text = page.render(PAGE_CFG, {"rostered": 0, "free_agents": 1})
        pg = modal_site.open("players", text, records=[one], value_meta=VALUE_META)
        pg.set_viewport_size({"width": width, "height": 900})
        pg.locator("#pc-q-value svg.lab-chart").wait_for()
        pg.wait_for_timeout(100)
        mid = "ns => ns.map(n => { const b = n.getBoundingClientRect(); return b.left + b.width / 2; })"
        cols = pg.locator("#pc-q-role svg").locator(".lab-c-normal, .lab-c-rise, .lab-c-drop").evaluate_all(mid)
        foot = card_value.GEOMETRY["U0"]  # the usage bars stand on U0
        bars = pg.locator("#pc-q-value svg rect").evaluate_all(
            f"ns => ({mid})(ns.filter(n => Math.abs(+n.getAttribute('y') + +n.getAttribute('height') - {foot}) < 0.01))"
        )
        assert len(cols) == len(bars) == 10
        assert sorted(cols) == pytest.approx(sorted(bars), abs=0.5)
        assert pg.locator("#pc-q-value .lab-c-drop").count() == 1
        assert "DNP" in pg.locator("#pc-q-value svg").inner_html()


def test_in_the_modal_the_first_esc_hides_the_tooltip_and_the_second_closes_the_modal(modal_site):
    links = f"<p><b>{profile.name_link('Ace Bailey')}</b></p>"
    template = '<html><head><meta charset="utf-8"><title>Test</title>__HEAD__</head><body class="lab">__MENU__'
    body = f"<main class='lab-main'>{links}</main>__PLAYER_MODAL__\n__SCRIPT__</body></html>"
    pg = modal_site.open(
        "roster", shell(template + body, "roster", CFG), records=[record("Ace Bailey", CASES["season"])]
    )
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
