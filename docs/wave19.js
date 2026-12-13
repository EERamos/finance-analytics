"use strict";
/* Finance Analytics ola 19 — condiciones NFCI (LXXIX), Phillips
   salarial (LXXX), mineras de oro GDX (LXXXI) y SCHD vs SPY
   (LXXXII). Datos reales FRED/yfinance; escenarios = consulta de
   tabla o aritmética etiquetada (regresión, beta, mezcla).
   Validado en tests/validate_wave19.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const NF = window.NFCI_DATA, PH = window.PHILLIPS_DATA,
        GM = window.GOLDMINERS_DATA, DG = window.DIVGROWTH_DATA;
  if (!NF || !PH || !GM || !DG) {
    $("nfci-intro").textContent = "No se pudieron cargar los datos de la ola 19. " +
      "Ejecuta macro/financial_conditions.py, macro/wage_phillips.py, " +
      "risk/gold_miners.py y strategies/dividend_growth.py.";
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

  /* tira de edición LXXIX–LXXXII */
  $("strip-nfci").textContent =
    `NFCI ${fmt(NF.current.nfci, 2)} · percentil ${fmt(NF.current.nfci_percentile, 0)}`;
  $("strip-phillips").textContent =
    `paro ${fmt(PH.current.unrate_pct, 1)}% · ECI ${signed(PH.current.eci_yoy_pct, 1)}% i.a.`;
  $("strip-goldminers").textContent =
    `GDX CAGR ${fmt(GM.current.gdx.cagr_pct, 1)}% vs GLD ${fmt(GM.current.gld.cagr_pct, 1)}% · beta ${fmt(GM.current.beta_gld, 1)}`;
  $("strip-divgrowth").textContent =
    `SCHD CAGR ${fmt(DG.current.schd.cagr_pct, 1)}% vs SPY ${fmt(DG.current.spy.cagr_pct, 1)}% · yield ${fmt(DG.current.schd_dist_yield_pct, 1)}%`;

  /* ================= LXXIX. Condiciones NFCI ================= */
  const nf = NF.current;
  $("nfci-intro").innerHTML =
    `Las condiciones financieras están <strong>flojas: NFCI ${fmt(nf.nfci, 2)}</strong> al ` +
    `${nf.asof} (percentil ${fmt(nf.nfci_percentile, 0)} desde 1971; positivo es restrictivo, ` +
    `máximo ${fmt(nf.nfci_max, 1)} en ${nf.nfci_max_date.slice(0, 4)}), con ANFCI ajustado por ` +
    `ciclo en ${fmt(nf.anfci, 2)}. Solo el ${fmt(nf.share_tight_pct, 0)}% de los meses desde 1971 ` +
    `fueron restrictivos. El tipo real TIPS ya se cubrió en la sección XXXI; el NFCI es más ancho ` +
    `(crédito, apalancamiento, riesgo) y puede estar flojo con tipos reales altos. Como señal de ` +
    `bolsa es débil — corr. con SPY +12 meses ${fmt(nf.corr_nfci_spy_fwd12, 2)} — pero ordena la ` +
    `recesión: con NFCI &gt;0,5 hubo recesión en los 12 meses siguientes el ` +
    `${fmt(NF.buckets[3].recession_next12_share_pct, 0)}% de los meses, contra ` +
    `${fmt(NF.buckets[0].recession_next12_share_pct, 0)}% con NFCI &lt;−0,5.`;
  numbers("nfci-numbers", [
    ["NFCI", fmt(nf.nfci, 2), ""],
    ["ANFCI ajustado", fmt(nf.anfci, 2), ""],
    ["Percentil desde 1971", fmt(nf.nfci_percentile, 0), ""],
    ["Máximo histórico", fmt(nf.nfci_max, 1), ""],
  ]);
  function nfciRow(level) {
    return nearest(NF.scenario_grid, "nfci", level);
  }
  function renderNfciScenario() {
    const r = nfciRow(Number($("nfci-scenario").value));
    $("nfci-scenario-out").textContent = fmt(r.nfci, 1);
    $("nfci-readout").textContent =
      `NFCI en ${fmt(r.nfci, 1)} = bucket «${r.bucket}» (${fmt(r.months_spy, 0)} meses con SPY ` +
      `forward desde 1993, rezago 1 mes): SPY rindió mediano ` +
      `${signed(r.spy_fwd12_median_pct, 1)}% en los 12 meses siguientes, positivo el ` +
      `${fmt(r.spy_fwd12_pct_positive, 0)}% de las veces (solapado). En toda la muestra desde ` +
      `1971, el ${fmt(r.recession_next12_share_pct, 0)}% de esos meses tuvieron recesión NBER ` +
      `en el año siguiente. El bucket muy restrictivo rebota en bolsa porque el castigo ya ` +
      `ocurrió: consulta histórica, no predicción.`;
    return r.spy_fwd12_median_pct;
  }
  $("nfci-scenario").addEventListener("input", renderNfciScenario);
  $("nfci-controls").addEventListener("submit", e => e.preventDefault());
  renderNfciScenario();
  $("nfci-note").textContent = `1971 → ${nf.asof.slice(0, 7)} · mensual (última semana), media 0`;
  const nfciChart = makeChart($("nfci-chart"), $("nfci-tip"), $("nfci-chart-readout"), () => {
    const series = [];
    if ($("nfci-show-nfci").checked) series.push({ label: "NFCI", color: "#14532d",
      width: 2.2, data: NF.series.nfci, fmt: v => fmt(v, 2) });
    if ($("nfci-show-anfci").checked) series.push({ label: "ANFCI", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: NF.series.anfci, fmt: v => fmt(v, 2) });
    return { dates: NF.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) };
  });
  ["nfci-show-nfci", "nfci-show-anfci"].forEach(id =>
    $(id).addEventListener("change", () => nfciChart.draw()));
  nfciChart.draw();
  $("nfci-bucket-table").querySelector("tbody").innerHTML =
    NF.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months_spy, 0)}</td>` +
      `<td class="${cls(b.spy_fwd12_median_pct)}">${signed(b.spy_fwd12_median_pct, 1)}%</td>` +
      `<td>${fmt(b.spy_fwd12_pct_positive, 0)}%</td>` +
      `<td>${fmt(b.recession_next12_share_pct, 0)}%</td></tr>`).join("");
  $("nfci-sub-table").querySelector("tbody").innerHTML =
    NF.subindices.map(s =>
      `<tr><td>${s.label}</td><td>${fmt(s.value, 2)}</td>` +
      `<td>${fmt(s.percentile, 0)}</td><td>${fmt(s.max, 1)}</td>` +
      `<td>${s.max_date.slice(0, 7)}</td></tr>`).join("");
  $("nfci-facts").textContent =
    `El bucket restrictivo intermedio (0 a 0,5) es el peor para SPY ` +
    `(${signed(NF.buckets[2].spy_fwd12_median_pct, 1)}% mediano) pero con solo ` +
    `${fmt(NF.buckets[2].months_spy, 0)} meses en la era SPY: en 2010–2019 el NFCI mensual ` +
    `nunca cerró restrictivo (mediana ${fmt(NF.eras[4].nfci_median, 2)}). Episodios mensuales ` +
    `sobre 1: ${fmt(nf.episodes_over_1, 0)} desde 1971. Crédito es el subíndice menos flojo ` +
    `(${fmt(NF.subindices[2].value, 2)}, percentil ${fmt(NF.subindices[2].percentile, 0)}). ` +
    `Código: macro/financial_conditions.py.`;

  /* ================= LXXX. Phillips salarial ================= */
  const ph = PH.current;
  $("phi-intro").innerHTML =
    `Paro en <strong>${fmt(ph.unrate_pct, 1)}%</strong> al ${ph.asof.slice(0, 7)} ` +
    `(percentil ${fmt(ph.unrate_percentile, 0)}), ECI <strong>${signed(ph.eci_yoy_pct, 1)}% ` +
    `interanual</strong> al ${ph.eci_asof.slice(0, 7)} (mediana ${fmt(ph.eci_yoy_median_pct, 1)}%, ` +
    `máximo ${fmt(ph.eci_yoy_max_pct, 1)}% en ${ph.eci_yoy_max_date.slice(0, 4)}) y salario medio ` +
    `${signed(ph.ahe_yoy_pct, 1)}% contra IPC ${signed(ph.cpi_yoy_pct, 1)}%: salario real ` +
    `${signed(ph.real_ahe_yoy_pct, 1)}%. La pendiente Phillips del ECI es estable ` +
    `(${fmt(PH.regressions[1].slope, 2)} antes de 2020, ${fmt(PH.regressions[2].slope, 2)} desde ` +
    `2020, con intercepto más alto); la del salario medio se rompió ` +
    `(${fmt(PH.regressions[4].slope, 2)} → ${signed(PH.regressions[5].slope, 2)}), en gran parte ` +
    `composición. Enlace con la amplitud laboral (XLIX): quits adelantaba al salario; aquí el ` +
    `nivel de paro lo ordena.`;
  numbers("phi-numbers", [
    ["Desempleo", fmt(ph.unrate_pct, 1) + "%", ""],
    ["ECI interanual", signed(ph.eci_yoy_pct, 1) + "%", cls(ph.eci_yoy_pct)],
    ["Salario medio i.a.", signed(ph.ahe_yoy_pct, 1) + "%", cls(ph.ahe_yoy_pct)],
    ["IPC interanual", signed(ph.cpi_yoy_pct, 1) + "%", ""],
  ]);
  function phillipsRow(unrate) {
    return nearest(PH.scenario_grid, "unrate_pct", unrate);
  }
  function renderPhiScenario() {
    const r = phillipsRow(Number($("phi-scenario").value));
    $("phi-scenario-out").textContent = fmt(r.unrate_pct, 0) + "%";
    $("phi-readout").textContent =
      `Con paro del ${fmt(r.unrate_pct, 0)}% (régimen «${r.regime}»): ECI mediano histórico ` +
      `${signed(r.eci_median_pct, 1)}% interanual y salario medio mediano ` +
      `${signed(r.ahe_median_pct, 1)}%. La regresión ECI completa ` +
      `(intercepto ${fmt(PH.regressions[0].intercept, 1)}, pendiente ` +
      `${fmt(PH.regressions[0].slope, 2)}) predeciría ${signed(r.eci_predicted_pct, 1)}%: ` +
      `aritmética descriptiva sobre ${fmt(PH.regressions[0].n, 0)} trimestres, no una Phillips ` +
      `estructural ni causal.`;
    return r.eci_predicted_pct;
  }
  $("phi-scenario").addEventListener("input", renderPhiScenario);
  $("phi-controls").addEventListener("submit", e => e.preventDefault());
  renderPhiScenario();
  $("phi-note").textContent = `2006 → ${ph.asof.slice(0, 7)} · mensual, % (ECI trimestral en escalón)`;
  const phiChart = makeChart($("phi-chart"), $("phi-tip"), $("phi-chart-readout"), () => {
    const series = [];
    if ($("phi-show-unr").checked) series.push({ label: "Desempleo", color: "#14532d",
      width: 2.2, data: PH.series.unr, fmt: v => fmt(v, 1) + "%" });
    if ($("phi-show-ahe").checked) series.push({ label: "Salario medio i.a.", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: PH.series.ahe, fmt: v => signed(v, 1) + "%" });
    if ($("phi-show-eci").checked) series.push({ label: "ECI i.a.", color: "#b07d2b",
      width: 1.8, dash: [2, 3], data: PH.series.eci, fmt: v => signed(v, 1) + "%" });
    return { dates: PH.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["phi-show-unr", "phi-show-ahe", "phi-show-eci"].forEach(id =>
    $(id).addEventListener("change", () => phiChart.draw()));
  phiChart.draw();
  $("phi-regime-table").querySelector("tbody").innerHTML =
    PH.regimes.map(r =>
      `<tr><td>${r.regime}</td><td>${signed(r.eci_median_pct, 1)}%</td>` +
      `<td>${signed(r.ahe_median_pct, 1)}%</td><td>${signed(r.cpi_median_pct, 1)}%</td>` +
      `<td class="${cls(r.real_ahe_median_pct)}">${signed(r.real_ahe_median_pct, 1)}%</td></tr>`).join("");
  $("phi-reg-table").querySelector("tbody").innerHTML =
    PH.regressions.map(r =>
      `<tr><td>${r.sample}</td><td>${fmt(r.n, 0)}</td>` +
      `<td>${fmt(r.slope, 2)}</td><td>${fmt(r.intercept, 1)}</td>` +
      `<td>${fmt(r.corr, 2)}</td></tr>`).join("");
  $("phi-facts").textContent =
    `Con paro <4% el ECI mediano fue ${signed(PH.regimes[0].eci_median_pct, 1)}% ` +
    `(${fmt(PH.regimes[0].quarters_eci, 0)} trimestres) contra ` +
    `${signed(PH.regimes[3].eci_median_pct, 1)}% con paro >6%; el régimen 5–6% rompe la ` +
    `monotonía en ECI (${signed(PH.regimes[2].eci_median_pct, 1)}%, pocos trimestres y de ` +
    `recuperación). Salario medio ${fmt(ph.ahe_usd, 1)} USD/hora. ECI interanual solo desde ` +
    `2002 en FRED: sin los setenta, declarado. Código: macro/wage_phillips.py.`;

  /* ================= LXXXI. Mineras de oro GDX ================= */
  const gm = GM.current;
  $("gdx-intro").innerHTML =
    `La minera amplifica el mes y decae en la década: desde ${gm.start.slice(0, 4)} GDX rindió ` +
    `<strong>${fmt(gm.gdx.multiple, 1)}×, CAGR ${fmt(gm.gdx.cagr_pct, 1)}%</strong> ` +
    `(vol ${fmt(gm.gdx.vol_pct, 0)}%, drawdown mensual ${fmt(gm.gdx.max_dd_monthly_pct, 0)}%) ` +
    `contra GLD ${fmt(gm.gld.multiple, 1)}×, ${fmt(gm.gld.cagr_pct, 1)}% ` +
    `(vol ${fmt(gm.gld.vol_pct, 0)}%). Y eso con beta mensual al oro de ` +
    `<strong>${fmt(gm.beta_gld, 1)}</strong> (rodante 36m ${fmt(gm.beta_roll36, 1)}, mediana ` +
    `${fmt(gm.beta_roll36_median, 1)}): el apalancamiento operativo cobra costes de extracción, ` +
    `deuda y dilución. El ratio GDX/GLD indexado está en ${fmt(gm.ratio_end, 2)} tras un ` +
    `drawdown relativo del ${fmt(gm.ratio_rel_dd_pct, 0)}% desde ${gm.ratio_max_date.slice(0, 4)}.`;
  numbers("gdx-numbers", [
    ["GDX CAGR", fmt(gm.gdx.cagr_pct, 1) + "%", cls(gm.gdx.cagr_pct)],
    ["GLD CAGR", fmt(gm.gld.cagr_pct, 1) + "%", cls(gm.gld.cagr_pct)],
    ["Beta a GLD", fmt(gm.beta_gld, 2), ""],
    ["Ratio GDX/GLD", fmt(gm.ratio_end, 2), ""],
  ]);
  function goldMinersRow(move) {
    return nearest(GM.scenario_grid, "gold_move_pct", move);
  }
  function renderGdxScenario() {
    const r = goldMinersRow(Number($("gdx-scenario").value));
    $("gdx-scenario-out").textContent = signed(r.gold_move_pct, 0) + "% oro";
    $("gdx-readout").textContent =
      `Si el oro (GLD) se moviera ${signed(r.gold_move_pct, 0)}% en un mes, la beta completa ` +
      `(${fmt(gm.beta_gld, 2)}) implicaría GDX ${signed(r.gdx_implied_beta_pct, 1)}% y la ` +
      `rodante 36 meses (${fmt(gm.beta_roll36, 2)}) ${signed(r.gdx_implied_roll_pct, 1)}%: ` +
      `aritmética beta × movimiento, sin alfa — y el alfa histórico fue el problema ` +
      `(CAGR ${fmt(gm.gdx.cagr_pct, 1)}% contra ${fmt(gm.gld.cagr_pct, 1)}% del oro). ` +
      `No es una previsión del oro.`;
    return r.gdx_implied_beta_pct;
  }
  $("gdx-scenario").addEventListener("input", renderGdxScenario);
  $("gdx-controls").addEventListener("submit", e => e.preventDefault());
  renderGdxScenario();
  $("gdx-note").textContent = `${gm.start.slice(0, 4)} → ${gm.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const gdxChart = makeChart($("gdx-chart"), $("gdx-tip"), $("gdx-chart-readout"), () => {
    const series = [];
    if ($("gdx-show-gdx").checked) series.push({ label: "GDX (mineras)", color: "#b07d2b",
      width: 2.2, data: GM.series.gdx, fmt: v => fmt(v, 2) + "×" });
    if ($("gdx-show-gld").checked) series.push({ label: "GLD (oro)", color: "#14532d",
      width: 2.0, data: GM.series.gld, fmt: v => fmt(v, 2) + "×" });
    if ($("gdx-show-spy").checked) series.push({ label: "SPY", color: "#8c2f1b",
      width: 1.6, dash: [5, 4], data: GM.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: GM.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["gdx-show-gdx", "gdx-show-gld", "gdx-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => gdxChart.draw()));
  gdxChart.draw();
  const gmRows = [["GDX (mineras)", gm.gdx], ["GLD (oro)", gm.gld],
                  ["SPY (contraste)", gm.spy]];
  $("gdx-asset-table").querySelector("tbody").innerHTML =
    gmRows.map(([name, a]) =>
      `<tr><td>${name}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${signed(a.worst_month_pct, 0)}%</td></tr>`).join("");
  $("gdx-era-table").querySelector("tbody").innerHTML =
    GM.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.gdx_pct)}">${signed(e.gdx_pct, 0)}%</td>` +
      `<td class="${cls(e.gld_pct)}">${signed(e.gld_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_gld, 2)}</td></tr>`).join("");
  $("gdx-facts").textContent =
    `Captura mediana: en meses de oro alcista GDX ${signed(gm.capture_up_median_pct, 1)}% ` +
    `contra GLD ${signed(gm.gld_up_median_pct, 1)}%; en bajistas ` +
    `${signed(gm.capture_down_median_pct, 1)}% contra ${signed(gm.gld_down_median_pct, 1)}% — ` +
    `amplifica más la caída que la subida. Ganó al oro solo el ${fmt(gm.win_months_pct, 0)}% ` +
    `de los meses; corr. con GLD ${fmt(gm.corr_gld, 2)} y con SPY ${fmt(gm.corr_spy, 2)}; ` +
    `beta contra GC=F ${fmt(gm.beta_gc, 2)} (robustez). Yield de distribución GDX ` +
    `${fmt(gm.gdx_dist_yield_pct, 1)}%. En 2023–corte sí apalancó: ` +
    `${signed(GM.eras[3].gdx_pct, 0)}% contra ${signed(GM.eras[3].gld_pct, 0)}%. ` +
    `Código: risk/gold_miners.py.`;

  /* ================= LXXXII. SCHD vs SPY ================= */
  const dg = DG.current;
  $("schd-intro").innerHTML =
    `El dividendo/calidad cobró yield y pagó en múltiplo: desde ${dg.start.slice(0, 4)} SCHD ` +
    `rindió <strong>${fmt(dg.schd.multiple, 1)}×, CAGR ${fmt(dg.schd.cagr_pct, 1)}%</strong> ` +
    `(vol ${fmt(dg.schd.vol_pct, 0)}%, DD mensual ${fmt(dg.schd.max_dd_monthly_pct, 0)}%) contra ` +
    `SPY ${fmt(dg.spy.multiple, 1)}×, ${fmt(dg.spy.cagr_pct, 1)}% y VIG ` +
    `${fmt(dg.vig.cagr_pct, 1)}%. Yield de distribución ${fmt(dg.schd_dist_yield_pct, 1)}% ` +
    `contra ${fmt(dg.spy_dist_yield_pct, 1)}% de SPY, con distribución por acción creciendo ` +
    `${signed(dg.schd_dist_growth_pct, 1)}% anual 2015–2025 contra ` +
    `${signed(dg.spy_dist_growth_pct, 1)}%. Lo nuevo es el desacoplo: beta rodante 36m en ` +
    `<strong>${fmt(dg.beta_roll36, 2)}</strong>, su mínimo histórico (mediana ` +
    `${fmt(dg.beta_roll36_median, 2)}), tras ganar en 2020–2022 ` +
    `(${signed(DG.eras[1].schd_pct, 0)}% contra ${signed(DG.eras[1].spy_pct, 0)}%) y quedarse ` +
    `atrás desde 2023 (${signed(DG.eras[2].schd_pct, 0)}% contra ` +
    `${signed(DG.eras[2].spy_pct, 0)}%).`;
  numbers("schd-numbers", [
    ["SCHD CAGR", fmt(dg.schd.cagr_pct, 1) + "%", cls(dg.schd.cagr_pct)],
    ["SPY CAGR", fmt(dg.spy.cagr_pct, 1) + "%", cls(dg.spy.cagr_pct)],
    ["Yield dist. SCHD", fmt(dg.schd_dist_yield_pct, 1) + "%", ""],
    ["Beta rodante 36m", fmt(dg.beta_roll36, 2), ""],
  ]);
  function divGrowthRow(weight) {
    return nearest(DG.scenario_grid, "weight_schd_pct", weight);
  }
  function renderSchdScenario() {
    const r = divGrowthRow(Number($("schd-scenario").value));
    $("schd-scenario-out").textContent = fmt(r.weight_schd_pct, 0) + "% SCHD";
    $("schd-readout").textContent =
      `Mezcla ${fmt(r.weight_schd_pct, 0)}% SCHD / ${fmt(100 - r.weight_schd_pct, 0)}% SPY ` +
      `rebalanceada mensualmente sobre ${fmt(dg.months, 0)} meses: ${fmt(r.multiple, 1)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, vol ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Más SCHD recortó vol y DD ` +
      `hasta el 50% y costó CAGR: aritmética histórica, no recomendación de asignación.`;
    return r.cagr_pct;
  }
  $("schd-scenario").addEventListener("input", renderSchdScenario);
  $("schd-controls").addEventListener("submit", e => e.preventDefault());
  renderSchdScenario();
  $("schd-note").textContent = `${dg.start.slice(0, 4)} → ${dg.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const schdChart = makeChart($("schd-chart"), $("schd-tip"), $("schd-chart-readout"), () => {
    const series = [];
    if ($("schd-show-schd").checked) series.push({ label: "SCHD", color: "#14532d",
      width: 2.2, data: DG.series.schd, fmt: v => fmt(v, 2) + "×" });
    if ($("schd-show-spy").checked) series.push({ label: "SPY", color: "#8c2f1b",
      width: 2.0, data: DG.series.spy, fmt: v => fmt(v, 2) + "×" });
    if ($("schd-show-vig").checked) series.push({ label: "VIG", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: DG.series.vig, fmt: v => fmt(v, 2) + "×" });
    return { dates: DG.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["schd-show-schd", "schd-show-spy", "schd-show-vig"].forEach(id =>
    $(id).addEventListener("change", () => schdChart.draw()));
  schdChart.draw();
  const dgRows = [["SCHD (dividendo/calidad)", dg.schd, dg.schd_dist_yield_pct],
                  ["SPY", dg.spy, dg.spy_dist_yield_pct],
                  ["VIG (crecimiento dividendo)", dg.vig, dg.vig_dist_yield_pct]];
  $("schd-asset-table").querySelector("tbody").innerHTML =
    dgRows.map(([name, a, y]) =>
      `<tr><td>${name}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(y, 1)}%</td></tr>`).join("");
  $("schd-era-table").querySelector("tbody").innerHTML =
    DG.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.schd_pct)}">${signed(e.schd_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td class="${cls(e.vig_pct)}">${signed(e.vig_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_spy, 2)}</td></tr>`).join("");
  $("schd-facts").textContent =
    `Captura mediana: meses SPY alcistas SCHD ${signed(dg.capture_up_median_pct, 1)}% contra ` +
    `${signed(dg.spy_up_median_pct, 1)}%; bajistas ${signed(dg.capture_down_median_pct, 1)}% ` +
    `contra ${signed(dg.spy_down_median_pct, 1)}% — amortigua poco en la mediana, más en el ` +
    `drawdown. Ganó a SPY el ${fmt(dg.win_months_pct, 0)}% de los meses y en ventanas de 36 ` +
    `meses solo el ${fmt(dg.excess36_win_pct, 0)}% (exceso actual ` +
    `${signed(dg.excess36_current_pct, 1)}% acumulado). Ratio SCHD/SPY en ` +
    `${fmt(dg.ratio_end, 2)} tras pico ${fmt(dg.ratio_max, 2)} en ` +
    `${dg.ratio_max_date.slice(0, 7)}; corr. con VIG ${fmt(dg.corr_vig, 2)}. SCHD ya era proxy ` +
    `en la sección XX; aquí el régimen. Código: strategies/dividend_growth.py.`;

  window.FA_WAVE19 = { nfciRow, phillipsRow, goldMinersRow, divGrowthRow };
})();
