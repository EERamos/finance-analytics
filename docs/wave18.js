"use strict";
/* Finance Analytics ola 18 — ahorro personal (LXXIV), inventarios
   (LXXV), municipales MUB vs AGG (LXXVI) y high yield vs IG
   (LXXVII). Datos reales FRED/yfinance; escenarios = consulta de
   tabla o aritmética etiquetada (base 2019, tramo supuesto, beta).
   Validado en tests/validate_wave18.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const SAV = window.SAVINGS_DATA, INV = window.INVENTORIES_DATA,
        MUNI = window.MUNI_DATA, HY = window.HIGHYIELD_DATA;
  if (!SAV || !INV || !MUNI || !HY) {
    $("sav-intro").textContent = "No se pudieron cargar los datos de la ola 18. " +
      "Ejecuta macro/personal_savings.py, macro/inventories_cycle.py, " +
      "strategies/municipal_bonds.py y risk/high_yield_vs_ig.py.";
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

  /* tira de edición LXXIV–LXXVII */
  $("strip-savings").textContent =
    `ahorro ${fmt(SAV.current.rate_pct, 1)}% · ingreso real ${signed(SAV.current.rdpi_yoy_pct, 1)}% i.a.`;
  $("strip-inventories").textContent =
    `inventarios/ventas ${fmt(INV.current.isr, 2)} · IPMAN ${signed(INV.current.ipman_yoy_pct, 1)}% i.a.`;
  $("strip-muni").textContent =
    `MUB yield dist. ${fmt(MUNI.current.mub_dist_yield_pct, 1)}% · equilibrio tramo ${fmt(MUNI.current.breakeven_bracket_pct, 0)}%`;
  $("strip-highyield").textContent =
    `HYG CAGR ${fmt(HY.current.hyg.cagr_pct, 1)}% vs LQD ${fmt(HY.current.lqd.cagr_pct, 1)}% · OAS HY ${fmt(HY.current.hy_oas_pct, 1)}%`;

  /* ================= LXXIV. Ahorro personal ================= */
  const sav = SAV.current;
  $("sav-intro").innerHTML =
    `El hogar ahorra <strong>${fmt(sav.rate_pct, 1)}% de su ingreso disponible</strong> al ` +
    `${sav.asof.slice(0, 7)} (percentil ${fmt(sav.rate_percentile, 0)} desde 1959; mediana ` +
    `${fmt(sav.rate_median_pct, 1)}%, máximo ${fmt(sav.rate_max_pct, 0)}% en ` +
    `${sav.rate_max_date.slice(0, 7)} y mínimo ${fmt(sav.rate_min_pct, 1)}% en ` +
    `${sav.rate_min_date.slice(0, 4)}). El ingreso real crece ` +
    `${signed(sav.rdpi_yoy_pct, 1)}% interanual contra mediana de ` +
    `${fmt(sav.rdpi_yoy_median_pct, 1)}%. El famoso «ahorro excedente» pandémico, medido ` +
    `como aritmética contra la tasa media de 2019 (${fmt(sav.rate_2019_mean_pct, 1)}%), ` +
    `llegó a ${fmt(sav.excess_peak_trn, 1)} billones USD en ` +
    `${sav.excess_peak_date.slice(0, 7)} y hoy queda en ~${fmt(sav.excess_now_trn, 1)}: ` +
    `con esa base, el colchón se agotó. Otra base, otro titular — por eso se declara.`;
  numbers("sav-numbers", [
    ["Tasa de ahorro", fmt(sav.rate_pct, 1) + "%", ""],
    ["Mediana desde 1959", fmt(sav.rate_median_pct, 1) + "%", ""],
    ["Ingreso real i.a.", signed(sav.rdpi_yoy_pct, 1) + "%", cls(sav.rdpi_yoy_pct)],
    ["Excedente vs 2019", fmt(sav.excess_now_trn, 1) + " billones USD", ""],
  ]);
  function savingsRow(ratePct) {
    return nearest(SAV.scenario_grid, "rate_pct", ratePct);
  }
  function renderSavScenario() {
    const r = savingsRow(Number($("sav-scenario").value));
    $("sav-scenario-out").textContent = fmt(r.rate_pct, 0) + "% del ingreso";
    $("sav-readout").textContent =
      `Ahorrar ${fmt(r.rate_pct, 0)}% del ingreso disponible actual ` +
      `(${fmt(sav.dspi_trn_saar, 1)} billones USD SAAR) serían ` +
      `${fmt(r.monthly_saving_bn, 0)} mil M USD al mes, un excedente de ` +
      `${signed(r.excess_monthly_bn, 0)} mil M/mes contra la base 2019 ` +
      `(${fmt(sav.rate_2019_mean_pct, 1)}%). Es el bucket histórico «${r.bucket}» ` +
      `(${fmt(r.months, 0)} meses): el ingreso real creció mediano ` +
      `${signed(r.rdpi_fwd12_median_pct, 1)}% en los 12 meses siguientes (solapado). ` +
      `Aritmética etiquetada, no previsión del consumo.`;
    return r.excess_monthly_bn;
  }
  $("sav-scenario").addEventListener("input", renderSavScenario);
  $("sav-controls").addEventListener("submit", e => e.preventDefault());
  renderSavScenario();
  $("sav-note").textContent = `1990 → ${sav.asof.slice(0, 7)} · mensual, % (gráfica; historia desde 1959 en tablas)`;
  const savChart = makeChart($("sav-chart"), $("sav-tip"), $("sav-chart-readout"), () => {
    const series = [];
    if ($("sav-show-rate").checked) series.push({ label: "Tasa de ahorro", color: "#14532d",
      width: 2.2, data: SAV.series.rate, fmt: v => fmt(v, 1) + "%" });
    if ($("sav-show-rdpi").checked) series.push({ label: "Ingreso real i.a.", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: SAV.series.rdpi_yoy,
      fmt: v => signed(v, 1) + "%" });
    return { dates: SAV.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["sav-show-rate", "sav-show-rdpi"].forEach(id =>
    $(id).addEventListener("change", () => savChart.draw()));
  savChart.draw();
  $("sav-era-table").querySelector("tbody").innerHTML =
    SAV.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.rate_mean_pct, 1)}%</td>` +
      `<td>${fmt(e.rate_min_pct, 1)}%</td><td>${fmt(e.rate_max_pct, 1)}%</td>` +
      `<td>${signed(e.rdpi_yoy_mean_pct, 1)}%</td></tr>`).join("");
  $("sav-bucket-table").querySelector("tbody").innerHTML =
    SAV.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td>${fmt(b.rate_median_pct, 1)}%</td>` +
      `<td class="${cls(b.rdpi_fwd12_median_pct)}">${signed(b.rdpi_fwd12_median_pct, 1)}%</td>` +
      `<td>${fmt(b.rdpi_fwd12_pct_positive, 0)}%</td></tr>`).join("");
  $("sav-facts").textContent =
    `La tasa baja no anuncia ingreso débil: corr. tasa con ingreso real +12 meses ` +
    `${fmt(sav.corr_rate_rdpi_fwd12, 2)} (${fmt(sav.months, 0)} meses) y el bucket <4% ` +
    `tuvo ingreso real positivo el ${fmt(SAV.buckets[0].rdpi_fwd12_pct_positive, 0)}% de ` +
    `las veces — ahorrar poco suele ser síntoma de confianza o de precios, no causa. ` +
    `Ahorro en dólares ${fmt(sav.psave_bn_saar, 0)} mil M SAAR sobre ingreso nominal ` +
    `${signed(sav.dspi_yoy_pct, 1)}% i.a. El excedente acumulado desde 2020-03 contra ` +
    `2019 se dibujó ${fmt(sav.excess_drawn_trn, 1)} billones desde su pico: la marea ` +
    `pandémica, con esta base, ya salió. Código: macro/personal_savings.py.`;

  /* ================= LXXV. Inventarios ================= */
  const inv = INV.current;
  $("inv-intro").innerHTML =
    `Hay <strong>${fmt(inv.isr, 2)} meses de ventas en inventarios</strong> al ` +
    `${inv.asof.slice(0, 7)} (percentil ${fmt(inv.isr_percentile, 0)} desde 1992; mediana ` +
    `${fmt(inv.isr_median, 2)}, máximo ${fmt(inv.isr_max, 2)} en ` +
    `${inv.isr_max_date.slice(0, 7)}), ${signed(inv.isr_yoy_pct, 1)}% interanual: las ` +
    `estanterías se están vaciando, no llenando. Por sector, manufactura ` +
    `${fmt(inv.mfg, 2)}, minorista ${fmt(inv.retail, 2)} y mayorista ` +
    `${fmt(inv.wholesale, 2)}; inventarios totales ${fmt(inv.businv_trn, 1)} billones USD. ` +
    `La producción manufacturera crece ${signed(inv.ipman_yoy_pct, 1)}% i.a. El ratio ` +
    `medio en recesión (${fmt(inv.isr_recession_mean, 2)}) apenas supera al de expansión ` +
    `(${fmt(inv.isr_expansion_mean, 2)}): el nivel no avisa, el cambio sí coincide.`;
  numbers("inv-numbers", [
    ["Inventarios/ventas", fmt(inv.isr, 2), ""],
    ["Cambio interanual", signed(inv.isr_yoy_pct, 1) + "%", cls(inv.isr_yoy_pct)],
    ["IPMAN i.a.", signed(inv.ipman_yoy_pct, 1) + "%", cls(inv.ipman_yoy_pct)],
    ["Inventarios totales", fmt(inv.businv_trn, 1) + " billones USD", ""],
  ]);
  function inventoriesRow(isrYoy) {
    return nearest(INV.scenario_grid, "isr_yoy_pct", isrYoy);
  }
  function renderInvScenario() {
    const r = inventoriesRow(Number($("inv-scenario").value));
    $("inv-scenario-out").textContent = signed(r.isr_yoy_pct, 0) + "% i.a.";
    $("inv-readout").textContent =
      `Ratio inventarios/ventas moviéndose ${signed(r.isr_yoy_pct, 0)}% interanual = ` +
      `bucket «${r.bucket}» (${fmt(r.months, 0)} meses desde 1992): la producción ` +
      `manufacturera rindió mediana ${signed(r.ipman_fwd6_median_pct, 1)}% en los 6 meses ` +
      `siguientes y el ${fmt(r.recession_share_pct, 0)}% de esos meses fueron de recesión ` +
      `NBER (solapado). Ratio subiendo = ventas que no llegan o stock que sobra; ` +
      `consulta histórica, no previsión.`;
    return r.ipman_fwd6_median_pct;
  }
  $("inv-scenario").addEventListener("input", renderInvScenario);
  $("inv-controls").addEventListener("submit", e => e.preventDefault());
  renderInvScenario();
  $("inv-note").textContent = `1992 → ${inv.asof.slice(0, 7)} · mensual, meses de ventas`;
  const invChart = makeChart($("inv-chart"), $("inv-tip"), $("inv-chart-readout"), () => {
    const series = [];
    if ($("inv-show-isr").checked) series.push({ label: "Total ISRATIO", color: "#14532d",
      width: 2.2, data: INV.series.isr, fmt: v => fmt(v, 2) });
    if ($("inv-show-ret").checked) series.push({ label: "Minorista", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: INV.series.retail, fmt: v => fmt(v, 2) });
    if ($("inv-show-mfg").checked) series.push({ label: "Manufactura", color: "#b07d2b",
      width: 1.8, dash: [2, 3], data: INV.series.mfg, fmt: v => fmt(v, 2) });
    return { dates: INV.series.dates, series,
             yFmt: v => fmt(v, 1) };
  });
  ["inv-show-isr", "inv-show-ret", "inv-show-mfg"].forEach(id =>
    $(id).addEventListener("change", () => invChart.draw()));
  invChart.draw();
  $("inv-bucket-table").querySelector("tbody").innerHTML =
    INV.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.ipman_fwd6_median_pct)}">${signed(b.ipman_fwd6_median_pct, 1)}%</td>` +
      `<td>${fmt(b.ipman_fwd6_pct_positive, 0)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("inv-episode-table").querySelector("tbody").innerHTML =
    INV.episodes.map(e =>
      `<tr><td>${e.start.slice(0, 7)}</td><td>${fmt(e.isr_12m_before, 2)}</td>` +
      `<td>${fmt(e.isr_at_start, 2)}</td><td>${fmt(e.isr_max_in, 2)}</td>` +
      `<td>${e.isr_max_date.slice(0, 7)}</td></tr>`).join("");
  $("inv-facts").textContent =
    `Enlace con la fábrica: corr. cambio interanual del ratio con IPMAN i.a. ` +
    `${fmt(inv.corr_same, 2)} contemporánea y mínima ${fmt(inv.best_lag_corr, 2)} a ` +
    `${fmt(inv.best_lag_months, 0)} mes de rezago (${fmt(inv.common_months, 0)} meses): ` +
    `coincide, no adelanta un año. En 2008 el ratio estaba en ` +
    `${fmt(INV.episodes[1].isr_at_start, 2)} al empezar la recesión y tocó ` +
    `${fmt(INV.episodes[1].isr_max_in, 2)} dentro: el stock sobra cuando las ventas ya ` +
    `cayeron. Solo 3 recesiones en la muestra desde 1992 y ${fmt(inv.recession_months, 0)} ` +
    `meses recesivos: poca estadística, declarado. Código: macro/inventories_cycle.py.`;

  /* ================= LXXVI. Municipales MUB vs AGG ================= */
  const mu = MUNI.current;
  $("muni-intro").innerHTML =
    `El municipal no gana por retorno, gana (o no) por impuesto: desde ` +
    `${mu.start.slice(0, 4)} MUB rindió <strong>CAGR ${fmt(mu.mub.cagr_pct, 1)}%</strong> ` +
    `(vol ${fmt(mu.mub.vol_pct, 1)}%, drawdown mensual ${fmt(mu.mub.max_dd_monthly_pct, 0)}%) ` +
    `contra AGG ${fmt(mu.agg.cagr_pct, 1)}% (vol ${fmt(mu.agg.vol_pct, 1)}%, DD ` +
    `${fmt(mu.agg.max_dd_monthly_pct, 0)}%), antes de impuestos y con duración/crédito ` +
    `distintos. El yield de distribución TTM es ${fmt(mu.mub_dist_yield_pct, 1)}% en MUB ` +
    `contra ${fmt(mu.agg_dist_yield_pct, 1)}% en AGG: el tramo federal de equilibrio es ` +
    `<strong>${fmt(mu.breakeven_bracket_pct, 0)}%</strong>. Por encima, el exento paga más ` +
    `tras impuesto; por debajo, el gravable. Yield de distribución, no SEC ni YTM.`;
  numbers("muni-numbers", [
    ["MUB CAGR", fmt(mu.mub.cagr_pct, 1) + "%", cls(mu.mub.cagr_pct)],
    ["AGG CAGR", fmt(mu.agg.cagr_pct, 1) + "%", cls(mu.agg.cagr_pct)],
    ["Yield dist. MUB", fmt(mu.mub_dist_yield_pct, 1) + "%", ""],
    ["Equilibrio tramo", fmt(mu.breakeven_bracket_pct, 0) + "%", ""],
  ]);
  function muniRow(bracketPct) {
    return nearest(MUNI.scenario_grid, "bracket_pct", bracketPct);
  }
  function renderMuniScenario() {
    const r = muniRow(Number($("muni-scenario").value));
    $("muni-scenario-out").textContent = fmt(r.bracket_pct, 0) + "% federal supuesto";
    $("muni-readout").textContent =
      `Con tramo federal supuesto del ${fmt(r.bracket_pct, 0)}%: el yield de distribución ` +
      `de MUB (${fmt(mu.mub_dist_yield_pct, 1)}%, exento federal) equivale a un gravable ` +
      `del ${fmt(r.tey_pct, 1)}% (aritmética yield/(1−tramo)), mientras AGG ` +
      `(${fmt(mu.agg_dist_yield_pct, 1)}%) deja ${fmt(r.agg_after_tax_pct, 1)}% tras ` +
      `impuesto. Ignora impuesto estatal — AGG lleva Tesoros exentos estatales y MUB ` +
      `puede tributar en tu estado —, AMT y NIIT. No es asesoramiento fiscal.`;
    return r.tey_pct;
  }
  $("muni-scenario").addEventListener("input", renderMuniScenario);
  $("muni-controls").addEventListener("submit", e => e.preventDefault());
  renderMuniScenario();
  $("muni-note").textContent = `${mu.start.slice(0, 4)} → ${mu.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const muniChart = makeChart($("muni-chart"), $("muni-tip"), $("muni-chart-readout"), () => {
    const series = [];
    if ($("muni-show-mub").checked) series.push({ label: "MUB (municipal)", color: "#14532d",
      width: 2.2, data: MUNI.series.mub, fmt: v => fmt(v, 2) + "×" });
    if ($("muni-show-agg").checked) series.push({ label: "AGG (agregado)", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: MUNI.series.agg, fmt: v => fmt(v, 2) + "×" });
    return { dates: MUNI.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["muni-show-mub", "muni-show-agg"].forEach(id =>
    $(id).addEventListener("change", () => muniChart.draw()));
  muniChart.draw();
  $("muni-era-table").querySelector("tbody").innerHTML =
    MUNI.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.mub_pct)}">${signed(e.mub_pct, 0)}%</td>` +
      `<td class="${cls(e.agg_pct)}">${signed(e.agg_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td></tr>`).join("");
  $("muni-bracket-table").querySelector("tbody").innerHTML =
    MUNI.scenario_grid.filter(g => g.bracket_pct % 10 === 0 || g.bracket_pct === 22)
      .map(g =>
        `<tr><td>${fmt(g.bracket_pct, 0)}%</td><td>${fmt(g.tey_pct, 1)}%</td>` +
        `<td>${fmt(g.muni_after_tax_pct, 1)}%</td>` +
        `<td>${fmt(g.agg_after_tax_pct, 1)}%</td></tr>`).join("");
  $("muni-facts").textContent =
    `Corr. mensual MUB-AGG ${fmt(mu.corr_mub_agg, 2)}; con SPY, MUB ` +
    `${fmt(mu.corr_mub_spy, 2)} y AGG ${fmt(mu.corr_agg_spy, 2)}: ninguno cubre la bolsa, ` +
    `ambos amortiguan. En 2020–2022 MUB cayó ${signed(MUNI.eras[2].mub_pct, 0)}% contra ` +
    `${signed(MUNI.eras[2].agg_pct, 0)}% de AGG (menos duración, no magia fiscal). ` +
    `Precios sin ajustar al corte: MUB ${fmt(mu.mub_price_unadj, 1)} USD, AGG ` +
    `${fmt(mu.agg_price_unadj, 1)} USD. El equilibrio del ` +
    `${fmt(mu.breakeven_bracket_pct, 0)}% se mueve con cada distribución: es foto, no ` +
    `constante. Código: strategies/municipal_bonds.py.`;

  /* ================= LXXVII. High yield vs IG ================= */
  const hy = HY.current;
  $("hyq-intro").innerHTML =
    `El high yield cobra cupón y devuelve precio: desde ${hy.start.slice(0, 4)} HYG rindió ` +
    `<strong>CAGR ${fmt(hy.hyg.cagr_pct, 1)}%</strong> (vol ${fmt(hy.hyg.vol_pct, 0)}%, DD ` +
    `mensual ${fmt(hy.hyg.max_dd_monthly_pct, 0)}%) contra LQD ` +
    `${fmt(hy.lqd.cagr_pct, 1)}% (vol ${fmt(hy.lqd.vol_pct, 0)}%, DD ` +
    `${fmt(hy.lqd.max_dd_monthly_pct, 0)}%). Descomposición proxy: HYG carry realizado ` +
    `${signed(hy.hyg.carry_ann_pct, 1)}% anual y precio ${signed(hy.hyg.price_ann_pct, 1)}%; ` +
    `LQD carry ${signed(hy.lqd.carry_ann_pct, 1)}% y precio ` +
    `${signed(hy.lqd.price_ann_pct, 1)}%. Y no es solo crédito: beta a IEF de ` +
    `${fmt(hy.lqd.beta_ief, 1)} en LQD contra ${fmt(hy.hyg.beta_ief, 1)} en HYG — el IG ` +
    `es duración con spread, el HY es bolsa con cupón (corr. SPY ` +
    `${fmt(hy.hyg.corr_spy, 2)} vs ${fmt(hy.lqd.corr_spy, 2)}).`;
  numbers("hyq-numbers", [
    ["HYG CAGR", fmt(hy.hyg.cagr_pct, 1) + "%", cls(hy.hyg.cagr_pct)],
    ["LQD CAGR", fmt(hy.lqd.cagr_pct, 1) + "%", cls(hy.lqd.cagr_pct)],
    ["OAS high yield", fmt(hy.hy_oas_pct, 1) + "%", ""],
    ["OAS investment grade", fmt(hy.ig_oas_pct, 1) + "%", ""],
  ]);
  function highYieldRow(iefMove) {
    return nearest(HY.scenario_grid, "ief_move_pct", iefMove);
  }
  function renderHyScenario() {
    const r = highYieldRow(Number($("hyq-scenario").value));
    $("hyq-scenario-out").textContent = signed(r.ief_move_pct, 0) + "% IEF";
    $("hyq-readout").textContent =
      `Si el Tesoro 7–10a (IEF) se moviera ${signed(r.ief_move_pct, 0)}%, la beta mensual ` +
      `histórica implicaría HYG ${signed(r.hyg_implied_pct, 1)}% y LQD ` +
      `${signed(r.lqd_implied_pct, 1)}% por el canal tipos (aritmética beta × movimiento, ` +
      `sin carry ni spreads). El exceso HYG−LQD fue ${signed(hy.excess_ann_pct, 1)}% anual ` +
      `y ${signed(hy.adj_excess_ann_pct, 1)}% tras retirar ese factor IEF (proxy empírico, ` +
      `no duración publicada). No es una previsión de tipos.`;
    return r.lqd_implied_pct;
  }
  $("hyq-scenario").addEventListener("input", renderHyScenario);
  $("hyq-controls").addEventListener("submit", e => e.preventDefault());
  renderHyScenario();
  $("hyq-note").textContent = `${hy.start.slice(0, 4)} → ${hy.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const hyChart = makeChart($("hyq-chart"), $("hyq-tip"), $("hyq-chart-readout"), () => {
    const series = [];
    if ($("hyq-show-hyg").checked) series.push({ label: "HYG (high yield)", color: "#8c2f1b",
      width: 2.2, data: HY.series.hyg, fmt: v => fmt(v, 2) + "×" });
    if ($("hyq-show-lqd").checked) series.push({ label: "LQD (inv. grade)", color: "#14532d",
      width: 2.0, data: HY.series.lqd, fmt: v => fmt(v, 2) + "×" });
    if ($("hyq-show-ief").checked) series.push({ label: "IEF (Tesoro 7–10a)", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: HY.series.ief, fmt: v => fmt(v, 2) + "×" });
    return { dates: HY.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["hyq-show-hyg", "hyq-show-lqd", "hyq-show-ief"].forEach(id =>
    $(id).addEventListener("change", () => hyChart.draw()));
  hyChart.draw();
  const hyRows = [["HYG (high yield)", hy.hyg], ["LQD (inv. grade)", hy.lqd]];
  $("hyq-asset-table").querySelector("tbody").innerHTML =
    hyRows.map(([name, a]) =>
      `<tr><td>${name}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${signed(a.carry_ann_pct, 1)}%</td>` +
      `<td class="${cls(a.price_ann_pct)}">${signed(a.price_ann_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.beta_ief, 2)}</td></tr>`).join("");
  $("hyq-era-table").querySelector("tbody").innerHTML =
    HY.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.hyg_pct)}">${signed(e.hyg_pct, 0)}%</td>` +
      `<td class="${cls(e.lqd_pct)}">${signed(e.lqd_pct, 0)}%</td>` +
      `<td class="${cls(e.ief_pct)}">${signed(e.ief_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td></tr>`).join("");
  $("hyq-facts").textContent =
    `Spreads al corte (${hy.oas_asof}): OAS high yield ${fmt(hy.hy_oas_pct, 1)}% contra ` +
    `investment grade ${fmt(hy.ig_oas_pct, 1)}% (FRED ICE BofA; la historia descargable ` +
    `sin clave empieza ${hy.oas_history_start.slice(0, 7)}, así que no se publica serie ` +
    `larga fingida). Yield de distribución TTM: HYG ${fmt(hy.hyg.dist_yield_pct, 1)}%, LQD ` +
    `${fmt(hy.lqd.dist_yield_pct, 1)}%. Peor mes HYG ${signed(hy.hyg.worst_month_pct, 0)}% ` +
    `y mejor ${signed(hy.hyg.best_month_pct, 0)}%: asimetría de crédito, no de bono. ` +
    `Corr. HYG-LQD ${fmt(hy.corr_hyg_lqd, 2)}. Código: risk/high_yield_vs_ig.py.`;

  window.FA_WAVE18 = { savingsRow, inventoriesRow, muniRow, highYieldRow };
})();
