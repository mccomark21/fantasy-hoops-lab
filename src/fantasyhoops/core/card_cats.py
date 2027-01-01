"""The "Categories and Luck" quadrant of the player card: his games, his average and the expected value.

script() sets LabCard.fill.cats (core/profile.py). It joins the "cats" field of a player (players/categories.py and
players/spread.py) and his "luck" field (players/luck.py card_record()):
- The verdict line: "Overperforming", "Underperforming" (each also with "Slightly") or "As expected", then the luck
  percentile and the rank among all players with a luck.
- One row for each category. At the left: the percentile of his season line in the pool ("now"), its bar and the punt
  weight. In the middle: the box plot of his games and his average (the large dot), on a linear scale that is the same
  for each player. Below the box: the expected value (the gray tick) and a bar from it to the average.
- At the right of a row: the luck z on one scale for all categories. The zones step at players/luck.py ZONES.
lab-hot (red) is actual above expected. lab-cold (blue) is actual below expected. Gray is within the first zone.
The average of a category that is ready comes from the tracking stats ("act"), so average − expected is the difference. The box
comes from the game log. A note gives the game-log average when it differs. A category that is not ready shows the
game-log average. The card names no data provider, because the owner shares screenshots of it.
When the two sources have a different number of games, the head, the note and the tooltip card give both.
The chart draws at the real width of its panel, so 1 SVG unit is 1px. A new width draws it again and keeps the focus.
A player with no "cats" field gets the verdict line and the "No data" box. A row is a tab stop. LabCard.bindTip()
shows its tooltip card. profile.FILLS lists the module, so profile.modal() adds STYLE and script(). The module writes
no files.
"""

import json

from fantasyhoops.core import chart, tokens

NO_DATA = "No projection: no category ranks."  # the text of the "No data" box

# The chart sizes in px. SLIM: a panel below this width uses "slim", else "wide". T: the top of the first row.
# ROW: the height of a row. BOX: the height of a box. Z: the z at each end of the luck strip.
# L: the left end of the stat scale. R: the width of the luck column. GAP: the space between the stat scale and the luck
# column. PCT: the width of the percentile bar.
GEOMETRY = {
    "SLIM": 480,
    "T": 22,
    "ROW": 92,
    "BOX": 22,
    "Z": 3.5,
    "wide": {"L": 92, "R": 158, "GAP": 26, "PCT": 62},
    "slim": {"L": 64, "R": 104, "GAP": 16, "PCT": 44},
}

STYLE = """/* The Categories and Luck quadrant: the heading label, the verdict line and the notes. */
.lab-card .lc-q h3 .lc-lab { font-size: 12px; font-weight: 700; font-stretch: 100%; text-transform: none;
  color: var(--lab-mute); }
.lab-card .lc-cats svg { overflow: visible; }
.lab-card .lc-cats .lc-verdict { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 10px;
  margin: 2px 0 8px; color: var(--lab-mute); font-size: 12px; }
.lab-card .lc-cats .lc-verdict b { color: var(--lab-ink); font-weight: 900; font-stretch: 75%; font-size: 20px;
  line-height: 1; }
.lab-card .lc-cats .lc-verdict strong { color: var(--lab-ink); font-weight: 800; }
.lab-card .lc-cats .lab-c-state { margin: 6px 0 0; }
.lab-card .lc-cats .lc-verdict b.hot, .lab-card .lc-cats .lab-c-state b.hot { color: var(--lab-hot); }
.lab-card .lc-cats .lc-verdict b.cold, .lab-card .lc-cats .lab-c-state b.cold { color: var(--lab-cold); }"""

# The lines of the methods note (the "i" icon). The Categories line uses the cats of the player or, with none, of a
# player of the file. A file with no cats has no Categories line. A file with no Luck meta has no Luck line.
METHODS = r"""(p, d) => {
  const c = p.cats || (d.players.find(x => x.cats) || {}).cats, m = d.meta.luck, esc = LabCard.esc;
  let out = "";
  if (c && c.rows && c.rows.length) {
    const ks = c.rows.map(r => `${esc(r.cat)} ${r.k}`).join(", ");
    out += "<li><b>Categories.</b> The box is the middle half of his games in the game log, and the line in it is the median. A "
      + "whisker ends at his last game within 1.5 box widths. A small dot is a game outside the whiskers. The large dot "
      + "is his average: from the tracking stats when the luck of the category is ready, else from the game log. "
      + "Swing: his SD / the usual SD of a player with his average (10 or more games). "
      + `Percentile: his place in the pool, the top ${c.pool} players by projected value. It ranks the season line, `
      + `shrunk toward a target: (n × season + k × target) / (n + k), with n games and k in games: ${ks}. The target is `
      + "the expected makes per game of the Luck page when the category is ready there (AST, REB, 3PM). Else it is the "
      + "projection.</li>";
  }
  if (m) {
    const need = Object.entries(m.min_chances).map(([cat, n]) => `${esc(cat)} ${n}`).join(", ");
    out += "<li><b>Luck.</b> The numbers of the Luck page. Expected = his chances × his baseline rate (his 2025-26 rate, "
      + "shrunk toward the league rate). Chances: PTS shots (each kind of shot has its own rate), REB rebound chances, AST "
      + "potential assists, 3PM 3-point attempts, BLK contested 2-point shots, STL deflections. z = (actual − expected) / "
      + "the spread of chance. Luck = the sum of the z / the square root of their count, corrected for the 3-pointers that "
      + "PTS and 3PM share. Luck percentile: 99 is the luckiest. Under 1 from 0: as expected. From 2: no "
      + `"slightly". A real change of skill also moves it. A category needs ${m.min_games} games and these chances: ${need}.`
      + (p.luck && p.luck.z != null ? ` The overall luck of ${esc(p.name)}: ${LabCard.val(p.luck.z)}.</li>` : "</li>");
  }
  return out;
}"""

_SCRIPT = r"""(() => {
  const C = window.LabCard, G = __GEOMETRY__, R_AVG = __R_AVG__, R_OUT = __R_OUT__, CHAR_W = __CHAR_W__;
  const esc = C.esc, NO_DATA = "__NO_DATA__";
  const n2 = v => String(Math.round(v * 100) / 100);
  const f1 = v => v == null ? "–" : (Math.round(v * 10) / 10).toFixed(1);
  const f2 = v => v == null ? "–" : v.toFixed(2);
  const sgn = v => { const t = Math.abs(v).toFixed(2); return (+t === 0 ? "" : v > 0 ? "+" : "−") + t; };
  const ord = v => {
    const n = Math.round(v), t = n % 100;
    return n + ((t >= 11 && t <= 13) ? "th" : ({ 1: "st", 2: "nd", 3: "rd" }[n % 10] || "th"));
  };
  const count = k => `${k} ${k === 1 ? "game" : "games"}`;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const tag = (t, a) => `<${t}${Object.entries(a).map(([k, v]) => ` ${k}="${typeof v === "number" ? n2(v) : esc(v)}"`).join("")}/>`;
  const text = (x, y, s, kind, anchor) => `<text class="lab-c-${kind}" x="${n2(x)}" y="${n2(y)}"`
    + (anchor ? ` text-anchor="${anchor}"` : "") + `>${esc(s)}</text>`;
  const flat = (kind, x1, x2, y) => tag("line", { class: `lab-c-${kind}`, x1, y1: y, x2, y2: y });
  const up = (kind, x, y1, y2) => tag("line", { class: `lab-c-${kind}`, x1: x, y1, x2: x, y2 });
  const rect = (kind, x, y, width, height) => tag("rect", { class: `lab-c-${kind}`, x, y, width, height });
  const dot = (kind, cx, cy, r) => tag("circle", { class: `lab-c-${kind}`, cx, cy, r });
  // The chances that each category counts, for the tooltip card.
  const CHANCES = { PTS: "Shots (FGA + FTA)", REB: "Rebound chances", AST: "Potential assists", "3PM": "3-point attempts", BLK: "Contested 2s", STL: "Deflections" };
  const sideOf = (z, m) => Math.abs(z) < m.zones[0] ? "near" : z > 0 ? "hot" : "cold";

  // The tracked games of the player when they differ from his logged games, else null.
  const otherGames = (c, luck) => luck && luck.gp !== c.games ? luck.gp : null;
  // One row for each category of cats, with the luck of the category. A ready category takes "act" of luck as its
  // average. The game log (avg) and the tracking stats (act) differ for some players.
  const join = (c, luck, m) => c.rows.map(r => {
    const k = luck && luck.rows.find(q => q.cat === r.cat);
    if (k && k.z != null) {
      return { ...r, ready: true, ch: k.ch, val: k.act, exp: k.exp, z: k.z, luckPct: k.pct, diff: +(k.act - k.exp).toFixed(2),
        side: sideOf(k.z, m), differs: r.avg != null && f2(r.avg) !== f2(k.act) };
    }
    const need = !k ? "no tracking stats" : luck.gp < m.min_games ? `${luck.gp} of ${m.min_games} games`
      : `${k.n} of ${m.min_chances[r.cat]} chances`;
    return { ...r, ready: false, ch: k ? k.ch : null, val: r.avg, need };
  });

  const verdict = (luck, m) => {
    if (!luck || luck.z == null) {
      const why = !luck ? "No tracking stats for this player." : luck.gp < m.min_games
        ? `Too few games for luck: ${luck.gp} of ${m.min_games}.` : "Too few chances for luck in each category.";
      return `<p class="lc-verdict"><b>No luck yet</b><span>${why}</span></p>`;
    }
    // The rank counts from the nearer end.
    const n = m.players, last = n - luck.rank + 1, [place, word] = luck.rank <= last ? [luck.rank, "luckiest"] : [last, "unluckiest"];
    const ready = luck.rows.filter(r => r.z != null).length, all = luck.rows.length;
    return `<p class="lc-verdict"><b class="${sideOf(luck.z, m)}">${esc(luck.verdict)}</b>`
      + `<span><strong>${ord(luck.pct)} percentile luck</strong> · ${place === 1 ? "" : `${ord(place)} `}${word} of ${n} players`
      + `${ready < all ? ` from ${ready} of ${all} categories` : ""}</span></p>`;
  };

  const KEY = "Dot: his average ± SD. Box: the middle half of his games. Line in the box: the median. Gray tick: the "
    + 'expected value. <b class="hot">Red</b> or <b class="cold">blue</b> bar: the part from luck. Gray bar: within 1 SD.<br>'
    + "Right: luck in SD from expected, on one scale for all categories. A real change of skill also moves luck.";
  // The key of the marks, then the notes that depend on the player.
  const state = (c, rows, gp) => {
    const out = [KEY], { most, least } = c.swing_note;
    if (!c.games) out.push("<b>No games yet:</b> the percentile ranks his projection.");
    else if (c.games < 5) out.push(`<b>Too few games for a box:</b> ${c.games} of 5. Each small dot is a game.`);
    const part = (word, s) => s ? [`<b>${esc(s[0])}</b> ${word} (${s[1].toFixed(1)}×)`] : [];
    const swings = [...part("swings more", most), ...part("is steadier", least)];
    if (swings.length) out.push(`SD vs usual for his average: ${swings.join(", ")}.`);
    const differ = rows.filter(r => r.differs).map(r => `${esc(r.cat)} ${f2(r.avg)}`);
    if (gp != null && rows.some(r => r.ready)) {
      out.push(`Average: tracking stats, ${count(gp)}. Box: game log, ${count(c.games)}.${differ.length ? ` Game-log average: ${differ.join(", ")}.` : ""}`);
    } else if (differ.length) out.push(`The average is from the tracking stats. The game log, the source of the box, has a different average: ${differ.join(", ")}.`);
    return out.join("<br>");
  };

  // gp: otherGames(). With it, the rows of each source come after the games of that source.
  const specOf = (r, c, gp) => {
    const two = gp != null, weight = `punt weight ${r.w.toFixed(2)}`, sd = r.sd == null ? "" : `± ${f1(r.sd)}`, split = two && r.ready;
    const games = split ? "" : two ? ` · ${c.games} logged ${c.games === 1 ? "game" : "games"}` : ` · ${count(c.games)}`;
    const rows = r.ready ? [["Expected", `${f2(r.exp)} (${sgn(r.diff)})`], ["Luck z · percentile", `${sgn(r.z)} · ${ord(r.luckPct)}`]]
      : [["Luck", "not ready"], ["Reason", r.need]];
    if (two && !r.ready) rows.push(["Tracked games", String(gp)]);
    if (r.ch != null) rows.push([CHANCES[r.cat] || "Chances", `${f1(r.ch)} a game`]);
    if (split) rows.push(["Logged games", String(c.games)], ["SD", sd || "–"]);
    rows.push(["Middle half", r.box ? `${f1(r.box[1])} to ${f1(r.box[3])}` : "–"], ["Low to high", r.low == null ? "–" : `${r.low} to ${r.high}`],
      ["Projection", `${f1(r.line)} (${ord(r.proj)} pct)`]);
    return { ctx: `${r.cat}${games} · ${weight}`, value: f2(r.val),
      label: split ? `a game · ${gp} tracked ${gp === 1 ? "game" : "games"}` : sd ? `${sd} a game` : "a game", rows };
  };
  const aria = (s, r) => `${s.ctx}. ${s.value} ${s.label}. Percentile ${ord(r.now)}. ` + s.rows.map(([a, b]) => `${a} ${b}`).join(". ");

  // The games of a category: the box, the whiskers and the outliers. With no box, one dot for each game.
  const games = (r, x, cy) => {
    let s = flat("track", x(0), x(r.top), cy);
    if (r.box) {
      const [lo, q1, med, q3, hi] = r.box.map(x), h = G.BOX / 2;
      s += flat("whisker", lo, q1, cy) + flat("whisker", q3, hi, cy) + up("whisker", lo, cy - h / 2, cy + h / 2)
        + up("whisker", hi, cy - h / 2, cy + h / 2) + rect("box", q1, cy - h, Math.max(3, q3 - q1), G.BOX) + up("median", med, cy - h, cy + h);
    }
    return s + (r.dots || []).map(v => dot("game", x(v), cy, R_OUT)).join("");
  };
  // The luck strip. A zone starts at one step and ends at the next, with a 1px gap.
  const strip = (r, zx, cy, m) => {
    const steps = [...m.zones, G.Z], TIER = ["", "one", "two", "far"];
    const zone = (a, b, kind) => rect(kind, zx(a) + 0.5, cy - 9, zx(b) - zx(a) - 1, 18);
    let s = zone(-steps[0], steps[0], "even");
    for (let i = 1; i < steps.length; i++) {
      s += zone(-steps[i], -steps[i - 1], `cold lab-c-${TIER[i]}`) + zone(steps[i - 1], steps[i], `hot lab-c-${TIER[i]}`);
    }
    return s + up("rim", zx(0), cy - 9, cy + 9) + flat(`${r.side}-line`, zx(0), zx(r.z), cy) + dot(`${r.side} lab-c-ring`, zx(r.z), cy, R_AVG);
  };
  // The expected value below the box: a tick, the bar from it to the average (X), and its label.
  const expected = (r, x, X, cy, low, name, from, to) => {
    const E = x(r.exp), a = Math.min(X, E), b = Math.max(X, E), label = `${name} ${f2(r.exp)}`, w = label.length * CHAR_W + 8;
    // The label goes on the side of the expected value, if it has room there.
    const left = a - w >= from, right = b + w <= to, before = X >= E ? left || !right : left && !right;
    return rect(r.side === "near" ? "normal" : r.side, a, low - 4, b - a, 8) + up("mean", X, cy, low + 6) + up("expected", E, low - 7, low + 7)
      + (before ? text(a - 6, low + 4, label, "note", "end") : text(b + 6, low + 4, label, "note"));
  };

  // The chart at the panel width W: its height, the SVG text and a hit row for each category.
  const draw = (W, rows, c, m, gp) => {
    const slim = W < G.SLIM, { L, R, GAP, PCT } = slim ? G.slim : G.wide, end = W - R - GAP, hits = [];
    const zx = z => W - R + 14 + (R - 22) * (clamp(z, -G.Z, G.Z) + G.Z) / (2 * G.Z), mid = zx(0);
    let s = text(0, 10, "percentile", "note") + text(zx(-G.Z), 10, "◀ cold", "value lab-c-cold-text")
      + text(zx(G.Z), 10, "hot ▶", "value lab-c-hot-text", "end");
    rows.forEach((r, i) => {
      const y = G.T + G.ROW * i, cy = y + 39, low = y + 69, x = v => L + (end - L) * Math.min(r.top, v) / r.top;
      let a = L, b = end;
      s += flat("ref", 0, W, y) + text(0, y + 23, r.cat, "cat") + text(0, y + 44, ord(r.now), "pct");
      s += rect("even", 0, y + 50, PCT, 6) + rect("normal", 0, y + 50, PCT * r.now / 100, 6) + text(0, low + 4, `×${r.w.toFixed(2)}`, "note");
      s += text(L - 9, cy + 4, "0", "note", "end") + text(end + 6, cy + 4, String(r.top), "note") + games(r, x, cy);
      if (r.val != null) {
        const X = x(r.val), head = f2(r.val) + (r.sd == null ? "" : ` ± ${f1(r.sd)}`), half = head.length * CHAR_W / 2;
        s += text(clamp(X, L + half, end - half), y + 19, head, "value", "middle");
        if (r.ready) s += expected(r, x, X, cy, low, slim ? "exp." : "expected", L - 8, W - R + 6);
        s += dot("avg", X, cy, R_AVG);
        const all = [r.val, ...(r.dots || []), ...(r.box || [])];
        a = x(Math.min(...all)); b = x(Math.max(...all));
      }
      if (r.ready) {
        const far = r.side !== "near";
        s += strip(r, zx, cy, m) + text(mid, low + 4, sgn(r.diff) + (far ? ` ${r.side}` : ""), far ? `value lab-c-${r.side}-text` : "value", "middle");
      } else s += text(mid, cy, "no luck yet", "note", "middle") + text(mid, cy + 15, r.need, "note", "middle");
      const spec = specOf(r, c, gp);
      hits.push({ spec, mark: [a - 8, y + 8, b + 8, low + 8] });
      s += tag("rect", { class: "lab-c-hit", x: 0, y, width: W, height: G.ROW, tabindex: "0", "aria-label": aria(spec, r) });
    });
    return { H: G.T + G.ROW * rows.length, s, hits };
  };

  C.fill.cats = (body, p, d) => {
    const c = p.cats, m = d.meta.luck, luck = m ? p.luck : null, head = verdict(luck, m);
    if (!c || !c.rows || !c.rows.length) {
      const more = luck && luck.z != null ? ' The <a href="../luck/">Luck page</a> has his luck in each category.' : "";
      body.innerHTML = `<div class="lc-cats">${head}<div class="lab-c-empty lc-empty"><p>${NO_DATA}${more}</p></div></div>`;
      return;
    }
    const h3 = body.previousElementSibling, gp = otherGames(c, luck);
    const played = gp == null ? count(c.games) : `${c.games} logged ${c.games === 1 ? "game" : "games"}, ${gp} tracked`;
    if (h3) h3.insertAdjacentHTML("beforeend", `<span class="lc-lab">${played} · actual vs expected, per game</span>`);
    const rows = join(c, luck, m), notes = state(c, rows, gp), tip = C.tip(body);
    let shown = 0;
    const show = () => {
      const W = Math.floor(body.clientWidth);
      if (!W || W === shown) return;
      shown = W;
      // The new drawing keeps the focused row and its tooltip card.
      const at = [...body.querySelectorAll(".lab-c-hit")].indexOf(document.activeElement), open = tip && !tip.hidden;
      const { H, s, hits } = draw(W, rows, c, m, gp);
      body.innerHTML = `<div class="lc-cats">${head}<svg class="lab-chart" viewBox="0 0 ${W} ${H}" role="group"`
        + ` aria-label="The spread of his games, his average and the expected value in each category">${s}</svg>`
        + `<p class="lab-c-state">${notes}</p></div>`;
      const svg = body.querySelector("svg");
      svg.querySelectorAll(".lab-c-hit").forEach((hit, i) => {
        const { spec, mark } = hits[i];
        C.bindTip(hit, body, spec, () => {
          const box = svg.getBoundingClientRect(), q = box.width / W;
          return { left: box.left + mark[0] * q, top: box.top + mark[1] * q, right: box.left + mark[2] * q, bottom: box.top + mark[3] * q };
        });
      });
      if (at >= 0) {
        svg.querySelectorAll(".lab-c-hit")[at].focus({ preventScroll: true });
        if (tip) tip.hidden = !open;
      }
    };
    show();
    new ResizeObserver(show).observe(body);
  };
})();"""


def script():
    """The script of the quadrant, with the sizes of GEOMETRY, core/tokens.py and core/chart.py.

    It runs after the card script.
    """
    return (
        _SCRIPT.replace("__GEOMETRY__", json.dumps(GEOMETRY))
        .replace("__R_AVG__", str(tokens.CHART_MARKERS["avg"]))
        .replace("__R_OUT__", str(tokens.CHART_MARKERS["outlier"]))
        .replace("__CHAR_W__", str(chart.CHAR_W))
        .replace("__NO_DATA__", NO_DATA)
    )
