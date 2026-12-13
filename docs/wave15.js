"use strict";
/* Finance Analytics ola 15 — sostenibilidad fiscal (LIX), comercio y
   pass-through de importación (LX), energía limpia vs XLE (LXI) y
   correlación bono-acción por régimen (LXII). Datos reales
   FRED/yfinance; escenarios = consulta de tabla o aritmética
   etiquetada. Validado en tests/validate_wave15.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const FS = window.FISCAL_DATA, TR = window.TRADE_DATA,
        CE = window.CLEANENERGY_DATA, BE = window.BONDEQUITY_DATA;
  if (!FS || !TR || !CE || !BE) {
    $("fs-intro").textContent = "No se pudieron cargar los datos de la ola 15. " +
      "Ejecuta macro/fiscal_sustainability.py, macro/trade_import_prices.py, " +
      "strategies/clean_energy_relative.py y risk/bond_equity_correlation.py.";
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

  /* tira de edición LIX–LXII */
  $("strip-fiscal").textContent =
    `deuda ${fmt(FS.current.debt.current, 0)}% PIB · intereses ${fmt(FS.current.interest_revenue.current, 0)}% ingresos`;
  $("strip-trade").textContent =
    `balanza ${fmt(TR.current.balance_gdp_pct, 1)}% PIB · importación ${signed(TR.current.import_price_yoy_pct, 1)}% i.a.`;
  $("strip-clean").textContent =
    `ICLN ${fmt(CE.assets.ICLN.multiple, 2)}× vs XLE ${fmt(CE.assets.XLE.multiple, 2)}× desde 2008`;
  $("strip-bondeq").textContent =
    `corr. 36m ${signed(BE.current.roll36_current, 2)} (pct ${fmt(BE.current.roll36_percentile, 0)})`;

  /* ================= LIX. Sostenibilidad fiscal ================= */
  const fc = FS.current;
  $("fs-intro").innerHTML =
    `El problema no es solo el déficit, es el stock: deuda federal total de ` +
    `<strong>${fmt(fc.debt.current, 1)}% del PIB</strong> al ${fc.debt.asof.slice(0, 7)} ` +
    `(percentil ${fmt(fc.debt.percentile, 0)} desde 1966; máximo ${fmt(fc.debt.max, 0)}% en ` +
    `${fc.debt.max_date.slice(0, 7)}), déficit de ${fmt(fc.deficit.current, 2)}% del PIB en ` +
    `${fc.deficit.asof.slice(0, 4)} (media ${fmt(fc.deficit_mean_2021_latest_pct_gdp, 1)}% desde ` +
    `2021 contra ${fmt(fc.deficit_mean_2015_2019_pct_gdp, 1)}% en 2015–2019) e intereses que ya ` +
    `absorben <strong>${fmt(fc.interest_revenue.current, 1)}% de los ingresos</strong> ` +
    `(${fmt(fc.interest_gdp.current, 1)}% del PIB, +${fmt(fc.interest_revenue_change_5y_pp, 1)} pp ` +
    `en 5 años). El déficit primario proxy es ${fmt(fc.primary_deficit_latest_pct_gdp, 1)}% del PIB: ` +
    `más de la mitad del déficit total ya es interés compuesto, no gasto nuevo.`;
  numbers("fs-numbers", [
    ["Deuda / PIB", fmt(fc.debt.current, 1) + "%", ""],
    ["Déficit / PIB", fmt(fc.deficit.current, 2) + "%", "neg"],
    ["Intereses / ingresos", fmt(fc.interest_revenue.current, 1) + "%", ""],
    ["Intereses / PIB", fmt(fc.interest_gdp.current, 1) + "%", ""],
  ]);
  function fiscalRow(deltaPp) {
    return nearest(FS.scenario_grid, "delta_pp", deltaPp);
  }
  function renderFsScenario() {
    const r = fiscalRow(Number($("fs-scenario").value));
    $("fs-scenario-out").textContent = signed(r.delta_pp, 1) + " pp";
    $("fs-readout").textContent =
      `Si el tipo medio de toda la deuda subiera ${signed(r.delta_pp, 1)} pp y todo se ` +
      `refinanciara al instante, los intereses extra serían ` +
      `${signed(r.extra_interest_gdp_pp, 2)}% del PIB al año ` +
      `(${signed(r.extra_interest_revenue_pp, 1)} pp de ingresos): intereses/ingresos pasaría de ` +
      `${fmt(fc.interest_revenue.current, 1)}% a ${fmt(r.new_interest_revenue_pct, 1)}%. ` +
      `Cota superior aritmética: en la práctica solo vence una fracción cada año y el ` +
      `crecimiento nominal diluye el ratio. Aritmética, no previsión.`;
    return r.new_interest_revenue_pct;
  }
  $("fs-scenario").addEventListener("input", renderFsScenario);
  $("fs-controls").addEventListener("submit", e => e.preventDefault());
  renderFsScenario();
  $("fs-note").textContent = `1970 → ${fc.debt.asof.slice(0, 7)} · FRED, % del PIB (déficit anual)`;
  const fsChart = makeChart($("fs-chart"), $("fs-tip"), $("fs-chart-readout"), () => {
    const series = [];
    if ($("fs-show-debt").checked) series.push({ label: "Deuda/PIB", color: "#14532d",
      width: 2.2, data: FS.series.debt_gdp, fmt: v => fmt(v, 0) + "%" });
    if ($("fs-show-deficit").checked) series.push({ label: "Déficit/PIB", color: "#8c2f1b",
      width: 1.6, dash: [5, 4], data: FS.series.deficit_gdp,
      fmt: v => fmt(v, 1) + "%" });
    return { dates: FS.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["fs-show-debt", "fs-show-deficit"].forEach(id =>
    $(id).addEventListener("change", () => fsChart.draw()));
  fsChart.draw();
  $("fs-decade-table").querySelector("tbody").innerHTML =
    FS.decades.map(d =>
      `<tr><td>${d.era}</td><td>${fmt(d.deficit_mean_pct_gdp, 1)}%</td>` +
      `<td>${fmt(d.deficit_max_pct_gdp, 1)}%</td>` +
      `<td>${fmt(d.debt_end_pct_gdp, 0)}%</td>` +
      `<td>${fmt(d.interest_revenue_mean_pct, 1)}%</td></tr>`).join("");
  $("fs-facts").textContent =
    `Contexto: intereses/ingresos tocó ${fmt(fc.interest_revenue.max, 1)}% en ` +
    `${fc.interest_revenue.max_date.slice(0, 7)} con deuda mucho menor — tipos altos duelen ` +
    `más con el stock actual. Ingresos ${fmt(fc.receipts_gdp.current, 1)}% del PIB; superávit ` +
    `solo el ${fmt(fc.pct_years_surplus, 0)}% de los años desde 1929 y déficit >3% del PIB el ` +
    `${fmt(fc.pct_years_deficit_above_3, 0)}%. Deuda total (incluye intra-gobierno y Fed), no ` +
    `solo en manos del público. Código: macro/fiscal_sustainability.py.`;

  /* ================= LX. Comercio y pass-through ================= */
  const tc = TR.current;
  $("tr-intro").innerHTML =
    `Déficit externo ancho y precios de importación acelerando: balanza de bienes y servicios ` +
    `de <strong>${fmt(tc.balance_monthly_busd, 0)} mil millones USD</strong> en ` +
    `${tc.balance_asof.slice(0, 7)} (${fmt(tc.balance_12m_busd, 0)} mil M en 12 meses; ` +
    `${fmt(tc.balance_gdp_pct, 1)}% del PIB, mediana histórica ${fmt(tc.balance_gdp_median_pct, 1)}%), ` +
    `con importaciones ${signed(tc.imports_yoy_3m_pct, 1)}% interanual (media 3m) contra ` +
    `exportaciones ${signed(tc.exports_yoy_3m_pct, 1)}%. Los precios de importación suben ` +
    `<strong>${signed(tc.import_price_yoy_pct, 1)}% interanual</strong> al ` +
    `${tc.import_price_asof.slice(0, 7)} (percentil ${fmt(tc.import_price_percentile, 0)}) frente a ` +
    `un IPC de ${fmt(tc.cpi_yoy_pct, 1)}%. El traslado existe pero es parcial y rápido: la ` +
    `correlación con el IPC es máxima a ${fmt(tc.best_lag_months, 0)} mes de rezago ` +
    `(${fmt(tc.best_lag_corr, 2)}), no a un año.`;
  numbers("tr-numbers", [
    ["Balanza / PIB", fmt(tc.balance_gdp_pct, 1) + "%", "neg"],
    ["Balanza 12m", fmt(tc.balance_12m_busd, 0) + " mil M USD", "neg"],
    ["Precios importación i.a.", signed(tc.import_price_yoy_pct, 1) + "%", cls(tc.import_price_yoy_pct)],
    ["IPC i.a.", fmt(tc.cpi_yoy_pct, 1) + "%", ""],
  ]);
  function tradeRow(importYoy) {
    return nearest(TR.scenario_grid, "import_yoy_pct", importYoy);
  }
  function renderTrScenario() {
    const r = tradeRow(Number($("tr-scenario").value));
    $("tr-scenario-out").textContent = signed(r.import_yoy_pct, 0) + "% i.a.";
    $("tr-readout").textContent =
      `Inflación de importación de ${signed(r.import_yoy_pct, 0)}% = bucket «${r.bucket}» ` +
      `(${fmt(r.months, 0)} meses desde ${tc.common_start.slice(0, 4)}): el IPC interanual ` +
      `mediano 6 meses después fue ${fmt(r.cpi_fwd6_median_pct, 1)}% y la regresión descriptiva ` +
      `a 6 meses implica ${fmt(r.cpi_implied_regression_pct, 1)}% (pendiente ` +
      `${fmt(TR.regressions.lag6.slope, 2)}: 10 pp de importación ≈ ` +
      `${fmt(TR.regressions.lag6.slope * 10, 1)} pp de IPC). Consulta histórica, no causalidad: ` +
      `energía y demanda mueven ambas series.`;
    return r.cpi_fwd6_median_pct;
  }
  $("tr-scenario").addEventListener("input", renderTrScenario);
  $("tr-controls").addEventListener("submit", e => e.preventDefault());
  renderTrScenario();
  $("tr-note").textContent = `1990 → ${tc.import_price_asof.slice(0, 7)} · FRED mensual, interanual %`;
  const trChart = makeChart($("tr-chart"), $("tr-tip"), $("tr-chart-readout"), () => {
    const series = [];
    if ($("tr-show-import").checked) series.push({ label: "Importación i.a.",
      color: "#8c2f1b", width: 2.0, data: TR.series.import_yoy,
      fmt: v => signed(v, 1) + "%" });
    if ($("tr-show-cpi").checked) series.push({ label: "IPC i.a.",
      color: "#14532d", width: 2.2, data: TR.series.cpi_yoy,
      fmt: v => fmt(v, 1) + "%" });
    return { dates: TR.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["tr-show-import", "tr-show-cpi"].forEach(id =>
    $(id).addEventListener("change", () => trChart.draw()));
  trChart.draw();
  $("tr-bucket-table").querySelector("tbody").innerHTML =
    TR.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td>${fmt(b.cpi_same_median_pct, 1)}%</td>` +
      `<td>${fmt(b.cpi_fwd6_median_pct, 1)}%</td>` +
      `<td class="${cls(b.cpi_change_fwd6_median_pp)}">${signed(b.cpi_change_fwd6_median_pp, 1)} pp</td></tr>`).join("");
  $("tr-facts").textContent =
    `Rezagos: corr. interanual ${fmt(tc.corr_same, 2)} contemporánea, ` +
    `${fmt(tc.best_lag_corr, 2)} a ${fmt(tc.best_lag_months, 0)} mes y casi cero a 12 meses; ` +
    `en cambios de 3 meses anualizados el máximo es contemporáneo ` +
    `(${fmt(tc.best_lag_3m_corr, 2)}). Es decir, coincide más que adelanta: el dólar ya se ` +
    `trató en la sección XXXVII. Balanza en déficit el ${fmt(tc.pct_months_deficit, 0)}% de ` +
    `los meses desde 1992; oct-2025 sin dato en precios de importación ni IPC en FRED. ` +
    `Código: macro/trade_import_prices.py.`;

  /* ================= LXI. Energía limpia vs XLE ================= */
  const cc = CE.current, xa = CE.assets.XLE, ia = CE.assets.ICLN,
        ta = CE.assets.TAN;
  $("ce-intro").innerHTML =
    `La transición física avanzó; el accionista limpio, no: desde ${cc.start.slice(0, 7)} ` +
    `XLE hizo <strong>${fmt(xa.multiple, 2)}×</strong> (CAGR ${signed(xa.cagr_pct, 1)}%) contra ` +
    `ICLN <strong>${fmt(ia.multiple, 2)}×</strong> (${signed(ia.cagr_pct, 1)}%) y TAN ` +
    `<strong>${fmt(ta.multiple, 2)}×</strong> (${signed(ta.cagr_pct, 1)}%), con SPY en ` +
    `${fmt(CE.assets.SPY.multiple, 1)}×. El ratio ICLN/XLE está ` +
    `${fmt(CE.relative.ICLN.below_peak_pct, 0)}% bajo su pico de ` +
    `${CE.relative.ICLN.peak_date.slice(0, 7)} y TAN/XLE ` +
    `${fmt(CE.relative.TAN.below_peak_pct, 0)}% bajo el suyo. Hubo una era limpia ` +
    `(2020–2021) y una fósil brutal después: el último año XLE ` +
    `${signed(xa.ret_1y_pct, 0)}% contra ICLN ${signed(ia.ret_1y_pct, 0)}% y TAN ` +
    `${signed(ta.ret_1y_pct, 0)}%.`;
  numbers("ce-numbers", [
    ["XLE desde 2008", fmt(xa.multiple, 2) + "×", "pos"],
    ["ICLN desde 2008", fmt(ia.multiple, 2) + "×", "neg"],
    ["TAN desde 2008", fmt(ta.multiple, 2) + "×", "neg"],
    ["ICLN/XLE vs pico", fmt(CE.relative.ICLN.below_peak_pct, 0) + "%", "neg"],
  ]);
  function cleanRow(weightPct) {
    return nearest(CE.scenario_grid, "clean_weight_pct", weightPct);
  }
  function renderCeScenario() {
    const r = cleanRow(Number($("ce-scenario").value));
    $("ce-scenario-out").textContent = fmt(r.clean_weight_pct, 0) + "% limpia";
    $("ce-readout").textContent =
      `Mezcla ${fmt(100 - r.clean_weight_pct, 0)}% XLE / ${fmt(r.clean_weight_pct, 0)}% cesta ` +
      `limpia (50/50 ICLN/TAN, rebalanceo mensual sin costes) desde ${cc.start.slice(0, 7)}: ` +
      `${fmt(r.multiple, 2)}×, CAGR ${signed(r.cagr_pct, 1)}%, vol ${fmt(r.vol_pct, 0)}% y ` +
      `drawdown ${fmt(r.max_dd_pct, 0)}%. Añadir limpia recortó algo el drawdown en pesos ` +
      `pequeños pero costó CAGR en todo el rango: diversificación cara en esta muestra. ` +
      `Consulta histórica, no recomendación.`;
    return r.cagr_pct;
  }
  $("ce-scenario").addEventListener("input", renderCeScenario);
  $("ce-controls").addEventListener("submit", e => e.preventDefault());
  renderCeScenario();
  $("ce-note").textContent = `${cc.start.slice(0, 7)} → ${cc.end.slice(0, 7)} · mensual, 100 = inicio, log`;
  const ceChart = makeChart($("ce-chart"), $("ce-tip"), $("ce-chart-readout"), () => {
    const series = [];
    if ($("ce-show-xle").checked) series.push({ label: "XLE", color: "#8c2f1b",
      width: 2.2, data: CE.series.xle, fmt: v => fmt(v, 0) });
    if ($("ce-show-icln").checked) series.push({ label: "ICLN", color: "#14532d",
      width: 2.0, data: CE.series.icln, fmt: v => fmt(v, 0) });
    if ($("ce-show-tan").checked) series.push({ label: "TAN", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: CE.series.tan, fmt: v => fmt(v, 0) });
    return { dates: CE.series.dates, series, log: true, yFmt: v => fmt(v, 0) };
  });
  ["ce-show-xle", "ce-show-icln", "ce-show-tan"].forEach(id =>
    $(id).addEventListener("change", () => ceChart.draw()));
  ceChart.draw();
  $("ce-era-table").querySelector("tbody").innerHTML =
    CE.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td class="${cls(e.XLE)}">${signed(e.XLE, 1)}%</td>` +
      `<td class="${cls(e.ICLN)}">${signed(e.ICLN, 1)}%</td>` +
      `<td class="${cls(e.TAN)}">${signed(e.TAN, 1)}%</td>` +
      `<td class="${cls(e.SPY)}">${signed(e.SPY, 1)}%</td></tr>`).join("");
  $("ce-facts").textContent =
    `Riesgo: vol ICLN ${fmt(ia.vol_pct, 0)}% y TAN ${fmt(ta.vol_pct, 0)}% contra XLE ` +
    `${fmt(xa.vol_pct, 0)}%; drawdowns máximos ${fmt(ia.max_dd_pct, 0)}%/${fmt(ta.max_dd_pct, 0)}% ` +
    `contra ${fmt(xa.max_dd_pct, 0)}%. En el peor decil de meses de SPY, mediana TAN ` +
    `${fmt(ta.median_spy_worst_decile_pct, 1)}% y XLE ${fmt(xa.median_spy_worst_decile_pct, 1)}%: ` +
    `ninguno cubre. Corr. cesta limpia–XLE ${fmt(cc.corr_clean_xle, 2)}; la cesta ganó a XLE ` +
    `el ${fmt(cc.pct_months_clean_beats_xle, 0)}% de los meses. Proxies cotizados con cambios ` +
    `de índice, no megavatios. Código: strategies/clean_energy_relative.py.`;

  /* ================= LXII. Correlación bono-acción ================= */
  const bc = BE.current;
  const veryHigh = BE.regimes[3], moderate = BE.regimes[1];
  $("be-intro").innerHTML =
    `El bono cubre cuando el shock es de demanda y deja de cubrir cuando es de inflación ` +
    `(enlace sección XXXVI): correlación SPY-IEF de <strong>${signed(moderate.corr_spy_ief, 2)}</strong> ` +
    `con inflación moderada 2–4% (${fmt(moderate.months, 0)} meses) contra ` +
    `<strong>${signed(veryHigh.corr_spy_ief, 2)}</strong> con inflación >6% ` +
    `(${fmt(veryHigh.months, 0)} meses, casi solo 2021–2023), donde el 60/40 rindió ` +
    `${signed(veryHigh.p6040_ann_mean_pct, 1)}% anualizado con vol ` +
    `${fmt(veryHigh.p6040_vol_pct, 0)}%. Hoy la correlación rodante de 36 meses es ` +
    `<strong>${signed(bc.roll36_current, 2)}</strong> (percentil ${fmt(bc.roll36_percentile, 0)}; ` +
    `mediana histórica ${signed(bc.roll36_median, 2)}) con inflación de ` +
    `${fmt(bc.inflation_yoy_pct, 1)}%: el régimen ya bajó, la ventana rodante aún arrastra 2022.`;
  numbers("be-numbers", [
    ["Corr. 36m SPY-IEF", signed(bc.roll36_current, 2), ""],
    ["Corr. inflación >6%", signed(veryHigh.corr_spy_ief, 2), "neg"],
    ["Corr. inflación 2–4%", signed(moderate.corr_spy_ief, 2), "pos"],
    ["60/40 desde 2002", fmt(bc.p6040.multiple, 1) + "×", ""],
  ]);
  function bondRow(inflationPct) {
    return nearest(BE.scenario_grid, "inflation_pct", inflationPct);
  }
  function renderBeScenario() {
    const r = bondRow(Number($("be-scenario").value));
    $("be-scenario-out").textContent = fmt(r.inflation_pct, 0) + "% i.a.";
    $("be-readout").textContent =
      `Inflación de ${fmt(r.inflation_pct, 0)}% = régimen «${r.regime}» ` +
      `(${fmt(r.months, 0)} meses desde ${bc.start.slice(0, 4)}, inflación rezagada 1 mes): ` +
      `corr. SPY-IEF histórica ${signed(r.corr_spy_ief, 2)} y 60/40 con media anualizada ` +
      `${signed(r.p6040_ann_mean_pct, 1)}% y vol ${fmt(r.p6040_vol_pct, 0)}% en esos meses ` +
      `(no contiguos). El signo de la correlación cambia con el régimen; la media del 60/40 ` +
      `también. Consulta histórica, no predicción.`;
    return r.corr_spy_ief;
  }
  $("be-scenario").addEventListener("input", renderBeScenario);
  $("be-controls").addEventListener("submit", e => e.preventDefault());
  renderBeScenario();
  $("be-note").textContent = `2005 → ${bc.roll36_asof.slice(0, 7)} · mensual, correlación rodante 36m`;
  const beChart = makeChart($("be-chart"), $("be-tip"), $("be-chart-readout"), () => {
    const series = [];
    if ($("be-show-ief").checked) series.push({ label: "SPY-IEF", color: "#14532d",
      width: 2.2, data: BE.series.roll_corr36, fmt: v => signed(v, 2) });
    if ($("be-show-tlt").checked) series.push({ label: "SPY-TLT", color: "#8c2f1b",
      width: 1.6, dash: [5, 4], data: BE.series.roll_corr36_tlt,
      fmt: v => signed(v, 2) });
    return { dates: BE.series.dates, series, zero: true,
             yFmt: v => fmt(v, 1) };
  });
  ["be-show-ief", "be-show-tlt"].forEach(id =>
    $(id).addEventListener("change", () => beChart.draw()));
  beChart.draw();
  $("be-regime-table").querySelector("tbody").innerHTML =
    BE.regimes.map(r =>
      `<tr><td>${r.regime}</td><td>${fmt(r.months, 0)}</td>` +
      `<td class="${cls(r.corr_spy_ief)}">${signed(r.corr_spy_ief, 2)}</td>` +
      `<td class="${cls(r.p6040_ann_mean_pct)}">${signed(r.p6040_ann_mean_pct, 1)}%</td>` +
      `<td>${fmt(r.p6040_vol_pct, 0)}%</td>` +
      `<td class="neg">${fmt(r.p6040_worst_month_pct, 1)}%</td></tr>`).join("");
  $("be-bucket-table").querySelector("tbody").innerHTML =
    BE.corr_buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.p6040_fwd12_median_pct)}">${signed(b.p6040_fwd12_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd12_median_pct)}">${signed(b.spy_fwd12_median_pct, 1)}%</td>` +
      `<td>${fmt(b.p6040_fwd12_pct_negative, 0)}%</td></tr>`).join("");
  $("be-facts").textContent =
    `Paradoja forward: tras correlación rodante >+0,3 el 60/40 forward 12m mediano fue ` +
    `${signed(BE.corr_buckets[3].p6040_fwd12_median_pct, 1)}% (${fmt(BE.corr_buckets[3].months, 0)} ` +
    `meses solapados, rebote post-2022) — correlación alta marcó daño ya hecho, no daño ` +
    `futuro. Ambos negativos el ${fmt(bc.pct_months_both_negative, 0)}% de los meses; IEF ` +
    `mediano ${signed(bc.ief_median_spy_worst_decile_pct, 1)}% en el peor decil de SPY. ` +
    `Robustez: corr. rodante SPY-TLT ${signed(bc.roll36_tlt_current, 2)} y SPY-AGG ` +
    `${signed(bc.roll36_agg_current, 2)}. Sin los setenta en el bloque ETF. ` +
    `Código: risk/bond_equity_correlation.py.`;

  window.FA_WAVE15 = { fiscalRow, tradeRow, cleanRow, bondRow };
})();
