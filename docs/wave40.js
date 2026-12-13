"use strict";
/* Finance Analytics ola 40 — vivienda PCE propietario
   imputado contra inquilino anual (CLXXV, detalle
   trimestral inexistente en FRED: pivote declarado,
   total en CLV), estructuras energía+comunicaciones
   contra minería (CLXXVI, manufactura/comercial en
   CLXIV), madera global WOOD contra CUT (CLXXVII,
   XLB contraste) y shareholder yield SYLD contra FYLD
   (CLXXVIII, PKW ya titular en XX y TTAC muerto en
   Yahoo: pivote declarado, EFA contraste). Datos
   reales FRED/yfinance; escenarios = consulta de
   tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave40.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PR = window.PCEHOUSING_DATA, ES = window.STRUCTPOWER_DATA,
        RB = window.TIMBER_DATA, DV = window.SHAREHOLDERYIELD_DATA;
  if (!PR || !ES || !RB || !DV) {
    $("hsg-intro").textContent = "No se pudieron cargar los datos de la ola 40. " +
      "Ejecuta macro/pce_housing_detail.py, " +
      "macro/structures_power_mining.py, " +
      "strategies/timber_wood_cut.py y " +
      "strategies/shareholder_yield_syld_fyld.py.";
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
  $("strip-pcehousing").textContent =
    `propietario ${fmt(PR.current.owner_total_pct, 1)}% del total · anual`;
  $("strip-structpower").textContent =
    `energía ${fmt(ES.current.power_struct_pct, 1)}% de estructuras · minería ${fmt(ES.current.mining_struct_pct, 1)}%`;
  $("strip-timber").textContent =
    `WOOD ${fmt(RB.current.wood.cagr_pct, 1)}% vs CUT ${fmt(RB.current.cut.cagr_pct, 1)}% CAGR`;
  $("strip-shareholderyield").textContent =
    `SYLD ${fmt(DV.current.syld.cagr_pct, 1)}% vs FYLD ${fmt(DV.current.fyld.cagr_pct, 1)}% CAGR`;

  const pr = PR.current;
  $("hsg-intro").innerHTML =
    `Vivienda PCE por dentro, anual ${pr.asof} (el detalle trimestral no ` +
    `existe en FRED: pivote declarado; total trimestral ya en CLV): ` +
    `propietario imputado <strong>${fmt(pr.owner_total_pct, 1)}% de ` +
    `vivienda+suministros, ${fmt(pr.owner_ownertenant_pct, 1)}% de ` +
    `propietario+inquilino (ratio ${fmt(pr.ratio_owner_tenant, 2)}×, ` +
    `percentil ${fmt(pr.owner_percentile, 0)} desde 1929)</strong> contra ` +
    `inquilino ${fmt(pr.tenant_total_pct, 1)}% y suministros ` +
    `${fmt(pr.util_total_pct, 1)}% (electricidad ${fmt(pr.elec_util_pct, 0)}% ` +
    `de suministros); el total es ${fmt(pr.total_pce_pct, 1)}% del PCE. ` +
    `El alquiler imputado no es caja que nadie pague. I.a. propietario ` +
    `${signed(pr.owner_yoy_pct, 1)}%, inquilino ${signed(pr.tenant_yoy_pct, 1)}%, ` +
    `suministros ${signed(pr.util_yoy_pct, 1)}%. Forward SPY ` +
    `${fmt(pr.corr_forward_spy, 2)}: composición, no señal.`;
  numbers("hsg-numbers", [
    ["Propietario imputado", fmt(pr.owner_total_pct, 1) + "% total", ""],
    ["Inquilino", fmt(pr.tenant_total_pct, 1) + "% total", ""],
    ["Suministros", fmt(pr.util_total_pct, 1) + "% total", ""],
    ["Total/PCE", fmt(pr.total_pce_pct, 1) + "%", ""],
  ]);
  function pceHousingRow(v) { return nearest(PR.scenario_grid, "owner_share_pct", v); }
  function renderPrScenario() {
    const r = pceHousingRow(Number($("hsg-scenario").value));
    $("hsg-scenario-out").textContent = fmt(r.owner_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("hsg-readout").textContent =
      `Propietario al ${fmt(r.owner_share_pct, 0)}% de propietario+inquilino = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces. La cuota subió con la propiedad de vivienda: ` +
      `consulta histórica anual.`;
    return r.recession_share_pct;
  }
  $("hsg-scenario").addEventListener("input", renderPrScenario);
  $("hsg-controls").addEventListener("submit", e => e.preventDefault());
  renderPrScenario();
  $("hsg-note").textContent = `1929 → ${pr.asof} · anual, % de vivienda+suministros PCE nominal`;
  const prChart = makeChart($("hsg-chart"), $("hsg-tip"), $("hsg-chart-readout"), () => {
    const series = [];
    if ($("hsg-show-owner").checked) series.push({ label: "Propietario imputado", color: "#14532d",
      width: 2.2, data: PR.series.owner, fmt: v => fmt(v, 1) + "%" });
    if ($("hsg-show-tenant").checked) series.push({ label: "Inquilino", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PR.series.tenant, fmt: v => fmt(v, 1) + "%" });
    if ($("hsg-show-util").checked) series.push({ label: "Suministros", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PR.series.util, fmt: v => fmt(v, 1) + "%" });
    return { dates: PR.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["hsg-show-owner", "hsg-show-tenant", "hsg-show-util"].forEach(id =>
    $(id).addEventListener("change", () => prChart.draw()));
  prChart.draw();
  $("hsg-bucket-table").querySelector("tbody").innerHTML =
    PR.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("hsg-era-table").querySelector("tbody").innerHTML =
    PR.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.owner_median_pct, 1)}%</td><td>${fmt(e.tenant_median_pct, 1)}%</td>` +
      `<td>${fmt(e.util_median_pct, 1)}%</td><td>${fmt(e.owner_ownertenant_median_pct, 1)}%</td>` +
      `<td>${e.total_pce_median_pct === null ? "—" : fmt(e.total_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("hsg-facts").textContent =
    `Propietario ${fmt(pr.owner_bn, 0)} miles M, inquilino ${fmt(pr.tenant_bn, 0)}, ` +
    `vivienda ${fmt(pr.housing_bn, 0)} y suministros ${fmt(pr.util_bn, 0)} suman ` +
    `${fmt(pr.parts_sum_bn, 0)} = total ${fmt(pr.total_bn, 0)} ` +
    `(${fmt(pr.total_serv_pct, 1)}% de servicios PCE); electricidad ` +
    `${fmt(pr.elec_bn, 0)}, resto suministros ${fmt(pr.rest_util_bn, 0)} y resto ` +
    `vivienda ${fmt(pr.rest_housing_bn, 0)} residuos. Propietario máximo ` +
    `${fmt(pr.owner_max_pct, 1)}% de prop.+inq. en ${pr.owner_max_year}, mínimo ` +
    `${fmt(pr.owner_min_pct, 1)}% en ${pr.owner_min_year}. Denominadores mensuales ` +
    `promediados al año; corr. propietario-inquilino ${fmt(pr.corr_owner_tenant, 2)}. ` +
    `Código: macro/pce_housing_detail.py.`;

  const es = ES.current;
  $("pwr-intro").innerHTML =
    `Estructuras por dentro, al ${es.asof.slice(0, 7)}: energía+comunicaciones ` +
    `<strong>${fmt(es.power_struct_pct, 1)}% de estructuras</strong> ` +
    `(${signed(es.power_yoy_pct, 1)}% i.a. nominal); minería/pozos ` +
    `${fmt(es.mining_struct_pct, 1)}% (${signed(es.mining_yoy_pct, 1)}% i.a.), ` +
    `comercial ${fmt(es.comm_struct_pct, 1)}%, manufactura ` +
    `${fmt(es.manuf_struct_pct, 1)}% y otras ${fmt(es.other_struct_pct, 1)}%. ` +
    `Energía es ${fmt(es.power_powermining_pct, 1)}% de energía+minería ` +
    `(ratio ${fmt(es.ratio_power_mining, 2)}×, percentil ` +
    `${fmt(es.power_percentile, 0)} desde 1958). Manufactura/comercial ya en ` +
    `CLXIV: aquí energía contra minería. Forward SPY ` +
    `${fmt(es.corr_forward_spy, 2)}: composición, no temporizador.`;
  numbers("pwr-numbers", [
    ["Energía+comun.", fmt(es.power_struct_pct, 1) + "% estruct.", ""],
    ["Minería/pozos", fmt(es.mining_struct_pct, 1) + "% estruct.", ""],
    ["Comercial", fmt(es.comm_struct_pct, 1) + "% estruct.", ""],
    ["Energía/energía+minería", fmt(es.power_powermining_pct, 1) + "%", ""],
  ]);
  function structPowerRow(v) { return nearest(ES.scenario_grid, "power_share_pct", v); }
  function renderEsScenario() {
    const r = structPowerRow(Number($("pwr-scenario").value));
    $("pwr-scenario-out").textContent = fmt(r.power_share_pct, 0) + "%";
    $("pwr-readout").textContent =
      `Energía al ${fmt(r.power_share_pct, 0)}% de energía+minería = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano y hubo ` +
      `recesión en 4 trimestres el ${fmt(r.recession_share_pct, 0)}% de las veces ` +
      `(solapado; SPY solo submuestra desde 1993). Consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("pwr-scenario").addEventListener("input", renderEsScenario);
  $("pwr-controls").addEventListener("submit", e => e.preventDefault());
  renderEsScenario();
  $("pwr-note").textContent = `1958 → ${es.asof.slice(0, 7)} · trimestral, % de estructuras nominales`;
  const esChart = makeChart($("pwr-chart"), $("pwr-tip"), $("pwr-chart-readout"), () => {
    const series = [];
    if ($("pwr-show-power").checked) series.push({ label: "Energía+comunicaciones", color: "#14532d",
      width: 2.2, data: ES.series.power, fmt: v => fmt(v, 1) + "%" });
    if ($("pwr-show-mining").checked) series.push({ label: "Minería/pozos", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: ES.series.mining, fmt: v => fmt(v, 1) + "%" });
    if ($("pwr-show-comm").checked) series.push({ label: "Comercial/salud", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: ES.series.comm, fmt: v => fmt(v, 1) + "%" });
    if ($("pwr-show-manuf").checked) series.push({ label: "Manufactura", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: ES.series.manuf, fmt: v => fmt(v, 1) + "%" });
    if ($("pwr-show-other").checked) series.push({ label: "Otras", color: "#6b4e8c",
      width: 1.4, dash: [1, 3], data: ES.series.other, fmt: v => fmt(v, 1) + "%" });
    return { dates: ES.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["pwr-show-power", "pwr-show-mining", "pwr-show-comm",
   "pwr-show-manuf", "pwr-show-other"].forEach(id =>
    $(id).addEventListener("change", () => esChart.draw()));
  esChart.draw();
  $("pwr-bucket-table").querySelector("tbody").innerHTML =
    ES.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.gdp_fwd4_median_pct === null ? "—" : signed(b.gdp_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("pwr-era-table").querySelector("tbody").innerHTML =
    ES.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.power_median_pct, 1)}%</td><td>${fmt(e.mining_median_pct, 1)}%</td>` +
      `<td>${fmt(e.comm_median_pct, 1)}%</td><td>${fmt(e.manuf_median_pct, 1)}%</td>` +
      `<td>${fmt(e.power_powermining_median_pct, 1)}%</td></tr>`).join("");
  $("pwr-facts").textContent =
    `Energía ${fmt(es.power_bn, 0)} miles M SAAR, minería ${fmt(es.mining_bn, 0)}, ` +
    `comercial ${fmt(es.comm_bn, 0)}, manufactura ${fmt(es.manuf_bn, 0)}, otras ` +
    `${fmt(es.other_bn, 0)}; suman ${fmt(es.parts_sum_bn, 0)} = estructuras ` +
    `${fmt(es.struct_bn, 0)} (${fmt(es.struct_gdp_pct, 1)}% del PIB; CXXV). ` +
    `Energía máximo ${fmt(es.power_max_pct, 1)}% de energía+minería en ` +
    `${es.power_max_date.slice(0, 7)}, mínimo ${fmt(es.power_min_pct, 1)}% en ` +
    `${es.power_min_date.slice(0, 7)}; minería tocó ` +
    `${fmt(es.mining_max_struct_pct, 1)}% de estructuras en ` +
    `${es.mining_max_date.slice(0, 7)}. I.a. manufactura ` +
    `${signed(es.manuf_yoy_pct, 1)}%, estructuras ${signed(es.struct_yoy_pct, 1)}%; ` +
    `forward PIB ${fmt(es.corr_forward_gdp, 2)}. ` +
    `Código: macro/structures_power_mining.py.`;

  const rb = RB.current;
  $("tim-intro").innerHTML =
    `Madera global con cola GFC en el común, desde ${rb.start.slice(0, 4)}: WOOD ` +
    `<strong>${fmt(rb.wood.multiple, 2)}×, CAGR ${fmt(rb.wood.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(rb.wood.vol_pct, 0)}% y DD mensual ${fmt(rb.wood.max_dd_monthly_pct, 0)}%; ` +
    `CUT ${fmt(rb.cut.multiple, 2)}×, ${fmt(rb.cut.cagr_pct, 1)}% con vol ` +
    `${fmt(rb.cut.vol_pct, 0)}%; SPY (contraste) ${fmt(rb.spy.cagr_pct, 1)}% y XLB ` +
    `${fmt(rb.xlb.cagr_pct, 1)}%. Corr. WOOD-CUT ${fmt(rb.corr_wood_cut, 2)}, betas a SPY ` +
    `${fmt(rb.beta_wood_spy, 2)}/${fmt(rb.beta_cut_spy, 2)} con captura bajada ` +
    `${fmt(rb.wood_capture_spy.down_capture, 2)}/${fmt(rb.cut_capture_spy.down_capture, 2)}: ` +
    `bosque cotizado con beta cíclica, no refugio. Comisiones declaradas WOOD 0,39% ` +
    `y CUT 0,76% (CUT propio desde ${rb.cut_own_start.slice(0, 7)} con GFC entera). ` +
    `XLB ya en XVI, solo contraste.`;
  numbers("tim-numbers", [
    ["WOOD CAGR", fmt(rb.wood.cagr_pct, 1) + "%", cls(rb.wood.cagr_pct)],
    ["CUT CAGR", fmt(rb.cut.cagr_pct, 1) + "%", cls(rb.cut.cagr_pct)],
    ["Corr. WOOD-CUT", fmt(rb.corr_wood_cut, 2), ""],
    ["DD mensual WOOD", fmt(rb.wood.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function timberRow(w) { return nearest(RB.scenario_grid, "weight_wood_pct", w); }
  function renderRbScenario() {
    const r = timberRow(Number($("tim-scenario").value));
    $("tim-scenario-out").textContent = fmt(r.weight_wood_pct, 0) + "%";
    $("tim-readout").textContent =
      `Mezcla ${fmt(r.weight_wood_pct, 0)}% WOOD / ${fmt(100 - r.weight_wood_pct, 0)}% CUT ` +
      `rebalanceada cada mes desde ${rb.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(rb.corr_wood_cut, 2)} mezclar reparte el envoltorio, no el bosque: ` +
      `historia desde 2008, cola GFC dentro.`;
    return r.cagr_pct;
  }
  $("tim-scenario").addEventListener("input", renderRbScenario);
  $("tim-controls").addEventListener("submit", e => e.preventDefault());
  renderRbScenario();
  $("tim-note").textContent = `${rb.start.slice(0, 4)} → ${rb.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const rbChart = makeChart($("tim-chart"), $("tim-tip"), $("tim-chart-readout"), () => {
    const series = [];
    if ($("tim-show-wood").checked) series.push({ label: "WOOD madera iShares", color: "#14532d",
      width: 2.2, data: RB.series.wood, fmt: v => fmt(v, 2) + "×" });
    if ($("tim-show-cut").checked) series.push({ label: "CUT madera Invesco", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: RB.series.cut, fmt: v => fmt(v, 2) + "×" });
    if ($("tim-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: RB.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: RB.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["tim-show-wood", "tim-show-cut", "tim-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => rbChart.draw()));
  rbChart.draw();
  $("tim-asset-table").querySelector("tbody").innerHTML =
    RB.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("tim-era-table").querySelector("tbody").innerHTML =
    RB.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.wood_pct)}">${signed(e.wood_pct, 0)}%</td>` +
      `<td class="${cls(e.cut_pct)}">${signed(e.cut_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_wood_spy, 2)}</td><td>${fmt(e.beta_cut_spy, 2)}</td></tr>`).join("");
  $("tim-facts").textContent =
    `CUT en su propio bloque desde ${rb.cut_own_start.slice(0, 7)}: ` +
    `${fmt(rb.cut_own.multiple, 2)}×, CAGR ${fmt(rb.cut_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(rb.cut_own.max_dd_monthly_pct, 0)}% con GFC entera (no comparable); SPY propio desde ` +
    `${rb.spyown_own_start.slice(0, 7)}: CAGR ${fmt(rb.spyown_own.cagr_pct, 1)}%. Beta ` +
    `rodante WOOD a SPY ${fmt(rb.beta_roll36, 2)} (mediana ${fmt(rb.beta_roll36_median, 2)}); ` +
    `exceso WOOD/CUT a 36 meses ${signed(rb.excess36_pct, 1)}%. Yield de distribución WOOD ` +
    `${fmt(rb.wood_dist_yield_pct, 1)}% y CUT ${fmt(rb.cut_dist_yield_pct, 1)}% (TTM, no ` +
    `SEC); crecimiento 2015–2025 ${fmt(rb.wood_dist_growth_pct, 1)}% contra ` +
    `${fmt(rb.cut_dist_growth_pct, 1)}%. ` +
    `Código: strategies/timber_wood_cut.py.`;

  const dv = DV.current;
  $("shy-intro").innerHTML =
    `Shareholder yield sin GFC, desde ${dv.start.slice(0, 4)}: SYLD (EE. UU.) rindió ` +
    `<strong>${fmt(dv.syld.multiple, 1)}×, CAGR ${fmt(dv.syld.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(dv.syld.vol_pct, 1)}%; FYLD (extranjero) ${fmt(dv.fyld.multiple, 1)}×, ` +
    `${fmt(dv.fyld.cagr_pct, 1)}% con vol ${fmt(dv.fyld.vol_pct, 1)}%; SPY (contraste) ` +
    `${fmt(dv.spy.cagr_pct, 1)}% y EFA ${fmt(dv.efa.cagr_pct, 1)}%. Betas a SPY ` +
    `${fmt(dv.beta_syld_spy, 2)}/${fmt(dv.beta_fyld_spy, 2)}, corr. SYLD-FYLD ` +
    `${fmt(dv.corr_syld_fyld, 2)}: dividendo+recompra con beta, tras SPY. ` +
    `Comisiones declaradas SYLD/FYLD 0,59%. PKW ya titular en XX y TTAC muerto ` +
    `en Yahoo: pivote declarado.`;
  numbers("shy-numbers", [
    ["SYLD CAGR", fmt(dv.syld.cagr_pct, 1) + "%", cls(dv.syld.cagr_pct)],
    ["FYLD CAGR", fmt(dv.fyld.cagr_pct, 1) + "%", cls(dv.fyld.cagr_pct)],
    ["Corr. SYLD-FYLD", fmt(dv.corr_syld_fyld, 2), ""],
    ["Vol diferencia", fmt(dv.tracking_te_pct, 2) + "%", ""],
  ]);
  function shareholderYieldRow(w) { return nearest(DV.scenario_grid, "weight_syld_pct", w); }
  function renderDvScenario() {
    const r = shareholderYieldRow(Number($("shy-scenario").value));
    $("shy-scenario-out").textContent = fmt(r.weight_syld_pct, 0) + "%";
    $("shy-readout").textContent =
      `Mezcla ${fmt(r.weight_syld_pct, 0)}% SYLD / ${fmt(100 - r.weight_syld_pct, 0)}% FYLD ` +
      `rebalanceada cada mes desde ${dv.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(dv.corr_syld_fyld, 2)} mezclar reparte geografía, no el criterio: ` +
      `común sin GFC.`;
    return r.cagr_pct;
  }
  $("shy-scenario").addEventListener("input", renderDvScenario);
  $("shy-controls").addEventListener("submit", e => e.preventDefault());
  renderDvScenario();
  $("shy-note").textContent = `${dv.start.slice(0, 4)} → ${dv.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const dvChart = makeChart($("shy-chart"), $("shy-tip"), $("shy-chart-readout"), () => {
    const series = [];
    if ($("shy-show-syld").checked) series.push({ label: "SYLD shareholder yield EE. UU.", color: "#14532d",
      width: 2.2, data: DV.series.syld, fmt: v => fmt(v, 2) + "×" });
    if ($("shy-show-fyld").checked) series.push({ label: "FYLD shareholder yield extranjero", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: DV.series.fyld, fmt: v => fmt(v, 2) + "×" });
    if ($("shy-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: DV.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: DV.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["shy-show-syld", "shy-show-fyld", "shy-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => dvChart.draw()));
  dvChart.draw();
  $("shy-asset-table").querySelector("tbody").innerHTML =
    DV.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("shy-era-table").querySelector("tbody").innerHTML =
    DV.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.syld_pct)}">${signed(e.syld_pct, 0)}%</td>` +
      `<td class="${cls(e.fyld_pct)}">${signed(e.fyld_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_syld_spy, 2)}</td><td>${fmt(e.beta_fyld_spy, 2)}</td></tr>`).join("");
  $("shy-facts").textContent =
    `SYLD en su propio bloque desde ${dv.syld_own_start.slice(0, 7)}: ` +
    `${fmt(dv.syld_own.multiple, 1)}×, CAGR ${fmt(dv.syld_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(dv.syld_own.max_dd_monthly_pct, 0)}% sin GFC (no comparable); SPY propio desde ` +
    `${dv.spyown_own_start.slice(0, 7)}: CAGR ${fmt(dv.spyown_own.cagr_pct, 1)}%. Diferencia ` +
    `mensual SYLD−FYLD mediana ${signed(dv.tracking_diff_median_pp, 2)} pp, volatilidad de la ` +
    `diferencia anualizada ${fmt(dv.tracking_te_pct, 2)}% y SYLD ganó el ` +
    `${fmt(dv.syld_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(dv.excess36_pct, 1)}%. Crecimiento de distribución 2019–2025 SYLD ` +
    `${fmt(dv.syld_dist_growth_pct, 1)}% contra FYLD ${fmt(dv.fyld_dist_growth_pct, 1)}% ` +
    `(SYLD sin distribuciones en Yahoo hasta 2018; yield TTM, no SEC). ` +
    `Código: strategies/shareholder_yield_syld_fyld.py.`;

  window.FA_WAVE40 = { pceHousingRow, structPowerRow, timberRow,
                       shareholderYieldRow };
})();
