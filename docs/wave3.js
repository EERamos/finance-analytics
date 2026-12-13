"use strict";
/* Finance Analytics ola 3 — DCF ilustrativo (X), opciones/IV (XI),
   Kelly sobre SOXL (XII). Números de dcf-data.js, vix-term-data.js y
   kelly-data.js (Python); DCF y payoff se recalculan en el navegador con
   la misma fórmula validada contra Python en tests/validate_wave3.js. */
(function () {
  const { makeChart, fmt, pct, $ } = window.FA;
  const DC = window.DCF_DATA, VX = window.VIX_TERM_DATA, KE = window.KELLY_DATA;
  if (!DC || !VX || !KE) {
    $("dcf-intro").textContent = "No se pudieron cargar los datos de la ola 3. " +
      "Ejecuta python valuation/dcf_sensitivity.py, risk/options_iv.py y risk/kelly_soxl.py.";
    return;
  }

  /* ---------- gráfica XY genérica (curvas, payoff, g(f)) ---------- */
  function drawXY(canvas, series, opts) {
    const dpr = window.devicePixelRatio || 1;
    const W = canvas.clientWidth, H = canvas.clientHeight;
    if (!W || !H) return;
    canvas.width = W * dpr; canvas.height = H * dpr;
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const padL = 58, padR = 14, padT = 16, padB = 32;
    const iw = W - padL - padR, ih = H - padT - padB;
    let xs = [], ys = [];
    series.forEach(s => s.points.forEach(p => { xs.push(p[0]); ys.push(p[1]); }));
    let xlo = opts.xMin != null ? opts.xMin : Math.min(...xs);
    let xhi = opts.xMax != null ? opts.xMax : Math.max(...xs);
    let ylo = Math.min(...ys), yhi = Math.max(...ys);
    const yspan = (yhi - ylo) || 1; ylo -= yspan * 0.08; yhi += yspan * 0.08;
    const X = v => padL + iw * (v - xlo) / ((xhi - xlo) || 1);
    const Y = v => padT + ih * (1 - (v - ylo) / ((yhi - ylo) || 1));
    ctx.font = "11.5px 'IBM Plex Mono', monospace";
    for (let g = 0; g <= 4; g++) {
      const t = ylo + (yhi - ylo) * g / 4, y = padT + ih * (1 - g / 4);
      ctx.strokeStyle = "#ddd3b8"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.fillStyle = "#3d4238"; ctx.textAlign = "right";
      ctx.fillText(opts.yFmt(t), padL - 8, y + 4);
    }
    (opts.xTicks || []).forEach(t => {
      ctx.fillStyle = "#3d4238"; ctx.textAlign = "center";
      ctx.fillText(t.label, X(t.value), H - 10);
      ctx.strokeStyle = "#e6dec8";
      ctx.beginPath(); ctx.moveTo(X(t.value), padT); ctx.lineTo(X(t.value), padT + ih); ctx.stroke();
    });
    if (opts.zero && ylo < 0 && yhi > 0) {
      ctx.strokeStyle = "#191d17"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(padL, Y(0)); ctx.lineTo(W - padR, Y(0)); ctx.stroke();
    }
    series.forEach(s => {
      ctx.beginPath(); ctx.strokeStyle = s.color; ctx.lineWidth = s.width || 2;
      ctx.setLineDash(s.dash || []);
      s.points.forEach((p, i) => i ? ctx.lineTo(X(p[0]), Y(p[1])) : ctx.moveTo(X(p[0]), Y(p[1])));
      ctx.stroke(); ctx.setLineDash([]);
      if (s.dots) s.points.forEach(p => {
        ctx.beginPath(); ctx.fillStyle = s.color;
        ctx.arc(X(p[0]), Y(p[1]), 4, 0, 7); ctx.fill();
        ctx.strokeStyle = "#f3eee1"; ctx.stroke();
      });
      if (s.label) {
        const last = s.points[s.points.length - 1];
        ctx.fillStyle = s.color; ctx.textAlign = "right";
        ctx.font = "bold 12px 'IBM Plex Mono', monospace";
        ctx.fillText(s.label, W - padR - 2, Math.max(padT + 10, Y(last[1]) - 8));
        ctx.font = "11.5px 'IBM Plex Mono', monospace";
      }
    });
    (opts.markers || []).forEach(m => {
      ctx.beginPath(); ctx.fillStyle = m.color || "#8c2f1b";
      ctx.arc(X(m.x), Y(m.y), 5.5, 0, 7); ctx.fill();
      ctx.strokeStyle = "#f3eee1"; ctx.lineWidth = 2; ctx.stroke();
    });
  }

  /* ================= X. DCF ================= */
  function dcfValue(fcf0, growth, wacc, gt, years, shares) {
    let pv = 0, fcf = fcf0;
    for (let t = 1; t <= years; t++) {
      fcf = fcf0 * Math.pow(1 + growth, t);
      pv += fcf / Math.pow(1 + wacc, t);
    }
    const tv = fcf * (1 + gt) / (wacc - gt);
    const pvTv = tv / Math.pow(1 + wacc, years);
    return { ev: pv + pvTv, pvExplicit: pv, pvTv, tvShare: 100 * pvTv / (pv + pvTv),
             perShare: (pv + pvTv) / shares };
  }
  window.FA_WAVE3 = { dcfValue };  // para validación contra Python

  const dflt = DC.defaults, base = DC.base, sh = DC.shocks;
  $("dcf-intro").innerHTML =
    `Un DCF suma los flujos futuros descontados — y casi todo el peso está en los supuestos. ` +
    `Con los valores base (FCF<sub>0</sub>=${fmt(dflt.fcf0, 0)}, crecimiento ${fmt(dflt.growth * 100, 0)}% ` +
    `durante ${dflt.years} años, WACC ${fmt(dflt.wacc * 100, 0)}%, crecimiento terminal ` +
    `${fmt(dflt.terminal_growth * 100)}%) la empresa ficticia vale ` +
    `<strong>${fmt(base.value_per_share, 2)} por acción</strong>, y el ` +
    `<strong>${fmt(base.tv_share_pct)}% de ese valor es valor terminal</strong>: flujos de después ` +
    `del año ${dflt.years}, que nadie ha observado. Bajar el WACC un punto lo sube a ` +
    `${fmt(sh.wacc_menos_1pp[0], 2)} (${pct(sh.wacc_menos_1pp[1])}); subirlo un punto lo baja a ` +
    `${fmt(sh.wacc_mas_1pp[0], 2)} (${pct(sh.wacc_mas_1pp[1])}). Eso no es precisión: es sensibilidad.`;
  $("dcf-facts").textContent =
    `Fórmula: ${DC.meta.formula}. Sensibilidades base: crecimiento +2 pp → ${pct(sh.growth_mas_2pp[1])} · ` +
    `crecimiento −2 pp → ${pct(sh.growth_menos_2pp[1])} · gT +1 pp → ${pct(sh.terminal_mas_1pp[1])} · ` +
    `gT −1 pp → ${pct(sh.terminal_menos_1pp[1])}. ${DC.meta.kind}. Código: valuation/dcf_sensitivity.py.`;

  const dcfIds = ["dcf-growth", "dcf-fcf", "dcf-wacc", "dcf-terminal"];
  $("dcf-growth").value = dflt.growth * 100;
  $("dcf-fcf").value = dflt.fcf0;
  $("dcf-wacc").value = dflt.wacc * 100;
  $("dcf-terminal").value = dflt.terminal_growth * 100;

  function renderDcf() {
    const g = +$("dcf-growth").value / 100, fcf0 = +$("dcf-fcf").value;
    const w = +$("dcf-wacc").value / 100, gt = +$("dcf-terminal").value / 100;
    $("dcf-growth-out").textContent = fmt(g * 100) + "%";
    $("dcf-fcf-out").textContent = fmt(fcf0, 0);
    $("dcf-wacc-out").textContent = fmt(w * 100, 2) + "%";
    $("dcf-terminal-out").textContent = fmt(gt * 100, 2) + "%";
    const r = dcfValue(fcf0, g, w, gt, dflt.years, dflt.shares);
    $("dcf-readout").textContent =
      `Valor por acción ${fmt(r.perShare, 2)} · valor empresa ${fmt(r.ev, 0)} · ` +
      `PV flujos años 1–${dflt.years}: ${fmt(r.pvExplicit, 0)} · PV valor terminal: ` +
      `${fmt(r.pvTv, 0)} (${fmt(r.tvShare)}% del total)`;
    const waccs = DC.grid_wacc_x_terminal.waccs, gts = DC.grid_wacc_x_terminal.terminal_growths;
    $("dcf-heatmap").querySelector("thead").innerHTML =
      "<tr><th scope=\"col\">WACC \\ gT</th>" +
      gts.map(x => `<th scope="col">${fmt(x * 100)}%</th>`).join("") + "</tr>";
    $("dcf-heatmap").querySelector("tbody").innerHTML = waccs.map(wr =>
      `<tr><td>${fmt(wr * 100)}%</td>` + gts.map(gtc => {
        const v = dcfValue(fcf0, g, wr, gtc, dflt.years, dflt.shares).perShare;
        const rel = Math.max(-1, Math.min(1, (v / r.perShare - 1) * 2.5));
        const bg = rel >= 0 ? `rgba(20,83,45,${(rel * 0.45).toFixed(3)})`
                            : `rgba(140,47,27,${(-rel * 0.45).toFixed(3)})`;
        const near = Math.abs(wr - w) < 0.0026 && Math.abs(gtc - gt) < 0.0026;
        return `<td style="background:${bg}"${near ? " class=\"hl-cell\"" : ""}>${fmt(v, 1)}</td>`;
      }).join("") + "</tr>").join("");
  }
  dcfIds.forEach(id => $(id).addEventListener("input", renderDcf));
  $("dcf-controls").addEventListener("submit", e => e.preventDefault());
  renderDcf();

  /* ================= XI. VIX + payoff ================= */
  const st = VX.stats, lat = VX.latest.values;
  $("vix-intro").innerHTML =
    `La volatilidad implícita tiene plazo: el mercado cotiza miedo a 9 días, 30 días, ` +
    `3 y 6 meses. Al corte (${VX.meta.cutoff}) la curva está casi plana en el frente — ` +
    `VIX9D <strong>${fmt(lat.VIX9D, 2)}</strong>, VIX <strong>${fmt(lat.VIX, 2)}</strong>, ` +
    `VIX3M ${fmt(lat.VIX3M, 2)}, VIX6M ${fmt(lat.VIX6M, 2)} — con pendiente ` +
    `VIX3M−VIX de ${fmt(st.slope_vix3m_minus_vix_now, 2)} puntos (percentil ` +
    `${fmt(st.slope_percentile_now, 0)} de su historia; mediana ${fmt(st.slope_median, 2)}). ` +
    `Lo normal es contango: pendiente positiva el ${fmt(st.pct_days_contango_slope_pos)}% de ` +
    `los ${fmt(VX.n_common, 0)} días comunes desde ${VX.common_start}. La inversión ` +
    `(pendiente negativa, ${fmt(st.pct_days_inverted_slope_neg)}% de los días) es la firma ` +
    `del pánico: el ${VX.crisis_example.date} el VIX9D llegó a ` +
    `${fmt(VX.crisis_example.values.VIX9D, 2)} frente a un VIX6M de ` +
    `${fmt(VX.crisis_example.values.VIX6M, 2)}.`;
  $("vix-note").textContent =
    `niveles de cierre, % anualizado · corte ${VX.meta.cutoff} · VIX es S&P 500, no SOXL`;
  $("vix-facts").textContent =
    `Fuente: ${VX.meta.source} (^VIX9D desde ${VX.meta.starts.VIX9D}, ^VIX desde ${VX.meta.starts.VIX}, ` +
    `^VIX3M desde ${VX.meta.starts.VIX3M}, ^VIX6M desde ${VX.meta.starts.VIX6M}); periodo común ` +
    `${VX.common_start} → ${VX.meta.cutoff}. Curva plenamente creciente el ` +
    `${fmt(st.pct_days_fully_upward)}% de los días; plenamente decreciente el ` +
    `${fmt(st.pct_days_fully_downward)}%. Mediana de días invertidos: VIX9D ` +
    `${fmt(VX.median_inverted_curve.VIX9D, 2)} → VIX6M ${fmt(VX.median_inverted_curve.VIX6M, 2)}. ` +
    `Código: risk/options_iv.py.`;

  const TEN = [["VIX9D", "9 días"], ["VIX", "30 días"], ["VIX3M", "3 meses"], ["VIX6M", "6 meses"]];
  function renderVix() {
    const series = [];
    const add = (id, curve, color, label, dash) => {
      if ($(id).checked) series.push({ color, label, dash, dots: true, width: 2.2,
        points: TEN.map(([k], i) => [i, curve[k]]) });
    };
    add("vix-latest", VX.latest.values, "#14532d", VX.latest.date);
    add("vix-median", VX.median_curve, "#7a7f72", "mediana", [5, 4]);
    add("vix-crisis", VX.crisis_example.values, "#8c2f1b", VX.crisis_example.date);
    add("vix-calm", VX.calm_example.values, "#3d4238", VX.calm_example.date, [2, 3]);
    drawXY($("vix-chart"), series, {
      xMin: -0.15, xMax: 3.35, yFmt: v => fmt(v, 0),
      xTicks: TEN.map(([, lab], i) => ({ value: i, label: lab })) });
    $("vix-readout").textContent =
      `Última (${VX.latest.date}): ` + TEN.map(([k]) => `${k} ${fmt(lat[k], 2)}`).join(" · ") +
      ` · mediana: ` + TEN.map(([k]) => fmt(VX.median_curve[k], 2)).join(" / ");
  }
  ["vix-latest", "vix-median", "vix-crisis", "vix-calm"].forEach(id =>
    $(id).addEventListener("change", renderVix));
  $("vix-controls").addEventListener("submit", e => e.preventDefault());
  renderVix();

  function payoff(strategy, spot, strike, premium) {
    if (strategy === "call") return Math.max(spot - strike, 0) - premium;
    if (strategy === "put") return Math.max(strike - spot, 0) - premium;
    return Math.abs(spot - strike) - 2 * premium;
  }
  window.FA_WAVE3.payoff = payoff;

  const payState = { strategy: "call" };
  const seg = $("payoff-seg");
  [["call", "Call larga"], ["put", "Put larga"], ["straddle", "Straddle"]].forEach(([v, lab]) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = lab;
    b.setAttribute("aria-pressed", String(v === payState.strategy));
    b.addEventListener("click", () => {
      payState.strategy = v;
      seg.querySelectorAll("button").forEach(x =>
        x.setAttribute("aria-pressed", String(x === b)));
      renderPayoff();
    });
    seg.appendChild(b);
  });
  $("pay-strike").value = 100; $("pay-premium").value = 5; $("pay-spot").value = 100;

  function renderPayoff() {
    const K = +$("pay-strike").value, prem = +$("pay-premium").value,
          spot = +$("pay-spot").value, s = payState.strategy;
    $("pay-strike-out").textContent = fmt(K, 0);
    $("pay-premium-out").textContent = fmt(prem);
    $("pay-spot-out").textContent = fmt(spot, 0);
    const pts = [];
    for (let x = 60; x <= 140; x += 1) pts.push([x, payoff(s, x, K, prem)]);
    drawXY($("payoff-chart"),
      [{ color: "#14532d", width: 2.4, points: pts }],
      { xMin: 60, xMax: 140, zero: true, yFmt: v => fmt(v, 0),
        xTicks: [60, 80, 100, 120, 140].map(v => ({ value: v, label: String(v) })),
        markers: [{ x: spot, y: payoff(s, spot, K, prem) }] });
    const be = s === "call" ? [K + prem] : s === "put" ? [K - prem]
             : [K - 2 * prem, K + 2 * prem];
    const maxLoss = s === "straddle" ? 2 * prem : prem;
    $("payoff-readout").textContent =
      `P&L si vence a ${fmt(spot, 0)}: ${fmt(payoff(s, spot, K, prem), 2)} por acción · ` +
      `equilibrio en ${be.map(x => fmt(x, 1)).join(" y ")} · pérdida máxima ${fmt(maxLoss, 1)} ` +
      `(la prima${s === "straddle" ? " ×2" : ""}) · por debajo/encima del equilibrio, cada punto mueve el P&L un punto.`;
  }
  ["pay-strike", "pay-premium", "pay-spot"].forEach(id =>
    $(id).addEventListener("input", renderPayoff));
  $("payoff-controls").addEventListener("submit", e => e.preventDefault());
  renderPayoff();

  /* ================= XII. Kelly ================= */
  const hist = KE.scaled_history, mc = KE.monte_carlo;
  const rowFor = f => hist.find(x => Math.abs(x.f - f) < 1e-9);
  const mcFor = f => mc[Object.keys(mc).find(k => Math.abs(mc[k].f - f) < 1e-9)];
  const full = rowFor(1.0), half = rowFor(KE.kelly_half), quarter = rowFor(KE.kelly_quarter);
  const mcFull = mcFor(1.0), mcHalf = mcFor(KE.kelly_half);
  $("kelly-intro").innerHTML =
    `Kelly pregunta qué fracción f del capital maximiza el crecimiento logarítmico ` +
    `E[log(1+f·r)] sobre los ${fmt(KE.n_days, 0)} retornos diarios de la estrategia SOXL ` +
    `de la ola 1 (incluidos días en efectivo: ${fmt(KE.pct_days_zero_return_cash)}% con r=0; ` +
    `peor día ${fmt(KE.worst_day_pct, 2)}% el ${KE.worst_day_date}). En la muestra, ` +
    `<strong>f* ≈ ${fmt(KE.kelly_f_star, 2)}</strong>: Kelly «dice» ir casi a fondo, porque el ` +
    `pasado fue extraordinario. Pero a f=1 el drawdown histórico fue ` +
    `<strong>${fmt(full.max_drawdown_pct)}%</strong>, y en el Monte Carlo a 5 años el ` +
    `${fmt(mcFull.pct_paths_dd_over_80)}% de trayectorias sufre un drawdown mayor del 80%. ` +
    `Media Kelly (f=${fmt(KE.kelly_half, 2)}) conservó un CAGR histórico de ` +
    `${fmt(half.cagr_pct, 2)}% frente a ${fmt(full.cagr_pct, 2)}% con drawdown de ` +
    `${fmt(half.max_drawdown_pct)}%: la asimetría de g(f) es el argumento práctico ` +
    `contra Kelly completo. Y f* es in-sample: sobre buy &amp; hold SOXL sería ` +
    `${fmt(KE.kelly_buy_hold_soxl_f_star, 2)}.`;
  $("kelly-history-caption").textContent =
    `Historia escalada por fracción, ${KE.meta.start} → ${KE.meta.cutoff} (coste 10 pb incluido en r)`;
  const label = f => f === 1 ? "1,00 (todo)" :
    Math.abs(f - KE.kelly_f_star) < 1e-9 ? fmt(f, 2) + " (f*)" :
    Math.abs(f - KE.kelly_half) < 1e-9 ? fmt(f, 2) + " (media Kelly)" :
    Math.abs(f - KE.kelly_quarter) < 1e-9 ? fmt(f, 2) + " (cuarto Kelly)" : fmt(f, 2);
  const showF = [KE.kelly_quarter, KE.kelly_half, KE.kelly_f_star, 1.0];
  $("kelly-history-table").querySelector("tbody").innerHTML = showF.map(f => {
    const x = rowFor(f);
    return `<tr><td>${label(f)}</td><td>${fmt(x.final_multiple, 2)}×</td>` +
      `<td>${fmt(x.cagr_pct, 2)}%</td><td class="neg">${fmt(x.max_drawdown_pct)}%</td>` +
      `<td>${fmt(x.growth_annualised_pct, 2)}%</td></tr>`;
  }).join("");
  $("kelly-mc-caption").textContent =
    `Monte Carlo: ${fmt(KE.meta.mc.paths, 0)} trayectorias de ${fmt(KE.meta.mc.horizon_days, 0)} sesiones, ` +
    `bootstrap por bloques de ${KE.meta.mc.block_days} sesiones, semilla ${KE.meta.seed} ` +
    `(remuestrea el pasado: no inventa regímenes nuevos)`;
  $("kelly-mc-table").querySelector("tbody").innerHTML = showF.map(f => {
    const x = mcFor(f);
    return `<tr><td>${label(f)}</td><td>${fmt(x.median_multiple, 2)}×</td>` +
      `<td>${fmt(x.p5_multiple, 2)}×</td><td>${fmt(x.pct_paths_below_start)}%</td>` +
      `<td>${fmt(x.pct_paths_dd_over_50)}%</td><td>${fmt(x.pct_paths_dd_over_80)}%</td>` +
      `<td>${fmt(x.pct_paths_ruin_below_10pct, 2)}%</td></tr>`;
  }).join("");
  $("kelly-facts").textContent =
    `Retorno diario medio ${fmt(KE.mean_daily_pct, 3)}%, desviación ${fmt(KE.std_daily_pct, 2)}%, ` +
    `mejor día ${pct(KE.best_day_pct, 2)}. f se rebalancea a diario y el resto gana 0%; ` +
    `f>1 exigiría apalancamiento con coste, no modelado. La f* maximiza sobre el mismo ` +
    `pasado que la estima (un ciclo alcista de semiconductores): tratarla como tamaño ` +
    `recomendado sería el error que esta sección quiere evitar. Fuente: ${KE.meta.source}. ` +
    `Código: risk/kelly_soxl.py.`;

  const kellyChart = makeChart($("kelly-chart"), $("kelly-tip"), $("kelly-readout"), () => ({
    dates: KE.weekly_series.dates, log: true, yFmt: v => fmt(v, v < 1 ? 2 : 0) + "×",
    series: [
      { label: "f=1", color: "#8c2f1b", width: 2, data: KE.weekly_series["f1.0"],
        fmt: v => fmt(v, 2) + "×" },
      { label: "f=0,5", color: "#14532d", width: 2, data: KE.weekly_series["f0.5"],
        fmt: v => fmt(v, 2) + "×" },
      { label: "f=0,25", color: "#7a7f72", width: 1.6, data: KE.weekly_series["f0.25"],
        fmt: v => fmt(v, 2) + "×" },
    ] }));
  kellyChart.draw();

  function renderGrowth() {
    const pts = KE.growth_curve.f.map((f, i) =>
      [f, KE.growth_curve.annualised_growth_pct[i]]).filter(p => p[1] != null);
    drawXY($("kelly-growth-chart"),
      [{ color: "#14532d", width: 2.4, points: pts }],
      { xMin: 0, xMax: 2, zero: true, yFmt: v => fmt(v, 0) + "%",
        xTicks: [0, 0.5, 1, 1.5, 2].map(v => ({ value: v, label: "f=" + fmt(v, 1) })),
        markers: [{ x: KE.kelly_f_star,
                    y: rowFor(KE.kelly_f_star).growth_annualised_pct }] });
    $("kelly-growth-readout").textContent =
      `g(f*) = ${fmt(rowFor(KE.kelly_f_star).growth_annualised_pct, 2)}% anualizado en la muestra · ` +
      `g(media Kelly) = ${fmt(half.growth_annualised_pct, 2)}% · g(cuarto) = ` +
      `${fmt(quarter.growth_annualised_pct, 2)}% · a f=2 el crecimiento ya cae a ` +
      `${fmt(KE.growth_curve.annualised_growth_pct[KE.growth_curve.f.indexOf(2)], 1)}%: ` +
      `doblar la apuesta óptima no dobla nada, destruye.`;
  }
  renderGrowth();

  window.addEventListener("resize", () => {
    renderVix(); renderPayoff(); renderGrowth(); kellyChart.draw();
  });
})();
