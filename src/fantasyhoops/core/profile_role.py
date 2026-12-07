"""The Role quadrant of the player card: the rotation lanes of his last games (#280).

SCRIPT adds LabCard.fill.role to the card script of core/profile.py. It draws the "role" field of a player record
(players/role.py). Each game is one lane on the game clock, the newest on top:
- A bar is his time on the floor. Each quarter has its own color. Overtime is neutral.
- A faint bar is garbage time (core/rotation.py garbage_start()).
- An outlined box is the last 5 minutes of a close game. At the right, the row says "closed" or his minutes in the box.
- A small number is a personal foul, over its time. Numbers 5 and 6 are bold.
The average minutes of each quarter are under its label. The quadrant head gives the starts, the closes and the
minutes. The note under the chart explains the marks and says which games have foul data.
A panel less than SLIM px wide gets its own drawing at its real width, so the text keeps its size on a phone. A resize
draws the chart again.
LabCard.role.draw(role, width) gives the SVG text and the hit rows with no DOM, so a test can run it in Node.
LabCard.bindTip() (core/profile.py) shows the tooltip card. The marks use the classes of core/chart.py. STYLE holds the
styles of the quadrant labels. METHODS gives the Role line of the methods note. profile.FILLS lists the module, so
profile.modal() adds STYLE and script(). It writes no files.
"""

STYLE = """/* The Role quadrant (issue 187): the bold words of the head labels and the state line. */
.lab-card .lc-q h3 .lc-lab b { color: var(--lab-ink); font-weight: 800; }
.lab-card .lc-chart { position: relative; }
.lab-card p.lab-c-state { margin: 2px 0 0; color: var(--lab-mute); }
.lab-card p.lab-c-state b { color: var(--lab-ink); }"""

# The Role line of the methods note (the "i" icon). The JS function gives "" when no player has a role field.
METHODS = r"""(p, d) => {
  const r = p.role || (d.players.find(x => x.role) || {}).role;
  if (!r) return "";
  return "<li><b>Role.</b> His last 10 games played. Garbage time: the last part of a game, after the leader has about "
    + "a 99% chance to win for good. The lead is 10 or more when it starts, and it never falls to 5 or fewer after that. "
    + `Close game: the margin is 5 points or fewer at some time in the last ${r.late} minutes of the fourth quarter or of `
    + `an overtime. Closed: he played half or more of the last ${r.late} minutes of a close game. Fouls: ESPN `
    + "play-by-play, with no technical fouls. Minutes signal: "
    + `the ${r.window}-game average of his total minutes is outside the normal range, the season mean ± 2 × spread / `
    + `√${r.window}. The spread mixes his own spread with a league spread worth 4 games.</li>`;
}"""


def script():
    """The browser script of the quadrant."""
    return SCRIPT


SCRIPT = r"""(() => {
  const LC = window.LabCard;
  if (!LC) return;
  // The canvas width, the panel width that gets its own drawing, the top of the lanes, and the row and bar heights.
  const WIDE = 580, SLIM = 500, T = 42, ROW = 22, BAR = 7;
  const QUARTER = 720, REG = 2880;  // seconds
  const FOUL_GAP = 9;  // the smallest gap between two foul numbers
  const COLORS = ["lab-c-qone", "lab-c-qtwo", "lab-c-qthree", "lab-c-qfour", "lab-c-ot"];
  const esc = LC.esc;
  const n = v => { const t = (+v).toFixed(2).replace(/\.?0+$/, ""); return t === "-0" ? "0" : t; };
  const tag = (name, a) => `<${name}${Object.entries(a).map(([k, v]) => ` ${k}="${typeof v === "number" ? n(v) : esc(v)}"`).join("")}/>`;
  const text = (x, y, s, cls, anchor) => `<text class="${cls}" x="${n(x)}" y="${n(y)}"`
    + (anchor ? ` text-anchor="${anchor}"` : "") + `>${esc(s)}</text>`;
  const sum = a => a.reduce((s, v) => s + v, 0);
  const avg = gs => (sum(gs.map(g => g.min)) / gs.length).toFixed(1);
  const widthOf = w => w && w < SLIM ? w : WIDE;
  const ctx = g => `${g.d} vs ${g.opp} · ${g.start ? "start" : "bench"}` + (g.close ? " · close game" : "");
  // His time on the floor as [from, to, the index of COLORS, garbage time], cut at the quarters and at the garbage time.
  const bars = g => {
    const cuts = [QUARTER, 2 * QUARTER, 3 * QUARTER, REG, g.garbage].filter(c => c != null).sort((a, b) => a - b), out = [];
    for (let i = 0; i < g.on.length; i += 2) {
      const at = [g.on[i], ...cuts.filter((c, j) => c > g.on[i] && c < g.on[i + 1] && c !== cuts[j - 1]), g.on[i + 1]];
      for (let j = 1; j < at.length; j++) out.push([at[j - 1], at[j], Math.min(4, Math.floor(at[j - 1] / QUARTER)), g.garbage != null && at[j - 1] >= g.garbage]);
    }
    return out;
  };
  const minutes = (bs, want) => sum(bs.filter(want).map(b => b[1] - b[0])) / 60;
  // Foul numbers less than FOUL_GAP apart move apart by the same amount. They stay between lo and hi.
  const apart = (xs, lo, hi) => {
    const at = xs.slice();
    for (let pass = 0; pass < 40; pass++) {
      for (let i = 1; i < at.length; i++) {
        const d = FOUL_GAP - at[i] + at[i - 1];
        if (d > 0) { at[i - 1] -= d / 2; at[i] += d / 2; }
      }
      if (at.length) { at[0] = Math.max(lo, at[0]); at[at.length - 1] = Math.min(hi, at[at.length - 1]); }
    }
    return at;
  };
  // The SVG text of the chart and its hit rows. role: the "role" field of a player record. width: the panel width.
  function draw(role, width) {
    const W = widthOf(width), slim = W < SLIM, late = role.late * 60;
    const L = slim ? 74 : 80, R = slim ? 100 : 116, cMin = W - R + (slim ? 26 : 34), cClose = cMin + (slim ? 8 : 12);
    const gs = role.games.slice().reverse(), k = gs.length, end = Math.max(REG, ...gs.map(g => g.end));
    const x = s => L + (W - R - L) * s / end, bottom = T + ROW * k, H = bottom + 2;
    const all = gs.map(bars);
    let out = text(0, 22, "avg min", "lab-c-tick") + text(cMin, 9, "min", "lab-c-tick", "end") + text(cMin, 22, avg(gs), "lab-c-label", "end");
    for (let q = 0; q < 4; q++) {
      const mid = x(QUARTER * (q + 0.5));
      out += tag("rect", { class: COLORS[q], x: mid - 17, y: 1.5, width: 7, height: 7 }) + text(mid + 2, 9, `Q${q + 1}`, "lab-c-tick", "middle")
        + text(mid, 22, (sum(all.map(bs => minutes(bs, b => b[2] === q))) / k).toFixed(1), "lab-c-label", "middle");
      if (q) out += tag("line", { class: "lab-c-break", x1: x(QUARTER * q), x2: x(QUARTER * q), y1: T, y2: bottom });
    }
    if (end > REG) out += tag("line", { class: "lab-c-break", x1: x(REG), x2: x(REG), y1: T, y2: bottom }) + text(x((REG + end) / 2), 9, "OT", "lab-c-tick", "middle");
    // The bracket names the boxes. It sits over the boxes of the regulation games, else over the box of the newest OT game.
    const close = gs.filter(g => g.close), named = close.find(g => g.end <= REG) || close[0];
    if (named) {
      out += tag("path", { class: "lab-c-bracket", d: `M${n(x(named.end - late))},${T}V${T - 4}H${n(x(named.end))}V${T}` })
        + text(x(named.end), T - 8, `last ${role.late} min, close game`, "lab-c-tick", "end");
    }
    let fouls = "";
    const rows = gs.map((g, i) => {
      const cy = T + ROW * i + ROW / 2 + 2, bs = all[i];
      out += tag("line", { class: "lab-c-track", x1: x(0), x2: x(g.end), y1: cy, y2: cy });
      bs.forEach(([a, b, q, faint]) => {
        const r = { x: x(a), y: cy - BAR / 2, width: Math.max(0.8, x(b) - x(a)), height: BAR };
        if (faint) out += tag("rect", { class: "lab-c-under", ...r });  // the track does not show through a faint bar
        out += tag("rect", { class: COLORS[q] + (faint ? " lab-c-faint" : ""), ...r });
      });
      const from = g.end - late;
      const inBox = sum(bs.map(([a, b]) => Math.max(0, b - Math.max(a, from)))) / 60;
      // Below the half, round down, so that a row with no "closed" never shows the half.
      const boxMin = (inBox < role.late / 2 ? Math.floor(inBox * 10 + 1e-6) / 10 : inBox).toFixed(1);
      if (g.close) out += tag("rect", { class: "lab-c-bracket", x: x(from), y: cy - 6.5, width: x(g.end) - x(from), height: 13 });
      apart((g.fouls || []).map(x), x(0), x(end)).forEach((v, j) => {
        fouls += text(v, cy - 5, String(j + 1), (j > 3 ? "lab-c-trouble" : "lab-c-foul") + " lab-c-halo", "middle");
      });
      out += text(0, cy + 4, g.d, "lab-c-tick") + text(slim ? 38 : 42, cy + 4, g.opp, "lab-c-tick")
        + text(cMin, cy + 4, String(Math.round(g.min)), "lab-c-label", "end");
      if (g.close) out += text(cClose, cy + 4, g.closed ? "closed" : `${boxMin} of ${role.late} min`, g.closed ? "lab-c-label" : "lab-c-tick");
      const ot = g.end > REG;
      const spec = { ctx: ctx(g), value: g.min.toFixed(1), label: "min", rows: [
        ["Q1 · Q2 · Q3 · Q4", [0, 1, 2, 3].map(q => minutes(bs, b => b[2] === q).toFixed(1)).join(" · ")],
        [ot ? "OT · garbage time" : "Garbage time", (ot ? `${minutes(bs, b => b[2] === 4).toFixed(1)} · ` : "") + `${minutes(bs, b => b[3]).toFixed(1)} min`],
        g.fouls ? ["Fouls", String(g.fouls.length)] : [`Last ${role.late} minutes`, `${boxMin} min`]] };
      return { y: cy - ROW / 2, left: x(0), right: x(g.end), top: cy - 8, bottom: cy + 8, spec };
    });
    const hit = rows.map((r, i) => tag("rect", { class: "lab-c-hit", x: 0, y: r.y, width: W, height: ROW, tabindex: "0", "data-i": String(i),
      "aria-label": `${r.spec.ctx}. ${r.spec.value} ${r.spec.label}. ` + r.spec.rows.map(([a, b]) => `${a} ${b}`).join(". ") })).join("");
    const svg = `<svg class="lab-chart" viewBox="0 0 ${n(W)} ${H}" role="group" aria-label="His time on the floor in each of his last ${k} games">`
      + out + fouls + hit + "</svg>";
    return { svg, rows, W };
  }
  function heads(role) {
    const gs = role.games, close = gs.filter(g => g.close);
    const closed = close.length ? `Closed <b>${close.filter(g => g.closed).length} of ${close.length}</b> close game${close.length > 1 ? "s" : ""}` : "No close games";
    return `<span class="lc-lab">Started <b>${gs.filter(g => g.start).length} of ${gs.length}</b> · ${closed} · <b>${avg(gs)}</b> min</span>`;
  }
  const list = days => days.length > 1 ? `${days.slice(0, -1).join(", ")} and ${days[days.length - 1]}` : days[0];
  // The games with foul data, in few words. The collector adds fouls to new games only, so the newest games have them.
  function foulNote(gs) {
    const has = gs.filter(g => g.fouls), none = gs.filter(g => !g.fouls), days = a => esc(list(a.map(g => g.d)));
    if (!has.length) return "No foul data for these games.";
    const key = "Small numbers: his fouls, in order.";
    if (!none.length) return key;
    if (has.length > 3 && gs.slice(0, has.length).every(g => g.fouls)) return `${key} <b>Foul data only from ${esc(has[has.length - 1].d)} on.</b>`;
    return has.length > 3 && none.length <= 3 ? `${key} <b>No foul data for ${days(none)}.</b>` : `${key} <b>Foul data only for ${days(has)}.</b>`;
  }
  function state(role) {
    const gs = role.games.slice().reverse(), close = gs.filter(g => g.close), out = [];
    if (role.n < role.flag_min) out.push(`<b>Few games:</b> ${role.n} played. The Minutes signal needs ${role.flag_min}.`);
    out.push("Faint bar: garbage time." + (close.length ? ` Closed: he played half or more of the boxed ${role.late} minutes.` : ""));
    out.push((close.some(g => g.end > REG) ? "OT game: the box is in the last OT. " : "") + foulNote(gs));
    return out.join("<br>");
  }
  LC.role = { draw, heads, state };
  LC.fill.role = (body, p) => {
    const role = p.role;
    if (!role || !role.games || !role.games.length) {
      body.innerHTML = '<div class="lab-c-empty lc-empty">No games in the rotation log: no rotation lanes.</div>';
      return;
    }
    const h3 = body.previousElementSibling;
    if (h3) h3.insertAdjacentHTML("beforeend", heads(role));
    body.innerHTML = `<div class="lc-chart"></div><p class="lab-c-state">${state(role)}</p>`;
    const box = body.querySelector(".lc-chart");
    let drawn = 0;
    const paint = () => {
      const { svg, rows, W } = draw(role, body.clientWidth);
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
