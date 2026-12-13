"use strict";
/* Finance Analytics ola 29 — ingresos/gasto público como cuota
   del PIB (CXXIX, distinto de deuda/déficit LIX), apertura
   comercial bruta (CXXX, balanza LX y términos CIV), espacio
   UFO/ARKX (CXXXI, ROKT contraste, defensa CI) y calidad
   large cap QUAL/SPHQ (CXXXII, MTUM solo contraste porque
   MTUM vs QUAL ya en XCVII). Datos reales FRED/yfinance;
   escenarios = consulta de tabla o mezcla histórica
   etiquetada. Validado en tests/validate_wave29.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const GV = window.GOVFLOWS_DATA, OP = window.TRADEOPENNESS_DATA,
        UF = window.SPACE_DATA, LQ = window.LARGECAPQUALITY_DATA;
  if (!GV || !OP || !UF || !LQ) {
    $("gv-intro").textContent = "No se pudieron cargar los datos de la ola 29. " +
      "Ejecuta macro/government_receipts_outlays.py, " +
      "macro/trade_openness_gdp.py, strategies/space_ufo_arkx.py y " +
      "strategies/largecap_quality_qual_sphq.py.";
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

  /* tira de edición CXXIX–CXXXII */
  $("strip-govflows").textContent =
    `gasto federal ${fmt(GV.current.fed_exp_share_pct, 1)}% del PIB · ingresos ${fmt(GV.current.fed_rec_share_pct, 1)}%`;
  $("strip-tradeopenness").textContent =
    `apertura ${fmt(OP.current.openness_pct, 1)}% del PIB · X ${fmt(OP.current.exp_share_pct, 1)}% M ${fmt(OP.current.imp_share_pct, 1)}%`;
  $("strip-space").textContent =
    `UFO ${fmt(UF.current.ufo.cagr_pct, 1)}% vs ARKX ${fmt(UF.current.arkx.cagr_pct, 1)}% CAGR`;
  $("strip-largecapquality").textContent =
    `QUAL ${fmt(LQ.current.qual.cagr_pct, 1)}% vs SPHQ ${fmt(LQ.current.sphq.cagr_pct, 1)}% CAGR`;

  /* ================= CXXIX. Ingresos y gasto público ================= */
  const gv = GV.current;
  $("gv-intro").innerHTML =
    `Flujos brutos, no deuda ni déficit, al ${gv.asof.slice(0, 7)}: ingresos ` +
    `federales <strong>${fmt(gv.fed_rec_share_pct, 1)}% del PIB (percentil ` +
    `${fmt(gv.fed_rec_percentile, 0)} desde 1947) y gasto federal ` +
    `${fmt(gv.fed_exp_share_pct, 1)}% (percentil ${fmt(gv.fed_exp_percentile, 0)}; ` +
    `máximo ${fmt(gv.fed_exp_max_pct, 1)}% en ${gv.fed_exp_max_date.slice(0, 7)}, ` +
    `mediana ${fmt(gv.fed_exp_median_pct, 1)}%)</strong>; estatal/local ` +
    `${fmt(gv.sl_rec_share_pct, 1)}% de ingresos y ${fmt(gv.sl_exp_share_pct, 1)}% ` +
    `de gasto. Suma bruta de gasto ${fmt(gv.gross_exp_share_pct, 1)}% del PIB ` +
    `(duplica grants-in-aid, no consolidada); consumo público ` +
    `${fmt(gv.gce_share_pct, 1)}%. Deuda/déficit ya en LIX. Gasto e ingresos ` +
    `federales se mueven juntos (corr. ${fmt(gv.corr_exp_rec_share, 2)}); ` +
    `forward SPY ${fmt(gv.corr_forward_spy, 2)} y PIB real ` +
    `${fmt(gv.corr_forward_gdp, 2)}: tamaño del Estado, no señal.`;
  numbers("gv-numbers", [
    ["Ingresos federales", fmt(gv.fed_rec_share_pct, 1) + "% PIB", ""],
    ["Gasto federal", fmt(gv.fed_exp_share_pct, 1) + "% PIB", ""],
    ["Gasto estatal/local", fmt(gv.sl_exp_share_pct, 1) + "% PIB", ""],
    ["Consumo público", fmt(gv.gce_share_pct, 1) + "% PIB", ""],
  ]);
  function govRow(v) { return nearest(GV.scenario_grid, "exp_share_pct", v); }
  function renderGvScenario() {
    const r = govRow(Number($("gv-scenario").value));
    $("gv-scenario-out").textContent = fmt(r.exp_share_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("gv-readout").textContent =
      `Gasto federal al ${fmt(r.exp_share_pct, 1)}% del PIB = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Estado grande = crisis ya gastada: consulta ` +
      `histórica, no señal.`;
    return r.gdp_fwd4_median_pct;
  }
  $("gv-scenario").addEventListener("input", renderGvScenario);
  $("gv-controls").addEventListener("submit", e => e.preventDefault());
  renderGvScenario();
  $("gv-note").textContent = `1947 → ${gv.asof.slice(0, 7)} · trimestral, % del PIB`;
  const gvChart = makeChart($("gv-chart"), $("gv-tip"), $("gv-chart-readout"), () => {
    const series = [];
    if ($("gv-show-fedrec").checked) series.push({ label: "Ingresos federales", color: "#14532d",
      width: 2.2, data: GV.series.fed_rec, fmt: v => fmt(v, 1) + "%" });
    if ($("gv-show-fedexp").checked) series.push({ label: "Gasto federal", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: GV.series.fed_exp, fmt: v => fmt(v, 1) + "%" });
    if ($("gv-show-slexp").checked) series.push({ label: "Gasto estatal/local", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: GV.series.sl_exp, fmt: v => fmt(v, 1) + "%" });
    return { dates: GV.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["gv-show-fedrec", "gv-show-fedexp", "gv-show-slexp"].forEach(id =>
    $(id).addEventListener("change", () => gvChart.draw()));
  gvChart.draw();
  $("gv-bucket-table").querySelector("tbody").innerHTML =
    GV.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("gv-era-table").querySelector("tbody").innerHTML =
    GV.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.fed_exp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.fed_exp_end_pct, 1)}%</td>` +
      `<td>${fmt(e.fed_rec_median_pct, 1)}%</td>` +
      `<td>${fmt(e.sl_exp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.gce_median_pct, 1)}%</td></tr>`).join("");
  $("gv-facts").textContent =
    `Ingresos fiscales ${fmt(gv.tax_share_pct, 1)}% de los ingresos federales; ` +
    `consumo ${fmt(gv.fed_cons_share_pct, 1)}% del gasto federal contra ` +
    `${fmt(gv.sl_cons_share_pct, 1)}% del estatal/local (el resto son ` +
    `transferencias e intereses). Ahorro corriente federal ` +
    `${signed(gv.fed_saving_share_pct, 1)}% del PIB y estatal/local ` +
    `${signed(gv.sl_saving_share_pct, 1)}% (NIPA, no déficit presupuestario). ` +
    `Año fiscal ${gv.fy_year}: ingresos ${fmt(gv.fy_rec_pct, 1)}% y outlays ` +
    `${fmt(gv.fy_out_pct, 1)}% del PIB. Gasto federal mínimo ` +
    `${fmt(gv.fed_exp_min_pct, 1)}% en ${gv.fed_exp_min_date.slice(0, 7)}. ` +
    `Código: macro/government_receipts_outlays.py.`;

  /* ================= CXXX. Apertura comercial ================= */
  const op = OP.current;
  $("op-intro").innerHTML =
    `Cuánto comercio hay, no cuánto se gana neto, al ${op.asof.slice(0, 7)}: ` +
    `exportaciones <strong>${fmt(op.exp_share_pct, 1)}% del PIB e importaciones ` +
    `${fmt(op.imp_share_pct, 1)}%, apertura bruta ${fmt(op.openness_pct, 1)}% ` +
    `(percentil ${fmt(op.openness_percentile, 0)} desde 1947; máximo ` +
    `${fmt(op.openness_max_pct, 1)}% en ${op.openness_max_date.slice(0, 7)}, ` +
    `mediana ${fmt(op.openness_median_pct, 1)}%)</strong>. Neto ` +
    `${signed(op.net_share_pct, 1)}% del PIB: bienes ` +
    `${signed(op.goods_balance_share_pct, 1)}% y servicios ` +
    `${signed(op.services_balance_share_pct, 1)}% (residuo etiquetado). ` +
    `Balanza ya en LX y términos en CIV. Apertura y neto se mueven en ` +
    `sentidos opuestos (corr. ${fmt(op.corr_openness_net, 2)}); forward SPY ` +
    `${fmt(op.corr_forward_spy, 2)}.`;
  numbers("op-numbers", [
    ["Exportaciones", fmt(op.exp_share_pct, 1) + "% PIB", ""],
    ["Importaciones", fmt(op.imp_share_pct, 1) + "% PIB", ""],
    ["Apertura (X+M)", fmt(op.openness_pct, 1) + "% PIB", ""],
    ["Neto", signed(op.net_share_pct, 1) + "% PIB", cls(op.net_share_pct)],
  ]);
  function opennessRow(v) { return nearest(OP.scenario_grid, "openness_pct", v); }
  function renderOpScenario() {
    const r = opennessRow(Number($("op-scenario").value));
    $("op-scenario-out").textContent = fmt(r.openness_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("op-readout").textContent =
      `Apertura al ${fmt(r.openness_pct, 1)}% del PIB = régimen «${r.bucket}» ` +
      `(${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por publicación): el ` +
      `PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% a 4 trimestres, ` +
      `${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Apertura alta = ciclo global maduro: consulta ` +
      `histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("op-scenario").addEventListener("input", renderOpScenario);
  $("op-controls").addEventListener("submit", e => e.preventDefault());
  renderOpScenario();
  $("op-note").textContent = `1947 → ${op.asof.slice(0, 7)} · trimestral, % del PIB`;
  const opChart = makeChart($("op-chart"), $("op-tip"), $("op-chart-readout"), () => {
    const series = [];
    if ($("op-show-exp").checked) series.push({ label: "Exportaciones / PIB", color: "#14532d",
      width: 2.2, data: OP.series.exports, fmt: v => fmt(v, 1) + "%" });
    if ($("op-show-imp").checked) series.push({ label: "Importaciones / PIB", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: OP.series.imports, fmt: v => fmt(v, 1) + "%" });
    if ($("op-show-open").checked) series.push({ label: "Apertura (X+M) / PIB", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: OP.series.openness, fmt: v => fmt(v, 1) + "%" });
    return { dates: OP.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["op-show-exp", "op-show-imp", "op-show-open"].forEach(id =>
    $(id).addEventListener("change", () => opChart.draw()));
  opChart.draw();
  $("op-bucket-table").querySelector("tbody").innerHTML =
    OP.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("op-era-table").querySelector("tbody").innerHTML =
    OP.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.openness_median_pct, 1)}%</td>` +
      `<td>${fmt(e.openness_end_pct, 1)}%</td>` +
      `<td>${fmt(e.exp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.imp_median_pct, 1)}%</td>` +
      `<td>${signed(e.net_median_pct, 1)}%</td></tr>`).join("");
  $("op-facts").textContent =
    `Bienes: exportaciones ${fmt(op.exp_goods_share_pct, 1)}% e importaciones ` +
    `${fmt(op.imp_goods_share_pct, 1)}% del PIB; servicios (residuo): ` +
    `${fmt(op.exp_services_share_pct, 1)}% y ${fmt(op.imp_services_share_pct, 1)}%. ` +
    `Volumen real interanual: exportaciones ${signed(op.exp_real_yoy_pct, 1)}% e ` +
    `importaciones ${signed(op.imp_real_yoy_pct, 1)}% (nominal ` +
    `${signed(op.exp_yoy_pct, 1)}%/${signed(op.imp_yoy_pct, 1)}%). Apertura ` +
    `mínima ${fmt(op.openness_min_pct, 1)}% en ${op.openness_min_date.slice(0, 7)}. ` +
    `Código: macro/trade_openness_gdp.py.`;

  /* ================= CXXXI. Espacio UFO/ARKX ================= */
  const uf = UF.current;
  $("uf-intro").innerHTML =
    `Espacio indexado o activo, desde ${uf.start.slice(0, 4)}: UFO rindió ` +
    `<strong>${fmt(uf.ufo.multiple, 2)}×, CAGR ${fmt(uf.ufo.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(uf.ufo.vol_pct, 0)}% y DD mensual ${fmt(uf.ufo.max_dd_monthly_pct, 0)}%; ` +
    `ARKX ${fmt(uf.arkx.multiple, 2)}×, ${fmt(uf.arkx.cagr_pct, 1)}%; ROKT ` +
    `(contraste) ${fmt(uf.rokt.cagr_pct, 1)}%, QQQ ${fmt(uf.qqq.cagr_pct, 1)}% y ` +
    `SPY ${fmt(uf.spy.cagr_pct, 1)}%. Corr. UFO-ARKX ${fmt(uf.corr_ufo_arkx, 2)}, ` +
    `con ROKT ${fmt(uf.corr_ufo_rokt, 2)}/${fmt(uf.corr_arkx_rokt, 2)}: mismo ` +
    `riesgo temático, betas a ROKT ${fmt(uf.beta_ufo_rokt, 2)}/` +
    `${fmt(uf.beta_arkx_rokt, 2)}. Sin sección previa de espacio; defensa ya en CI.`;
  numbers("uf-numbers", [
    ["UFO CAGR", fmt(uf.ufo.cagr_pct, 1) + "%", cls(uf.ufo.cagr_pct)],
    ["ARKX CAGR", fmt(uf.arkx.cagr_pct, 1) + "%", cls(uf.arkx.cagr_pct)],
    ["Corr. UFO-ARKX", fmt(uf.corr_ufo_arkx, 2), ""],
    ["DD mensual ARKX", fmt(uf.arkx.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function spaceRow(w) { return nearest(UF.scenario_grid, "weight_ufo_pct", w); }
  function renderUfScenario() {
    const r = spaceRow(Number($("uf-scenario").value));
    $("uf-scenario-out").textContent = fmt(r.weight_ufo_pct, 0) + "%";
    $("uf-readout").textContent =
      `Mezcla ${fmt(r.weight_ufo_pct, 0)}% UFO / ${fmt(100 - r.weight_ufo_pct, 0)}% ` +
      `ARKX rebalanceada cada mes desde ${uf.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(uf.corr_ufo_arkx, 2)} mezclar reparte el envoltorio, no el riesgo ` +
      `espacial: historia desde 2021, sin GFC.`;
    return r.cagr_pct;
  }
  $("uf-scenario").addEventListener("input", renderUfScenario);
  $("uf-controls").addEventListener("submit", e => e.preventDefault());
  renderUfScenario();
  $("uf-note").textContent = `${uf.start.slice(0, 4)} → ${uf.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const ufChart = makeChart($("uf-chart"), $("uf-tip"), $("uf-chart-readout"), () => {
    const series = [];
    if ($("uf-show-ufo").checked) series.push({ label: "UFO espacio indexado", color: "#14532d",
      width: 2.2, data: UF.series.ufo, fmt: v => fmt(v, 2) + "×" });
    if ($("uf-show-arkx").checked) series.push({ label: "ARKX espacio activo", color: "#8c2f1b",
      width: 2.0, data: UF.series.arkx, fmt: v => fmt(v, 2) + "×" });
    if ($("uf-show-rokt").checked) series.push({ label: "ROKT contraste", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: UF.series.rokt, fmt: v => fmt(v, 2) + "×" });
    return { dates: UF.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["uf-show-ufo", "uf-show-arkx", "uf-show-rokt"].forEach(id =>
    $(id).addEventListener("change", () => ufChart.draw()));
  ufChart.draw();
  $("uf-asset-table").querySelector("tbody").innerHTML =
    UF.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_rokt, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("uf-era-table").querySelector("tbody").innerHTML =
    UF.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.ufo_pct)}">${signed(e.ufo_pct, 0)}%</td>` +
      `<td class="${cls(e.arkx_pct)}">${signed(e.arkx_pct, 0)}%</td>` +
      `<td class="${cls(e.rokt_pct)}">${signed(e.rokt_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_ufo_rokt, 2)}</td><td>${fmt(e.beta_arkx_rokt, 2)}</td></tr>`).join("");
  $("uf-facts").textContent =
    `UFO en su propio bloque desde ${uf.ufo_own_start.slice(0, 7)}: ` +
    `${fmt(uf.ufo_own.multiple, 2)}×, CAGR ${fmt(uf.ufo_own.cagr_pct, 1)}%, vol ` +
    `${fmt(uf.ufo_own.vol_pct, 0)}% (no comparable con el bloque común). ` +
    `Beta rodante UFO a ROKT ${fmt(uf.beta_roll36, 2)} (mediana ` +
    `${fmt(uf.beta_roll36_median, 2)}); exceso UFO/ARKX a 36 meses ` +
    `${signed(uf.excess36_pct, 1)}%, ratio en ${fmt(uf.ratio_end, 2)} tras pico ` +
    `${fmt(uf.ratio_max, 2)} en ${uf.ratio_max_date.slice(0, 7)}. Yield de ` +
    `distribución UFO ${fmt(uf.ufo_dist_yield_pct, 1)}% y ARKX ` +
    `${fmt(uf.arkx_dist_yield_pct, 1)}% (sin distribuciones; crecimiento null ` +
    `declarado, TTM no SEC). Código: strategies/space_ufo_arkx.py.`;

  /* ================= CXXXII. Calidad large QUAL/SPHQ ================= */
  const lq = LQ.current;
  $("lq-intro").innerHTML =
    `Dos definiciones de calidad large cap, desde ${lq.start.slice(0, 4)}: QUAL ` +
    `(MSCI) rindió <strong>${fmt(lq.qual.multiple, 1)}×, CAGR ` +
    `${fmt(lq.qual.cagr_pct, 1)}%</strong> con vol ${fmt(lq.qual.vol_pct, 1)}%; SPHQ ` +
    `(S&amp;P 500 Quality) ${fmt(lq.sphq.multiple, 1)}×, ${fmt(lq.sphq.cagr_pct, 1)}%; ` +
    `MTUM solo contraste ${fmt(lq.mtum.cagr_pct, 1)}% (MTUM vs QUAL ya en XCVII), ` +
    `SPY ${fmt(lq.spy.cagr_pct, 1)}% y QQQ ${fmt(lq.qqq.cagr_pct, 1)}%. Betas a SPY ` +
    `${fmt(lq.beta_qual_spy, 2)}/${fmt(lq.beta_sphq_spy, 2)}, corr. QUAL-SPHQ ` +
    `${fmt(lq.corr_qual_sphq, 2)} y con MTUM ${fmt(lq.corr_qual_mtum, 2)}: calidad ` +
    `large, no defensa. Small calidad ya en CXXII, mid en CXXVII, SCHD en LXXXII.`;
  numbers("lq-numbers", [
    ["QUAL CAGR", fmt(lq.qual.cagr_pct, 1) + "%", cls(lq.qual.cagr_pct)],
    ["SPHQ CAGR", fmt(lq.sphq.cagr_pct, 1) + "%", cls(lq.sphq.cagr_pct)],
    ["Beta QUAL a SPY", fmt(lq.beta_qual_spy, 2), ""],
    ["Yield dist. QUAL", fmt(lq.qual_dist_yield_pct, 1) + "%", ""],
  ]);
  function qualityRow(w) { return nearest(LQ.scenario_grid, "weight_qual_pct", w); }
  function renderLqScenario() {
    const r = qualityRow(Number($("lq-scenario").value));
    $("lq-scenario-out").textContent = fmt(r.weight_qual_pct, 0) + "%";
    $("lq-readout").textContent =
      `Mezcla ${fmt(r.weight_qual_pct, 0)}% QUAL / ${fmt(100 - r.weight_qual_pct, 0)}% ` +
      `SPHQ rebalanceada cada mes desde ${lq.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(lq.corr_qual_sphq, 2)} mezclar reparte la definición, no el riesgo ` +
      `large cap: común sin GFC (SPHQ propio desde 2005 sí la incluye).`;
    return r.cagr_pct;
  }
  $("lq-scenario").addEventListener("input", renderLqScenario);
  $("lq-controls").addEventListener("submit", e => e.preventDefault());
  renderLqScenario();
  $("lq-note").textContent = `${lq.start.slice(0, 4)} → ${lq.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const lqChart = makeChart($("lq-chart"), $("lq-tip"), $("lq-chart-readout"), () => {
    const series = [];
    if ($("lq-show-qual").checked) series.push({ label: "QUAL calidad MSCI", color: "#14532d",
      width: 2.2, data: LQ.series.qual, fmt: v => fmt(v, 2) + "×" });
    if ($("lq-show-sphq").checked) series.push({ label: "SPHQ calidad S&P 500", color: "#8c2f1b",
      width: 2.0, data: LQ.series.sphq, fmt: v => fmt(v, 2) + "×" });
    if ($("lq-show-spy").checked) series.push({ label: "SPY amplio", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: LQ.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: LQ.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["lq-show-qual", "lq-show-sphq", "lq-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => lqChart.draw()));
  lqChart.draw();
  $("lq-asset-table").querySelector("tbody").innerHTML =
    LQ.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("lq-era-table").querySelector("tbody").innerHTML =
    LQ.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.qual_pct)}">${signed(e.qual_pct, 0)}%</td>` +
      `<td class="${cls(e.sphq_pct)}">${signed(e.sphq_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_qual_spy, 2)}</td><td>${fmt(e.beta_sphq_spy, 2)}</td></tr>`).join("");
  $("lq-facts").textContent =
    `SPHQ en su propio bloque desde ${lq.sphq_own_start.slice(0, 7)} (con GFC): ` +
    `${fmt(lq.sphq_own.multiple, 1)}×, CAGR ${fmt(lq.sphq_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(lq.sphq_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
    `JQUA propio desde ${lq.jqua_own_start.slice(0, 7)}: CAGR ` +
    `${fmt(lq.jqua_own.cagr_pct, 1)}%. Beta rodante QUAL a SPY ` +
    `${fmt(lq.beta_roll36, 2)} (mediana ${fmt(lq.beta_roll36_median, 2)}); exceso ` +
    `QUAL/SPHQ a 36 meses ${signed(lq.excess36_pct, 1)}%. Crecimiento de ` +
    `distribución 2016–2025 QUAL ${fmt(lq.qual_dist_growth_pct, 1)}% contra SPHQ ` +
    `${fmt(lq.sphq_dist_growth_pct, 1)}% (yield TTM, no SEC). ` +
    `Código: strategies/largecap_quality_qual_sphq.py.`;

  window.FA_WAVE29 = { govRow, opennessRow, spaceRow, qualityRow };
})();
