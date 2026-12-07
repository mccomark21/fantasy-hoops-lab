"""The Role quadrant of the player card: a glass of competitive minutes for each game.

SCRIPT adds LabCard.fill.role to the card script of core/profile.py. It draws the "role" field of a player record
(players/role.py). Each of the last SHOWN games is one glass:
- The height of the glass is the competitive minutes of the game. A regulation game that is never decided has 48.
- The solid fill is his competitive minutes (the hero mark).
- The light fill on it is his minutes after the game was decided. When his total minutes pass the rim, the glass
  overflows: the part above the rim is wider than the glass.
The number in a glass is the percent of the competitive minutes that he played.
The quadrant head gets the share of the competitive minutes. The state line gives the close-game minutes,
the rolling minutes and the normal range of the Minutes signal, or the DESIGN.md "Thin data" text.
LabCard.role.draw(role) gives the SVG text and the hit columns with no DOM, so a test can run it in Node.
LabCard.bindTip() and LabCard.bindCrosshair() (core/profile.py) show the tooltip card and the crosshair.
The marks use the classes of core/chart.py. STYLE holds the styles of the quadrant labels. METHODS gives the Role line of
the methods note. profile.FILLS lists the module, so profile.modal() adds STYLE and script(). It writes no files.
"""

from fantasyhoops.core import chart

STYLE = """/* The Role quadrant (issue 187): the bold words of the head labels and the state line. */
.lab-card .lc-q h3 .lc-lab b { color: var(--lab-ink); font-weight: 800; }
.lab-card .lc-chart { position: relative; }
.lab-card p.lab-c-state { margin: 2px 0 0; color: var(--lab-mute); }
.lab-card p.lab-c-state b { color: var(--lab-ink); }"""

# The Role line of the methods note (the "i" icon). The JS function gives "" when no player has a role field.
METHODS = r"""(p, d) => {
  const r = p.role || (d.players.find(x => x.role) || {}).role;
  if (!r) return "";
  return "<li><b>Role.</b> A glass is the competitive minutes of a game: the minutes while neither team has about a 99% "
    + "chance to win. The solid fill is the part that he played. The light fill is his minutes while the game was "
    + "decided. The number is the percent of the competitive minutes that he played. Minutes signal: "
    + `the ${r.window}-game average of his total minutes is outside the normal range, the season mean ± 2 × spread / `
    + `√${r.window}. The spread mixes his own spread with a league spread worth 4 games.</li>`;
}"""

# The sizes of the label placement come from core/chart.py.
_PLACE = {
    "__CHAR_W__": chart.CHAR_W,
    "__END_GAP__": chart.END_GAP,
    "__END_DX__": chart.END_DX,
}


def script():
    """SCRIPT with the label placement sizes of core/chart.py."""
    out = SCRIPT
    for key, value in _PLACE.items():
        out = out.replace(key, chart._n(value))
    return out


SCRIPT = r"""(() => {
  const LC = window.LabCard;
  if (!LC) return;
  // The canvas and the plot margins. SHOWN: the last games on the chart, so that each glass stays wide enough.
  const W = 580, H = 268, L = 30, R = 92, T = 14, B = 238, SHOWN = 10;
  const CW = __CHAR_W__, GAP = __END_GAP__, EDX = __END_DX__;
  const FULL = 48, QUARTER = 12;  // the minutes of a regulation game and of a quarter
  const esc = LC.esc;
  const n = v => { const t = (+v).toFixed(2).replace(/\.?0+$/, ""); return t === "-0" ? "0" : t; };
  const f1 = v => v == null ? "–" : v.toFixed(1);
  const sgn = (v, digits) => {
    const t = Math.abs(v).toFixed(digits);
    return +t === 0 ? "±0" : (v > 0 ? "+" : "−") + t;
  };
  const tw = s => s.length * CW;
  const attrs = a => Object.entries(a).map(([k, v]) => ` ${k}="${typeof v === "number" ? n(v) : esc(v)}"`).join("");
  const tag = (name, a) => `<${name}${attrs(a)}/>`;
  const text = (x, y, s, cls, anchor) => `<text class="${cls}" x="${n(x)}" y="${n(y)}"`
    + (anchor ? ` text-anchor="${anchor}"` : "") + `>${esc(s)}</text>`;
  const path = pts => "M" + pts.map(([x, y]) => `${n(x)},${n(y)}`).join("L");
  // End labels less than GAP apart move apart by the same amount, and stay between lo and hi.
  const apart = (ys, lo, hi) => {
    const at = ys.map((y, i) => [y, i]).sort((p, q) => p[0] - q[0]);
    for (let pass = 0; pass < 20; pass++) {
      for (let i = 1; i < at.length; i++) {
        const d = GAP - (at[i][0] - at[i - 1][0]);
        if (d > 0) { at[i - 1][0] -= d / 2; at[i][0] += d / 2; }
      }
      at[0][0] = Math.max(lo, at[0][0]);
      at[at.length - 1][0] = Math.min(hi, at[at.length - 1][0]);
    }
    const out = [];
    at.forEach(([y, i]) => { out[i] = y; });
    return out;
  };
  const ctx = g => `${g.d} vs ${g.opp} · ${g.start ? "start" : "bench"}` + (g.close ? " · close game" : "");
  const after = g => g.comp == null ? 0 : Math.max(0, +(g.min - g.comp).toFixed(1));
  const pct = g => g.comp == null || !g.gcomp ? null : 100 * g.comp / g.gcomp;
  // The SVG text of the chart and its hit columns. role: the "role" field of a player record.
  function draw(role) {
    const from = Math.max(0, role.games.length - SHOWN), gs = role.games.slice(from);
    const k = gs.length, last = gs[k - 1];
    const size = g => g.gcomp == null ? FULL : g.gcomp, comp = g => g.comp == null ? g.min : g.comp;
    const top = Math.max(FULL, ...gs.map(g => Math.max(size(g), g.min)));
    const y = v => B - (B - T) * v / top;
    const step = (W - L - R) / Math.max(k, 8), x = i => L + step * (i + 0.5), right = L + step * k;
    // The glass is a tumbler: each height v has the half width half(v), so a short glass is a full glass cut lower. The
    // fill is PAD inside the walls. The spill above the rim is SPILL wider than the walls.
    const PAD = 2.5, SPILL = 2.5, wide = Math.min(44, step * 0.96) / 2 - SPILL, half = v => wide * (0.82 + 0.18 * v / top);
    const part = (i, lo, hi, dx, cls) => hi - lo <= 0 ? "" : tag("path", { class: cls, d: path([[x(i) - half(lo) - dx, y(lo)],
      [x(i) - half(hi) - dx, y(hi)], [x(i) + half(hi) + dx, y(hi)], [x(i) + half(lo) + dx, y(lo)]]) + "Z" });
    const glass = (i, v) => {
      const w = half(0), base = B + PAD;
      return tag("path", { class: "lab-c-glass", d: path([[x(i) - half(v), y(v)], [x(i) - w, base], [x(i) + w, base], [x(i) + half(v), y(v)]]) })
        + tag("line", { class: "lab-c-base", x1: x(i) - w, x2: x(i) + w, y1: base, y2: base });
    };
    let out = "", labels = "";
    for (let t = 0; t <= FULL; t += QUARTER) out += text(L - 6, y(t) + 4, String(t), "lab-c-tick", "end");
    gs.forEach((g, i) => {
      const c = comp(g), v = size(g);
      out += glass(i, v) + part(i, 0, c, -PAD, "lab-c-fill") + part(i, c, Math.min(g.min, v), -PAD, "lab-c-late");
      out += part(i, v, g.min, SPILL, "lab-c-late");  // the overflow
      // The percent sits in the solid fill, under its surface. A low fill has no room, so the percent sits above the level.
      if (pct(g) != null) {
        const s = `${Math.round(pct(g))}%`, deep = B - y(c) >= 22;
        labels += text(x(i), deep ? y(c) + 15 : y(g.min) - 6, s, deep ? "lab-c-on" : "lab-c-label", "middle");
      }
    });
    const ends = [[y(size(last)), `game ${f1(size(last))} min`, "lab-c-tick"], [y(comp(last)), `played ${f1(comp(last))}`, "lab-c-label"]];
    const ly = apart(ends.map(e => e[0]), T + 4, B - 4);
    ends.forEach(([, s, cls], i) => { labels += text(right + EDX, ly[i] + 4, s, cls); });
    // A date under each game. With many games, every kth date, from the last game back, so that no two touch.
    const every = Math.max(1, Math.ceil((Math.max(...gs.map(g => tw(g.d))) + 6) / step));
    gs.forEach((g, i) => { if ((k - 1 - i) % every === 0) labels += text(x(i), H - 8, g.d, "lab-c-tick", "middle"); });
    const cols = gs.map((g, i) => {
      const share = pct(g);
      const spec = { ctx: ctx(g), value: share == null ? "–" : `${Math.round(share)}%`, label: "of competitive minutes",
        rows: [["Competitive", `${f1(g.comp)} of ${f1(g.gcomp)} min`],
          ["Total", `${f1(g.min)} min` + (after(g) ? ` (${f1(after(g))} after)` : "")]] };
      return { x: x(i), left: x(i) - step / 2, width: step, half: wide + SPILL, top: y(Math.max(size(g), g.min)), bottom: B, spec };
    });
    const hit = cols.map((c, i) => tag("rect", { class: "lab-c-hit", x: c.left, y: T, width: c.width, height: B + 6 - T,
      tabindex: "0", "data-i": String(i), "aria-label": `${c.spec.ctx}. ${c.spec.value} ${c.spec.label}. `
        + c.spec.rows.map(([a, b]) => `${a} ${b}`).join(". ") })).join("");
    const cross = tag("line", { class: "lab-c-cross", x1: 0, x2: 0, y1: T, y2: B + 6, visibility: "hidden" });
    const svg = `<svg class="lab-chart" viewBox="0 0 ${W} ${H}" role="group" aria-label="Competitive minutes that he played in each game">`
      + out + labels + cross + hit + "</svg>";
    return { svg, cols };
  }
  const trend = (now, all, digits, win) => {
    if (now == null) return "";
    const t = sgn(now - all, digits);
    return t === "±0" ? ` ±0 last ${win}` : ` ${now > all ? "▲" : "▼"} ${t} last ${win}`;
  };
  function heads(role) {
    const share = role.share == null ? "Played <b>–</b>" : `Played <b>${Math.round(role.share)}%</b> of competitive min`
      + trend(role.share_last, role.share, 0, role.window);
    return `<span class="lc-lab">${share}</span>`;
  }
  // The state line: the close-game minutes, then the numbers of the Minutes signal.
  function state(role) {
    const k = role.games.length;
    const close = role.close_n ? `Close games ${role.close_n} of ${k}: ${f1(role.close_min)} min`
      + (role.other_min == null ? "." : ` (${f1(role.other_min)} in others).`) : `Close games 0 of ${k}.`;
    const key = `Light fill: after the game was decided.${k > SHOWN ? ` Last ${SHOWN} of ${k} games.` : ""}`;
    if (role.state[0]) return `<b>${esc(role.state[0])}</b> ${esc(role.state[1].split(". ")[0].replace(/\.$/, ""))}. ${close}<br>${key}`;
    return `${key}<br>${close} Total min: ${role.window}-game ${f1(role.roll[k - 1])}, normal range ${f1(role.lo)}–${f1(role.hi)}.`;
  }
  LC.role = { draw, heads, state };
  LC.fill.role = (body, p) => {
    const role = p.role;
    if (!role || !role.games || !role.games.length) {
      body.innerHTML = '<div class="lab-c-empty lc-empty">No games in the rotation log: no minutes chart.</div>';
      return;
    }
    const h3 = body.previousElementSibling;
    if (h3) h3.insertAdjacentHTML("beforeend", heads(role));
    const { svg, cols } = draw(role);
    body.innerHTML = `<div class="lc-chart">${svg}</div><p class="lab-c-state">${state(role)}</p>`;
    const el = body.querySelector("svg"), cross = el.querySelector(".lab-c-cross");
    el.querySelectorAll(".lab-c-hit").forEach(r => {
      const c = cols[+r.dataset.i];
      const markAt = () => {
        const b = el.getBoundingClientRect(), s = b.width / W, t = b.height / H;
        return { left: b.left + (c.x - c.half) * s, right: b.left + (c.x + c.half) * s,
          top: b.top + c.top * t, bottom: b.top + c.bottom * t };
      };
      LC.bindTip(r, body, c.spec, markAt);
      LC.bindCrosshair(r, cross, n(c.x));
    });
  };
})();"""
