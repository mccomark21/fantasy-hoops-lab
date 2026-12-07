"""The Categories quadrant of the player card: the average and the spread of his games in each category.

SCRIPT sets LabCard.fill.cats (core/profile.py). It draws one row for each category of the "cats" field of a player
(players/categories.py and players/spread.py):
- The box plot of his games: the box is the middle half, the line in it is the median, the whiskers are the usual low
  and high, and a small dot is an outlier game. The scale of a category is linear and the same for each player.
- The large dot is his average (the hero dot).
- The columns at the right: the average, the SD and the percentile of his season line in the pool ("now").
The projection is in the tooltip card. The Projection gap signal of the header still uses it.
A player with no "cats" field gets the "No data" box. A row is a tab stop. LabCard.bindTip() shows its tooltip card.
profile.FILLS lists the module, so profile.modal() adds STYLE and script(). The module writes no files.
"""

import json

from fantasyhoops.core import tokens

NO_DATA = "No projection: no category ranks."  # the text of the "No data" box

# The chart sizes in px of the 580px viewBox. BOX: the height of a box.
GEOMETRY = {"W": 580, "ROW": 38, "T": 18, "L": 92, "R": 146, "BOX": 18}

STYLE = """/* The Categories quadrant (issue 188): the heading label and the state line. */
.lab-card .lc-q h3 .lc-lab { font-size: 12px; font-weight: 700; font-stretch: 100%; text-transform: none;
  color: var(--lab-mute); }
.lab-card .lc-cats .lab-c-state { margin: 2px 0 0; }"""

# The Categories line of the methods note (the "i" icon), from the cats of the player or, with none, of a player of
# the file. The JS function gives "" when no player has cats.
METHODS = r"""(p, d) => {
  const c = p.cats || (d.players.find(x => x.cats) || {}).cats;
  if (!c || !c.rows || !c.rows.length) return "";
  const ks = c.rows.map(r => `${LabCard.esc(r.cat)} ${r.k}`).join(", ");
  return "<li><b>Categories.</b> The box is the middle half of his games, and the line in it is "
    + "the median. A whisker ends at his last game within 1.5 box widths. A small dot is a game outside the whiskers. "
    + "The blue dot is his average. "
    + "Swing: his SD / the usual SD of a player with his average (10 or more games). "
    + `Pct: the percentile in the pool, the top ${c.pool} players by projected value. It ranks the season line, shrunk `
    + `toward a target: (n × season + k × target) / (n + k), with n games and k in games: ${ks}. The target is the `
    + "expected makes per game of the Luck page when the category is ready there (AST, REB, 3PM). Else it is the "
    + "projection.</li>";
}"""

_SCRIPT = r"""(() => {
  const G = __GEOMETRY__, R_AVG = __R_AVG__, R_OUT = __R_OUT__, NO_DATA = "__NO_DATA__";
  const esc = LabCard.esc;
  const f1 = v => v == null ? "–" : (Math.round(v * 10) / 10).toFixed(1);
  const ord = v => {
    const n = Math.round(v), t = n % 100;
    return n + ((t >= 11 && t <= 13) ? "th" : ({ 1: "st", 2: "nd", 3: "rd" }[n % 10] || "th"));
  };
  const n2 = v => String(Math.round(v * 100) / 100);
  const text = (x, y, s, kind, anchor) => `<text class="lab-c-${kind}" x="${n2(x)}" y="${n2(y)}"`
    + (anchor && anchor !== "start" ? ` text-anchor="${anchor}"` : "") + `>${esc(s)}</text>`;
  const games = k => `${k} ${k === 1 ? "game" : "games"}`;
  const state = c => {
    if (!c.games) return "<b>No games yet:</b> pct ranks the projection.";
    if (c.games < 5) return `<b>Too few games for a box:</b> ${c.games} of 5. Each small dot is a game.`;
    const key = "Box: the middle half of his games. Line: the median. Blue dot: the average.";
    const { most, least } = c.swing_note;
    if (!most && !least) return key;
    const part = (word, s) => s ? [`<b>${esc(s[0])}</b> ${word} (${s[1].toFixed(1)}×)`] : [];
    return `${key}<br>SD vs usual for his average: ${[...part("swings more", most), ...part("is steadier", least)].join(", ")}.`;
  };
  LabCard.fill.cats = (body, p) => {
    const c = p.cats;
    if (!c || !c.rows || !c.rows.length) {
      body.innerHTML = `<div class="lab-c-empty lc-empty">${NO_DATA}</div>`;
      return;
    }
    const h3 = body.parentElement && body.parentElement.querySelector("h3");
    if (h3) h3.insertAdjacentHTML("beforeend", `<span class="lc-lab">spread of ${games(c.games || 0)}</span>`);
    const { W, ROW, T, L, R, BOX } = G, H = T + ROW * c.rows.length, end = W - R;
    const COLS = [[end + 60, "avg"], [end + 100, "± SD"], [W, "pct"]];
    let s = COLS.map(([x, t]) => text(x, T - 6, t, "tick", "end")).join("");
    const specs = [];
    c.rows.forEach((r, i) => {
      const cy = T + ROW * i + ROW / 2, h = BOX / 2;
      const x = v => L + (end - L) * Math.min(r.top, v) / r.top;
      const up = (v, half, cls) => `<line class="lab-c-${cls}" x1="${n2(x(v))}" y1="${n2(cy - half)}" x2="${n2(x(v))}" y2="${n2(cy + half)}"/>`;
      const flat = (v, w, cls) => `<line class="lab-c-${cls}" x1="${n2(x(v))}" y1="${n2(cy)}" x2="${n2(x(w))}" y2="${n2(cy)}"/>`;
      s += text(0, cy + 4, r.cat, "label") + text(32, cy + 4, `×${r.w.toFixed(2)}`, "tick") + flat(0, r.top, "track");
      s += text(L - 9, cy + 4, "0", "tick", "end") + text(end + 9, cy + 4, `${r.top}`, "tick");
      let a = L, b = end;
      if (r.avg != null) {
        const all = [r.avg, ...(r.dots || []), ...(r.box || [])];
        a = x(Math.min(...all)); b = x(Math.max(...all));
        if (r.box) {
          const [lo, q1, med, q3, hi] = r.box, wide = Math.max(3, x(q3) - x(q1));
          s += flat(lo, q1, "whisker") + flat(q3, hi, "whisker") + up(lo, 4, "whisker") + up(hi, 4, "whisker");
          s += `<rect class="lab-c-box" x="${n2(x(q1))}" y="${n2(cy - h)}" width="${n2(wide)}" height="${BOX}"/>` + up(med, h, "median");
        }
        s += (r.dots || []).map(v => `<circle class="lab-c-game" cx="${n2(x(v))}" cy="${n2(cy)}" r="${R_OUT}"/>`).join("");
        s += `<circle class="lab-c-hero-dot" cx="${n2(x(r.avg))}" cy="${n2(cy)}" r="${R_AVG}"/>`;
      }
      s += text(COLS[0][0], cy + 4, f1(r.avg), "label", "end") + text(COLS[1][0], cy + 4, r.sd == null ? "–" : f1(r.sd), "label", "end");
      s += text(COLS[2][0], cy + 4, ord(r.now), "tick", "end");
      const spec = {
        ctx: `${r.cat} · punt weight ${r.w.toFixed(2)}`, value: f1(r.avg), label: r.sd == null ? "a game" : `± ${f1(r.sd)} a game`,
        rows: [["Middle half", r.box ? `${f1(r.box[1])} to ${f1(r.box[3])}` : "–"],
          ["Low to high", r.avg == null ? "–" : `${r.low} to ${r.high}`],
          ["Projection", `${f1(r.line)} (${ord(r.proj)} pct)`]],
      };
      specs.push({ spec, a, b, cy });
      const aria = `${spec.ctx}. ${spec.value} ${spec.label}. Percentile ${ord(r.now)}. ` + spec.rows.map(([k, v]) => `${k} ${v}`).join(". ");
      s += `<rect class="lab-c-hit" x="0" y="${n2(T + ROW * i)}" width="${W}" height="${ROW}" tabindex="0"`
        + ` aria-label="${esc(aria)}"/>`;
    });
    body.innerHTML = `<div class="lc-cats"><svg class="lab-chart" viewBox="0 0 ${W} ${H}" role="group"`
      + ` aria-label="The average and the spread of his games in each category">${s}</svg>`
      + `<p class="lab-c-state">${state(c)}</p></div>`;
    const svg = body.querySelector("svg");
    // The viewport box of the box plot of a row.
    const markAt = ({ a, b, cy }) => {
      const box = svg.getBoundingClientRect(), k = box.width / W;
      return { left: box.left + (a - 8) * k, right: box.left + (b + 8) * k, top: box.top + (cy - BOX / 2) * k,
        bottom: box.top + (cy + BOX / 2) * k };
    };
    svg.querySelectorAll(".lab-c-hit").forEach((hit, i) => {
      LabCard.bindTip(hit, body, specs[i].spec, () => markAt(specs[i]));
    });
  };
})();"""


def script():
    """The script of the quadrant, with the sizes of GEOMETRY and core/tokens.py. It runs after the card script."""
    return (
        _SCRIPT.replace("__GEOMETRY__", json.dumps(GEOMETRY))
        .replace("__R_AVG__", str(tokens.CHART_MARKERS["hero"]))
        .replace("__R_OUT__", str(tokens.CHART_MARKERS["outlier"]))
        .replace("__NO_DATA__", NO_DATA)
    )
