"""The Luck quadrant of the player card: his actual stats against the stats that his chances expect.

SCRIPT sets LabCard.fill.luck (core/profile.py). It draws the "luck" field of a player (players/luck.py card_record()):
- The verdict line: "Overperforming", "Underperforming" (each also with "Slightly") or "As expected", then the luck
  percentile and the rank among all players with a luck. lab-hot (red) is actual above expected.
  lab-cold (blue) is actual below expected.
- One row for each category. The dot is the luck z. The center line is the expected value. The
  zones do not overlap. They step at 1, 2 and 2.5 SD (players/luck.py ZONES): gray,
  then darker red (hot, right) or blue (cold, left). A z beyond the scale sits at the end of the scale.
- The columns at the right: the actual, the expected and the difference, a game, and the luck percentile.
A category that is not ready has no dot.
A row is a tab stop. LabCard.bindTip() shows its tooltip card.
profile.FILLS lists the module, so profile.modal() adds STYLE and script(). The module writes no files.
"""

import json

from fantasyhoops.core import tokens

# The chart sizes in px of the 580px viewBox. Z: the z at each end of the track.
GEOMETRY = {"W": 580, "ROW": 31, "T": 34, "L": 38, "R": 194, "Z": 3.5}

STYLE = """/* The Luck quadrant: the verdict line and the state line. */
.lab-card .lc-luck .lc-verdict { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 10px; margin: 2px 0 8px;
  color: var(--lab-mute); font-size: 12px; }
.lab-card .lc-luck .lc-verdict b { color: var(--lab-ink); font-weight: 900; font-stretch: 75%; font-size: 20px;
  line-height: 1; }
.lab-card .lc-luck .lc-verdict b.hot { color: var(--lab-hot); }
.lab-card .lc-luck .lc-verdict b.cold { color: var(--lab-cold); }
.lab-card .lc-luck .lc-verdict strong { color: var(--lab-ink); font-weight: 800; }
.lab-card .lc-luck .lab-c-state { margin: 2px 0 0; }"""

# The Luck line of the methods note (the "i" icon). The JS function gives "" for a file with no Luck meta.
METHODS = r"""(p, d) => {
  const m = d.meta.luck;
  if (!m) return "";
  const need = Object.entries(m.min_chances).map(([c, n]) => `${LabCard.esc(c)} ${n}`).join(", ");
  return "<li><b>Luck.</b> The numbers of the Luck page. Expected = his chances × his baseline rate (his 2025-26 rate, "
    + "shrunk toward the league rate). Chances: PTS shots (each kind of shot has its own rate), REB rebound chances, AST "
    + "potential assists, 3PM 3-point attempts, BLK contested 2-point shots, STL deflections. z = (actual − expected) / "
    + "the spread of chance. Luck = the sum of the z / the square root of their count, corrected for the 3-pointers that "
    + "PTS and 3PM share. Pct: 99 is the luckiest. Under 1 from 0: as expected. From 2: no "
    + `"slightly". A real change of skill also moves it. A category needs ${m.min_games} games and these chances: ${need}.</li>`;
}"""

_SCRIPT = r"""(() => {
  const C = window.LabCard, G = __GEOMETRY__, R_DOT = __R_DOT__;
  const esc = C.esc;
  const f2 = v => v == null ? "–" : v.toFixed(2);
  const sgn = v => { const t = Math.abs(v).toFixed(2); return (+t === 0 ? "" : v > 0 ? "+" : "−") + t; };
  const n2 = v => String(Math.round(v * 100) / 100);
  const text = (x, y, s, kind, anchor) => `<text class="lab-c-${kind}" x="${n2(x)}" y="${n2(y)}"`
    + (anchor ? ` text-anchor="${anchor}"` : "") + `>${esc(s)}</text>`;
  // The chances that each category counts, for the tooltip card.
  const CHANCES = { PTS: "Shots (FGA + FTA)", REB: "Rebound chances", AST: "Potential assists", "3PM": "3-point attempts", BLK: "Contested 2s", STL: "Deflections" };
  const ord = n => { const t = n % 100; return n + ((t >= 11 && t <= 13) ? "th" : ({ 1: "st", 2: "nd", 3: "rd" }[n % 10] || "th")); };
  C.fill.luck = (body, p, d) => {
    const k = p.luck, m = d.meta.luck;
    if (!k || k.z == null) {
      const why = k && m && k.gp < m.min_games ? `Too few games for luck: ${k.gp} of ${m.min_games}.`
        : k ? "Too few chances for luck in each category." : "No NBA.com stats for this player: no luck.";
      body.innerHTML = `<div class="lab-c-empty lc-empty">${esc(why)}</div>`;
      return;
    }
    const h3 = body.previousElementSibling;
    if (h3) h3.insertAdjacentHTML("beforeend", '<span class="lc-lab">season · actual vs expected, per game</span>');
    const { W, ROW, T, L, R, Z } = G, H = T + ROW * k.rows.length, end = W - R;
    const x = z => L + (end - L) * (Math.max(-Z, Math.min(Z, z)) + Z) / (2 * Z);
    const COLS = [[end + 50, "actual"], [end + 102, "expected"], [end + 150, "diff"], [W, "pct"]];
    // Hot is red and cold is blue, from 1 SD. A zone starts at one step and ends at the next, with a 1px gap.
    const side = z => Math.abs(z) < m.zones[0] ? "near" : z > 0 ? "hot" : "cold";
    const zone = (a, b, cls) => `<rect class="${cls}" x="${n2(x(a) + 0.5)}" y="${T}" width="${n2(x(b) - x(a) - 1)}" height="${H - T}"/>`;
    const steps = [...m.zones, Z], TIER = ["", "one", "two", "far"];
    let s = zone(-steps[0], steps[0], "lab-c-even");
    for (let i = 1; i < steps.length; i++) {
      s += zone(-steps[i], -steps[i - 1], `lab-c-cold lab-c-${TIER[i]}`) + zone(steps[i - 1], steps[i], `lab-c-hot lab-c-${TIER[i]}`);
    }
    s += `<line class="lab-c-rim" x1="${n2(x(0))}" y1="${T}" x2="${n2(x(0))}" y2="${H}"/>`;
    s += text(L, 10, "◀ running cold", "cold-text") + text(end, 10, "running hot ▶", "hot-text", "end");
    s += text(x(0), T - 7, "expected", "tick", "middle");
    s += m.zones.map(z => text(x(-z), T - 7, `−${z}`, "tick", "middle") + text(x(z), T - 7, `+${z}`, "tick", "middle")).join("");
    s += COLS.map(([cx, t]) => text(cx, T - 7, t, "tick", "end")).join("");
    const ready = k.rows.filter(r => r.z != null), specs = [];
    k.rows.forEach((r, i) => {
      const cy = T + ROW * i + ROW / 2 - 2, on = r.z != null, diff = on ? +(r.act - r.exp).toFixed(2) : null;
      s += text(0, cy + 4, r.cat, "label");
      if (on) {
        s += `<line class="lab-c-${side(r.z)}-line" x1="${n2(x(0))}" y1="${n2(cy)}" x2="${n2(x(r.z))}" y2="${n2(cy)}"/>`;
        s += `<circle class="lab-c-${side(r.z)} lab-c-ring" cx="${n2(x(r.z))}" cy="${n2(cy)}" r="${R_DOT + 1}"/>`;
      } else s += text(W, cy + 4, `${r.n} of ${m.min_chances[r.cat]} chances`, "tick", "end");
      s += text(COLS[0][0], cy + 4, f2(r.act), on ? "label" : "tick", "end");
      if (on) {
        const tone = side(r.z) === "near" ? "label" : `${side(r.z)}-text`;
        s += text(COLS[1][0], cy + 4, f2(r.exp), "tick", "end") + text(COLS[2][0], cy + 4, sgn(diff), tone, "end");
        s += text(COLS[3][0], cy + 4, ord(r.pct), tone, "end");
      }
      const spec = { ctx: `${r.cat} · ${k.gp} games`, value: on ? sgn(r.z) : "–", label: on ? `luck z · ${ord(r.pct)} percentile` : "not ready",
        rows: [["Actual", `${f2(r.act)} a game`], ["Expected", on ? `${f2(r.exp)} a game` : "–"],
          [CHANCES[r.cat] || "Chances", `${r.ch == null ? "–" : r.ch.toFixed(1)} a game`]] };
      specs.push({ spec, a: Math.min(x(0), x(r.z || 0)), b: Math.max(x(0), x(r.z || 0)), cy });
      const aria = `${spec.ctx}. ${spec.label} ${spec.value}. ` + spec.rows.map(([a, b]) => `${a} ${b}`).join(". ");
      s += `<rect class="lab-c-hit" x="0" y="${n2(cy - ROW / 2)}" width="${W}" height="${ROW}" tabindex="0" aria-label="${esc(aria)}"/>`;
    });
    const n = m.players, down = n - k.rank + 1, place = k.rank <= down ? [k.rank, "luckiest"] : [down, "unluckiest"];
    const rank = `${place[0] === 1 ? "" : ord(place[0]) + " "}${place[1]} of ${n} players`;
    const some = ready.length < k.rows.length ? ` from ${ready.length} of ${k.rows.length} categories` : "";
    body.innerHTML = `<div class="lc-luck"><p class="lc-verdict"><b class="${side(k.z)}">${esc(k.verdict)}</b>`
      + `<span><strong>${ord(k.pct)} percentile</strong> · ${rank}${some}</span></p>`
      + `<svg class="lab-chart" viewBox="0 0 ${W} ${H}" role="group" aria-label="Actual against expected stats in each category">${s}</svg>`
      + `<p class="lab-c-state">Scale: SD from expected. Overall luck ${sgn(k.z)}. Pct: 99th is the luckiest, 1st the unluckiest.</p></div>`;
    const svg = body.querySelector("svg");
    svg.querySelectorAll(".lab-c-hit").forEach((hit, i) => {
      const { spec, a, b, cy } = specs[i];
      C.bindTip(hit, body, spec, () => {
        const box = svg.getBoundingClientRect(), q = box.width / W;
        return { left: box.left + (a - 8) * q, right: box.left + (b + 8) * q, top: box.top + (cy - 12) * q, bottom: box.top + (cy + 12) * q };
      });
    });
  };
})();"""


def script():
    """The script of the quadrant, with the sizes of GEOMETRY and core/tokens.py. It runs after the card script."""
    return _SCRIPT.replace("__GEOMETRY__", json.dumps(GEOMETRY)).replace("__R_DOT__", str(tokens.CHART_MARKERS["now"]))
