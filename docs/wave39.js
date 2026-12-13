"use strict";
/* Finance Analytics ola 39 — salud PCE hospitales contra
   médicos anual (CLXXI, detalle trimestral inexistente en
   FRED: pivote declarado, total en CLV), equipo transporte
   contra industrial (CLXXII, equipo/IP en CLX), REIT
   hipotecarios REM contra MORT (CLXXIII, KCE ya en CLXIX:
   pivote, VNQ contraste) y cash cows COWZ contra CALF
   (CLXXIV, SPLV/USMV en CII y SPHQ en CXXXII: pivote
   declarado). Datos reales FRED/yfinance; escenarios =
   consulta de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave39.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PR = window.PCEHEALTH_DATA, ES = window.EQUIPDETAIL_DATA,
        RB = window.MORTREIT_DATA, DV = window.CASHCOWS_DATA;
  if (!PR || !ES || !RB || !DV) {
    $("phd-intro").textContent = "No se pudieron cargar los datos de la ola 39. " +
      "Ejecuta macro/pce_health_detail.py, " +
      "macro/equipment_transport_industrial.py, " +
      "strategies/mortgage_reit_rem_mort.py y " +
      "strategies/cash_cows_cowz_calf.py.";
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
  $("strip-pcehealth").textContent =
    `hospitales ${fmt(PR.current.hosp_health_pct, 1)}% de la salud · anual`;
  $("strip-equipdetail").textContent =
    `información ${fmt(ES.current.info_equip_pct, 1)}% del equipo · transp. ${fmt(ES.current.trans_equip_pct, 1)}%`;
  $("strip-mortreit").textContent =
    `REM ${fmt(RB.current.rem.cagr_pct, 1)}% vs MORT ${fmt(RB.current.mort.cagr_pct, 1)}% CAGR`;
  $("strip-cashcows").textContent =
    `COWZ ${fmt(DV.current.cowz.cagr_pct, 1)}% vs CALF ${fmt(DV.current.calf.cagr_pct, 1)}% CAGR`;

  const pr = PR.current;
  $("phd-intro").innerHTML =
    `Salud PCE por dentro, anual ${pr.asof} (el detalle trimestral no ` +
    `existe en FRED: pivote declarado; total trimestral ya en CLV): ` +
    `hospitales <strong>${fmt(pr.hosp_health_pct, 1)}% de la salud, ` +
    `${fmt(pr.hosp_hospphys_pct, 1)}% de hospitales+médicos (ratio ` +
    `${fmt(pr.ratio_hosp_phys, 2)}×, percentil ${fmt(pr.hosp_percentile, 0)} ` +
    `desde 1929)</strong> contra médicos ${fmt(pr.phys_health_pct, 1)}% y ` +
    `resto ${fmt(pr.rest_health_pct, 1)}% residuo; la salud es ` +
    `${fmt(pr.health_pce_pct, 1)}% del PCE contra ` +
    `${fmt(PR.eras[0].health_pce_median_pct, 1)}% mediano en 1929–1969, ` +
    `cuando los médicos mandaban (${fmt(PR.eras[0].phys_median_pct, 0)}%). ` +
    `I.a. hospitales ${signed(pr.hosp_yoy_pct, 1)}%, médicos ` +
    `${signed(pr.phys_yoy_pct, 1)}%. Forward SPY ${fmt(pr.corr_forward_spy, 2)}: ` +
    `composición, no señal.`;
  numbers("phd-numbers", [
    ["Hospitales", fmt(pr.hosp_health_pct, 1) + "% salud", ""],
    ["Médicos", fmt(pr.phys_health_pct, 1) + "% salud", ""],
    ["Hosp./hosp.+méd.", fmt(pr.hosp_hospphys_pct, 1) + "%", ""],
    ["Salud/PCE", fmt(pr.health_pce_pct, 1) + "%", ""],
  ]);
  function pceHealthRow(v) { return nearest(PR.scenario_grid, "hosp_share_pct", v); }
  function renderPrScenario() {
    const r = pceHealthRow(Number($("phd-scenario").value));
    $("phd-scenario-out").textContent = fmt(r.hosp_share_pct, 0) + "%";
    if (r.years === 0) {
      $("phd-readout").textContent =
        `Hospitales al ${fmt(r.hosp_share_pct, 0)}% de hospitales+médicos = régimen ` +
        `«${r.bucket}» sin años históricos: nunca ha pasado desde 1929, ` +
        `no hay bucket que consultar.`;
      return r.recession_share_pct;
    }
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("phd-readout").textContent =
      `Hospitales al ${fmt(r.hosp_share_pct, 0)}% de hospitales+médicos = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces. La cuota subió con Medicare y el precio hospitalario: ` +
      `consulta histórica anual.`;
    return r.recession_share_pct;
  }
  $("phd-scenario").addEventListener("input", renderPrScenario);
  $("phd-controls").addEventListener("submit", e => e.preventDefault());
  renderPrScenario();
  $("phd-note").textContent = `1929 → ${pr.asof} · anual, % de la salud PCE nominal`;
  const prChart = makeChart($("phd-chart"), $("phd-tip"), $("phd-chart-readout"), () => {
    const series = [];
    if ($("phd-show-hosp").checked) series.push({ label: "Hospitales", color: "#14532d",
      width: 2.2, data: PR.series.hosp, fmt: v => fmt(v, 1) + "%" });
    if ($("phd-show-phys").checked) series.push({ label: "Médicos", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PR.series.phys, fmt: v => fmt(v, 1) + "%" });
    if ($("phd-show-rest").checked) series.push({ label: "Resto (residuo)", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PR.series.rest, fmt: v => fmt(v, 1) + "%" });
    return { dates: PR.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["phd-show-hosp", "phd-show-phys", "phd-show-rest"].forEach(id =>
    $(id).addEventListener("change", () => prChart.draw()));
  prChart.draw();
  $("phd-bucket-table").querySelector("tbody").innerHTML =
    PR.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("phd-era-table").querySelector("tbody").innerHTML =
    PR.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.hosp_median_pct, 1)}%</td><td>${fmt(e.phys_median_pct, 1)}%</td>` +
      `<td>${fmt(e.rest_median_pct, 1)}%</td><td>${fmt(e.hosp_hospphys_median_pct, 1)}%</td>` +
      `<td>${e.health_pce_median_pct === null ? "—" : fmt(e.health_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("phd-facts").textContent =
    `Hospitales ${fmt(pr.hosp_bn, 0)} miles M, médicos ${fmt(pr.phys_bn, 0)}, ` +
    `salud total ${fmt(pr.health_bn, 0)} (${fmt(pr.health_serv_pct, 1)}% de servicios ` +
    `PCE); resto ${fmt(pr.rest_bn, 0)} con residencias ${fmt(pr.nursing_bn, 0)} y dental ` +
    `${fmt(pr.dental_bn, 0)} dentro. Hospitales máximo ${fmt(pr.hosp_max_pct, 1)}% de ` +
    `hosp.+méd. en ${pr.hosp_max_year}, mínimo ${fmt(pr.hosp_min_pct, 1)}% en ` +
    `${pr.hosp_min_year}. Denominadores mensuales promediados al año; corr. ` +
    `hospitales-médicos ${fmt(pr.corr_hosp_phys, 2)}. Bucket >70% sin años, ` +
    `<60% sin años SPY. Código: macro/pce_health_detail.py.`;

  const es = ES.current;
  $("eqd-intro").innerHTML =
    `Equipo por dentro, al ${es.asof.slice(0, 7)}: información ` +
    `<strong>${fmt(es.info_equip_pct, 1)}% del equipo</strong> y crece ` +
    `${signed(es.info_yoy_pct, 0)}% i.a. nominal; industrial ` +
    `${fmt(es.ind_equip_pct, 1)}%, transporte ${fmt(es.trans_equip_pct, 1)}% ` +
    `(${signed(es.trans_yoy_pct, 1)}% i.a.) y otro ${fmt(es.other_equip_pct, 1)}%. ` +
    `Transporte es ${fmt(es.trans_transind_pct, 1)}% de transporte+industrial ` +
    `(ratio ${fmt(es.ratio_trans_ind, 2)}×, percentil ${fmt(es.trans_percentile, 0)} ` +
    `desde 1947). Equipo/IP ya en CLX e IP por dentro en CLXVIII: aquí ` +
    `dentro del equipo. Forward SPY ${fmt(es.corr_forward_spy, 2)}: ` +
    `composición, no temporizador.`;
  numbers("eqd-numbers", [
    ["Información", fmt(es.info_equip_pct, 1) + "% equipo", ""],
    ["Industrial", fmt(es.ind_equip_pct, 1) + "% equipo", ""],
    ["Transporte", fmt(es.trans_equip_pct, 1) + "% equipo", ""],
    ["Transp./transp.+ind.", fmt(es.trans_transind_pct, 1) + "%", ""],
  ]);
  function equipDetailRow(v) { return nearest(ES.scenario_grid, "trans_share_pct", v); }
  function renderEsScenario() {
    const r = equipDetailRow(Number($("eqd-scenario").value));
    $("eqd-scenario-out").textContent = fmt(r.trans_share_pct, 0) + "%";
    $("eqd-readout").textContent =
      `Transporte al ${fmt(r.trans_share_pct, 0)}% de transporte+industrial = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano y hubo ` +
      `recesión en 4 trimestres el ${fmt(r.recession_share_pct, 0)}% de las veces ` +
      `(solapado; SPY solo submuestra desde 1993). Consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("eqd-scenario").addEventListener("input", renderEsScenario);
  $("eqd-controls").addEventListener("submit", e => e.preventDefault());
  renderEsScenario();
  $("eqd-note").textContent = `1947 → ${es.asof.slice(0, 7)} · trimestral, % del equipo nominal`;
  const esChart = makeChart($("eqd-chart"), $("eqd-tip"), $("eqd-chart-readout"), () => {
    const series = [];
    if ($("eqd-show-info").checked) series.push({ label: "Información", color: "#14532d",
      width: 2.2, data: ES.series.info, fmt: v => fmt(v, 1) + "%" });
    if ($("eqd-show-ind").checked) series.push({ label: "Industrial", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: ES.series.ind, fmt: v => fmt(v, 1) + "%" });
    if ($("eqd-show-trans").checked) series.push({ label: "Transporte", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: ES.series.trans, fmt: v => fmt(v, 1) + "%" });
    if ($("eqd-show-other").checked) series.push({ label: "Otro", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: ES.series.other, fmt: v => fmt(v, 1) + "%" });
    return { dates: ES.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["eqd-show-info", "eqd-show-ind", "eqd-show-trans", "eqd-show-other"].forEach(id =>
    $(id).addEventListener("change", () => esChart.draw()));
  esChart.draw();
  $("eqd-bucket-table").querySelector("tbody").innerHTML =
    ES.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.gdp_fwd4_median_pct === null ? "—" : signed(b.gdp_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("eqd-era-table").querySelector("tbody").innerHTML =
    ES.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.trans_median_pct, 1)}%</td><td>${fmt(e.ind_median_pct, 1)}%</td>` +
      `<td>${fmt(e.info_median_pct, 1)}%</td><td>${fmt(e.other_median_pct, 1)}%</td>` +
      `<td>${fmt(e.trans_transind_median_pct, 1)}%</td></tr>`).join("");
  $("eqd-facts").textContent =
    `Transporte ${fmt(es.trans_bn, 0)} miles M SAAR, industrial ${fmt(es.ind_bn, 0)}, ` +
    `información ${fmt(es.info_bn, 0)}, otro ${fmt(es.other_bn, 0)}; suman ` +
    `${fmt(es.parts_sum_bn, 0)} = equipo total ${fmt(es.equip_bn, 0)} ` +
    `(${fmt(es.equip_gdp_pct, 1)}% del PIB; CXXV). Transporte máximo ` +
    `${fmt(es.trans_max_pct, 1)}% de transp.+ind. en ${es.trans_max_date.slice(0, 7)}, ` +
    `mínimo ${fmt(es.trans_min_pct, 1)}% en ${es.trans_min_date.slice(0, 7)}. I.a. ` +
    `industrial ${signed(es.ind_yoy_pct, 1)}%, otro ${signed(es.other_yoy_pct, 1)}%, ` +
    `equipo ${signed(es.equip_yoy_pct, 1)}%; forward PIB ${fmt(es.corr_forward_gdp, 2)}. ` +
    `Código: macro/equipment_transport_industrial.py.`;

  const rb = RB.current;
  $("mrt-intro").innerHTML =
    `REIT hipotecarios sin GFC en el común, desde ${rb.start.slice(0, 4)}: REM ` +
    `<strong>${fmt(rb.rem.multiple, 2)}×, CAGR ${fmt(rb.rem.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(rb.rem.vol_pct, 0)}% y DD mensual ${fmt(rb.rem.max_dd_monthly_pct, 0)}%; ` +
    `MORT ${fmt(rb.mort.multiple, 2)}×, ${fmt(rb.mort.cagr_pct, 1)}% con vol ` +
    `${fmt(rb.mort.vol_pct, 0)}%; SPY (contraste) ${fmt(rb.spy.cagr_pct, 1)}% y VNQ ` +
    `${fmt(rb.vnq.cagr_pct, 1)}%. Corr. REM-MORT ${fmt(rb.corr_rem_mort, 2)}, betas a SPY ` +
    `${fmt(rb.beta_rem_spy, 2)}/${fmt(rb.beta_mort_spy, 2)} con captura bajada ` +
    `${fmt(rb.rem_capture_spy.down_capture, 2)}/${fmt(rb.mort_capture_spy.down_capture, 2)}: ` +
    `yield de dos dígitos que no pagó. Comisiones declaradas REM 0,48% y MORT 0,43% ` +
    `(REM propio desde ${rb.rem_own_start.slice(0, 7)} pierde dinero). KCE ya en CLXIX: ` +
    `pivote desde gestores; VNQ ya en XXIX.`;
  numbers("mrt-numbers", [
    ["REM CAGR", fmt(rb.rem.cagr_pct, 1) + "%", cls(rb.rem.cagr_pct)],
    ["MORT CAGR", fmt(rb.mort.cagr_pct, 1) + "%", cls(rb.mort.cagr_pct)],
    ["Corr. REM-MORT", fmt(rb.corr_rem_mort, 2), ""],
    ["DD mensual MORT", fmt(rb.mort.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function mortReitRow(w) { return nearest(RB.scenario_grid, "weight_rem_pct", w); }
  function renderRbScenario() {
    const r = mortReitRow(Number($("mrt-scenario").value));
    $("mrt-scenario-out").textContent = fmt(r.weight_rem_pct, 0) + "%";
    $("mrt-readout").textContent =
      `Mezcla ${fmt(r.weight_rem_pct, 0)}% REM / ${fmt(100 - r.weight_rem_pct, 0)}% MORT ` +
      `rebalanceada cada mes desde ${rb.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(rb.corr_rem_mort, 2)} mezclar reparte el envoltorio, no el riesgo: ` +
      `historia desde 2011, sin GFC en el común.`;
    return r.cagr_pct;
  }
  $("mrt-scenario").addEventListener("input", renderRbScenario);
  $("mrt-controls").addEventListener("submit", e => e.preventDefault());
  renderRbScenario();
  $("mrt-note").textContent = `${rb.start.slice(0, 4)} → ${rb.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const rbChart = makeChart($("mrt-chart"), $("mrt-tip"), $("mrt-chart-readout"), () => {
    const series = [];
    if ($("mrt-show-rem").checked) series.push({ label: "REM hipotecario iShares", color: "#14532d",
      width: 2.2, data: RB.series.rem, fmt: v => fmt(v, 2) + "×" });
    if ($("mrt-show-mort").checked) series.push({ label: "MORT hipotecario VanEck", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: RB.series.mort, fmt: v => fmt(v, 2) + "×" });
    if ($("mrt-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: RB.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: RB.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["mrt-show-rem", "mrt-show-mort", "mrt-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => rbChart.draw()));
  rbChart.draw();
  $("mrt-asset-table").querySelector("tbody").innerHTML =
    RB.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("mrt-era-table").querySelector("tbody").innerHTML =
    RB.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.rem_pct)}">${signed(e.rem_pct, 0)}%</td>` +
      `<td class="${cls(e.mort_pct)}">${signed(e.mort_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_rem_spy, 2)}</td><td>${fmt(e.beta_mort_spy, 2)}</td></tr>`).join("");
  $("mrt-facts").textContent =
    `REM en su propio bloque desde ${rb.rem_own_start.slice(0, 7)}: ` +
    `${fmt(rb.rem_own.multiple, 2)}×, CAGR ${fmt(rb.rem_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(rb.rem_own.max_dd_monthly_pct, 0)}% con GFC (no comparable); SPY propio desde ` +
    `${rb.spyown_own_start.slice(0, 7)}: CAGR ${fmt(rb.spyown_own.cagr_pct, 1)}%. Beta ` +
    `rodante REM a SPY ${fmt(rb.beta_roll36, 2)} (mediana ${fmt(rb.beta_roll36_median, 2)}); ` +
    `exceso REM/MORT a 36 meses ${signed(rb.excess36_pct, 1)}%. Yield de distribución REM ` +
    `${fmt(rb.rem_dist_yield_pct, 1)}% y MORT ${fmt(rb.mort_dist_yield_pct, 1)}% (TTM, no ` +
    `SEC); crecimiento 2012–2025 ${fmt(rb.rem_dist_growth_pct, 1)}% contra ` +
    `${fmt(rb.mort_dist_growth_pct, 1)}%: distribución cayendo. ` +
    `Código: strategies/mortgage_reit_rem_mort.py.`;

  const dv = DV.current;
  $("cow-intro").innerHTML =
    `Cash cows sin GFC, desde ${dv.start.slice(0, 4)}: COWZ (large) rindió ` +
    `<strong>${fmt(dv.cowz.multiple, 1)}×, CAGR ${fmt(dv.cowz.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(dv.cowz.vol_pct, 1)}%; CALF (small) ${fmt(dv.calf.multiple, 1)}×, ` +
    `${fmt(dv.calf.cagr_pct, 1)}% con vol ${fmt(dv.calf.vol_pct, 1)}%; SPY (contraste) ` +
    `${fmt(dv.spy.cagr_pct, 1)}% e IJR ${fmt(dv.ijr.cagr_pct, 1)}%. Betas a SPY ` +
    `${fmt(dv.beta_cowz_spy, 2)}/${fmt(dv.beta_calf_spy, 2)}, corr. COWZ-CALF ` +
    `${fmt(dv.corr_cowz_calf, 2)}: flujo libre con beta plena, no baja volatilidad. ` +
    `Comisiones declaradas COWZ 0,49% y CALF 0,59%. SPLV/USMV ya en CII y SPHQ en ` +
    `CXXXII: pivote declarado; IJR ya en CLIV.`;
  numbers("cow-numbers", [
    ["COWZ CAGR", fmt(dv.cowz.cagr_pct, 1) + "%", cls(dv.cowz.cagr_pct)],
    ["CALF CAGR", fmt(dv.calf.cagr_pct, 1) + "%", cls(dv.calf.cagr_pct)],
    ["Corr. COWZ-CALF", fmt(dv.corr_cowz_calf, 2), ""],
    ["Vol diferencia", fmt(dv.tracking_te_pct, 2) + "%", ""],
  ]);
  function cashCowsRow(w) { return nearest(DV.scenario_grid, "weight_cowz_pct", w); }
  function renderDvScenario() {
    const r = cashCowsRow(Number($("cow-scenario").value));
    $("cow-scenario-out").textContent = fmt(r.weight_cowz_pct, 0) + "%";
    $("cow-readout").textContent =
      `Mezcla ${fmt(r.weight_cowz_pct, 0)}% COWZ / ${fmt(100 - r.weight_cowz_pct, 0)}% CALF ` +
      `rebalanceada cada mes desde ${dv.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(dv.corr_cowz_calf, 2)} mezclar reparte el tamaño, no el criterio: ` +
      `común sin GFC.`;
    return r.cagr_pct;
  }
  $("cow-scenario").addEventListener("input", renderDvScenario);
  $("cow-controls").addEventListener("submit", e => e.preventDefault());
  renderDvScenario();
  $("cow-note").textContent = `${dv.start.slice(0, 4)} → ${dv.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const dvChart = makeChart($("cow-chart"), $("cow-tip"), $("cow-chart-readout"), () => {
    const series = [];
    if ($("cow-show-cowz").checked) series.push({ label: "COWZ cash cows large", color: "#14532d",
      width: 2.2, data: DV.series.cowz, fmt: v => fmt(v, 2) + "×" });
    if ($("cow-show-calf").checked) series.push({ label: "CALF cash cows small", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: DV.series.calf, fmt: v => fmt(v, 2) + "×" });
    if ($("cow-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: DV.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: DV.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["cow-show-cowz", "cow-show-calf", "cow-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => dvChart.draw()));
  dvChart.draw();
  $("cow-asset-table").querySelector("tbody").innerHTML =
    DV.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("cow-era-table").querySelector("tbody").innerHTML =
    DV.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.cowz_pct)}">${signed(e.cowz_pct, 0)}%</td>` +
      `<td class="${cls(e.calf_pct)}">${signed(e.calf_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_cowz_spy, 2)}</td><td>${fmt(e.beta_calf_spy, 2)}</td></tr>`).join("");
  $("cow-facts").textContent =
    `COWZ en su propio bloque desde ${dv.cowz_own_start.slice(0, 7)}: ` +
    `${fmt(dv.cowz_own.multiple, 1)}×, CAGR ${fmt(dv.cowz_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(dv.cowz_own.max_dd_monthly_pct, 0)}% sin GFC (no comparable); SPY propio desde ` +
    `${dv.spyown_own_start.slice(0, 7)}: CAGR ${fmt(dv.spyown_own.cagr_pct, 1)}%. Diferencia ` +
    `mensual COWZ−CALF mediana ${signed(dv.tracking_diff_median_pp, 2)} pp, volatilidad de la ` +
    `diferencia anualizada ${fmt(dv.tracking_te_pct, 2)}% y COWZ ganó el ` +
    `${fmt(dv.cowz_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(dv.excess36_pct, 1)}%. Crecimiento de distribución 2018–2025 COWZ ` +
    `${fmt(dv.cowz_dist_growth_pct, 1)}% contra CALF ${fmt(dv.calf_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/cash_cows_cowz_calf.py.`;

  window.FA_WAVE39 = { pceHealthRow, equipDetailRow, mortReitRow, cashCowsRow };
})();
