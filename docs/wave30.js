"use strict";
/* Finance Analytics ola 30 — impuestos estatales/locales
   (CXXXIV, flujos de gobierno ya en CXXIX), precios de comercio
   bienes contra servicios BEA (CXXXV, apertura CXXX, términos
   BLS CIV), cannabis MSOS/YOLO (CXXXVI, MJ contraste) y valor
   large cap VTV/IVE (CXXXVII, IWD solo contraste porque valor
   Russell ya en XXIV/XLVII). Datos reales FRED/yfinance;
   escenarios = consulta de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave30.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const SL = window.STATELOCALTAX_DATA, PX = window.TRADEPRICES_DATA,
        CN = window.CANNABIS_DATA, VT = window.VALUELARGE_DATA;
  if (!SL || !PX || !CN || !VT) {
    $("sl-intro").textContent = "No se pudieron cargar los datos de la ola 30. " +
      "Ejecuta macro/state_local_taxes.py, " +
      "macro/trade_prices_goods_services.py, " +
      "strategies/cannabis_msos_yolo.py y " +
      "strategies/value_large_vtv_ive.py.";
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

  /* tira de edición CXXXIV–CXXXVII */
  $("strip-statelocaltax").textContent =
    `impuestos E/L ${fmt(SL.current.tax_gdp_pct, 1)}% del PIB · propiedad ${fmt(SL.current.prop_share_pct, 0)}%`;
  $("strip-tradeprices").textContent =
    `M bienes ${signed(PX.current.imp_goods_yoy_pct, 1)}% i.a. · M servicios ${signed(PX.current.imp_services_yoy_pct, 1)}%`;
  $("strip-cannabis").textContent =
    `MSOS ${fmt(CN.current.msos.cagr_pct, 1)}% vs YOLO ${fmt(CN.current.yolo.cagr_pct, 1)}% CAGR`;
  $("strip-valuelarge").textContent =
    `VTV ${fmt(VT.current.vtv.cagr_pct, 1)}% vs IVE ${fmt(VT.current.ive.cagr_pct, 1)}% CAGR`;

  /* ============ CXXXIV. Impuestos estatales/locales ============ */
  const sl = SL.current;
  $("sl-intro").innerHTML =
    `De qué vive el nivel estatal/local, al ${sl.asof.slice(0, 7)}: impuestos ` +
    `corrientes <strong>${fmt(sl.tax_gdp_pct, 1)}% del PIB (percentil ` +
    `${fmt(sl.tax_gdp_percentile, 0)} desde 1947; máximo ${fmt(sl.tax_gdp_max_pct, 1)}% ` +
    `en ${sl.tax_gdp_max_date.slice(0, 7)}, mediana ${fmt(sl.tax_gdp_median_pct, 1)}%)</strong>, ` +
    `el ${fmt(sl.tax_receipts_pct, 0)}% de sus ingresos corrientes. Composición: ` +
    `propiedad ${fmt(sl.prop_share_pct, 1)}% del total, ventas ` +
    `${fmt(sl.sales_share_pct, 1)}%, personales ${fmt(sl.pers_share_pct, 1)}% y ` +
    `corporativo (residuo) ${fmt(sl.corp_share_pct, 1)}%. Flujos de gobierno ya en ` +
    `CXXIX. Cuota de propiedad y personales se mueven en sentidos opuestos ` +
    `(corr. ${fmt(sl.corr_prop_pers_share, 2)}); forward SPY ` +
    `${fmt(sl.corr_forward_spy, 2)}: composición fiscal, no señal.`;
  numbers("sl-numbers", [
    ["Impuestos E/L", fmt(sl.tax_gdp_pct, 1) + "% PIB", ""],
    ["Propiedad", fmt(sl.prop_share_pct, 1) + "% total", ""],
    ["Ventas", fmt(sl.sales_share_pct, 1) + "% total", ""],
    ["Personales", fmt(sl.pers_share_pct, 1) + "% total", ""],
  ]);
  function taxRow(v) { return nearest(SL.scenario_grid, "tax_gdp_pct", v); }
  function renderSlScenario() {
    const r = taxRow(Number($("sl-scenario").value));
    $("sl-scenario-out").textContent = fmt(r.tax_gdp_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("sl-readout").textContent =
      `Impuestos estatales/locales al ${fmt(r.tax_gdp_pct, 1)}% del PIB = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Carga alta = ciclo maduro: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("sl-scenario").addEventListener("input", renderSlScenario);
  $("sl-controls").addEventListener("submit", e => e.preventDefault());
  renderSlScenario();
  $("sl-note").textContent = `1947 → ${sl.asof.slice(0, 7)} · trimestral, % del total (ventas/propiedad desde 1958)`;
  const slChart = makeChart($("sl-chart"), $("sl-tip"), $("sl-chart-readout"), () => {
    const series = [];
    if ($("sl-show-prop").checked) series.push({ label: "Propiedad", color: "#14532d",
      width: 2.2, data: SL.series.prop, fmt: v => fmt(v, 1) + "%" });
    if ($("sl-show-sales").checked) series.push({ label: "Ventas", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SL.series.sales, fmt: v => fmt(v, 1) + "%" });
    if ($("sl-show-pers").checked) series.push({ label: "Personales", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SL.series.pers, fmt: v => fmt(v, 1) + "%" });
    return { dates: SL.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["sl-show-prop", "sl-show-sales", "sl-show-pers"].forEach(id =>
    $(id).addEventListener("change", () => slChart.draw()));
  slChart.draw();
  $("sl-bucket-table").querySelector("tbody").innerHTML =
    SL.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("sl-era-table").querySelector("tbody").innerHTML =
    SL.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.tax_gdp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.tax_gdp_end_pct, 1)}%</td>` +
      `<td>${fmt(e.pers_median_pct, 1)}%</td>` +
      `<td>${e.prop_median_pct === null ? "—" : fmt(e.prop_median_pct, 1) + "%"}</td>` +
      `<td>${e.sales_median_pct === null ? "—" : fmt(e.sales_median_pct, 1) + "%"}</td></tr>`).join("");
  $("sl-facts").textContent =
    `Producción e importaciones ${fmt(sl.prod_share_pct, 1)}% del total; otros de ` +
    `producción (residuo) ${fmt(sl.other_prod_share_pct, 1)}%. Crecimiento interanual: ` +
    `total ${signed(sl.tax_yoy_pct, 1)}%, personales ${signed(sl.pers_yoy_pct, 1)}%, ` +
    `propiedad ${signed(sl.prop_yoy_pct, 1)}%, ventas ${signed(sl.sales_yoy_pct, 1)}%. ` +
    `Propiedad llegó al ${fmt(sl.prop_share_max_pct, 1)}% en ` +
    `${sl.prop_share_max_date.slice(0, 7)}; mínimo de impuestos/PIB ` +
    `${fmt(sl.tax_gdp_min_pct, 1)}% en ${sl.tax_gdp_min_date.slice(0, 7)}. ` +
    `Código: macro/state_local_taxes.py.`;

  /* ============ CXXXV. Precios de comercio bienes/servicios ============ */
  const px = PX.current;
  $("px-intro").innerHTML =
    `Bienes y servicios no cuentan lo mismo, al ${px.asof.slice(0, 7)}: precios de ` +
    `exportación de bienes <strong>${signed(px.exp_goods_yoy_pct, 1)}% interanual e ` +
    `importación de bienes ${signed(px.imp_goods_yoy_pct, 1)}% (percentil ` +
    `${fmt(px.imp_goods_percentile, 0)} desde 1947)</strong>, contra servicios ` +
    `${signed(px.exp_services_yoy_pct, 1)}%/${signed(px.imp_services_yoy_pct, 1)}%. ` +
    `Brecha importación bienes−servicios ${signed(px.gap_imp_goods_services_pp, 1)} pp. ` +
    `Términos bienes ${fmt(px.terms_goods, 1)} (percentil ` +
    `${fmt(px.terms_goods_percentile, 0)}), servicios ${fmt(px.terms_services, 1)}. ` +
    `Apertura ya en CXXX y términos BLS en CIV. Forward SPY ` +
    `${fmt(px.corr_forward_spy, 2)}.`;
  numbers("px-numbers", [
    ["X bienes i.a.", signed(px.exp_goods_yoy_pct, 1) + "%", cls(px.exp_goods_yoy_pct)],
    ["M bienes i.a.", signed(px.imp_goods_yoy_pct, 1) + "%", cls(px.imp_goods_yoy_pct)],
    ["M servicios i.a.", signed(px.imp_services_yoy_pct, 1) + "%", cls(px.imp_services_yoy_pct)],
    ["Términos bienes", fmt(px.terms_goods, 1), ""],
  ]);
  function priceRow(v) { return nearest(PX.scenario_grid, "imp_goods_yoy_pct", v); }
  function renderPxScenario() {
    const r = priceRow(Number($("px-scenario").value));
    $("px-scenario-out").textContent = signed(r.imp_goods_yoy_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("px-readout").textContent =
      `Precio de importación de bienes al ${signed(r.imp_goods_yoy_pct, 1)}% interanual ` +
      `= régimen «${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre ` +
      `por publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Shock de precios importados: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("px-scenario").addEventListener("input", renderPxScenario);
  $("px-controls").addEventListener("submit", e => e.preventDefault());
  renderPxScenario();
  $("px-note").textContent = `1947 → ${px.asof.slice(0, 7)} · trimestral, % interanual`;
  const pxChart = makeChart($("px-chart"), $("px-tip"), $("px-chart-readout"), () => {
    const series = [];
    if ($("px-show-expgoods").checked) series.push({ label: "X bienes", color: "#14532d",
      width: 2.2, data: PX.series.exp_goods, fmt: v => signed(v, 1) + "%" });
    if ($("px-show-impgoods").checked) series.push({ label: "M bienes", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PX.series.imp_goods, fmt: v => signed(v, 1) + "%" });
    if ($("px-show-expserv").checked) series.push({ label: "X servicios", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PX.series.exp_services, fmt: v => signed(v, 1) + "%" });
    if ($("px-show-impserv").checked) series.push({ label: "M servicios", color: "#31556e",
      width: 1.6, dash: [8, 3], data: PX.series.imp_services, fmt: v => signed(v, 1) + "%" });
    return { dates: PX.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["px-show-expgoods", "px-show-impgoods", "px-show-expserv", "px-show-impserv"].forEach(id =>
    $(id).addEventListener("change", () => pxChart.draw()));
  pxChart.draw();
  $("px-bucket-table").querySelector("tbody").innerHTML =
    PX.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("px-era-table").querySelector("tbody").innerHTML =
    PX.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${signed(e.imp_goods_median_pct, 1)}%</td>` +
      `<td>${signed(e.imp_goods_end_pct, 1)}%</td>` +
      `<td>${signed(e.exp_goods_median_pct, 1)}%</td>` +
      `<td>${signed(e.imp_services_median_pct, 1)}%</td>` +
      `<td>${fmt(e.terms_goods_end, 1)}</td></tr>`).join("");
  $("px-facts").textContent =
    `Índices 2017=100: X bienes ${fmt(px.exp_goods_index, 1)}, M bienes ` +
    `${fmt(px.imp_goods_index, 1)}, X servicios ${fmt(px.exp_services_index, 1)}, ` +
    `M servicios ${fmt(px.imp_services_index, 1)}; total X ` +
    `${signed(px.exp_total_yoy_pct, 1)}% y M ${signed(px.imp_total_yoy_pct, 1)}% ` +
    `interanual, términos total ${fmt(px.terms_total, 1)}. Corr. inflación M ` +
    `bienes−servicios ${fmt(px.corr_imp_goods_services_yoy, 2)} y X−M bienes ` +
    `${fmt(px.corr_exp_imp_goods_yoy, 2)}; términos bienes máximo ` +
    `${fmt(px.terms_goods_max, 1)} en ${px.terms_goods_max_date.slice(0, 7)}. ` +
    `Código: macro/trade_prices_goods_services.py.`;

  /* ============ CXXXVI. Cannabis MSOS/YOLO ============ */
  const cn = CN.current;
  $("cn-intro").innerHTML =
    `Cannabis cotizado, desde ${cn.start.slice(0, 4)}: MSOS rindió ` +
    `<strong>${fmt(cn.msos.multiple, 2)}×, CAGR ${fmt(cn.msos.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(cn.msos.vol_pct, 0)}% y DD mensual ${fmt(cn.msos.max_dd_monthly_pct, 0)}%; ` +
    `YOLO ${fmt(cn.yolo.multiple, 2)}×, ${fmt(cn.yolo.cagr_pct, 1)}%; MJ (contraste) ` +
    `${fmt(cn.mj.cagr_pct, 1)}%, QQQ ${fmt(cn.qqq.cagr_pct, 1)}% y SPY ` +
    `${fmt(cn.spy.cagr_pct, 1)}%. Corr. MSOS-YOLO ${fmt(cn.corr_msos_yolo, 2)}, con MJ ` +
    `${fmt(cn.corr_msos_mj, 2)}: mismo riesgo regulatorio, betas a SPY ` +
    `${fmt(cn.beta_msos_spy, 2)}/${fmt(cn.beta_yolo_spy, 2)}. Sin sección previa de cannabis.`;
  numbers("cn-numbers", [
    ["MSOS CAGR", fmt(cn.msos.cagr_pct, 1) + "%", cls(cn.msos.cagr_pct)],
    ["YOLO CAGR", fmt(cn.yolo.cagr_pct, 1) + "%", cls(cn.yolo.cagr_pct)],
    ["Corr. MSOS-YOLO", fmt(cn.corr_msos_yolo, 2), ""],
    ["DD mensual MSOS", fmt(cn.msos.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function cannabisRow(w) { return nearest(CN.scenario_grid, "weight_msos_pct", w); }
  function renderCnScenario() {
    const r = cannabisRow(Number($("cn-scenario").value));
    $("cn-scenario-out").textContent = fmt(r.weight_msos_pct, 0) + "%";
    $("cn-readout").textContent =
      `Mezcla ${fmt(r.weight_msos_pct, 0)}% MSOS / ${fmt(100 - r.weight_msos_pct, 0)}% ` +
      `YOLO rebalanceada cada mes desde ${cn.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(cn.corr_msos_yolo, 2)} mezclar reparte el envoltorio, no el riesgo ` +
      `regulatorio: historia desde 2020, sin GFC.`;
    return r.cagr_pct;
  }
  $("cn-scenario").addEventListener("input", renderCnScenario);
  $("cn-controls").addEventListener("submit", e => e.preventDefault());
  renderCnScenario();
  $("cn-note").textContent = `${cn.start.slice(0, 4)} → ${cn.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const cnChart = makeChart($("cn-chart"), $("cn-tip"), $("cn-chart-readout"), () => {
    const series = [];
    if ($("cn-show-msos").checked) series.push({ label: "MSOS cannabis EE. UU.", color: "#14532d",
      width: 2.2, data: CN.series.msos, fmt: v => fmt(v, 2) + "×" });
    if ($("cn-show-yolo").checked) series.push({ label: "YOLO cannabis global", color: "#8c2f1b",
      width: 2.0, data: CN.series.yolo, fmt: v => fmt(v, 2) + "×" });
    if ($("cn-show-mj").checked) series.push({ label: "MJ contraste", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: CN.series.mj, fmt: v => fmt(v, 2) + "×" });
    return { dates: CN.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["cn-show-msos", "cn-show-yolo", "cn-show-mj"].forEach(id =>
    $(id).addEventListener("change", () => cnChart.draw()));
  cnChart.draw();
  $("cn-asset-table").querySelector("tbody").innerHTML =
    CN.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("cn-era-table").querySelector("tbody").innerHTML =
    CN.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.msos_pct)}">${signed(e.msos_pct, 0)}%</td>` +
      `<td class="${cls(e.yolo_pct)}">${signed(e.yolo_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_msos_spy, 2)}</td><td>${fmt(e.beta_yolo_spy, 2)}</td></tr>`).join("");
  $("cn-facts").textContent =
    `YOLO en su propio bloque desde ${cn.yolo_own_start.slice(0, 7)}: ` +
    `${fmt(cn.yolo_own.multiple, 2)}×, CAGR ${fmt(cn.yolo_own.cagr_pct, 1)}% ` +
    `(no comparable); CNBS propio desde ${cn.cnbs_own_start.slice(0, 7)}: CAGR ` +
    `${fmt(cn.cnbs_own.cagr_pct, 1)}%. Beta rodante MSOS a SPY ` +
    `${fmt(cn.beta_roll36, 2)} (mediana ${fmt(cn.beta_roll36_median, 2)}); exceso ` +
    `MSOS/YOLO a 36 meses ${signed(cn.excess36_pct, 1)}%. Yield de distribución ` +
    `MSOS ${fmt(cn.msos_dist_yield_pct, 1)}% y YOLO ${fmt(cn.yolo_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC; crecimiento null declarado si no hay base). ` +
    `Código: strategies/cannabis_msos_yolo.py.`;

  /* ============ CXXXVII. Valor large VTV/IVE ============ */
  const vt = VT.current;
  $("vv-intro").innerHTML =
    `Dos definiciones de valor large cap, desde ${vt.start.slice(0, 4)}: VTV ` +
    `(CRSP) rindió <strong>${fmt(vt.vtv.multiple, 1)}×, CAGR ` +
    `${fmt(vt.vtv.cagr_pct, 1)}%</strong> con vol ${fmt(vt.vtv.vol_pct, 1)}%; IVE ` +
    `(S&amp;P 500 Value) ${fmt(vt.ive.multiple, 1)}×, ${fmt(vt.ive.cagr_pct, 1)}%; ` +
    `IWD solo contraste ${fmt(vt.iwd.cagr_pct, 1)}% (valor Russell ya en XXIV/XLVII), ` +
    `SPY ${fmt(vt.spy.cagr_pct, 1)}% y VUG ${fmt(vt.vug.cagr_pct, 1)}%. Betas a SPY ` +
    `${fmt(vt.beta_vtv_spy, 2)}/${fmt(vt.beta_ive_spy, 2)}, corr. VTV-IVE ` +
    `${fmt(vt.corr_vtv_ive, 2)}: valor large, no defensa. Calidad large ya en CXXXII.`;
  numbers("vv-numbers", [
    ["VTV CAGR", fmt(vt.vtv.cagr_pct, 1) + "%", cls(vt.vtv.cagr_pct)],
    ["IVE CAGR", fmt(vt.ive.cagr_pct, 1) + "%", cls(vt.ive.cagr_pct)],
    ["Beta VTV a SPY", fmt(vt.beta_vtv_spy, 2), ""],
    ["Yield dist. VTV", fmt(vt.vtv_dist_yield_pct, 1) + "%", ""],
  ]);
  function valueRow(w) { return nearest(VT.scenario_grid, "weight_vtv_pct", w); }
  function renderVtScenario() {
    const r = valueRow(Number($("vv-scenario").value));
    $("vv-scenario-out").textContent = fmt(r.weight_vtv_pct, 0) + "%";
    $("vv-readout").textContent =
      `Mezcla ${fmt(r.weight_vtv_pct, 0)}% VTV / ${fmt(100 - r.weight_vtv_pct, 0)}% ` +
      `IVE rebalanceada cada mes desde ${vt.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(vt.corr_vtv_ive, 2)} mezclar reparte la definición, no el riesgo ` +
      `large cap: común con GFC incluida.`;
    return r.cagr_pct;
  }
  $("vv-scenario").addEventListener("input", renderVtScenario);
  $("vv-controls").addEventListener("submit", e => e.preventDefault());
  renderVtScenario();
  $("vv-note").textContent = `${vt.start.slice(0, 4)} → ${vt.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const vtChart = makeChart($("vv-chart"), $("vv-tip"), $("vv-chart-readout"), () => {
    const series = [];
    if ($("vv-show-vtv").checked) series.push({ label: "VTV valor CRSP", color: "#14532d",
      width: 2.2, data: VT.series.vtv, fmt: v => fmt(v, 2) + "×" });
    if ($("vv-show-ive").checked) series.push({ label: "IVE valor S&P 500", color: "#8c2f1b",
      width: 2.0, data: VT.series.ive, fmt: v => fmt(v, 2) + "×" });
    if ($("vv-show-spy").checked) series.push({ label: "SPY amplio", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: VT.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: VT.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["vv-show-vtv", "vv-show-ive", "vv-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => vtChart.draw()));
  vtChart.draw();
  $("vv-asset-table").querySelector("tbody").innerHTML =
    VT.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("vv-era-table").querySelector("tbody").innerHTML =
    VT.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.vtv_pct)}">${signed(e.vtv_pct, 0)}%</td>` +
      `<td class="${cls(e.ive_pct)}">${signed(e.ive_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_vtv_spy, 2)}</td><td>${fmt(e.beta_ive_spy, 2)}</td></tr>`).join("");
  $("vv-facts").textContent =
    `IVE en su propio bloque desde ${vt.ive_own_start.slice(0, 7)}: ` +
    `${fmt(vt.ive_own.multiple, 1)}×, CAGR ${fmt(vt.ive_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(vt.ive_own.max_dd_monthly_pct, 0)}% (no comparable); IWD propio ` +
    `desde ${vt.iwd_own_start.slice(0, 7)}: CAGR ${fmt(vt.iwd_own.cagr_pct, 1)}%. ` +
    `Beta rodante VTV a SPY ${fmt(vt.beta_roll36, 2)} (mediana ` +
    `${fmt(vt.beta_roll36_median, 2)}); exceso VTV/IVE a 36 meses ` +
    `${signed(vt.excess36_pct, 1)}%. Crecimiento de distribución 2010–2025 VTV ` +
    `${fmt(vt.vtv_dist_growth_pct, 1)}% contra IVE ${fmt(vt.ive_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/value_large_vtv_ive.py.`;

  window.FA_WAVE30 = { taxRow, priceRow, cannabisRow, valueRow };
})();
