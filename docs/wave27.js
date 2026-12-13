"use strict";
/* Finance Analytics ola 27 — composición del ingreso personal
   (CXIX, distinto del ahorro LXXIV), patrimonio neto Z.1 y
   efecto riqueza (CXX, distinto de deuda/morosidad LIV),
   robótica ROBO/BOTZ (CXXI, distinto de nube CXVI) y small cap
   calidad/dividendo DGRS/XSHD (CXXII, distinto de small/value
   XLVII y SCHD LXXXII). Datos reales FRED/yfinance; escenarios
   = consulta de tabla o mezcla histórica etiquetada. Validado
   en tests/validate_wave27.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PI = window.PERSONALINCOME_DATA, NW = window.NETWORTH_DATA,
        RB = window.ROBOTICS_DATA, SQ = window.SMALLQUALITY_DATA;
  if (!PI || !NW || !RB || !SQ) {
    $("pin-intro").textContent = "No se pudieron cargar los datos de la ola 27. " +
      "Ejecuta macro/personal_income_composition.py, macro/household_net_worth.py, " +
      "strategies/robotics_robo_botz.py y strategies/smallcap_quality_dividend.py.";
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

  /* tira de edición CXIX–CXXII */
  $("strip-personalincome").textContent =
    `transferencias ${fmt(PI.current.transfer_share_pct, 1)}% del ingreso · real ${signed(PI.current.rdpi_yoy_pct, 1)}% i.a.`;
  $("strip-networth").textContent =
    `patrimonio ${fmt(NW.current.nw_trn, 0)} billones · ${fmt(NW.current.nw_dspi_pct, 0)}% del ingreso`;
  $("strip-robotics").textContent =
    `ROBO ${fmt(RB.current.robo.cagr_pct, 1)}% vs BOTZ ${fmt(RB.current.botz.cagr_pct, 1)}% CAGR`;
  $("strip-smallquality").textContent =
    `DGRS ${fmt(SQ.current.dgrs.cagr_pct, 1)}% vs XSHD ${fmt(SQ.current.xshd.cagr_pct, 1)}% CAGR`;

  /* ================= CXIX. Ingreso personal ================= */
  const pin = PI.current;
  $("pin-intro").innerHTML =
    `De dónde sale el ingreso, al ${pin.asof.slice(0, 7)}: salarios ` +
    `<strong>${fmt(pin.wage_share_pct, 1)}% del ingreso personal, transferencias ` +
    `${fmt(pin.transfer_share_pct, 1)}% (percentil ${fmt(pin.transfer_percentile, 0)}; ` +
    `máximo ${fmt(pin.transfer_max_pct, 1)}% en ${pin.transfer_max_date.slice(0, 7)})</strong>, ` +
    `residuo ${fmt(pin.residual_share_pct, 1)}% y cuña fiscal ${fmt(pin.tax_wedge_pct, 1)}% ` +
    `(disponible ${fmt(pin.dspi_share_pct, 1)}% del personal). Ingreso real ` +
    `${signed(pin.rdpi_yoy_pct, 1)}% interanual, per cápita derivado ` +
    `${fmt(pin.rpc_usd, 0)} USD (${signed(pin.rpc_yoy_pct, 1)}%). La cuota de ` +
    `transferencias sube cuando el salario cae (corr. ${fmt(pin.corr_transfer_wage_share, 2)}): ` +
    `marca el golpe, no lo anuncia; forward con SPY ${fmt(pin.corr_forward_spy, 2)}. ` +
    `Ahorro ya en LXXIV y deuda en LIV; aquí la composición.`;
  numbers("pin-numbers", [
    ["Cuota salarial", fmt(pin.wage_share_pct, 1) + "%", ""],
    ["Cuota transferencias", fmt(pin.transfer_share_pct, 1) + "%", ""],
    ["Cuña fiscal", fmt(pin.tax_wedge_pct, 1) + "%", ""],
    ["Real per cápita i.a.", signed(pin.rpc_yoy_pct, 1) + "%", cls(pin.rpc_yoy_pct)],
  ]);
  function incomeRow(share) {
    return nearest(PI.scenario_grid, "transfer_share_pct", share);
  }
  function renderPinScenario() {
    const r = incomeRow(Number($("pin-scenario").value));
    $("pin-scenario-out").textContent = fmt(r.transfer_share_pct, 1) + "%";
    const spyTxt = r.spy_fwd12_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd12_median_pct, 1)}% mediano`;
    $("pin-readout").textContent =
      `Transferencias al ${fmt(r.transfer_share_pct, 1)}% del ingreso personal = régimen ` +
      `«${r.bucket}» (${fmt(r.months, 0)} meses, rezago 1 mes por publicación): el ingreso ` +
      `real rindió mediana ${signed(r.rdpi_fwd12_median_pct, 1)}% a 12 meses, ${spyTxt} y ` +
      `hubo recesión en 12 meses el ${fmt(r.recession_share_pct, 0)}% de las veces ` +
      `(solapado; SPY solo submuestra desde 1993). Cuota alta = estabilizador ya ` +
      `actuado tras el golpe; cuota baja, ciclo maduro: consulta histórica.`;
    return r.rdpi_fwd12_median_pct;
  }
  $("pin-scenario").addEventListener("input", renderPinScenario);
  $("pin-controls").addEventListener("submit", e => e.preventDefault());
  renderPinScenario();
  $("pin-note").textContent = `1959 → ${pin.asof.slice(0, 7)} · mensual, % del ingreso personal`;
  const pinChart = makeChart($("pin-chart"), $("pin-tip"), $("pin-chart-readout"), () => {
    const series = [];
    if ($("pin-show-wage").checked) series.push({ label: "Salarios", color: "#14532d",
      width: 2.2, data: PI.series.wage, fmt: v => fmt(v, 1) + "%" });
    if ($("pin-show-transfer").checked) series.push({ label: "Transferencias", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PI.series.transfer, fmt: v => fmt(v, 1) + "%" });
    if ($("pin-show-tax").checked) series.push({ label: "Impuestos (cuña)", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PI.series.tax, fmt: v => fmt(v, 1) + "%" });
    return { dates: PI.series.dates, series,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["pin-show-wage", "pin-show-transfer", "pin-show-tax"].forEach(id =>
    $(id).addEventListener("change", () => pinChart.draw()));
  pinChart.draw();
  $("pin-bucket-table").querySelector("tbody").innerHTML =
    PI.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.rdpi_fwd12_median_pct)}">${signed(b.rdpi_fwd12_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd12_median_pct === null ? "—" : signed(b.spy_fwd12_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("pin-era-table").querySelector("tbody").innerHTML =
    PI.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td>${fmt(e.transfer_median_pct, 1)}%</td>` +
      `<td>${fmt(e.transfer_end_pct, 1)}%</td>` +
      `<td>${fmt(e.wage_median_pct, 1)}%</td>` +
      `<td>${fmt(e.tax_median_pct, 1)}%</td>` +
      `<td class="${cls(e.rpc_yoy_median_pct)}">${signed(e.rpc_yoy_median_pct, 1)}%</td></tr>`).join("");
  $("pin-facts").textContent =
    `Compensación total ${fmt(pin.comp_share_pct, 1)}% del ingreso; salarios ` +
    `${signed(pin.wage_yoy_pct, 1)}% interanual contra transferencias ` +
    `${signed(pin.transfer_yoy_pct, 1)}% y PCEPI ${signed(pin.pcepi_yoy_pct, 1)}%. ` +
    `Cuña fiscal máxima ${fmt(pin.tax_max_pct, 1)}% en ${pin.tax_max_date.slice(0, 7)}; ` +
    `real per cápita máximo derivado ${fmt(pin.rpc_max_usd, 0)} USD en ` +
    `${pin.rpc_max_date.slice(0, 7)} (estímulo COVID). Residuo = 100 − compensación − ` +
    `transferencias (etiquetado, no serie); A067RP1M027SBEA no existe con ese id en ` +
    `FRED. Código: macro/personal_income_composition.py.`;

  /* ================= CXX. Patrimonio neto Z.1 ================= */
  const nw = NW.current;
  $("nw-intro").innerHTML =
    `El stock, al ${nw.asof.slice(0, 7)}: patrimonio neto de hogares y sin ánimo de ` +
    `lucro <strong>${fmt(nw.nw_trn, 1)} billones USD (${signed(nw.nw_qoq_pct, 1)}% en el ` +
    `trimestre, ${signed(nw.nw_yoy_pct, 1)}% interanual; pico ${fmt(nw.nw_peak_trn, 1)} en ` +
    `${nw.nw_peak_date.slice(0, 7)}), ${fmt(nw.nw_dspi_pct, 0)}% del ingreso disponible ` +
    `(percentil ${fmt(nw.nw_dspi_percentile, 0)}, mediana histórica ` +
    `${fmt(nw.nw_dspi_median_pct, 0)}%) y ${fmt(nw.nw_gdp_pct, 0)}% del PIB</strong>. ` +
    `Activos financieros ${fmt(nw.fin_share_pct, 0)}% del total, equity inmobiliario ` +
    `${fmt(nw.equity_pct_re, 0)}% del inmobiliario. Riqueza y consumo coinciden ` +
    `(corr. ${fmt(nw.corr_wealth_pce_yoy, 2)} interanual) pero forward el efecto se ` +
    `desvanece: PCE real ${fmt(nw.corr_forward_pce, 2)}, SPY ${fmt(nw.corr_forward_spy, 2)}. ` +
    `Deuda y morosidad ya en LIV; aquí el stock.`;
  numbers("nw-numbers", [
    ["Patrimonio neto", fmt(nw.nw_trn, 1) + " billones", ""],
    ["Patrimonio/ingreso", fmt(nw.nw_dspi_pct, 0) + "%", ""],
    ["Cambio interanual", signed(nw.nw_yoy_pct, 1) + "%", cls(nw.nw_yoy_pct)],
    ["Corr. forward PCE", fmt(nw.corr_forward_pce, 2), ""],
  ]);
  function wealthRow(yoy) {
    return nearest(NW.scenario_grid, "wealth_yoy_pct", yoy);
  }
  function renderNwScenario() {
    const r = wealthRow(Number($("nw-scenario").value));
    $("nw-scenario-out").textContent = signed(r.wealth_yoy_pct, 1) + "%";
    $("nw-readout").textContent =
      `Patrimonio al ${signed(r.wealth_yoy_pct, 1)}% interanual = régimen «${r.bucket}» ` +
      `(${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por publicación Z.1): el PCE ` +
      `real rindió mediana ${signed(r.pce_fwd4_median_pct, 1)}% a 4 trimestres, SPY ` +
      `${signed(r.spy_fwd4_median_pct, 1)}% mediano y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; PCE submuestra desde ` +
      `2007, SPY desde 1993). Destruir riqueza marca el golpe ya dado; euforia, ` +
      `valoración madura: consulta histórica, no efecto riqueza causal.`;
    return r.pce_fwd4_median_pct;
  }
  $("nw-scenario").addEventListener("input", renderNwScenario);
  $("nw-controls").addEventListener("submit", e => e.preventDefault());
  renderNwScenario();
  $("nw-note").textContent = `1945 → ${nw.asof.slice(0, 7)} · trimestral, % del flujo SAAR`;
  const nwChart = makeChart($("nw-chart"), $("nw-tip"), $("nw-chart-readout"), () => {
    const series = [];
    if ($("nw-show-dspi").checked) series.push({ label: "Patrimonio / ingreso disponible", color: "#14532d",
      width: 2.2, data: NW.series.nw_dspi, fmt: v => fmt(v, 0) + "%" });
    if ($("nw-show-gdp").checked) series.push({ label: "Patrimonio / PIB", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: NW.series.nw_gdp, fmt: v => fmt(v, 0) + "%" });
    return { dates: NW.series.dates, series,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["nw-show-dspi", "nw-show-gdp"].forEach(id =>
    $(id).addEventListener("change", () => nwChart.draw()));
  nwChart.draw();
  $("nw-bucket-table").querySelector("tbody").innerHTML =
    NW.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.pce_fwd4_median_pct)}">${signed(b.pce_fwd4_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd4_median_pct)}">${signed(b.spy_fwd4_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("nw-era-table").querySelector("tbody").innerHTML =
    NW.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.nw_dspi_median_pct, 0)}%</td>` +
      `<td>${fmt(e.nw_dspi_end_pct, 0)}%</td>` +
      `<td class="${cls(e.nw_yoy_median_pct)}">${signed(e.nw_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.fin_share_median_pct, 0)}%</td></tr>`).join("");
  $("nw-facts").textContent =
    `Activos ${fmt(nw.assets_trn, 1)} billones, pasivos derivados ${fmt(nw.liab_trn, 1)} ` +
    `(${fmt(nw.liab_assets_pct, 0)}% de activos); financieros ${fmt(nw.fin_trn, 1)} billones ` +
    `y equity inmobiliario ${fmt(nw.equity_re_trn, 1)} (${fmt(nw.equity_share_nw_pct, 0)}% ` +
    `del patrimonio; equity inmobiliario entre ${fmt(nw.equity_pct_min, 0)}% en ` +
    `${nw.equity_pct_min_date.slice(0, 7)} y ${fmt(nw.equity_pct_max, 0)}%). Stock NSA ` +
    `sobre flujos SAAR; hogares + sin ánimo de lucro, no la mediana familiar. ` +
    `Código: macro/household_net_worth.py.`;

  /* ================= CXXI. Robótica ROBO/BOTZ ================= */
  const rb = RB.current;
  $("rb-intro").innerHTML =
    `Robótica o Nasdaq con beta, desde ${rb.start.slice(0, 4)}: ROBO rindió ` +
    `<strong>${fmt(rb.robo.multiple, 1)}×, CAGR ${fmt(rb.robo.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(rb.robo.vol_pct, 0)}%; BOTZ ${fmt(rb.botz.multiple, 1)}×, ` +
    `${fmt(rb.botz.cagr_pct, 1)}%; IGV (software) ${fmt(rb.igv.cagr_pct, 1)}%, QQQ ` +
    `${fmt(rb.qqq.multiple, 1)}×, ${fmt(rb.qqq.cagr_pct, 1)}% y SPY ` +
    `${fmt(rb.spy.cagr_pct, 1)}%. Corr. ROBO-BOTZ ${fmt(rb.corr_robo_botz, 2)}, con QQQ ` +
    `${fmt(rb.corr_robo_qqq, 2)} y con IGV ${fmt(rb.corr_robo_igv, 2)}: mismo riesgo ` +
    `temático, betas a SPY ${fmt(rb.beta_robo_spy, 2)}/${fmt(rb.beta_botz_spy, 2)} y ` +
    `captura bajista ROBO ${fmt(rb.robo_capture.down_capture, 2)}. Nube ya en CXVI y ` +
    `ciberseguridad en CXI.`;
  numbers("rb-numbers", [
    ["ROBO CAGR", fmt(rb.robo.cagr_pct, 1) + "%", cls(rb.robo.cagr_pct)],
    ["BOTZ CAGR", fmt(rb.botz.cagr_pct, 1) + "%", cls(rb.botz.cagr_pct)],
    ["Corr. ROBO-BOTZ", fmt(rb.corr_robo_botz, 2), ""],
    ["Captura bajista ROBO", fmt(rb.robo_capture.down_capture, 2), ""],
  ]);
  function roboticsRow(weight) {
    return nearest(RB.scenario_grid, "weight_robo_pct", weight);
  }
  function renderRbScenario() {
    const r = roboticsRow(Number($("rb-scenario").value));
    $("rb-scenario-out").textContent = fmt(r.weight_robo_pct, 0) + "%";
    $("rb-readout").textContent =
      `Mezcla ${fmt(r.weight_robo_pct, 0)}% ROBO / ${fmt(100 - r.weight_robo_pct, 0)}% BOTZ ` +
      `rebalanceada cada mes desde ${rb.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(rb.corr_robo_botz, 2)} mezclar reparte el envoltorio, no el riesgo: ` +
      `historia desde 2016, sin GFC ni dot-com, no prima prometida.`;
    return r.cagr_pct;
  }
  $("rb-scenario").addEventListener("input", renderRbScenario);
  $("rb-controls").addEventListener("submit", e => e.preventDefault());
  renderRbScenario();
  $("rb-note").textContent = `${rb.start.slice(0, 4)} → ${rb.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const rbChart = makeChart($("rb-chart"), $("rb-tip"), $("rb-chart-readout"), () => {
    const series = [];
    if ($("rb-show-robo").checked) series.push({ label: "ROBO", color: "#14532d",
      width: 2.2, data: RB.series.robo, fmt: v => fmt(v, 2) + "×" });
    if ($("rb-show-botz").checked) series.push({ label: "BOTZ", color: "#8c2f1b",
      width: 2.0, data: RB.series.botz, fmt: v => fmt(v, 2) + "×" });
    if ($("rb-show-qqq").checked) series.push({ label: "QQQ contraste", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: RB.series.qqq, fmt: v => fmt(v, 2) + "×" });
    return { dates: RB.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["rb-show-robo", "rb-show-botz", "rb-show-qqq"].forEach(id =>
    $(id).addEventListener("change", () => rbChart.draw()));
  rbChart.draw();
  $("rb-asset-table").querySelector("tbody").innerHTML =
    RB.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td></tr>`).join("");
  $("rb-era-table").querySelector("tbody").innerHTML =
    RB.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.robo_pct)}">${signed(e.robo_pct, 0)}%</td>` +
      `<td class="${cls(e.botz_pct)}">${signed(e.botz_pct, 0)}%</td>` +
      `<td class="${cls(e.qqq_pct)}">${signed(e.qqq_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_robo_spy, 2)}</td><td>${fmt(e.beta_botz_spy, 2)}</td></tr>`).join("");
  $("rb-facts").textContent =
    `ROBO en su propio bloque desde ${rb.robo_own_start.slice(0, 7)}: ` +
    `${fmt(rb.robo_own.multiple, 1)}×, CAGR ${fmt(rb.robo_own.cagr_pct, 1)}%, vol ` +
    `${fmt(rb.robo_own.vol_pct, 0)}% (no comparable con el bloque común); ROBT desde ` +
    `${rb.robt_start.slice(0, 7)}: ${fmt(rb.robt.cagr_pct, 1)}% CAGR. IRBO no existe en ` +
    `Yahoo (404). Beta rodante ROBO ${fmt(rb.beta_roll36, 2)} (mediana ` +
    `${fmt(rb.beta_roll36_median, 2)}); exceso ROBO/BOTZ a 36 meses ` +
    `${signed(rb.excess36_pct, 1)}%, ratio en ${fmt(rb.ratio_end, 2)} tras pico ` +
    `${fmt(rb.ratio_max, 2)} en ${rb.ratio_max_date.slice(0, 7)}. Yield de distribución ` +
    `ROBO ${fmt(rb.robo_dist_yield_pct, 1)}% y BOTZ ${fmt(rb.botz_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC). Código: strategies/robotics_robo_botz.py.`;

  /* ================= CXXII. Small cap calidad/dividendo ================= */
  const sq = SQ.current;
  $("sq-intro").innerHTML =
    `Calidad contra alto dividendo, dentro del small cap, desde ${sq.start.slice(0, 4)} ` +
    `(sin GFC): DGRS rindió <strong>${fmt(sq.dgrs.multiple, 1)}×, CAGR ` +
    `${fmt(sq.dgrs.cagr_pct, 1)}%</strong> con vol ${fmt(sq.dgrs.vol_pct, 1)}%; XSHD ` +
    `${fmt(sq.xshd.multiple, 1)}×, ${fmt(sq.xshd.cagr_pct, 1)}%, vol ` +
    `${fmt(sq.xshd.vol_pct, 1)}%; IWM (small amplio) ${fmt(sq.iwm.cagr_pct, 1)}% y SPY ` +
    `${fmt(sq.spy.cagr_pct, 1)}%. Betas a IWM ${fmt(sq.beta_dgrs_iwm, 2)}/` +
    `${fmt(sq.beta_xshd_iwm, 2)}, corr. DGRS-XSHD ${fmt(sq.corr_dgrs_xshd, 2)}, yield ` +
    `DGRS ${fmt(sq.dgrs_dist_yield_pct, 1)}% contra XSHD ${fmt(sq.xshd_dist_yield_pct, 1)}% ` +
    `y crecimiento de distribución 2018–2025 ${fmt(sq.dgrs_dist_growth_pct, 1)}% contra ` +
    `${fmt(sq.xshd_dist_growth_pct, 1)}%. Small/value ya en XLVII y SCHD large en ` +
    `LXXXII: aquí el yield alto se pagó en precio.`;
  numbers("sq-numbers", [
    ["DGRS CAGR", fmt(sq.dgrs.cagr_pct, 1) + "%", cls(sq.dgrs.cagr_pct)],
    ["XSHD CAGR", fmt(sq.xshd.cagr_pct, 1) + "%", cls(sq.xshd.cagr_pct)],
    ["Beta XSHD a IWM", fmt(sq.beta_xshd_iwm, 2), ""],
    ["Yield dist. XSHD", fmt(sq.xshd_dist_yield_pct, 1) + "%", ""],
  ]);
  function smallRow(weight) {
    return nearest(SQ.scenario_grid, "weight_dgrs_pct", weight);
  }
  function renderSqScenario() {
    const r = smallRow(Number($("sq-scenario").value));
    $("sq-scenario-out").textContent = fmt(r.weight_dgrs_pct, 0) + "%";
    $("sq-readout").textContent =
      `Mezcla ${fmt(r.weight_dgrs_pct, 0)}% DGRS / ${fmt(100 - r.weight_dgrs_pct, 0)}% XSHD ` +
      `rebalanceada cada mes desde ${sq.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(sq.corr_dgrs_xshd, 2)} mezclar reparte la etiqueta, no el riesgo small: ` +
      `historia sin GFC.`;
    return r.cagr_pct;
  }
  $("sq-scenario").addEventListener("input", renderSqScenario);
  $("sq-controls").addEventListener("submit", e => e.preventDefault());
  renderSqScenario();
  $("sq-note").textContent = `${sq.start.slice(0, 4)} → ${sq.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const sqChart = makeChart($("sq-chart"), $("sq-tip"), $("sq-chart-readout"), () => {
    const series = [];
    if ($("sq-show-dgrs").checked) series.push({ label: "DGRS calidad/dividendo creciente", color: "#14532d",
      width: 2.2, data: SQ.series.dgrs, fmt: v => fmt(v, 2) + "×" });
    if ($("sq-show-xshd").checked) series.push({ label: "XSHD alto dividendo/baja vol", color: "#8c2f1b",
      width: 2.0, data: SQ.series.xshd, fmt: v => fmt(v, 2) + "×" });
    if ($("sq-show-iwm").checked) series.push({ label: "IWM small amplio", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: SQ.series.iwm, fmt: v => fmt(v, 2) + "×" });
    return { dates: SQ.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["sq-show-dgrs", "sq-show-xshd", "sq-show-iwm"].forEach(id =>
    $(id).addEventListener("change", () => sqChart.draw()));
  sqChart.draw();
  $("sq-asset-table").querySelector("tbody").innerHTML =
    SQ.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_iwm, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${fmt(a.dist_growth_pct, 1)}%</td></tr>`).join("");
  $("sq-era-table").querySelector("tbody").innerHTML =
    SQ.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.dgrs_pct)}">${signed(e.dgrs_pct, 0)}%</td>` +
      `<td class="${cls(e.xshd_pct)}">${signed(e.xshd_pct, 0)}%</td>` +
      `<td class="${cls(e.iwm_pct)}">${signed(e.iwm_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_dgrs_iwm, 2)}</td><td>${fmt(e.beta_xshd_iwm, 2)}</td></tr>`).join("");
  $("sq-facts").textContent =
    `Beta rodante DGRS a IWM ${fmt(sq.beta_roll36, 2)} (mediana ` +
    `${fmt(sq.beta_roll36_median, 2)}); exceso DGRS/XSHD a 36 meses ` +
    `${signed(sq.excess36_pct, 1)}%, ratio en ${fmt(sq.ratio_end, 2)} (máximo del bloque). ` +
    `Captura contra IWM: DGRS ${fmt(sq.dgrs_capture_iwm.up_capture, 2)}/` +
    `${fmt(sq.dgrs_capture_iwm.down_capture, 2)}, XSHD ` +
    `${fmt(sq.xshd_capture_iwm.up_capture, 2)}/${fmt(sq.xshd_capture_iwm.down_capture, 2)}: ` +
    `baja vol en la etiqueta, captura bajista plena en los datos. Yield TTM, no SEC. ` +
    `Código: strategies/smallcap_quality_dividend.py.`;

  window.FA_WAVE27 = { incomeRow, wealthRow, roboticsRow, smallRow };
})();
