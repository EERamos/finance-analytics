"use strict";
/* Finance Analytics ola 41 — transporte PCE vehículo
   contra público anual (CLXXIX, detalle trimestral
   inexistente en FRED: pivote declarado, total en
   CLXIII), IP originals de entretenimiento directo
   Y020 (CLXXX, en CLXVIII era residuo), agua PHO
   contra FIW (CLXXXI, XLU contraste) y momentum QMOM
   contra SPMO (CLXXXII, MTUM ya titular en XCVII y
   VMOT muerto en Yahoo: pivote declarado, MTUM
   contraste). Datos reales FRED/yfinance; escenarios
   = consulta de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave41.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const TR = window.PCETRANSPORT_DATA, IO = window.IPORIGINALS_DATA,
        WA = window.WATER_DATA, MM = window.MOMENTUMQ_DATA;
  if (!TR || !IO || !WA || !MM) {
    $("trn-intro").textContent = "No se pudieron cargar los datos de la ola 41. " +
      "Ejecuta macro/pce_transport_detail.py, " +
      "macro/ip_originals_detail.py, " +
      "strategies/water_pho_fiw.py y " +
      "strategies/momentum_qmom_spmo.py.";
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
  $("strip-pcetransport").textContent =
    `vehículo ${fmt(TR.current.vehicle_total_pct, 1)}% del transporte · anual`;
  $("strip-iporiginals").textContent =
    `originals ${fmt(IO.current.orig_iptot_pct, 1)}% de IP · mínimo`;
  $("strip-water").textContent =
    `PHO ${fmt(WA.current.pho.cagr_pct, 1)}% vs FIW ${fmt(WA.current.fiw.cagr_pct, 1)}% CAGR`;
  $("strip-momentumq").textContent =
    `QMOM ${fmt(MM.current.qmom.cagr_pct, 1)}% vs SPMO ${fmt(MM.current.spmo.cagr_pct, 1)}% CAGR`;

  const tr = TR.current;
  $("trn-intro").innerHTML =
    `Transporte PCE por dentro, anual ${tr.asof} (el detalle trimestral no ` +
    `existe en FRED: pivote declarado; total trimestral ya en CLXIII): ` +
    `servicios de vehículo <strong>${fmt(tr.vehicle_total_pct, 1)}% del ` +
    `transporte (ratio ${fmt(tr.ratio_vehicle_public, 2)}× sobre público, ` +
    `percentil ${fmt(tr.vehicle_percentile, 0)} desde 1929)</strong> contra ` +
    `transporte público ${fmt(tr.public_total_pct, 1)}%; mantenimiento es ` +
    `${fmt(tr.maint_vehicle_pct, 0)}% de vehículo y aéreo ` +
    `${fmt(tr.air_public_pct, 0)}% de público. El total es ` +
    `${fmt(tr.total_pce_pct, 1)}% del PCE. I.a. vehículo ` +
    `${signed(tr.vehicle_yoy_pct, 1)}%, público ${signed(tr.public_yoy_pct, 1)}%. ` +
    `Forward SPY ${fmt(tr.corr_forward_spy, 2)}: composición, no señal.`;
  numbers("trn-numbers", [
    ["Vehículo", fmt(tr.vehicle_total_pct, 1) + "% transporte", ""],
    ["Público", fmt(tr.public_total_pct, 1) + "% transporte", ""],
    ["Mantenimiento/vehículo", fmt(tr.maint_vehicle_pct, 1) + "%", ""],
    ["Total/PCE", fmt(tr.total_pce_pct, 1) + "%", ""],
  ]);
  function pceTransportRow(v) { return nearest(TR.scenario_grid, "vehicle_share_pct", v); }
  function renderTrScenario() {
    const r = pceTransportRow(Number($("trn-scenario").value));
    $("trn-scenario-out").textContent = fmt(r.vehicle_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("trn-readout").textContent =
      `Vehículo al ${fmt(r.vehicle_share_pct, 0)}% del transporte = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces. El régimen >70% es un solo año (2020): ` +
      `consulta histórica anual, no señal.`;
    return r.recession_share_pct;
  }
  $("trn-scenario").addEventListener("input", renderTrScenario);
  $("trn-controls").addEventListener("submit", e => e.preventDefault());
  renderTrScenario();
  $("trn-note").textContent = `1929 → ${tr.asof} · anual, % del transporte PCE nominal`;
  const trChart = makeChart($("trn-chart"), $("trn-tip"), $("trn-chart-readout"), () => {
    const series = [];
    if ($("trn-show-vehicle").checked) series.push({ label: "Servicios de vehículo", color: "#14532d",
      width: 2.2, data: TR.series.vehicle, fmt: v => fmt(v, 1) + "%" });
    if ($("trn-show-public").checked) series.push({ label: "Transporte público", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: TR.series.public, fmt: v => fmt(v, 1) + "%" });
    if ($("trn-show-maint").checked) series.push({ label: "Mantenimiento", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: TR.series.maint, fmt: v => fmt(v, 1) + "%" });
    if ($("trn-show-air").checked) series.push({ label: "Aéreo", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: TR.series.air, fmt: v => fmt(v, 1) + "%" });
    return { dates: TR.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["trn-show-vehicle", "trn-show-public", "trn-show-maint",
   "trn-show-air"].forEach(id =>
    $(id).addEventListener("change", () => trChart.draw()));
  trChart.draw();
  $("trn-bucket-table").querySelector("tbody").innerHTML =
    TR.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("trn-era-table").querySelector("tbody").innerHTML =
    TR.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.vehicle_median_pct, 1)}%</td><td>${fmt(e.public_median_pct, 1)}%</td>` +
      `<td>${fmt(e.maint_median_pct, 1)}%</td><td>${fmt(e.air_median_pct, 1)}%</td>` +
      `<td>${e.total_pce_median_pct === null ? "—" : fmt(e.total_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("trn-facts").textContent =
    `Vehículo ${fmt(tr.vehicle_bn, 0)} miles M (mantenimiento ` +
    `${fmt(tr.maint_bn, 0)} + otros ${fmt(tr.other_v_bn, 0)} = ` +
    `${fmt(tr.vehicle_parts_sum_bn, 0)}) + público ${fmt(tr.public_bn, 0)} ` +
    `(aéreo ${fmt(tr.air_bn, 0)}, terrestre ${fmt(tr.ground_bn, 0)}, agua ` +
    `residuo ${fmt(tr.water_bn, 0)}) suman ${fmt(tr.parts_sum_bn, 0)} = total ` +
    `${fmt(tr.total_bn, 0)} (${fmt(tr.total_serv_pct, 1)}% de servicios PCE). ` +
    `Vehículo máximo ${fmt(tr.vehicle_max_pct, 1)}% en ${tr.vehicle_max_year} ` +
    `(COVID: el público se hundió), mínimo ${fmt(tr.vehicle_min_pct, 1)}% en ` +
    `${tr.vehicle_min_year}. Denominadores mensuales promediados al año. ` +
    `Código: macro/pce_transport_detail.py.`;

  const io = IO.current;
  $("ipo-intro").innerHTML =
    `IP por dentro con originals directo (Y020; en CLXVIII era residuo), al ` +
    `${io.asof.slice(0, 7)}: originals de entretenimiento ` +
    `<strong>${fmt(io.orig_iptot_pct, 1)}% de la IP, mínimo de la serie ` +
    `(percentil ${fmt(io.orig_percentile, 0)} desde 1959, ratio ` +
    `${fmt(io.ratio_orig_soft, 2)}× sobre software)</strong>; software ` +
    `${fmt(io.soft_iptot_pct, 1)}% e I+D ${fmt(io.rd_iptot_pct, 1)}% ` +
    `(software/I+D ya en CLXVIII). I.a. originals ${signed(io.orig_yoy_pct, 1)}%, ` +
    `software ${signed(io.soft_yoy_pct, 1)}%, I+D ${signed(io.rd_yoy_pct, 1)}%. ` +
    `Forward SPY ${fmt(io.corr_forward_spy, 2)}: composición, no señal.`;
  numbers("ipo-numbers", [
    ["Originals", fmt(io.orig_iptot_pct, 1) + "% IP", ""],
    ["Software", fmt(io.soft_iptot_pct, 1) + "% IP", ""],
    ["I+D", fmt(io.rd_iptot_pct, 1) + "% IP", ""],
    ["IP/PIB", fmt(io.iptot_gdp_pct, 1) + "%", ""],
  ]);
  function ipOriginalsRow(v) { return nearest(IO.scenario_grid, "orig_share_pct", v); }
  function renderIoScenario() {
    const r = ipOriginalsRow(Number($("ipo-scenario").value));
    $("ipo-scenario-out").textContent = fmt(r.orig_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin trimestres SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano a 4 trimestres`;
    $("ipo-readout").textContent =
      `Originals al ${fmt(r.orig_share_pct, 0)}% de la IP = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre ` +
      `por publicación): el PIB real rindió mediana ` +
      `${signed(r.gdp_fwd4_median_pct, 1)}% a 4 trimestres, ${spyTxt} y hubo ` +
      `recesión en 4 trimestres el ${fmt(r.recession_share_pct, 0)}% de las ` +
      `veces (solapado). La cuota cayó con el software: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("ipo-scenario").addEventListener("input", renderIoScenario);
  $("ipo-controls").addEventListener("submit", e => e.preventDefault());
  renderIoScenario();
  $("ipo-note").textContent = `1959 → ${io.asof.slice(0, 7)} · trimestral, % de IP nominal`;
  const ioChart = makeChart($("ipo-chart"), $("ipo-tip"), $("ipo-chart-readout"), () => {
    const series = [];
    if ($("ipo-show-orig").checked) series.push({ label: "Originals entretenimiento", color: "#14532d",
      width: 2.2, data: IO.series.orig, fmt: v => fmt(v, 1) + "%" });
    if ($("ipo-show-soft").checked) series.push({ label: "Software", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: IO.series.soft, fmt: v => fmt(v, 1) + "%" });
    if ($("ipo-show-rd").checked) series.push({ label: "I+D", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: IO.series.rd, fmt: v => fmt(v, 1) + "%" });
    return { dates: IO.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["ipo-show-orig", "ipo-show-soft", "ipo-show-rd"].forEach(id =>
    $(id).addEventListener("change", () => ioChart.draw()));
  ioChart.draw();
  $("ipo-bucket-table").querySelector("tbody").innerHTML =
    IO.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.gdp_fwd4_median_pct === null ? "—" : signed(b.gdp_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("ipo-era-table").querySelector("tbody").innerHTML =
    IO.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.orig_iptot_median_pct, 1)}%</td><td>${fmt(e.soft_iptot_median_pct, 1)}%</td>` +
      `<td>${fmt(e.rd_iptot_median_pct, 1)}%</td><td>${fmt(e.orig_gdp_median_pct, 2)}%</td>` +
      `<td>${fmt(e.ratio_median, 2)}×</td></tr>`).join("");
  $("ipo-facts").textContent =
    `Originals ${fmt(io.orig_bn, 0)} miles M SAAR + software ` +
    `${fmt(io.soft_bn, 0)} + I+D ${fmt(io.rd_bn, 0)} suman ` +
    `${fmt(io.parts_sum_bn, 0)} = IP ${fmt(io.iptot_bn, 0)} ` +
    `(${fmt(io.iptot_gdp_pct, 1)}% del PIB; originals ` +
    `${fmt(io.orig_gdp_pct, 2)}% del PIB). Originals máximo ` +
    `${fmt(io.orig_max_pct, 1)}% de IP en ${io.orig_max_date.slice(0, 7)}, ` +
    `mínimo ${fmt(io.orig_min_pct, 1)}% al corte. Forward PIB ` +
    `${fmt(io.corr_forward_gdp, 2)}. Código: macro/ip_originals_detail.py.`;

  const wa = WA.current;
  $("wat-intro").innerHTML =
    `Agua cotizada con GFC en el común, desde ${wa.start.slice(0, 4)}: PHO ` +
    `<strong>${fmt(wa.pho.multiple, 2)}×, CAGR ${fmt(wa.pho.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(wa.pho.vol_pct, 0)}% y DD mensual ${fmt(wa.pho.max_dd_monthly_pct, 0)}%; ` +
    `FIW ${fmt(wa.fiw.multiple, 2)}×, ${fmt(wa.fiw.cagr_pct, 1)}% con vol ` +
    `${fmt(wa.fiw.vol_pct, 0)}%; SPY (contraste) ${fmt(wa.spy.cagr_pct, 1)}% y XLU ` +
    `${fmt(wa.xlu.cagr_pct, 1)}%. Corr. PHO-FIW ${fmt(wa.corr_pho_fiw, 2)}, betas a SPY ` +
    `${fmt(wa.beta_pho_spy, 2)}/${fmt(wa.beta_fiw_spy, 2)}: agua con beta, no ` +
    `utility defensiva. Comisiones declaradas PHO 0,59% y FIW 0,50% ` +
    `(PHO propio desde ${wa.pho_own_start.slice(0, 7)}). XLU ya en XVI, solo contraste.`;
  numbers("wat-numbers", [
    ["PHO CAGR", fmt(wa.pho.cagr_pct, 1) + "%", cls(wa.pho.cagr_pct)],
    ["FIW CAGR", fmt(wa.fiw.cagr_pct, 1) + "%", cls(wa.fiw.cagr_pct)],
    ["Corr. PHO-FIW", fmt(wa.corr_pho_fiw, 2), ""],
    ["DD mensual PHO", fmt(wa.pho.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function waterRow(w) { return nearest(WA.scenario_grid, "weight_pho_pct", w); }
  function renderWaScenario() {
    const r = waterRow(Number($("wat-scenario").value));
    $("wat-scenario-out").textContent = fmt(r.weight_pho_pct, 0) + "%";
    $("wat-readout").textContent =
      `Mezcla ${fmt(r.weight_pho_pct, 0)}% PHO / ${fmt(100 - r.weight_pho_pct, 0)}% FIW ` +
      `rebalanceada cada mes desde ${wa.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(wa.corr_pho_fiw, 2)} mezclar reparte el envoltorio, no el agua: ` +
      `historia desde 2007, GFC dentro.`;
    return r.cagr_pct;
  }
  $("wat-scenario").addEventListener("input", renderWaScenario);
  $("wat-controls").addEventListener("submit", e => e.preventDefault());
  renderWaScenario();
  $("wat-note").textContent = `${wa.start.slice(0, 4)} → ${wa.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const waChart = makeChart($("wat-chart"), $("wat-tip"), $("wat-chart-readout"), () => {
    const series = [];
    if ($("wat-show-pho").checked) series.push({ label: "PHO agua Invesco", color: "#14532d",
      width: 2.2, data: WA.series.pho, fmt: v => fmt(v, 2) + "×" });
    if ($("wat-show-fiw").checked) series.push({ label: "FIW agua First Trust", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: WA.series.fiw, fmt: v => fmt(v, 2) + "×" });
    if ($("wat-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: WA.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: WA.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["wat-show-pho", "wat-show-fiw", "wat-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => waChart.draw()));
  waChart.draw();
  $("wat-asset-table").querySelector("tbody").innerHTML =
    WA.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("wat-era-table").querySelector("tbody").innerHTML =
    WA.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.pho_pct)}">${signed(e.pho_pct, 0)}%</td>` +
      `<td class="${cls(e.fiw_pct)}">${signed(e.fiw_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_pho_spy, 2)}</td><td>${fmt(e.beta_fiw_spy, 2)}</td></tr>`).join("");
  $("wat-facts").textContent =
    `PHO en su propio bloque desde ${wa.pho_own_start.slice(0, 7)}: ` +
    `${fmt(wa.pho_own.multiple, 2)}×, CAGR ${fmt(wa.pho_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(wa.pho_own.max_dd_monthly_pct, 0)}% con GFC entera (no comparable); SPY propio desde ` +
    `${wa.spyown_own_start.slice(0, 7)}: CAGR ${fmt(wa.spyown_own.cagr_pct, 1)}%. Beta ` +
    `rodante PHO a SPY ${fmt(wa.beta_roll36, 2)} (mediana ${fmt(wa.beta_roll36_median, 2)}); ` +
    `exceso PHO/FIW a 36 meses ${signed(wa.excess36_pct, 1)}%. Yield de distribución PHO ` +
    `${fmt(wa.pho_dist_yield_pct, 1)}% y FIW ${fmt(wa.fiw_dist_yield_pct, 1)}% (TTM, no ` +
    `SEC); crecimiento 2015–2025 ${fmt(wa.pho_dist_growth_pct, 1)}% contra ` +
    `${fmt(wa.fiw_dist_growth_pct, 1)}%. ` +
    `Código: strategies/water_pho_fiw.py.`;

  const mm = MM.current;
  $("mmq-intro").innerHTML =
    `Momentum sin GFC, desde ${mm.start.slice(0, 4)}: QMOM (cuantitativo) rindió ` +
    `<strong>${fmt(mm.qmom.multiple, 1)}×, CAGR ${fmt(mm.qmom.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(mm.qmom.vol_pct, 1)}%; SPMO (S&P 500 momentum) ${fmt(mm.spmo.multiple, 1)}×, ` +
    `${fmt(mm.spmo.cagr_pct, 1)}% con vol ${fmt(mm.spmo.vol_pct, 1)}%; SPY (contraste) ` +
    `${fmt(mm.spy.cagr_pct, 1)}% y MTUM ${fmt(mm.mtum.cagr_pct, 1)}%. Betas a SPY ` +
    `${fmt(mm.beta_qmom_spy, 2)}/${fmt(mm.beta_spmo_spy, 2)}, corr. QMOM-SPMO ` +
    `${fmt(mm.corr_qmom_spmo, 2)}: el envoltorio manda. ` +
    `Comisiones declaradas QMOM 0,28% y SPMO 0,13%. MTUM ya titular en XCVII ` +
    `y VMOT muerto en Yahoo: pivote declarado.`;
  numbers("mmq-numbers", [
    ["QMOM CAGR", fmt(mm.qmom.cagr_pct, 1) + "%", cls(mm.qmom.cagr_pct)],
    ["SPMO CAGR", fmt(mm.spmo.cagr_pct, 1) + "%", cls(mm.spmo.cagr_pct)],
    ["Corr. QMOM-SPMO", fmt(mm.corr_qmom_spmo, 2), ""],
    ["Vol diferencia", fmt(mm.tracking_te_pct, 2) + "%", ""],
  ]);
  function momentumQRow(w) { return nearest(MM.scenario_grid, "weight_qmom_pct", w); }
  function renderMmScenario() {
    const r = momentumQRow(Number($("mmq-scenario").value));
    $("mmq-scenario-out").textContent = fmt(r.weight_qmom_pct, 0) + "%";
    $("mmq-readout").textContent =
      `Mezcla ${fmt(r.weight_qmom_pct, 0)}% QMOM / ${fmt(100 - r.weight_qmom_pct, 0)}% SPMO ` +
      `rebalanceada cada mes desde ${mm.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(mm.corr_qmom_spmo, 2)} mezclar reparte el envoltorio momentum: ` +
      `común sin GFC.`;
    return r.cagr_pct;
  }
  $("mmq-scenario").addEventListener("input", renderMmScenario);
  $("mmq-controls").addEventListener("submit", e => e.preventDefault());
  renderMmScenario();
  $("mmq-note").textContent = `${mm.start.slice(0, 4)} → ${mm.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const mmChart = makeChart($("mmq-chart"), $("mmq-tip"), $("mmq-chart-readout"), () => {
    const series = [];
    if ($("mmq-show-qmom").checked) series.push({ label: "QMOM momentum cuantitativo", color: "#14532d",
      width: 2.2, data: MM.series.qmom, fmt: v => fmt(v, 2) + "×" });
    if ($("mmq-show-spmo").checked) series.push({ label: "SPMO S&P 500 momentum", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: MM.series.spmo, fmt: v => fmt(v, 2) + "×" });
    if ($("mmq-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: MM.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: MM.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["mmq-show-qmom", "mmq-show-spmo", "mmq-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => mmChart.draw()));
  mmChart.draw();
  $("mmq-asset-table").querySelector("tbody").innerHTML =
    MM.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("mmq-era-table").querySelector("tbody").innerHTML =
    MM.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.qmom_pct)}">${signed(e.qmom_pct, 0)}%</td>` +
      `<td class="${cls(e.spmo_pct)}">${signed(e.spmo_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_qmom_spy, 2)}</td><td>${fmt(e.beta_spmo_spy, 2)}</td></tr>`).join("");
  $("mmq-facts").textContent =
    `SPMO en su propio bloque desde ${mm.spmo_own_start.slice(0, 7)}: ` +
    `${fmt(mm.spmo_own.multiple, 1)}×, CAGR ${fmt(mm.spmo_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(mm.spmo_own.max_dd_monthly_pct, 0)}% sin GFC (no comparable); SPY propio desde ` +
    `${mm.spyown_own_start.slice(0, 7)}: CAGR ${fmt(mm.spyown_own.cagr_pct, 1)}%. Diferencia ` +
    `mensual QMOM−SPMO mediana ${signed(mm.tracking_diff_median_pp, 2)} pp, volatilidad de la ` +
    `diferencia anualizada ${fmt(mm.tracking_te_pct, 2)}% y QMOM ganó el ` +
    `${fmt(mm.qmom_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(mm.excess36_pct, 1)}%. Crecimiento de distribución 2022–2025 QMOM ` +
    `${fmt(mm.qmom_dist_growth_pct, 1)}% contra SPMO ${fmt(mm.spmo_dist_growth_pct, 1)}% ` +
    `(QMOM irregular, casi cero en 2019; yield TTM, no SEC). ` +
    `Código: strategies/momentum_qmom_spmo.py.`;

  window.FA_WAVE41 = { pceTransportRow, ipOriginalsRow, waterRow,
                       momentumQRow };
})();
