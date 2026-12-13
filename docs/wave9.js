"use strict";
/* Finance Analytics ola 9 — internacional/emergentes (XXXII),
   efectivo/letras reales (XXXIII), covered call JEPI/QYLD (XXXIV)
   y spreads de crédito (XXXV). Datos reales yfinance + FRED.
   Validado en tests/validate_wave9.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const INT = window.INTERNATIONAL_DATA, CASH = window.CASH_DATA,
        CC = window.COVEREDCALL_DATA, CRED = window.CREDIT_DATA;
  if (!INT || !CASH || !CC || !CRED) {
    $("int-intro").textContent = "No se pudieron cargar los datos de la ola 9. " +
      "Ejecuta risk/international_diversification.py, macro/cash_real_yields.py, " +
      "strategies/covered_call.py y macro/credit_spreads.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
  const row = (rows, key, val) => rows.find(r => r[key] === val);

  /* tira de edición XXXII–XXXV */
  const intSpy = row(INT.rows, "key", "spy100"),
        intGlob = row(INT.rows, "key", "global60");
  const jepi = row(CC.jepi_block.solo, "ticker", "JEPI"),
        qyld = row(CC.qyld_block.solo, "ticker", "QYLD");
  $("strip-internacional").textContent =
    `60/30/10 CAGR ${fmt(intGlob.cagr_pct, 1)}% vs SPY ${fmt(intSpy.cagr_pct, 1)}%`;
  $("strip-efectivo").textContent =
    `letra real ${signed(CASH.current.real_simple_pp, 2)} pp (nominal ${fmt(CASH.current.nominal_monthly_pct, 1)}%)`;
  $("strip-coveredcall").textContent =
    `JEPI CAGR ${fmt(jepi.cagr_pct, 1)}% · QYLD ${fmt(qyld.cagr_pct, 1)}% (yield ≠ retorno)`;
  $("strip-credito").textContent =
    `Baa ${fmt(CRED.current.baa10y_pp, 2)} pp · HY OAS ${fmt(CRED.hy_oas_current_pp, 2)} pp`;

  /* ================= XXXII. Internacional ================= */
  const efa = row(INT.solo, "ticker", "EFA"), eem = row(INT.solo, "ticker", "EEM");
  const lb = INT.long_block;
  $("int-intro").innerHTML =
    `Diversificar fuera de EE. UU. ha sido, en esta muestra, pagar por diversificar. ` +
    `En el periodo común (${INT.meta.common_start} → ${INT.meta.cutoff}, USD sin cobertura) ` +
    `100% SPY hizo <strong>${fmt(intSpy.final_multiple, 2)}×, CAGR ${fmt(intSpy.cagr_pct, 2)}%, ` +
    `DD ${fmt(intSpy.max_dd_pct, 0)}%</strong>; 60/30/10 SPY/EFA/EEM hizo ` +
    `${fmt(intGlob.final_multiple, 2)}× (CAGR ${fmt(intGlob.cagr_pct, 2)}%, vol ` +
    `${fmt(intGlob.vol_pct, 1)}% vs ${fmt(intSpy.vol_pct, 1)}%, DD ${fmt(intGlob.max_dd_pct, 0)}%): ` +
    `menos retorno, más volatilidad y peor caída. EFA solo: CAGR ${fmt(efa.cagr_pct, 1)}% con ` +
    `corr. ${fmt(efa.corr_vs_spy, 2)} con SPY y bate a SPY en solo el ` +
    `${fmt(efa.rolling_vs_spy["10y"].win_pct, 0)}% de ventanas de 10 años; EEM: ` +
    `${fmt(eem.cagr_pct, 1)}% con vol ${fmt(eem.vol_pct, 0)}% y DD ${fmt(eem.max_dd_pct, 0)}%. ` +
    `No es que internacional «no sirva»: es que EE. UU. ganó dos décadas seguidas.`;
  function renderIntGrid() {
    const pct = Number($("int-pct").value);
    const g = INT.grid_intl.find(x => x.intl_pct === pct) || INT.grid_intl[0];
    $("int-pct-out").textContent = fmt(g.intl_pct, 0) + "% internacional";
    const nums = [["CAGR cartera", fmt(g.cagr_pct, 2) + "%", ""],
                  ["Vol cartera", fmt(g.vol_pct, 1) + "%", ""],
                  ["Sharpe", fmt(g.sharpe, 2), ""],
                  ["Max DD", fmt(g.max_dd_pct, 0) + "%", "neg"]];
    $("int-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    $("int-readout").textContent =
      `${fmt(100 - g.intl_pct, 0)}% SPY / ${fmt(g.intl_pct * 0.75, 1)}% EFA / ` +
      `${fmt(g.intl_pct * 0.25, 1)}% EEM: CAGR ${fmt(g.cagr_pct, 2)}%, vol ` +
      `${fmt(g.vol_pct, 1)}%, DD ${fmt(g.max_dd_pct, 1)}% (100% SPY: ` +
      `${fmt(intSpy.cagr_pct, 2)}% / ${fmt(intSpy.vol_pct, 1)}% / ` +
      `${fmt(intSpy.max_dd_pct, 1)}%). En esta muestra cada punto internacional ` +
      `restó CAGR y sumó vol; la rejilla es historia, no promesa.`;
    return g;
  }
  $("int-pct").addEventListener("input", renderIntGrid);
  $("int-controls").addEventListener("submit", e => e.preventDefault());
  renderIntGrid();
  $("int-note").textContent = `${INT.meta.common_start} → ${INT.meta.cutoff} · rebalanceo anual · escala log`;
  const intChart = makeChart($("int-chart"), $("int-tip"), $("int-chart-readout"), () => {
    const series = [];
    if ($("int-show-spy").checked) series.push({ label: "100% SPY", color: "#8c2f1b",
      width: 2, data: INT.series.spy100, fmt: v => fmt(v, 2) + "×" });
    if ($("int-show-global").checked) series.push({ label: "60/30/10", color: "#14532d",
      width: 2.2, data: INT.series.global60, fmt: v => fmt(v, 2) + "×" });
    if ($("int-show-fifty").checked) series.push({ label: "50% intl", color: "#3d5a80",
      width: 1.8, dash: [5, 4], data: INT.series.fifty, fmt: v => fmt(v, 2) + "×" });
    return { dates: INT.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  ["int-show-spy", "int-show-global", "int-show-fifty"].forEach(id =>
    $(id).addEventListener("change", () => intChart.draw()));
  intChart.draw();
  $("int-caption").textContent =
    `Periodo común ${INT.meta.common_start} → ${INT.meta.cutoff} (lo limita AGG; ` +
    `EFA desde 2001 y EEM desde 2003-04 en Yahoo), rebalanceo anual, coste 10 pb.`;
  $("int-table").querySelector("tbody").innerHTML = INT.rows.map(r =>
    `<tr${r.key === "spy100" ? ' class="hl"' : ""}><td>${r.label}</td>` +
    `<td>${fmt(r.final_multiple, 2)}×</td><td>${fmt(r.cagr_pct, 2)}%</td>` +
    `<td>${fmt(r.vol_pct, 1)}%</td><td>${fmt(r.sharpe, 2)}</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td></tr>`).join("");
  $("int-solo-table").querySelector("tbody").innerHTML = INT.solo.map(r =>
    `<tr><td>${r.label}</td><td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct, 1)}%</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${r.beta_vs_spy == null ? "—" : fmt(r.beta_vs_spy, 2)}</td>` +
    `<td>${r.corr_vs_spy == null ? "—" : fmt(r.corr_vs_spy, 2)}</td>` +
    `<td>${r.rolling_vs_spy == null ? "—" : fmt(r.rolling_vs_spy["10y"].win_pct, 1) + "%"}</td></tr>`
  ).join("");
  $("int-window-table").querySelector("tbody").innerHTML = INT.windows.map(w =>
    `<tr><td>${w.window}</td>` + ["SPY", "EFA", "EEM", "AGG"].map(t =>
      `<td class="${w[t] < 0 ? "neg" : "pos"}">${signed(w[t], 1)}%</td>`).join("") + `</tr>`
  ).join("");
  $("int-facts").textContent =
    `Bloque largo EFA vs SPY desde ${lb.start}: ratio EFA/SPY de ${fmt(lb.ratio_max, 2)} en ` +
    `${lb.ratio_max_date} a ${fmt(lb.ratio_final, 2)} al corte (${fmt(lb.ratio_dd_from_peak_pct, 0)}% ` +
    `desde el pico relativo). EFA batió a SPY en ${INT.calendar_wins.efa_beats_spy} de ` +
    `${INT.calendar_wins.years} años naturales y EEM en ${INT.calendar_wins.eem_beats_spy}, ` +
    `pero las derrotas fueron más profundas. En la GFC EFA ${signed(INT.windows[0].EFA, 0)}% y ` +
    `EEM ${signed(INT.windows[0].EEM, 0)}% contra SPY ${signed(INT.windows[0].SPY, 0)}%: en estrés ` +
    `la correlación manda y la divisa sin cobertura no salvó. Código: ` +
    `risk/international_diversification.py.`;

  /* ================= XXXIII. Efectivo y letras ================= */
  const cur = CASH.current, realStats = CASH.stats.real;
  const pp2000 = CASH.purchasing_power.find(p => p.start.startsWith("2000"));
  const bil = row(CASH.solo, "ticker", "BIL");
  $("cash-intro").innerHTML =
    `El activo «sin riesgo» pierde poder adquisitivo con frecuencia. Al ` +
    `${cur.asof_month.slice(0, 7)} (FRED) la letra a 3 meses paga ` +
    `<strong>${fmt(cur.nominal_monthly_pct, 2)}% nominal</strong> con inflación IPC interanual del ` +
    `${fmt(cur.inflation_yoy_pct, 2)}%: real ex post de <strong>${signed(cur.real_simple_pp, 2)} pp</strong> ` +
    `(diaria DTB3 al ${cur.dtb3_date}: ${fmt(cur.dtb3_daily_pct, 2)}%). Desde 1948 el real fue ` +
    `negativo el ${fmt(realStats.pct_negative, 0)}% de los meses (mediana ` +
    `${signed(realStats.median_pct, 2)} pp, peor ${fmt(realStats.min_pct, 1)} pp en ` +
    `${realStats.min_date.slice(0, 7)}). Desde 2000, 1 en letras vale hoy ` +
    `${fmt(pp2000.real_multiple, 2)} en poder adquisitivo (CAGR real ` +
    `${signed(pp2000.real_cagr_pct, 2)}%): un cuarto de siglo perdiendo contra el IPC, ` +
    `sin contar impuestos.`;
  const cashNums = [
    ["Letra 3m nominal", fmt(cur.nominal_monthly_pct, 2) + "%", ""],
    ["Inflación IPC i.a.", fmt(cur.inflation_yoy_pct, 2) + "%", ""],
    ["Real ex post", signed(cur.real_simple_pp, 2) + " pp",
     cur.real_simple_pp < 0 ? "neg" : "pos"],
    ["Meses real < 0 (desde 1948)", fmt(realStats.pct_negative, 0) + "%", ""]];
  $("cash-numbers").innerHTML = cashNums.map(([k, v, c]) =>
    `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function cashRealFisher(inflationPct) {
    return ((1 + cur.dtb3_daily_pct / 100) / (1 + inflationPct / 100) - 1) * 100;
  }
  function renderCashScenario() {
    const infl = Number($("cash-inflation").value);
    const real = cashRealFisher(infl);
    $("cash-inflation-out").textContent = fmt(infl, 1) + "% anual";
    $("cash-readout").textContent =
      `Con inflación del ${fmt(infl, 1)}% y letra al ${fmt(cur.dtb3_daily_pct, 2)}% ` +
      `(DTB3 ${cur.dtb3_date}), el real Fisher sería ${signed(real, 2)}% anual ` +
      `(simple ${signed(cur.dtb3_daily_pct - infl, 2)} pp), antes de impuestos: ` +
      `el interés tributa, así que el real neto es menor.`;
    return real;
  }
  $("cash-inflation").addEventListener("input", renderCashScenario);
  $("cash-controls").addEventListener("submit", e => e.preventDefault());
  renderCashScenario();
  $("cash-note").textContent = `FRED mensual desde 1954 · corte ${cur.asof_month}`;
  const cashChart = makeChart($("cash-chart"), $("cash-tip"), $("cash-chart-readout"), () => {
    const series = [];
    if ($("cash-show-nominal").checked) series.push({ label: "Letra 3m", color: "#8c2f1b",
      width: 2, data: CASH.series.nominal, fmt: v => fmt(v, 2) + "%" });
    if ($("cash-show-infl").checked) series.push({ label: "Inflación i.a.", color: "#b07d2b",
      width: 1.8, dash: [5, 4], data: CASH.series.inflation, fmt: v => fmt(v, 2) + "%" });
    if ($("cash-show-real").checked) series.push({ label: "Real ex post", color: "#14532d",
      width: 2.2, data: CASH.series.real, fmt: v => signed(v, 2) + " pp" });
    return { dates: CASH.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["cash-show-nominal", "cash-show-infl", "cash-show-real"].forEach(id =>
    $(id).addEventListener("change", () => cashChart.draw()));
  cashChart.draw();
  $("cash-era-caption").textContent =
    `Real ex post = TB3MS − inflación IPC interanual (aproximado: letra de hoy contra ` +
    `inflación de los últimos 12 meses). Racha negativa más larga: ` +
    `${fmt(CASH.longest_negative_streak_months, 0)} meses seguidos.`;
  $("cash-era-table").querySelector("tbody").innerHTML = CASH.eras.map(e =>
    `<tr><td>${e.era}</td><td>${fmt(e.nominal_mean_pct, 2)}%</td>` +
    `<td>${fmt(e.inflation_mean_pct, 2)}%</td>` +
    `<td class="${e.real_mean_pp < 0 ? "neg" : "pos"}">${signed(e.real_mean_pp, 2)} pp</td>` +
    `<td>${fmt(e.pct_months_negative_real, 0)}%</td></tr>`).join("");
  $("cash-pp-table").querySelector("tbody").innerHTML = CASH.purchasing_power.map(p =>
    `<tr><td>${p.start.slice(0, 4)}</td><td>${fmt(p.real_multiple, 3)}×</td>` +
    `<td class="${p.real_cagr_pct < 0 ? "neg" : "pos"}">${signed(p.real_cagr_pct, 2)}%</td>` +
    `<td class="neg">${fmt(p.worst_real_dd_pct, 1)}%</td>` +
    `<td>${p.worst_real_dd_date.slice(0, 7)}</td></tr>`).join("");
  $("cash-etf-table").querySelector("tbody").innerHTML = CASH.solo.map(r =>
    `<tr><td>${r.ticker}</td><td>${fmt(r.final_multiple, 3)}×</td>` +
    `<td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct, 2)}%</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td></tr>`).join("");
  const r10 = CASH.rolling10y_real;
  $("cash-facts").textContent =
    `A 10 años rodantes el efectivo rindió en real una mediana de ${signed(r10.median_pct, 2)}% ` +
    `anual, negativo el ${fmt(r10.pct_negative, 0)}% de los meses (peor ${fmt(r10.min_pct, 2)}% ` +
    `anual hasta ${r10.min_end.slice(0, 7)}; hoy ${signed(r10.current_pct, 2)}%). Cotizado: BIL ` +
    `CAGR ${fmt(bil.cagr_pct, 2)}% nominal desde ${CASH.meta.etf_start} con DD ` +
    `${fmt(bil.max_dd_pct, 1)}% — estabilidad nominal, no real. El efectivo es liquidez y ` +
    `opcionalidad, no una inversión de largo plazo. Código: macro/cash_real_yields.py.`;

  /* ================= XXXIV. Covered call ================= */
  const spyJ = row(CC.jepi_block.solo, "ticker", "SPY");
  const qqq = row(CC.qyld_block.solo, "ticker", "QQQ");
  const jepq = row(CC.jepq_block.solo, "ticker", "JEPQ");
  const decQ = CC.decomposition.QYLD, decJ = CC.decomposition.JEPI;
  $("cc-intro").innerHTML =
    `Vender calls cubiertas convierte subida incierta en prima cierta; la factura llega en ` +
    `los años buenos. Desde ${CC.jepi_block.start} (JEPI no existía antes: sin GFC, declarado) ` +
    `JEPI hizo <strong>${fmt(jepi.final_multiple, 2)}×, CAGR ${fmt(jepi.cagr_pct, 2)}%, vol ` +
    `${fmt(jepi.vol_pct, 1)}%, DD ${fmt(jepi.max_dd_pct, 0)}%</strong> contra SPY ` +
    `${fmt(spyJ.final_multiple, 2)}× (${fmt(spyJ.cagr_pct, 2)}%, vol ${fmt(spyJ.vol_pct, 1)}%, ` +
    `DD ${fmt(spyJ.max_dd_pct, 0)}%): captura mensual ↑${fmt(jepi.up_capture_pct, 0)}%/` +
    `↓${fmt(jepi.down_capture_pct, 0)}% y bate a SPY en el ` +
    `${fmt(jepi.rolling_vs_bench["3y"].win_pct, 0)}% de ventanas de 3 años. QYLD desde ` +
    `${CC.qyld_block.start} es el aviso largo: CAGR ${fmt(qyld.cagr_pct, 2)}% contra QQQ ` +
    `${fmt(qqq.cagr_pct, 2)}%, captura ↑${fmt(qyld.up_capture_pct, 0)}%/` +
    `↓${fmt(qyld.down_capture_pct, 0)}% — renuncia a más subida de la que evita de bajada.`;
  function renderCcGrid() {
    const pct = Number($("cc-pct").value);
    const g = CC.grids.spy_jepi.find(x => x.cc_pct === pct) || CC.grids.spy_jepi[0];
    $("cc-pct-out").textContent = fmt(g.cc_pct, 0) + "% JEPI";
    const nums = [["CAGR mezcla", fmt(g.cagr_pct, 2) + "%", ""],
                  ["Vol mezcla", fmt(g.vol_pct, 1) + "%", ""],
                  ["Sharpe", fmt(g.sharpe, 2), ""],
                  ["Max DD", fmt(g.max_dd_pct, 0) + "%", "neg"]];
    $("cc-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    $("cc-readout").textContent =
      `${fmt(100 - g.cc_pct, 0)}% SPY / ${fmt(g.cc_pct, 0)}% JEPI desde ` +
      `${CC.jepi_block.start}: CAGR ${fmt(g.cagr_pct, 2)}%, vol ${fmt(g.vol_pct, 1)}%, ` +
      `DD ${fmt(g.max_dd_pct, 1)}% (100% SPY: ${fmt(spyJ.cagr_pct, 2)}% / ` +
      `${fmt(spyJ.vol_pct, 1)}% / ${fmt(spyJ.max_dd_pct, 1)}%). Menos vol a cambio de ` +
      `menos capital final; y el periodo no incluye una GFC.`;
    return g;
  }
  $("cc-pct").addEventListener("input", renderCcGrid);
  $("cc-controls").addEventListener("submit", e => e.preventDefault());
  renderCcGrid();
  $("cc-note").textContent = `${CC.jepi_block.start} → ${CC.jepi_block.cutoff} · escala log`;
  const ccChart = makeChart($("cc-chart"), $("cc-tip"), $("cc-chart-readout"), () => {
    const series = [];
    if ($("cc-show-spy").checked) series.push({ label: "SPY", color: "#8c2f1b",
      width: 2, data: CC.series.jepi.spy, fmt: v => fmt(v, 2) + "×" });
    if ($("cc-show-jepi").checked) series.push({ label: "JEPI", color: "#14532d",
      width: 2.2, data: CC.series.jepi.jepi, fmt: v => fmt(v, 2) + "×" });
    return { dates: CC.series.jepi.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["cc-show-spy", "cc-show-jepi"].forEach(id =>
    $(id).addEventListener("change", () => ccChart.draw()));
  ccChart.draw();
  $("cc-caption").textContent =
    `JEPI/SPY desde ${CC.jepi_block.start}; QYLD/QQQ desde ${CC.qyld_block.start}; ` +
    `JEPQ/QQQ desde ${CC.jepq_block.start}. Retorno total ajustado, captura mensual.`;
  const ccRows = [spyJ, jepi, qqq, qyld, jepq];
  $("cc-table").querySelector("tbody").innerHTML = ccRows.map(r =>
    `<tr><td>${r.label}</td><td>${fmt(r.final_multiple, 2)}×</td>` +
    `<td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct, 1)}%</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${r.up_capture_pct == null ? "—" :
      fmt(r.up_capture_pct, 0) + "%/" + fmt(r.down_capture_pct, 0) + "%"}</td>` +
    `<td>${r.rolling_vs_bench == null ? "—" :
      fmt(r.rolling_vs_bench["3y"].win_pct, 1) + "%"}</td></tr>`).join("");
  $("cc-decomp-table").querySelector("tbody").innerHTML =
    ["JEPI", "QYLD", "JEPQ", "SPY", "QQQ"].map(t => {
      const d = CC.decomposition[t];
      return `<tr><td>${t} (desde ${d.first_date.slice(0, 4)})</td>` +
        `<td>${fmt(d.price_first, 2)} → ${fmt(d.price_last, 2)}</td>` +
        `<td class="${d.price_change_pct < 0 ? "neg" : "pos"}">${signed(d.price_change_pct, 1)}%</td>` +
        `<td>${fmt(d.dist_sum_per_share, 2)}</td>` +
        `<td>${fmt(d.trailing12m_yield_pct, 2)}%</td></tr>`;
    }).join("");
  $("cc-window-table").querySelector("tbody").innerHTML = CC.windows.map(w =>
    `<tr><td>${w.window}</td>` + ["SPY", "JEPI", "QQQ", "QYLD"].map(t =>
      w[t] == null ? `<td>—</td>` :
      `<td class="${w[t] < 0 ? "neg" : "pos"}">${signed(w[t], 1)}%</td>`).join("") + `</tr>`
  ).join("");
  $("cc-facts").textContent =
    `La descomposición es el titular: QYLD reparte un yield 12m del ` +
    `${fmt(decQ.trailing12m_yield_pct, 1)}% pero su precio sin ajustar cayó de ` +
    `${fmt(decQ.price_first, 2)} a ${fmt(decQ.price_last, 2)} (${signed(decQ.price_change_pct, 0)}%): ` +
    `buena parte de la «renta» es tu propio capital volviendo. JEPI reparte ` +
    `${fmt(decJ.trailing12m_yield_pct, 1)}% con precio ${signed(decJ.price_change_pct, 0)}% desde ` +
    `2020 — mejor diseño, misma aritmética: en 2023–corte JEPI ${signed(CC.windows[2].JEPI, 0)}% ` +
    `contra SPY ${signed(CC.windows[2].SPY, 0)}%. Sin impuestos, que además suelen castigar la ` +
    `distribución. Código: strategies/covered_call.py.`;

  /* ================= XXXV. Spreads de crédito ================= */
  const baaStats = CRED.stats.BAA10Y;
  const hyg = row(CRED.solo, "ticker", "HYG"), lqd = row(CRED.solo, "ticker", "LQD"),
        ief = row(CRED.solo, "ticker", "IEF");
  const credBase = row(CRED.rows, "key", "base6040"),
        credHyg = row(CRED.rows, "key", "hyg_bond");
  $("cred-intro").innerHTML =
    `El spread es el precio del miedo a impagar, y hoy pagan poco por él. Al ` +
    `${CRED.current.asof} (FRED) el Baa de Moody's rinde <strong>${fmt(CRED.current.baa10y_pp, 2)} pp</strong> ` +
    `sobre el Tesoro 10a — percentil ${fmt(baaStats.percentile, 0)} desde 1986 (mediana ` +
    `${fmt(baaStats.median_pct, 2)} pp, máximo ${fmt(baaStats.max_pct, 2)} pp el ` +
    `${baaStats.max_date}) — y el OAS high yield ICE BofA está en ` +
    `<strong>${fmt(CRED.hy_oas_current_pp, 2)} pp</strong> (solo ~3 años en FRED por licencia, ` +
    `desde ${CRED.meta.oas_start}: declarado, no se finge historia HY larga). Cotizado desde ` +
    `${CRED.meta.etf_start}: HYG CAGR ${fmt(hyg.cagr_pct, 2)}% con DD ${fmt(hyg.max_dd_pct, 0)}% y ` +
    `corr. ${fmt(hyg.corr_vs_spy, 2)} con SPY; LQD ${fmt(lqd.cagr_pct, 2)}% / DD ` +
    `${fmt(lqd.max_dd_pct, 0)}%; IEF (Tesoro) ${fmt(ief.cagr_pct, 2)}%. El crédito pagó algo ` +
    `más que el Tesoro cobrando como bolsa en la crisis.`;
  const credNums = [
    ["Baa − Tesoro 10a", fmt(CRED.current.baa10y_pp, 2) + " pp", ""],
    ["Percentil Baa desde 1986", fmt(baaStats.percentile, 0), "neg"],
    ["HY OAS (ICE, 3a)", fmt(CRED.hy_oas_current_pp, 2) + " pp", ""],
    ["Baa − Aaa", fmt(CRED.current.baa_minus_aaa_pp, 2) + " pp", ""]];
  $("cred-numbers").innerHTML = credNums.map(([k, v, c]) =>
    `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function breakevenDefault(lgdPct) {
    return CRED.hy_oas_current_pp / (lgdPct / 100);
  }
  function renderCredScenario() {
    const lgd = Number($("cred-lgd").value);
    const be = breakevenDefault(lgd);
    $("cred-lgd-out").textContent = fmt(lgd, 0) + "%";
    $("cred-readout").textContent =
      `Con spread HY de ${fmt(CRED.hy_oas_current_pp, 2)} pp y LGD del ${fmt(lgd, 0)}%, ` +
      `el impago anual de equilibrio es ${fmt(be, 2)}%: por debajo, el spread compensa ` +
      `la pérdida esperada; por encima, no. Aritmética sin efecto precio: si el spread ` +
      `se abre, el precio cae hoy aunque nadie impague todavía.`;
    return be;
  }
  $("cred-lgd").addEventListener("input", renderCredScenario);
  $("cred-controls").addEventListener("submit", e => e.preventDefault());
  renderCredScenario();
  $("cred-note").textContent = `FRED mensual · Baa desde 1986 · corte ${CRED.current.asof}`;
  const credChart = makeChart($("cred-chart"), $("cred-tip"), $("cred-chart-readout"), () => {
    const series = [];
    if ($("cred-show-baa").checked) series.push({ label: "Baa − 10a", color: "#8c2f1b",
      width: 2.2, data: CRED.series.baa, fmt: v => fmt(v, 2) + " pp" });
    if ($("cred-show-aaa").checked) series.push({ label: "Aaa − 10a", color: "#14532d",
      width: 1.8, dash: [5, 4], data: CRED.series.aaa, fmt: v => fmt(v, 2) + " pp" });
    return { dates: CRED.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + " pp" };
  });
  ["cred-show-baa", "cred-show-aaa"].forEach(id =>
    $(id).addEventListener("change", () => credChart.draw()));
  credChart.draw();
  $("cred-oas-caption").textContent =
    `ICE BofA OAS vía FRED: la licencia solo sirve ~3 años (desde ${CRED.meta.oas_start}); ` +
    `percentiles sobre esa ventana corta, no historia completa.`;
  $("cred-oas-table").querySelector("tbody").innerHTML = CRED.oas.map(o =>
    `<tr><td>${o.label}</td><td>${fmt(o.current_pct, 2)} pp</td>` +
    `<td>${fmt(o.median_pct, 2)} pp</td>` +
    `<td>${fmt(o.min_pct, 2)}–${fmt(o.max_pct, 2)} pp</td>` +
    `<td>${fmt(o.percentile, 0)}</td></tr>`).join("");
  $("cred-solo-table").querySelector("tbody").innerHTML = CRED.solo.map(r =>
    `<tr><td>${r.label}</td><td>${fmt(r.final_multiple, 2)}×</td>` +
    `<td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct, 1)}%</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${fmt(r.corr_vs_spy, 2)}</td><td>${fmt(r.corr_vs_ief, 2)}</td></tr>`).join("");
  $("cred-fwd-caption").textContent =
    `Retorno forward mediano por quintil del spread Baa al inicio (meses con datos ETF ` +
    `desde 2007, ventanas solapadas: descriptivo). Spread ancho pagó después — porque ` +
    `era el precio del pánico ya ocurrido.`;
  $("cred-fwd-table").querySelector("tbody").innerHTML =
    CRED.forward_1y_by_baa_quintile.map((q, i) => {
      const q3 = CRED.forward_3y_by_baa_quintile[i];
      return `<tr><td>Q${q.quintile}</td>` +
        `<td>${fmt(q.spread_min_pp, 2)}–${fmt(q.spread_max_pp, 2)}</td>` +
        ["HYG", "LQD", "IEF", "SPY"].map(t =>
          `<td class="${q[t] < 0 ? "neg" : "pos"}">${signed(q[t], 1)}%</td>`).join("") +
        `<td class="pos">${signed(q3.HYG, 1)}%</td></tr>`;
    }).join("");
  $("cred-window-table").querySelector("tbody").innerHTML = CRED.windows.map((w, i) =>
    `<tr><td>${w.window}</td>` + ["HYG", "LQD", "IEF", "SPY"].map(t =>
      `<td class="${w[t] < 0 ? "neg" : "pos"}">${signed(w[t], 1)}%</td>`).join("") +
    `<td>${fmt(CRED.spread_windows[i].baa_max_pp, 2)}</td></tr>`).join("");
  $("cred-facts").textContent =
    `En cartera: meter 20% HYG en la pata de bonos (60/20/20) subió el CAGR a ` +
    `${fmt(credHyg.cagr_pct, 2)}% desde ${fmt(credBase.cagr_pct, 2)}% del 60/40, pero el DD ` +
    `empeoró a ${fmt(credHyg.max_dd_pct, 0)}% desde ${fmt(credBase.max_dd_pct, 0)}% y el Sharpe ` +
    `bajó (${fmt(credHyg.sharpe, 2)} vs ${fmt(credBase.sharpe, 2)}): es beta de bolsa con ` +
    `cupón. El Baa superó 3 pp el ${fmt(CRED.episodes[1].pct_days_above, 0)}% de los días ` +
    `desde 1986 (última vez ${CRED.episodes[1].last_above}); hoy, en percentil ` +
    `${fmt(baaStats.percentile, 0)}, el colchón es fino. Código: macro/credit_spreads.py.`;

  window.FA_WAVE9 = { cashRealFisher, breakevenDefault };
})();
