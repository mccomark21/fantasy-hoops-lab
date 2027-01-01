import re
from contextlib import contextmanager
from dataclasses import replace
from datetime import date, datetime, timedelta

import pytest

from fantasyhoops.core import chart, profile
from fantasyhoops.core import roster as roster_page
from fantasyhoops.core import publish as site
from fantasyhoops.trade import page
from fantasyhoops.trade.suggest import Block, Suggestion, Suggestions, TradePlayer, TradeSettings

WEEKS = ["wk19", "wk20", "wk21"]
CFG = {"league": {"teams": 14, "roster_spots": 10}, "trade": {"kept": 8, "deals": 3, "max_val_gain": 1.0}}
MADE = datetime(2026, 10, 29, 9, 30)
TODAY = MADE.date()
DEADLINE = date(2027, 3, 4)
READ = "Rosters: 16 pages from the cache of 2026-10-29 09:14."
BASE = (28, 27, 26)


def mine(name, value, team="ATL", pos=("PG",), slot="PG", status=""):
    return TradePlayer(name, team, pos, slot=slot, status=status, value=value, team_id=10)


def theirs(name, value, team="BOS", pos=("SF",), status="", team_name="Rival Squad"):
    return TradePlayer(name, team, pos, status=status, value=value, team_id=3, team_name=team_name)


def trade(give, get, after, dv, **more):
    """A deal. give, get: one TradePlayer, or a tuple of them."""
    give, get = (x if isinstance(x, tuple) else (x,) for x in (give, get))
    more = {"partner_before": (27, 27, 25), "partner_after": (26, 28, 26), **more}
    return Suggestion(give, get, BASE, after, dv, **more)


GUARD = mine("Hurt Point Guard", -1.89, team="CHA", slot="IL", status="O")
WING = mine("Nickeil Alexander-Walkerson", 1.72, team="WSH", pos=("SF", "PF"))
QUIET = mine("Quiet Bench Man", 0.40, team="UTAH", pos=("C",))
LOW_MAN = theirs("Rival Low Man", -3.1, team="DAL", pos=("C",))
COMBO = theirs("Steady Combo Guard", -1.70, team="ATL", pos=("PG", "SG"))
FORWARD = theirs("Long Name Forward Jr.", -1.83, team="HOU", pos=("PF", "C"))
CENTER = theirs("Big Out Center", 1.62, team="UTAH", pos=("C",), status="GTD")
EVEN = theirs("Even Guy", 1.72, team="NO", team_name="A Very Long Fantasy Team Name")
ROWS = [
    trade((WING, QUIET), CENTER, (27, 29, 30), -0.50, drops=(LOW_MAN,), starts=11, games=11),
    trade(WING, EVEN, (28, 27, 27), 0.0),
    trade((GUARD, WING), (COMBO, FORWARD), (29, 30, 27), -3.36, starts=20, games=21, lost=(("Quiet Bench Man", 2),)),
    trade(GUARD, FORWARD, (28, 29, 28), 0.07),
]
NO_DEAL = "No deal raises your win chance and passes the filters."
BLOCKS = (Block(WING, tuple(ROWS[:2])), Block(QUIET, (), NO_DEAL), Block(GUARD, tuple(ROWS[2:])))
RESULT = Suggestions(BASE, BLOCKS, 1595, 36)


def render(result=RESULT, deadline=DEADLINE):
    return page.render(result, WEEKS, CFG, MADE, TODAY, deadline, READ)


def desk_blocks(html):
    """{your player: the HTML of his block in the table}, in the order of the page."""
    table = html.split('<table class="sg desk lab-t" id="sg-desk">')[1].split("</table>")[0]
    return dict(re.findall(r'<tbody class="blk[^"]*" data-give="([^"]+)">(.*?)</tbody>', table, re.S))


def phone_blocks(html):
    """The same for the row list of the phone."""
    return dict(re.findall(r'<section class="blk[^"]*" data-give="([^"]+)">(.*?)</section>', html, re.S))


def test_the_page_has_a_block_for_each_player_in_the_order_of_the_result():
    """#329: one block for each player that you can trade. The result has the highest Val first."""
    html = render()
    names = [WING.name, QUIET.name, GUARD.name]
    for blocks in (desk_blocks(html), phone_blocks(html)):
        assert list(blocks) == names
    assert [b.count('<tr class="deal"') for b in desk_blocks(html).values()] == [2, 0, 2]
    assert [b.count('<li class="ms deal"') for b in phone_blocks(html).values()] == [2, 0, 2]
    head = desk_blocks(html)[WING.name].split("</tr>")[0]
    assert head.startswith(f'<tr class="who"><td class="band" style="{site.band_style("WSH")}">WSH</td>')
    assert 'scope="rowgroup"' in head and '<span class="ln">SF/PF · Val <i>1.72</i></span>' in head


def test_the_blocks_show_the_three_sizes_with_all_players():
    """#329: 1-for-1, 2-for-1 and 2-for-2."""
    html = render()
    for blocks in (desk_blocks(html), phone_blocks(html)):
        sizes = [re.findall(r'<button type="button" class="ld"[^>]*>([^<]+)</button>', b) for b in blocks.values()]
        assert sizes == [["2-for-1", "1-for-1"], [], ["2-for-2", "1-for-1"]]
        assert QUIET.name in blocks[WING.name] and CENTER.name in blocks[WING.name]
        for p in (WING, COMBO, FORWARD):
            assert p.name in blocks[GUARD.name]
    label = f"2-for-2: give {GUARD.name} and {WING.name}, get {COMBO.name} and {FORWARD.name}. Load the trade in the builder"
    assert html.count(f'aria-label="{label}"') == 2  # the table and the row list


def test_a_2_for_1_shows_your_open_spot_and_the_drop_of_the_other_team():
    html = render()
    for blocks in (desk_blocks(html), phone_blocks(html)):
        assert blocks[WING.name].count("Opens 1 roster spot") == 1
    assert "Drops Rival Low Man, est. (Val <i>−3.10</i>)" in desk_blocks(html)[WING.name]
    assert "Drops Rival Low Man" in phone_blocks(html)[WING.name]
    assert "Opens" not in desk_blocks(html)[GUARD.name] and "Drops" not in desk_blocks(html)[GUARD.name]
    hurt = Suggestions(BASE, (Block(GUARD, (trade((GUARD, WING), CENTER, BASE, 0.0),)),))
    assert "Opens 1" not in desk_blocks(render(hurt))[GUARD.name]  # an IL player opens no active spot


def test_a_player_with_no_deal_gets_one_quiet_line():
    html = render()
    assert '<tbody class="blk none" data-give="Quiet Bench Man">' in html
    for blocks in (desk_blocks(html), phone_blocks(html)):
        assert f'<span class="no">{NO_DEAL}</span>' in blocks[QUIET.name]
    assert desk_blocks(html)[QUIET.name].count("<tr") == 1


def test_the_table_has_the_columns_of_the_deals_and_the_starts_now_row():
    table = render().split('<table class="sg desk lab-t" id="sg-desk">')[1].split("</table>")[0]
    heads = re.findall(r'<th scope="col"[^>]*>(.*?)</th>', table)
    assert heads == ["Size", "You also give", "You get", "Partner, est. starts", "Wk19", "Wk20", "Wk21", "Total"] + [
        "You",
        "All 3",
        "Val",
        "Them, exp. wins",
    ]
    assert '<tr class="now"><th colspan="4" class="l" scope="row">Your starts now</th><td>28</td><td>27</td>' in table
    assert "<td>81</td>" in table


def test_each_deal_shows_the_players_the_partner_the_week_cells_and_the_val_gain():
    row = desk_blocks(render())[GUARD.name].split('<tr class="deal" data-k="2">')[1].split("</tr>")[0]
    assert '<a class="lab-pname" href="#player=steady-combo-guard" data-player="steady-combo-guard">' in row
    assert "<small>ATL · PG/SG · Val <i>−1.70</i></small>" in row
    assert '<td class="pt">Rival Squad<small class="pe up" aria-hidden="true">' in row
    assert '<td class="wk up s1"><span aria-hidden="true"><b>29</b><small>+1</small>' in row
    assert '<span class="vh">29 starts, up 1 from 28</span>' in row
    assert '<td class="wk up t"><span aria-hidden="true"><b>86</b><small>+5</small>' in row
    assert '<td class="v">−3.36</td>' in row


def test_a_loss_a_no_change_and_a_status_show_in_the_rows():
    html = render()
    assert '<td class="wk dn s1"><span aria-hidden="true"><b>27</b><small>−1</small>' in html  # Wk19 of the first deal
    assert '<td class="wk eq"><span aria-hidden="true"><b>27</b><small>±0</small>' in html
    assert '<span class="status">GTD</span>' in html and '<span class="status">IL</span>' in html


def test_the_filter_row_has_a_chip_for_each_player_you_give_with_the_count():
    html = render()
    chips = html.split('<div class="filters" id="give-chips">')[1].split("</div>")[0]
    assert '<span class="label">You give (any)</span>' in chips
    assert re.findall(r'data-n="([^"]+)">', chips) == ["Nickeil Alexander-Walkerson", "Hurt Point Guard"]
    assert chips.count("<small>2 deals</small>") == 2
    assert html.index('id="give-chips"') < html.index('id="sg-desk"')
    assert '<p class="count" id="sg-count" aria-live="polite">4 of 4 deals</p>' in html


def test_the_line_under_the_table_and_the_read_time_of_the_cached_pages():
    html = render()
    assert html.index("<b>Starts count your playoff pool:</b> your best 10 players by Val.") > html.index("</table>")
    assert "1,595 trades within the Val limit checked, 36 raise your mean playoff win chance." in html
    assert "the Val you get minus the Val you give, at most +1.00." in html
    assert "At most 3 deals for each player you give" in html
    assert f'<p class="foot" id="sg-read">{READ}</p>' in html


def test_the_header_shows_the_deadline_the_starts_now_and_the_time_of_the_run():
    html = render()
    assert "<strong>Thu Mar 4</strong> · 126 days" in html
    assert "<strong>28 · 27 · 26</strong> = 81, Wk19–21" in html
    assert "<strong>Thu 10/29</strong> 09:30" in html
    assert "<strong>Not found</strong>" in render(deadline=None)


def test_with_no_suggestion_the_page_says_so_and_has_no_table():
    html = render(Suggestions(BASE, (Block(QUIET, (), NO_DEAL),), 10))
    assert '<div class="empty"><p>No trade of an offered player passed the filters.</p></div>' in html
    assert 'id="sg-desk"' not in html and 'id="give-chips"' not in html


def test_the_page_uses_the_site_shell_and_the_shared_table_style():
    html = render()
    assert site.TABLE_STYLE in html and site.MENU_SCRIPT in html
    assert '<nav class="lab-menu" id="lab-menu"' in html and '<a href="../roster/">Roster</a>' in html
    assert "__" not in re.sub(r"<script.*?</script>", "", html, flags=re.S).replace("lab-t", "")


def test_the_page_passes_the_chart_style_check_and_the_label_overlap_check():
    """#194: the two checks of #185. The page head has the shared chart style once, so the modal has no copy of it.

    The change bars of the week cells are HTML marks of the table, not chart marks, so they keep their look.
    The deadline page has no player modal and no chart, so it does not get the chart style.
    """
    text = render_builder()
    assert chart.style_problems(text) == [] and chart.label_overlaps(text) == []
    assert text.count(chart.CHART_STYLE) == 1 and "__CHART_CSS__" not in text
    assert text.index(chart.CHART_STYLE) < text.index("</head>")
    assert profile.modal(chart_css=False) in text
    assert chart.CHART_STYLE not in page.render_deadline(CFG, MADE, DEADLINE)


def test_the_page_escapes_the_names():
    deal = trade(mine("A <b>", 1.0), theirs('B "q"', 1.0, team_name="<T>"), (29, 27, 26), 0)
    evil = Suggestions(BASE, (Block(deal.give[0], (deal,)),), 1, 1)
    html = page.render(evil, WEEKS, CFG, MADE, TODAY, None, "")
    assert "A &lt;b&gt;" in html and "B &quot;q&quot;" in html and "&lt;T&gt;" in html


# The offer list (#170).

OFFER_CFG = {**CFG, "trade": {**CFG["trade"], "offer": ["Hurt Point Guard", "Nickeil Alexander-Walkerson", "Big Man"]}}


def test_the_page_names_the_offered_players_and_the_untouchable_players_on_the_offer_list_above_the_blocks():
    html = page.render(replace(RESULT, missed=("Big Man",)), WEEKS, OFFER_CFG, MADE, TODAY, DEADLINE, READ)
    block = html.split('<div class="offer" id="offer">')[1].split("</div>")[0]
    names = "Nickeil Alexander-Walkerson, Quiet Bench Man, Hurt Point Guard"
    assert f"<p>Offered: {names} (config [trade] offer).</p>" in block
    assert f"<li>No deal for Big Man: {page.UNTOUCHABLE}</li>" in block
    assert html.index('id="offer"') < html.index('id="give-chips"') < html.index('id="sg-desk"')


def test_the_terminal_lines_name_each_player_with_no_deal():
    lines = page.offer_lines(replace(RESULT, missed=("Big Man",)), ["Big Man"])
    assert lines[1:] == [f"No deal for Big Man: {page.UNTOUCHABLE}", f"No deal for Quiet Bench Man: {NO_DEAL}"]


def test_with_an_empty_offer_list_the_page_says_that_each_player_but_the_untouchable_is_offered():
    html = render()
    assert "<p>Offered: each player who is not untouchable (config [trade] offer is empty).</p>" in html
    assert 'id="offer-miss"' not in html


# The browser checks (#140): the filter, the fit and the contrast. They skip if Chromium is not installed.


@contextmanager
def browser_page(width=1280):
    from playwright.sync_api import Error, sync_playwright

    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Error as e:
            pytest.skip(f"Chromium for Playwright is not installed: {str(e).splitlines()[0]}")
        try:
            yield browser.new_page(viewport={"width": width, "height": 900})
        finally:
            browser.close()


def test_a_chip_press_shows_only_the_block_of_that_player_and_a_second_press_shows_all():
    with browser_page() as pg:
        pg.set_content(render())
        chip = pg.locator('#give-chips button[data-n="Nickeil Alexander-Walkerson"]')
        chip.click()
        assert chip.get_attribute("aria-pressed") == "true"
        assert pg.locator("#sg-desk tr.deal:visible").count() == 2
        assert pg.locator("#sg-desk tr.who:visible").count() == 1
        assert pg.locator("#sg-count").text_content() == "2 of 4 deals"
        chip.click()
        assert pg.locator("#sg-desk tr.deal:visible").count() == 4
        assert pg.locator("#sg-count").text_content() == "4 of 4 deals"


# Each visible child box of a cell or a row item is inside its cell, and no cell scrolls sideways.
FIT = r"""width => {
  const bad = [], inside = (r, c) => r.left >= c.left - 0.5 && r.right <= c.right + 0.5
    && r.top >= c.top - 0.5 && r.bottom <= c.bottom + 0.5;
  document.querySelectorAll("#sg-desk th, #sg-desk td, #sg-mob .who, #sg-mob li.ms > *, #sg-mob .nums > span, .mnow span")
    .forEach(c => {
      const box = c.getBoundingClientRect();
      if (!box.width) return;
      if (box.left < 0 || box.right > width) bad.push(`"${c.textContent}" is ${box.left} to ${box.right}`);
      if (c.scrollWidth > c.clientWidth + 1) bad.push(`"${c.textContent}" scrolls sideways`);
      c.querySelectorAll("*").forEach(el => {
        const r = el.getBoundingClientRect();
        if ((r.width || r.height) && !inside(r, box) && !el.classList.contains("vh"))
          bad.push(`"${el.textContent}" leaves its cell`);
      });
    });
  return bad;
}"""


@pytest.mark.parametrize("width", [320, 390, 768, 1280])
def test_no_cell_overflows_its_cell_and_the_page_has_no_horizontal_scroll(width):
    with browser_page(width) as pg:
        pg.set_content(render())
        for theme in ("light", "dark"):
            pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
            assert pg.evaluate(FIT, width) == [], (width, theme)
            assert pg.evaluate("document.documentElement.scrollWidth") <= width, (width, theme)
        desk = pg.locator("#sg-desk").is_visible()
        assert desk == (width >= 1280), width  # the table at 940px of content and more, the row list below


# The contrast of each visible text against the solid background behind it (WCAG 2.2, as tests/adds/test_page.py).
CONTRAST = r"""() => {
  const rgb = s => { const p = s.match(/[\d.]+/g).map(Number);
    return s.startsWith("color(") ? [p[0] * 255, p[1] * 255, p[2] * 255, p[3] ?? 1] : [p[0], p[1], p[2], p[3] ?? 1]; };
  const over = (t, b) => [0, 1, 2].map(i => t[i] * t[3] + b[i] * (1 - t[3])).concat(1);
  const lum = c => c.slice(0, 3).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; })
    .reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
  const out = [], seen = new Set(), walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const el = walk.currentNode.parentElement;
    if (!walk.currentNode.textContent.trim() || seen.has(el) || !el.getClientRects().length) continue;
    if (el.closest(".vh")) continue;
    seen.add(el);
    const chain = []; for (let e = el; e; e = e.parentElement) chain.unshift(e);
    let bg = [255, 255, 255, 1], alpha = 1;
    for (const e of chain) { const s = getComputedStyle(e); bg = over(rgb(s.backgroundColor), bg); alpha *= +s.opacity; }
    const s = getComputedStyle(el), fg = rgb(s.color); fg[3] *= alpha;
    const [a, b] = [lum(over(fg, bg)), lum(bg)], ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    if (ratio < 4.5) out.push(`${el.tagName}.${el.className} "${el.textContent.trim()}" ${ratio.toFixed(2)}`);
  }
  return out;
}"""


@pytest.mark.parametrize("width", [390, 1280])
def test_each_text_is_4_5_to_1_or_more_in_light_and_dark_mode_with_a_chip_pressed_and_not(width):
    with browser_page(width) as pg:
        pg.set_content(render())
        for state in ("default", "pressed"):
            if state == "pressed":
                pg.locator("#give-chips button").first.click()
            for theme in ("light", "dark"):
                pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                assert pg.evaluate(CONTRAST) == [], (width, theme, state)


# The phone row list takes its columns from the playoff weeks (#160): each week, the total, and You and Them.
def weeks_result(n):
    base = tuple(28 - i for i in range(n))
    after = tuple(b + 1 for b in base)
    rows = tuple(replace(r, before=base, after=after, partner_before=base, partner_after=base) for r in ROWS)
    return Suggestions(base, (Block(WING, rows),), 1595, 36), [f"wk{19 + i}" for i in range(n)]


@pytest.mark.parametrize("n", [2, 4])
def test_the_phone_row_list_has_a_column_for_each_playoff_week_and_the_total(n):
    result, weeks = weeks_result(n)
    html = page.render(result, weeks, CFG, MADE, TODAY, DEADLINE, READ)
    assert f'<div class="mob" id="sg-mob" style="--cols:{n + 1}">' in html
    assert "repeat(4," not in html
    with browser_page(390) as pg:
        pg.set_content(html)
        cols = pg.evaluate(
            """() => [".mnow", "#sg-mob .nums"].map(s =>
                getComputedStyle(document.querySelector(s)).gridTemplateColumns.split(" ").length)"""
        )
        assert cols == [
            n + 2,
            n + 1,
        ]  # .mnow: the label after the total. .nums: the win-chance cells wrap to a 2nd line.
        assert pg.locator("#sg-mob .nums").first.locator(":scope > span").count() == n + 5


@pytest.mark.parametrize("n", [2, 4])
@pytest.mark.parametrize("width", [320, 390, 768])
def test_the_phone_row_list_fits_with_2_and_4_playoff_weeks(n, width):
    result, weeks = weeks_result(n)
    with browser_page(width) as pg:
        pg.set_content(page.render(result, weeks, CFG, MADE, TODAY, DEADLINE, READ))
        for theme in ("light", "dark"):
            pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
            assert pg.evaluate(FIT, width) == [], (n, width, theme)
            assert pg.evaluate("document.documentElement.scrollWidth") <= width, (n, width, theme)


def test_a_value_change_that_rounds_to_0_has_no_sign_and_a_team_code_of_4_letters_gets_the_small_band():
    assert page.change_text(0.004) == page.change_text(-0.004) == "±0.00"
    assert page.change_text(-0.1) == "−0.10"
    assert 'class="band b4"' in render() and ">UTAH</td>" in render()


def test_the_menu_shows_trades_after_adds_plan_as_the_current_page():
    """#151: the Trades tab of publish.TOOLS."""
    html = render()
    assert re.findall(r"<li><a[^>]*>([^<]*)</a></li>", html) == [
        "Home",
        "Roster",
        "Adds plan",
        "Free agents",
        "Trades",
        "Players",
        "Playoffs",
        "League",
        "Luck",
    ]
    assert '<a href="../trade/" aria-current="page">Trades</a>' in html


@pytest.mark.parametrize("width", [320, 390, 768])
def test_the_open_menu_drawer_has_4_5_to_1_text_and_no_horizontal_scroll(width):
    """#151: the phone drawer with the Trades tab, in light and dark mode. The tests above check the desktop panel."""
    with browser_page(width) as pg:
        pg.set_content(render())
        pg.locator(".lab-open").click()
        assert pg.locator("#lab-menu").get_attribute("class") == "lab-menu open"
        for theme in ("light", "dark"):
            pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
            assert pg.evaluate(CONTRAST) == [], (width, theme)
            assert pg.evaluate("document.documentElement.scrollWidth") <= width, (width, theme)


# The trade builder (#152) -------------------------------------------------------------------------------------------

SETTINGS = TradeSettings(frozenset({"star keeper"}), (0.95, 1.10), 8)
TEAMS = ("ATL", "BOS", "CHA", "HOU", "NO", "UTAH", "WSH", "DAL")
PLAYOFF = [
    roster_page.Day(
        date(2027, 3, 8) + timedelta(days=7 * w + d), name, d == 0, frozenset(TEAMS[d : d + 5]), frozenset()
    )
    for w, name in enumerate(WEEKS)
    for d in range(3)
]
MINE = [
    mine("Star Keeper", 3.06, team="DAL", pos=("SG", "SF", "PF"), slot="PF"),
    GUARD,
    WING,
    QUIET,
    mine("Bench Center", -0.73, team="ATL", pos=("C",), slot="BN"),
    mine("Spare Guard", -1.42, team="BOS", pos=("PG", "SG"), slot="BN"),
]
OTHERS = [
    COMBO,
    FORWARD,
    CENTER,
    EVEN,
    LOW_MAN,
    theirs("Rival Hurt Man", -2.0, team="NO", pos=("PF",), status="O"),
    replace(theirs("Other Team Star", 2.2, team="BOS"), team_id=7, team_name="Second Squad"),
]
BUILDER = page.builder_data(RESULT, MINE, OTHERS, PLAYOFF, ["PG", "SG", "SF", "PF", "C"], WEEKS, SETTINGS)


def render_builder():
    return page.render(RESULT, WEEKS, CFG, MADE, TODAY, DEADLINE, READ, BUILDER)


def test_the_builder_sits_under_the_suggestions_with_the_partner_pick_and_both_tables():
    html = render_builder()
    assert html.index('id="sg-read"') < html.index('<section id="builder"') < html.index("</main>")
    assert '<h2 id="builder-h">Trade builder</h2>' in html
    options = re.findall(r'<option value="(\d+)">([^<]+)</option>', html)
    assert options == [("3", "Rival Squad"), ("7", "Second Squad")]
    for part in ('id="pk-give"', 'id="pk-get"', 'id="open-me" hidden', 'id="drop" hidden', 'id="res"'):
        assert part in html
    assert 'id="builder"' not in render()  # a page with no builder data has no builder


def test_the_builder_data_has_both_rosters_the_suggestions_and_the_engine_data():
    me = {p["name"]: p for p in BUILDER["me"]}
    assert me["Star Keeper"]["untouchable"] and not me[WING.name]["untouchable"]
    assert me[GUARD.name]["il"] and me[GUARD.name]["val"] == -1.89 and "pg" not in me[GUARD.name]
    assert [len(t["roster"]) for t in BUILDER["teams"]] == [6, 1]
    ids = {p["name"]: p["id"] for t in BUILDER["teams"] for p in t["roster"]}
    assert BUILDER["sugg"][2] == {
        "team": 3,
        "give": [me[GUARD.name]["id"], me[WING.name]["id"]],
        "get": [ids[COMBO.name], ids[FORWARD.name]],
    }
    assert BUILDER["engine"]["util"] == 1 and BUILDER["engine"]["kept"] == 8 and len(BUILDER["engine"]["days"]) == 9
    html = render_builder()
    assert '<script type="application/json" id="trade-data">' in html
    assert "const Starts = " in html and "const TradeBuilder = " in html


def test_the_builder_allows_a_player_who_is_not_on_the_offer_list():
    """#170: the offer list limits only the suggestions. The builder blocks only the untouchable players."""
    settings = replace(SETTINGS, offer=(GUARD.name,))
    data = page.builder_data(RESULT, MINE, OTHERS, PLAYOFF, ["PG", "SG", "SF", "PF", "C"], WEEKS, settings)
    assert [p["name"] for p in data["me"] if not p["untouchable"]] == [p.name for p in MINE[1:]]


def test_the_partner_starts_show_as_an_estimate_in_the_table_and_the_row_list():
    html = render()
    row = html.split('<tr class="deal" data-k="3">')[1].split("</tr>")[0]
    assert (
        '<small class="pe up" aria-hidden="true"><span>Est. 27·27·25 = 79</span>'
        "<span>→ 26·28·26 = <b>80</b> +1</span></small>"
    ) in row
    assert "Partner starts, an estimate: 80, up 1 from 79. Weeks: 27 · 27 · 25 before, 26 · 28 · 26 after." in row
    assert '<span class="pst"><em>Them, est.</em>27 · 27 · 25 = 79 → 26 · 28 · 26 = 80 <b>+1</b></span>' in html


def test_the_page_shows_one_value_val_and_its_basis_line():
    """#223: Val is the Season value. The page has no Pre column and no "no blend" mark. The foot has the basis line."""
    basis = "Val = season value to date, blended with the projection until 10 games. Replacement: an estimate."
    html = page.render(RESULT, WEEKS, CFG, MADE, TODAY, DEADLINE, READ, BUILDER, basis=basis)
    assert basis in html.split('<p class="foot" id="sg-foot">')[1].split("</p>")[0]
    assert page.VAL_NOTE in render().split('<p class="foot" id="sg-foot">')[1].split("</p>")[0]
    assert f'<p class="foot" id="pk-note">{page.VAL_NOTE}</p>' in html
    assert "Pre" not in html.replace("Preview", "") and "no blend" not in html
    with browser_page() as pg:
        pg.set_content(html)
        pg.locator('#sg-desk tr[data-k="1"] button.ld').click()
        cell = pg.locator('#pk-get tr:has(input[aria-label="Get Long Name Forward Jr."]) td.s1').text_content()
        assert cell == "−1.83"
        heads = pg.locator("#pk-get thead th").all_text_contents()
        assert heads[-1] == "Val" and "Pre" not in heads
        assert " · Pre " not in pg.locator("#res").text_content()


def test_the_partner_rule_has_the_same_text_under_the_suggestions_and_in_the_builder():
    """#162: one text for the partner rule in each place where the page states it."""
    note = (
        "Est.: the partner starts are an estimate, because the rostered list does not show the IL slots of a partner."
    )
    assert page.EST_NOTE == note
    html = render_builder()
    foot = html.split('<p class="foot" id="sg-foot">')[1].split("</p>")[0]
    assert foot.endswith(note)
    with browser_page() as pg:
        pg.set_content(html)
        pg.locator('#sg-desk tr[data-k="3"] button.ld').click()
        assert pg.locator("#est-note").text_content() == note
        assert pg.locator("#sg-foot").text_content().count(note) == 1


def test_the_page_data_escapes_a_closing_script_tag():
    evil = replace(OTHERS[-1], name="</script><b>x")
    data = page.builder_data(RESULT, MINE, OTHERS[:-1] + [evil], PLAYOFF, ["PG"], WEEKS, SETTINGS)
    html = page.render(RESULT, WEEKS, CFG, MADE, TODAY, DEADLINE, READ, data)
    assert "<\\/script><b>x" in html and "</script><b>x" not in html


def test_a_click_on_a_suggestion_row_loads_it_into_the_builder():
    with browser_page() as pg:
        pg.set_content(render_builder())
        assert pg.locator("#res").text_content() == "Pick at least 1 player to give and 1 player to get."
        pg.locator('#sg-desk tr[data-k="3"] td.pt').click()
        assert pg.locator("#partner").input_value() == "3"
        assert pg.locator(f'#pk-give input[aria-label="Give {GUARD.name}"]').is_checked()
        assert pg.locator('#pk-get input[aria-label="Get Long Name Forward Jr."]').is_checked()
        assert pg.locator("#pk-give input:checked, #pk-get input:checked").count() == 2
        assert pg.locator('#sg-desk tr[data-k="3"]').get_attribute("aria-current") == "true"
        assert pg.locator("#live").text_content() == "The 1-for-1 deal is in the builder."
        assert pg.locator("#rt tbody tr").count() == 4
        assert "After the trade, est." in pg.locator("#rt").text_content()
        assert pg.locator("#open-me").is_hidden() and pg.locator("#drop").is_hidden()


def test_a_1_for_2_trade_shows_the_open_spot_line_and_the_partner_drop():
    with browser_page() as pg:
        pg.set_content(render_builder())
        pg.locator('#sg-desk tr[data-k="3"] button.ld').click()
        pg.locator('#pk-give input[aria-label="Give Bench Center"]').check()
        assert pg.locator("#open-me").text_content() == "1 open roster spot: a free agent can fill it."
        assert pg.locator("#sg-desk tr[aria-current]").count() == 0  # a changed trade is not the suggestion
        # His lowest value player that he keeps: Rival Low Man (−3.10), not the player that he gives.
        assert pg.locator("#drop-them").text_content().startswith("Rival Squad drops Rival Low Man")
        assert pg.locator("#drop").is_hidden()


def test_a_2_for_1_trade_asks_for_your_drop_and_the_partner_gets_an_open_spot():
    with browser_page() as pg:
        pg.set_content(render_builder())
        pg.locator('#sg-desk tr[data-k="3"] button.ld').click()
        pg.locator('#pk-get input[aria-label="Get Big Out Center"]').check()
        assert pg.locator("#drop").is_visible()
        assert "You get 1 more player than you give. Pick your drop." in pg.locator("#drop-chips").text_content()
        pressed = pg.locator('#drop-chips button[aria-pressed="true"]')
        assert pressed.count() == 1 and pressed.text_content().startswith("Spare Guard")  # the lowest value first
        assert pg.locator('#drop-chips button:has-text("Star Keeper")').count() == 0  # never the untouchable
        pg.locator('#drop-chips button:has-text("Bench Center")').click()
        assert pg.locator('#drop-chips button[aria-pressed="true"]').text_content().startswith("Bench Center")
        assert "You drop Bench Center" in pg.locator("#res").text_content()
        assert pg.locator("#open-them").text_content() == "Rival Squad: 1 open roster spot: a free agent can fill it."


def test_a_new_partner_clears_the_players_you_get():
    with browser_page() as pg:
        pg.set_content(render_builder())
        pg.locator('#sg-desk tr[data-k="3"] button.ld').click()
        pg.locator("#partner").select_option("7")
        assert pg.locator("#pk-get tbody tr").count() == 1
        assert pg.locator("#pk-get input:checked").count() == 0
        assert pg.locator("#get-h").text_content() == "You get from Second Squad"


def builder_states(pg):
    """Put the builder in each state in turn: default, selected (a loaded row and a 2-for-1), hover and focus-visible.
    Yield the name of each state."""
    yield "default"
    pg.locator('[data-k="3"] button.ld:visible').first.click()
    pg.locator('#pk-get input[aria-label="Get Big Out Center"]').check()
    yield "selected"
    pg.locator('[data-k="1"]:visible').first.hover()
    pg.locator("#pk-get tbody tr").nth(3).hover()
    yield "hover"
    pg.locator("#clear").focus()
    pg.keyboard.press("Tab")
    pg.keyboard.press("Tab")
    yield "focus-visible"


BUILDER_FIT = FIT.replace(
    '.mnow span")',
    '.mnow span, #builder th, #builder td, #builder .line, #builder .chip, #builder select")',
)


@pytest.mark.parametrize("width", [320, 390, 768, 1280])
def test_no_builder_cell_overflows_and_the_page_has_no_horizontal_scroll_in_each_state(width):
    assert BUILDER_FIT != FIT
    with browser_page(width) as pg:
        pg.set_content(render_builder())
        for state in builder_states(pg):
            for theme in ("light", "dark"):
                pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                assert pg.evaluate(BUILDER_FIT, width) == [], (width, theme, state)
                assert pg.evaluate("document.documentElement.scrollWidth") <= width, (width, theme, state)


@pytest.mark.parametrize("width", [390, 1280])
def test_each_builder_text_is_4_5_to_1_or_more_in_each_state_and_theme(width):
    with browser_page(width) as pg:
        pg.set_content(render_builder())
        for state in builder_states(pg):
            for theme in ("light", "dark"):
                pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                assert pg.evaluate(CONTRAST) == [], (width, theme, state)


# The edge states of #153: the page after the trade deadline and the warning lines.

PAST = date(2026, 3, 2)
WARNINGS = [
    'Warning: no trade deadline. The league settings page has no "Trade End Date".',
    "Warning: these players have no rank and go last in the lineup order: "
    + ", ".join(f"Very Long Unmatched Player Name{n}" for n in range(12))
    + ".",
]


def test_the_deadline_page_has_the_header_with_the_time_of_the_run_and_the_deadline_line():
    html = page.render_deadline(CFG, MADE, PAST)
    assert "<strong>Mon Mar 2</strong> · passed" in html
    assert "<strong>Thu 10/29</strong> 09:30" in html
    line = "The trade deadline was Monday, March 2, 2026. Yahoo accepts no more trades this season."
    assert f'<div class="empty" id="deadline"><p>{line}</p></div>' in html
    assert 'id="sugg"' not in html and 'id="builder"' not in html
    assert 'aria-current="page">Trades</a>' in html
    assert "__" not in re.sub(r"<script.*?</script>", "", html, flags=re.S).replace("lab-t", "")


def test_the_warning_lines_show_under_the_header_and_a_page_with_no_warning_has_no_block():
    html = page.render(RESULT, WEEKS, CFG, MADE, TODAY, None, READ, None, WARNINGS)
    assert html.index("</header>") < html.index('<ul class="warn" id="warnings"') < html.index('id="sugg"')
    assert "<li>Warning: no trade deadline. The league settings page has no &quot;Trade End Date&quot;.</li>" in html
    assert 'class="warn"' not in render()


def edge_pages():
    return {
        "deadline": page.render_deadline(CFG, MADE, PAST),
        "warnings": page.render(RESULT, WEEKS, CFG, MADE, TODAY, None, READ, None, WARNINGS),
        "offer": page.render(
            replace(RESULT, missed=("Nickeil Alexander-Walkerson",)),
            WEEKS,
            OFFER_CFG,
            MADE,
            TODAY,
            DEADLINE,
            READ,
        ),
    }


EDGE_FIT = r"""width => {
  const bad = [];
  document.querySelectorAll(".head, .meta div, #warnings li, #deadline p, #offer p, #offer li").forEach(c => {
    const box = c.getBoundingClientRect();
    if (box.left < 0 || box.right > width) bad.push(`"${c.textContent}" is ${box.left} to ${box.right}`);
    if (c.scrollWidth > c.clientWidth + 1) bad.push(`"${c.textContent}" scrolls sideways`);
  });
  return bad;
}"""


@pytest.mark.parametrize("width", [320, 390, 768, 1280])
def test_the_deadline_page_and_the_warning_lines_fit_with_no_horizontal_scroll(width):
    with browser_page(width) as pg:
        for name, html in edge_pages().items():
            pg.set_content(html)
            for theme in ("light", "dark"):
                pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                assert pg.evaluate(EDGE_FIT, width) == [], (name, width, theme)
                assert pg.evaluate("document.documentElement.scrollWidth") <= width, (name, width, theme)
                if name == "warnings":
                    assert pg.evaluate(FIT, width) == [], (name, width, theme)


@pytest.mark.parametrize("width", [320, 390, 768, 1280])
def test_the_deadline_page_and_the_warning_lines_are_4_5_to_1_or_more_in_light_and_dark_mode(width):
    with browser_page(width) as pg:
        for name, html in edge_pages().items():
            pg.set_content(html)
            for theme in ("light", "dark"):
                pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                assert pg.evaluate(CONTRAST) == [], (name, width, theme)


def test_the_trade_pages_have_the_icon_links_and_the_preview_tags():
    """#166: the head of the Trades page and of the deadline page has publish.page_meta()."""
    assert site.page_meta("trade", "Trades") in render()
    assert site.page_meta("trade", "Trades") in page.render_deadline(CFG, MADE, PAST)


def test_a_player_name_opens_the_player_modal_and_a_name_in_the_builder_does_not_pick_the_player(modal_site):
    """#186: each name of the suggestions and of the builder tables is a link that opens the player modal."""
    pg = modal_site.open("trade", render_builder())
    modal_site.check_modal()
    box = pg.locator(f'#pk-give input[aria-label="Give {GUARD.name}"]')
    checked = box.is_checked()
    pg.locator(f'#pk-give a.lab-pname[data-player="{profile.slug(GUARD.name)}"]').click()
    pg.locator("#lab-pmodal").wait_for(state="visible")
    assert box.is_checked() == checked  # the click opens the modal and does not pick the player
    assert "lab-pmodal" not in page.render_deadline(CFG, MADE, DEADLINE)


def test_the_fit_note_says_fits_or_conflict_with_the_starts_and_the_lost_starts():
    """2026-11-13: the note under the players you get."""
    fits = trade(WING, EVEN, (28, 27, 27), 0.0, starts=10, games=10)
    assert page.fit_note(fits) == '<small class="fit ok">Fits: starts 10 of 10</small>'
    bad = replace(fits, lost=(("Ajay Mitchell", 2),))
    assert page.fit_note(bad) == '<small class="fit cf">Conflict: starts 10 of 10 · Ajay Mitchell −2</small>'
    assert page.fit_note(replace(fits, starts=8)).startswith('<small class="fit cf">Conflict:')
    assert page.fit_note(replace(fits, after=(27, 27, 26))).startswith('<small class="fit cf">Conflict:')
    assert "Conflict: starts 20 of 21 · Quiet Bench Man −2" in desk_blocks(render())[GUARD.name]


def test_a_click_on_a_2_for_1_deal_gives_the_same_drop_in_the_builder():
    """#329: the deal and the builder use one rule for the player that the other team drops."""
    with browser_page() as pg:
        pg.set_content(render_builder())
        pg.locator('#sg-desk tr[data-k="0"] button.ld').click()
        assert pg.locator("#pk-give input:checked").count() == 2 and pg.locator("#pk-get input:checked").count() == 1
        assert pg.locator("#open-me").text_content() == "1 open roster spot: a free agent can fill it."
        assert pg.locator("#drop-them").text_content().startswith("Rival Squad drops Rival Low Man")


def test_the_il_cut_line_names_the_players_to_cut_and_no_cut_gives_no_line():
    cfg = {"league": {"roster_spots": 10}}
    assert page.cut_block((), cfg) == ""
    line = page.cut_block(("Coby White", "Ajay Mitchell"), cfg)
    assert 'id="il-cut"' in line and "you must cut: Coby White, Ajay Mitchell." in line
