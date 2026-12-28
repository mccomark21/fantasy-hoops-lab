"""The Value quadrant of the player card in the browser (#189): the tier bars (#281).

players/value.py and players/tiers.py give the "value" block of a player. LabCard.fill.value (core/profile.py) draws it:
- The head: the rank of his last 5 games, the same at normal shooting, and his season rank.
- The Why line: his last 5 games against his season.
- One bar for each of his last 10 games on the tier lines. Gray is the value at normal shooting. lab-hot (red) is the
  value that hot shooting added. lab-cold (blue) is the value that cold shooting lost. A tick marks the game.
- The scale is compressed above the cap. A bar above the cap has a slash and the rank of the game.
- The usage bars share the x positions of the games (#318). With the "trend" field (players/trend.py), each game has
  a slot of the trend, a DNP has an empty slot, and a dashed step is the usage baseline of each game. A bar is green
  (lab-q1) with ▲ or amber (lab-amber) with ▼ when it is cut SDs or more from its baseline. A game under usage_min
  minutes is pale. With no trend field, a line marks his usual usage.
A panel under 500px wide gets its own drawing, so the chart text keeps its size on a phone.
Each game column has the class lab-c-hit. It shows its tooltip card with LabCard.bindTip() and the crosshair of
DESIGN.md "Tooltips" with LabCard.bindCrosshair(). profile.FILLS lists the module, so profile.modal() adds STYLE and
script(), and the methods note gets METHODS. The module writes no files.
"""

import json

from fantasyhoops.core import chart

# The chart sizes in px. W: the width of the drawing, and SLIM: the panel width below which the panel width replaces it.
# T, KNEE and B: the top of the plot, the height of the cap when a bar passes it, and the lowest value. U0 and UH: the
# foot and the height of the usage bars. GAP: the smallest gap between two tier labels. RW and RS: the space right of
# the plot, wide and slim. core/profile_role.py uses W, SLIM, RW and RS too, so its minutes columns sit over the games.
# DATE_W: the space of one date label at 13px.
GEOMETRY = {
    "W": 580,
    "SLIM": 500,
    "H": 304,
    "T": 36,
    "KNEE": 64,
    "B": 196,
    "U0": 262,
    "UH": 46,
    "GAP": 12,
    "RW": 82,
    "RS": 62,
    "DATE_W": 46,
}

STYLE = """/* The Value quadrant (issues 189 and 281). The quadrant label (.lc-lab) has its rule in core/card_cats.py. */
.lab-card .lc-q h3 .lc-lab b { color: var(--lab-ink); font-weight: 800; }
.lab-card .lc-q h3 .lc-lab b.hot, .lab-card .lc-value .lab-c-state b.hot { color: var(--lab-hot); }
.lab-card .lc-q h3 .lc-lab b.cold, .lab-card .lc-value .lab-c-state b.cold { color: var(--lab-cold); }
.lab-card .lc-value .lab-c-state { margin: 2px 0 0; }
.lab-card .lc-value .lc-why { margin: 0 0 10px; font-size: 12px; }"""

# The Value line of the methods note (the "i" icon). The JS function gives "" for a file with no Value meta.
METHODS = r"""(p, d) => {
  const m = d.meta.value, sgn = v => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(2);
  if (!m) return "";
  const lines = m.tiers.map(([r, v]) => `Top ${r} ${sgn(v)}`).join(", ");
  return `<li><b>Value.</b> The value of each ESPN game above the replacement free agent, on the scale of Val. `
    + (lines ? `Tier lines: the season average of the player at that rank, among ${m.pool} players with ${m.pool_games} or more games (${lines}). `
      + `"Playing like": the place of his last ${m.recent} average among the season averages of the other players. `
      : `The tier lines and the ranks need ${m.tier_players} players with ${m.tier_games_low} or more games. `)
    + (m.past_season ? `Normal shooting: his real shots at his normal rates, for him and for the other players. A normal rate mixes his ${m.past_season} `
      + `baseline of the Luck page with his other games this season. ` : "No NBA.com stats: no normal shooting. ")
    + `The color gets stronger from ${m.color_from} to ${m.color_full} of value. The words hot and cold show from ${m.word_cut}, and on the largest effect from ${m.heat_cut}. `
    + `Above +${m.cap}, the scale is compressed. Usage: see Role for the baseline and the colors. `
    + `Why: his season to his last ${m.recent}. Flat: a change of less than ${m.flat_cut} minutes or usage points. Shooting: hot or cold when it moves `
    + `the average by ${m.heat_cut} or more. Other stats (REB, AST, STL and BLK a minute): up or down from ${m.other_cut}. `
    + `Signal: duds (below 0) or spikes (${m.spike == null ? "–" : sgn(m.spike)} or more, the Val of the player at rank ${m.spike_rank}) in `
    + `${Math.round(m.rate_flag * 100)}% or more of ${m.consistency_min_games} or more games.</li>`;
}"""

_SCRIPT = r"""(() => {
  const C = window.LabCard, G = __GEOMETRY__, CHAR_W = __CHAR_W__, TXT_H = __TXT_H__;
  if (!C) return;
  const esc = C.esc, MINUS = "−";
  const n = v => String(Math.round(v * 100) / 100);
  const sgn = v => (v > 0 ? "+" : v < 0 ? MINUS : "") + Math.abs(v).toFixed(2);
  const tag = (t, a) => `<${t}${Object.entries(a).map(([k, v]) => ` ${k}="${typeof v === "number" ? n(v) : esc(v)}"`).join("")}/>`;
  const text = (x, y, s, kind, anchor) => `<text class="lab-c-${kind}" x="${n(x)}" y="${n(y)}"`
    + (anchor ? ` text-anchor="${anchor}"` : "") + `>${esc(s)}</text>`;
  const line = (cls, x1, x2, y, more) => tag("line", { class: `lab-c-${cls}`, x1, x2, y1: y, y2: y, ...more });
  const aria = s => `${s.ctx}. ${s.value} ${s.label}. ` + s.rows.map(([a, b]) => `${a} ${b}`).join(". ");
  const pct = v => v == null ? "–" : `${Math.round(v)}%`;
  const tone = w => w === "hot" || w === "cold" ? `<b class="${w}">${w}</b>` : `<b>${w || "–"}</b>`;

  const headText = (v, m) => {
    const season = v.season == null ? "" : ` · season <b>#${v.season}</b>`;
    if (v.l5 == null) return `Last ${m.recent}: needs ${m.recent} games${season}`;
    if (v.last == null) return `Last ${m.recent}: average <b>${sgn(v.l5)}</b>`;
    const normal = v.normal == null ? "" : ` · <b>#${v.normal}</b> with normal shooting`;
    return `Last ${m.recent}: playing like <b>#${v.last}</b>${normal}`
      + (v.heat === "hot" || v.heat === "cold" ? ` (${tone(v.heat)})` : "") + season;
  };
  const whyText = (v, m) => {
    const w = v.why, need = Math.max(m.pool_games || m.tier_games_low, m.recent + 1);
    if (!w && v.n < need) return `<b>Too few games to compare:</b> ${v.n} of ${need}.`;
    if (!w) return "<b>Too early in the season for ranks.</b>";
    const move = ([a, b], u) => a == null || b == null ? "–" : Math.abs(b - a) < m.flat_cut ? "flat" : `${Math.round(a)}${u} → ${Math.round(b)}${u}`;
    return `<b>Why:</b> minutes ${move(w.min, "")} · usage ${move(w.usg, "%")} · shooting ${tone(w.shooting)} · other stats ${w.other || "–"}`;
  };
  const useText = (v, t) => !t ? ""
    : `<br>Usage: the dashed step is the average of his ${t.window} games of ${t.usage_min}+ min before`
      + (t.usd == null ? "." : `. Shade: ± ${t.cut} SD (SD ${t.usd.toFixed(1)}). Pale: under ${t.usage_min} min, no color.`);
  const stateText = (v, m, cut, t) => {
    const bars = v.past == null ? "Tick: the game. <b>No shooting baseline:</b> the bars do not show hot or cold shooting."
      : 'Tick: the game. Gray: normal shooting. <b class="hot">Red ▲</b>: hot shooting added it. <b class="cold">Blue ▼</b>: cold shooting lost it.';
    const lines = !m.tiers.length ? `<b>Too early for tier lines:</b> they need ${m.tier_players} players with ${m.tier_games_low} games.`
      : v.past === false ? `<b>No ${esc(m.past_season)} shots:</b> his normal shooting starts at the league rate.`
      : "Tier line: the season average of the player at that rank.";
    return `${bars}<br>${lines}${cut ? " Slash: the scale is compressed above it." : ""}${useText(v, t)}`;
  };
  // The tier labels move apart until each gap is GAP.
  const spread = ys => {
    const order = ys.map((_, i) => i).sort((a, b) => ys[a] - ys[b]), at = order.map(i => ys[i]), out = [];
    for (let k = 0; k < 40; k++) for (let i = 1; i < at.length; i++) {
      const d = G.GAP - at[i] + at[i - 1];
      if (d > 0) { at[i - 1] -= d / 2; at[i] += d / 2; }
    }
    order.forEach((i, j) => { out[i] = at[j]; });
    return out;
  };

  // The slot of each game in the trend (players/trend.py), or null when a game has no slot.
  const slotsOf = (gs, t) => {
    if (!t || !t.slots) return null;
    const at = new Map(t.slots.map((s, j) => [s.d, j])), pos = gs.map(g => at.get(g.d));
    return pos.every(j => j != null && !t.slots[j].dnp) ? pos : null;
  };
  const FILL = { up: "lab-c-rise", down: "lab-c-drop" }, ARROW = { up: "▲", down: "▼" };

  const draw = (body, v, m, t) => {
    const wide = body.clientWidth, slim = wide > 0 && wide < G.SLIM, W = slim ? wide : G.W;
    const { H, T, B, U0 } = G, L = 2, right = W - (slim ? G.RS : G.RW), gs = v.games, cap = m.cap;
    const pos = slotsOf(gs, t), slots = pos ? t.slots : null, k = slots ? slots.length : gs.length;
    const trendOf = i => pos ? slots[pos[i]] : null;
    const normal = g => g.x == null ? g.v : g.x;  // with no baseline, the whole bar is gray
    const all = gs.flatMap(g => [g.v, normal(g)]), lo = Math.min(-0.4, ...all), top = Math.max(...all), tall = top > cap;
    // Above the cap, the scale is compressed, so one large game does not squeeze the tier lines.
    const knee = tall ? G.KNEE : T + 8, over = Math.max(5, top - cap);
    const y = z => z <= cap ? B - (B - knee) * (z - lo) / (cap - lo) : Math.max(T, knee - (knee - T) * (z - cap) / over);
    const step = (right - L) / k, xs = j => L + step * (j + 0.5), x = i => xs(pos ? pos[i] : i);
    const bw = Math.min(slim ? 14 : 18, step * 0.66), stride = Math.max(1, Math.ceil((G.DATE_W + 8) / step)), hits = [], words = [];
    let o = "";
    const tiers = [...m.tiers.map(([r, z]) => [`Top ${r}`, z, r === m.tier_key]), [slim ? "repl." : "replacement", 0, false]];
    const heights = spread(tiers.map(t => y(t[1])));
    tiers.forEach(([name, z, key], i) => {
      o += line(key ? "tier-key" : "tier", L, right, y(z)) + text(right + 6, heights[i] + 4, name, key ? "label" : "tick");
    });
    if (v.l5 != null) {
      const x5 = x(gs.length - m.recent) - step / 2, avg = v.last == null ? sgn(v.l5) : `#${v.last}`;
      o += tag("path", { class: "lab-c-bracket", d: `M${n(x5 + 3)},19V15H${n(right - 1)}V19` });
      o += text((x5 + right) / 2, 10, slim ? `last ${m.recent}: avg ${avg} (dashed)` : `last ${m.recent} games: average ${avg} (dashed line)`, "label", "middle");
    }
    const usd = t ? t.usd : null, band = g => g && g.ub != null && usd ? [g.ub - t.cut * usd, g.ub + t.cut * usd] : null;
    const most = Math.max(40, ...gs.map(g => g.usg || 0), ...gs.map((g, i) => (band(trendOf(i)) || [0, 0])[1]));
    const u = z => U0 - G.UH * Math.max(0, z) / most;
    if (slots) slots.forEach((s, j) => {
      const b = band(s);
      if (b) o += tag("rect", { class: "lab-c-band", x: xs(j) - step / 2, y: u(b[1]), width: step, height: u(b[0]) - u(b[1]) });
      if (s.dnp) {
        o += step < 32 ? `<text class="lab-c-ttick" x="${n(xs(j))}" y="${n(U0 - 30)}" writing-mode="vertical-rl">DNP</text>`
          : text(xs(j), U0 - 6, "DNP", "ttick", "middle");
        if (!slim || (k - 1 - j) % stride === 0) o += text(Math.max(xs(j), G.DATE_W / 2), U0 + 36, s.d, "ttick", "middle");
      }
    });
    const bar = (i, a, b, more) => tag("rect", { x: x(i) - bw / 2, width: bw, y: Math.min(y(a), y(b)), height: Math.abs(y(a) - y(b)), ...more });
    const effects = gs.map(g => g.v - normal(g)), first = f => effects.indexOf(f(...effects));  // a tie: the first game
    gs.forEach((g, i) => {
      const z = normal(g), d = effects[i], hot = d > 0, px = Math.abs(y(g.v) - y(z)), left = x(i) - bw / 2;
      const near = g.v * z > 0 ? (Math.abs(g.v) < Math.abs(z) ? g.v : z) : 0;
      const t = Math.max(0, Math.min(1, (Math.abs(d) - m.color_from) / (m.color_full - m.color_from)));
      o += bar(i, 0, near, { class: "lab-c-normal" });
      if (px > 0.4) o += hot ? bar(i, g.v, z, { class: "lab-c-hot", "fill-opacity": 0.25 + 0.65 * t })
        : tag("rect", { class: "lab-c-lost", x: left + 0.75, width: bw - 1.5, y: Math.min(y(g.v), y(z)) + 0.5, height: Math.max(0.5, px - 1),
          "fill-opacity": 0.1 + 0.28 * t, "stroke-opacity": 0.3 + 0.7 * t });
      const high = Math.max(g.v, z), cut = high > cap, c = (y(g.v) + y(z)) / 2;
      if (px >= 12 && Math.abs(d) >= m.heat_cut && !(cut && Math.abs(c - knee - 6.5) < 8)) {  // not below the slash
        const q = hot ? -3 : 3;
        o += tag("path", { class: hot ? "lab-c-up" : "lab-c-cold", d: `M${n(x(i) - 3.5)},${n(c - q)}H${n(x(i) + 3.5)}L${n(x(i))},${n(c + q)}Z` });
      }
      o += line("actual", left - 2, left + bw + 2, y(g.v));
      if (cut) o += tag("path", { class: "lab-c-cut", d: `M${n(left - 3)},${n(knee + 9)}l${bw + 6},-5` });
      const big = Math.abs(d) >= m.word_cut || (Math.abs(d) >= m.heat_cut && i === first(hot ? Math.max : Math.min));
      const word = big ? (hot ? "hot" : "cold") : "", rank = cut && g.place != null ? `#${g.place}` : "";
      if (word || rank) words.push({ i, word, rank, size: Math.abs(d), at: high <= 0 ? y(Math.min(g.v, z)) + 13 : y(high) - 5 });
      const tr = trendOf(i), f = tr ? tr.uf : null, low = tr && tr.min != null && tr.min < t.usage_min;
      if (g.usg != null) {
        o += tag("rect", { class: FILL[f] || (!tr || low ? "lab-c-use" : "lab-c-normal"), x: left, width: bw, y: u(g.usg), height: Math.max(0.5, U0 - u(g.usg)) });
        if (f) o += text(x(i), u(g.usg) - 4, ARROW[f], "tlabel", "middle");
      }
      o += text(x(i), U0 + 18, g.usg == null ? "–" : String(Math.round(g.usg)), f ? "tlabel" : "ttick", "middle");
      if (!slim || (k - 1 - (pos ? pos[i] : i)) % stride === 0) o += text(Math.max(x(i), G.DATE_W / 2), U0 + 36, g.d, "ttick", "middle");
      const ys = [y(g.v), y(z), y(0)], known = g.x != null;
      const spec = { ctx: `${g.d} vs ${g.opp} · ${g.start ? "start" : "bench"}${g.close ? " · close game" : ""}`,
        value: g.place == null ? sgn(g.v) : `#${g.place}`, label: `${g.place == null ? "value" : "level"} · usage ${pct(g.usg)}`,
        rows: [["Value · normal shooting", `${sgn(g.v)} · ${known ? sgn(g.x) : "–"}`], ["PTS · 3PM", `${g.pts} · ${g.tpm}`],
          ["REB · AST", `${g.reb} · ${g.ast}`], ["STL · BLK", `${g.stl} · ${g.blk}`],
          ["Normal PTS · 3PM", known ? `${g.xpts.toFixed(1)} · ${g.xtpm.toFixed(1)}` : "–"]] };
      if (tr) spec.rows.push([`Usage · average of the ${t.window} before`, `${pct(g.usg)} · ${pct(tr.ub)}`],
        ["Usage this game", low ? `no color: under ${t.usage_min} min` : f ? `${ARROW[f]} ${t.cut} SD or more ${f === "up" ? "above" : "below"}` : "near the baseline"]);
      hits.push({ spec, cx: x(i), box: [left, left + bw, Math.min(...ys), Math.max(...ys)] });
    });
    if (v.l5 != null) o += line("mean", x(gs.length - m.recent) - step / 2, right, y(v.l5), { "stroke-dasharray": "5 3" });
    // The capped bars get their labels first, then the largest effects. A label that has no room loses its word. A
    // label that still has no room does not show. The tooltip card has the same facts.
    const placed = [];
    words.sort((a, b) => !!b.rank - !!a.rank || b.size - a.size).forEach(w => {
      for (const word of w.rank && w.word ? [w.word, ""] : [w.word]) {
        const s = [word, w.rank].filter(Boolean).join(" "), half = s.length * CHAR_W / 2;
        const cx = Math.max(half, Math.min(right + 4 - half, x(w.i)));
        if (placed.some(p => Math.abs(p.cx - cx) < p.half + half && Math.abs(p.at - w.at) < TXT_H)) continue;
        placed.push({ cx, half, at: w.at });
        o += `<text class="lab-c-label lab-c-halo" text-anchor="middle" x="${n(cx)}" y="${n(w.at)}">`
          + (word ? `<tspan class="lab-c-${word}-text">${word}</tspan>` : "") + `${word && w.rank ? " " : ""}${w.rank}</text>`;
        break;
      }
    });
    if (slots) {
      let d = "", open = false;
      slots.forEach((s, j) => {
        if (s.ub == null) { open = false; return; }
        d += open ? `V${n(u(s.ub))}H${n(xs(j) + step / 2)}` : `M${n(xs(j) - step / 2)},${n(u(s.ub))}H${n(xs(j) + step / 2)}`;
        open = true;
      });
      if (d) o += tag("path", { class: "lab-c-mean", d, fill: "none", "stroke-dasharray": "4 3" });
      const last = [...slots].reverse().find(s => s.ub != null);
      if (last) o += text(right + 6, u(last.ub) + 4, `avg ${pct(last.ub)}`, "ttick");
    } else if (v.usual != null) o += line("mean", L, right, u(v.usual)) + text(right + 6, u(v.usual) + 4, `usual ${pct(v.usual)}`, "tick");
    o += text(right + 6, U0 + 18, "usage %", "ttick");
    o += tag("line", { class: "lab-c-cross", x1: 0, x2: 0, y1: T, y2: U0, visibility: "hidden" });
    o += hits.map((h, i) => tag("rect", { class: "lab-c-hit", x: x(i) - step / 2, y: 0, width: step, height: U0 + 22, tabindex: "0", "aria-label": aria(h.spec) })).join("");
    body.innerHTML = `<div class="lc-value"><p class="lab-c-state lc-why">${whyText(v, m)}</p>`
      + `<svg class="lab-chart" viewBox="0 0 ${W} ${H}" role="group" aria-label="The value of each of his last ${k} games on the tier lines, with his usage">${o}</svg>`
      + `<p class="lab-c-state">${stateText(v, m, tall, t)}</p></div>`;
    const svg = body.querySelector("svg"), cross = svg.querySelector(".lab-c-cross");
    svg.querySelectorAll(".lab-c-hit").forEach((r, i) => {
      const { spec, cx, box } = hits[i];
      C.bindTip(r, body, spec, () => {
        const b = svg.getBoundingClientRect(), q = b.width / W;
        return { left: b.left + box[0] * q, right: b.left + box[1] * q, top: b.top + box[2] * q, bottom: b.top + box[3] * q };
      });
      C.bindCrosshair(r, cross, n(cx));  // after bindTip(): see the order note of bindCrosshair()
    });
    return slim ? wide : 0;
  };

  C.fill.value = (body, p, d) => {
    const v = p.value, m = d.meta.value;
    if (!v || !m || !v.games) {
      body.innerHTML = `<div class="lab-c-empty lc-empty">${esc((v && v.empty) || "No value chart yet.")}</div>`;
      return;
    }
    const h3 = body.previousElementSibling;
    if (h3) h3.insertAdjacentHTML("beforeend", ` <span class="lc-lab">${headText(v, m)}</span>`);
    // A new panel width below SLIM, or a change to or from it, draws the chart again.
    let shown = draw(body, v, m, p.trend);
    new ResizeObserver(() => {
      const wide = body.clientWidth;
      if (wide && (wide < G.SLIM ? wide : 0) !== shown) shown = draw(body, v, m, p.trend);
    }).observe(body);
  };
})();"""


def script():
    """The script of the quadrant, with the sizes of GEOMETRY and core/chart.py. It runs after the card script."""
    return (
        _SCRIPT.replace("__GEOMETRY__", json.dumps(GEOMETRY))
        .replace("__CHAR_W__", str(chart.CHAR_W))
        .replace("__TXT_H__", str(chart.TXT_H))
    )
