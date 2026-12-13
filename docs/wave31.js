"use strict";
/* Finance Analytics ola 31 — impuestos federales
   (CXXXIX, flujos de gobierno ya en CXXIX, E/L en CXXXIV),
   volúmenes de comercio bienes contra servicios BEA (CXL,
   apertura CXXX, precios CXXXV), apuestas BETZ/PEJ (CXLI,
   LCA/BJK muertos en Yahoo, pivote declarado) y crecimiento
   large cap VUG/IVW (CXLII, IWF solo contraste porque
   crecimiento Russell ya en XXIV). Datos reales
   FRED/yfinance; escenarios = consulta de tabla o mezcla
   histórica etiquetada. Validado en tests/validate_wave31.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const FT = window.FEDTAX_DATA, TV = window.TRADEVOLUMES_DATA,
        BT = window.BETTING_DATA, GG = window.GROWTHLARGE_DATA;
  if (!FT || !TV || !BT || !GG) {
    $("ft-intro").textContent = "No se pudieron cargar los datos de la ola 31. " +
      "Ejecuta macro/federal_tax_composition.py, " +
      "macro/trade_volumes_goods_services.py, " +
      "strategies/sports_betting_betz_pej.py y " +
      "strategies/growth_large_vug_ivw.py.";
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

  /* tira de edición CXXXIX–CXLII */
  $("strip-fedtax").textContent =
    `impuestos fed. ${fmt(FT.current.tax_gdp_pct, 1)}% del PIB · personales ${fmt(FT.current.pers_share_pct, 0)}%`;
  $("strip-tradevolumes").textContent =
    `vol. M bienes ${signed(TV.current.imp_goods_yoy_pct, 1)}% i.a. · M servicios ${signed(TV.current.imp_services_yoy_pct, 1)}%`;
  $("strip-betting").textContent =
    `BETZ ${fmt(BT.current.betz.cagr_pct, 1)}% vs PEJ ${fmt(BT.current.pej.cagr_pct, 1)}% CAGR`;
  $("strip-growthlarge").textContent =
    `VUG ${fmt(GG.current.vug.cagr_pct, 1)}% vs IVW ${fmt(GG.current.ivw.cagr_pct, 1)}% CAGR`;

  /* ============ CXXXIX. Impuestos federales ============ */
  const ft = FT.current;
  $("ft-intro").innerHTML =
    `De qué vive el nivel federal, al ${ft.asof.slice(0, 7)}: impuestos ` +
    `corrientes <strong>${fmt(ft.tax_gdp_pct, 1)}% del PIB (percentil ` +
    `${fmt(ft.tax_gdp_percentile, 0)} desde 1947; máximo ${fmt(ft.tax_gdp_max_pct, 1)}% ` +
    `en ${ft.tax_gdp_max_date.slice(0, 7)}, mediana ${fmt(ft.tax_gdp_median_pct, 1)}%)</strong>, ` +
    `el ${fmt(ft.tax_receipts_pct, 0)}% de sus ingresos corrientes. Composición: ` +
    `personales ${fmt(ft.pers_share_pct, 1)}% del total, corporativo ` +
    `${fmt(ft.corp_share_pct, 1)}%, producción/importaciones ${fmt(ft.prod_share_pct, 1)}% ` +
    `(aduanas ${fmt(ft.customs_share_pct, 1)}%). Flujos de gobierno ya en CXXIX y ` +
    `impuestos E/L en CXXXIV. Cuota personal y corporativa, corr. ` +
    `(corr. ${fmt(ft.corr_pers_corp_share, 2)}); forward SPY ` +
    `${fmt(ft.corr_forward_spy, 2)}: composición fiscal, no señal.`;
  numbers("ft-numbers", [
    ["Impuestos fed.", fmt(ft.tax_gdp_pct, 1) + "% PIB", ""],
    ["Personales", fmt(ft.pers_share_pct, 1) + "% total", ""],
    ["Corporativo", fmt(ft.corp_share_pct, 1) + "% total", ""],
    ["Aduanas", fmt(ft.customs_share_pct, 1) + "% total", ""],
  ]);
  function fedTaxRow(v) { return nearest(FT.scenario_grid, "tax_gdp_pct", v); }
  function renderFtScenario() {
    const r = fedTaxRow(Number($("ft-scenario").value));
    $("ft-scenario-out").textContent = fmt(r.tax_gdp_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("ft-readout").textContent =
      `Impuestos federales al ${fmt(r.tax_gdp_pct, 1)}% del PIB = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Carga alta = ciclo maduro: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("ft-scenario").addEventListener("input", renderFtScenario);
  $("ft-controls").addEventListener("submit", e => e.preventDefault());
  renderFtScenario();
  $("ft-note").textContent = `1947 → ${ft.asof.slice(0, 7)} · trimestral, % del total`;
  const ftChart = makeChart($("ft-chart"), $("ft-tip"), $("ft-chart-readout"), () => {
    const series = [];
    if ($("ft-show-prod").checked) series.push({ label: "Personales", color: "#14532d",
      width: 2.2, data: FT.series.pers, fmt: v => fmt(v, 1) + "%" });
    if ($("ft-show-corp").checked) series.push({ label: "Corporativo", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: FT.series.corp, fmt: v => fmt(v, 1) + "%" });
    if ($("ft-show-prod").checked) series.push({ label: "Producción/imp.", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: FT.series.pers, fmt: v => fmt(v, 1) + "%" });
    return { dates: FT.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["ft-show-prod", "ft-show-corp", "ft-show-prod"].forEach(id =>
    $(id).addEventListener("change", () => ftChart.draw()));
  ftChart.draw();
  $("ft-bucket-table").querySelector("tbody").innerHTML =
    FT.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("ft-era-table").querySelector("tbody").innerHTML =
    FT.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.tax_gdp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.tax_gdp_end_pct, 1)}%</td>` +
      `<td>${fmt(e.pers_median_pct, 1)}%</td>` +
      `<td>${e.corp_median_pct === null ? "—" : fmt(e.corp_median_pct, 1) + "%"}</td>` +
      `<td>${e.customs_median_pct === null ? "—" : fmt(e.customs_median_pct, 1) + "%"}</td></tr>`).join("");
  $("ft-facts").textContent =
    `Producción e importaciones ${fmt(ft.prod_share_pct, 1)}% del total; otros de ` +
    `producción (residuo) ${fmt(ft.other_prod_share_pct, 1)}%. Crecimiento interanual: ` +
    `total ${signed(ft.tax_yoy_pct, 1)}%, personales ${signed(ft.pers_yoy_pct, 1)}%, ` +
    `aduanas ${signed(ft.customs_yoy_pct, 1)}%, corporativo ${signed(ft.corp_yoy_pct, 1)}%. ` +
    `Aduanas llegaron al ${fmt(ft.customs_share_max_pct, 1)}% en ` +
    `${ft.customs_share_max_date.slice(0, 7)}; mínimo de impuestos/PIB ` +
    `${fmt(ft.tax_gdp_min_pct, 1)}% en ${ft.tax_gdp_min_date.slice(0, 7)}. ` +
    `Contribuciones a la seguridad social ${fmt(ft.social_receipts_pct, 1)}% de los ` +
    `ingresos corrientes (no son impuesto corriente). Código: macro/federal_tax_composition.py.`;

  /* ============ CXL. Volúmenes de comercio bienes/servicios ============ */
  const tv = TV.current;
  $("tv-intro").innerHTML =
    `Bienes y servicios no cuentan lo mismo, al ${tv.asof.slice(0, 7)}: volúmenes de ` +
    `exportación de bienes <strong>${signed(tv.exp_goods_yoy_pct, 1)}% interanual e ` +
    `importación de bienes ${signed(tv.imp_goods_yoy_pct, 1)}% (percentil ` +
    `${fmt(tv.imp_goods_percentile, 0)} desde 1947)</strong>, contra servicios ` +
    `${signed(tv.exp_services_yoy_pct, 1)}%/${signed(tv.imp_services_yoy_pct, 1)}%. ` +
    `Brecha importación bienes−servicios ${signed(tv.gap_imp_goods_services_pp, 1)} pp. ` +
    `Ratio de volumen bienes ${fmt(tv.volratio_goods, 1)} (percentil ` +
    `${fmt(tv.volratio_goods_percentile, 0)}), servicios ${fmt(tv.volratio_services, 1)}. ` +
    `Apertura ya en CXXX y precios en CXXXV. Forward SPY ` +
    `${fmt(tv.corr_forward_spy, 2)}.`;
  numbers("tv-numbers", [
    ["X bienes i.a.", signed(tv.exp_goods_yoy_pct, 1) + "%", cls(tv.exp_goods_yoy_pct)],
    ["M bienes i.a.", signed(tv.imp_goods_yoy_pct, 1) + "%", cls(tv.imp_goods_yoy_pct)],
    ["M servicios i.a.", signed(tv.imp_services_yoy_pct, 1) + "%", cls(tv.imp_services_yoy_pct)],
    ["Ratio de volumen bienes", fmt(tv.volratio_goods, 1), ""],
  ]);
  function volumeRow(v) { return nearest(TV.scenario_grid, "imp_goods_yoy_pct", v); }
  function renderTvScenario() {
    const r = volumeRow(Number($("tv-scenario").value));
    $("tv-scenario-out").textContent = signed(r.imp_goods_yoy_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("tv-readout").textContent =
      `Volumen de importación de bienes al ${signed(r.imp_goods_yoy_pct, 1)}% interanual ` +
      `= régimen «${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre ` +
      `por publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Ciclo de volumen importado: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("tv-scenario").addEventListener("input", renderTvScenario);
  $("tv-controls").addEventListener("submit", e => e.preventDefault());
  renderTvScenario();
  $("tv-note").textContent = `1947 → ${tv.asof.slice(0, 7)} · trimestral, % interanual`;
  const tvChart = makeChart($("tv-chart"), $("tv-tip"), $("tv-chart-readout"), () => {
    const series = [];
    if ($("tv-show-expgoods").checked) series.push({ label: "X bienes", color: "#14532d",
      width: 2.2, data: TV.series.exp_goods, fmt: v => signed(v, 1) + "%" });
    if ($("tv-show-impgoods").checked) series.push({ label: "M bienes", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: TV.series.imp_goods, fmt: v => signed(v, 1) + "%" });
    if ($("tv-show-expserv").checked) series.push({ label: "X servicios", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: TV.series.exp_services, fmt: v => signed(v, 1) + "%" });
    if ($("tv-show-impserv").checked) series.push({ label: "M servicios", color: "#31556e",
      width: 1.6, dash: [8, 3], data: TV.series.imp_services, fmt: v => signed(v, 1) + "%" });
    return { dates: TV.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["tv-show-expgoods", "tv-show-impgoods", "tv-show-expserv", "tv-show-impserv"].forEach(id =>
    $(id).addEventListener("change", () => tvChart.draw()));
  tvChart.draw();
  $("tv-bucket-table").querySelector("tbody").innerHTML =
    TV.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("tv-era-table").querySelector("tbody").innerHTML =
    TV.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${signed(e.imp_goods_median_pct, 1)}%</td>` +
      `<td>${signed(e.imp_goods_end_pct, 1)}%</td>` +
      `<td>${signed(e.exp_goods_median_pct, 1)}%</td>` +
      `<td>${signed(e.imp_services_median_pct, 1)}%</td>` +
      `<td>${fmt(e.volratio_goods_end, 1)}</td></tr>`).join("");
  $("tv-facts").textContent =
    `Índices 2017=100: X bienes ${fmt(tv.exp_goods_index, 1)}, M bienes ` +
    `${fmt(tv.imp_goods_index, 1)}, X servicios ${fmt(tv.exp_services_index, 1)}, ` +
    `M servicios ${fmt(tv.imp_services_index, 1)}; total X ` +
    `${signed(tv.exp_total_yoy_pct, 1)}% y M ${signed(tv.imp_total_yoy_pct, 1)}% ` +
    `interanual, ratio de volumen total ${fmt(tv.volratio_total, 1)}. Corr. crecimiento M ` +
    `bienes−servicios ${fmt(tv.corr_imp_goods_services_yoy, 2)} y X−M bienes ` +
    `${fmt(tv.corr_exp_imp_goods_yoy, 2)}; ratio de volumen bienes máximo ` +
    `${fmt(tv.volratio_goods_max, 1)} en ${tv.volratio_goods_max_date.slice(0, 7)}. ` +
    `Código: macro/trade_volumes_goods_services.py.`;

  /* ============ CXLI. Apuestas BETZ/PEJ ============ */
  const bt = BT.current;
  $("bt-intro").innerHTML =
    `Apuestas cotizadas, desde ${bt.start.slice(0, 4)}: BETZ rindió ` +
    `<strong>${fmt(bt.betz.multiple, 2)}×, CAGR ${fmt(bt.betz.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(bt.betz.vol_pct, 0)}% y DD mensual ${fmt(bt.betz.max_dd_monthly_pct, 0)}%; ` +
    `PEJ ${fmt(bt.pej.multiple, 2)}×, ${fmt(bt.pej.cagr_pct, 1)}%; XLY (contraste) ` +
    `${fmt(bt.xly.cagr_pct, 1)}%, QQQ ${fmt(bt.qqq.cagr_pct, 1)}% y SPY ` +
    `${fmt(bt.spy.cagr_pct, 1)}%. Corr. BETZ-PEJ ${fmt(bt.corr_betz_pej, 2)}, con XLY ` +
    `${fmt(bt.corr_betz_xly, 2)}: nicho de ocio, betas a SPY ` +
    `${fmt(bt.beta_betz_spy, 2)}/${fmt(bt.beta_pej_spy, 2)}. LCA/BJK muertos en Yahoo: pivote a PEJ.`;
  numbers("bt-numbers", [
    ["BETZ CAGR", fmt(bt.betz.cagr_pct, 1) + "%", cls(bt.betz.cagr_pct)],
    ["PEJ CAGR", fmt(bt.pej.cagr_pct, 1) + "%", cls(bt.pej.cagr_pct)],
    ["Corr. BETZ-PEJ", fmt(bt.corr_betz_pej, 2), ""],
    ["DD mensual BETZ", fmt(bt.betz.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function bettingRow(w) { return nearest(BT.scenario_grid, "weight_betz_pct", w); }
  function renderBtScenario() {
    const r = bettingRow(Number($("bt-scenario").value));
    $("bt-scenario-out").textContent = fmt(r.weight_betz_pct, 0) + "%";
    $("bt-readout").textContent =
      `Mezcla ${fmt(r.weight_betz_pct, 0)}% BETZ / ${fmt(100 - r.weight_betz_pct, 0)}% ` +
      `PEJ rebalanceada cada mes desde ${bt.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(bt.corr_betz_pej, 2)} mezclar reparte el envoltorio, no el riesgo ` +
      `de nicho: historia desde 2020, sin GFC.`;
    return r.cagr_pct;
  }
  $("bt-scenario").addEventListener("input", renderBtScenario);
  $("bt-controls").addEventListener("submit", e => e.preventDefault());
  renderBtScenario();
  $("bt-note").textContent = `${bt.start.slice(0, 4)} → ${bt.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const btChart = makeChart($("bt-chart"), $("bt-tip"), $("bt-chart-readout"), () => {
    const series = [];
    if ($("bt-show-betz").checked) series.push({ label: "BETZ apuestas/iGaming", color: "#14532d",
      width: 2.2, data: BT.series.betz, fmt: v => fmt(v, 2) + "×" });
    if ($("bt-show-pej").checked) series.push({ label: "PEJ ocio/entretenimiento", color: "#8c2f1b",
      width: 2.0, data: BT.series.pej, fmt: v => fmt(v, 2) + "×" });
    if ($("bt-show-xly").checked) series.push({ label: "XLY contraste", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: BT.series.xly, fmt: v => fmt(v, 2) + "×" });
    return { dates: BT.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["bt-show-betz", "bt-show-pej", "bt-show-xly"].forEach(id =>
    $(id).addEventListener("change", () => btChart.draw()));
  btChart.draw();
  $("bt-asset-table").querySelector("tbody").innerHTML =
    BT.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("bt-era-table").querySelector("tbody").innerHTML =
    BT.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.betz_pct)}">${signed(e.betz_pct, 0)}%</td>` +
      `<td class="${cls(e.pej_pct)}">${signed(e.pej_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_betz_spy, 2)}</td><td>${fmt(e.beta_pej_spy, 2)}</td></tr>`).join("");
  $("bt-facts").textContent =
    `PEJ en su propio bloque desde ${bt.pej_own_start.slice(0, 7)}: ` +
    `${fmt(bt.pej_own.multiple, 2)}×, CAGR ${fmt(bt.pej_own.cagr_pct, 1)}% ` +
    `(no comparable, con GFC). Beta rodante BETZ a SPY ` +
    `${fmt(bt.beta_roll36, 2)} (mediana ${fmt(bt.beta_roll36_median, 2)}); exceso ` +
    `BETZ/PEJ a 36 meses ${signed(bt.excess36_pct, 1)}%. Yield de distribución ` +
    `BETZ ${fmt(bt.betz_dist_yield_pct, 1)}% y PEJ ${fmt(bt.pej_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC; crecimiento null declarado si no hay base). ` +
    `Código: strategies/sports_betting_betz_pej.py.`;

  /* ============ CXLII. Crecimiento large VUG/IVW ============ */
  const gg = GG.current;
  $("gg-intro").innerHTML =
    `Dos definiciones de crecimiento large cap, desde ${gg.start.slice(0, 4)}: VUG ` +
    `(CRSP) rindió <strong>${fmt(gg.vug.multiple, 1)}×, CAGR ` +
    `${fmt(gg.vug.cagr_pct, 1)}%</strong> con vol ${fmt(gg.vug.vol_pct, 1)}%; IVW ` +
    `(S&amp;P 500 Growth) ${fmt(gg.ivw.multiple, 1)}×, ${fmt(gg.ivw.cagr_pct, 1)}%; ` +
    `IWF solo contraste ${fmt(gg.iwf.cagr_pct, 1)}% (crecimiento Russell ya en XXIV), ` +
    `SPY ${fmt(gg.spy.cagr_pct, 1)}% y VTV valor ${fmt(gg.vtv.cagr_pct, 1)}%. Betas a SPY ` +
    `${fmt(gg.beta_vug_spy, 2)}/${fmt(gg.beta_ivw_spy, 2)}, corr. VUG-IVW ` +
    `${fmt(gg.corr_vug_ivw, 2)}: crecimiento large, no defensa. Valor ya en CXXXVII.`;
  numbers("gg-numbers", [
    ["VUG CAGR", fmt(gg.vug.cagr_pct, 1) + "%", cls(gg.vug.cagr_pct)],
    ["IVW CAGR", fmt(gg.ivw.cagr_pct, 1) + "%", cls(gg.ivw.cagr_pct)],
    ["Beta VUG a SPY", fmt(gg.beta_vug_spy, 2), ""],
    ["Yield dist. VUG", fmt(gg.vug_dist_yield_pct, 1) + "%", ""],
  ]);
  function growthRow(w) { return nearest(GG.scenario_grid, "weight_vug_pct", w); }
  function renderGgScenario() {
    const r = growthRow(Number($("gg-scenario").value));
    $("gg-scenario-out").textContent = fmt(r.weight_vug_pct, 0) + "%";
    $("gg-readout").textContent =
      `Mezcla ${fmt(r.weight_vug_pct, 0)}% VUG / ${fmt(100 - r.weight_vug_pct, 0)}% ` +
      `IVW rebalanceada cada mes desde ${gg.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(gg.corr_vug_ivw, 2)} mezclar reparte la definición, no el riesgo ` +
      `large cap: común con GFC incluida.`;
    return r.cagr_pct;
  }
  $("gg-scenario").addEventListener("input", renderGgScenario);
  $("gg-controls").addEventListener("submit", e => e.preventDefault());
  renderGgScenario();
  $("gg-note").textContent = `${gg.start.slice(0, 4)} → ${gg.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const ggChart = makeChart($("gg-chart"), $("gg-tip"), $("gg-chart-readout"), () => {
    const series = [];
    if ($("gg-show-vug").checked) series.push({ label: "VUG crecimiento CRSP", color: "#14532d",
      width: 2.2, data: GG.series.vug, fmt: v => fmt(v, 2) + "×" });
    if ($("gg-show-ivw").checked) series.push({ label: "IVW crecimiento S&P 500", color: "#8c2f1b",
      width: 2.0, data: GG.series.ivw, fmt: v => fmt(v, 2) + "×" });
    if ($("gg-show-spy").checked) series.push({ label: "SPY amplio", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: GG.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: GG.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["gg-show-vug", "gg-show-ivw", "gg-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => ggChart.draw()));
  ggChart.draw();
  $("gg-asset-table").querySelector("tbody").innerHTML =
    GG.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("gg-era-table").querySelector("tbody").innerHTML =
    GG.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.vug_pct)}">${signed(e.vug_pct, 0)}%</td>` +
      `<td class="${cls(e.ivw_pct)}">${signed(e.ivw_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_vug_spy, 2)}</td><td>${fmt(e.beta_ivw_spy, 2)}</td></tr>`).join("");
  $("gg-facts").textContent =
    `IVW en su propio bloque desde ${gg.ivw_own_start.slice(0, 7)}: ` +
    `${fmt(gg.ivw_own.multiple, 1)}×, CAGR ${fmt(gg.ivw_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(gg.ivw_own.max_dd_monthly_pct, 0)}% (no comparable); IWF propio ` +
    `desde ${gg.iwf_own_start.slice(0, 7)}: CAGR ${fmt(gg.iwf_own.cagr_pct, 1)}%. ` +
    `Beta rodante VUG a SPY ${fmt(gg.beta_roll36, 2)} (mediana ` +
    `${fmt(gg.beta_roll36_median, 2)}); exceso VUG/IVW a 36 meses ` +
    `${signed(gg.excess36_pct, 1)}%. Crecimiento de distribución 2010–2025 VUG ` +
    `${fmt(gg.vug_dist_growth_pct, 1)}% contra IVW ${fmt(gg.ivw_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/growth_large_vug_ivw.py.`;

  window.FA_WAVE31 = { fedTaxRow, volumeRow, bettingRow, growthRow };
})();
