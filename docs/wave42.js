"use strict";
/* Finance Analytics ola 42 — recreación PCE bienes
   contra servicios (CLXXXIII, servicios/PCE ya en
   CLXIII, total calculado declarado), estructuras
   oficina contra alojamiento anual (CLXXXIV, detalle
   trimestral inexistente en FRED: pivote declarado),
   energía limpia PBW contra QCLN (CLXXXV, TAN/ICLN ya
   en LXI: pivote declarado, ICLN contraste) y
   multifactor GSLC contra LRGF (CLXXXVI, QUAL ya en
   XCVII/CXXXII: pivote declarado, QUAL contraste).
   Datos reales FRED/yfinance; escenarios = consulta
   de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave42.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const RC = window.PCERECGOODS_DATA, OF = window.STRUCTOFFICE_DATA,
        CL = window.CLEANPBW_DATA, ML = window.MULTIFACTOR_DATA;
  if (!RC || !OF || !CL || !ML) {
    $("rcr-intro").textContent = "No se pudieron cargar los datos de la ola 42. " +
      "Ejecuta macro/pce_recreation_detail.py, " +
      "macro/structures_office_lodging.py, " +
      "strategies/clean_energy_pbw_qcln.py y " +
      "strategies/multifactor_gslc_lrgf.py.";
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
  $("strip-pcerecgoods").textContent =
    `bienes ${fmt(RC.current.goods_total_pct, 1)}% de recreación PCE`;
  $("strip-structoffice").textContent =
    `oficina ${fmt(OF.current.office_pair_pct, 1)}% of.+aloj. · anual`;
  $("strip-cleanpbw").textContent =
    `PBW ${fmt(CL.current.pbw.cagr_pct, 1)}% vs QCLN ${fmt(CL.current.qcln.cagr_pct, 1)}% CAGR`;
  $("strip-multifactor").textContent =
    `GSLC ${fmt(ML.current.gslc.cagr_pct, 1)}% vs LRGF ${fmt(ML.current.lrgf.cagr_pct, 1)}% CAGR`;

  const rc = RC.current;
  $("rcr-intro").innerHTML =
    `Recreación PCE por dentro al ${rc.asof.slice(0, 7)} (servicios como cuota ` +
    `del PCE ya en CLXIII; total bienes+servicios calculado, declarado): ` +
    `bienes recreativos y vehículos <strong>${fmt(rc.goods_total_pct, 1)}% de la ` +
    `recreación (ratio ${fmt(rc.ratio_goods_serv, 2)}× sobre servicios, ` +
    `percentil ${fmt(rc.goods_percentile, 0)} desde 1959)</strong> contra ` +
    `servicios de recreación ${fmt(rc.serv_total_pct, 1)}%. El total es ` +
    `${fmt(rc.total_pce_pct, 1)}% del PCE; bienes son ${fmt(rc.goods_dur_pct, 1)}% ` +
    `de duraderos y servicios ${fmt(rc.serv_serv_pct, 1)}% de servicios PCE. ` +
    `I.a. bienes ${signed(rc.goods_yoy_pct, 1)}%, servicios ` +
    `${signed(rc.serv_yoy_pct, 1)}%. Forward SPY ${fmt(rc.corr_forward_spy, 2)}: ` +
    `composición, no señal.`;
  numbers("rcr-numbers", [
    ["Bienes", fmt(rc.goods_total_pct, 1) + "% recreación", ""],
    ["Servicios", fmt(rc.serv_total_pct, 1) + "% recreación", ""],
    ["Total/PCE", fmt(rc.total_pce_pct, 1) + "%", ""],
    ["Bienes/duraderos", fmt(rc.goods_dur_pct, 1) + "%", ""],
  ]);
  function pceRecGoodsRow(v) { return nearest(RC.scenario_grid, "goods_share_pct", v); }
  function renderRcScenario() {
    const r = pceRecGoodsRow(Number($("rcr-scenario").value));
    $("rcr-scenario-out").textContent = fmt(r.goods_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin trimestres SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano a 4 trimestres`;
    $("rcr-readout").textContent =
      `Bienes al ${fmt(r.goods_share_pct, 0)}% de la recreación = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre ` +
      `por publicación): el PIB real rindió mediana ` +
      `${signed(r.gdp_fwd4_median_pct, 1)}% a 4 trimestres, ${spyTxt} y hubo ` +
      `recesión en 4 trimestres el ${fmt(r.recession_share_pct, 0)}% de las ` +
      `veces (solapado). Consulta histórica, no señal.`;
    return r.gdp_fwd4_median_pct;
  }
  $("rcr-scenario").addEventListener("input", renderRcScenario);
  $("rcr-controls").addEventListener("submit", e => e.preventDefault());
  renderRcScenario();
  $("rcr-note").textContent = `1959 → ${rc.asof.slice(0, 7)} · trimestral, % de recreación PCE nominal`;
  const rcChart = makeChart($("rcr-chart"), $("rcr-tip"), $("rcr-chart-readout"), () => {
    const series = [];
    if ($("rcr-show-goods").checked) series.push({ label: "Bienes recreativos", color: "#14532d",
      width: 2.2, data: RC.series.goods, fmt: v => fmt(v, 1) + "%" });
    if ($("rcr-show-serv").checked) series.push({ label: "Servicios de recreación", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: RC.series.serv, fmt: v => fmt(v, 1) + "%" });
    if ($("rcr-show-totalpce").checked) series.push({ label: "Total/PCE", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: RC.series.totalpce, fmt: v => fmt(v, 1) + "%" });
    return { dates: RC.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["rcr-show-goods", "rcr-show-serv", "rcr-show-totalpce"].forEach(id =>
    $(id).addEventListener("change", () => rcChart.draw()));
  rcChart.draw();
  $("rcr-bucket-table").querySelector("tbody").innerHTML =
    RC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.gdp_fwd4_median_pct === null ? "—" : signed(b.gdp_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("rcr-era-table").querySelector("tbody").innerHTML =
    RC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.goods_median_pct, 1)}%</td><td>${fmt(e.serv_median_pct, 1)}%</td>` +
      `<td>${fmt(e.total_pce_median_pct, 1)}%</td><td>${fmt(e.goods_dur_median_pct, 1)}%</td>` +
      `<td>${fmt(e.ratio_median, 2)}×</td></tr>`).join("");
  $("rcr-facts").textContent =
    `Bienes ${fmt(rc.goods_bn, 0)} miles M SAAR + servicios ` +
    `${fmt(rc.serv_bn, 0)} suman ${fmt(rc.total_bn, 0)} = recreación total ` +
    `calculada (${fmt(rc.total_pce_pct, 1)}% del PCE, ${fmt(rc.total_gdp_pct, 1)}% ` +
    `del PIB). Bienes máximo ${fmt(rc.goods_max_pct, 1)}% en ` +
    `${rc.goods_max_date.slice(0, 7)}, mínimo ${fmt(rc.goods_min_pct, 1)}% en ` +
    `${rc.goods_min_date.slice(0, 7)}. Denominadores mensuales promediados al ` +
    `trimestre (PCED muerto en FRED: duraderos es PCEDG). Forward PIB ` +
    `${fmt(rc.corr_forward_gdp, 2)}. Código: macro/pce_recreation_detail.py.`;

  const of = OF.current;
  $("ofl-intro").innerHTML =
    `Estructuras por dentro, anual ${of.asof} (el detalle trimestral no ` +
    `existe en FRED: pivote declarado; manufactura/comercial en CLXIV y ` +
    `energía/minería en CLXXVI): oficina <strong>${fmt(of.office_pair_pct, 1)}% de ` +
    `oficina+alojamiento (ratio ${fmt(of.ratio_office_lodging, 2)}× sobre ` +
    `alojamiento, percentil ${fmt(of.office_percentile, 0)} desde 1929)</strong> ` +
    `contra alojamiento ${fmt(of.lodging_pair_pct, 1)}%. Oficina es ` +
    `${fmt(of.office_comm_pct, 1)}% de comercial y salud y alojamiento ` +
    `${fmt(of.lodging_other_pct, 1)}% de otras estructuras; juntos ` +
    `${fmt(of.pair_total_pct, 1)}% de estructuras. I.a. oficina ` +
    `${signed(of.office_yoy_pct, 1)}%, alojamiento ${signed(of.lodging_yoy_pct, 1)}%. ` +
    `Forward SPY ${fmt(of.corr_forward_spy, 2)}: composición, no señal.`;
  numbers("ofl-numbers", [
    ["Oficina", fmt(of.office_pair_pct, 1) + "% of.+aloj.", ""],
    ["Alojamiento", fmt(of.lodging_pair_pct, 1) + "% of.+aloj.", ""],
    ["Oficina/comercial", fmt(of.office_comm_pct, 1) + "%", ""],
    ["Juntos/estructuras", fmt(of.pair_total_pct, 1) + "%", ""],
  ]);
  function structOfficeRow(v) { return nearest(OF.scenario_grid, "office_share_pct", v); }
  function renderOfScenario() {
    const r = structOfficeRow(Number($("ofl-scenario").value));
    $("ofl-scenario-out").textContent = fmt(r.office_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("ofl-readout").textContent =
      `Oficina al ${fmt(r.office_share_pct, 0)}% de oficina+alojamiento = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces. Consulta histórica anual, no señal.`;
    return r.recession_share_pct;
  }
  $("ofl-scenario").addEventListener("input", renderOfScenario);
  $("ofl-controls").addEventListener("submit", e => e.preventDefault());
  renderOfScenario();
  $("ofl-note").textContent = `1929 → ${of.asof} · anual, % de oficina+alojamiento nominal`;
  const ofChart = makeChart($("ofl-chart"), $("ofl-tip"), $("ofl-chart-readout"), () => {
    const series = [];
    if ($("ofl-show-office").checked) series.push({ label: "Oficina", color: "#14532d",
      width: 2.2, data: OF.series.office, fmt: v => fmt(v, 1) + "%" });
    if ($("ofl-show-lodging").checked) series.push({ label: "Alojamiento", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: OF.series.lodging, fmt: v => fmt(v, 1) + "%" });
    if ($("ofl-show-officecomm").checked) series.push({ label: "Oficina/comercial", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: OF.series.officecomm, fmt: v => fmt(v, 1) + "%" });
    if ($("ofl-show-lodgingother").checked) series.push({ label: "Alojamiento/otras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: OF.series.lodgingother, fmt: v => fmt(v, 1) + "%" });
    return { dates: OF.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["ofl-show-office", "ofl-show-lodging", "ofl-show-officecomm",
   "ofl-show-lodgingother"].forEach(id =>
    $(id).addEventListener("change", () => ofChart.draw()));
  ofChart.draw();
  $("ofl-bucket-table").querySelector("tbody").innerHTML =
    OF.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("ofl-era-table").querySelector("tbody").innerHTML =
    OF.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.office_pair_median_pct, 1)}%</td><td>${fmt(e.lodging_pair_median_pct, 1)}%</td>` +
      `<td>${fmt(e.office_comm_median_pct, 1)}%</td><td>${fmt(e.lodging_other_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 1)}%</td></tr>`).join("");
  $("ofl-facts").textContent =
    `Oficina ${fmt(of.office_bn, 0)} miles M + alojamiento ` +
    `${fmt(of.lodging_bn, 0)} suman ${fmt(of.pair_bn, 0)}; comercial y salud ` +
    `${fmt(of.comm_bn, 0)} (${fmt(of.comm_total_pct, 1)}% de estructuras) y otras ` +
    `${fmt(of.other_bn, 0)} (${fmt(of.other_total_pct, 1)}%) sobre total ` +
    `${fmt(of.total_bn, 0)}. Oficina máximo ${fmt(of.office_max_pct, 1)}% de ` +
    `oficina+alojamiento en ${of.office_max_year}, mínimo ` +
    `${fmt(of.office_min_pct, 1)}% en ${of.office_min_year}. ` +
    `Código: macro/structures_office_lodging.py.`;

  const cl = CL.current;
  $("cln-intro").innerHTML =
    `Energía limpia con GFC en el común, desde ${cl.start.slice(0, 4)} ` +
    `(TAN solar e ICLN ya en LXI: pivote declarado a PBW contra QCLN, ICLN ` +
    `solo contraste en bloque propio): PBW <strong>${fmt(cl.pbw.multiple, 2)}×, CAGR ` +
    `${fmt(cl.pbw.cagr_pct, 1)}%</strong> con vol ${fmt(cl.pbw.vol_pct, 0)}% y DD ` +
    `mensual ${fmt(cl.pbw.max_dd_monthly_pct, 0)}%; QCLN ${fmt(cl.qcln.multiple, 2)}×, ` +
    `${fmt(cl.qcln.cagr_pct, 1)}% con vol ${fmt(cl.qcln.vol_pct, 0)}%; SPY ` +
    `(contraste) ${fmt(cl.spy.cagr_pct, 1)}% e ICLN propio ${fmt(cl.icln_own.cagr_pct, 1)}% (desde ${cl.icln_own_start.slice(0, 7)}). ` +
    `Corr. PBW-QCLN ${fmt(cl.corr_pbw_qcln, 2)}, betas a SPY ` +
    `${fmt(cl.beta_pbw_spy, 2)}/${fmt(cl.beta_qcln_spy, 2)}: limpia con beta, no ` +
    `defensiva. Comisiones declaradas PBW 0,63% y QCLN 0,59% ` +
    `(PBW propio desde ${cl.pbw_own_start.slice(0, 7)}).`;
  numbers("cln-numbers", [
    ["PBW CAGR", fmt(cl.pbw.cagr_pct, 1) + "%", cls(cl.pbw.cagr_pct)],
    ["QCLN CAGR", fmt(cl.qcln.cagr_pct, 1) + "%", cls(cl.qcln.cagr_pct)],
    ["Corr. PBW-QCLN", fmt(cl.corr_pbw_qcln, 2), ""],
    ["DD mensual PBW", fmt(cl.pbw.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function cleanPbwRow(w) { return nearest(CL.scenario_grid, "weight_pbw_pct", w); }
  function renderClScenario() {
    const r = cleanPbwRow(Number($("cln-scenario").value));
    $("cln-scenario-out").textContent = fmt(r.weight_pbw_pct, 0) + "%";
    $("cln-readout").textContent =
      `Mezcla ${fmt(r.weight_pbw_pct, 0)}% PBW / ${fmt(100 - r.weight_pbw_pct, 0)}% QCLN ` +
      `rebalanceada cada mes desde ${cl.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(cl.corr_pbw_qcln, 2)} mezclar reparte el envoltorio limpio: ` +
      `historia desde 2007, GFC dentro.`;
    return r.cagr_pct;
  }
  $("cln-scenario").addEventListener("input", renderClScenario);
  $("cln-controls").addEventListener("submit", e => e.preventDefault());
  renderClScenario();
  $("cln-note").textContent = `${cl.start.slice(0, 4)} → ${cl.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const clChart = makeChart($("cln-chart"), $("cln-tip"), $("cln-chart-readout"), () => {
    const series = [];
    if ($("cln-show-pbw").checked) series.push({ label: "PBW WilderHill limpia", color: "#14532d",
      width: 2.2, data: CL.series.pbw, fmt: v => fmt(v, 2) + "×" });
    if ($("cln-show-qcln").checked) series.push({ label: "QCLN Clean Edge", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: CL.series.qcln, fmt: v => fmt(v, 2) + "×" });
    if ($("cln-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: CL.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: CL.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["cln-show-pbw", "cln-show-qcln", "cln-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => clChart.draw()));
  clChart.draw();
  $("cln-asset-table").querySelector("tbody").innerHTML =
    CL.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("cln-era-table").querySelector("tbody").innerHTML =
    CL.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.pbw_pct)}">${signed(e.pbw_pct, 0)}%</td>` +
      `<td class="${cls(e.qcln_pct)}">${signed(e.qcln_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_pbw_spy, 2)}</td><td>${fmt(e.beta_qcln_spy, 2)}</td></tr>`).join("");
  $("cln-facts").textContent =
    `PBW en su propio bloque desde ${cl.pbw_own_start.slice(0, 7)}: ` +
    `${fmt(cl.pbw_own.multiple, 2)}×, CAGR ${fmt(cl.pbw_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(cl.pbw_own.max_dd_monthly_pct, 0)}% con GFC entera (no comparable); SPY propio desde ` +
    `${cl.spyown_own_start.slice(0, 7)}: CAGR ${fmt(cl.spyown_own.cagr_pct, 1)}%. Beta ` +
    `rodante PBW a SPY ${fmt(cl.beta_roll36, 2)} (mediana ${fmt(cl.beta_roll36_median, 2)}); ` +
    `exceso PBW/QCLN a 36 meses ${signed(cl.excess36_pct, 1)}%. Yield de distribución PBW ` +
    `${fmt(cl.pbw_dist_yield_pct, 1)}% y QCLN ${fmt(cl.qcln_dist_yield_pct, 1)}% (TTM, no ` +
    `SEC); crecimiento 2015–2025 ${fmt(cl.pbw_dist_growth_pct, 1)}% contra ` +
    `${fmt(cl.qcln_dist_growth_pct, 1)}%. ` +
    `Código: strategies/clean_energy_pbw_qcln.py.`;

  const ml = ML.current;
  $("mlt-intro").innerHTML =
    `Multifactor sin GFC, desde ${ml.start.slice(0, 4)} (QUAL calidad ya en ` +
    `XCVII/CXXXII: pivote declarado a GSLC contra LRGF, QUAL solo contraste): ` +
    `GSLC (ActiveBeta) rindió <strong>${fmt(ml.gslc.multiple, 1)}×, CAGR ` +
    `${fmt(ml.gslc.cagr_pct, 1)}%</strong> con vol ${fmt(ml.gslc.vol_pct, 1)}%; LRGF ` +
    `(Edge multifactor) ${fmt(ml.lrgf.multiple, 1)}×, ${fmt(ml.lrgf.cagr_pct, 1)}% con ` +
    `vol ${fmt(ml.lrgf.vol_pct, 1)}%; SPY (contraste) ${fmt(ml.spy.cagr_pct, 1)}% y ` +
    `QUAL ${fmt(ml.qual.cagr_pct, 1)}%. Betas a SPY ` +
    `${fmt(ml.beta_gslc_spy, 2)}/${fmt(ml.beta_lrgf_spy, 2)}, corr. GSLC-LRGF ` +
    `${fmt(ml.corr_gslc_lrgf, 2)}: multifactor es beta con tilts. ` +
    `Comisiones declaradas GSLC 0,09% y LRGF 0,08%.`;
  numbers("mlt-numbers", [
    ["GSLC CAGR", fmt(ml.gslc.cagr_pct, 1) + "%", cls(ml.gslc.cagr_pct)],
    ["LRGF CAGR", fmt(ml.lrgf.cagr_pct, 1) + "%", cls(ml.lrgf.cagr_pct)],
    ["Corr. GSLC-LRGF", fmt(ml.corr_gslc_lrgf, 2), ""],
    ["Vol diferencia", fmt(ml.tracking_te_pct, 2) + "%", ""],
  ]);
  function multifactorRow(w) { return nearest(ML.scenario_grid, "weight_gslc_pct", w); }
  function renderMlScenario() {
    const r = multifactorRow(Number($("mlt-scenario").value));
    $("mlt-scenario-out").textContent = fmt(r.weight_gslc_pct, 0) + "%";
    $("mlt-readout").textContent =
      `Mezcla ${fmt(r.weight_gslc_pct, 0)}% GSLC / ${fmt(100 - r.weight_gslc_pct, 0)}% LRGF ` +
      `rebalanceada cada mes desde ${ml.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(ml.corr_gslc_lrgf, 2)} mezclar reparte el envoltorio multifactor: ` +
      `común sin GFC.`;
    return r.cagr_pct;
  }
  $("mlt-scenario").addEventListener("input", renderMlScenario);
  $("mlt-controls").addEventListener("submit", e => e.preventDefault());
  renderMlScenario();
  $("mlt-note").textContent = `${ml.start.slice(0, 4)} → ${ml.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const mlChart = makeChart($("mlt-chart"), $("mlt-tip"), $("mlt-chart-readout"), () => {
    const series = [];
    if ($("mlt-show-gslc").checked) series.push({ label: "GSLC ActiveBeta", color: "#14532d",
      width: 2.2, data: ML.series.gslc, fmt: v => fmt(v, 2) + "×" });
    if ($("mlt-show-lrgf").checked) series.push({ label: "LRGF Edge multifactor", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: ML.series.lrgf, fmt: v => fmt(v, 2) + "×" });
    if ($("mlt-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: ML.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: ML.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["mlt-show-gslc", "mlt-show-lrgf", "mlt-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => mlChart.draw()));
  mlChart.draw();
  $("mlt-asset-table").querySelector("tbody").innerHTML =
    ML.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("mlt-era-table").querySelector("tbody").innerHTML =
    ML.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.gslc_pct)}">${signed(e.gslc_pct, 0)}%</td>` +
      `<td class="${cls(e.lrgf_pct)}">${signed(e.lrgf_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_gslc_spy, 2)}</td><td>${fmt(e.beta_lrgf_spy, 2)}</td></tr>`).join("");
  $("mlt-facts").textContent =
    `LRGF en su propio bloque desde ${ml.lrgf_own_start.slice(0, 7)}: ` +
    `${fmt(ml.lrgf_own.multiple, 1)}×, CAGR ${fmt(ml.lrgf_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(ml.lrgf_own.max_dd_monthly_pct, 0)}% sin GFC (no comparable); SPY propio desde ` +
    `${ml.spyown_own_start.slice(0, 7)}: CAGR ${fmt(ml.spyown_own.cagr_pct, 1)}%. Diferencia ` +
    `mensual GSLC−LRGF mediana ${signed(ml.tracking_diff_median_pp, 2)} pp, volatilidad de la ` +
    `diferencia anualizada ${fmt(ml.tracking_te_pct, 2)}% y GSLC ganó el ` +
    `${fmt(ml.gslc_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(ml.excess36_pct, 1)}%. Crecimiento de distribución 2016–2025 GSLC ` +
    `${fmt(ml.gslc_dist_growth_pct, 1)}% contra LRGF ${fmt(ml.lrgf_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). ` +
    `Código: strategies/multifactor_gslc_lrgf.py.`;

  window.FA_WAVE42 = { pceRecGoodsRow, structOfficeRow, cleanPbwRow,
                       multifactorRow };
})();
