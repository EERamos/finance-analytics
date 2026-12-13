"use strict";
/* Finance Analytics ola 11 — desempleo/Sahm (XLI), vivienda (XLII),
   sentimiento Michigan (XLIII) y deuda de margen FINRA (XLIV).
   Datos reales FRED + FINRA; escenarios = aritmética etiquetada.
   Validado en tests/validate_wave11.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const REC = window.RECESSION_DATA, HOU = window.HOUSING_DATA,
        SEN = window.SENTIMENT_DATA, MAR = window.MARGIN_DATA;
  if (!REC || !HOU || !SEN || !MAR) {
    $("rec-intro").textContent = "No se pudieron cargar los datos de la ola 11. " +
      "Ejecuta macro/recession_indicators.py, macro/housing_starts.py, " +
      "macro/consumer_sentiment.py y macro/margin_debt.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
  const cls = x => x < 0 ? "neg" : "pos";
  const fwdRows = rows => rows.map(r =>
    `<tr><td>${r.regime}</td><td>${fmt(r.months, 0)}</td>` +
    `<td class="${cls(r.spy_fwd_median_pct)}">${signed(r.spy_fwd_median_pct, 1)}%</td>` +
    `<td class="${cls(r.spy_fwd_mean_pct)}">${signed(r.spy_fwd_mean_pct, 1)}%</td>` +
    `<td>${fmt(r.pct_positive, 1)}%</td></tr>`).join("");

  /* tira de edición XLI–XLIV */
  $("strip-recesion").textContent =
    `Paro ${fmt(REC.current.unrate_pct, 1)}% · Sahm ${signed(REC.current.sahm_pp, 2)} pp`;
  $("strip-vivienda").textContent =
    `Inicios ${fmt(HOU.current.starts_k_saar, 0)}k · hipoteca ${fmt(HOU.current.mortgage30_pct, 2)}%`;
  $("strip-sentimiento").textContent =
    `Michigan ${fmt(SEN.current.level, 0)} · percentil ${fmt(SEN.current.percentile_since_1978, 0)}`;
  $("strip-margen").textContent =
    `$${fmt(MAR.current.debit_bn_usd, 0)} mil M · i.a. ${signed(MAR.current.yoy_pct, 0)}%`;

  /* ================= XLI. Desempleo / Sahm ================= */
  const rc = REC.current, falseAlarms = REC.episodes.filter(e => !e.recession_within_6m);
  const recFwdAlert = REC.forward_12m_by_sahm.find(r => r.regime.includes("≥"));
  $("rec-intro").innerHTML =
    `El paro es un indicador tardío que llega disfrazado de adelantado. Al ` +
    `${rc.asof_month.slice(0, 7)} el desempleo es <strong>${fmt(rc.unrate_pct, 1)}%</strong> ` +
    `(percentil ${fmt(rc.unrate_percentile, 0)} desde 1948; máximo ${fmt(rc.unrate_max_pct, 1)}% en ` +
    `${rc.unrate_max_date.slice(0, 7)}) y la regla de Sahm marca ` +
    `<strong>${signed(rc.sahm_pp, 2)} pp</strong>, a ${fmt(rc.distance_to_trigger_pp, 2)} pp del umbral ` +
    `de alerta de 0,50. Solicitudes semanales (media 4s) ${fmt(rc.claims_4w_avg_k, 0)}k, percentil ` +
    `${fmt(rc.claims_4w_percentile, 0)}: sin despidos masivos. Pero las nóminas crecen solo ` +
    `${fmt(rc.payroll_chg_3m_avg_k, 0)}k/mes (media 3m) frente a ${fmt(rc.payroll_chg_12m_avg_k, 0)}k ` +
    `(12m): enfriamiento, no recesión — la última terminó en ${rc.last_recession_end.slice(0, 7)} ` +
    `según la NBER, que fecha ex post.`;
  $("rec-numbers").innerHTML = [
    ["Paro", fmt(rc.unrate_pct, 1) + "%", ""],
    ["Sahm", signed(rc.sahm_pp, 2) + " pp", ""],
    ["Solicitudes 4s", fmt(rc.claims_4w_avg_k, 0) + "k", ""],
    ["Nóminas 3m", signed(rc.payroll_chg_3m_avg_k, 0) + "k/mes", ""],
  ].map(([k, v, c]) => `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function sahmScenario(unratePct) {
    return Math.round((unratePct - rc.base_min_3m_pct) * 1000) / 1000;
  }
  function renderRecScenario() {
    const u = Number($("rec-scenario").value), s = sahmScenario(u);
    $("rec-scenario-out").textContent = fmt(u, 1) + "%";
    $("rec-readout").textContent =
      `Si el paro se sostuviera en ${fmt(u, 1)}% tres meses, Sahm ≈ ${signed(s, 2)} pp ` +
      `(base previa ${fmt(rc.base_min_3m_pct, 2)}%): ` +
      (s >= 0.5 ? "cruzaría el umbral de alerta de 0,50 pp." :
                  "seguiría bajo el umbral de 0,50 pp.") +
      ` Aritmética etiquetada: la base también se mueve con el tiempo.`;
    return s;
  }
  $("rec-scenario").addEventListener("input", renderRecScenario);
  $("rec-controls").addEventListener("submit", e => e.preventDefault());
  renderRecScenario();
  $("rec-note").textContent = `${REC.series.dates[0].slice(0, 7)} → ${rc.asof_month.slice(0, 7)} · FRED mensual`;
  const recChart = makeChart($("rec-chart"), $("rec-tip"), $("rec-chart-readout"), () => {
    const series = [], n = REC.series.dates.length;
    if ($("rec-show-unrate").checked) series.push({ label: "Paro %", color: "#14532d",
      width: 2.2, data: REC.series.unrate, fmt: v => fmt(v, 1) + "%" });
    if ($("rec-show-sahm").checked) series.push({ label: "Sahm pp", color: "#8c2f1b",
      width: 1.6, data: REC.series.sahm, fmt: v => signed(v, 2) + " pp" });
    if ($("rec-show-trigger").checked) series.push({ label: "Umbral", color: "#b07d2b",
      width: 1.4, dash: [5, 4], data: Array(n).fill(0.5), fmt: v => fmt(v, 2) + " pp" });
    return { dates: REC.series.dates, series, zero: true, yFmt: v => fmt(v, 0) + "%" };
  });
  ["rec-show-unrate", "rec-show-sahm", "rec-show-trigger"].forEach(id =>
    $(id).addEventListener("change", () => recChart.draw()));
  recChart.draw();
  $("rec-episode-table").querySelector("tbody").innerHTML = REC.episodes.map(e =>
    `<tr${e.recession_within_6m ? "" : ' class="hl"'}><td>${e.start.slice(0, 7)} → ${e.end.slice(0, 7)}</td>` +
    `<td>${fmt(e.months, 0)}</td><td>${fmt(e.peak_sahm, 2)} pp</td>` +
    `<td>${e.recession_within_6m ? "Sí" : "No (falsa alarma)"}</td></tr>`).join("");
  $("rec-fwd-table").querySelector("tbody").innerHTML = fwdRows(REC.forward_12m_by_sahm);
  $("rec-facts").textContent =
    `Histórico: ${fmt(REC.stats.sahm_episodes, 0)} episodios Sahm ≥0,50, ` +
    `${fmt(REC.stats.sahm_episodes_with_recession, 0)} con recesión NBER en ±6 meses; falsas alarmas: ` +
    falseAlarms.map(e => e.start.slice(0, 7)).join(" y ") +
    `. Paro mediano en recesión ${fmt(REC.stats.unrate_median_recession, 1)}% vs expansión ` +
    `${fmt(REC.stats.unrate_median_expansion, 1)}% (la recesión empieza con paro aún bajo). ` +
    `Con Sahm en alerta, SPY +12m mediano fue ${signed(recFwdAlert.spy_fwd_median_pct, 1)}% ` +
    `(el golpe bursátil suele preceder a la confirmación laboral). Código: macro/recession_indicators.py.`;

  /* ================= XLII. Vivienda ================= */
  const hc = HOU.current;
  $("hou-intro").innerHTML =
    `La vivienda es el sector más sensible a tipos y el primero en girar. Al ` +
    `${hc.asof_month.slice(0, 7)} los inicios son <strong>${fmt(hc.starts_k_saar, 0)}k</strong> ` +
    `(SAAR, ${signed(hc.starts_yoy_pct, 1)}% i.a., percentil ${fmt(hc.starts_percentile, 0)}) y los ` +
    `permisos ${fmt(hc.permits_k_saar, 0)}k (${signed(hc.permits_yoy_pct, 1)}% i.a.): los permisos, ` +
    `que adelantan, caen mientras los inicios aguantan. El máximo histórico no es 2006 sino ` +
    `${hc.starts_peak_date.slice(0, 7)} (${fmt(hc.starts_peak_k, 0)}k); hoy se construye ` +
    `${fmt(Math.abs(hc.starts_vs_peak_pct), 0)}% bajo ese pico y el valle fue ` +
    `${fmt(hc.starts_trough_k, 0)}k en ${hc.starts_trough_date.slice(0, 7)}. La hipoteca a 30 años ` +
    `está en <strong>${fmt(hc.mortgage30_pct, 2)}%</strong> (${hc.mortgage30_asof}): cuota modelo de ` +
    `$${fmt(hc.payment_per_100k, 0)}/mes por cada 100.000 prestados.`;
  $("hou-numbers").innerHTML = [
    ["Inicios SAAR", fmt(hc.starts_k_saar, 0) + "k", ""],
    ["Permisos SAAR", fmt(hc.permits_k_saar, 0) + "k", ""],
    ["Hipoteca 30a", fmt(hc.mortgage30_pct, 2) + "%", ""],
    ["Cuota /100k", "$" + fmt(hc.payment_per_100k, 0), ""],
  ].map(([k, v, c]) => `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function paymentPer100k(ratePct) {
    const r = ratePct / 100 / 12, n = 360;
    return r === 0 ? 100000 / n : 100000 * r / (1 - Math.pow(1 + r, -n));
  }
  function renderHouScenario() {
    const rate = Number($("hou-scenario").value), pay = paymentPer100k(rate);
    $("hou-scenario-out").textContent = fmt(rate, 1) + "%";
    $("hou-readout").textContent =
      `A ${fmt(rate, 1)}% a 30 años, la cuota por 100.000 sería $${fmt(pay, 2)}/mes ` +
      `(interés total $${fmt(pay * 360 - 100000, 0)}). Modelo sin impuestos, seguros ni ` +
      `comisiones; el precio de la casa manda tanto como el tipo.`;
    return pay;
  }
  $("hou-scenario").addEventListener("input", renderHouScenario);
  $("hou-controls").addEventListener("submit", e => e.preventDefault());
  renderHouScenario();
  $("hou-note").textContent = `${HOU.series.dates[0].slice(0, 7)} → ${hc.asof_month.slice(0, 7)} · FRED HOUST/PERMIT`;
  const houChart = makeChart($("hou-chart"), $("hou-tip"), $("hou-chart-readout"), () => {
    const series = [];
    if ($("hou-show-starts").checked) series.push({ label: "Inicios", color: "#14532d",
      width: 2.2, data: HOU.series.starts, fmt: v => fmt(v, 0) + "k" });
    if ($("hou-show-permits").checked) series.push({ label: "Permisos", color: "#8c2f1b",
      width: 1.6, data: HOU.series.permits, fmt: v => fmt(v, 0) + "k" });
    return { dates: HOU.series.dates, series, yFmt: v => fmt(v, 0) + "k" };
  });
  ["hou-show-starts", "hou-show-permits"].forEach(id =>
    $(id).addEventListener("change", () => houChart.draw()));
  houChart.draw();
  $("hou-fwd-table").querySelector("tbody").innerHTML = fwdRows(HOU.forward_12m_by_starts_yoy);
  $("hou-grid-table").querySelector("tbody").innerHTML = HOU.scenario_grid.map(g =>
    `<tr><td>${fmt(g.rate_pct, 1)}%</td><td>$${fmt(g.payment_per_100k, 2)}</td>` +
    `<td>$${fmt(g.total_interest_per_100k, 0)}</td></tr>`).join("");
  $("hou-facts").textContent =
    `Permisos e inicios correlacionan ${fmt(HOU.stats.lead_corr_yoy.lag_0m, 2)} en i.a. contemporáneo ` +
    `y ${fmt(HOU.stats.lead_corr_yoy.lag_3m, 2)} con permisos rezagados 3 meses: adelantan poco y con ruido. ` +
    `Inicios i.a. vs variación 12m del tipo hipotecario: corr. ${fmt(HOU.stats.corr_starts_yoy_vs_mortgage_chg12, 2)}. ` +
    `Los inicios caen i.a. el ${fmt(HOU.stats.pct_months_starts_yoy_negative, 0)}% de los meses: ` +
    `«vivienda débil» es el estado normal, no la excepción. Código: macro/housing_starts.py.`;

  /* ================= XLIII. Sentimiento ================= */
  const sc = SEN.current;
  const senLow = SEN.forward_12m_by_regime[0], senHigh = SEN.forward_12m_by_regime[3];
  $("sen-intro").innerHTML =
    `El consumidor dice una cosa y el paro otra. Michigan marca <strong>${fmt(sc.level, 1)}</strong> ` +
    `al ${sc.asof_month.slice(0, 7)} (percentil ${fmt(sc.percentile_since_1978, 1)} desde 1978; mediana ` +
    `${fmt(sc.median_since_1978, 1)}; mínimo ${fmt(sc.min_level, 1)} en ${sc.min_date.slice(0, 7)}), con ` +
    `${fmt(sc.months_below_60_streak, 0)} meses seguidos bajo 60 — y sin embargo el paro es ` +
    `${fmt(REC.current.unrate_pct, 1)}%. Históricamente ese pesimismo fue contrarian para la bolsa: ` +
    `con sentimiento &lt;60, SPY rindió después una mediana de ${signed(senLow.spy_fwd_median_pct, 1)}% ` +
    `a 12 meses (${fmt(senLow.months, 0)} meses, solapados) frente a ${signed(senHigh.spy_fwd_median_pct, 1)}% ` +
    `con sentimiento &gt;100. Muestra extrema corta: no es una ley.`;
  $("sen-numbers").innerHTML = [
    ["Michigan", fmt(sc.level, 1), ""],
    ["Percentil", fmt(sc.percentile_since_1978, 1), ""],
    ["Mediana 1978+", fmt(sc.median_since_1978, 1), ""],
    ["Meses <60 seguidos", fmt(sc.months_below_60_streak, 0), ""],
  ].map(([k, v, c]) => `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function sentimentRegime(level) {
    if (level < 60) return SEN.forward_12m_by_regime[0];
    if (level < 80) return SEN.forward_12m_by_regime[1];
    if (level < 100) return SEN.forward_12m_by_regime[2];
    return SEN.forward_12m_by_regime[3];
  }
  function renderSenScenario() {
    const level = Number($("sen-scenario").value), r = sentimentRegime(level);
    $("sen-scenario-out").textContent = fmt(level, 0);
    $("sen-readout").textContent =
      `Nivel ${fmt(level, 0)} = régimen «${r.regime}»: SPY +12m mediano histórico ` +
      `${signed(r.spy_fwd_median_pct, 1)}% (${fmt(r.months, 0)} meses, solapado, ` +
      `${fmt(r.pct_positive, 0)}% positivos). Consulta de tabla, no predicción.`;
    return r.spy_fwd_median_pct;
  }
  $("sen-scenario").addEventListener("input", renderSenScenario);
  $("sen-controls").addEventListener("submit", e => e.preventDefault());
  renderSenScenario();
  $("sen-note").textContent = `1978 → ${sc.asof_month.slice(0, 7)} · FRED UMCSENT (antes trimestral)`;
  const senChart = makeChart($("sen-chart"), $("sen-tip"), $("sen-chart-readout"), () => {
    const series = [], n = SEN.series.dates.length;
    if ($("sen-show-sent").checked) series.push({ label: "Michigan", color: "#8c2f1b",
      width: 2.2, data: SEN.series.sentiment, fmt: v => fmt(v, 1) });
    if ($("sen-show-median").checked) series.push({ label: "Mediana", color: "#14532d",
      width: 1.4, dash: [5, 4], data: Array(n).fill(sc.median_since_1978),
      fmt: v => fmt(v, 1) });
    return { dates: SEN.series.dates, series, yFmt: v => fmt(v, 0) };
  });
  ["sen-show-sent", "sen-show-median"].forEach(id =>
    $(id).addEventListener("change", () => senChart.draw()));
  senChart.draw();
  $("sen-fwd-table").querySelector("tbody").innerHTML = fwdRows(SEN.forward_12m_by_regime);
  $("sen-facts").textContent =
    `Correlaciones: sentimiento vs paro ${fmt(SEN.stats.corr_vs_unrate, 2)} (débil: el pesimismo actual ` +
    `no viene del empleo), vs SPY i.a. ${fmt(SEN.stats.corr_vs_spy_ret12, 2)} y cambio 12m del sentimiento ` +
    `vs SPY i.a. ${fmt(SEN.stats.corr_chg12_vs_spy_ret12, 2)}: la encuesta sigue en parte a la bolsa y a ` +
    `los precios, no solo a la economía real. Bajo 60 solo el ${fmt(sc.pct_months_below_60, 1)}% de meses ` +
    `desde 1978. Código: macro/consumer_sentiment.py.`;

  /* ================= XLIV. Margen FINRA ================= */
  const mc = MAR.current;
  const marHot = MAR.forward_12m_by_yoy[2], marCold = MAR.forward_12m_by_yoy[0];
  $("mar-intro").innerHTML =
    `El apalancamiento minorista/institucional en margen sigue al mercado, no lo lidera. FINRA ` +
    `reporta <strong>$${fmt(mc.debit_bn_usd, 0)} mil millones</strong> de saldo deudor al ` +
    `${mc.asof_month.slice(0, 7)} (${signed(mc.yoy_pct, 1)}% i.a., ${signed(mc.chg_3m_pct, 1)}% en 3 meses, ` +
    `${fmt(mc.vs_peak_pct, 1)}% bajo el máximo de $${fmt(mc.peak_bn_usd, 0)} mil M de ` +
    `${mc.peak_date.slice(0, 7)}), con $${fmt(mc.free_credit_bn_usd, 0)} mil M libres en efectivo. ` +
    `Nominal sin escalar: el «récord» crece con la capitalización. Cuando el margen crecía ≥20% i.a., ` +
    `SPY +12m mediano fue ${signed(marHot.spy_fwd_median_pct, 1)}%; cuando caía, ` +
    `${signed(marCold.spy_fwd_median_pct, 1)}% (desapalancamiento = suelo cercano, descriptivo).`;
  $("mar-numbers").innerHTML = [
    ["Saldo deudor", "$" + fmt(mc.debit_bn_usd, 0) + " mil M", ""],
    ["Interanual", signed(mc.yoy_pct, 1) + "%", cls(mc.yoy_pct)],
    ["Vs máximo", signed(mc.vs_peak_pct, 1) + "%", "neg"],
    ["Efectivo libre", "$" + fmt(mc.free_credit_bn_usd, 0) + " mil M", ""],
  ].map(([k, v, c]) => `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function impliedMarginBn(changePct) {
    return Math.round(mc.debit_bn_usd * (1 + changePct / 100) * 10) / 10;
  }
  function renderMarScenario() {
    const chg = Number($("mar-scenario").value), lvl = impliedMarginBn(chg);
    $("mar-scenario-out").textContent = signed(chg, 0) + "%";
    $("mar-readout").textContent =
      `Una variación del ${signed(chg, 0)}% llevaría el saldo a $${fmt(lvl, 1)} mil millones ` +
      `(desde $${fmt(mc.debit_bn_usd, 1)}). Aritmética etiquetada; FINRA publica con ~3 semanas de rezago.`;
    return lvl;
  }
  $("mar-scenario").addEventListener("input", renderMarScenario);
  $("mar-controls").addEventListener("submit", e => e.preventDefault());
  renderMarScenario();
  $("mar-note").textContent = `${mc.start_month.slice(0, 7)} → ${mc.asof_month.slice(0, 7)} · FINRA mensual, $ mil millones`;
  const marChart = makeChart($("mar-chart"), $("mar-tip"), $("mar-chart-readout"), () => {
    const series = [];
    if ($("mar-show-debit").checked) series.push({ label: "Deudor", color: "#8c2f1b",
      width: 2.2, data: MAR.series.debit_bn, fmt: v => "$" + fmt(v, 0) + " mil M" });
    if ($("mar-show-free").checked) series.push({ label: "Libre", color: "#14532d",
      width: 1.6, data: MAR.series.free_bn, fmt: v => "$" + fmt(v, 0) + " mil M" });
    return { dates: MAR.series.dates, series, yFmt: v => "$" + fmt(v, 0) };
  });
  ["mar-show-debit", "mar-show-free"].forEach(id =>
    $(id).addEventListener("change", () => marChart.draw()));
  marChart.draw();
  $("mar-fwd-table").querySelector("tbody").innerHTML = fwdRows(MAR.forward_12m_by_yoy);
  $("mar-facts").textContent =
    `Correlación margen i.a. vs SPY i.a.: ${fmt(MAR.stats.corr_yoy_vs_spy_yoy, 2)} (se mueven juntos; ` +
    `causalidad no demostrada). Peor desapalancamiento: ${fmt(MAR.stats.worst_dd_pct, 1)}% desde el máximo ` +
    `hasta ${MAR.stats.worst_dd_date.slice(0, 7)}; i.a. extremo ${signed(MAR.stats.max_yoy_pct, 1)}% en ` +
    `${MAR.stats.max_yoy_date.slice(0, 7)} y ${signed(MAR.stats.min_yoy_pct, 1)}% en ` +
    `${MAR.stats.min_yoy_date.slice(0, 7)}. Neto de efectivo libre: $${fmt(mc.net_debit_bn_usd, 0)} mil M. ` +
    `Código: macro/margin_debt.py.`;

  window.FA_WAVE11 = { sahmScenario, paymentPer100k, sentimentRegime,
                       impliedMarginBn };
})();
