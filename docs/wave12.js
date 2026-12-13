"use strict";
/* Finance Analytics ola 12 — prima por plazo (XLV), prima de riesgo
   CAPE/Gordon (XLVI), small-cap/value en vivo (XLVII) y shock
   petrolero WTI/XLE (XLVIII). Datos reales FRED/Shiller/yfinance;
   escenarios = aritmética o consulta de tabla etiquetada.
   Validado en tests/validate_wave12.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const TP = window.TERMP_DATA, ERP = window.ERP_DATA,
        SV = window.SMALLVALUE_DATA, OIL = window.OIL_DATA;
  if (!TP || !ERP || !SV || !OIL) {
    $("tp-intro").textContent = "No se pudieron cargar los datos de la ola 12. " +
      "Ejecuta macro/term_premium_curve.py, valuation/equity_risk_premium.py, " +
      "strategies/small_value_live.py y macro/oil_shock.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
  const cls = x => x < 0 ? "neg" : "pos";
  const numbers = (id, rows) => {
    $(id).innerHTML = rows.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c || ""}">${v}</dd></div>`).join("");
  };

  /* tira de edición XLV–XLVIII */
  $("strip-termp").textContent =
    `10a−2a ${signed(TP.current.t10y2y_pp, 2)} pp · prima ${fmt(TP.current.term_premium_pct, 2)}%`;
  $("strip-erp").textContent =
    `D/P SPY ${fmt(ERP.current.spy_div_yield_pct, 2)}% · g* ${fmt(ERP.current.required_g_to_match_bond_pct, 1)}%`;
  $("strip-smallvalue").textContent =
    `IWM/SPY ${signed(SV.current.small.vs_peak_pct, 0)}% vs pico · IWD/IWF ${signed(SV.current.value.vs_peak_pct, 0)}%`;
  $("strip-oil").textContent =
    `WTI $${fmt(OIL.current.wti_usd, 0)} · percentil ${fmt(OIL.current.wti_percentile, 0)}`;

  /* ================= XLV. Prima por plazo ================= */
  const tc = TP.current, ts = TP.stats;
  const lastInv3 = TP.episodes_10y3m[TP.episodes_10y3m.length - 1];
  $("tp-intro").innerHTML =
    `El rendimiento a 10 años es dos cosas pegadas: lo que el mercado espera que haga ` +
    `la Fed de media en una década, más una prima por aguantar el riesgo de plazo. Al ` +
    `${tc.decomp_asof} el 10a era <strong>${fmt(tc.decomp_dgs10_pct, 2)}%</strong> = expectativas ` +
    `${fmt(tc.expectations_pct, 2)}% + prima por plazo ACM <strong>${fmt(tc.term_premium_pct, 2)}%</strong> ` +
    `(percentil ${fmt(tc.term_premium_percentile, 0)}; fue negativa el ${fmt(tc.pct_days_tp_negative, 0)}% ` +
    `de los días, mínimo ${fmt(tc.term_premium_min_pct, 2)}% en ${tc.term_premium_min_date.slice(0, 7)}). ` +
    `La prima es estimación de modelo, no observable. La curva ya no está invertida: 10a−2a ` +
    `<strong>${signed(tc.t10y2y_pp, 2)} pp</strong> y 10a−3m <strong>${signed(tc.t10y3m_pp, 2)} pp</strong> ` +
    `al ${tc.t10y2y_asof}, tras la inversión más larga del 10a−3m (${fmt(lastInv3.months_inverted, 0)} meses ` +
    `invertido, ${lastInv3.start.slice(0, 7)} → ${lastInv3.end.slice(0, 7)}) — sin recesión NBER en los ` +
    `24 meses siguientes al inicio: falsa alarma en esa ventana.`;
  numbers("tp-numbers", [
    ["10a−2a", signed(tc.t10y2y_pp, 2) + " pp", cls(tc.t10y2y_pp)],
    ["10a−3m", signed(tc.t10y3m_pp, 2) + " pp", cls(tc.t10y3m_pp)],
    ["Prima por plazo", fmt(tc.term_premium_pct, 2) + "%", ""],
    ["Expectativas", fmt(tc.expectations_pct, 2) + "%", ""],
  ]);
  function implied10y(termPremiumPct) {
    return Math.round((tc.expectations_pct + termPremiumPct) * 1000) / 1000;
  }
  function renderTpScenario() {
    const tp = Number($("tp-scenario").value), y = implied10y(tp);
    $("tp-scenario-out").textContent = signed(tp, 1) + "%";
    $("tp-readout").textContent =
      `Con prima por plazo de ${signed(tp, 1)}% y expectativas en ${fmt(tc.expectations_pct, 2)}%, ` +
      `el 10a implícito sería ${fmt(y, 2)}%. Identidad ACM: si la prima vuelve a su mediana ` +
      `histórica (${fmt(tc.term_premium_median_pct, 2)}%) sin que cambie la Fed esperada, el 10a ` +
      `se mueve solo por el precio del riesgo de plazo.`;
    return y;
  }
  $("tp-scenario").addEventListener("input", renderTpScenario);
  $("tp-controls").addEventListener("submit", e => e.preventDefault());
  renderTpScenario();
  $("tp-note").textContent = `${TP.series.dates[0].slice(0, 7)} → ${tc.t10y2y_asof.slice(0, 7)} · FRED mensual (10a−3m desde 1982)`;
  const tpChart = makeChart($("tp-chart"), $("tp-tip"), $("tp-chart-readout"), () => {
    const series = [];
    if ($("tp-show-2y").checked) series.push({ label: "10a−2a", color: "#14532d",
      width: 2.2, data: TP.series.t10y2y, fmt: v => signed(v, 2) + " pp" });
    if ($("tp-show-3m").checked) series.push({ label: "10a−3m", color: "#8c2f1b",
      width: 1.6, data: TP.series.t10y3m, fmt: v => signed(v, 2) + " pp" });
    if ($("tp-show-tp").checked) series.push({ label: "Prima plazo", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: TP.series.term_premium,
      fmt: v => fmt(v, 2) + "%" });
    return { dates: TP.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + " pp" };
  });
  ["tp-show-2y", "tp-show-3m", "tp-show-tp"].forEach(id =>
    $(id).addEventListener("change", () => tpChart.draw()));
  tpChart.draw();
  $("tp-episode-table").querySelector("tbody").innerHTML =
    TP.episodes_10y3m.map(e =>
      `<tr${e.false_alarm_24m ? ' class="hl"' : ""}><td>${e.start.slice(0, 7)} → ${e.end.slice(0, 7)}</td>` +
      `<td>${fmt(e.months_inverted, 0)}</td><td>${fmt(e.min_spread_pp, 2)} pp</td>` +
      `<td>${e.recession_start ? e.recession_start.slice(0, 7) : "— (falsa alarma 24m)"}</td>` +
      `<td>${e.lead_to_recession_m == null ? "—" : fmt(e.lead_to_recession_m, 0) + " meses"}</td></tr>`).join("");
  $("tp-facts").textContent =
    `Adelantos honestos: 10a−3m, ${fmt(ts.t10y3m.episodes, 0)} episodios desde 1982, ` +
    `${fmt(ts.t10y3m.with_recession_24m, 0)} con recesión en 24 meses, adelanto mediano ` +
    `${fmt(ts.t10y3m.lead_median_m, 0)} meses (rango ${fmt(ts.t10y3m.lead_min_m, 0)}–` +
    `${fmt(ts.t10y3m.lead_max_m, 0)}); 10a−2a, ${fmt(ts.t10y2y.episodes, 0)} episodios, ` +
    `${fmt(ts.t10y2y.false_alarms_24m, 0)} falsas alarmas (1998 y 2022), adelanto mediano ` +
    `${fmt(ts.t10y2y.lead_median_m, 1)} meses. Invertido el ${fmt(tc.pct_days_t10y3m_inverted, 1)}% ` +
    `de los días (10a−3m). Prima y 10a correlacionan ${fmt(ts.corr_tp_vs_dgs10_monthly, 2)} en ` +
    `mensual: gran parte del «tipo largo» histórico fue prima, no Fed. Código: macro/term_premium_curve.py.`;

  /* ================= XLVI. Prima de riesgo ================= */
  const ec = ERP.current;
  const q1 = ERP.forward_10y_by_cape_yield_quintile[0],
        q5 = ERP.forward_10y_by_cape_yield_quintile[4];
  $("erp-intro").innerHTML =
    `¿Cuánto más que el bono paga la bolsa por su riesgo? Depende de un supuesto, y ` +
    `conviene decirlo. SPY distribuye <strong>${fmt(ec.spy_div_yield_pct, 2)}%</strong> ` +
    `(TTM al ${ec.spy_cutoff}; mediana histórica D/P de Shiller ${fmt(ec.div_yield_median_pct, 2)}%) ` +
    `y el 10a nominal rinde <strong>${fmt(ec.dgs10_pct, 2)}%</strong> (real TIPS ` +
    `${fmt(ec.dfii10_real_pct, 2)}%, breakeven ${fmt(ec.breakeven_pp, 2)} pp, al ${ec.bond_asof}). ` +
    `Por Gordon (D/P + g), la bolsa iguala al bono si el crecimiento nominal por acción es ` +
    `<strong>${fmt(ec.required_g_to_match_bond_pct, 2)}%</strong> anual para siempre; para una prima ` +
    `de 3 pp haría falta g = ${fmt(ec.required_g_for_erp3_pct, 2)}%. Sin buyback yield (sin fuente ` +
    `gratuita verificada): si las recompras añaden crecimiento por acción, viven dentro de g. ` +
    `El CAPE de Shiller se detuvo en ${fmt(ec.last_cape, 1)} (${ec.last_cape_date.slice(0, 7)}, ` +
    `percentil ${fmt(ec.cape_percentile, 0)}): no se finge un CAPE actual.`;
  numbers("erp-numbers", [
    ["D/P SPY TTM", fmt(ec.spy_div_yield_pct, 2) + "%", ""],
    ["10a nominal / real", fmt(ec.dgs10_pct, 2) + "% / " + fmt(ec.dfii10_real_pct, 2) + "%", ""],
    ["g* iguala al bono", fmt(ec.required_g_to_match_bond_pct, 2) + "%", ""],
    ["CAPE (2023-09)", fmt(ec.last_cape, 1), ""],
  ]);
  function gordonErp(growthPct) {
    return Math.round((ec.spy_div_yield_pct + growthPct - ec.dgs10_pct) * 1000) / 1000;
  }
  function renderErpScenario() {
    const g = Number($("erp-scenario").value), erp = gordonErp(g);
    $("erp-scenario-out").textContent = fmt(g, 0) + "%";
    $("erp-readout").textContent =
      `Con g = ${fmt(g, 0)}% nominal perpetuo: retorno esperado ≈ ${fmt(ec.spy_div_yield_pct + g, 2)}%, ` +
      `prima implícita vs 10a = ${signed(erp, 2)} pp. Aritmética etiquetada: g no se observa, ` +
      `se supone; cambiar g un punto cambia la prima un punto.`;
    return erp;
  }
  $("erp-scenario").addEventListener("input", renderErpScenario);
  $("erp-controls").addEventListener("submit", e => e.preventDefault());
  renderErpScenario();
  $("erp-note").textContent = `1871 → 2023 · Shiller anual (archivo detenido en 2023-09)`;
  const erpDates = ERP.series.years.map(y => y + "-12-31");
  const erpChart = makeChart($("erp-chart"), $("erp-tip"), $("erp-chart-readout"), () => {
    const series = [];
    if ($("erp-show-cape").checked) series.push({ label: "1/CAPE", color: "#14532d",
      width: 2.2, data: ERP.series.cape_yield_pct, fmt: v => fmt(v, 2) + "%" });
    if ($("erp-show-div").checked) series.push({ label: "D/P", color: "#8c2f1b",
      width: 1.6, data: ERP.series.div_yield_pct, fmt: v => fmt(v, 2) + "%" });
    return { dates: erpDates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["erp-show-cape", "erp-show-div"].forEach(id =>
    $(id).addEventListener("change", () => erpChart.draw()));
  erpChart.draw();
  $("erp-quintile-table").querySelector("tbody").innerHTML =
    ERP.forward_10y_by_cape_yield_quintile.map(q =>
      `<tr><td>Q${q.quintile}${q.quintile === 1 ? " (caro)" : q.quintile === 5 ? " (barato)" : ""}</td>` +
      `<td>${fmt(q.n_months, 0)}</td><td>${fmt(q.cape_yield_min_pct, 1)}–${fmt(q.cape_yield_max_pct, 1)}%</td>` +
      `<td class="${cls(q.fwd_real_10y_median_pct)}">${signed(q.fwd_real_10y_median_pct, 1)}%</td>` +
      `<td class="${cls(q.fwd_real_10y_mean_pct)}">${signed(q.fwd_real_10y_mean_pct, 1)}%</td></tr>`).join("");
  $("erp-grid-table").querySelector("tbody").innerHTML =
    ERP.scenario_grid.map(g =>
      `<tr><td>${fmt(g.growth_pct, 0)}%</td><td>${fmt(g.expected_nominal_pct, 2)}%</td>` +
      `<td class="${cls(g.erp_vs_10y_pp)}">${signed(g.erp_vs_10y_pp, 2)} pp</td></tr>`).join("");
  $("erp-facts").textContent =
    `Histórico Shiller: con 1/CAPE en el quintil caro (Q1), el retorno real a 10 años fue ` +
    `${signed(q1.fwd_real_10y_median_pct, 1)}% anual mediano; en el barato (Q5), ` +
    `${signed(q5.fwd_real_10y_median_pct, 1)}% (solapado, corr. ${fmt(ERP.stats.corr_cape_yield_vs_fwd_real_10y, 2)}). ` +
    `CAPE >30 solo el ${fmt(ERP.stats.pct_months_cape_above_30, 1)}% de los meses; máximo ` +
    `${fmt(ec.cape_max, 1)} en ${ec.cape_max_date.slice(0, 7)}, mediana ${fmt(ec.cape_median, 1)}. ` +
    `Valoración predice la década, no el año. Código: valuation/equity_risk_premium.py.`;

  /* ================= XLVII. Small-cap y value ================= */
  const sc2 = SV.current, sm = sc2.small, va = sc2.value;
  $("sv-intro").innerHTML =
    `Desde ${sc2.start_month.slice(0, 7)} small-cap y value casi empatan en retorno absoluto ` +
    `(IWM ${fmt(SV.assets.IWM.multiple, 1)}×, SPY ${fmt(SV.assets.SPY.multiple, 1)}×, IWD ` +
    `${fmt(SV.assets.IWD.multiple, 1)}×, IWF ${fmt(SV.assets.IWF.multiple, 1)}×) y aun así el ` +
    `ratio relativo cuenta otra historia: IWM/SPY está <strong>${fmt(Math.abs(sm.vs_peak_pct), 1)}% ` +
    `bajo su pico de ${sm.peak_date.slice(0, 7)}</strong> e IWD/IWF <strong>${fmt(Math.abs(va.vs_peak_pct), 1)}% ` +
    `bajo el de ${va.peak_date.slice(0, 7)}</strong>. Todo el exceso se ganó en los 2000 y se ` +
    `devolvió después. En rodante a 3 años, IWM bate a SPY el ${fmt(sm.roll36_pct_positive, 0)}% ` +
    `de las ventanas (hoy ${signed(sm.roll36_current_pp, 1)} pp anual) e IWD a IWF el ` +
    `${fmt(va.roll36_pct_positive, 0)}% (hoy ${signed(va.roll36_current_pp, 1)} pp: value respira).`;
  numbers("sv-numbers", [
    ["IWM/SPY vs pico", signed(sm.vs_peak_pct, 1) + "%", "neg"],
    ["IWD/IWF vs pico", signed(va.vs_peak_pct, 1) + "%", "neg"],
    ["Exceso 3a IWM", signed(sm.roll36_current_pp, 1) + " pp/año", cls(sm.roll36_current_pp)],
    ["Exceso 3a IWD", signed(va.roll36_current_pp, 1) + " pp/año", cls(va.roll36_current_pp)],
  ]);
  function blendRow(weightPct) {
    return SV.blend_grid.reduce((best, r) =>
      Math.abs(r.iwm_weight_pct - weightPct) <
      Math.abs(best.iwm_weight_pct - weightPct) ? r : best);
  }
  function renderSvScenario() {
    const r = blendRow(Number($("sv-scenario").value)), w = r.iwm_weight_pct;
    $("sv-scenario-out").textContent = fmt(w, 0) + "% IWM";
    $("sv-readout").textContent =
      `Mezcla ${fmt(w, 0)}% IWM / ${fmt(100 - w, 0)}% SPY desde ${sc2.start_month.slice(0, 7)}: ` +
      `${fmt(r.multiple, 2)}×, CAGR ${fmt(r.cagr_pct, 2)}%, vol ${fmt(r.vol_pct, 1)}%, ` +
      `drawdown ${fmt(r.max_dd_pct, 1)}% (mensual, sin costes). Añadir small-cap subió la ` +
      `volatilidad casi sin mover el CAGR: el peaje se pagó en riesgo.`;
    return r.cagr_pct;
  }
  $("sv-scenario").addEventListener("input", renderSvScenario);
  $("sv-controls").addEventListener("submit", e => e.preventDefault());
  renderSvScenario();
  $("sv-note").textContent = `${sc2.start_month.slice(0, 7)} → ${sc2.asof_month.slice(0, 7)} · mensual, 100 = inicio`;
  const svChart = makeChart($("sv-chart"), $("sv-tip"), $("sv-chart-readout"), () => {
    const series = [];
    if ($("sv-show-small").checked) series.push({ label: "IWM/SPY", color: "#14532d",
      width: 2.2, data: SV.series.iwm_spy, fmt: v => fmt(v, 1) });
    if ($("sv-show-value").checked) series.push({ label: "IWD/IWF", color: "#8c2f1b",
      width: 1.6, data: SV.series.iwd_iwf, fmt: v => fmt(v, 1) });
    return { dates: SV.series.dates, series, log: true, yFmt: v => fmt(v, 0) };
  });
  ["sv-show-small", "sv-show-value"].forEach(id =>
    $(id).addEventListener("change", () => svChart.draw()));
  svChart.draw();
  $("sv-era-table").querySelector("tbody").innerHTML = SV.eras.map(e =>
    `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
    `<td class="${cls(e.iwm_minus_spy_cagr_pp)}">${signed(e.iwm_minus_spy_cagr_pp, 1)} pp</td>` +
    `<td class="${cls(e.iwd_minus_iwf_cagr_pp)}">${signed(e.iwd_minus_iwf_cagr_pp, 1)} pp</td>` +
    `<td>${signed(e.spy_cagr_pct, 1)}%</td></tr>`).join("");
  $("sv-facts").textContent =
    `Drawdown relativo máximo: IWM/SPY ${fmt(sm.max_rel_dd_pct, 1)}% (valle ${sm.max_rel_dd_date.slice(0, 7)}), ` +
    `IWD/IWF ${fmt(va.max_rel_dd_pct, 1)}% (${va.max_rel_dd_date.slice(0, 7)}): perder contra el ` +
    `índice durante 15–20 años también es un drawdown, aunque la cuenta suba. Peor ventana 3a: ` +
    `IWM ${signed(sm.roll36_worst_pp, 1)} pp/año, IWD ${signed(va.roll36_worst_pp, 1)} pp/año. ` +
    `ETF proxy con beta de mercado, no factor académico. Código: strategies/small_value_live.py.`;

  /* ================= XLVIII. Shock petrolero ================= */
  const oc = OIL.current, spike = OIL.spikes.gt15;
  $("oil-intro").innerHTML =
    `El WTI cotiza a <strong>$${fmt(oc.wti_usd, 2)}</strong> al ${oc.wti_asof} (percentil ` +
    `${fmt(oc.wti_percentile, 0)}, ${fmt(Math.abs(oc.wti_vs_max_pct), 0)}% bajo el máximo de ` +
    `$${fmt(oc.wti_max_usd, 0)} de ${oc.wti_max_date.slice(0, 7)}; el mínimo diario fue ` +
    `$${fmt(oc.wti_min_usd, 0)} en ${oc.wti_min_date.slice(0, 7)}). Contra el relato habitual, ` +
    `en los ${fmt(spike.months, 0)} meses con spike del petróleo (&gt;15% mensual) SPY subió una ` +
    `mediana de <strong>${signed(spike.spy_same.median_pct, 1)}%</strong> el mismo mes y ` +
    `${signed(spike.spy_fwd12m.median_pct, 1)}% a 12 meses: el spike suele venir con demanda ` +
    `fuerte o rebote, no solo con shock de oferta. XLE sí cubre el mes del spike ` +
    `(${signed(spike.xle_same.median_pct, 1)}% mediano, ${signed(spike.xle_minus_spy_median_pp, 1)} pp ` +
    `sobre SPY), pero en el peor decil de meses de SPY XLE cayó ${fmt(oc.xle_median_in_worst_spy_decile_pct, 1)}% ` +
    `mediano: cubre el petróleo, no la bolsa.`;
  numbers("oil-numbers", [
    ["WTI spot", "$" + fmt(oc.wti_usd, 2), ""],
    ["Percentil WTI", fmt(oc.wti_percentile, 0), ""],
    ["SPY en spike >15%", signed(spike.spy_same.median_pct, 1) + "% mediano", cls(spike.spy_same.median_pct)],
    ["XLE en spike >15%", signed(spike.xle_same.median_pct, 1) + "% mediano", cls(spike.xle_same.median_pct)],
  ]);
  function oilBucket(shockPct) {
    return OIL.scenario_grid.reduce((best, g) =>
      Math.abs(g.shock_pct - shockPct) <
      Math.abs(best.shock_pct - shockPct) ? g : best);
  }
  function renderOilScenario() {
    const b = oilBucket(Number($("oil-scenario").value)), shock = b.shock_pct;
    $("oil-scenario-out").textContent = signed(shock, 0) + "%";
    $("oil-readout").textContent =
      `Shock de ${signed(shock, 0)}% = bucket «${b.bucket}» (${fmt(b.months, 0)} meses): SPY mismo ` +
      `mes mediano ${signed(b.spy_same_median_pct, 1)}%, XLE ${signed(b.xle_same_median_pct, 1)}%, ` +
      `cartera 90/10 ${signed(b.blend90_same_median_pct, 1)}%. Consulta de tabla histórica, no predicción.`;
    return b.spy_same_median_pct;
  }
  $("oil-scenario").addEventListener("input", renderOilScenario);
  $("oil-controls").addEventListener("submit", e => e.preventDefault());
  renderOilScenario();
  $("oil-note").textContent = `${OIL.series.dates[0].slice(0, 7)} → ${oc.monthly_asof.slice(0, 7)} · FRED DCOILWTICO fin de mes`;
  const oilChart = makeChart($("oil-chart"), $("oil-tip"), $("oil-chart-readout"), () => {
    const series = [];
    if ($("oil-show-wti").checked) series.push({ label: "WTI", color: "#8c2f1b",
      width: 2.2, data: OIL.series.wti, fmt: v => "$" + fmt(v, 2) });
    return { dates: OIL.series.dates, series, yFmt: v => "$" + fmt(v, 0) };
  });
  $("oil-show-wti").addEventListener("change", () => oilChart.draw());
  oilChart.draw();
  $("oil-bucket-table").querySelector("tbody").innerHTML = OIL.buckets.map(b =>
    `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
    `<td class="${cls(b.spy_same_median_pct)}">${signed(b.spy_same_median_pct, 1)}%</td>` +
    `<td class="${cls(b.xle_same_median_pct)}">${signed(b.xle_same_median_pct, 1)}%</td>` +
    `<td class="${cls(b.blend90_same_median_pct)}">${signed(b.blend90_same_median_pct, 1)}%</td>` +
    `<td class="${cls(b.spy_fwd6_median_pct)}">${signed(b.spy_fwd6_median_pct, 1)}%</td></tr>`).join("");
  const top = OIL.top_spike_months[1];
  $("oil-facts").textContent =
    `Correlaciones mensuales: petróleo–SPY ${fmt(oc.corr_oil_spy_monthly, 2)}, petróleo–XLE ` +
    `${fmt(oc.corr_oil_xle_monthly, 2)}, SPY–XLE ${fmt(oc.corr_spy_xle_monthly, 2)}. Cartera 90/10 ` +
    `SPY/XLE: CAGR ${fmt(OIL.portfolios.blend90_10_xle.cagr_pct, 2)}% vs SPY ` +
    `${fmt(OIL.portfolios.spy.cagr_pct, 2)}%, drawdown ${fmt(OIL.portfolios.blend90_10_xle.max_dd_pct, 1)}% ` +
    `vs ${fmt(OIL.portfolios.spy.max_dd_pct, 1)}% (mensual). Segundo spike mayor: ${top.month.slice(0, 7)} ` +
    `con WTI ${signed(top.oil_ret_pct, 0)}%, SPY ${signed(top.spy_ret_pct, 1)}% y XLE ` +
    `${signed(top.xle_ret_pct, 1)}% — el mes en que la cobertura sí pagó. Spot sin roll de ` +
    `futuros. Código: macro/oil_shock.py.`;

  window.FA_WAVE12 = { implied10y, gordonErp, blendRow, oilBucket };
})();
