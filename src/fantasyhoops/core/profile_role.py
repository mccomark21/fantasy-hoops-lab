"""The Role quadrant of the player card: the minutes of his last games as columns (#280, #318).

SCRIPT adds LabCard.fill.role to the card script of core/profile.py. It draws the "trend" field of a player record
(players/trend.py), with the facts of the "role" field (players/role.py) for each game of the rotation log:
- One column for each shown game, the oldest at the left. The height is his box-score minutes. The columns use the
  x positions of the Value chart (core/card_value.py GEOMETRY), so each column sits over the usage bar of its game.
- Green (lab-q1) with ▲: cut SDs or more above his baseline. Amber (lab-amber) with ▼: cut SDs or more below.
- The shaded top of a column is the 4th quarter and OT. The faint top is garbage time.
- A dashed step is the baseline of each game. The shade is the baseline ± cut SDs: a column outside it has a color.
- A square under a column marks a close game. A filled square: he closed it. "5F" or "6F" on a column: his fouls.
- A DNP slot is empty, with the word DNP.
The quadrant head gives the starts, the closes and the minutes. The note under the chart explains the marks.
A panel less than SLIM px wide gets its own drawing at its real width, so the text keeps its size on a phone. A resize
draws the chart again.
LabCard.role.draw(trend, role, width) gives the SVG text and the hit rows with no DOM, so a test can run it in Node.
LabCard.bindTip() (core/profile.py) shows the tooltip card. The marks use the classes of core/chart.py. STYLE holds the
styles of the quadrant labels. METHODS gives the Role line of the methods note. profile.FILLS lists the module, so
profile.modal() adds STYLE and script(). It writes no files.
"""

import json

from fantasyhoops.core import card_value

STYLE = """/* The Role quadrant (issues 187 and 318): the bold words of the head labels, the state line and its keys. */
.lab-card .lc-q h3 .lc-lab b { color: var(--lab-ink); font-weight: 800; }
.lab-card .lc-chart { position: relative; }
.lab-card p.lab-c-state { margin: 2px 0 0; color: var(--lab-mute); }
.lab-card p.lab-c-state b { color: var(--lab-ink); }
.lab-card .lab-c-state .lc-key { white-space: nowrap; }
.lab-card .lab-c-state .lc-key::before { content: ""; display: inline-block; width: 9px; height: 9px;
  margin-right: 4px; vertical-align: -1px; background: var(--lab-q1); }
.lab-card .lab-c-state .lc-key.lc-drop::before { background: var(--lab-amber); }"""

# The Role line of the methods note (the "i" icon). The JS function gives "" when no player has a trend field.
METHODS = r"""(p, d) => {
  const t = p.trend || (d.players.find(x => x.trend) || {}).trend, r = p.role || (d.players.find(x => x.role) || {}).role;
  if (!t) return "";
  return `<li><b>Role.</b> His minutes in his last 10 games played, from the box scores. Baseline: the average of the `
    + `${t.window} games that he played before each game. Green ▲ or amber ▼: a game ${t.cut} SD or more above or below `
    + `its baseline. The SD is his season SD with the shown games left out. A game with fewer than ${t.need} earlier `
    + `games gets no color. Usage counts only games of ${t.usage_min} minutes or more. `
    + (r ? "Garbage time: the last part of a game, after the leader has about a 99% chance to win for good. "
      + `Close game: the margin is 5 points or fewer at some time in the last ${r.late} minutes of the fourth quarter `
      + `or of an overtime. Closed: he played half or more of the last ${r.late} minutes of a close game. Fouls: ESPN `
      + `play-by-play. Minutes signal: the ${r.window}-game average of his total minutes is outside the normal range, `
      + `the season mean ± 2 × spread / √${r.window}. The spread mixes his own spread with a league spread worth 4 games.`
      : "")
    + "</li>";
}"""


def script():
    """The browser script of the quadrant, with the slot sizes of core/card_value.py GEOMETRY."""
    return SCRIPT.replace("__GEOMETRY__", json.dumps(card_value.GEOMETRY))


SCRIPT = r"""(() => {
  const LC = window.LabCard, G = __GEOMETRY__;
  if (!LC) return;
  // The top of the plot, its foot, the space for the labels under it, the date width and the smallest top of the scale.
  const T = 34, B = 176, FOOT = 50, DATE_W = G.DATE_W, FULL = 48;
  const QUARTER = 720, LATE = 3 * QUARTER;  // seconds: the 4th quarter starts at LATE
  const ARROW = { up: "▲", down: "▼" }, FILL = { up: "lab-c-rise", down: "lab-c-drop" };
  const esc = LC.esc;
  const n = v => { const t = (+v).toFixed(2).replace(/\.?0+$/, ""); return t === "-0" ? "0" : t; };
  const tag = (name, a) => `<${name}${Object.entries(a).map(([k, v]) => ` ${k}="${typeof v === "number" ? n(v) : esc(v)}"`).join("")}/>`;
  const text = (x, y, s, cls, anchor) => `<text class="${cls}" x="${n(x)}" y="${n(y)}"`
    + (anchor ? ` text-anchor="${anchor}"` : "") + `>${esc(s)}</text>`;
  const widthOf = w => w && w < G.SLIM ? w : G.W;
  const games = t => t.slots.filter(s => !s.dnp);
  const avg = gs => (gs.reduce((s, g) => s + g.min, 0) / gs.length).toFixed(1);
  // The seconds of the floor time [in, out, ...] from a second on, or in garbage time.
  const after = (on, from) => { let s = 0; for (let i = 0; i < on.length; i += 2) s += Math.max(0, on[i + 1] - Math.max(on[i], from)); return s; };
  // The minutes of a lane: the 4th quarter and OT before garbage time, and garbage time. Each is at most the box minutes.
  const parts = (lane, min) => {
    if (!lane || !lane.on) return { late: 0, junk: 0 };
    const junk = lane.garbage == null ? 0 : after(lane.on, lane.garbage) / 60;
    const late = after(lane.on, LATE) / 60 - (lane.garbage == null ? 0 : after(lane.on, Math.max(LATE, lane.garbage)) / 60);
    const j = Math.min(junk, min);
    return { late: Math.max(0, Math.min(late, min - j)), junk: j };
  };
  const boxMin = (lane, late) => {
    const inBox = after(lane.on, lane.end - late * 60) / 60;
    return (inBox < late / 2 ? Math.floor(inBox * 10 + 1e-6) / 10 : inBox).toFixed(1);  // below the half, round down
  };
  const ctx = (g, lane) => `${g.d} vs ${g.opp}` + (lane ? ` · ${lane.start ? "start" : "bench"}` + (lane.close ? " · close game" : "") : "");
  const says = (f, t) => f ? `${ARROW[f]} ${t.cut} SD or more ${f === "up" ? "above" : "below"}` : "near the baseline";
  // A stepped line: a flat step at the value of each slot. A slot with no value ends the line.
  const steps = (vals, x, step, y) => {
    let d = "", open = false;
    vals.forEach((v, i) => {
      if (v == null) { open = false; return; }
      d += open ? `V${n(y(v))}H${n(x(i) + step / 2)}` : `M${n(x(i) - step / 2)},${n(y(v))}H${n(x(i) + step / 2)}`;
      open = true;
    });
    return d ? tag("path", { class: "lab-c-mean", d, fill: "none", "stroke-dasharray": "4 3" }) : "";
  };
  // The x of each slot, as in the Value chart: L, the right edge of the plot, the step and the column width.
  const frame = (width, k) => {
    const W = widthOf(width), slim = W < G.SLIM, L = 2, right = W - (slim ? G.RS : G.RW), step = (right - L) / k;
    return { W, slim, L, right, step, x: i => L + step * (i + 0.5), bw: Math.min(slim ? 14 : 18, step * 0.66) };
  };
  // The SVG text of the chart and its hit rows. trend: the "trend" field. role: the "role" field, or null.
  function draw(trend, role, width) {
    const slots = trend.slots, k = slots.length, { W, slim, right, step, x, bw } = frame(width, k);
    const lanes = new Map(((role && role.games) || []).map(g => [g.d, g]));
    const late = role ? role.late : 5, sd = trend.msd, cut = trend.cut;
    const top = Math.max(FULL, ...slots.map(s => s.min || 0)), y = m => B - (B - T) * Math.min(Math.max(m, 0), top) / top;
    const stride = Math.max(1, Math.ceil((DATE_W + 8) / step)), H = B + FOOT;
    let o = "";
    if (sd) slots.forEach((s, i) => {
      if (s.mb == null) return;
      const hi = y(s.mb + cut * sd), lo = y(s.mb - cut * sd);
      o += tag("rect", { class: "lab-c-band", x: x(i) - step / 2, y: hi, width: step, height: lo - hi });
    });
    [12, 24, 36, 48].forEach(m => {
      o += tag("line", { class: "lab-c-tier", x1: 2, x2: right, y1: y(m), y2: y(m) }) + text(right + 6, y(m) + 4, m === 48 ? "48 min" : String(m), "lab-c-ttick");
    });
    o += tag("line", { class: "lab-c-ref", x1: 2, x2: right, y1: B, y2: B });
    const rows = [];
    slots.forEach((s, i) => {
      const cx = x(i), left = cx - bw / 2;
      // A date stays whole at the left edge of the chart.
      if (!slim || (k - 1 - i) % stride === 0) o += text(Math.max(cx, DATE_W / 2), B + 44, s.d, "lab-c-ttick", "middle");
      if (s.dnp) {
        // In a narrow slot, the word runs up the slot, so it does not touch the next column.
        o += step < 32 ? `<text class="lab-c-ttick" x="${n(cx)}" y="${n(B - 30)}" writing-mode="vertical-rl">DNP</text>`
          : text(cx, B - 6, "DNP", "lab-c-ttick", "middle");
        if (s.dnp > 1) o += text(cx, B + 26, `×${s.dnp}`, "lab-c-ttick", "middle");
        return;
      }
      const lane = lanes.get(s.d), { late: q4, junk } = parts(lane, s.min), h = y(0) - y(s.min), up = y(s.min);
      const cls = FILL[s.mf] || "lab-c-normal", unit = (B - T) / top;
      o += tag("rect", { class: cls, x: left, y: up + junk * unit, width: bw, height: Math.max(0.5, h - junk * unit) });
      if (junk > 0) o += tag("rect", { class: "lab-c-under", x: left, y: up, width: bw, height: junk * unit })
        + tag("rect", { class: `${cls} lab-c-faint`, x: left, y: up, width: bw, height: junk * unit });
      if (q4 > 0) o += tag("rect", { class: "lab-c-late", x: left, y: up + junk * unit, width: bw, height: q4 * unit });
      if (s.mf) o += text(cx, up - 4, ARROW[s.mf], "lab-c-tlabel", "middle");
      o += text(cx, B + 26, String(Math.round(s.min)), s.mf ? "lab-c-tlabel" : "lab-c-ttick", "middle");
      // The close-game square sits in its own row between the axis and the minutes, centered under the column.
      if (lane && lane.close) o += tag("rect", { class: lane.closed ? "lab-c-closed" : "lab-c-close", x: cx - 3, y: B + 5, width: 6, height: 6 });
      const fouls = lane && lane.fouls ? lane.fouls.length : null;
      // Foul trouble sits on the column, over its arrow when it has one.
      if (fouls >= 5) o += text(cx, up - 4 - (s.mf ? 15 : 0), `${fouls}F`, "lab-c-tlabel lab-c-halo", "middle");
      const spec = { ctx: ctx(s, lane), value: s.min.toFixed(0), label: "min", rows: [
        [`Average of the ${trend.window} before`, s.mb == null ? `– (fewer than ${trend.need} games)` : `${s.mb.toFixed(1)} min`],
        ["This game", says(s.mf, trend)]] };
      if (lane && lane.on) spec.rows.push(["4th quarter + OT · garbage", `${q4.toFixed(1)} · ${junk.toFixed(1)} min`]);
      if (lane && lane.close) spec.rows.push([`Last ${late} min of a close game`, lane.closed ? "closed" : `${boxMin(lane, late)} min`]);
      if (fouls != null) spec.rows.push(["Fouls", String(fouls)]);
      rows.push({ i, left, right: left + bw, top: up - 4, bottom: B, spec });
    });
    o += steps(slots.map(s => s.mb), x, step, y);
    const hit = rows.map((r, j) => tag("rect", { class: "lab-c-hit", x: x(r.i) - step / 2, y: 0, width: step, height: B + 30, tabindex: "0", "data-i": String(j),
      "aria-label": `${r.spec.ctx}. ${r.spec.value} ${r.spec.label}. ` + r.spec.rows.map(([a, b]) => `${a} ${b}`).join(". ") })).join("");
    const svg = `<svg class="lab-chart" viewBox="0 0 ${n(W)} ${H}" role="group" aria-label="His minutes in each of his last ${games(trend).length} games, the oldest first">`
      + o + hit + "</svg>";
    return { svg, rows, W };
  }
  function heads(trend, role) {
    const gs = games(trend), min = ` · <b>${avg(gs)}</b> min`;
    if (!role || !role.games || !role.games.length) return `<span class="lc-lab">${gs.length} games${min}</span>`;
    const ls = role.games, close = ls.filter(g => g.close);
    const closed = close.length ? `Closed <b>${close.filter(g => g.closed).length} of ${close.length}</b> close game${close.length > 1 ? "s" : ""}` : "No close games";
    return `<span class="lc-lab">Started <b>${ls.filter(g => g.start).length} of ${ls.length}</b> · ${closed}${min}</span>`;
  }
  function state(trend, role) {
    const gs = games(trend), lanes = new Map(((role && role.games) || []).map(g => [g.d, g])), out = [];
    const mine = gs.map(g => lanes.get(g.d)).filter(Boolean);
    if (role && role.n < role.flag_min) out.push(`<b>Few games:</b> ${role.n} played. The Minutes signal needs ${role.flag_min}.`);
    const sd = trend.msd == null ? "" : ` (SD ${trend.msd.toFixed(1)} min)`;
    out.push(`Dashed step: the average of the ${trend.window} games before. Shade: ± ${trend.cut} SD${sd}. `
      + `<b class="lc-key">▲ above</b> <b class="lc-key lc-drop">▼ below</b>. No color before ${trend.need} games.`);
    const keys = [];
    if (mine.some(g => g.on)) keys.push("Shaded top: 4th quarter and OT. Faint top: garbage time.");
    if (mine.some(g => g.close)) keys.push("Square: a close game. Filled: he closed it.");
    if (mine.some(g => g.fouls && g.fouls.length >= 5)) keys.push("5F, 6F: his fouls.");
    if (trend.slots.some(s => s.dnp)) keys.push("DNP: on the roster, did not play.");
    if (keys.length) out.push(keys.join(" "));
    return out.join("<br>");
  }
  LC.role = { draw, heads, state, frame };
  LC.fill.role = (body, p) => {
    const trend = p.trend, role = p.role;
    if (!trend || !trend.slots || !games(trend).length) {
      body.innerHTML = '<div class="lab-c-empty lc-empty">No games in the box scores: no minutes chart.</div>';
      return;
    }
    const h3 = body.previousElementSibling;
    if (h3) h3.insertAdjacentHTML("beforeend", heads(trend, role));
    body.innerHTML = `<div class="lc-chart"></div><p class="lab-c-state">${state(trend, role)}</p>`;
    const box = body.querySelector(".lc-chart");
    let drawn = 0;
    const paint = () => {
      const { svg, rows, W } = draw(trend, role, body.clientWidth);
      drawn = W;
      box.innerHTML = svg;
      const el = box.querySelector("svg");
      el.querySelectorAll(".lab-c-hit").forEach(r => {
        const m = rows[+r.dataset.i];
        LC.bindTip(r, body, m.spec, () => {
          const b = el.getBoundingClientRect(), s = b.width / W;
          return { left: b.left + m.left * s, right: b.left + m.right * s, top: b.top + m.top * s, bottom: b.top + m.bottom * s };
        });
      });
    };
    paint();
    // A closed modal has no width. The chart then keeps its drawing.
    new ResizeObserver(() => { if (body.clientWidth && widthOf(body.clientWidth) !== drawn) paint(); }).observe(body);
  };
})();"""
