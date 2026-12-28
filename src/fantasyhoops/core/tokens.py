"""The design tokens of the site: the Card Back colors and the Archivo font (#117).

This module is the one source of the site colors. Each page of the site puts HEAD in its <head>.
Each color token has a light value (white stock) and a dark value (navy card back).
The dark values follow prefers-color-scheme. The attribute data-theme="light" or "dark" on <html> overrides
the system theme. A script in HEAD sets that attribute from localStorage before the first paint.
Each page loads the font from fonts/archivo-latin.woff2 next to the page. copy_font() writes that file.
Letters such as č, ć, ņ and š come from fonts/archivo-latin-ext.woff2 (#211). A page loads that file only when it has such a letter.
The font is Archivo (Omnibus-Type), under the SIL Open Font License 1.1. Each copy of the font has OFL.txt next to it.
"""

import shutil
from pathlib import Path

FONT = Path(__file__).parent / "fonts" / "archivo-latin.woff2"
LICENSE = FONT.with_name("OFL.txt")  # the OFL text with the Archivo copyright. It goes with each copy of the font.
FONT_HREF = "fonts/archivo-latin.woff2"  # the font file, relative to each page
FONT_EXT = FONT.with_name("archivo-latin-ext.woff2")  # the Latin Extended letters, such as the č of Dončić (#211)
FONT_EXT_HREF = "fonts/archivo-latin-ext.woff2"
FONTS = (FONT, FONT_EXT)  # the font files that go in each fonts/ folder, with LICENSE
# The letters of FONT_EXT: the Latin Extended range of Google Fonts, the source of both files (Archivo v25).
LATIN_EXT_RANGE = (
    "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, "
    "U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF"
)
THEME_KEY = "lab-theme"  # the localStorage key of the theme choice: "light" or "dark". No key: the system theme.

# Light: white coated stock with royal-blue and card-red ink.
LIGHT = {
    "lab-stock": "#ffffff",  # the page ground
    "lab-ink": "#14171c",  # the text
    "lab-mute": "#5b6270",  # the secondary text
    "lab-base": "#9aa2b0",  # a bar of the Value chart at normal shooting (#281)
    "lab-rule": "#e7e9ee",  # the row rules
    "lab-blue": "#1d4f91",  # the menu ground and the solid blocks
    "lab-blue-deep": "#163f75",  # the hover of a menu item
    "lab-on-blue": "#ffffff",  # text on lab-blue
    "lab-red": "#c8102e",  # alerts, IL and lost starts
    "lab-on-red": "#ffffff",  # text on lab-red
    "lab-green": "#17743a",  # a lead in the matchup table of the adds page (#144). 5.2:1 or more on zebra.
    "lab-hot": "#cc1f2d",  # running hot: actual above expected (#279). 4.5:1 or more on lab-stock.
    "lab-cold": "#1273c4",  # running cold: actual below expected (#279). 4.5:1 or more on lab-stock.
    "lab-q1": "#1fa090",  # quarter 1 of the rotation lanes (#280), and a game well above his recent games (#318)
    "lab-amber": "#c27c0e",  # a game well below his recent games (#318). Not hot or cold: no red and no blue.
    "lab-q2": "#8572cc",
    "lab-q3": "#ad8f1c",
    "lab-q4": "#a4589a",
    "mark": "#1d4f91",  # the rules, the headings, the selected or sorted state and the links
    "zebra": "#eff3f8",  # every second table row, and table heads
    "qcol": "#e0e8f4",  # a shaded cell: a started game or a quality day
    "qcol-z": "#dae3f1",  # a shaded cell on a zebra row. lab-red on it is 4.5:1 or more (#115).
    "vrule": "#d2d9e4",  # the vertical rules between table sections
    "lamp-off": "#6f7889",  # a mark that is off
    "lab-scrim": "rgb(8 16 32 / .5)",  # the shade behind the open menu on a phone
}

# Dark: a deep navy card back with white ink.
DARK = {
    "lab-stock": "#0e1a2e",
    "lab-ink": "#eef2f8",
    "lab-mute": "#a7b2c4",
    "lab-base": "#7d8eab",
    "lab-rule": "#23334d",
    "lab-blue": "#16305a",
    "lab-blue-deep": "#1f3f73",
    "lab-on-blue": "#ffffff",
    "lab-red": "#ff7d8d",  # 4.5:1 or more on qcol-z (#115)
    "lab-on-red": "#0e1a2e",
    "lab-green": "#6fd08c",  # 8:1 or more on zebra
    "lab-hot": "#ee5a5f",
    "lab-cold": "#3d93e6",
    "lab-q1": "#0f9a89",
    "lab-amber": "#f0a531",
    "lab-q2": "#8a78d6",
    "lab-q3": "#a88a1c",
    "lab-q4": "#a4559a",
    "mark": "#8fb3ff",
    "zebra": "#142540",
    "qcol": "#1c3254",
    "qcol-z": "#223a60",
    "vrule": "#2e4264",
    "lamp-off": "#7d8eab",
    "lab-scrim": "rgb(8 16 32 / .5)",
}


# The colors of the Schedule Skyline (#235, DESIGN.md "Poster mode"), for core/skyline_svg.py only. They are not in
# LIGHT and DARK, because no site page uses them as CSS custom properties. The light values come from the v6 mock.
SKYLINE_LIGHT = {
    "sky-hatch": "#e0e0e0",  # the ground of the hatch of a no-game day
    "sky-hatch-line": "#ababab",  # the stripes of that hatch, at 135°
    "sky-stripe": "rgb(29 79 145 / .16)",  # the anchor stripe: lab-blue at 16%
    "sky-dim": "#edf1f7",  # the skyline blocks of the other nights in a week with an anchor night
    "sky-grid": "#f6f7f9",  # the ground of the ladder grid
}
SKYLINE_DARK = {
    "sky-hatch": "#24344f",
    "sky-hatch-line": "#3d5276",
    "sky-stripe": "rgb(143 179 255 / .16)",  # mark at 16%
    "sky-dim": "#17294a",
    "sky-grid": "#12213a",
}

# The chart sizes of the DESIGN.md "Charts" section (#185). core/chart.py writes them as CSS custom properties and
# gives the marker sizes to its SVG helpers. All values are in px, except the opacities and the font weights.
CHART_STROKES = {
    "hero": 2,  # the hero line, the median of a box plot and the expected value of a category
    "ring": 2,  # the lab-stock ring around a hero dot
    "halo": 3,  # the lab-stock edge of a foul number and of a label on a Value bar, and the slash of a capped bar
    "stem": 3,  # the stem of a luck strip, from expected to the dot
    "lost": 1.5,  # the outline of the value that cold shooting lost
    "second": 1.25,  # the secondary line, a box and a whisker
    "rule": 1,  # a reference line, a category track and the crosshair
    "empty": 1.5,  # the dashed box of a chart with no data
}
CHART_MARKERS = {
    "game": 3.5,  # the radius of a game dot
    "outlier": 2.5,  # the radius of an outlier game of a box plot
    "hero": 4,  # the radius of the hero dot of a trend chart
    "now": 5,  # the radius of the hero dot of a category row
    "avg": 6,  # the radius of the average of a box plot and of the dot of a luck strip
}
CHART_OPACITIES = {
    "second": 0.8,  # the secondary line
    "game": 0.9,  # a game dot: 3:1 or more on lab-stock and on zebra in both themes (#185)
    "use": 0.35,  # a usage bar of the Value chart
    "faint": 0.35,  # the garbage time of a minutes column
    "late": 0.32,  # the 4th quarter and OT of a minutes column (#318)
    "one": 0.1,  # the Luck zone from 1 to 2 SD. The zones do not overlap.
    "two": 0.21,  # the Luck zone from 2 to 2.5 SD
    "far": 0.34,  # the Luck zone above 2.5 SD
}
# The font sizes of the chart text. 10px (a foul number) and 10.5px are outside the type ramp. "value", "pct" and "cat"
# are the numbers, the percentile and the name of a category row. "trend" is the text of the minutes and usage trend
# (#318), 13px or more on a phone.
CHART_TEXT = {"foul": 10, "small": 10.5, "label": 11, "value": 12, "trend": 13, "pct": 14, "cat": 18}
CHART_WEIGHTS = {"small": 400, "label": 700, "exit": 800, "trouble": 900}  # the font weights of the chart text
# The opacities of the Schedule Skyline (#235): a zero-gain rung and its team chips.
SKYLINE_OPACITIES = {"quiet": 0.45, "quiet-chip": 0.55, "tick": 0.5}


def _declarations(colors, scheme):
    return " ".join(f"--{name}: {value};" for name, value in colors.items()) + f" color-scheme: {scheme};"


TOKENS = f"""@font-face {{
  font-family: Archivo; font-style: normal; font-weight: 400 900; font-stretch: 62% 125%; font-display: swap;
  src: url({FONT_HREF}) format("woff2");
}}
@font-face {{
  font-family: Archivo; font-style: normal; font-weight: 400 900; font-stretch: 62% 125%; font-display: swap;
  src: url({FONT_EXT_HREF}) format("woff2");
  unicode-range: {LATIN_EXT_RANGE};
}}
:root {{
  {_declarations(LIGHT, "light")}
  --lab-face: Archivo, "Arial Narrow", system-ui, sans-serif;
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{ {_declarations(DARK, "dark")} }}
}}
:root[data-theme="dark"] {{ {_declarations(DARK, "dark")} }}
::selection {{ background: var(--lab-blue); color: var(--lab-on-blue); }}"""

# The saved theme goes on <html> before the first paint, so that the page does not show the wrong theme.
THEME_SCRIPT = (
    f'try {{ const t = localStorage.getItem("{THEME_KEY}"); '
    'if (t === "light" || t === "dark") document.documentElement.dataset.theme = t; } catch (e) {}'
)

HEAD = (
    f"<script>{THEME_SCRIPT}</script>\n"
    f'<link rel="preload" href="{FONT_HREF}" as="font" type="font/woff2" crossorigin>\n'
    f"<style>\n{TOKENS}\n</style>"
)


def copy_font(folder):
    """Copy the font files (FONTS) and their license (OFL.txt) to folder/fonts/, where the pages in folder load the font.

    Return the path of the copy of the Latin font file.
    """
    target = Path(folder) / FONT_HREF
    target.parent.mkdir(parents=True, exist_ok=True)
    for font in FONTS:
        shutil.copyfile(font, target.with_name(font.name))
    shutil.copyfile(LICENSE, target.with_name(LICENSE.name))
    return target


# The team bands of the roster page (#120): the primary color of each NBA team, by the ESPN code of data/schedule.csv.
# The colors are data about the teams, not a part of the site palette. team_ink() gives the text color on each band.
TEAM_COLORS = {
    "ATL": "#c8102e",
    "BKN": "#000000",
    "BOS": "#007a33",
    "CHA": "#00788c",
    "CHI": "#ce1141",
    "CLE": "#860038",
    "DAL": "#00538c",
    "DEN": "#0e2240",
    "DET": "#1d42ba",
    "GS": "#1d428a",
    "HOU": "#ce1141",
    "IND": "#002d62",
    "LAC": "#c8102e",
    "LAL": "#552583",
    "MEM": "#5d76a9",
    "MIA": "#98002e",
    "MIL": "#00471b",
    "MIN": "#0c2340",
    "NO": "#0c2340",
    "NY": "#006bb6",
    "OKC": "#007ac1",
    "ORL": "#0077c0",
    "PHI": "#006bb6",
    "PHX": "#1d1160",
    "POR": "#000000",  # the Blazers red (#e03a3e) has less than 4.5:1 with white and with the ink
    "SA": "#000000",
    "SAC": "#5a2d81",
    "TOR": "#ce1141",
    "UTAH": "#002b5c",
    "WSH": "#002b5c",
}


def _luminance(color):
    """The WCAG relative luminance of a color "#rrggbb"."""
    rgb = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    """The WCAG contrast ratio of two colors "#rrggbb", for example 4.5."""
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def team_ink(color):
    """The text color on a team band: white (lab-on-blue) if it has 4.5:1 or more on the band, else the light ink."""
    white, ink = LIGHT["lab-on-blue"], LIGHT["lab-ink"]
    return white if contrast(color, white) >= 4.5 else ink
