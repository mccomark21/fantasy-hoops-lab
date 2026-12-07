"""The Value quadrant of the player card in the browser (#189).

players/value.py draws the Value chart and writes it into the shared player file. profile.FILLS lists this module, so
profile.modal() adds STYLE and script(), and the methods note gets METHODS.
- LabCard.fill.value puts the chart, the dud and spike counts and the state line into the quadrant.
- Each game column has the class lab-c-hit. It shows its tooltip card with LabCard.bindTip() and the crosshair of
  DESIGN.md "Tooltips" with LabCard.bindCrosshair() (core/profile.py).
The module writes no files.
"""

STYLE = """/* The Value quadrant (issue 189). The quadrant label (.lc-lab) has its rule in core/card_cats.py. */
.lab-card .lc-q h3 .lc-lab b { color: var(--lab-ink); font-weight: 800; }
.lab-card .lc-value .lab-c-state { margin: 2px 0 0; }"""

# The Value line of the methods note (the "i" icon). The JS function gives "" for a file with no Value meta.
METHODS = r"""(p, d) => {
  const m = d.meta.value, sgn = v => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(2);
  if (!m) return "";
  return `<li><b>Value.</b> The value of each ESPN game above the replacement free agent, on the scale of Val. `
    + `Dud: below 0. Spike: ${m.spike == null ? "–" : sgn(m.spike)} or more (the Val of the player at rank ${m.spike_rank}). `
    + `Range: the season mean ± ${m.band_sd} SD / √${m.window}. The SD mixes his own SD with a league SD`
    + `${m.league_sd == null ? "" : ` (${m.league_sd.toFixed(2)})`} worth ${m.prior_games} games. `
    + `A range needs ${m.band_min} games, a flag ${m.flag_min}. Signal: duds or spikes in `
    + `${Math.round(m.rate_flag * 100)}% or more of ${m.consistency_min_games} or more games.</li>`;
}"""

_SCRIPT = r"""(() => {
  const C = window.LabCard;
  if (!C) return;
  const esc = C.esc;
  const svgBox = (svg, x, y0, y1, rx) => {
    const b = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal, sx = b.width / vb.width, sy = b.height / vb.height;
    return { left: b.left + (x - rx) * sx, right: b.left + (x + rx) * sx, top: b.top + (y0 - 6) * sy,
      bottom: b.top + (y1 + 6) * sy };
  };
  const aria = s => `${s.ctx}. ${s.label} ${s.value}. ` + s.rows.map(([a, b]) => `${a} ${b}`).join(". ");
  const head = (body, html) => {
    const h = body.previousElementSibling;
    if (h) h.insertAdjacentHTML("beforeend", ` <span class="lc-lab">${html}</span>`);
  };
  const empty = (body, text) => { body.innerHTML = `<div class="lab-c-empty lc-empty">${esc(text)}</div>`; };
  C.fill.value = (body, p) => {
    const v = p.value;
    if (!v || !v.svg) { empty(body, (v && v.empty) || "No value chart yet."); return; }
    const pct = k => Math.round(100 * k / v.n);
    head(body, `Duds <b>${v.duds} of ${v.n}</b> (${pct(v.duds)}%) · Spikes <b>${v.spikes} of ${v.n}</b> (${pct(v.spikes)}%)`);
    body.innerHTML = `<div class="lc-value">${v.svg}<p class="lab-c-state">${v.state}</p></div>`;
    const svg = body.querySelector("svg"), cross = svg.querySelector(".lab-c-cross");
    svg.querySelectorAll(".lab-c-hit").forEach(r => {
      const t = v.tips[+r.dataset.i];
      if (!t) return;
      r.setAttribute("tabindex", "0");
      r.setAttribute("aria-label", aria(t));
      C.bindTip(r, body, t, () => svgBox(svg, t.x, t.y0, t.y1, 8));
      C.bindCrosshair(r, cross, t.x);  // after bindTip(): see the order note of bindCrosshair()
    });
  };
})();"""


def script():
    """The script of the quadrant. It runs after the card script (profile.modal())."""
    return _SCRIPT
