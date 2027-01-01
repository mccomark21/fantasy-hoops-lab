---
name: Fantasy Hoops Lab
description: Analysis pages for one Yahoo fantasy basketball league. Card Back identity, approved 2026-10-28 (#117).
colors:
  # Light theme (white stock). The dark values are in the Colors section and in src/fantasyhoops/core/tokens.py.
  lab-stock: "#ffffff"
  lab-ink: "#14171c"
  lab-mute: "#5b6270"
  lab-base: "#9aa2b0"
  lab-rule: "#e7e9ee"
  lab-blue: "#1d4f91"
  lab-blue-deep: "#163f75"
  lab-on-blue: "#ffffff"
  lab-red: "#c8102e"
  lab-on-red: "#ffffff"
  lab-green: "#17743a"
  lab-hot: "#cc1f2d"
  lab-cold: "#1273c4"
  lab-q1: "#1fa090"
  lab-amber: "#c27c0e"
  lab-q2: "#8572cc"
  lab-q3: "#ad8f1c"
  lab-q4: "#a4589a"
  mark: "#1d4f91"
  zebra: "#eff3f8"
  qcol: "#e0e8f4"
  qcol-z: "#dae3f1"
  vrule: "#d2d9e4"
  lamp-off: "#6f7889"
typography:
  display:
    fontFamily: "Archivo, Arial Narrow, system-ui, sans-serif"
    fontSize: "clamp(30px, 4vw, 44px)"
    fontWeight: 900
    fontStretch: "66%"
    lineHeight: 0.9
    textTransform: "uppercase"
  section:
    fontFamily: "Archivo, Arial Narrow, system-ui, sans-serif"
    fontSize: "19px"
    fontWeight: 900
    fontStretch: "75%"
    lineHeight: 1.1
    textTransform: "uppercase"
  body:
    fontFamily: "Archivo, Arial Narrow, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.4
  data:
    fontFamily: "Archivo, Arial Narrow, system-ui, sans-serif"
    fontSize: "12-13px"
    fontWeight: 400
    fontFeature: "tnum"
  label:
    fontFamily: "Archivo, Arial Narrow, system-ui, sans-serif"
    fontSize: "11-12px"
    fontWeight: 800
rounded:
  none: "0"
spacing:
  xs: "4px"
  sm: "6px"
  md: "8px"
  lg: "16px"
  xl: "28px"
components:
  menu:
    backgroundColor: "{colors.lab-blue}"
    textColor: "{colors.lab-on-blue}"
    width: "216px"
  menu-current:
    backgroundColor: "{colors.lab-stock}"
    textColor: "{colors.lab-ink}"
    marker: "{colors.lab-red}"
  chip:
    backgroundColor: "{colors.lab-stock}"
    textColor: "{colors.lab-ink}"
    border: "1.5px solid {colors.lamp-off}"
    rounded: "{rounded.none}"
  chip-selected:
    backgroundColor: "{colors.mark}"
    textColor: "{colors.lab-stock}"
    rounded: "{rounded.none}"
  flag:
    textColor: "{colors.lab-ink}"
    border: "1.5px solid {colors.lab-ink}"
  flag-status:
    backgroundColor: "{colors.lab-red}"
    textColor: "{colors.lab-on-red}"
---

# Design System: Fantasy Hoops Lab

## Overview

**Creative North Star: "The Tailored Box Score"**, in the form **Card Back**.

Each page reads like the back of a basketball card: white coated stock, royal-blue ink for the rules and the headings, and card red for alerts. The print is flat two-ink offset color, with no gradients and no shadows. In the dark theme, the stock turns to a deep navy card back with white ink. The owner approved this identity on 2026-10-28 (#117). The approved sample is `.impeccable/review/sample-index.html`.

**Key Characteristics:**
- One token source: `src/fantasyhoops/core/tokens.py`. Pages hold no literal colors.
- One family, Archivo, self-hosted next to each page in `fonts/`. Heavy condensed caps for names and headings. A sturdy grotesk with tabular figures for data.
- A royal-blue side menu on a desktop. A top bar with a drawer on a phone.
- Square corners. Rules, not boxes or shadows, give the page its structure.
- Light and dark themes follow `prefers-color-scheme`. The Auto, Light and Dark switch in the menu sets `data-theme` on `<html>` and keeps the choice in `localStorage`.
- One scoped mode, Poster, for hero graphics and shareable images only. The Box Score rules stay for tables and working UI. See [Poster mode](#poster-mode).

## Colors

`core/tokens.py` holds each token with a light value and a dark value. `core/publish.py` (the menu), `core/home.py` (the Home page) and `adds/page.py` use only `var(--...)`. The adds page gives some tokens short names (`--fg`, `--muted`, `--q`), but it defines no colors.

| Token | Light | Dark | Job |
| --- | --- | --- | --- |
| `lab-stock` | `#ffffff` | `#0e1a2e` | The page ground. |
| `lab-ink` | `#14171c` | `#eef2f8` | Text. The "fit" square and the flags. |
| `lab-mute` | `#5b6270` | `#a7b2c4` | Secondary text. |
| `lab-base` | `#9aa2b0` | `#7d8eab` | A bar of the Value chart at normal shooting (#281). |
| `lab-rule` | `#e7e9ee` | `#23334d` | Row rules. |
| `lab-blue` | `#1d4f91` | `#16305a` | The menu ground. |
| `lab-blue-deep` | `#163f75` | `#1f3f73` | The hover of a menu item. |
| `lab-on-blue` | `#ffffff` | `#ffffff` | Text on the menu. |
| `lab-red` | `#c8102e` | `#ff7d8d` | Alerts: warnings, injury status, back-to-back marks, the current-page marker, a deficit in the matchup table. |
| `lab-on-red` | `#ffffff` | `#0e1a2e` | Text on `lab-red`. |
| `lab-green` | `#17743a` | `#6fd08c` | A lead in the matchup table of the adds page (#144). |
| `lab-hot` | `#cc1f2d` | `#ee5a5f` | Running hot: actual above expected, on the player card (#279). |
| `lab-cold` | `#1273c4` | `#3d93e6` | Running cold: actual below expected, on the player card (#279). |
| `lab-q1` / `lab-q2` / `lab-q3` / `lab-q4` | `#1fa090` / `#8572cc` / `#ad8f1c` / `#a4589a` | `#0f9a89` / `#8a78d6` / `#a88a1c` / `#a4559a` | The quarter colors of the rotation lanes (#280). #318 removed the lanes. `lab-q1` now marks a game well above his recent games (#318). Use them only for bars and keys, not for text. |
| `lab-amber` | `#c27c0e` | `#f0a531` | A game well below his recent games, on the minutes and usage trend (#318). 3:1 or more on `lab-stock` and `zebra`. Use it only for bars and keys, not for text. |
| `mark` | `#1d4f91` | `#8fb3ff` | Heading rules, the page title, links, and the selected or sorted state. |
| `zebra` | `#eff3f8` | `#142540` | Every second table row. |
| `qcol` / `qcol-z` | `#e0e8f4` / `#dae3f1` | `#1c3254` / `#223a60` | A shaded cell: a quality day or a started game on the Roster page. `-z` is the shade on a zebra row. |
| `vrule` | `#d2d9e4` | `#2e4264` | Vertical rules between table sections. |
| `lamp-off` | `#6f7889` | `#7d8eab` | Chip borders and marks that are off. |
| `lab-scrim` | `rgb(8 16 32 / .5)` | same | The shade behind the open drawer. |

All small text is at least 4.5:1 in both themes. The back-to-back mark is `lab-red` on `qcol-z`: 4.55:1 in light and 4.65:1 in dark (#115). `lamp-off` on `lab-stock` is 4.45:1, so use it only for borders and marks, not for text.

### Named Rules
**The One Source Rule.** A new color goes into `core/tokens.py` with a light value and a dark value. A page never writes a hex value.

**The Text Accent Rule.** As text color, `mark` shows only the page title, links, the heads of the Roster-look tables, and the selected or sorted state. Pressed chips are a solid `mark` block. The sorted column and the selected day have `mark` text and a 3px `mark` bar under the header. Other marks (the fit square, the FA?, MIN+ and UP flags) use ink. The Schedule Skyline follows Poster mode (#236).

**The Red Is Alert Rule.** `lab-red` marks only something that needs attention. It is never a decoration. A category that you trail in the matchup needs attention, so its margin is `lab-red`.

**The Green Is Lead Rule.** `lab-green` marks only a category that you lead in the matchup table. It is text only. On `zebra`, it is 5.2:1 in light and 8.1:1 in dark.

**The Hot and Cold Rule.** On the player card, `lab-hot` (red) marks actual above expected. `lab-cold` (blue) marks actual below expected. Gray marks a result near expected. A word, a sign or a position also shows the direction. Do not use `lab-red` or `lab-green` for hot and cold.

**The Trend Color Rule.** On the minutes and usage trend of the player card (#318), `lab-q1` (green) with ▲ marks a game 1.5 SD or more above his baseline. `lab-amber` with ▼ marks a game 1.5 SD or more below. A trend is not luck, so it never uses `lab-hot` or `lab-cold`. The arrow also shows the direction, because the two colors have almost the same lightness.

**The Neutral Signal Rule.** Each signal chip of the player card (Minutes, Projection gap, Consistency) is neutral, not red, also in its warning form. The ▼ and the text show the warning (#279).

## Typography

**Font:** Archivo (Omnibus-Type, SIL Open Font License 1.1). Two variable files from Google Fonts (Archivo v25), each with the weights 400 to 900 and the widths 62% to 125%. `archivo-latin.woff2` holds the Latin letters. `archivo-latin-ext.woff2` holds the Latin Extended letters, such as the č and ć of Dončić (#211). A `unicode-range` loads the second file only on a page with such a letter. The fallback is Arial Narrow, then system-ui.

### Hierarchy
- **Display** (900, width 66%, uppercase, 30–44px): the page title, with a 3px `mark` rule below it.
- **Section** (900, width 75%, uppercase, 19px): h2, with a 2px `mark` rule below it.
- **Body** (400, 14px, line-height 1.4).
- **Data** (400, 12–13px, tabular figures). Totals use 800.
- **Label** (800, 11–12px): table heads and filter labels. Not uppercase and not letter-spaced.
- **Stat** (900, width 75%, 24px value, with a 12px muted label above it).

### Named Rules
**The Tabular Rule.** All numbers use `font-variant-numeric: tabular-nums`.

## Layout

- The side menu is 216px wide and fixed at the left at 900px and wider. The main area starts at its right edge.
- Below 900px, the menu is a drawer. A 48px blue bar at the top holds the site name and a Menu button. The drawer moves the focus to its Close button, closes on Escape and on the scrim, and makes the page behind it inert.
- The adds page body is 720px wide at most, with 28px side padding (16px below 600px). The Schedule Skyline of the adds page is the exception (#236): from 1210px, its desktop layout is up to 1080px wide, wider than the body, so that its text of 13 SVG units is 11px or more. Below 1210px, the page shows the 2 phone panels, 520px wide at most. The Home page body is 1000px wide at most. Below 1100px, each page row and the About section go to one column.
- The free-agent table shows its wide columns at 600px and wider.

## Elevation & Depth

The system is flat. No surface has a shadow. Zebra rows, shaded cells and rules show the structure.

## Shapes

All corners are square: chips, flags, the theme switch, the menu buttons and the status tag.

## Components

### Site menu
- **Desktop:** a `lab-blue` panel with the site name in condensed caps, the league line, the items Home, Roster, Adds plan, Free agents and Trades, and the theme switch at the bottom.
- **Current page:** a `lab-stock` row with ink text and a 9px `lab-red` square.
- **Theme switch:** three square buttons, Auto, Light and Dark, with `aria-pressed`. The pressed button is `lab-stock` with ink text. A script in `<head>` applies the saved choice before the first paint.

### Chips
- **Style:** a square button with a 1.5px `lamp-off` border on `lab-stock`. A second line in small muted text can show a count.
- **Selected:** a solid `mark` fill with `lab-stock` text (`aria-pressed="true"`).
- **Empty:** a day chip with no open slot has a dashed border and muted text. When it is selected, it keeps the dashed border and has the `mark` fill with `lab-stock` text, as the other selected chips (#115).

### Stats
- **Style:** no box. Each stat is a muted 12px label above a 24px condensed value. A 1px rule separates the stats.

### Flags
- **Style:** a square tag with a 1.5px ink border and 11px bold ink text (FA?, MIN+, UP). The next-week flag is solid ink with stock text. The status flag (for example, Q or O) is solid `lab-red` with `lab-on-red` text.

### Tables
- **Style:** full width, collapsed borders, 1px `lab-rule` row rules, zebra rows, and a 2px `mark` rule under the head.
- **Roster look (#143):** the Roster table of the Roster page, the examples of the Home page, and the free-agent table and the waiver table of the adds page, use the class `lab-t`. `publish.TABLE_STYLE` in `core/publish.py` is the one source of its CSS. The head has 11px bold `mark` text. The first column is the team band: the color of the NBA team (`tokens.TEAM_COLORS`) with text at 4.5:1 or more (`publish.band_style()`). The player cell has the name in heavy condensed caps (20px, 18px below 900px) and a 12px muted line below it.
- **Wide tables (2026-11-30):** a `lab-t` table with a varied column count, such as the free-agent table in a 14-day week, goes in `publish.scroll_table()`. The table scrolls sideways in its box, and the page does not. The player cell keeps 120px.
- **Sorted column and selected day:** a 3px `mark` bar under the header. The sorted column also has an arrow (▼). Cells of a selected day have a 12% `mark` tint.

### Matchup table
- **Style:** the matchup section of the adds page (#144), below the Schedule Skyline (#236). One column for each category and the rows You, Opp, Margin and Weight, in a fixed layout that fits 320px.
- **Margin:** ink for a close margin, `lab-green` for a lead, `lab-red` for a deficit. A large margin is bold (800). The sign stays.
- **Weight:** 1.00 in bold ink. Lower weights step to a 50% mix of ink and `lab-mute`, then to `lab-mute`.
- **Key:** a line under the table shows each look.
- **Rules (#190):** no zebra rows. A 1px `lab-rule` rule under the head, not the 2px `mark` rule of the Tables style.

### Schedule Skyline on the adds page (signature component)
- **Style:** the team plan of the adds page (#236). It replaces the week grid of #140. It is a poster: see [Poster mode](#poster-mode). `core/skyline_svg.py` draws it.
- **Layout:** from 1210px, the desktop layout (the days from left to right), up to 1080px wide. All its text is 13 SVG units or more: 11px or more on the screen. Below 1210px, the 2 phone panels (the days from top to bottom), 520px wide at most.
- **Ladder:** one rung for each number of adds, 1 to 4. A rung is one row of legs with no overlap. A leg runs from an add day to the day before the next add day of the rung.
- **Long week:** a 14-day week shows 2 Skylines, one above the other, each with a date line. Both halves show the same rung totals.
- **Leg link:** hover: a 2px ink frame on the leg box. Focus: a 2px ink outline and a 4px ink frame.
- **Theme:** the page holds a light copy and a dark copy of each drawing. The CSS shows the copy of the current theme.

### Charts
- **Source:** the "After + tooltips" look of `.impeccable/review/players-sample.html`. The owner approved the After marks on 2026-10-29, then its tooltips and label placement. The Before look of that file is not a rule. The reasons are in `docs/wiki/player-profile-design-2026-10-29.md`. On 2026-12-06, the owner approved the box plots and the Luck zones (#274), then the rotation lanes (#280). On 2026-12-07, the owner chose "Spread and expected": one chart for the box plots and the luck.
- **Canvas:** an SVG with a 580px viewBox that scales to the width of its panel. The category chart draws at the real width of its panel. All chart text has tabular figures.
- **Panel head:** the h2 of a chart panel has a 1px `mark` rule below it, not 2px.
- **No gridlines:** a value axis shows tick labels only, with about 4 ticks. A category row shows 0 and the end of its scale.
- **No frames:** no axis lines, no plot border and no box around the plot.
- **No legends:** a direct label names each mark. A trend chart shows the date under each game, with no opponent line.

#### Marks
| Mark | Look | Tokens |
| --- | --- | --- |
| Hero line (the 3-game average) | 2px stroke, round joins and caps | `mark` |
| Hero dot (the last hero point) | 4px radius. A 2px `lab-stock` ring around it. | `mark`, `lab-stock` |
| Secondary line | 1.25px stroke, 80% opacity, round joins | `lamp-off` |
| Game dot | 3.5px radius, 90% opacity, no stroke. 3:1 or more on `lab-stock` and `zebra` in both themes (#185). | `lamp-off` |
| Tier bar (#281) | 18px wide, 13px on a phone. Solid: normal shooting. Hot part: 25% to 90% opacity. Cold part: 10% to 38% opacity with a 1.5px outline. An arrow in a part of 12px or more. | `lab-base`, `lab-hot`, `lab-cold` |
| Tick of a tier bar | 2px stroke, 2px wider than the bar on each side | `lab-ink` |
| Tier line | 1px stroke. Top 30: 1.25px. | `vrule`, `lamp-off` |
| Average of the last 5 games | 1px stroke, dashed (5px, 3px gap). | `lab-ink` |
| Minutes column (#318) | 18px wide, 14px on a phone, at most 66% of its slot. Over the Value game of the same date. Shaded top: the 4th quarter and OT at 32% `lab-ink`. Faint top: garbage time at 35% opacity. | `lab-base`, `lab-q1`, `lab-amber` |
| Usage bar (#318) | the width and the x of the tier bar of its game. Under 15 minutes: 35% `lamp-off`, no color. | `lab-base`, `lab-q1`, `lab-amber`, `lamp-off` |
| Trend baseline (#318) | a stepped line, 1px, dashed (4px, 3px gap), one flat step for each game. A DNP slot ends the step. | `lab-ink` |
| Trend shade (#318) | the baseline ± 1.5 SD, one slot wide for each game. A column outside it has a color. | `zebra` |
| Close game under a column | a 6px square, 1px stroke. Filled: he closed it. | `lab-ink` |
| Normal-range band | a filled rect across the plot | `zebra` |
| Reference line (replacement, top-30 level) | 1px stroke | `lab-rule` |
| Category track | 1px stroke | `lab-rule` |
| Box and whiskers | a 22px box, 1.25px strokes | `lamp-off`, `lab-rule` |
| Average of a box plot | 6px radius. A 2px `lab-stock` ring around it. A 1px line goes down to the expected value. | `lab-ink`, `lab-stock` |
| Expected value of a category | a 14px tick, 2px stroke | `lamp-off` |
| Luck bar, from the expected value to the average | 8px high. Within 1 SD: gray. | `lab-hot`, `lab-cold`, `lab-base` |
| Percentile bar of a category | 6px high, 62px wide, 44px on a phone | `lab-base` on `lab-rule` |
| Median | 2px stroke, the height of the box | `lab-ink` |
| Outlier game | 2.5px radius | `lamp-off` |
| Luck zones | 18px high. 1 to 2 SD: 10% opacity. 2 to 2.5 SD: 21%. More: 34%. A 1px gap between zones. Within 1 SD: solid. | `lab-hot`, `lab-cold`, `lab-rule` |
| Luck dot and stem | 6px radius with a 2px `lab-stock` ring. 3px stem from the expected line. | `lab-hot`, `lab-cold`, `lab-mute` |

- **Normal-range band:** the band has the label "normal range <low>–<high>" inside it.
- **Reference lines:** each line has its name as an end label at the right.
- **Tier bars:** one for each of the last 10 games. "hot" or "cold" names the large effects, on a 3px `lab-stock` halo. Above the cap, a `lab-stock` slash cuts the bar, and the label has the rank of the game. Red means only hot in this panel.
- **Minutes and usage trend (#318):** one slot for each of his last 10 games, the oldest at the left, and one empty slot with "DNP" for each run of DNPs. The Role columns and the Value usage bars use the same slots, so a minutes column sits over the usage bar of its game. The minutes scale is 0 to 48 (more for an OT game), with 1px `vrule` lines at 12, 24, 36 and 48. These lines are an exception to "No gridlines". The minutes and the usage of each game are under it, bold when it has a color. A panel less than 500px wide gets its own drawing at its real width, so the text keeps its size.
- **Category rows:** one row per category, 92px high, with a 1px `lab-rule` line above it. The left column has the category name, the percentile with its bar, and the punt weight (×0.70). The middle has the box plot, with "average ± SD" above it and the expected value below it. The right column has the luck strip in SD, with the difference per game below it. The labels "◀ cold" and "hot ▶" and the words "hot" and "cold" name the two sides, so color is not the only sign.
- **Category chart on a phone:** a panel less than 480px wide has narrower side columns and the label "exp." in place of "expected".

#### Label placement
The chart keeps a box around each mark, line and placed label. A new label goes only where its box touches none of them. The plot edges stop a label 2px inside the plot, so no label touches the tick labels, the dates or the end labels.

1. **End labels:** the end labels of the hero line, the secondary line and the reference lines sit 8px right of the plot, at the height of the end of each line. When two labels are less than 13px apart, the chart moves both of them apart by the same amount until the gap is 13px. The labels stay between 4px below the top and 4px above the bottom of the plot.
2. **Tier bar labels:** a label goes 5px above its bar, or below a bar that is below replacement. The bars above the cap go first, then the largest effects. A label with no room loses its word. If it still has no room, the chart draws no label. The tier labels keep a 12px gap.
3. **Expected value label:** the label goes 6px from the luck bar, on the side of the expected value. If it has no room there, it goes on the other side.
4. **Band label:** the chart tries the 4 corners inside the band, 4px from the edges, in this order: bottom-left, top-left, bottom-right, top-right. It uses the first clear corner. If no corner is clear, the band has no label.

#### Tooltips
- **Card:** one shared card per page, fixed to the viewport. It is 168–260px wide, with a `lab-stock` ground, a 1px `lamp-off` border, 7px 10px 8px padding and 12px text with tabular figures.
- **Line order:**
  1. The context line: 11px `lab-mute`, one line, cut with an ellipsis. For a game: "Oct 28 vs SA · start · close game" ("bench" when he did not start).
  2. The key number: 20px, weight 800, width 85%. Next to it, an 11px `lab-mute` label ("min", "level · usage 22%", "± 3.1 a game").
  3. Up to 3 rows (a minutes game: up to 5, a Value game: up to 7, a category: up to 8) below a 1px `lab-rule`: a `lab-mute` name at the left and the value at the right, with a 14px gap. Keep each row short enough for one line. A row that is too long wraps, so no text leaves the card (#324).
- **Rows:** minutes: the average of the 10 before, this game against it, the 4th quarter + OT and garbage time, the last 5 minutes of a close game, Fouls. Value: Value · normal shooting, PTS · 3PM, REB · AST, STL · BLK, Normal PTS · 3PM, the usage with the average of the 10 before, the usage against that average. A game under 15 minutes says "under 15 min". Category: Expected, Luck z · percentile (or "Luck: not ready" and the reason), his chances, Middle half, Low to high, Projection. When the logged games and the tracked games differ, the card also gives the games of each source.
- **Number formats:** minutes "31.4 min" (1 decimal). Value with a sign and 2 decimals ("+1.23", "−0.94", with a true minus sign). Usage "22.0%". Percentile as an ordinal ("62nd"). A missing value is "–". An average that needs more games is "needs 3 games".
- **Edge flip:** the card goes 12px right of the mark, centered on it in height. If it does not fit, it goes 12px left. If neither side fits, it goes 12px above, centered, else 12px below. The card stays 8px inside the viewport. It never covers the mark.
- **Crosshair:** on a trend chart, a 1px `lamp-off` vertical line runs through the game column for the full plot height while the card shows. The category chart has no crosshair. The minutes columns have none.
- **Focus:** each game column and category row is a tab stop. Focus shows the card. A focused chart target gets a 1px `lamp-off` outline. Each target has an aria-label with the full card text and `aria-describedby` on the card.
- **Mouse, tap and close:** a mouse shows the card on enter and hides it on leave. A tap shows the card and keeps it open. A tap outside a target, a scroll or Escape hides it.
- **Corners:** square, as the Shapes rule says. On 2026-10-29, the owner chose square corners over the 3px corners of the sample card.

#### Chart text
| Text | Size | Weight | Token |
| --- | --- | --- | --- |
| Tick labels, end labels of secondary marks and reference lines, band label, dates | 10.5px | 400 | `lab-mute` |
| The hero end label ("3-game 31.4"), per-game values | 11px | 700 | `lab-ink` |
| Category row: the name | 18px, width 75% | 900 | `lab-ink` |
| Category row: the percentile | 14px | 800 | `lab-ink` |
| Category row: "average ± SD", the difference within 1 SD | 12px | 700 | `lab-ink` |
| Category row: scale ends, weights, expected values, "no luck yet" | 11px | 400 | `lab-mute` |
| "hot" and "cold" on a tier bar | 11px | 800 | `lab-hot` or `lab-cold` |
| Foul numbers 1 to 4 | 10px | 400 | `lab-ink` with a 3px `lab-stock` halo |
| Foul numbers 5 and 6 | 11px | 900 | `lab-ink` with a 3px `lab-stock` halo |
| Category row: the difference from 1 SD, "◀ cold" and "hot ▶" | 12px | 800 | `lab-hot` or `lab-cold` |
| Minutes and usage trend: scale labels, numbers, dates, "DNP" (#318) | 13px | 400, 700 for a game with a color and for ▲ ▼ | `lab-mute`, `lab-ink` |
| State line under the chart | 11px | 400, lead words 800 in `lab-ink` | `lab-mute` |

#### Thin data
- **Minutes trend:** one column for each game that he has. A game with fewer than 5 earlier games has no step, no shade and no color. Under 5 games, the state line adds "**Few games:** <n> played. The Minutes signal needs 5."
- **One hero point:** the chart draws the hero dot only, with no line.
- **Under 5 games on the category chart:** no box and no SD. Each game is a small dot. The state line reads "**Too few games for a box:** <n> of 5. Each small dot is a game."
- **A category with no luck yet:** no expected value and no luck strip. The right column says "no luck yet" and "<n> of 40 chances" (or "<n> of 5 games").
- **Value chart:** under 5 games, the head reads "Last 5: needs 5 games". Under 10, the line above the chart reads "**Too few games to compare:** <n> of 10."
- **No data for a chart:** a dashed 1.5px `lamp-off` box with centered `lab-mute` text that says what is missing, for example "No projection: no category ranks."

#### Named Rules
**The One Hero Rule.** Each chart has one hero mark in `mark`: the line or dot that answers the question of the chart. All other data marks use `lamp-off` at a lower weight. The Value chart and the category chart have no `mark` hero. Their marks follow "The Hot and Cold Rule". In the category chart, the average is `lab-ink`, and gray is within 1 SD. The minutes and usage trend has no `mark` hero. Its colors follow "The Trend Color Rule".

**The Ink Only Rule.** A chart has no gridlines, no frames and no legends. Each mark in it is data, a reference line, or a direct label.

**The Thin Data Rule.** A chart that has too few games for a mark does not draw that mark. The state line says how many games the chart has and how many the mark needs.

#### Shared code
`core/tokens.py` holds the chart sizes: `CHART_STROKES`, `CHART_MARKERS`, `CHART_OPACITIES`, `CHART_TEXT` and `CHART_WEIGHTS` (#185). `core/chart.py` writes them as CSS custom properties (`--lab-c-*`) in `CHART_STYLE`. A page gets `CHART_STYLE` when its template has `__CHART_CSS__`. The SVG helpers of `core/chart.py` draw each mark of the "Marks" table with its class. `style_problems()` and `label_overlaps()` check a page.

#### Token gaps
These values have no token in `core/tokens.py` yet. Each chart writes them as literal values today.
- Tooltip sizes: the 20px key number at width 85%, and the 168–260px card width.

## Poster mode

**Scope.** Poster mode applies only to hero graphics and shareable images. Tables and working UI keep the Box Score rules of the sections above. The owner made "Art meets analytics" a product principle on 2026-11-04 (see `PRODUCT.md`). Poster mode is the design side of that principle. A poster keeps the chart rules of the Charts section, such as "The Ink Only Rule" and "The One Hero Rule". "The Named Exception Rule" lists the only exceptions.

The first use is the Schedule Skyline:

- The weekly Bluesky post: a skyline image and a ladder image, each a PNG (see "The Phone Legibility Rule"). The post is team-agnostic.
- The Skyline on the adds page. It replaces the team-plan grid only, and its ladder uses the owner's roster.

**Renderer.** `core/skyline_svg.py` draws the Skyline as SVG (#235). `render()` gives 5 layouts:

- "page": the desktop layout. The skyline is over the ladder, and the days go from left to right.
- "phone-skyline" and "phone-ladder": the 2 panels of the phone page, each shown at 390x780.
- "skyline" and "ladder": the 2 images of the post, each 1080x1350.

The 4 phone and post layouts are tall: the days go from top to bottom, Monday at the top (owner decision of 2026-11-05). `DayAxis` holds the position and the size of each day in all 5 layouts. On a tall axis, a no-game day is 60% of the size of a day with games.

**Source.** The owner approved concept "7C v6" on 2026-11-04. The mock is `.impeccable/mocks/schedule-skyline/schedule-map-compare.html` (key "[", weeks A to E). Git does not track this file. The decisions and the superseded versions are in `docs/wiki/schedule-map-2026-11-04.md`.

### Named Rules
**The Box Score Scope Rule.** Use Box Score for tables and working UI. Use Poster mode only for a hero graphic or a shareable image. A table, a filter or a form on the same page keeps the Box Score rules.

**The Fill the Frame Rule.** The hero fills its frame. It scales to the data of the week, not to the theoretical maximum. Example: the skyline fits the busiest night of the week, not 15 games. Thus the bar heights differ from one week to the next.

**The Scarce Ink Rule.** Ink and words go to what is scarce. A leg with 5 or fewer teams names its teams as team chips. A leg with more teams shows the text "N teams to choose from". The poster always draws a back-to-back as a line between dots. The poster names a back-to-back only when a leg depends on one that 5 or fewer teams have.

**The Team Chip Rule.** Team colors go on team chips only. A team chip is the team abbreviation on the team's primary color from `tokens.TEAM_COLORS`. The chip text passes 4.5:1 (AA). This rule is a scoped exception to two chart rules:

1. "The Ink Only Rule": a chip is a colored mark that is not data, a reference line or a direct label.
2. "The One Hero Rule": a chip is a data mark that is not `mark`, `lamp-off`, `lab-red` or `lab-ink`.

The exception applies to team identity only. Known weak point on 2026-11-04: many team primary colors are navy or red.

**The Named Exception Rule.** A poster follows the chart rules, except for the items in this list:

1. Team chips, for team identity only. See "The Team Chip Rule".
2. The grey calendar grid of the ladder.
3. `mark` accents on three marks only: the anchor stripe or the anchor night column, the "+1" gain tags, and the light-night line.
4. The game dots of a leg: a `mark` ring, or a solid `mark` dot on a light night. The owner added this item on 2026-11-05 (#235).
5. `mark` on 5 more marks of v6: the skyline blocks of a light night in a week with no anchor night, the game count of a light night (and the count next to a short anchor bar), the day head of a light night, the rung gain text ("+1 · buys Fri"), and the label of the light-night line. The owner added this item on 2026-11-05 (#241).

A test of `core/skyline_svg.py` ties each `mark` mark of the renderer to an item of this list. The title word "Skyline" is `mark` as a heading, by the site color roles of `core/tokens.py`.

Any other break of a chart rule needs a new named exception in this list.

**The Phone Legibility Rule.** A poster must be readable at a display width of 390 px. At that width, all text and all marks render at 11 px or more. On a poster 1080 px wide, that is about 30 px or more. When the content does not fit, split it into more images. Do not make the type smaller. Bluesky allows up to 4 images in a post.

Measurements on 2026-11-04 showed the single v6 poster at 4-9 px at 390 px. Thus the Bluesky post splits into a skyline image and a ladder image.

### Layout
- **Title:** "Schedule Skyline" in large Display type. Below it, "Week N · 2026" in small type.
- **Tall layouts:** the skyline has one row for each day, with the bar from left to right. The ladder has one column for each rung, with the rung head on top. The light-night line is vertical, and its label is a key under the title. In a leg, the dots go in a column at the left, and the label and the teams go at the right. A tall leg label gives only the games ("2 GM"): the solid dots show the light-night games. The back-to-back callout is "B2B". A bought game shows the "+1" tag in place of its dot.
- **Two parts:** the night skyline on top and the add ladder below. The day columns of the two parts align.
- **Skyline:** one column for each day of the fantasy week. One block is one NBA game. The skyline counts games per night, not teams.
- **Ladder:** one rung each for 1, 2, 3 and 4 adds through one stream spot. Each rung shows its add count, its game total, its light-night games and the gain over the rung above it ("+1 · buys Thu").
- **Rung rule:** "nested when free". Each rung keeps the legs of the rung above it and splits one leg. If that split loses games, the rung shows the best split instead, with a RE-PLAN tag.

### Marks (7C v6)
| Mark | Look | Tokens |
| --- | --- | --- |
| Skyline block | One block for each NBA game of the night. In a week with an anchor night, the blocks of the other nights are a dimmed tint. In a week with no anchor night, the blocks of a light night are `mark`, as in v6. | `qcol`, `mark`, `sky-dim` |
| Light-night line | A 1.5px dashed line at the light-night limit (6 or fewer games), with a paper halo. The line stays 1.5px wide when a page scales the poster. Its label reads "6 or fewer games = light night". In a tall layout, the line is 4px wide with a 4px halo, so that it shows at a display width of 390 px. | `mark`, `lab-stock` (halo) |
| Anchor night | Inverted. The skyline column is a solid `mark` bar with its game count in `lab-stock`. The day head is a solid `mark` block with `lab-stock` text. | `mark`, `lab-stock` |
| Anchor stripe | A semi-transparent blue stripe on the day column of the anchor night only, through the skyline and the ladder. It is never a band across a whole row. In a dead-day week, the stripe also covers the days of the dead span that have games. | `sky-stripe` |
| Ladder grid | A grey calendar grid with 1px `vrule` day rules. A 1px `lab-ink` rule is above rung 1. A 1px `vrule` rule is between the other rungs. | `sky-grid`, `vrule`, `lab-ink` |
| Leg block | A white event block with a 1px `lamp-off` border, on the grey grid. It holds the leg label ("4 gm · 1 light"), the team chips or the team count, and one dot for each game. | `lab-stock`, `lamp-off` |
| Game dot | A ring with a `mark` border on `lab-stock`. A game on a light night is a solid `mark` dot. A day of the leg with no game for its team is a small `lamp-off` tick. | `mark`, `lab-stock`, `lamp-off` |
| Back-to-back line | A 2px line between the dots of two games on back-to-back days. | `lab-ink` |
| Gain tag | A "+1" tag above the dot of each game that the add buys. It replaces the gain ring of v5. | `mark` |
| Zero-gain rung | The rung stays, dimmed, with the text "+0 · a Nth add gains nothing". The dimmed chip text is below 4.5:1, as in v6. | `SKYLINE_OPACITIES`, `vrule` |
| No-game day | A darker neutral grey hatch with the text "NO NBA GAMES". In the ladder, the hatch runs over the legs. A no-game day is never blue. | `sky-hatch`, `sky-hatch-line` |

### What a poster does not have
The owner removed these items on 2026-11-04. Do not add them back.

- No computed headline. The takeaway must come from the visual.
- No footer. One exception: the 2 Bluesky post images have the sign-off "Mahhhk Draft" (owner request of 2026-11-05). See [The sign-off](#the-sign-off).
- No week-type stamp. The week type still drives the layout internally.
- No rung-rule label.
- No credit line. The credit line went away with the footer. The owner deferred the data source credit on 2026-11-04. Revisit it before real posting runs for a long time.
- No top-left kicker, no big date line, no method note and no label "Teams that play each night".

### The sign-off
On 2026-11-05, the owner asked for the tag "Mahhhk Draft" on the 2 Bluesky post images.

1. The tag is on the post images only (`skyline_svg.POST`). The adds page and the phone panels do not have it.
2. The tag is right-aligned in the bottom-right corner, in a band under the day axis (`SIGN_BAND`).
3. The tag is `lab-ink` text at the tall body size (11.6 px at a display width of 390 px). It is not `mark`, so it is not in "The Named Exception Rule".
4. The tag is not a credit line. The post still names no data source.

### Skyline tokens
The renderer ticket (#235) added these values to `core/tokens.py`, as "The One Source Rule" says. Each color has a light value (`SKYLINE_LIGHT`) and a dark value (`SKYLINE_DARK`). The light values come from the v6 mock. The site pages do not use these colors, so they are not in `LIGHT` and `DARK`.

| Token | Light value | Job |
| --- | --- | --- |
| `sky-hatch`, `sky-hatch-line` | `#e0e0e0` with `#ababab` stripes at 135° | The no-game day. |
| `sky-stripe` | `rgb(29 79 145 / .16)`, `lab-blue` at 16% | The anchor stripe. |
| `sky-dim` | `#edf1f7` | The skyline blocks of the other nights in a week with an anchor night. |
| `sky-grid` | `#f6f7f9` | The ground of the ladder grid. |
| `SKYLINE_OPACITIES` | 45%, chips at 55%, ticks at 50% | The zero-gain rung and the ticks. |

The halo of the light-night line is `lab-stock`. A leg block is `lab-stock`, not the 62% white of the mock, because the grid under it is opaque.

## Do's and Don'ts

### Do:
- **Do** take each color from `core/tokens.py`, with a light value and a dark value.
- **Do** use tabular figures for all numbers.
- **Do** show a state with a shape, a label or a sign as well as a color.
- **Do** keep corners square and surfaces flat.
- **Do** scale a poster hero to the data of the week.
- **Do** measure the visibility of a thin poster mark at the scale of the page. Do not judge it by eye.

### Don't:
- **Don't** write a hex value in a page generator. The draft board (`draft/board.py`) and the keeper report (`draft/report.py`) keep their own palettes. They are not on the site (owner decision of 2026-10-28).
- **Don't** use `mark` as a text color for a mark that is not selected, sorted or a link.
- **Don't** use side-stripe borders. A notice gets a full border.
- **Don't** add gradients, shadows or rounded pills.
- **Don't** draw gridlines, frames or legends in a chart.
- **Don't** use Poster mode for a table or working UI.
- **Don't** use a team color on a poster outside a team chip.
- **Don't** list all the teams of a leg that has more than 5 teams.
