"use strict";
/* Finance Analytics ola 24 — términos de intercambio (CIV),
   ventas de autos vs consumidor (CV), semiconductores SMH/SOXX
   y piezas de SOXL (CVI) y crecimiento de dividendo DGRO/VIG
   (CVII). Datos reales FRED/yfinance; escenarios = consulta de
   tabla, regresión diaria o mezcla histórica etiquetada.
   Validado en tests/validate_wave24.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const TT = window.TERMSTRADE_DATA, AU = window.AUTOSALES_DATA,
        SC = window.SEMICONDUCTORS_DATA, DG = window.DGRO_DATA;
  if (!TT || !AU || !SC || !DG) {
    $("tt-intro").textContent = "No se pudieron cargar los datos de la ola 24. " +
      "Ejecuta macro/terms_of_trade.py, macro/auto_sales.py, " +
      "strategies/semiconductors_beta.py y strategies/dividend_growth_dgro.py.";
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

  /* tira de edición CIV–CVII */
  $("strip-termstrade").textContent =
    `términos ${signed(TT.current.tot_yoy_pct, 1)}% i.a. · índice ${fmt(TT.current.tot_index, 0)}`;
  $("strip-autosales").textContent =
    `autos ${fmt(AU.current.total3_saar_m, 1)} M SAAR · percentil ${fmt(AU.current.total3_percentile, 0)}`;
  $("strip-semiconductors").textContent =
    `SMH ${fmt(SC.current.smh.cagr_pct, 1)}% vs SOXX ${fmt(SC.current.soxx.cagr_pct, 1)}% CAGR`;
  $("strip-dgro").textContent =
    `DGRO ${fmt(DG.current.dgro.cagr_pct, 1)}% vs VIG ${fmt(DG.current.vig.cagr_pct, 1)}% CAGR`;

  /* ================= CIV. Términos de intercambio ================= */
  const tt = TT.current;
  $("tt-intro").innerHTML =
    `Ingreso real externo: nivel al ${tt.asof.slice(0, 7)}, interanual al ${tt.yoy_asof.slice(0, 7)} (oct-2025 sin dato en IQ/IR): precios de exportación ` +
    `<strong>${signed(tt.export_yoy_pct, 1)}% interanual contra importación ` +
    `${signed(tt.import_yoy_pct, 1)}%</strong>, términos de intercambio ` +
    `${signed(tt.tot_yoy_pct, 1)}% (índice ${fmt(tt.tot_index, 0)}, percentil ` +
    `${fmt(tt.tot_percentile, 0)} del nivel) con balanza 12m de ` +
    `${fmt(tt.balance_12m_busd, 0)} miles M USD. El cociente coincide con el ciclo ` +
    `de precios: corr. con el IPC ${fmt(tt.corr_tot_cpi, 2)}, con el dólar amplio ` +
    `${fmt(tt.corr_tot_dollar, 2)} y con la balanza ${fmt(tt.corr_tot_balance, 2)}; ` +
    `forward, la corr. con el cambio del IPC a 12 meses es ` +
    `${fmt(tt.corr_forward_cpi_chg, 2)}. Precios de importación ya fueron ` +
    `pass-through en la sección LX; aquí manda el cociente.`;
  numbers("tt-numbers", [
    ["Términos i.a.", signed(tt.tot_yoy_pct, 1) + "%", cls(tt.tot_yoy_pct)],
    ["Exportación i.a.", signed(tt.export_yoy_pct, 1) + "%", cls(tt.export_yoy_pct)],
    ["Importación i.a.", signed(tt.import_yoy_pct, 1) + "%", cls(tt.import_yoy_pct)],
    ["Corr. con dólar", fmt(tt.corr_tot_dollar, 2), ""],
  ]);
  function termsRow(yoy) {
    return nearest(TT.scenario_grid, "tot_yoy_pct", yoy);
  }
  function renderTtScenario() {
    const r = termsRow(Number($("tt-scenario").value));
    $("tt-scenario-out").textContent = signed(r.tot_yoy_pct, 1) + "%";
    $("tt-readout").textContent =
      `Términos al ${signed(r.tot_yoy_pct, 1)}% interanual = régimen «${r.bucket}» ` +
      `(${fmt(r.months, 0)} meses, rezago 1 mes por publicación): el IPC 12 meses ` +
      `después fue mediano ${fmt(r.cpi_fwd12_median_pct, 1)}% interanual, un cambio ` +
      `de ${signed(r.cpi_chg12_median_pp, 1)} pp, el dólar amplio ` +
      `${r.dollar_fwd12_median_pct === null ? "sin dato" : signed(r.dollar_fwd12_median_pct, 1) + "%"} ` +
      `y hubo recesión en 12 meses el ${fmt(r.recession_share_pct, 0)}% de las veces ` +
      `(solapado). Consulta histórica, no previsión.`;
    return r.cpi_fwd12_median_pct;
  }
  $("tt-scenario").addEventListener("input", renderTtScenario);
  $("tt-controls").addEventListener("submit", e => e.preventDefault());
  renderTtScenario();
  $("tt-note").textContent = `1983 → ${tt.asof.slice(0, 7)} · mensual, % i.a.`;
  const ttChart = makeChart($("tt-chart"), $("tt-tip"), $("tt-chart-readout"), () => {
    const series = [];
    if ($("tt-show-tot").checked) series.push({ label: "Términos", color: "#14532d",
      width: 2.2, data: TT.series.tot, fmt: v => signed(v, 1) + "%" });
    if ($("tt-show-exp").checked) series.push({ label: "Exportación", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: TT.series.exp, fmt: v => signed(v, 1) + "%" });
    if ($("tt-show-imp").checked) series.push({ label: "Importación", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: TT.series.imp, fmt: v => signed(v, 1) + "%" });
    return { dates: TT.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["tt-show-tot", "tt-show-exp", "tt-show-imp"].forEach(id =>
    $(id).addEventListener("change", () => ttChart.draw()));
  ttChart.draw();
  $("tt-bucket-table").querySelector("tbody").innerHTML =
    TT.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td>${fmt(b.cpi_fwd12_median_pct, 1)}%</td>` +
      `<td class="${cls(b.cpi_chg12_median_pp)}">${signed(b.cpi_chg12_median_pp, 1)} pp</td>` +
      `<td>${b.dollar_fwd12_median_pct === null ? "—" : signed(b.dollar_fwd12_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("tt-era-table").querySelector("tbody").innerHTML =
    TT.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td class="${cls(e.tot_median_pct)}">${signed(e.tot_median_pct, 1)}%</td>` +
      `<td class="${cls(e.exp_median_pct)}">${signed(e.exp_median_pct, 1)}%</td>` +
      `<td class="${cls(e.imp_median_pct)}">${signed(e.imp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.share_negative_pct, 0)}%</td></tr>`).join("");
  $("tt-facts").textContent =
    `Extremos del cambio interanual: ${signed(tt.tot_yoy_max_pct, 0)}% en ` +
    `${tt.tot_yoy_max_date.slice(0, 7)} y ${signed(tt.tot_yoy_min_pct, 0)}% en ` +
    `${tt.tot_yoy_min_date.slice(0, 7)}; negativo el ${fmt(tt.share_negative_pct, 0)}% ` +
    `de los meses. Nivel máximo ${fmt(tt.tot_max, 0)} en ${tt.tot_max_date.slice(0, 7)}, ` +
    `mínimo ${fmt(tt.tot_min, 0)} en ${tt.tot_min_date.slice(0, 7)}. Mejor rezago contra ` +
    `el IPC: ${fmt(tt.best_lag_months, 0)} meses (corr. ${fmt(tt.best_lag_corr, 2)}; ` +
    `positivo = los términos adelantan). Código: macro/terms_of_trade.py.`;

  /* ================= CV. Ventas de autos ================= */
  const au = AU.current;
  $("au-intro").innerHTML =
    `El duradero del consumidor al ${au.asof.slice(0, 7)}: ventas ` +
    `<strong>${fmt(au.total_saar_m, 1)} millones SAAR (media 3m ` +
    `${fmt(au.total3_saar_m, 1)}, percentil ${fmt(au.total3_percentile, 0)}, ` +
    `${signed(au.total_yoy_pct, 1)}% interanual)</strong>, ligeros el ` +
    `${fmt(au.light_share_pct, 0)}%, producción de vehículos ` +
    `${signed(au.prod_yoy_pct, 1)}% interanual y sentimiento Michigan en ` +
    `${fmt(au.sentiment, 0)} (percentil ${fmt(au.sentiment_percentile, 0)}). ` +
    `Coincide más que anuncia: corr. ventas-sentimiento interanual ` +
    `${fmt(au.corr_sales_sent_yoy, 2)}, con producción ` +
    `${fmt(au.corr_sales_prod_yoy, 2)} y forward con SPY a 12 meses ` +
    `${fmt(au.corr_forward_spy, 2)}. Sentimiento ya en XLIII/LXXXV y grupo de ` +
    `control sin vehículos en LXXXIX.`;
  numbers("au-numbers", [
    ["Ventas media 3m", fmt(au.total3_saar_m, 1) + " M", ""],
    ["Producción vehículos i.a.", signed(au.prod_yoy_pct, 1) + "%", cls(au.prod_yoy_pct)],
    ["Sentimiento Michigan", fmt(au.sentiment, 0), ""],
    ["Corr. forward SPY", fmt(au.corr_forward_spy, 2), ""],
  ]);
  function autoRow(saar) {
    return nearest(AU.scenario_grid, "saar_m", saar);
  }
  function renderAuScenario() {
    const r = autoRow(Number($("au-scenario").value));
    $("au-scenario-out").textContent = fmt(r.saar_m, 1) + " M";
    $("au-readout").textContent =
      `Ventas a ${fmt(r.saar_m, 1)} millones SAAR (media 3m) = régimen «${r.bucket}» ` +
      `(${fmt(r.months, 0)} meses, rezago 1 mes): la producción de vehículos rindió ` +
      `mediana ${signed(r.prod_fwd6_median_pct, 1)}% anualizada a 6 meses, SPY ` +
      `${signed(r.spy_fwd12_median_pct, 1)}% mediano a 12 meses y hubo recesión en ` +
      `12 meses el ${fmt(r.recession_share_pct, 0)}% de las veces (solapado). ` +
      `El nivel ordena el ciclo en que ya estás: consulta histórica.`;
    return r.spy_fwd12_median_pct;
  }
  $("au-scenario").addEventListener("input", renderAuScenario);
  $("au-controls").addEventListener("submit", e => e.preventDefault());
  renderAuScenario();
  $("au-note").textContent = `${AU.series.dates[0].slice(0, 4)} → ${au.asof.slice(0, 7)} · mensual, millones SAAR`;
  const auChart = makeChart($("au-chart"), $("au-tip"), $("au-chart-readout"), () => {
    const series = [];
    if ($("au-show-total").checked) series.push({ label: "Totales", color: "#14532d",
      width: 2.0, data: AU.series.total, fmt: v => fmt(v, 1) + " M" });
    if ($("au-show-light").checked) series.push({ label: "Ligeros", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: AU.series.light, fmt: v => fmt(v, 1) + " M" });
    if ($("au-show-total3").checked) series.push({ label: "Totales media 3m", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: AU.series.total3, fmt: v => fmt(v, 1) + " M" });
    return { dates: AU.series.dates, series,
             yFmt: v => fmt(v, 0) + " M" };
  });
  ["au-show-total", "au-show-light", "au-show-total3"].forEach(id =>
    $(id).addEventListener("change", () => auChart.draw()));
  auChart.draw();
  $("au-bucket-table").querySelector("tbody").innerHTML =
    AU.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.prod_fwd6_median_pct)}">${signed(b.prod_fwd6_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd12_median_pct)}">${signed(b.spy_fwd12_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("au-era-table").querySelector("tbody").innerHTML =
    AU.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td>${fmt(e.saar_median_m, 1)} M</td><td>${fmt(e.saar_max_m, 1)} M</td>` +
      `<td>${fmt(e.sent_median, 0)}</td>` +
      `<td class="${cls(e.prod_yoy_median_pct)}">${signed(e.prod_yoy_median_pct, 1)}%</td></tr>`).join("");
  $("au-facts").textContent =
    `Extremos de ventas: ${fmt(au.total_max_m, 1)} M SAAR en ` +
    `${au.total_max_date.slice(0, 7)} y ${fmt(au.total_min_m, 1)} M en ` +
    `${au.total_min_date.slice(0, 7)}. Precios al corte: vehículos nuevos ` +
    `${signed(au.new_px_yoy_pct, 1)}% interanual, usados ` +
    `${signed(au.used_px_yoy_pct, 1)}%, ventas nominales de concesionarios ` +
    `${signed(au.dealer_yoy_pct, 1)}%. Mejor rezago ventas-sentimiento: ` +
    `${fmt(au.best_lag_months, 0)} meses (corr. ${fmt(au.best_lag_corr, 2)}). ` +
    `Código: macro/auto_sales.py.`;

  /* ================= CVI. Semiconductores SMH/SOXX ================= */
  const sc = SC.current;
  $("sc-intro").innerHTML =
    `Mismo riesgo, distinto envoltorio desde ${sc.start.slice(0, 4)}: SMH rindió ` +
    `<strong>${fmt(sc.smh.multiple, 1)}×, CAGR ${fmt(sc.smh.cagr_pct, 1)}%</strong> ` +
    `contra SOXX ${fmt(sc.soxx.multiple, 1)}×, ${fmt(sc.soxx.cagr_pct, 1)}% y SPY ` +
    `${fmt(sc.spy.multiple, 1)}×, ${fmt(sc.spy.cagr_pct, 1)}%, con vol ` +
    `${fmt(sc.smh.vol_pct, 0)}%/${fmt(sc.soxx.vol_pct, 0)}% contra SPY ` +
    `${fmt(sc.spy.vol_pct, 0)}% y drawdowns mensuales de ` +
    `${fmt(sc.smh.max_dd_monthly_pct, 0)}%. Corr. SMH-SOXX ` +
    `${fmt(sc.corr_smh_soxx, 2)}, betas a SPY ${fmt(sc.beta_smh_spy, 2)}/` +
    `${fmt(sc.beta_soxx_spy, 2)} y captura SMH ${fmt(sc.smh_capture.up_capture, 2)} ` +
    `en subida y ${fmt(sc.smh_capture.down_capture, 2)} en bajada: beta concentrada, ` +
    `no diversificación. SOXL por piezas: beta diaria ${fmt(sc.reg_soxx.beta, 2)} ` +
    `contra SOXX (alfa ${fmt(sc.reg_soxx.alpha_bp_day, 1)} pb/día, R² ` +
    `${fmt(sc.reg_soxx.r2, 2)}) contra ${fmt(sc.reg_smh.beta, 2)} contra SMH.`;
  numbers("sc-numbers", [
    ["SMH CAGR", fmt(sc.smh.cagr_pct, 1) + "%", cls(sc.smh.cagr_pct)],
    ["SOXX CAGR", fmt(sc.soxx.cagr_pct, 1) + "%", cls(sc.soxx.cagr_pct)],
    ["Corr. SMH-SOXX", fmt(sc.corr_smh_soxx, 2), ""],
    ["Beta diaria SOXL", fmt(sc.reg_soxx.beta, 2), ""],
  ]);
  function semiRow(move) {
    return nearest(SC.scenario_grid, "soxx_move_pct", move);
  }
  function renderScScenario() {
    const r = semiRow(Number($("sc-scenario").value));
    $("sc-scenario-out").textContent = signed(r.soxx_move_pct, 1) + "%";
    $("sc-readout").textContent =
      `Si SOXX se moviera ${signed(r.soxx_move_pct, 1)}% en un día, la regresión ` +
      `diaria desde 2010 (beta ${fmt(sc.reg_soxx.beta, 2)}, alfa ` +
      `${fmt(sc.reg_soxx.alpha_bp_day, 1)} pb/día) implica SOXL ` +
      `${signed(r.soxl_implied_pct, 1)}% contra el 3x ingenuo ` +
      `${signed(r.soxl_3x_naive_pct, 1)}%: el día se parece al folleto; el mes, ` +
      `con rebalanceo diario, es otra historia (decay, sección V).`;
    return r.soxl_implied_pct;
  }
  $("sc-scenario").addEventListener("input", renderScScenario);
  $("sc-controls").addEventListener("submit", e => e.preventDefault());
  renderScScenario();
  $("sc-note").textContent = `${sc.start.slice(0, 4)} → ${sc.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const scChart = makeChart($("sc-chart"), $("sc-tip"), $("sc-chart-readout"), () => {
    const series = [];
    if ($("sc-show-smh").checked) series.push({ label: "SMH", color: "#14532d",
      width: 2.2, data: SC.series.smh, fmt: v => fmt(v, 2) + "×" });
    if ($("sc-show-soxx").checked) series.push({ label: "SOXX", color: "#8c2f1b",
      width: 2.0, data: SC.series.soxx, fmt: v => fmt(v, 2) + "×" });
    if ($("sc-show-spy").checked) series.push({ label: "SPY", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: SC.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: SC.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["sc-show-smh", "sc-show-soxx", "sc-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => scChart.draw()));
  scChart.draw();
  $("sc-asset-table").querySelector("tbody").innerHTML =
    SC.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td></tr>`).join("");
  $("sc-era-table").querySelector("tbody").innerHTML =
    SC.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.smh_pct)}">${signed(e.smh_pct, 0)}%</td>` +
      `<td class="${cls(e.soxx_pct)}">${signed(e.soxx_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_smh_spy, 2)}</td><td>${fmt(e.beta_soxx_spy, 2)}</td>` +
      `<td>${fmt(e.corr_smh_soxx, 2)}</td></tr>`).join("");
  $("sc-facts").textContent =
    `SOXL desde ${sc.soxl_start.slice(0, 7)}: ${fmt(sc.soxl.multiple, 1)}× mensual, ` +
    `CAGR ${fmt(sc.soxl.cagr_pct, 1)}%, vol ${fmt(sc.soxl.vol_pct, 0)}%, drawdown ` +
    `mensual ${fmt(sc.soxl.max_dd_monthly_pct, 0)}%. Beta rodante 252 sesiones ` +
    `${fmt(sc.beta_roll252, 2)} (mediana ${fmt(sc.beta_roll252_median, 2)}, rango ` +
    `${fmt(sc.beta_roll252_min, 2)}–${fmt(sc.beta_roll252_max, 2)}); residuo diario ` +
    `${fmt(sc.reg_soxx.resid_std_pct, 2)}% contra SOXX y ` +
    `${fmt(sc.reg_smh.resid_std_pct, 2)}% contra SMH: SOXX es el índice de SOXL, ` +
    `SMH solo se le parece. Exceso SMH/SOXX a 36 meses ${signed(sc.excess36_pct, 1)}%. ` +
    `Yield de distribución SMH ${fmt(sc.smh_dist_yield_pct, 1)}% (TTM, no SEC). ` +
    `Código: strategies/semiconductors_beta.py.`;

  /* ================= CVII. DGRO vs VIG ================= */
  const dg = DG.current;
  $("dg-intro").innerHTML =
    `Etiqueta contra entrega desde ${dg.start.slice(0, 4)} (sin GFC): DGRO rindió ` +
    `<strong>${fmt(dg.dgro.multiple, 1)}×, CAGR ${fmt(dg.dgro.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(dg.dgro.vol_pct, 1)}%; VIG ${fmt(dg.vig.multiple, 1)}×, ` +
    `${fmt(dg.vig.cagr_pct, 1)}%, vol ${fmt(dg.vig.vol_pct, 1)}%; SPY ` +
    `${fmt(dg.spy.multiple, 1)}×, ${fmt(dg.spy.cagr_pct, 1)}%. La distribución sí ` +
    `creció más en DGRO (${fmt(dg.dgro_dist_growth_pct, 1)}% anual 2015–2025 contra ` +
    `${fmt(dg.vig_dist_growth_pct, 1)}% VIG y ${fmt(dg.spy_dist_growth_pct, 1)}% SPY) ` +
    `con yield ${fmt(dg.dgro_dist_yield_pct, 1)}% contra ` +
    `${fmt(dg.vig_dist_yield_pct, 1)}%, pagando beta: ${fmt(dg.beta_dgro_spy, 2)}/` +
    `${fmt(dg.beta_vig_spy, 2)} a SPY, captura DGRO ` +
    `${fmt(dg.dgro_capture.up_capture, 2)} en subida y ` +
    `${fmt(dg.dgro_capture.down_capture, 2)} en bajada, corr. DGRO-VIG ` +
    `${fmt(dg.corr_dgro_vig, 2)}. SCHD ya mandó en la LXXXII y NOBL en la XX.`;
  numbers("dg-numbers", [
    ["DGRO CAGR", fmt(dg.dgro.cagr_pct, 1) + "%", cls(dg.dgro.cagr_pct)],
    ["VIG CAGR", fmt(dg.vig.cagr_pct, 1) + "%", cls(dg.vig.cagr_pct)],
    ["Crec. dist. DGRO", fmt(dg.dgro_dist_growth_pct, 1) + "%", ""],
    ["Captura bajista DGRO", fmt(dg.dgro_capture.down_capture, 2), ""],
  ]);
  function dgroRow(weight) {
    return nearest(DG.scenario_grid, "weight_dgro_pct", weight);
  }
  function renderDgScenario() {
    const r = dgroRow(Number($("dg-scenario").value));
    $("dg-scenario-out").textContent = fmt(r.weight_dgro_pct, 0) + "%";
    $("dg-readout").textContent =
      `Mezcla ${fmt(r.weight_dgro_pct, 0)}% DGRO / ${fmt(100 - r.weight_dgro_pct, 0)}% VIG ` +
      `rebalanceada cada mes desde ${dg.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(dg.corr_dgro_vig, 2)} mezclar reparte la etiqueta, no el riesgo: ` +
      `historia sin GFC, no prima prometida.`;
    return r.cagr_pct;
  }
  $("dg-scenario").addEventListener("input", renderDgScenario);
  $("dg-controls").addEventListener("submit", e => e.preventDefault());
  renderDgScenario();
  $("dg-note").textContent = `${dg.start.slice(0, 4)} → ${dg.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const dgChart = makeChart($("dg-chart"), $("dg-tip"), $("dg-chart-readout"), () => {
    const series = [];
    if ($("dg-show-dgro").checked) series.push({ label: "DGRO", color: "#14532d",
      width: 2.2, data: DG.series.dgro, fmt: v => fmt(v, 2) + "×" });
    if ($("dg-show-vig").checked) series.push({ label: "VIG", color: "#8c2f1b",
      width: 2.0, data: DG.series.vig, fmt: v => fmt(v, 2) + "×" });
    if ($("dg-show-spy").checked) series.push({ label: "SPY", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: DG.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: DG.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["dg-show-dgro", "dg-show-vig", "dg-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => dgChart.draw()));
  dgChart.draw();
  $("dg-asset-table").querySelector("tbody").innerHTML =
    DG.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${fmt(a.dist_growth_pct, 1)}%</td></tr>`).join("");
  $("dg-era-table").querySelector("tbody").innerHTML =
    DG.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.dgro_pct)}">${signed(e.dgro_pct, 0)}%</td>` +
      `<td class="${cls(e.vig_pct)}">${signed(e.vig_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_dgro_spy, 2)}</td><td>${fmt(e.beta_vig_spy, 2)}</td></tr>`).join("");
  $("dg-facts").textContent =
    `Contraste en el mismo bloque: SCHD ${fmt(dg.schd.multiple, 1)}×, CAGR ` +
    `${fmt(dg.schd.cagr_pct, 1)}%, yield ${fmt(dg.schd_dist_yield_pct, 1)}% y ` +
    `crecimiento de distribución ${fmt(dg.schd_dist_growth_pct, 1)}%; NOBL ` +
    `${fmt(dg.nobl.multiple, 1)}×, ${fmt(dg.nobl.cagr_pct, 1)}%. Beta rodante DGRO ` +
    `${fmt(dg.beta_roll36, 2)} (mediana ${fmt(dg.beta_roll36_median, 2)}); exceso ` +
    `DGRO/VIG a 36 meses ${signed(dg.excess36_pct, 1)}%, ratio en ` +
    `${fmt(dg.ratio_end, 2)} tras pico ${fmt(dg.ratio_max, 2)} en ` +
    `${dg.ratio_max_date.slice(0, 7)}. Yield de distribución TTM, no SEC. ` +
    `Código: strategies/dividend_growth_dgro.py.`;

  window.FA_WAVE24 = { termsRow, autoRow, semiRow, dgroRow };
})();
