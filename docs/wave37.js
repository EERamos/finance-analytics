"use strict";
/* Finance Analytics ola 37 — recreación/transporte PCE
   (CLXIII, salud/vivienda en CLV, bienes en CLIX),
   estructuras manufactura contra comercial (CLXIV,
   equipo/IP en CLX), bancos regionales KRE contra IAT
   (CLXV, ninguno en el repo, seguros en CLXI) y
   aristócratas SDY contra DVY (CLXVI, VIG/DGRO en CVII
   y SCHD ya usado: pivote declarado). Datos reales
   FRED/yfinance; escenarios = consulta de tabla o mezcla
   histórica etiquetada. Validado en
   tests/validate_wave37.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PR = window.PCEREC_DATA, ES = window.MANUFCOMM_DATA,
        RB = window.REGIONALBANKS_DATA, DV = window.DIVARISTOCRATS_DATA;
  if (!PR || !ES || !RB || !DV) {
    $("prt-intro").textContent = "No se pudieron cargar los datos de la ola 37. " +
      "Ejecuta macro/pce_recreation_transport.py, " +
      "macro/structures_detail.py, " +
      "strategies/regional_banks_kre_iat.py y " +
      "strategies/dividend_aristocrats_sdy_dvy.py.";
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

  /* tira de edición CLXIII–CLXVI */
  $("strip-pcerec").textContent =
    `recreación ${fmt(PR.current.rec_pce_pct, 1)}% + transporte ${fmt(PR.current.trans_pce_pct, 1)}% del PCE`;
  $("strip-structures").textContent =
    `manufactura ${fmt(ES.current.manuf_structtot_pct, 1)}% de estructuras · i.a. ${signed(ES.current.manuf_yoy_pct, 0)}%`;
  $("strip-regionalbanks").textContent =
    `KRE ${fmt(RB.current.kre.cagr_pct, 1)}% vs IAT ${fmt(RB.current.iat.cagr_pct, 1)}% CAGR`;
  $("strip-divaristocrats").textContent =
    `SDY ${fmt(DV.current.sdy.cagr_pct, 1)}% vs DVY ${fmt(DV.current.dvy.cagr_pct, 1)}% CAGR`;

  /* ============ CLXIII. Recreación/transporte PCE ============ */
  const pr = PR.current;
  $("prt-intro").innerHTML =
    `Dentro de servicios, al ${pr.asof.slice(0, 7)}: transporte ` +
    `<strong>${fmt(pr.trans_pce_pct, 1)}% del PCE (percentil ` +
    `${fmt(pr.trans_percentile, 0)} desde 1959)</strong> y recreación ` +
    `${fmt(pr.rec_pce_pct, 1)}% (percentil ${fmt(pr.rec_percentile, 0)}); ` +
    `juntos ${fmt(pr.rt_pce_pct, 1)}% del PCE y ${fmt(pr.rt_serv_pct, 1)}% de ` +
    `servicios, contra ${fmt(PR.eras[0].rt_median_pct, 1)}% del PCE en 1959–1969. ` +
    `Cuotas nominales trimestrales, precio incluido: composición ya en CLI y ` +
    `salud/vivienda en CLV, bienes en CLIX. I.a. ` +
    `recreación ${signed(pr.rec_yoy_pct, 1)}%, transporte ` +
    `${signed(pr.trans_yoy_pct, 1)}%. Forward SPY ${fmt(pr.corr_forward_spy, 2)}: ` +
    `ocio caro, no señal.`;
  numbers("prt-numbers", [
    ["Recreación", fmt(pr.rec_pce_pct, 1) + "% PCE", ""],
    ["Transporte", fmt(pr.trans_pce_pct, 1) + "% PCE", ""],
    ["Juntos", fmt(pr.rt_serv_pct, 1) + "% servicios", ""],
    ["Recreación/servicios", fmt(pr.rec_serv_pct, 0) + "%", ""],
  ]);
  function pceRecRow(v) { return nearest(PR.scenario_grid, "rec_share_pct", v); }
  function renderPrScenario() {
    const r = pceRecRow(Number($("prt-scenario").value));
    $("prt-scenario-out").textContent = fmt(r.rec_share_pct, 1) + "%";
    const warn = r.quarters < 10
      ? " Ojo: ese régimen tiene un solo trimestre, no es comparable." : "";
    $("prt-readout").textContent =
      `Recreación al ${fmt(r.rec_share_pct, 1)}% del PCE = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano a 4 ` +
      `trimestres y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993).${warn} La cuota sube con la renta: consulta histórica.`;
    return r.recession_share_pct;
  }
  $("prt-scenario").addEventListener("input", renderPrScenario);
  $("prt-controls").addEventListener("submit", e => e.preventDefault());
  renderPrScenario();
  $("prt-note").textContent = `1959 → ${pr.asof.slice(0, 7)} · trimestral, % del PCE nominal`;
  const prChart = makeChart($("prt-chart"), $("prt-tip"), $("prt-chart-readout"), () => {
    const series = [];
    if ($("prt-show-rt").checked) series.push({ label: "Recreación+transporte", color: "#14532d",
      width: 2.2, data: PR.series.rt, fmt: v => fmt(v, 1) + "%" });
    if ($("prt-show-trans").checked) series.push({ label: "Transporte", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PR.series.trans, fmt: v => fmt(v, 1) + "%" });
    if ($("prt-show-rec").checked) series.push({ label: "Recreación", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PR.series.rec, fmt: v => fmt(v, 1) + "%" });
    return { dates: PR.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["prt-show-rt", "prt-show-trans", "prt-show-rec"].forEach(id =>
    $(id).addEventListener("change", () => prChart.draw()));
  prChart.draw();
  $("prt-bucket-table").querySelector("tbody").innerHTML =
    PR.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("prt-era-table").querySelector("tbody").innerHTML =
    PR.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.rec_median_pct, 1)}%</td>` +
      `<td>${fmt(e.trans_median_pct, 1)}%</td>` +
      `<td>${fmt(e.rt_median_pct, 1)}%</td>` +
      `<td>${fmt(e.rt_serv_median_pct, 1)}%</td>` +
      `<td>${fmt(e.rec_serv_median_pct, 1)}%</td>` +
      `<td>${fmt(e.trans_serv_median_pct, 1)}%</td></tr>`).join("");
  $("prt-facts").textContent =
    `Recreación ${fmt(pr.rec_bn, 0)} miles M SAAR, transporte ` +
    `${fmt(pr.trans_bn, 0)}; resto de servicios (residuo calculado) ` +
    `${fmt(pr.other_serv_share_pct, 1)}% de servicios. Transporte ` +
    `${fmt(pr.trans_serv_pct, 1)}% de servicios; i.a. PCE ` +
    `${signed(pr.pce_yoy_pct, 1)}%. Transporte máximo ` +
    `${fmt(pr.trans_max_pct, 1)}% en ${pr.trans_max_date.slice(0, 7)} y mínimo en 2020-06; recreación máximo ${fmt(pr.rec_max_pct, 1)}% en ` +
    `${pr.rec_max_date.slice(0, 7)}. Denominadores mensuales promediados ` +
    `al trimestre; corr. recreación-transporte ${fmt(pr.corr_rec_trans, 2)}. ` +
    `Bucket <3% con 1 trimestre SPY, no comparable. ` +
    `Código: macro/pce_recreation_transport.py.`;

  /* ============ CLXIV. Estructuras manufactura/comercial ============ */
  const es = ES.current;
  $("est-intro").innerHTML =
    `Estructuras por dentro, al ${es.asof.slice(0, 7)}: manufactura ` +
    `<strong>${fmt(es.manuf_structtot_pct, 1)}% de estructuras</strong>, comercial y salud ` +
    ` ${fmt(es.comm_structtot_pct, 1)}% y resto (residuo) ` +
    `${fmt(es.other_structtot_pct, 1)}%; lo comercial es ${fmt(es.comm_manufcomm_pct, 1)}% de ` +
    `manufactura+comercial (percentil ${fmt(es.comm_percentile, 0)} desde 1958, ratio ` +
    `${fmt(es.ratio_comm_manuf, 2)}×), tras el boom manufacturero. Equipo/IP ya en CLX: aquí ` +
    `dentro de estructuras. I.a. manufactura ${signed(es.manuf_yoy_pct, 1)}%, comercial ` +
    `${signed(es.comm_yoy_pct, 1)}%. Forward SPY ${fmt(es.corr_forward_spy, 2)}: ` +
    `boom que se desinfla, no temporizador.`;
  numbers("est-numbers", [
    ["Manufactura", fmt(es.manuf_structtot_pct, 1) + "% estructuras", ""],
    ["Comercial", fmt(es.comm_structtot_pct, 1) + "% estructuras", ""],
    ["Resto", fmt(es.other_structtot_pct, 1) + "% estructuras", ""],
    ["Comercial/manuf.+com.", fmt(es.comm_manufcomm_pct, 1) + "%", ""],
  ]);
  function structuresRow(v) { return nearest(ES.scenario_grid, "comm_share_pct", v); }
  function renderEsScenario() {
    const r = structuresRow(Number($("est-scenario").value));
    $("est-scenario-out").textContent = fmt(r.comm_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("est-readout").textContent =
      `Comercial al ${fmt(r.comm_share_pct, 0)}% de manufactura+comercial = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). La cuota baja cuando manufactura hace boom: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("est-scenario").addEventListener("input", renderEsScenario);
  $("est-controls").addEventListener("submit", e => e.preventDefault());
  renderEsScenario();
  $("est-note").textContent = `1958 → ${es.asof.slice(0, 7)} · trimestral, % de estructuras nominal`;
  const esChart = makeChart($("est-chart"), $("est-tip"), $("est-chart-readout"), () => {
    const series = [];
    if ($("est-show-manuf").checked) series.push({ label: "Manufactura", color: "#14532d",
      width: 2.2, data: ES.series.manuf, fmt: v => fmt(v, 1) + "%" });
    if ($("est-show-comm").checked) series.push({ label: "Comercial y salud", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: ES.series.comm, fmt: v => fmt(v, 1) + "%" });
    if ($("est-show-other").checked) series.push({ label: "Resto (residuo)", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: ES.series.other, fmt: v => fmt(v, 1) + "%" });
    return { dates: ES.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["est-show-manuf", "est-show-comm", "est-show-other"].forEach(id =>
    $(id).addEventListener("change", () => esChart.draw()));
  esChart.draw();
  $("est-bucket-table").querySelector("tbody").innerHTML =
    ES.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("est-era-table").querySelector("tbody").innerHTML =
    ES.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.manuf_structtot_median_pct, 1)}%</td>` +
      `<td>${fmt(e.comm_structtot_median_pct, 1)}%</td>` +
      `<td>${fmt(e.other_structtot_median_pct, 1)}%</td>` +
      `<td>${fmt(e.comm_manufcomm_median_pct, 1)}%</td></tr>`).join("");
  $("est-facts").textContent =
    `Manufactura ${fmt(es.manuf_bn, 0)} miles M SAAR, comercial ${fmt(es.comm_bn, 0)}, ` +
    `resto ${fmt(es.other_bn, 0)}, estructuras total ${fmt(es.structtot_bn, 0)}; ` +
    `contexto PIB: manufactura ${fmt(es.manuf_gdp_pct, 1)}%, comercial ` +
    `${fmt(es.comm_gdp_pct, 1)}% (CXXV). Comercial máximo ${fmt(es.comm_max_pct, 1)}% de ` +
    `manufactura+comercial en ${es.comm_max_date.slice(0, 7)}, mínimo ` +
    `${fmt(es.comm_min_pct, 1)}% en ${es.comm_min_date.slice(0, 7)}. I.a. resto ` +
    `${signed(es.other_yoy_pct, 1)}%, estructuras ${signed(es.structtot_yoy_pct, 1)}%; ` +
    `forward PIB ${fmt(es.corr_forward_gdp, 2)}. ` +
    `Código: macro/structures_detail.py.`;

  /* ============ CLXV. Bancos regionales KRE vs IAT ============ */
  const rb = RB.current;
  $("rbn-intro").innerHTML =
    `Bancos regionales, desde ${rb.start.slice(0, 4)}: KRE rindió ` +
    `<strong>${fmt(rb.kre.multiple, 2)}×, CAGR ${fmt(rb.kre.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(rb.kre.vol_pct, 0)}% y DD mensual ${fmt(rb.kre.max_dd_monthly_pct, 0)}%; ` +
    `IAT ${fmt(rb.iat.multiple, 2)}×, ${fmt(rb.iat.cagr_pct, 1)}% con vol ` +
    `${fmt(rb.iat.vol_pct, 0)}%; SPY (contraste) ${fmt(rb.spy.cagr_pct, 1)}% y XLF ` +
    `(financiero amplio) ${fmt(rb.xlf.cagr_pct, 1)}%. Corr. KRE-IAT ` +
    `${fmt(rb.corr_kre_iat, 2)}, betas a SPY ${fmt(rb.beta_kre_spy, 2)}/` +
    `${fmt(rb.beta_iat_spy, 2)}: beta bancaria con GFC y 2023 incluidos. ` +
    `Comisiones declaradas KRE 0,35% e IAT 0,37% (IAT propio desde ` +
    `${rb.iat_own_start.slice(0, 7)}). Ninguno aparecía en el repo; ` +
    `seguros ya en CLXI, fintech en CLVII.`;
  numbers("rbn-numbers", [
    ["KRE CAGR", fmt(rb.kre.cagr_pct, 1) + "%", cls(rb.kre.cagr_pct)],
    ["IAT CAGR", fmt(rb.iat.cagr_pct, 1) + "%", cls(rb.iat.cagr_pct)],
    ["Corr. KRE-IAT", fmt(rb.corr_kre_iat, 2), ""],
    ["DD mensual KRE", fmt(rb.kre.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function regionalBanksRow(w) { return nearest(RB.scenario_grid, "weight_kre_pct", w); }
  function renderRbScenario() {
    const r = regionalBanksRow(Number($("rbn-scenario").value));
    $("rbn-scenario-out").textContent = fmt(r.weight_kre_pct, 0) + "%";
    $("rbn-readout").textContent =
      `Mezcla ${fmt(r.weight_kre_pct, 0)}% KRE / ${fmt(100 - r.weight_kre_pct, 0)}% ` +
      `IAT rebalanceada cada mes desde ${rb.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(rb.corr_kre_iat, 2)} mezclar reparte el envoltorio, no el riesgo: ` +
      `historia desde 2006, con GFC y 2023.`;
    return r.cagr_pct;
  }
  $("rbn-scenario").addEventListener("input", renderRbScenario);
  $("rbn-controls").addEventListener("submit", e => e.preventDefault());
  renderRbScenario();
  $("rbn-note").textContent = `${rb.start.slice(0, 4)} → ${rb.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const rbChart = makeChart($("rbn-chart"), $("rbn-tip"), $("rbn-chart-readout"), () => {
    const series = [];
    if ($("rbn-show-kre").checked) series.push({ label: "KRE regional SPDR", color: "#14532d",
      width: 2.2, data: RB.series.kre, fmt: v => fmt(v, 2) + "×" });
    if ($("rbn-show-iat").checked) series.push({ label: "IAT regional iShares", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: RB.series.iat, fmt: v => fmt(v, 2) + "×" });
    if ($("rbn-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: RB.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: RB.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["rbn-show-kre", "rbn-show-iat", "rbn-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => rbChart.draw()));
  rbChart.draw();
  $("rbn-asset-table").querySelector("tbody").innerHTML =
    RB.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("rbn-era-table").querySelector("tbody").innerHTML =
    RB.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.kre_pct)}">${signed(e.kre_pct, 0)}%</td>` +
      `<td class="${cls(e.iat_pct)}">${signed(e.iat_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_kre_spy, 2)}</td><td>${fmt(e.beta_iat_spy, 2)}</td></tr>`).join("");
  $("rbn-facts").textContent =
    `IAT en su propio bloque desde ${rb.iat_own_start.slice(0, 7)}: ` +
    `${fmt(rb.iat_own.multiple, 2)}×, CAGR ${fmt(rb.iat_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(rb.iat_own.max_dd_monthly_pct, 0)}% (no comparable); XLF propio ` +
    `desde ${rb.xlf_own_start.slice(0, 7)}: CAGR ${fmt(rb.xlf_own.cagr_pct, 1)}% con ` +
    `GFC. Beta rodante KRE a SPY ${fmt(rb.beta_roll36, 2)} (mediana ` +
    `${fmt(rb.beta_roll36_median, 2)}); exceso KRE/IAT a 36 meses ` +
    `${signed(rb.excess36_pct, 1)}%. Yield de distribución KRE ` +
    `${fmt(rb.kre_dist_yield_pct, 1)}% e IAT ${fmt(rb.iat_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC); crecimiento 2010–2025 ${fmt(rb.kre_dist_growth_pct, 1)}% ` +
    `contra ${fmt(rb.iat_dist_growth_pct, 1)}%. ` +
    `Código: strategies/regional_banks_kre_iat.py.`;

  /* ============ CLXVI. Aristócratas SDY vs DVY ============ */
  const dv = DV.current;
  $("dva-intro").innerHTML =
    `Dividendo con historia, desde ${dv.start.slice(0, 4)}: SDY (aristócratas de alto yield) ` +
    `rindió <strong>${fmt(dv.sdy.multiple, 1)}×, CAGR ${fmt(dv.sdy.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(dv.sdy.vol_pct, 1)}%; DVY (select dividend) ${fmt(dv.dvy.multiple, 1)}×, ` +
    `${fmt(dv.dvy.cagr_pct, 1)}%; SPY (contraste) ${fmt(dv.spy.cagr_pct, 1)}%. ` +
    `Betas a SPY ${fmt(dv.beta_sdy_spy, 2)}/${fmt(dv.beta_dvy_spy, 2)}, corr. SDY-DVY ` +
    `${fmt(dv.corr_sdy_dvy, 2)}: calidad contra yield, mismo vecindario. ` +
    `Comisiones declaradas SDY 0,35% y DVY 0,38%; yield de distribución ` +
    `${fmt(dv.sdy_dist_yield_pct, 1)}% contra ${fmt(dv.dvy_dist_yield_pct, 1)}%. ` +
    `VIG/DGRO ya en CVII y SCHD ya usado: pivote declarado.`;
  numbers("dva-numbers", [
    ["SDY CAGR", fmt(dv.sdy.cagr_pct, 1) + "%", cls(dv.sdy.cagr_pct)],
    ["DVY CAGR", fmt(dv.dvy.cagr_pct, 1) + "%", cls(dv.dvy.cagr_pct)],
    ["Corr. SDY-DVY", fmt(dv.corr_sdy_dvy, 2), ""],
    ["Vol diferencia", fmt(dv.tracking_te_pct, 2) + "%", ""],
  ]);
  function divAristocratsRow(w) { return nearest(DV.scenario_grid, "weight_sdy_pct", w); }
  function renderDvScenario() {
    const r = divAristocratsRow(Number($("dva-scenario").value));
    $("dva-scenario-out").textContent = fmt(r.weight_sdy_pct, 0) + "%";
    $("dva-readout").textContent =
      `Mezcla ${fmt(r.weight_sdy_pct, 0)}% SDY / ${fmt(100 - r.weight_sdy_pct, 0)}% ` +
      `DVY rebalanceada cada mes desde ${dv.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(dv.corr_sdy_dvy, 2)} mezclar reparte el criterio, no el riesgo: ` +
      `común con GFC.`;
    return r.cagr_pct;
  }
  $("dva-scenario").addEventListener("input", renderDvScenario);
  $("dva-controls").addEventListener("submit", e => e.preventDefault());
  renderDvScenario();
  $("dva-note").textContent = `${dv.start.slice(0, 4)} → ${dv.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const dvChart = makeChart($("dva-chart"), $("dva-tip"), $("dva-chart-readout"), () => {
    const series = [];
    if ($("dva-show-sdy").checked) series.push({ label: "SDY aristócratas", color: "#14532d",
      width: 2.2, data: DV.series.sdy, fmt: v => fmt(v, 2) + "×" });
    if ($("dva-show-dvy").checked) series.push({ label: "DVY select dividend", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: DV.series.dvy, fmt: v => fmt(v, 2) + "×" });
    if ($("dva-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: DV.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: DV.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["dva-show-sdy", "dva-show-dvy", "dva-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => dvChart.draw()));
  dvChart.draw();
  $("dva-asset-table").querySelector("tbody").innerHTML =
    DV.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("dva-era-table").querySelector("tbody").innerHTML =
    DV.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.sdy_pct)}">${signed(e.sdy_pct, 0)}%</td>` +
      `<td class="${cls(e.dvy_pct)}">${signed(e.dvy_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_sdy_spy, 2)}</td><td>${fmt(e.beta_dvy_spy, 2)}</td></tr>`).join("");
  $("dva-facts").textContent =
    `DVY en su propio bloque desde ${dv.dvy_own_start.slice(0, 7)}: ` +
    `${fmt(dv.dvy_own.multiple, 1)}×, CAGR ${fmt(dv.dvy_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(dv.dvy_own.max_dd_monthly_pct, 0)}% con GFC (no comparable); SPY propio ` +
    `desde ${dv.spyown_own_start.slice(0, 7)}: CAGR ${fmt(dv.spyown_own.cagr_pct, 1)}%. ` +
    `Diferencia mensual SDY−DVY mediana ${signed(dv.tracking_diff_median_pp, 2)} pp, ` +
    `volatilidad de la diferencia anualizada ${fmt(dv.tracking_te_pct, 2)}% y SDY ` +
    `ganó el ${fmt(dv.sdy_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(dv.excess36_pct, 1)}%. Crecimiento de distribución 2010–2025 SDY ` +
    `${fmt(dv.sdy_dist_growth_pct, 1)}% contra DVY ${fmt(dv.dvy_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/dividend_aristocrats_sdy_dvy.py.`;

  window.FA_WAVE37 = { pceRecRow, structuresRow, regionalBanksRow, divAristocratsRow };
})();
