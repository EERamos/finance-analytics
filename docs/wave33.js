"use strict";
/* Finance Analytics ola 33 — gasto estatal/local por función
   (CXLVII, flujos ya en CXXIX, impuestos E/L en CXXXIV,
   federal en CXLIII), contribuciones domésticas C/I/G al PIB
   real (CXLVIII, netas ya en CXLIV), cuántica QTUM contra QQQ
   (CXLIX, WQTM vivo en bloque corto propio, SOXX contraste) y
   mercado extendido VXF contra SPTM (CL, mercado total ya en
   CXLVI). Datos reales FRED/yfinance; escenarios = consulta de
   tabla o mezcla histórica etiquetada. Validado en
   tests/validate_wave33.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const SX = window.STATEEXP_DATA, DC = window.DOMESTIC_DATA,
        QT = window.QUANTUM_DATA, XM = window.EXTENDEDMARKET_DATA;
  if (!SX || !DC || !QT || !XM) {
    $("sx-intro").textContent = "No se pudieron cargar los datos de la ola 33. " +
      "Ejecuta macro/state_local_expenditure_composition.py, " +
      "macro/domestic_contributions_gdp.py, " +
      "strategies/quantum_qtum_qqq.py y " +
      "strategies/extended_market_vxf_sptm.py.";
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

  /* tira de edición CXLVII–CL */
  $("strip-stateexp").textContent =
    `beneficios ${fmt(SX.current.benefits_share_pct, 1)}% del gasto E/L · consumo ${fmt(SX.current.consumption_share_pct, 0)}%`;
  $("strip-domestic").textContent =
    `C+I+G ${signed(DC.current.domestic_pp, 1)} pp al PIB · I ${signed(DC.current.inv_pp, 1)} pp`;
  $("strip-quantum").textContent =
    `QTUM ${fmt(QT.current.qtum.cagr_pct, 1)}% vs QQQ ${fmt(QT.current.qqq.cagr_pct, 1)}% CAGR`;
  $("strip-extended").textContent =
    `VXF ${fmt(XM.current.vxf.cagr_pct, 1)}% vs SPTM ${fmt(XM.current.sptm.cagr_pct, 1)}% CAGR`;

  /* ============ CXLVII. Gasto estatal/local por función ============ */
  const sx = SX.current;
  $("sx-intro").innerHTML =
    `En qué se va el gasto estatal/local, al ${sx.asof.slice(0, 7)}: gasto corriente ` +
    `<strong>${fmt(sx.total_gdp_pct, 1)}% del PIB (percentil ` +
    `${fmt(sx.total_gdp_percentile, 0)} desde 1947)</strong>. Por función, sobre ` +
    `ese gasto: consumo/servicios ${fmt(sx.consumption_share_pct, 1)}%, beneficios ` +
    `sociales ${fmt(sx.benefits_share_pct, 1)}% (percentil ` +
    `${fmt(sx.benefits_share_percentile, 0)}; Medicaid es el ` +
    `${fmt(sx.medicaid_benefits_pct, 0)}% de los beneficios) e intereses ` +
    `${fmt(sx.interest_share_pct, 1)}%. Flujos ya en CXXIX, impuestos E/L en ` +
    `CXXXIV y federal en CXLIII. Consumo y beneficios, corr. ` +
    `${fmt(sx.corr_consumption_benefits_share, 2)}; forward SPY ` +
    `${fmt(sx.corr_forward_spy, 2)}: composición, no señal.`;
  numbers("sx-numbers", [
    ["Gasto E/L", fmt(sx.total_gdp_pct, 1) + "% PIB", ""],
    ["Consumo", fmt(sx.consumption_share_pct, 1) + "% gasto", ""],
    ["Beneficios", fmt(sx.benefits_share_pct, 1) + "% gasto", ""],
    ["Intereses", fmt(sx.interest_share_pct, 1) + "% gasto", ""],
  ]);
  function stateExpRow(v) { return nearest(SX.scenario_grid, "benefits_share_pct", v); }
  function renderSxScenario() {
    const r = stateExpRow(Number($("sx-scenario").value));
    $("sx-scenario-out").textContent = fmt(r.benefits_share_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("sx-readout").textContent =
      `Beneficios al ${fmt(r.benefits_share_pct, 1)}% del gasto estatal/local = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Cuota alta = Medicaid/transferencias: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("sx-scenario").addEventListener("input", renderSxScenario);
  $("sx-controls").addEventListener("submit", e => e.preventDefault());
  renderSxScenario();
  $("sx-note").textContent = `1947 → ${sx.asof.slice(0, 7)} · trimestral, % del gasto corriente`;
  const sxChart = makeChart($("sx-chart"), $("sx-tip"), $("sx-chart-readout"), () => {
    const series = [];
    if ($("sx-show-consumption").checked) series.push({ label: "Consumo", color: "#14532d",
      width: 2.2, data: SX.series.consumption, fmt: v => fmt(v, 1) + "%" });
    if ($("sx-show-benefits").checked) series.push({ label: "Beneficios", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SX.series.benefits, fmt: v => fmt(v, 1) + "%" });
    if ($("sx-show-medicaid").checked) series.push({ label: "Medicaid", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SX.series.medicaid, fmt: v => fmt(v, 1) + "%" });
    if ($("sx-show-interest").checked) series.push({ label: "Intereses", color: "#31556e",
      width: 1.6, dash: [8, 3], data: SX.series.interest, fmt: v => fmt(v, 1) + "%" });
    return { dates: SX.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["sx-show-consumption", "sx-show-benefits", "sx-show-medicaid", "sx-show-interest"].forEach(id =>
    $(id).addEventListener("change", () => sxChart.draw()));
  sxChart.draw();
  $("sx-bucket-table").querySelector("tbody").innerHTML =
    SX.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("sx-era-table").querySelector("tbody").innerHTML =
    SX.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.total_gdp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.consumption_median_pct, 1)}%</td>` +
      `<td>${fmt(e.benefits_median_pct, 1)}%</td>` +
      `<td>${fmt(e.medicaid_benefits_median_pct, 1)}%</td>` +
      `<td>${fmt(e.interest_median_pct, 1)}%</td></tr>`).join("");
  $("sx-facts").textContent =
    `Sobre PIB: consumo ${fmt(sx.consumption_gdp_pct, 1)}%, beneficios ` +
    `${fmt(sx.benefits_gdp_pct, 1)}% (Medicaid ${fmt(sx.medicaid_gdp_pct, 1)}%) e ` +
    `intereses ${fmt(sx.interest_gdp_pct, 1)}%. La compensación de empleados es el ` +
    `${fmt(sx.compensation_consumption_pct, 0)}% del consumo: servicios públicos son ` +
    `sobre todo nómina, y NIPA no separa educación trimestral aquí. Las tres ` +
    `funciones suman ${fmt(sx.assigned_share_pct, 1)}% (residuo subsidios ` +
    `${fmt(sx.residual_share_pct, 1)}%, calculado). Beneficios i.a. ` +
    `${signed(sx.benefits_yoy_pct, 1)}%, Medicaid ${signed(sx.medicaid_yoy_pct, 1)}%, ` +
    `consumo ${signed(sx.consumption_yoy_pct, 1)}%. Beneficios llegaron al ` +
    `${fmt(sx.benefits_share_max_pct, 1)}% en ${sx.benefits_share_max_date.slice(0, 7)}; ` +
    `intereses al ${fmt(sx.interest_share_max_pct, 1)}% en ` +
    `${sx.interest_share_max_date.slice(0, 7)}. ` +
    `Medicaid existe desde 1966 (mediana de era 1947–1969 solo sobre 1966–1969); ` +
    `bucket >28% con solo 9 trimestres y <20% con 6 de SPY, no comparables. ` +
    `Código: macro/state_local_expenditure_composition.py.`;

  /* ============ CXLVIII. Contribuciones domésticas C/I/G ============ */
  const dc = DC.current;
  $("dc-intro").innerHTML =
    `Motor doméstico del PIB, al ${dc.asof.slice(0, 7)}: consumo ` +
    `${signed(dc.pce_pp, 2)} pp + inversión ${signed(dc.inv_pp, 2)} pp + gobierno ` +
    `${signed(dc.gov_pp, 2)} pp = <strong>${signed(dc.domestic_pp, 2)} pp (percentil ` +
    `${fmt(dc.domestic_percentile, 0)} desde 1947)</strong>, con netas ` +
    `${signed(dc.net_pp, 2)} pp (ya en CXLIV) y PIB real ${signed(dc.gdp_pct, 1)}% ` +
    `SAAR. Medianas históricas C/I/G: ${signed(dc.pce_median_pp, 1)}/` +
    `${signed(dc.inv_median_pp, 1)}/${signed(dc.gov_median_pp, 1)} pp. Forward SPY ` +
    `${fmt(dc.corr_forward_spy, 2)}: contribución, no señal.`;
  numbers("dc-numbers", [
    ["Doméstico C+I+G", signed(dc.domestic_pp, 2) + " pp", cls(dc.domestic_pp)],
    ["Consumo C", signed(dc.pce_pp, 2) + " pp", ""],
    ["Inversión I", signed(dc.inv_pp, 2) + " pp", ""],
    ["Gobierno G", signed(dc.gov_pp, 2) + " pp", ""],
  ]);
  function domesticRow(v) { return nearest(DC.scenario_grid, "domestic_pp", v); }
  function renderDcScenario() {
    const r = domesticRow(Number($("dc-scenario").value));
    $("dc-scenario-out").textContent = signed(r.domestic_pp, 2) + " pp";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("dc-readout").textContent =
      `Contribución doméstica supuesta de ${signed(r.domestic_pp, 2)} pp = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Que empuje hoy no anuncia mañana: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("dc-scenario").addEventListener("input", renderDcScenario);
  $("dc-controls").addEventListener("submit", e => e.preventDefault());
  renderDcScenario();
  $("dc-note").textContent = `1947 → ${dc.asof.slice(0, 7)} · trimestral, pp SAAR`;
  const dcChart = makeChart($("dc-chart"), $("dc-tip"), $("dc-chart-readout"), () => {
    const series = [];
    if ($("dc-show-pce").checked) series.push({ label: "Consumo C", color: "#14532d",
      width: 2.0, data: DC.series.pce, fmt: v => signed(v, 2) + " pp" });
    if ($("dc-show-inv").checked) series.push({ label: "Inversión I", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: DC.series.inv, fmt: v => signed(v, 2) + " pp" });
    if ($("dc-show-gov").checked) series.push({ label: "Gobierno G", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: DC.series.gov, fmt: v => signed(v, 2) + " pp" });
    if ($("dc-show-domestic").checked) series.push({ label: "Doméstico C+I+G", color: "#31556e",
      width: 2.2, dash: [8, 3], data: DC.series.domestic, fmt: v => signed(v, 2) + " pp" });
    return { dates: DC.series.dates, series, yFmt: v => fmt(v, 0) + " pp" };
  });
  ["dc-show-pce", "dc-show-inv", "dc-show-gov", "dc-show-domestic"].forEach(id =>
    $(id).addEventListener("change", () => dcChart.draw()));
  dcChart.draw();
  $("dc-bucket-table").querySelector("tbody").innerHTML =
    DC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("dc-era-table").querySelector("tbody").innerHTML =
    DC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${signed(e.pce_median_pp, 2)} pp</td>` +
      `<td>${signed(e.inv_median_pp, 2)} pp</td>` +
      `<td>${signed(e.gov_median_pp, 2)} pp</td>` +
      `<td>${signed(e.domestic_median_pp, 2)} pp</td>` +
      `<td>${fmt(e.gdp_median_pct, 1)}%</td></tr>`).join("");
  $("dc-facts").textContent =
    `Medias C/I/G ${signed(dc.pce_mean_pp, 2)}/${signed(dc.inv_mean_pp, 2)}/` +
    `${signed(dc.gov_mean_pp, 2)} pp; positivas el ${fmt(dc.pce_positive_pct, 0)}%/` +
    `${fmt(dc.inv_positive_pct, 0)}%/${fmt(dc.gov_positive_pct, 0)}% de trimestres y ` +
    `la mayor de las tres el ${fmt(dc.pce_largest_pct, 0)}%/` +
    `${fmt(dc.inv_largest_pct, 0)}%/${fmt(dc.gov_largest_pct, 0)}%. |Inversión| ` +
    `mediana ${fmt(dc.inv_abs_median_pp, 2)} pp contra |consumo| ` +
    `${fmt(dc.pce_abs_median_pp, 2)} pp: la inversión es el componente que oscila. ` +
    `Extremos domésticos: ${signed(dc.domestic_max_pp, 1)} pp en ` +
    `${dc.domestic_max_date.slice(0, 7)} y ${signed(dc.domestic_min_pp, 1)} pp en ` +
    `${dc.domestic_min_date.slice(0, 7)} (pandemia, no tendencia). Identidad ` +
    `C+I+G+netas−PIB: error máximo ${fmt(dc.identity_max_err_pp, 2)} pp. Corr. ` +
    `doméstico-PIB contemporánea ${fmt(dc.corr_domestic_gdp, 2)}, consumo-inversión ` +
    `${fmt(dc.corr_pce_inv, 2)}. Código: macro/domestic_contributions_gdp.py.`;

  /* ============ CXLIX. Cuántica QTUM vs QQQ ============ */
  const qt = QT.current;
  $("qt-intro").innerHTML =
    `Computación cuántica cotizada, desde ${qt.start.slice(0, 4)}: QTUM rindió ` +
    `<strong>${fmt(qt.qtum.multiple, 2)}×, CAGR ${fmt(qt.qtum.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(qt.qtum.vol_pct, 0)}% y DD mensual ${fmt(qt.qtum.max_dd_monthly_pct, 0)}%; ` +
    `QQQ (contraste tecnológico) ${fmt(qt.qqq.multiple, 2)}×, ${fmt(qt.qqq.cagr_pct, 1)}%; ` +
    `SOXX (solo contraste) ${fmt(qt.soxx.cagr_pct, 1)}% y SPY ${fmt(qt.spy.cagr_pct, 1)}%. ` +
    `Corr. QTUM-QQQ ${fmt(qt.corr_qtum_qqq, 2)}, con SOXX ${fmt(qt.corr_qtum_soxx, 2)}: ` +
    `nicho tecnológico, betas a SPY ${fmt(qt.beta_qtum_spy, 2)}/` +
    `${fmt(qt.beta_qqq_spy, 2)}. Comisiones declaradas QTUM 0,40% y WQTM 0,45% ` +
    `(WQTM vivo desde ${qt.wqtm_own_start.slice(0, 7)}, bloque corto propio).`;
  numbers("qt-numbers", [
    ["QTUM CAGR", fmt(qt.qtum.cagr_pct, 1) + "%", cls(qt.qtum.cagr_pct)],
    ["QQQ CAGR", fmt(qt.qqq.cagr_pct, 1) + "%", cls(qt.qqq.cagr_pct)],
    ["Corr. QTUM-QQQ", fmt(qt.corr_qtum_qqq, 2), ""],
    ["DD mensual QTUM", fmt(qt.qtum.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function quantumRow(w) { return nearest(QT.scenario_grid, "weight_qtum_pct", w); }
  function renderQtScenario() {
    const r = quantumRow(Number($("qt-scenario").value));
    $("qt-scenario-out").textContent = fmt(r.weight_qtum_pct, 0) + "%";
    $("qt-readout").textContent =
      `Mezcla ${fmt(r.weight_qtum_pct, 0)}% QTUM / ${fmt(100 - r.weight_qtum_pct, 0)}% ` +
      `QQQ rebalanceada cada mes desde ${qt.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(qt.corr_qtum_qqq, 2)} mezclar reparte el envoltorio, no el riesgo ` +
      `de nicho: historia desde 2018, sin GFC.`;
    return r.cagr_pct;
  }
  $("qt-scenario").addEventListener("input", renderQtScenario);
  $("qt-controls").addEventListener("submit", e => e.preventDefault());
  renderQtScenario();
  $("qt-note").textContent = `${qt.start.slice(0, 4)} → ${qt.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const qtChart = makeChart($("qt-chart"), $("qt-tip"), $("qt-chart-readout"), () => {
    const series = [];
    if ($("qt-show-qtum").checked) series.push({ label: "QTUM cuántica", color: "#14532d",
      width: 2.2, data: QT.series.qtum, fmt: v => fmt(v, 2) + "×" });
    if ($("qt-show-qqq").checked) series.push({ label: "QQQ contraste", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: QT.series.qqq, fmt: v => fmt(v, 2) + "×" });
    if ($("qt-show-soxx").checked) series.push({ label: "SOXX contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: QT.series.soxx, fmt: v => fmt(v, 2) + "×" });
    return { dates: QT.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["qt-show-qtum", "qt-show-qqq", "qt-show-soxx"].forEach(id =>
    $(id).addEventListener("change", () => qtChart.draw()));
  qtChart.draw();
  $("qt-asset-table").querySelector("tbody").innerHTML =
    QT.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("qt-era-table").querySelector("tbody").innerHTML =
    QT.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.qtum_pct)}">${signed(e.qtum_pct, 0)}%</td>` +
      `<td class="${cls(e.qqq_pct)}">${signed(e.qqq_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_qtum_spy, 2)}</td><td>${fmt(e.beta_qqq_spy, 2)}</td></tr>`).join("");
  $("qt-facts").textContent =
    `WQTM en su bloque corto desde ${qt.wqtm_own_start.slice(0, 7)}: ` +
    `${fmt(qt.wqtm_own.multiple, 2)}×, vol ${fmt(qt.wqtm_own.vol_pct, 0)}%, DD mensual ` +
    `${fmt(qt.wqtm_own.max_dd_monthly_pct, 0)}% (vivo, sin distribuciones; CAGR no ` +
    `comparable con ~13 meses). Beta rodante QTUM a SPY ` +
    `${fmt(qt.beta_roll36, 2)} (mediana ${fmt(qt.beta_roll36_median, 2)}); exceso ` +
    `QTUM/QQQ a 36 meses ${signed(qt.excess36_pct, 1)}%. Yield de distribución ` +
    `QTUM ${fmt(qt.qtum_dist_yield_pct, 1)}% y QQQ ${fmt(qt.qqq_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC; distribuciones irregulares). ` +
    `Código: strategies/quantum_qtum_qqq.py.`;

  /* ============ CL. Mercado extendido VXF vs SPTM ============ */
  const xm = XM.current;
  $("xm-intro").innerHTML =
    `Completar el S&amp;P 500 o comprar el compuesto, desde ${xm.start.slice(0, 4)}: ` +
    `VXF (extendido, sin S&amp;P 500) rindió <strong>${fmt(xm.vxf.multiple, 1)}×, CAGR ` +
    `${fmt(xm.vxf.cagr_pct, 1)}%</strong> con vol ${fmt(xm.vxf.vol_pct, 1)}%; SPTM ` +
    `(S&amp;P 1500) ${fmt(xm.sptm.multiple, 1)}×, ${fmt(xm.sptm.cagr_pct, 1)}%; SPY ` +
    `(contraste large) ${fmt(xm.spy.cagr_pct, 1)}% y QQQ ${fmt(xm.qqq.cagr_pct, 1)}%. ` +
    `Betas a SPY ${fmt(xm.beta_vxf_spy, 2)}/${fmt(xm.beta_sptm_spy, 2)}, corr. ` +
    `VXF-SPTM ${fmt(xm.corr_vxf_sptm, 2)}: el complemento no descorrelaciona. ` +
    `Comisiones declaradas VXF 0,05% y SPTM 0,03%; yield de distribución ` +
    `${fmt(xm.vxf_dist_yield_pct, 1)}% contra ${fmt(xm.sptm_dist_yield_pct, 1)}%. ` +
    `Mercado total VTI/ITOT ya en CXLVI.`;
  numbers("xm-numbers", [
    ["VXF CAGR", fmt(xm.vxf.cagr_pct, 1) + "%", cls(xm.vxf.cagr_pct)],
    ["SPTM CAGR", fmt(xm.sptm.cagr_pct, 1) + "%", cls(xm.sptm.cagr_pct)],
    ["Corr. VXF-SPTM", fmt(xm.corr_vxf_sptm, 2), ""],
    ["Vol diferencia", fmt(xm.tracking_te_pct, 2) + "%", ""],
  ]);
  function extendedRow(w) { return nearest(XM.scenario_grid, "weight_vxf_pct", w); }
  function renderXmScenario() {
    const r = extendedRow(Number($("xm-scenario").value));
    $("xm-scenario-out").textContent = fmt(r.weight_vxf_pct, 0) + "%";
    $("xm-readout").textContent =
      `Mezcla ${fmt(r.weight_vxf_pct, 0)}% VXF / ${fmt(100 - r.weight_vxf_pct, 0)}% ` +
      `SPTM rebalanceada cada mes desde ${xm.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(xm.corr_vxf_sptm, 2)} mezclar inclina a mid/small, no diversifica ` +
      `el mercado: común con GFC incluida.`;
    return r.cagr_pct;
  }
  $("xm-scenario").addEventListener("input", renderXmScenario);
  $("xm-controls").addEventListener("submit", e => e.preventDefault());
  renderXmScenario();
  $("xm-note").textContent = `${xm.start.slice(0, 4)} → ${xm.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const xmChart = makeChart($("xm-chart"), $("xm-tip"), $("xm-chart-readout"), () => {
    const series = [];
    if ($("xm-show-vxf").checked) series.push({ label: "VXF extendido", color: "#14532d",
      width: 2.2, data: XM.series.vxf, fmt: v => fmt(v, 2) + "×" });
    if ($("xm-show-sptm").checked) series.push({ label: "SPTM S&P 1500", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: XM.series.sptm, fmt: v => fmt(v, 2) + "×" });
    if ($("xm-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: XM.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: XM.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["xm-show-vxf", "xm-show-sptm", "xm-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => xmChart.draw()));
  xmChart.draw();
  $("xm-asset-table").querySelector("tbody").innerHTML =
    XM.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("xm-era-table").querySelector("tbody").innerHTML =
    XM.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.vxf_pct)}">${signed(e.vxf_pct, 0)}%</td>` +
      `<td class="${cls(e.sptm_pct)}">${signed(e.sptm_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_vxf_spy, 2)}</td><td>${fmt(e.beta_sptm_spy, 2)}</td></tr>`).join("");
  $("xm-facts").textContent =
    `SPTM en su propio bloque desde ${xm.sptm_own_start.slice(0, 7)}: ` +
    `${fmt(xm.sptm_own.multiple, 1)}×, CAGR ${fmt(xm.sptm_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(xm.sptm_own.max_dd_monthly_pct, 0)}% (no comparable); VTI propio ` +
    `desde ${xm.vti_own_start.slice(0, 7)}: CAGR ${fmt(xm.vti_own.cagr_pct, 1)}% ` +
    `(ya en CXLVI). Diferencia mensual VXF−SPTM mediana ` +
    `${signed(xm.tracking_diff_median_pp, 2)} pp, volatilidad de la diferencia anualizada ` +
    `${fmt(xm.tracking_te_pct, 2)}% y VXF ganó el ` +
    `${fmt(xm.vxf_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(xm.excess36_pct, 1)}%. Crecimiento de distribución 2010–2025 VXF ` +
    `${fmt(xm.vxf_dist_growth_pct, 1)}% contra SPTM ${fmt(xm.sptm_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/extended_market_vxf_sptm.py.`;

  window.FA_WAVE33 = { stateExpRow, domesticRow, quantumRow, extendedRow };
})();
