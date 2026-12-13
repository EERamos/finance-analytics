"use strict";
/* Finance Analytics ola 20 — PIB/GDPNow (LXXXIV), expectativas
   Michigan (LXXXV), XLF/XLK ante tipos (LXXXVI) y cuota de letras
   del Tesoro + escalera de duración (LXXXVII). Datos reales
   FRED/yfinance; escenarios = consulta de tabla o aritmética
   etiquetada (beta). Validado en tests/validate_wave20.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const GD = window.GDPNOW_DATA, MI = window.MICHIGAN_DATA,
        SR = window.SECTORRATES_DATA, BS = window.BILLSHARE_DATA;
  if (!GD || !MI || !SR || !BS) {
    $("gdp-intro").textContent = "No se pudieron cargar los datos de la ola 20. " +
      "Ejecuta macro/gdp_nowcast_regimes.py, macro/michigan_expectations.py, " +
      "strategies/xlf_xlk_rates.py y macro/treasury_bill_share.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
  const cls = x => x < 0 ? "neg" : "pos";
  const numbers = (id, rows) => {
    $(id).innerHTML = rows.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c || ""}">${v}</dd></div>`).join("");
  };
  const nearest = (grid, key, value) => grid.reduce((best, g) =>
    Math.abs(g[key] - value) < Math.abs(best[key] - value) ? g : best);

  /* tira de edición LXXXIV–LXXXVII */
  $("strip-gdpnow").textContent =
    `PIB ${signed(GD.current.gdp_yoy_pct, 1)}% i.a. · GDPNow ${signed(GD.current.nowcast_pct, 1)}%`;
  $("strip-michigan").textContent =
    `espera ${fmt(MI.current.expected_pct, 1)}% · IPC ${fmt(MI.current.cpi_yoy_pct, 1)}%`;
  $("strip-sectorrates").textContent =
    `beta XLF−XLK a Δ10a ${signed(SR.current.beta_rel_10, 1)}%/pp`;
  $("strip-billshare").textContent =
    `letras ${fmt(BS.current.share_pct, 1)}% del negociable`;

  /* ================= LXXXIV. PIB y GDPNow ================= */
  const gd = GD.current;
  $("gdp-intro").innerHTML =
    `El PIB real creció <strong>${signed(gd.gdp_qoq_ann_pct, 1)}% anualizado</strong> en el ` +
    `trimestre de ${gd.gdp_asof.slice(0, 7)} (${signed(gd.gdp_yoy_pct, 1)}% interanual, ` +
    `percentil ${fmt(gd.gdp_yoy_percentile, 0)}; mediana histórica ` +
    `${signed(gd.gdp_yoy_median_pct, 1)}%) y el nowcast GDPNow para el trimestre en curso ` +
    `(${gd.nowcast_asof.slice(0, 7)}) marca <strong>${signed(gd.nowcast_pct, 1)}%</strong>. ` +
    `Los proxies mensuales no gritan recesión: producción industrial ` +
    `${signed(gd.indpro_yoy_pct, 1)}% interanual y empleo ${signed(gd.payems_yoy_pct, 1)}% ` +
    `(${signed(gd.payems_3m_ann_pct, 1)}% anualizado a 3 meses). El nowcast acierta el signo ` +
    `y falla el tamaño: error absoluto medio ${fmt(GD.accuracy[3].mae_pp, 1)} pp en ` +
    `${fmt(gd.nowcast_quarters, 0)} trimestres contra el realizado revisado, y ` +
    `${fmt(GD.accuracy[4].mae_pp, 1)} pp sin el COVID. Como señal de bolsa el régimen llega ` +
    `tarde: corr. crecimiento rezagado con SPY a 4 trimestres ` +
    `${fmt(gd.corr_yoy_spy_fwd4q, 2)}.`;
  numbers("gdp-numbers", [
    ["PIB interanual", signed(gd.gdp_yoy_pct, 1) + "%", cls(gd.gdp_yoy_pct)],
    ["GDPNow en curso", signed(gd.nowcast_pct, 1) + "%", cls(gd.nowcast_pct)],
    ["Error medio nowcast", fmt(GD.accuracy[3].mae_pp, 1) + " pp", ""],
    ["Empleo interanual", signed(gd.payems_yoy_pct, 1) + "%", cls(gd.payems_yoy_pct)],
  ]);
  function gdpRow(growth) {
    return nearest(GD.scenario_grid, "growth_pct", growth);
  }
  function renderGdpScenario() {
    const r = gdpRow(Number($("gdp-scenario").value));
    $("gdp-scenario-out").textContent = signed(r.growth_pct, 0) + "% i.a.";
    $("gdp-readout").textContent =
      `Crecimiento interanual del PIB en ${signed(r.growth_pct, 0)}% = régimen ` +
      `«${r.regime}» (${fmt(r.quarters_spy, 0)} trimestres con SPY forward, dato rezagado ` +
      `1 trimestre por publicación): SPY rindió mediano ${signed(r.spy_fwd4q_median_pct, 1)}% ` +
      `en los 4 trimestres siguientes, positivo el ${fmt(r.spy_fwd4q_pct_positive, 0)}% de ` +
      `las veces (solapado). El régimen débil rebota porque el castigo suele ir por delante ` +
      `del dato: consulta histórica, no predicción ni nowcast propio.`;
    return r.spy_fwd4q_median_pct;
  }
  $("gdp-scenario").addEventListener("input", renderGdpScenario);
  $("gdp-controls").addEventListener("submit", e => e.preventDefault());
  renderGdpScenario();
  $("gdp-note").textContent = `1970 → ${gd.gdp_asof.slice(0, 7)} · trimestral, % (GDPNow desde 2011)`;
  const gdpChart = makeChart($("gdp-chart"), $("gdp-tip"), $("gdp-chart-readout"), () => {
    const series = [];
    if ($("gdp-show-yoy").checked) series.push({ label: "PIB real i.a.", color: "#14532d",
      width: 2.2, data: GD.series.yoy, fmt: v => signed(v, 1) + "%" });
    if ($("gdp-show-now").checked) series.push({ label: "GDPNow", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: GD.series.now, fmt: v => signed(v, 1) + "%" });
    if ($("gdp-show-ind").checked) series.push({ label: "Prod. industrial i.a.", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: GD.series.ind, fmt: v => signed(v, 1) + "%" });
    return { dates: GD.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["gdp-show-yoy", "gdp-show-now", "gdp-show-ind"].forEach(id =>
    $(id).addEventListener("change", () => gdpChart.draw()));
  gdpChart.draw();
  $("gdp-regime-table").querySelector("tbody").innerHTML =
    GD.regimes.map(r =>
      `<tr><td>${r.regime}</td><td>${fmt(r.quarters_spy, 0)}</td>` +
      `<td class="${cls(r.spy_fwd4q_median_pct)}">${signed(r.spy_fwd4q_median_pct, 1)}%</td>` +
      `<td>${fmt(r.spy_fwd4q_pct_positive, 0)}%</td>` +
      `<td class="${cls(r.spy_same_q_median_pct)}">${signed(r.spy_same_q_median_pct, 1)}%</td></tr>`).join("");
  $("gdp-accuracy-table").querySelector("tbody").innerHTML =
    GD.accuracy.map(a =>
      `<tr><td>${a.sample}</td><td>${fmt(a.quarters, 0)}</td>` +
      `<td class="${cls(a.bias_pp)}">${signed(a.bias_pp, 1)}</td>` +
      `<td>${fmt(a.mae_pp, 1)}</td><td>${fmt(a.rmse_pp, 1)}</td>` +
      `<td>${fmt(a.corr, 2)}</td></tr>`).join("");
  $("gdp-facts").textContent =
    `Peores errores del nowcast: ${GD.worst_errors.map(w =>
      `${w.quarter.slice(0, 7)} nowcast ${signed(w.nowcast_pct, 1)}% contra realizado ` +
      `${signed(w.realized_pct, 1)}%`).join("; ")} (realizado revisado, no el avance BEA: ` +
    `mezcla de vintages declarada). Mínimo interanual ${signed(gd.gdp_yoy_min_pct, 1)}% en ` +
    `${gd.gdp_yoy_min_date.slice(0, 7)}. Corr. crecimiento trimestral con SPY el mismo ` +
    `trimestre ${fmt(gd.corr_qoq_spy_same, 2)}: la bolsa y el PIB coinciden, ninguno manda ` +
    `con el dato ya publicado. Código: macro/gdp_nowcast_regimes.py.`;

  /* ================= LXXXV. Expectativas Michigan ================= */
  const mi = MI.current;
  $("mich-intro").innerHTML =
    `El hogar espera <strong>${fmt(mi.expected_pct, 1)}% de inflación a un año</strong> al ` +
    `${mi.asof.slice(0, 7)} (percentil ${fmt(mi.expected_percentile, 0)} desde 1978, mediana ` +
    `${fmt(mi.expected_median_pct, 1)}%), con el IPC en ${fmt(mi.cpi_yoy_pct, 1)}% y el núcleo ` +
    `en ${fmt(mi.core_yoy_pct, 1)}%: brecha de ${signed(mi.gap_pp, 1)} pp. Los breakevens de ` +
    `mercado ya se cubrieron en la sección XXXI; esto es la encuesta, y sesga al alza: en ` +
    `${fmt(mi.months, 0)} meses el realizado quedó por debajo de lo esperado con sesgo medio ` +
    `${signed(mi.bias_pp, 1)} pp (error = realizado − esperado) y error absoluto medio ` +
    `${fmt(mi.mae_pp, 1)} pp. Aun así ordena: corr. expectativa con el realizado a 12 meses ` +
    `${fmt(mi.corr_exp_realized, 2)}, menor que con el IPC del momento ` +
    `(${fmt(mi.corr_exp_cpi_now, 2)}): el hogar extrapola el presente.`;
  numbers("mich-numbers", [
    ["Esperada Michigan", fmt(mi.expected_pct, 1) + "%", ""],
    ["IPC interanual", fmt(mi.cpi_yoy_pct, 1) + "%", ""],
    ["Sesgo histórico", signed(mi.bias_pp, 1) + " pp", cls(mi.bias_pp)],
    ["Error absoluto medio", fmt(mi.mae_pp, 1) + " pp", ""],
  ]);
  function michiganRow(expected) {
    return nearest(MI.scenario_grid, "expected_pct", expected);
  }
  function renderMichScenario() {
    const r = michiganRow(Number($("mich-scenario").value));
    $("mich-scenario-out").textContent = fmt(r.expected_pct, 0) + "%";
    $("mich-readout").textContent =
      `Expectativa del ${fmt(r.expected_pct, 0)}% = bucket «${r.bucket}» ` +
      `(${fmt(r.months, 0)} meses desde 1978): el IPC de los 12 meses siguientes fue mediano ` +
      `${signed(r.realized_median_pct, 1)}%, con error mediano ${signed(r.error_median_pp, 1)} pp ` +
      `y error absoluto medio ${fmt(r.mae_pp, 1)} pp (solapado por construcción). ` +
      `Consulta histórica de la encuesta, no una previsión de inflación.`;
    return r.realized_median_pct;
  }
  $("mich-scenario").addEventListener("input", renderMichScenario);
  $("mich-controls").addEventListener("submit", e => e.preventDefault());
  renderMichScenario();
  $("mich-note").textContent = `1978 → ${mi.asof.slice(0, 7)} · mensual, %`;
  const michChart = makeChart($("mich-chart"), $("mich-tip"), $("mich-chart-readout"), () => {
    const series = [];
    if ($("mich-show-exp").checked) series.push({ label: "Esperada Michigan", color: "#8c2f1b",
      width: 2.2, data: MI.series.exp, fmt: v => fmt(v, 1) + "%" });
    if ($("mich-show-cpi").checked) series.push({ label: "IPC i.a.", color: "#14532d",
      width: 2.0, data: MI.series.cpi, fmt: v => signed(v, 1) + "%" });
    if ($("mich-show-real").checked) series.push({ label: "Realizado +12m", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: MI.series.real, fmt: v => signed(v, 1) + "%" });
    return { dates: MI.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["mich-show-exp", "mich-show-cpi", "mich-show-real"].forEach(id =>
    $(id).addEventListener("change", () => michChart.draw()));
  michChart.draw();
  $("mich-bucket-table").querySelector("tbody").innerHTML =
    MI.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td>${signed(b.realized_median_pct, 1)}%</td>` +
      `<td class="${cls(b.error_median_pp)}">${signed(b.error_median_pp, 1)}</td>` +
      `<td>${fmt(b.mae_pp, 1)}</td></tr>`).join("");
  $("mich-era-table").querySelector("tbody").innerHTML =
    MI.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.expected_median_pct, 1)}%</td>` +
      `<td>${signed(e.realized_median_pct, 1)}%</td>` +
      `<td class="${cls(e.error_median_pp)}">${signed(e.error_median_pp, 1)}</td>` +
      `<td>${fmt(e.mae_pp, 1)}</td></tr>`).join("");
  $("mich-facts").textContent =
    `Máximo esperado ${fmt(mi.expected_max_pct, 1)}% en ${mi.expected_max_date.slice(0, 7)}. ` +
    `La encuesta se quedó corta solo el ${fmt(mi.share_under_pct, 0)}% de los meses; peor ` +
    `corta ${signed(mi.worst_under_pp, 1)} pp (${mi.worst_under_date.slice(0, 7)}) y peor ` +
    `larga ${signed(mi.worst_over_pp, 1)} pp (${mi.worst_over_date.slice(0, 7)}). En la ` +
    `gráfica el realizado +12m se dibuja en la fecha de la encuesta: es futuro en ese punto, ` +
    `declarado. Código: macro/michigan_expectations.py.`;

  /* ================= LXXXVI. XLF vs XLK ante tipos ================= */
  const sr = SR.current;
  $("sr-intro").innerHTML =
    `Bancos contra tecnología ante la curva: desde ${sr.start.slice(0, 4)} XLF rindió ` +
    `<strong>${fmt(sr.xlf.multiple, 1)}×, CAGR ${fmt(sr.xlf.cagr_pct, 1)}%</strong> contra XLK ` +
    `${fmt(sr.xlk.multiple, 1)}×, ${fmt(sr.xlk.cagr_pct, 1)}% (ratio relativo en ` +
    `${fmt(sr.ratio_end, 2)} tras pico ${fmt(sr.ratio_max, 2)} en ` +
    `${sr.ratio_max_date.slice(0, 7)}; último año relativo ${signed(sr.rel_12m_pct, 1)}%). ` +
    `La sensibilidad relativa al 10 años es <strong>${signed(sr.beta_rel_10, 1)}% por pp</strong> ` +
    `de cambio mensual del rendimiento (rodante 36m ${signed(sr.beta_roll36, 1)}, corr. ` +
    `${fmt(sr.corr_rel_d10, 2)}): la beta completa y la rodante ni siquiera comparten signo ` +
    `y el alfa mensual fue ` +
    `${signed(sr.alpha_rel_pct, 2)}%. Hoy: 10a ${fmt(sr.y10_pct, 2)}%, 2a ` +
    `${fmt(sr.y2_pct, 2)}%, curva ${signed(sr.curve_pp, 2)} pp. Sin beneficios sectoriales ` +
    `fingidos: precio y tipo, nada más.`;
  numbers("sr-numbers", [
    ["XLF CAGR", fmt(sr.xlf.cagr_pct, 1) + "%", cls(sr.xlf.cagr_pct)],
    ["XLK CAGR", fmt(sr.xlk.cagr_pct, 1) + "%", cls(sr.xlk.cagr_pct)],
    ["Beta relativo a Δ10a", signed(sr.beta_rel_10, 1) + "%/pp", cls(sr.beta_rel_10)],
    ["10 años", fmt(sr.y10_pct, 2) + "%", ""],
  ]);
  function sectorRatesRow(change) {
    return nearest(SR.scenario_grid, "d10_pp", change);
  }
  function renderSrScenario() {
    const r = sectorRatesRow(Number($("sr-scenario").value));
    $("sr-scenario-out").textContent = signed(r.d10_pp, 2) + " pp";
    $("sr-readout").textContent =
      `Si el rendimiento a 10 años se moviera ${signed(r.d10_pp, 2)} pp en un mes, la beta ` +
      `completa (${signed(sr.beta_rel_10, 2)}%/pp) implicaría XLF−XLK ` +
      `${signed(r.rel_implied_beta_pct, 1)}% y la rodante 36 meses ` +
      `(${signed(sr.beta_roll36, 2)}%/pp) ${signed(r.rel_implied_roll_pct, 1)}%: aritmética ` +
      `beta × cambio, sin alfa — y el alfa histórico fue ${signed(sr.alpha_rel_pct, 2)}% ` +
      `mensual. No es una previsión de tipos ni de sectores.`;
    return r.rel_implied_beta_pct;
  }
  $("sr-scenario").addEventListener("input", renderSrScenario);
  $("sr-controls").addEventListener("submit", e => e.preventDefault());
  renderSrScenario();
  $("sr-note").textContent = `${sr.start.slice(0, 4)} → ${sr.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const srChart = makeChart($("sr-chart"), $("sr-tip"), $("sr-chart-readout"), () => {
    const series = [];
    if ($("sr-show-xlf").checked) series.push({ label: "XLF bancos", color: "#14532d",
      width: 2.2, data: SR.series.xlf, fmt: v => fmt(v, 2) + "×" });
    if ($("sr-show-xlk").checked) series.push({ label: "XLK tecnología", color: "#8c2f1b",
      width: 2.0, data: SR.series.xlk, fmt: v => fmt(v, 2) + "×" });
    if ($("sr-show-spy").checked) series.push({ label: "SPY", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: SR.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: SR.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["sr-show-xlf", "sr-show-xlk", "sr-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => srChart.draw()));
  srChart.draw();
  $("sr-bucket-table").querySelector("tbody").innerHTML =
    SR.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.xlf_median_pct)}">${signed(b.xlf_median_pct, 1)}%</td>` +
      `<td class="${cls(b.xlk_median_pct)}">${signed(b.xlk_median_pct, 1)}%</td>` +
      `<td class="${cls(b.rel_median_pct)}">${signed(b.rel_median_pct, 1)}%</td>` +
      `<td>${fmt(b.rel_win_pct, 0)}%</td></tr>`).join("");
  $("sr-era-table").querySelector("tbody").innerHTML =
    SR.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.xlf_pct)}">${signed(e.xlf_pct, 0)}%</td>` +
      `<td class="${cls(e.xlk_pct)}">${signed(e.xlk_pct, 0)}%</td>` +
      `<td class="${cls(e.beta_rel_10)}">${signed(e.beta_rel_10, 1)}</td>` +
      `<td>${fmt(e.corr_rel_d10, 2)}</td><td>${fmt(e.y10_end_pct, 1)}%</td></tr>`).join("");
  $("sr-facts").textContent =
    `Betas por sector a Δ10a: XLF ${signed(sr.beta_xlf_10, 1)}%/pp y XLK ` +
    `${signed(sr.beta_xlk_10, 1)}%/pp — ambos suben con el tipo en la muestra completa ` +
    `(régimen de crecimiento), el banco algo más; solo en meses de subida >0,25 pp la ` +
    `mediana tecnológica se aplana. Beta relativo a Δ2a ${signed(sr.beta_rel_2, 1)} ` +
    `y a la pendiente ${signed(sr.beta_rel_curve, 1)}%/pp. Yield de distribución XLF ` +
    `${fmt(sr.xlf_dist_yield_pct, 1)}% contra XLK ${fmt(sr.xlk_dist_yield_pct, 1)}%. XLF ` +
    `expulsó real estate en 2016: el sector de hoy no es el de 1999. ` +
    `Código: strategies/xlf_xlk_rates.py.`;

  /* ================= LXXXVII. Cuota de letras ================= */
  const bs = BS.current;
  $("bs-intro").innerHTML =
    `El Tesoro se financia corto: letras por <strong>${fmt(bs.bills_tn, 1)} billones USD</strong>, ` +
    `el <strong>${fmt(bs.share_pct, 1)}% de la deuda negociable</strong> ` +
    `(${fmt(bs.total_tn, 1)} billones) al ${bs.asof.slice(0, 7)} — percentil ` +
    `${fmt(bs.share_percentile, 0)} desde 1945, mediana ${fmt(bs.share_median_pct, 1)}%, ` +
    `máximo ${fmt(bs.share_max_pct, 1)}% en ${bs.share_max_date.slice(0, 4)} y mínimo ` +
    `${fmt(bs.share_min_pct, 1)}% en ${bs.share_min_date.slice(0, 4)}. En 4 trimestres las ` +
    `letras cambiaron ${signed(bs.bills_change_4q_tn, 1)} billones y la cuota ` +
    `${signed(bs.share_change_4q_pp, 1)} pp. La escalera cobra por esperar: SHY, IEF y TLT ` +
    `descompuestos abajo en carry y precio. Sin serie de buyback verificada en FRED: no se ` +
    `finge una, se mide la cuota.`;
  numbers("bs-numbers", [
    ["Cuota de letras", fmt(bs.share_pct, 1) + "%", ""],
    ["Letras", fmt(bs.bills_tn, 1) + " bill. USD", ""],
    ["Negociable total", fmt(bs.total_tn, 1) + " bill. USD", ""],
    ["Percentil desde 1945", fmt(bs.share_percentile, 0), ""],
  ]);
  function billShareRow(share) {
    return nearest(BS.scenario_grid, "share_pct", share);
  }
  function renderBsScenario() {
    const r = billShareRow(Number($("bs-scenario").value));
    $("bs-scenario-out").textContent = fmt(r.share_pct, 0) + "%";
    const fwd = r.tlt_minus_shy_fwd4q_median_pct;
    $("bs-readout").textContent =
      `Cuota de letras del ${fmt(r.share_pct, 0)}% = bucket «${r.bucket}» ` +
      `(${fmt(r.quarters_etf, 0)} trimestres con ETF forward desde 2002, rezago 1T): ` +
      (fwd === null ? "sin trimestres ETF en ese bucket, " :
        `TLT rindió mediano ${signed(fwd, 1)}% más que SHY en los 4 trimestres siguientes ` +
        `(solapado), `) +
      `y la cuota misma cambió mediano ${signed(r.share_change4q_median_pp, 1)} pp en 4 ` +
      `trimestres en toda la muestra. Consulta histórica, no previsión de emisión ni de tipos.`;
    return r.share_change4q_median_pp;
  }
  $("bs-scenario").addEventListener("input", renderBsScenario);
  $("bs-controls").addEventListener("submit", e => e.preventDefault());
  renderBsScenario();
  $("bs-note").textContent = `1955 → ${bs.asof.slice(0, 7)} · trimestral, %`;
  const bsChart = makeChart($("bs-chart"), $("bs-tip"), $("bs-chart-readout"), () => {
    const series = [];
    if ($("bs-show-share").checked) series.push({ label: "Cuota de letras", color: "#14532d",
      width: 2.2, data: BS.series.share, fmt: v => fmt(v, 1) + "%" });
    if ($("bs-show-fed").checked) series.push({ label: "Fed funds", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: BS.series.fed, fmt: v => fmt(v, 1) + "%" });
    return { dates: BS.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["bs-show-share", "bs-show-fed"].forEach(id =>
    $(id).addEventListener("change", () => bsChart.draw()));
  bsChart.draw();
  $("bs-bucket-table").querySelector("tbody").innerHTML =
    BS.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters_all, 0)}</td>` +
      `<td>${fmt(b.share_median_pct, 1)}%</td>` +
      `<td class="${b.tlt_minus_shy_fwd4q_median_pct === null ? "" :
        cls(b.tlt_minus_shy_fwd4q_median_pct)}">` +
      `${b.tlt_minus_shy_fwd4q_median_pct === null ? "sin ETF" :
        signed(b.tlt_minus_shy_fwd4q_median_pct, 1) + "%"}</td>` +
      `<td class="${cls(b.share_change4q_median_pp)}">${signed(b.share_change4q_median_pp, 1)} pp</td></tr>`).join("");
  $("bs-ladder-table").querySelector("tbody").innerHTML =
    BS.ladder.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td class="${cls(a.carry_ann_pct)}">${signed(a.carry_ann_pct, 1)}%</td>` +
      `<td class="${cls(a.price_ann_pct)}">${signed(a.price_ann_pct, 1)}%</td></tr>`).join("");
  $("bs-facts").textContent =
    `Eras de la cuota (mediana): ${BS.eras.map(e =>
      `${e.era} ${fmt(e.share_median_pct, 1)}%`).join("; ")}. Corr. cuota con fed funds ` +
    `${fmt(bs.corr_share_fedfunds, 2)}: financiarse corto no es simplemente «tipos altos». ` +
    `Escalera desde ${bs.etf_start.slice(0, 7)} mensual; carry/precio es descomposición ` +
    `proxy con distribuciones, no duración publicada. Código: macro/treasury_bill_share.py.`;

  window.FA_WAVE20 = { gdpRow, michiganRow, sectorRatesRow, billShareRow };
})();
