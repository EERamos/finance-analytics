"use strict";
/* Finance Analytics ola 25 — gasto en construcción e inversión
   residencial (CIX), cuota del e-commerce minorista (CX),
   ciberseguridad CIBR/HACK (CXI) y calidad/dividendo
   internacional IQLT/VIGI (CXII, distinto del VYMI de la XCII).
   Datos reales FRED/yfinance; escenarios = consulta de tabla o
   mezcla histórica etiquetada. Validado en
   tests/validate_wave25.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const CS = window.CONSTRUCTION_DATA, EC = window.ECOMMERCE_DATA,
        CY = window.CYBERSECURITY_DATA, IQ = window.INTLQUALITY_DATA;
  if (!CS || !EC || !CY || !IQ) {
    $("cs-intro").textContent = "No se pudieron cargar los datos de la ola 25. " +
      "Ejecuta macro/construction_spending.py, macro/ecommerce_retail.py, " +
      "strategies/cybersecurity_cibr_hack.py y strategies/intl_quality_dividend.py.";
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

  /* tira de edición CIX–CXII */
  $("strip-construction").textContent =
    `residencial ${signed(CS.current.res_yoy_pct, 1)}% i.a. · cuota ${fmt(CS.current.res_share_pct, 0)}%`;
  $("strip-ecommerce").textContent =
    `e-commerce ${fmt(EC.current.share_pct, 1)}% del minorista · ${signed(EC.current.pp_yoy, 1)} pp i.a.`;
  $("strip-cybersecurity").textContent =
    `CIBR ${fmt(CY.current.cibr.cagr_pct, 1)}% vs HACK ${fmt(CY.current.hack.cagr_pct, 1)}% CAGR`;
  $("strip-intlquality").textContent =
    `IQLT ${fmt(IQ.current.iqlt.cagr_pct, 1)}% vs VIGI ${fmt(IQ.current.vigi.cagr_pct, 1)}% CAGR`;

  /* ================= CIX. Construcción residencial ================= */
  const cs = CS.current;
  $("cs-intro").innerHTML =
    `Dólares, no unidades, al ${cs.asof.slice(0, 7)}: gasto total ` +
    `<strong>${fmt(cs.total_busd, 0)} miles M SAAR (${signed(cs.total_yoy_pct, 1)}% ` +
    `interanual), residencial privado ${fmt(cs.res_busd, 0)} ` +
    `(${signed(cs.res_yoy_pct, 1)}%, cuota ${fmt(cs.res_share_pct, 0)}% contra máximo ` +
    `${fmt(cs.res_share_max_pct, 0)}% en ${cs.res_share_max_date.slice(0, 4)})</strong> ` +
    `y no residencial ${signed(cs.nonres_yoy_pct, 1)}%. La inversión residencial real ` +
    `es el ${fmt(cs.gdp_share_pct, 1)}% del PIB real (cociente encadenado, aproximado; ` +
    `percentil ${fmt(cs.gdp_share_percentile, 0)}) con hipoteca 30a al ` +
    `${fmt(cs.mortgage_pct, 1)}% e inicios ${signed(cs.starts_yoy_pct, 1)}% interanual. ` +
    `Coincide más que anuncia: corr. con inicios ${fmt(cs.corr_res_starts, 2)}, con ` +
    `empleo en construcción ${fmt(cs.corr_res_employ, 2)} y forward con SPY a 12 meses ` +
    `${fmt(cs.corr_forward_spy, 2)}. Inicios ya en XLII y asequibilidad en LXVI; aquí ` +
    `manda el dólar nominal, sin deflactar.`;
  numbers("cs-numbers", [
    ["Residencial i.a.", signed(cs.res_yoy_pct, 1) + "%", cls(cs.res_yoy_pct)],
    ["Cuota residencial", fmt(cs.res_share_pct, 0) + "%", ""],
    ["Inversión resid. / PIB", fmt(cs.gdp_share_pct, 1) + "%", ""],
    ["Corr. forward SPY", fmt(cs.corr_forward_spy, 2), ""],
  ]);
  function constructionRow(yoy) {
    return nearest(CS.scenario_grid, "res_yoy_pct", yoy);
  }
  function renderCsScenario() {
    const r = constructionRow(Number($("cs-scenario").value));
    $("cs-scenario-out").textContent = signed(r.res_yoy_pct, 1) + "%";
    $("cs-readout").textContent =
      `Gasto residencial al ${signed(r.res_yoy_pct, 1)}% interanual (media 3m) = régimen ` +
      `«${r.bucket}» (${fmt(r.months, 0)} meses, rezago 1 mes por publicación): la ` +
      `producción industrial rindió mediana ${signed(r.indpro_fwd6_median_pct, 1)}% ` +
      `anualizada a 6 meses, SPY ${signed(r.spy_fwd12_median_pct, 1)}% mediano a 12 meses ` +
      `y hubo recesión en 12 meses el ${fmt(r.recession_share_pct, 0)}% de las veces ` +
      `(solapado). El desplome sí marca recesión; el resto, consulta histórica.`;
    return r.spy_fwd12_median_pct;
  }
  $("cs-scenario").addEventListener("input", renderCsScenario);
  $("cs-controls").addEventListener("submit", e => e.preventDefault());
  renderCsScenario();
  $("cs-note").textContent = `1993 → ${cs.asof.slice(0, 7)} · mensual, miles M USD SAAR nominal`;
  const csChart = makeChart($("cs-chart"), $("cs-tip"), $("cs-chart-readout"), () => {
    const series = [];
    if ($("cs-show-total").checked) series.push({ label: "Total", color: "#14532d",
      width: 2.2, data: CS.series.total, fmt: v => fmt(v, 0) + " mil M" });
    if ($("cs-show-res").checked) series.push({ label: "Residencial privado", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: CS.series.res, fmt: v => fmt(v, 0) + " mil M" });
    if ($("cs-show-nonres").checked) series.push({ label: "No residencial privado", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: CS.series.nonres, fmt: v => fmt(v, 0) + " mil M" });
    return { dates: CS.series.dates, series,
             yFmt: v => fmt(v, 0) };
  });
  ["cs-show-total", "cs-show-res", "cs-show-nonres"].forEach(id =>
    $(id).addEventListener("change", () => csChart.draw()));
  csChart.draw();
  $("cs-bucket-table").querySelector("tbody").innerHTML =
    CS.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.indpro_fwd6_median_pct)}">${signed(b.indpro_fwd6_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd12_median_pct)}">${signed(b.spy_fwd12_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("cs-era-table").querySelector("tbody").innerHTML =
    CS.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td class="${cls(e.res_yoy_median_pct)}">${signed(e.res_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.share_median_pct, 0)}%</td>` +
      `<td>${fmt(e.total_median_busd, 0)} mil M</td>` +
      `<td class="${cls(e.employ_yoy_median_pct)}">${signed(e.employ_yoy_median_pct, 1)}%</td></tr>`).join("");
  $("cs-facts").textContent =
    `Empleo en construcción ${fmt(cs.employ_k, 0)} mil (${signed(cs.employ_yoy_pct, 1)}% ` +
    `interanual) e inicios ${fmt(cs.starts_k, 0)} mil SAAR. Cuota residencial del PIB ` +
    `máxima ${fmt(cs.gdp_share_max_pct, 1)}% en ${cs.gdp_share_max_date.slice(0, 7)} ` +
    `(encadenado: no es la cuota nominal de 2005). Mejor rezago contra producción ` +
    `industrial: ${fmt(cs.best_lag_months, 0)} meses (corr. ${fmt(cs.best_lag_corr, 2)}; ` +
    `positivo = el gasto adelanta). Nominal sin deflactar: parte del crecimiento es ` +
    `precio de construir. Código: macro/construction_spending.py.`;

  /* ================= CX. E-commerce minorista ================= */
  const ec = EC.current;
  $("ec-intro").innerHTML =
    `Adopción con ciclo dentro al ${ec.asof.slice(0, 7)}: el e-commerce es el ` +
    `<strong>${fmt(ec.share_pct, 1)}% de las ventas minoristas (${signed(ec.pp_yoy, 1)} pp ` +
    `interanual, +${fmt(ec.pp_5y, 1)} pp en 5 años)</strong> con ventas de ` +
    `${fmt(ec.ecom_busd_q, 0)} miles M por trimestre (${signed(ec.ecom_yoy_pct, 1)}% ` +
    `interanual). El salto COVID fue ${fmt(ec.covid_pre_pct, 1)}% → ` +
    `${fmt(ec.covid_peak_pct, 1)}% en dos trimestres y nunca devolvió la cuota. Pero el ` +
    `cambio en pp coincide al revés con el denominador: corr. con el crecimiento ` +
    `minorista ${fmt(ec.corr_pp_retail, 2)} (la cuota sube más cuando la tienda cae) y ` +
    `forward con SPY ${fmt(ec.corr_forward_spy, 2)}. Sin tienda mensual: ` +
    `${fmt(ec.nonstore_share_pct, 1)}% del minorista (incluye catálogo/TV). Grupo de ` +
    `control/PCE ya en LXXXIX.`;
  numbers("ec-numbers", [
    ["Cuota e-commerce", fmt(ec.share_pct, 1) + "%", ""],
    ["Cambio i.a.", signed(ec.pp_yoy, 1) + " pp", cls(ec.pp_yoy)],
    ["Ventas e-com i.a.", signed(ec.ecom_yoy_pct, 1) + "%", cls(ec.ecom_yoy_pct)],
    ["Corr. pp-minorista", fmt(ec.corr_pp_retail, 2), ""],
  ]);
  function ecommerceRow(pp) {
    return nearest(EC.scenario_grid, "pp_change", pp);
  }
  function renderEcScenario() {
    const r = ecommerceRow(Number($("ec-scenario").value));
    $("ec-scenario-out").textContent = signed(r.pp_change, 2) + " pp";
    $("ec-readout").textContent =
      `Cuota subiendo ${signed(r.pp_change, 2)} pp interanual = régimen «${r.bucket}» ` +
      `(${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por publicación): las ventas ` +
      `minoristas totales rindieron mediana ${signed(r.retail_fwd4_median_pct, 1)}% a 4 ` +
      `trimestres, SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano y hubo recesión en 4 ` +
      `trimestres el ${fmt(r.recession_share_pct, 0)}% de las veces (solapado, pocos ` +
      `trimestres). Adopción y denominador mezclados: consulta histórica.`;
    return r.spy_fwd4_median_pct;
  }
  $("ec-scenario").addEventListener("input", renderEcScenario);
  $("ec-controls").addEventListener("submit", e => e.preventDefault());
  renderEcScenario();
  $("ec-note").textContent = `1999 → ${ec.asof.slice(0, 7)} · trimestral, % y pp interanual`;
  const ecChart = makeChart($("ec-chart"), $("ec-tip"), $("ec-chart-readout"), () => {
    const series = [];
    if ($("ec-show-share").checked) series.push({ label: "Cuota e-commerce", color: "#14532d",
      width: 2.2, data: EC.series.share, fmt: v => fmt(v, 1) + "%" });
    if ($("ec-show-pp").checked) series.push({ label: "Cambio i.a. (pp)", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: EC.series.pp, fmt: v => signed(v, 1) + " pp" });
    return { dates: EC.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["ec-show-share", "ec-show-pp"].forEach(id =>
    $(id).addEventListener("change", () => ecChart.draw()));
  ecChart.draw();
  $("ec-bucket-table").querySelector("tbody").innerHTML =
    EC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.retail_fwd4_median_pct)}">${signed(b.retail_fwd4_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd4_median_pct)}">${signed(b.spy_fwd4_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("ec-era-table").querySelector("tbody").innerHTML =
    EC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.share_start_pct, 1)}% → ${fmt(e.share_end_pct, 1)}%</td>` +
      `<td class="${cls(e.pp_yoy_median)}">${signed(e.pp_yoy_median, 1)} pp</td>` +
      `<td class="${cls(e.ecom_yoy_median_pct)}">${signed(e.ecom_yoy_median_pct, 1)}%</td></tr>`).join("");
  $("ec-facts").textContent =
    `De ${fmt(ec.share_start_pct, 1)}% en ${ec.share_start_date.slice(0, 4)} al máximo ` +
    `${fmt(ec.share_max_pct, 1)}% del corte; total minorista implícito ` +
    `${fmt(ec.implied_total_busd_q, 0)} miles M por trimestre. Sin tienda crece ` +
    `${signed(ec.nonstore_yoy_pct, 1)}% interanual contra minorista total ` +
    `${signed(ec.retail_yoy_pct, 1)}% (al ${ec.nonstore_asof.slice(0, 7)}). ECOMPCT no ` +
    `existe con ese id en FRED: la cuota SA es ECOMPCTSA. Código: macro/ecommerce_retail.py.`;

  /* ================= CXI. Ciberseguridad CIBR/HACK ================= */
  const cy = CY.current;
  $("cy-intro").innerHTML =
    `Nicho o software con otro nombre desde ${cy.start.slice(0, 4)}: CIBR rindió ` +
    `<strong>${fmt(cy.cibr.multiple, 1)}×, CAGR ${fmt(cy.cibr.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(cy.cibr.vol_pct, 0)}%; HACK ${fmt(cy.hack.multiple, 1)}×, ` +
    `${fmt(cy.hack.cagr_pct, 1)}%; IGV (software) ${fmt(cy.igv.cagr_pct, 1)}%, QQQ ` +
    `${fmt(cy.qqq.multiple, 1)}×, ${fmt(cy.qqq.cagr_pct, 1)}% y SPY ` +
    `${fmt(cy.spy.cagr_pct, 1)}%. Corr. CIBR-HACK ${fmt(cy.corr_cibr_hack, 2)} y con IGV ` +
    `${fmt(cy.corr_cibr_igv, 2)}: mismo riesgo temático, betas a SPY ` +
    `${fmt(cy.beta_cibr_spy, 2)}/${fmt(cy.beta_hack_spy, 2)} y captura CIBR ` +
    `${fmt(cy.cibr_capture.up_capture, 2)} en subida y ` +
    `${fmt(cy.cibr_capture.down_capture, 2)} en bajada. Semiconductores ya en CVI.`;
  numbers("cy-numbers", [
    ["CIBR CAGR", fmt(cy.cibr.cagr_pct, 1) + "%", cls(cy.cibr.cagr_pct)],
    ["HACK CAGR", fmt(cy.hack.cagr_pct, 1) + "%", cls(cy.hack.cagr_pct)],
    ["Corr. CIBR-HACK", fmt(cy.corr_cibr_hack, 2), ""],
    ["Captura bajista CIBR", fmt(cy.cibr_capture.down_capture, 2), ""],
  ]);
  function cyberRow(weight) {
    return nearest(CY.scenario_grid, "weight_cibr_pct", weight);
  }
  function renderCyScenario() {
    const r = cyberRow(Number($("cy-scenario").value));
    $("cy-scenario-out").textContent = fmt(r.weight_cibr_pct, 0) + "%";
    $("cy-readout").textContent =
      `Mezcla ${fmt(r.weight_cibr_pct, 0)}% CIBR / ${fmt(100 - r.weight_cibr_pct, 0)}% HACK ` +
      `rebalanceada cada mes desde ${cy.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(cy.corr_cibr_hack, 2)} mezclar reparte el envoltorio, no el riesgo: ` +
      `historia sin GFC, no prima prometida.`;
    return r.cagr_pct;
  }
  $("cy-scenario").addEventListener("input", renderCyScenario);
  $("cy-controls").addEventListener("submit", e => e.preventDefault());
  renderCyScenario();
  $("cy-note").textContent = `${cy.start.slice(0, 4)} → ${cy.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const cyChart = makeChart($("cy-chart"), $("cy-tip"), $("cy-chart-readout"), () => {
    const series = [];
    if ($("cy-show-cibr").checked) series.push({ label: "CIBR", color: "#14532d",
      width: 2.2, data: CY.series.cibr, fmt: v => fmt(v, 2) + "×" });
    if ($("cy-show-hack").checked) series.push({ label: "HACK", color: "#8c2f1b",
      width: 2.0, data: CY.series.hack, fmt: v => fmt(v, 2) + "×" });
    if ($("cy-show-qqq").checked) series.push({ label: "QQQ contraste", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: CY.series.qqq, fmt: v => fmt(v, 2) + "×" });
    return { dates: CY.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["cy-show-cibr", "cy-show-hack", "cy-show-qqq"].forEach(id =>
    $(id).addEventListener("change", () => cyChart.draw()));
  cyChart.draw();
  $("cy-asset-table").querySelector("tbody").innerHTML =
    CY.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td></tr>`).join("");
  $("cy-era-table").querySelector("tbody").innerHTML =
    CY.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.cibr_pct)}">${signed(e.cibr_pct, 0)}%</td>` +
      `<td class="${cls(e.hack_pct)}">${signed(e.hack_pct, 0)}%</td>` +
      `<td class="${cls(e.qqq_pct)}">${signed(e.qqq_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_cibr_spy, 2)}</td><td>${fmt(e.beta_hack_spy, 2)}</td></tr>`).join("");
  $("cy-facts").textContent =
    `BUG en su propio bloque desde ${cy.bug_start.slice(0, 7)}: ${fmt(cy.bug.multiple, 1)}×, ` +
    `CAGR ${fmt(cy.bug.cagr_pct, 1)}%, vol ${fmt(cy.bug.vol_pct, 0)}% (no comparable con el ` +
    `bloque común). Beta rodante CIBR ${fmt(cy.beta_roll36, 2)} (mediana ` +
    `${fmt(cy.beta_roll36_median, 2)}); exceso CIBR/HACK a 36 meses ` +
    `${signed(cy.excess36_pct, 1)}%, ratio en ${fmt(cy.ratio_end, 2)} tras pico ` +
    `${fmt(cy.ratio_max, 2)} en ${cy.ratio_max_date.slice(0, 7)}. Yield de distribución ` +
    `CIBR ${fmt(cy.cibr_dist_yield_pct, 1)}% y HACK ${fmt(cy.hack_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC). Código: strategies/cybersecurity_cibr_hack.py.`;

  /* ================= CXII. Calidad/dividendo internacional ================= */
  const iq = IQ.current;
  $("iq-intro").innerHTML =
    `Calidad contra dividendo creciente, fuera de EE. UU., desde ${iq.start.slice(0, 4)} ` +
    `(sin GFC): IQLT rindió <strong>${fmt(iq.iqlt.multiple, 1)}×, CAGR ` +
    `${fmt(iq.iqlt.cagr_pct, 1)}%</strong> con vol ${fmt(iq.iqlt.vol_pct, 1)}%; VIGI ` +
    `${fmt(iq.vigi.multiple, 1)}×, ${fmt(iq.vigi.cagr_pct, 1)}%, vol ` +
    `${fmt(iq.vigi.vol_pct, 1)}%; VEA (mercado amplio) ${fmt(iq.vea.cagr_pct, 1)}% y SPY ` +
    `${fmt(iq.spy.cagr_pct, 1)}%. Ninguna etiqueta batió a VEA en CAGR; VIGI pagó menos ` +
    `beta (${fmt(iq.beta_vigi_vea, 2)} a VEA contra ${fmt(iq.beta_iqlt_vea, 2)} IQLT) y su ` +
    `distribución creció más (${fmt(iq.vigi_dist_growth_pct, 1)}% anual 2017–2025 contra ` +
    `${fmt(iq.iqlt_dist_growth_pct, 1)}%), con yield ${fmt(iq.vigi_dist_yield_pct, 1)}% ` +
    `contra ${fmt(iq.iqlt_dist_yield_pct, 1)}%. Distinto del VYMI de alto dividendo de ` +
    `la XCII: aquí no se persigue yield.`;
  numbers("iq-numbers", [
    ["IQLT CAGR", fmt(iq.iqlt.cagr_pct, 1) + "%", cls(iq.iqlt.cagr_pct)],
    ["VIGI CAGR", fmt(iq.vigi.cagr_pct, 1) + "%", cls(iq.vigi.cagr_pct)],
    ["Beta VIGI a VEA", fmt(iq.beta_vigi_vea, 2), ""],
    ["Crec. dist. VIGI", fmt(iq.vigi_dist_growth_pct, 1) + "%", ""],
  ]);
  function intlRow(weight) {
    return nearest(IQ.scenario_grid, "weight_iqlt_pct", weight);
  }
  function renderIqScenario() {
    const r = intlRow(Number($("iq-scenario").value));
    $("iq-scenario-out").textContent = fmt(r.weight_iqlt_pct, 0) + "%";
    $("iq-readout").textContent =
      `Mezcla ${fmt(r.weight_iqlt_pct, 0)}% IQLT / ${fmt(100 - r.weight_iqlt_pct, 0)}% VIGI ` +
      `rebalanceada cada mes desde ${iq.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes, impuestos ni retenciones por país. ` +
      `Con corr. ${fmt(iq.corr_iqlt_vigi, 2)} mezclar reparte la etiqueta, no el riesgo ` +
      `internacional: historia sin GFC.`;
    return r.cagr_pct;
  }
  $("iq-scenario").addEventListener("input", renderIqScenario);
  $("iq-controls").addEventListener("submit", e => e.preventDefault());
  renderIqScenario();
  $("iq-note").textContent = `${iq.start.slice(0, 4)} → ${iq.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const iqChart = makeChart($("iq-chart"), $("iq-tip"), $("iq-chart-readout"), () => {
    const series = [];
    if ($("iq-show-iqlt").checked) series.push({ label: "IQLT calidad", color: "#14532d",
      width: 2.2, data: IQ.series.iqlt, fmt: v => fmt(v, 2) + "×" });
    if ($("iq-show-vigi").checked) series.push({ label: "VIGI dividendo creciente", color: "#8c2f1b",
      width: 2.0, data: IQ.series.vigi, fmt: v => fmt(v, 2) + "×" });
    if ($("iq-show-vea").checked) series.push({ label: "VEA mercado amplio", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: IQ.series.vea, fmt: v => fmt(v, 2) + "×" });
    return { dates: IQ.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["iq-show-iqlt", "iq-show-vigi", "iq-show-vea"].forEach(id =>
    $(id).addEventListener("change", () => iqChart.draw()));
  iqChart.draw();
  $("iq-asset-table").querySelector("tbody").innerHTML =
    IQ.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_vea, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${fmt(a.dist_growth_pct, 1)}%</td></tr>`).join("");
  $("iq-era-table").querySelector("tbody").innerHTML =
    IQ.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.iqlt_pct)}">${signed(e.iqlt_pct, 0)}%</td>` +
      `<td class="${cls(e.vigi_pct)}">${signed(e.vigi_pct, 0)}%</td>` +
      `<td class="${cls(e.vea_pct)}">${signed(e.vea_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_iqlt_vea, 2)}</td><td>${fmt(e.beta_vigi_vea, 2)}</td></tr>`).join("");
  $("iq-facts").textContent =
    `VXUS en el mismo bloque: ${fmt(iq.vxus.multiple, 1)}×, CAGR ${fmt(iq.vxus.cagr_pct, 1)}%. ` +
    `Beta rodante IQLT a VEA ${fmt(iq.beta_roll36, 2)} (mediana ` +
    `${fmt(iq.beta_roll36_median, 2)}); exceso IQLT/VIGI a 36 meses ` +
    `${signed(iq.excess36_pct, 1)}%, ratio en ${fmt(iq.ratio_end, 2)} tras pico ` +
    `${fmt(iq.ratio_max, 2)} en ${iq.ratio_max_date.slice(0, 7)}. Captura contra VEA: IQLT ` +
    `${fmt(iq.iqlt_capture_vea.up_capture, 2)}/${fmt(iq.iqlt_capture_vea.down_capture, 2)}, ` +
    `VIGI ${fmt(iq.vigi_capture_vea.up_capture, 2)}/${fmt(iq.vigi_capture_vea.down_capture, 2)}. ` +
    `Yield TTM, no SEC. Código: strategies/intl_quality_dividend.py.`;

  window.FA_WAVE25 = { constructionRow, ecommerceRow, cyberRow, intlRow };
})();
