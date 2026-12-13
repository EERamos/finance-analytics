"use strict";
/* Finance Analytics ola 35 — detalle de servicios PCE salud/
   vivienda/finanzas (CLV, composición en CLI, códigos
   mensuales inexistentes), inversión residencial contra no
   residencial nominal/PIB (CLVI, PNFI en CXXV, PRFI en CIX),
   fintech FINX contra IPAY (CLVII, blockchain en CLIII) y
   mid cap IJH contra VO (CLVIII, IJH contraste en CXXVII,
   VO nuevo). Datos reales FRED/yfinance; escenarios =
   consulta de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave35.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PS = window.PCESERV_DATA, RN = window.RESIDNONRES_DATA,
        FT = window.FINTECH_DATA, MD = window.MIDCAP_DATA;
  if (!PS || !RN || !FT || !MD) {
    $("psd-intro").textContent = "No se pudieron cargar los datos de la ola 35. " +
      "Ejecuta macro/pce_services_detail.py, " +
      "macro/residential_nonresidential_investment.py, " +
      "strategies/fintech_finx_ipay.py y " +
      "strategies/midcap_ijh_vo.py.";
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

  /* tira de edición CLV–CLVIII */
  $("strip-pceserv").textContent =
    `salud+vivienda ${fmt(PS.current.hh_pce_pct, 1)}% del PCE · ${fmt(PS.current.hh_serv_pct, 0)}% de servicios`;
  $("strip-residnonres").textContent =
    `residencial ${fmt(RN.current.resid_gdp_pct, 1)}% PIB · no residencial ${fmt(RN.current.nonres_gdp_pct, 1)}%`;
  $("strip-fintech").textContent =
    `FINX ${fmt(FT.current.finx.cagr_pct, 1)}% vs IPAY ${fmt(FT.current.ipay.cagr_pct, 1)}% CAGR`;
  $("strip-midcap").textContent =
    `IJH ${fmt(MD.current.ijh.cagr_pct, 1)}% vs VO ${fmt(MD.current.vo.cagr_pct, 1)}% CAGR`;

  /* ============ CLV. Detalle de servicios PCE ============ */
  const ps = PS.current;
  $("psd-intro").innerHTML =
    `Dentro de servicios, al ${ps.asof.slice(0, 7)}: salud ` +
    `<strong>${fmt(ps.health_pce_pct, 1)}% del PCE (percentil ` +
    `${fmt(ps.health_percentile, 0)} desde 1959)</strong> y vivienda y suministros ` +
    `${fmt(ps.housing_pce_pct, 1)}% (percentil ${fmt(ps.housing_percentile, 0)}); ` +
    `juntas ${fmt(ps.hh_pce_pct, 1)}% del PCE y ${fmt(ps.hh_serv_pct, 1)}% de ` +
    `servicios. Finanzas y seguros ${fmt(ps.fin_pce_pct, 1)}% del PCE. Cuotas ` +
    `nominales trimestrales, precio incluido: composición ya en CLI y los códigos ` +
    `mensuales de detalle no existen en FRED. Crecimiento nominal i.a. salud ` +
    `${signed(ps.health_yoy_pct, 1)}%, vivienda ${signed(ps.housing_yoy_pct, 1)}%. ` +
    `Forward SPY ${fmt(ps.corr_forward_spy, 2)}: estructura, no señal.`;
  numbers("psd-numbers", [
    ["Salud", fmt(ps.health_pce_pct, 1) + "% PCE", ""],
    ["Vivienda", fmt(ps.housing_pce_pct, 1) + "% PCE", ""],
    ["Salud+vivienda", fmt(ps.hh_serv_pct, 1) + "% servicios", ""],
    ["Finanzas", fmt(ps.fin_pce_pct, 1) + "% PCE", ""],
  ]);
  function pceServRow(v) { return nearest(PS.scenario_grid, "hh_share_pct", v); }
  function renderPsScenario() {
    const r = pceServRow(Number($("psd-scenario").value));
    $("psd-scenario-out").textContent = fmt(r.hh_share_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("psd-readout").textContent =
      `Salud+vivienda al ${fmt(r.hh_share_pct, 1)}% del PCE = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): ${spyTxt} a 4 trimestres y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). La cuota sube con la renta y el precio relativo ` +
      `de salud: consulta histórica.`;
    return r.recession_share_pct;
  }
  $("psd-scenario").addEventListener("input", renderPsScenario);
  $("psd-controls").addEventListener("submit", e => e.preventDefault());
  renderPsScenario();
  $("psd-note").textContent = `1959 → ${ps.asof.slice(0, 7)} · trimestral, % del PCE nominal`;
  const psChart = makeChart($("psd-chart"), $("psd-tip"), $("psd-chart-readout"), () => {
    const series = [];
    if ($("psd-show-hh").checked) series.push({ label: "Salud+vivienda", color: "#14532d",
      width: 2.2, data: PS.series.hh, fmt: v => fmt(v, 1) + "%" });
    if ($("psd-show-health").checked) series.push({ label: "Salud", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PS.series.health, fmt: v => fmt(v, 1) + "%" });
    if ($("psd-show-housing").checked) series.push({ label: "Vivienda", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PS.series.housing, fmt: v => fmt(v, 1) + "%" });
    if ($("psd-show-fin").checked) series.push({ label: "Finanzas", color: "#31556e",
      width: 1.6, dash: [8, 3], data: PS.series.fin, fmt: v => fmt(v, 1) + "%" });
    return { dates: PS.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["psd-show-hh", "psd-show-health", "psd-show-housing", "psd-show-fin"].forEach(id =>
    $(id).addEventListener("change", () => psChart.draw()));
  psChart.draw();
  $("psd-bucket-table").querySelector("tbody").innerHTML =
    PS.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("psd-era-table").querySelector("tbody").innerHTML =
    PS.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.health_median_pct, 1)}%</td>` +
      `<td>${fmt(e.housing_median_pct, 1)}%</td>` +
      `<td>${fmt(e.fin_median_pct, 1)}%</td>` +
      `<td>${fmt(e.hh_median_pct, 1)}%</td>` +
      `<td>${fmt(e.hh_serv_median_pct, 1)}%</td></tr>`).join("");
  $("psd-facts").textContent =
    `Salud ${fmt(ps.health_bn, 0)} miles M SAAR, vivienda ${fmt(ps.housing_bn, 0)}, ` +
    `finanzas ${fmt(ps.fin_bn, 0)}; resto de servicios (residuo calculado) ` +
    `${fmt(ps.other_serv_share_pct, 1)}% de servicios. I.a. finanzas ` +
    `${signed(ps.fin_yoy_pct, 1)}% contra PCE ${signed(ps.pce_yoy_pct, 1)}%. Salud ` +
    `máximo ${fmt(ps.health_max_pct, 1)}% en ${ps.health_max_date.slice(0, 7)}; ` +
    `vivienda máximo ${fmt(ps.housing_max_pct, 1)}% en ` +
    `${ps.housing_max_date.slice(0, 7)} (pandemia, denominador hundido); ` +
    `salud+vivienda máximo ${fmt(ps.hh_max_pct, 1)}% en ${ps.hh_max_date.slice(0, 7)}. ` +
    `Denominadores PCE/PCES mensuales promediados al trimestre; corr. ` +
    `salud-vivienda ${fmt(ps.corr_health_housing, 2)}. Buckets <30% sin SPY ` +
    `(antes de 1993), no comparables. Código: macro/pce_services_detail.py.`;

  /* ============ CLVI. Residencial contra no residencial ============ */
  const rn = RN.current;
  $("rni-intro").innerHTML =
    `Inversión fija nominal, al ${rn.asof.slice(0, 7)}: residencial ` +
    `<strong>${fmt(rn.resid_gdp_pct, 2)}% del PIB (percentil ` +
    `${fmt(rn.resid_percentile, 0)} desde 1947)</strong> contra no residencial ` +
    `${fmt(rn.nonres_gdp_pct, 1)}% (percentil ${fmt(rn.nonres_percentile, 0)}); ` +
    `fija total ${fmt(rn.fixed_gdp_pct, 1)}% y la vivienda es solo ` +
    `${fmt(rn.resid_fixed_pct, 0)}% de la fija (${fmt(rn.ratio_nonres_resid, 1)}× ` +
    `menos que la empresarial). PNFI/PIB ya en CXXV y PRFI en CIX: aquí ambas ` +
    `nominales contra GDP. I.a. residencial ${signed(rn.resid_yoy_pct, 1)}%, no ` +
    `residencial ${signed(rn.nonres_yoy_pct, 1)}%. Forward SPY ` +
    `${fmt(rn.corr_forward_spy, 2)}: nivel, no temporizador.`;
  numbers("rni-numbers", [
    ["Residencial", fmt(rn.resid_gdp_pct, 2) + "% PIB", ""],
    ["No residencial", fmt(rn.nonres_gdp_pct, 1) + "% PIB", ""],
    ["Fija total", fmt(rn.fixed_gdp_pct, 1) + "% PIB", ""],
    ["Residencial/fija", fmt(rn.resid_fixed_pct, 0) + "%", ""],
  ]);
  function residRow(v) { return nearest(RN.scenario_grid, "resid_share_pct", v); }
  function renderRnScenario() {
    const r = residRow(Number($("rni-scenario").value));
    $("rni-scenario-out").textContent = fmt(r.resid_share_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("rni-readout").textContent =
      `Residencial al ${fmt(r.resid_share_pct, 1)}% del PIB = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Cuota alta fue burbuja y cuota baja suelo: ` +
      `consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("rni-scenario").addEventListener("input", renderRnScenario);
  $("rni-controls").addEventListener("submit", e => e.preventDefault());
  renderRnScenario();
  $("rni-note").textContent = `1947 → ${rn.asof.slice(0, 7)} · trimestral, % del PIB nominal`;
  const rnChart = makeChart($("rni-chart"), $("rni-tip"), $("rni-chart-readout"), () => {
    const series = [];
    if ($("rni-show-nonres").checked) series.push({ label: "No residencial", color: "#14532d",
      width: 2.2, data: RN.series.nonres, fmt: v => fmt(v, 1) + "%" });
    if ($("rni-show-fixed").checked) series.push({ label: "Fija total", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: RN.series.fixed, fmt: v => fmt(v, 1) + "%" });
    if ($("rni-show-resid").checked) series.push({ label: "Residencial", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: RN.series.resid, fmt: v => fmt(v, 1) + "%" });
    return { dates: RN.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["rni-show-nonres", "rni-show-fixed", "rni-show-resid"].forEach(id =>
    $(id).addEventListener("change", () => rnChart.draw()));
  rnChart.draw();
  $("rni-bucket-table").querySelector("tbody").innerHTML =
    RN.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("rni-era-table").querySelector("tbody").innerHTML =
    RN.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.resid_median_pct, 1)}%</td>` +
      `<td>${fmt(e.nonres_median_pct, 1)}%</td>` +
      `<td>${fmt(e.fixed_median_pct, 1)}%</td>` +
      `<td>${fmt(e.resid_fixed_median_pct, 1)}%</td></tr>`).join("");
  $("rni-facts").textContent =
    `Residencial ${fmt(rn.resid_bn, 0)} miles M SAAR, no residencial ` +
    `${fmt(rn.nonres_bn, 0)}, PIB ${fmt(rn.gdp_bn, 0)}; i.a. PIB nominal ` +
    `${signed(rn.gdp_yoy_pct, 1)}%. Residencial máximo ${fmt(rn.resid_max_pct, 1)}% ` +
    `del PIB en ${rn.resid_max_date.slice(0, 7)} y mínimo ${fmt(rn.resid_min_pct, 1)}% ` +
    `en ${rn.resid_min_date.slice(0, 7)} (suelo post-GFC); no residencial máximo ` +
    `${fmt(rn.nonres_max_pct, 1)}% en ${rn.nonres_max_date.slice(0, 7)}. Fija = ` +
    `residencial + no residencial (identidad declarada); corr. cuotas ` +
    `${fmt(rn.corr_resid_nonres, 2)}, forward PIB ${fmt(rn.corr_forward_gdp, 2)}. ` +
    `Código: macro/residential_nonresidential_investment.py.`;

  /* ============ CLVII. Fintech FINX vs IPAY ============ */
  const ft = FT.current;
  $("ftx-intro").innerHTML =
    `Fintech cotizado, desde ${ft.start.slice(0, 4)}: FINX rindió ` +
    `<strong>${fmt(ft.finx.multiple, 2)}×, CAGR ${fmt(ft.finx.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(ft.finx.vol_pct, 0)}% y DD mensual ${fmt(ft.finx.max_dd_monthly_pct, 0)}%; ` +
    `IPAY ${fmt(ft.ipay.multiple, 2)}×, ${fmt(ft.ipay.cagr_pct, 1)}% con vol ` +
    `${fmt(ft.ipay.vol_pct, 0)}%; SPY (contraste) ${fmt(ft.spy.cagr_pct, 1)}% y XLF ` +
    `(financiero tradicional) ${fmt(ft.xlf.cagr_pct, 1)}%. Corr. FINX-IPAY ` +
    `${fmt(ft.corr_finx_ipay, 2)}, betas a SPY ${fmt(ft.beta_finx_spy, 2)}/` +
    `${fmt(ft.beta_ipay_spy, 2)}: beta de crecimiento en envoltorio financiero. ` +
    `Comisiones declaradas FINX 0,68% e IPAY 0,75% (IPAY propio desde ` +
    `${ft.ipay_own_start.slice(0, 7)}). Blockchain ya en CLIII.`;
  numbers("ftx-numbers", [
    ["FINX CAGR", fmt(ft.finx.cagr_pct, 1) + "%", cls(ft.finx.cagr_pct)],
    ["IPAY CAGR", fmt(ft.ipay.cagr_pct, 1) + "%", cls(ft.ipay.cagr_pct)],
    ["Corr. FINX-IPAY", fmt(ft.corr_finx_ipay, 2), ""],
    ["DD mensual FINX", fmt(ft.finx.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function fintechRow(w) { return nearest(FT.scenario_grid, "weight_finx_pct", w); }
  function renderFtScenario() {
    const r = fintechRow(Number($("ftx-scenario").value));
    $("ftx-scenario-out").textContent = fmt(r.weight_finx_pct, 0) + "%";
    $("ftx-readout").textContent =
      `Mezcla ${fmt(r.weight_finx_pct, 0)}% FINX / ${fmt(100 - r.weight_finx_pct, 0)}% ` +
      `IPAY rebalanceada cada mes desde ${ft.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(ft.corr_finx_ipay, 2)} mezclar reparte el envoltorio, no el riesgo: ` +
      `historia desde 2016, sin GFC.`;
    return r.cagr_pct;
  }
  $("ftx-scenario").addEventListener("input", renderFtScenario);
  $("ftx-controls").addEventListener("submit", e => e.preventDefault());
  renderFtScenario();
  $("ftx-note").textContent = `${ft.start.slice(0, 4)} → ${ft.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const ftChart = makeChart($("ftx-chart"), $("ftx-tip"), $("ftx-chart-readout"), () => {
    const series = [];
    if ($("ftx-show-finx").checked) series.push({ label: "FINX fintech", color: "#14532d",
      width: 2.2, data: FT.series.finx, fmt: v => fmt(v, 2) + "×" });
    if ($("ftx-show-ipay").checked) series.push({ label: "IPAY pagos", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: FT.series.ipay, fmt: v => fmt(v, 2) + "×" });
    if ($("ftx-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: FT.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: FT.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["ftx-show-finx", "ftx-show-ipay", "ftx-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => ftChart.draw()));
  ftChart.draw();
  $("ftx-asset-table").querySelector("tbody").innerHTML =
    FT.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("ftx-era-table").querySelector("tbody").innerHTML =
    FT.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.finx_pct)}">${signed(e.finx_pct, 0)}%</td>` +
      `<td class="${cls(e.ipay_pct)}">${signed(e.ipay_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_finx_spy, 2)}</td><td>${fmt(e.beta_ipay_spy, 2)}</td></tr>`).join("");
  $("ftx-facts").textContent =
    `IPAY en su propio bloque desde ${ft.ipay_own_start.slice(0, 7)}: ` +
    `${fmt(ft.ipay_own.multiple, 2)}×, CAGR ${fmt(ft.ipay_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(ft.ipay_own.max_dd_monthly_pct, 0)}% (no comparable); XLF propio ` +
    `desde ${ft.xlf_own_start.slice(0, 7)}: CAGR ${fmt(ft.xlf_own.cagr_pct, 1)}% con ` +
    `GFC. Beta rodante FINX a SPY ${fmt(ft.beta_roll36, 2)} (mediana ` +
    `${fmt(ft.beta_roll36_median, 2)}); exceso FINX/IPAY a 36 meses ` +
    `${signed(ft.excess36_pct, 1)}%. Yield de distribución FINX ` +
    `${fmt(ft.finx_dist_yield_pct, 1)}% e IPAY ${fmt(ft.ipay_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC; irregular, crecimiento FINX ${fmt(ft.finx_dist_growth_pct, 0)}% ` +
    `desde base mínima e IPAY no calculable). ` +
    `Código: strategies/fintech_finx_ipay.py.`;

  /* ============ CLVIII. Mid cap IJH vs VO ============ */
  const md = MD.current;
  $("mdc-intro").innerHTML =
    `Mid cap puro, desde ${md.start.slice(0, 4)}: IJH (S&amp;P MidCap) ` +
    `rindió <strong>${fmt(md.ijh.multiple, 1)}×, CAGR ${fmt(md.ijh.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(md.ijh.vol_pct, 1)}%; VO (Morningstar) ${fmt(md.vo.multiple, 1)}×, ` +
    `${fmt(md.vo.cagr_pct, 1)}%; SPY (contraste large) ${fmt(md.spy.cagr_pct, 1)}% y ` +
    `MDY (S&amp;P MidCap 400) ${fmt(md.mdy.cagr_pct, 1)}%. Betas a SPY ` +
    `${fmt(md.beta_ijh_spy, 2)}/${fmt(md.beta_vo_spy, 2)}, corr. IJH-VO ` +
    `${fmt(md.corr_ijh_vo, 2)}: mismo tamaño, índice distinto, casi mismo retorno. ` +
    `Comisiones declaradas IJH 0,05% y VO 0,03%; yield de distribución ` +
    `${fmt(md.ijh_dist_yield_pct, 1)}% contra ${fmt(md.vo_dist_yield_pct, 1)}%. ` +
    `IJH ya fue contraste en CXXVII; VO es nuevo.`;
  numbers("mdc-numbers", [
    ["IJH CAGR", fmt(md.ijh.cagr_pct, 1) + "%", cls(md.ijh.cagr_pct)],
    ["VO CAGR", fmt(md.vo.cagr_pct, 1) + "%", cls(md.vo.cagr_pct)],
    ["Corr. IJH-VO", fmt(md.corr_ijh_vo, 2), ""],
    ["Vol diferencia", fmt(md.tracking_te_pct, 2) + "%", ""],
  ]);
  function midcapRow(w) { return nearest(MD.scenario_grid, "weight_ijh_pct", w); }
  function renderMdScenario() {
    const r = midcapRow(Number($("mdc-scenario").value));
    $("mdc-scenario-out").textContent = fmt(r.weight_ijh_pct, 0) + "%";
    $("mdc-readout").textContent =
      `Mezcla ${fmt(r.weight_ijh_pct, 0)}% IJH / ${fmt(100 - r.weight_ijh_pct, 0)}% ` +
      `VO rebalanceada cada mes desde ${md.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(md.corr_ijh_vo, 2)} mezclar cambia el índice, no el tamaño: ` +
      `común con GFC incluida.`;
    return r.cagr_pct;
  }
  $("mdc-scenario").addEventListener("input", renderMdScenario);
  $("mdc-controls").addEventListener("submit", e => e.preventDefault());
  renderMdScenario();
  $("mdc-note").textContent = `${md.start.slice(0, 4)} → ${md.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const mdChart = makeChart($("mdc-chart"), $("mdc-tip"), $("mdc-chart-readout"), () => {
    const series = [];
    if ($("mdc-show-ijh").checked) series.push({ label: "IJH S&P MidCap", color: "#14532d",
      width: 2.2, data: MD.series.ijh, fmt: v => fmt(v, 2) + "×" });
    if ($("mdc-show-vo").checked) series.push({ label: "VO Morningstar", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: MD.series.vo, fmt: v => fmt(v, 2) + "×" });
    if ($("mdc-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: MD.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: MD.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["mdc-show-ijh", "mdc-show-vo", "mdc-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => mdChart.draw()));
  mdChart.draw();
  $("mdc-asset-table").querySelector("tbody").innerHTML =
    MD.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("mdc-era-table").querySelector("tbody").innerHTML =
    MD.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.ijh_pct)}">${signed(e.ijh_pct, 0)}%</td>` +
      `<td class="${cls(e.vo_pct)}">${signed(e.vo_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_ijh_spy, 2)}</td><td>${fmt(e.beta_vo_spy, 2)}</td></tr>`).join("");
  $("mdc-facts").textContent =
    `IJH en su propio bloque desde ${md.ijh_own_start.slice(0, 7)}: ` +
    `${fmt(md.ijh_own.multiple, 1)}×, CAGR ${fmt(md.ijh_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(md.ijh_own.max_dd_monthly_pct, 0)}% (no comparable); MDY propio ` +
    `desde ${md.mdy_own_start.slice(0, 7)}: CAGR ${fmt(md.mdy_own.cagr_pct, 1)}%. ` +
    `Diferencia mensual IJH−VO mediana ${signed(md.tracking_diff_median_pp, 2)} pp, ` +
    `volatilidad de la diferencia anualizada ${fmt(md.tracking_te_pct, 2)}% e IJH ` +
    `ganó el ${fmt(md.ijh_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(md.excess36_pct, 1)}%. Crecimiento de distribución 2010–2025 IJH ` +
    `${fmt(md.ijh_dist_growth_pct, 1)}% contra VO ${fmt(md.vo_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/midcap_ijh_vo.py.`;

  window.FA_WAVE35 = { pceServRow, residRow, fintechRow, midcapRow };
})();
