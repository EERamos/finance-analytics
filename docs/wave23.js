"use strict";
/* Finance Analytics ola 23 — pedidos core de capex (XCIX),
   pipeline PPI hacia el IPC (C), aeroespacial/defensa ITA/XAR
   ante tipos (CI) y baja volatilidad USMV/SPLV en vivo (CII).
   Datos reales FRED/yfinance; escenarios = consulta de tabla,
   aritmética beta o mezcla histórica etiquetada.
   Validado en tests/validate_wave23.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const CX = window.CAPEX_DATA, PP = window.PPI_DATA,
        DF = window.DEFENSE_DATA, LV = window.LOWVOL_DATA;
  if (!CX || !PP || !DF || !LV) {
    $("cx-intro").textContent = "No se pudieron cargar los datos de la ola 23. " +
      "Ejecuta macro/capex_orders.py, macro/ppi_pipeline.py, " +
      "strategies/defense_rates.py y strategies/low_vol_live.py.";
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

  /* tira de edición XCIX–CII */
  $("strip-capex").textContent =
    `pedidos core ${signed(CX.current.new_yoy_pct, 1)}% i.a. · percentil ${fmt(CX.current.new_yoy_percentile, 0)}`;
  $("strip-ppi").textContent =
    `PPI ${signed(PP.current.ppiaco_yoy_pct, 1)}% vs IPC ${fmt(PP.current.cpi_yoy_pct, 1)}%`;
  $("strip-defense").textContent =
    `ITA ${fmt(DF.current.ita.cagr_pct, 1)}% vs XAR ${fmt(DF.current.xar.cagr_pct, 1)}% CAGR`;
  $("strip-lowvol").textContent =
    `USMV vol ${fmt(LV.current.usmv.vol_pct, 1)}% vs SPY ${fmt(LV.current.spy.vol_pct, 1)}%`;

  /* ================= XCIX. Pedidos core de capex ================= */
  const cx = CX.current;
  $("cx-intro").innerHTML =
    `Inversión empresarial en modo boom nominal: al ${cx.asof.slice(0, 7)} los pedidos core ` +
    `(bienes de capital no defensa sin aviones) fueron <strong>${fmt(cx.neworder_musd, 0)} ` +
    `millones USD, ${signed(cx.new_yoy_pct, 1)}% interanual en media de 3 meses (percentil ` +
    `${fmt(cx.new_yoy_percentile, 0)} desde 1993, máximo nominal de la serie)</strong>, con ` +
    `envíos ${signed(cx.ship_yoy_pct, 1)}% y duraderos totales ${signed(cx.dg_yoy_pct, 1)}%: ` +
    `brecha pedidos-envíos de ${signed(cx.gap_pp, 1)} pp. Pero la bolsa adelanta a la ` +
    `fábrica: corr. contemporánea pedidos-SPY ${fmt(cx.corr_contemp, 2)}, máxima con SPY ` +
    `${fmt(Math.abs(cx.best_lag_months), 0)} meses antes (${fmt(cx.best_lag_corr, 2)}) y ` +
    `forward a 12 meses ${fmt(cx.corr_forward12, 2)}: el boom coincide con el ciclo, no lo ` +
    `predice. Nominal sin deflactar, declarado.`;
  numbers("cx-numbers", [
    ["Pedidos core i.a.", signed(cx.new_yoy_pct, 1) + "%", cls(cx.new_yoy_pct)],
    ["Envíos core i.a.", signed(cx.ship_yoy_pct, 1) + "%", cls(cx.ship_yoy_pct)],
    ["Duraderos totales i.a.", signed(cx.dg_yoy_pct, 1) + "%", cls(cx.dg_yoy_pct)],
    ["Corr. forward SPY", fmt(cx.corr_forward12, 2), ""],
  ]);
  function capexRow(yoy) {
    return nearest(CX.scenario_grid, "new_yoy_pct", yoy);
  }
  function renderCxScenario() {
    const r = capexRow(Number($("cx-scenario").value));
    $("cx-scenario-out").textContent = signed(r.new_yoy_pct, 1) + "%";
    $("cx-readout").textContent =
      `Pedidos core al ${signed(r.new_yoy_pct, 1)}% interanual = régimen «${r.bucket}» ` +
      `(${fmt(r.months, 0)} meses desde 1993, rezago 1 mes por publicación): SPY rindió ` +
      `mediano ${signed(r.spy_fwd12_median_pct, 1)}% en los 12 meses siguientes, la ` +
      `producción industrial ${signed(r.indpro_fwd6_median_pct, 1)}% anualizado a 6 meses ` +
      `y hubo recesión en 12 meses el ${fmt(r.recession_share_pct, 0)}% de las veces ` +
      `(solapado). Los buckets apenas separan la bolsa: consulta histórica, no previsión.`;
    return r.spy_fwd12_median_pct;
  }
  $("cx-scenario").addEventListener("input", renderCxScenario);
  $("cx-controls").addEventListener("submit", e => e.preventDefault());
  renderCxScenario();
  $("cx-note").textContent = `1993 → ${cx.asof.slice(0, 7)} · mensual, % i.a. media 3m`;
  const cxChart = makeChart($("cx-chart"), $("cx-tip"), $("cx-chart-readout"), () => {
    const series = [];
    if ($("cx-show-new").checked) series.push({ label: "Pedidos core", color: "#14532d",
      width: 2.2, data: CX.series.new, fmt: v => signed(v, 1) + "%" });
    if ($("cx-show-ship").checked) series.push({ label: "Envíos core", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: CX.series.ship, fmt: v => signed(v, 1) + "%" });
    if ($("cx-show-dg").checked) series.push({ label: "Duraderos totales", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: CX.series.dg, fmt: v => signed(v, 1) + "%" });
    return { dates: CX.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["cx-show-new", "cx-show-ship", "cx-show-dg"].forEach(id =>
    $(id).addEventListener("change", () => cxChart.draw()));
  cxChart.draw();
  $("cx-bucket-table").querySelector("tbody").innerHTML =
    CX.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.spy_fwd12_median_pct)}">${signed(b.spy_fwd12_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd12_mean_pct)}">${signed(b.spy_fwd12_mean_pct, 1)}%</td>` +
      `<td class="${cls(b.indpro_fwd6_median_pct)}">${signed(b.indpro_fwd6_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("cx-era-table").querySelector("tbody").innerHTML =
    CX.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td class="${cls(e.new_yoy_median_pct)}">${signed(e.new_yoy_median_pct, 1)}%</td>` +
      `<td class="${cls(e.ship_yoy_median_pct)}">${signed(e.ship_yoy_median_pct, 1)}%</td>` +
      `<td class="${cls(e.dg_yoy_median_pct)}">${signed(e.dg_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.share_negative_pct, 0)}%</td></tr>`).join("");
  $("cx-facts").textContent =
    `Extremos interanuales (media 3m): ${signed(cx.new_yoy_max_pct, 0)}% en ` +
    `${cx.new_yoy_max_date.slice(0, 7)} y ${signed(cx.new_yoy_min_pct, 0)}% en ` +
    `${cx.new_yoy_min_date.slice(0, 7)}; negativo el ${fmt(cx.share_negative_pct, 0)}% de ` +
    `los meses. El boom ordena recesión (bucket boom, cuota baja) mejor que bolsa, y la ` +
    `corr. con producción forward es ${fmt(cx.corr_indpro_fwd6, 2)}: ni la fábrica se ` +
    `adelanta a sí misma en interanual suavizado. DGORDER ya fue proxy en la sección LV. ` +
    `Código: macro/capex_orders.py.`;

  /* ================= C. Pipeline PPI ================= */
  const pp = PP.current;
  $("pp-intro").innerHTML =
    `Presión en la cadena: al ${pp.asof.slice(0, 7)} el PPI de commodities sube ` +
    `<strong>${signed(pp.ppiaco_yoy_pct, 1)}% interanual (percentil ` +
    `${fmt(pp.ppiaco_percentile, 0)} desde 1913)</strong>, la demanda final ` +
    `${signed(pp.ppifis_yoy_pct, 1)}% y sin alimentos ni energía ` +
    `${signed(pp.ppifes_yoy_pct, 1)}%, contra IPC ${fmt(pp.cpi_yoy_pct, 1)}% ese mes ` +
    `(${fmt(pp.cpi_latest_pct, 1)}% al ${pp.cpi_asof.slice(0, 7)}, subyacente ` +
    `${fmt(pp.core_yoy_pct, 1)}%): brecha PPI-IPC de ${signed(pp.gap_pp, 1)} pp. ` +
    `Históricamente el PPI coincide más que adelanta (corr. contemporánea ` +
    `${fmt(pp.corr_contemp, 2)}, máxima con rezago de ${fmt(pp.best_lag_months, 0)} mes) y ` +
    `el shock precedió bajadas del IPC (corr. con el cambio a 12 meses ` +
    `${fmt(pp.corr_ppi_cpi_chg12, 2)}): reversión, no paso entero a consumo. ` +
    `Alquiler/OER ya se cubrió en la sección LXVI.`;
  numbers("pp-numbers", [
    ["PPI commodities i.a.", signed(pp.ppiaco_yoy_pct, 1) + "%", cls(pp.ppiaco_yoy_pct)],
    ["PPI demanda final i.a.", signed(pp.ppifis_yoy_pct, 1) + "%", cls(pp.ppifis_yoy_pct)],
    ["IPC general i.a.", fmt(pp.cpi_latest_pct, 1) + "%", cls(pp.cpi_latest_pct)],
    ["Brecha PPI − IPC", signed(pp.gap_pp, 1) + " pp", cls(pp.gap_pp)],
  ]);
  function ppiRow(yoy) {
    return nearest(PP.scenario_grid, "ppi_yoy_pct", yoy);
  }
  function renderPpScenario() {
    const r = ppiRow(Number($("pp-scenario").value));
    $("pp-scenario-out").textContent = signed(r.ppi_yoy_pct, 1) + "%";
    $("pp-readout").textContent =
      `PPI commodities al ${signed(r.ppi_yoy_pct, 1)}% interanual = bucket «${r.bucket}» ` +
      `(${fmt(r.months, 0)} meses con subyacente, rezago 1 mes): el IPC 12 meses después ` +
      `fue mediano ${fmt(r.cpi_fwd12_median_pct, 1)}% interanual, un cambio de ` +
      `${signed(r.cpi_chg12_median_pp, 1)} pp, y el subyacente ` +
      `${fmt(r.core_fwd12_median_pct, 1)}% (solapado). Nivel alto con cambio negativo: ` +
      `el shock marca el pico, no promete más inflación. Consulta histórica.`;
    return r.cpi_fwd12_median_pct;
  }
  $("pp-scenario").addEventListener("input", renderPpScenario);
  $("pp-controls").addEventListener("submit", e => e.preventDefault());
  renderPpScenario();
  $("pp-note").textContent = `1948 → ${pp.asof.slice(0, 7)} · mensual, % i.a.`;
  const ppChart = makeChart($("pp-chart"), $("pp-tip"), $("pp-chart-readout"), () => {
    const series = [];
    if ($("pp-show-ppi").checked) series.push({ label: "PPI commodities", color: "#14532d",
      width: 2.0, data: PP.series.ppi, fmt: v => signed(v, 1) + "%" });
    if ($("pp-show-cpi").checked) series.push({ label: "IPC general", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: PP.series.cpi, fmt: v => fmt(v, 1) + "%" });
    if ($("pp-show-core").checked) series.push({ label: "IPC subyacente", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PP.series.core, fmt: v => fmt(v, 1) + "%" });
    return { dates: PP.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["pp-show-ppi", "pp-show-cpi", "pp-show-core"].forEach(id =>
    $(id).addEventListener("change", () => ppChart.draw()));
  ppChart.draw();
  $("pp-bucket-table").querySelector("tbody").innerHTML =
    PP.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td>${fmt(b.cpi_fwd12_median_pct, 1)}%</td>` +
      `<td class="${cls(b.cpi_chg12_median_pp)}">${signed(b.cpi_chg12_median_pp, 1)} pp</td>` +
      `<td>${fmt(b.core_fwd12_median_pct, 1)}%</td></tr>`).join("");
  $("pp-era-table").querySelector("tbody").innerHTML =
    PP.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td>${fmt(e.ppi_median_pct, 1)}%</td><td>${fmt(e.cpi_median_pct, 1)}%</td>` +
      `<td class="${cls(e.gap_median_pp)}">${signed(e.gap_median_pp, 1)} pp</td>` +
      `<td>${fmt(e.corr, 2)}</td></tr>`).join("");
  $("pp-facts").textContent =
    `Extremos del PPI interanual: ${signed(pp.ppi_max_pct, 0)}% en ` +
    `${pp.ppi_max_date.slice(0, 7)} y ${signed(pp.ppi_min_pct, 0)}% en ` +
    `${pp.ppi_min_date.slice(0, 7)} (guerras y deflación, otra economía). Demanda final ` +
    `contra subyacente: corr. ${fmt(pp.corr_fis_core, 2)} en ${fmt(pp.fis_months, 0)} meses ` +
    `desde 2010, brecha ${signed(pp.gap_fis_core_pp, 1)} pp. PPIFGS terminó en 2015 y ` +
    `WPUFD49104 no existe con ese id en FRED (verificado): no se finge ninguno. ` +
    `Código: macro/ppi_pipeline.py.`;

  /* ================= CI. Defensa ITA vs XAR ================= */
  const df = DF.current;
  $("df-intro").innerHTML =
    `Defensa cotizada desde ${df.start.slice(0, 4)} (sin GFC en el bloque común): ITA ` +
    `rindió <strong>${fmt(df.ita.multiple, 1)}×, CAGR ${fmt(df.ita.cagr_pct, 1)}%</strong> ` +
    `contra XAR ${fmt(df.xar.multiple, 1)}×, ${fmt(df.xar.cagr_pct, 1)}% y SPY ` +
    `${fmt(df.spy.multiple, 1)}×, ${fmt(df.spy.cagr_pct, 1)}%, con vol ` +
    `${fmt(df.ita.vol_pct, 0)}%/${fmt(df.xar.vol_pct, 0)}% contra SPY ` +
    `${fmt(df.spy.vol_pct, 0)}% y drawdown mensual ${fmt(df.ita.max_dd_monthly_pct, 0)}%. ` +
    `Betas a SPY ${fmt(df.beta_ita_spy, 2)}/${fmt(df.beta_xar_spy, 2)} y captura ITA ` +
    `${fmt(df.ita_capture.up_capture, 2)} en subida y ${fmt(df.ita_capture.down_capture, 2)} ` +
    `en bajada: beta plena, no refugio. Beta al cambio del 10 años ITA ` +
    `${signed(df.beta_ita_10, 1)}%/pp completa pero rodante ${signed(df.beta_roll36, 1)}: ` +
    `signo inestable. Yield de distribución ${fmt(df.ita_dist_yield_pct, 1)}% con el 10 ` +
    `años en ${fmt(df.y10_pct, 2)}% (media mensual).`;
  numbers("df-numbers", [
    ["ITA CAGR", fmt(df.ita.cagr_pct, 1) + "%", cls(df.ita.cagr_pct)],
    ["XAR CAGR", fmt(df.xar.cagr_pct, 1) + "%", cls(df.xar.cagr_pct)],
    ["Beta ITA a Δ10a", signed(df.beta_ita_10, 1) + "%/pp", cls(df.beta_ita_10)],
    ["Captura bajista ITA", fmt(df.ita_capture.down_capture, 2), ""],
  ]);
  function defenseRow(change) {
    return nearest(DF.scenario_grid, "d10_pp", change);
  }
  function renderDfScenario() {
    const r = defenseRow(Number($("df-scenario").value));
    $("df-scenario-out").textContent = signed(r.d10_pp, 2) + " pp";
    $("df-readout").textContent =
      `Si el rendimiento a 10 años se moviera ${signed(r.d10_pp, 2)} pp en un mes, la beta ` +
      `completa implicaría ITA ${signed(r.ita_implied_beta_pct, 1)}% y XAR ` +
      `${signed(r.xar_implied_beta_pct, 1)}%; la rodante 36 meses de ITA ` +
      `(${signed(df.beta_roll36, 2)}%/pp) ${signed(r.ita_implied_roll_pct, 1)}%: el signo ` +
      `depende de la ventana, aritmética beta × cambio sin alfa. No es duración ni previsión.`;
    return r.ita_implied_beta_pct;
  }
  $("df-scenario").addEventListener("input", renderDfScenario);
  $("df-controls").addEventListener("submit", e => e.preventDefault());
  renderDfScenario();
  $("df-note").textContent = `${df.start.slice(0, 4)} → ${df.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const dfChart = makeChart($("df-chart"), $("df-tip"), $("df-chart-readout"), () => {
    const series = [];
    if ($("df-show-ita").checked) series.push({ label: "ITA", color: "#14532d",
      width: 2.2, data: DF.series.ita, fmt: v => fmt(v, 2) + "×" });
    if ($("df-show-xar").checked) series.push({ label: "XAR", color: "#8c2f1b",
      width: 2.0, data: DF.series.xar, fmt: v => fmt(v, 2) + "×" });
    if ($("df-show-spy").checked) series.push({ label: "SPY", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: DF.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: DF.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["df-show-ita", "df-show-xar", "df-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => dfChart.draw()));
  dfChart.draw();
  $("df-asset-table").querySelector("tbody").innerHTML =
    DF.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td class="${cls(a.beta_d10)}">${signed(a.beta_d10, 1)}</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td></tr>`).join("");
  $("df-bucket-table").querySelector("tbody").innerHTML =
    DF.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.ita_median_pct)}">${signed(b.ita_median_pct, 1)}%</td>` +
      `<td class="${cls(b.xar_median_pct)}">${signed(b.xar_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_median_pct)}">${signed(b.spy_median_pct, 1)}%</td>` +
      `<td>${fmt(b.ita_win_spy_pct, 0)}%</td></tr>`).join("");
  $("df-facts").textContent =
    `Betas por era (ITA/XAR a Δ10a): ${DF.eras.map(e =>
      `${e.era} ${signed(e.beta_ita_10, 1)}/${signed(e.beta_xar_10, 1)}`).join("; ")}. ` +
    `ITA en bloque largo desde ${df.ita_long_start.slice(0, 7)} en Yahoo: ` +
    `${fmt(df.ita_long.multiple, 1)}×, CAGR ${fmt(df.ita_long.cagr_pct, 1)}% contra SPY ` +
    `${fmt(df.spy_long.cagr_pct, 1)}%, drawdown mensual ` +
    `${fmt(df.ita_long.max_dd_monthly_pct, 0)}%: con GFC, defensa cayó como bolsa. ` +
    `Exceso ITA a 36 meses ${signed(df.excess36_pct, 1)}%; corr. ITA-XAR ` +
    `${fmt(df.corr_ita_xar, 2)}. Yield de distribución TTM, no SEC. ` +
    `Código: strategies/defense_rates.py.`;

  /* ================= CII. Baja volatilidad USMV vs SPLV ================= */
  const lv = LV.current;
  $("lv-intro").innerHTML =
    `Baja volatilidad en vivo desde ${lv.start.slice(0, 4)} (sin GFC): USMV rindió ` +
    `<strong>${fmt(lv.usmv.multiple, 1)}×, CAGR ${fmt(lv.usmv.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(lv.usmv.vol_pct, 1)}% y drawdown mensual ${fmt(lv.usmv.max_dd_monthly_pct, 0)}%; ` +
    `SPLV ${fmt(lv.splv.multiple, 1)}×, ${fmt(lv.splv.cagr_pct, 1)}%, vol ` +
    `${fmt(lv.splv.vol_pct, 1)}%; SPY ${fmt(lv.spy.multiple, 1)}×, ` +
    `${fmt(lv.spy.cagr_pct, 1)}%, vol ${fmt(lv.spy.vol_pct, 1)}% y drawdown ` +
    `${fmt(lv.spy.max_dd_monthly_pct, 0)}%. Entrega menos vol (ratio ` +
    `${fmt(lv.vol_ratio_usmv, 2)} USMV) pagando CAGR: betas a SPY ` +
    `${fmt(lv.beta_usmv_spy, 2)}/${fmt(lv.beta_splv_spy, 2)}, captura USMV ` +
    `${fmt(lv.usmv_capture.up_capture, 2)} en subida y ` +
    `${fmt(lv.usmv_capture.down_capture, 2)} en bajada, exceso a 36 meses ` +
    `${signed(lv.excess36_pct, 1)}%.`;
  numbers("lv-numbers", [
    ["USMV vol", fmt(lv.usmv.vol_pct, 1) + "%", ""],
    ["SPY vol", fmt(lv.spy.vol_pct, 1) + "%", ""],
    ["USMV CAGR", fmt(lv.usmv.cagr_pct, 1) + "%", cls(lv.usmv.cagr_pct)],
    ["Captura bajista USMV", fmt(lv.usmv_capture.down_capture, 2), ""],
  ]);
  function lowVolRow(weight) {
    return nearest(LV.scenario_grid, "weight_usmv_pct", weight);
  }
  function renderLvScenario() {
    const r = lowVolRow(Number($("lv-scenario").value));
    $("lv-scenario-out").textContent = fmt(r.weight_usmv_pct, 0) + "%";
    $("lv-readout").textContent =
      `Mezcla ${fmt(r.weight_usmv_pct, 0)}% USMV / ${fmt(100 - r.weight_usmv_pct, 0)}% SPLV ` +
      `rebalanceada cada mes desde ${lv.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(lv.corr_usmv_splv, 2)} mezclar reparte el método, no el riesgo: historia sin ` +
      `GFC, no prima prometida.`;
    return r.cagr_pct;
  }
  $("lv-scenario").addEventListener("input", renderLvScenario);
  $("lv-controls").addEventListener("submit", e => e.preventDefault());
  renderLvScenario();
  $("lv-note").textContent = `${lv.start.slice(0, 4)} → ${lv.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const lvChart = makeChart($("lv-chart"), $("lv-tip"), $("lv-chart-readout"), () => {
    const series = [];
    if ($("lv-show-usmv").checked) series.push({ label: "USMV", color: "#14532d",
      width: 2.2, data: LV.series.usmv, fmt: v => fmt(v, 2) + "×" });
    if ($("lv-show-splv").checked) series.push({ label: "SPLV", color: "#8c2f1b",
      width: 2.0, data: LV.series.splv, fmt: v => fmt(v, 2) + "×" });
    if ($("lv-show-spy").checked) series.push({ label: "SPY", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: LV.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: LV.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["lv-show-usmv", "lv-show-splv", "lv-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => lvChart.draw()));
  lvChart.draw();
  $("lv-asset-table").querySelector("tbody").innerHTML =
    LV.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td></tr>`).join("");
  $("lv-era-table").querySelector("tbody").innerHTML =
    LV.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.usmv_pct)}">${signed(e.usmv_pct, 0)}%</td>` +
      `<td class="${cls(e.splv_pct)}">${signed(e.splv_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_usmv_spy, 2)}</td><td>${fmt(e.beta_splv_spy, 2)}</td></tr>`).join("");
  $("lv-facts").textContent =
    `Peor decil de meses de SPY (${fmt(lv.worst_decile_months, 0)} meses, mediano ` +
    `${signed(lv.worst_decile_spy_median_pct, 1)}%): USMV ` +
    `${signed(lv.worst_decile_usmv_median_pct, 1)}% y SPLV ` +
    `${signed(lv.worst_decile_splv_median_pct, 1)}% medianos: amortigua, no evita. ` +
    `Beta rodante USMV ${fmt(lv.beta_roll36, 2)} (mediana ${fmt(lv.beta_roll36_median, 2)}), ` +
    `ratio de vol rodante ${fmt(lv.vol_ratio_roll36, 2)}; ratio USMV/SPY en ` +
    `${fmt(lv.ratio_end, 2)} tras pico ${fmt(lv.ratio_max, 2)} en ` +
    `${lv.ratio_max_date.slice(0, 7)}. Yield de distribución USMV ` +
    `${fmt(lv.usmv_dist_yield_pct, 1)}% contra SPLV ${fmt(lv.splv_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC). Código: strategies/low_vol_live.py.`;

  window.FA_WAVE23 = { capexRow, ppiRow, defenseRow, lowVolRow };
})();
