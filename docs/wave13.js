"use strict";
/* Finance Analytics ola 13 — amplitud laboral (XLIX), SLOOS (L),
   equiponderado RSP/SPY (LI) y ratio cobre/oro (LII). Datos reales
   FRED/yfinance; escenarios = consulta de tabla etiquetada.
   Validado en tests/validate_wave13.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const LAB = window.LABOR_DATA, SLO = window.SLOOS_DATA,
        EW = window.EQUALWEIGHT_DATA, CU = window.COPPERGOLD_DATA;
  if (!LAB || !SLO || !EW || !CU) {
    $("lab-intro").textContent = "No se pudieron cargar los datos de la ola 13. " +
      "Ejecuta macro/labor_breadth.py, macro/sloos_credit.py, " +
      "strategies/equal_weight_concentration.py y macro/copper_gold_ratio.py.";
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

  /* tira de edición XLIX–LII */
  $("strip-labor").textContent =
    `EPOP ${fmt(LAB.current.epop.current_pct, 1)}% · quits ${fmt(LAB.current.quits.current_pct, 1)}%`;
  $("strip-sloos").textContent =
    `neto ${signed(SLO.current.sloos_large_pct, 1)}% · crédito ${signed(SLO.current.loan_yoy_pct, 1)}% i.a.`;
  $("strip-ew").textContent =
    `RSP/SPY ${signed(EW.current.vs_peak_pct, 0)}% vs pico · 3a ${signed(EW.current.roll36_current_pp, 1)} pp/año`;
  $("strip-cuau").textContent =
    `ratio pct ${fmt(CU.current.ratio_percentile, 0)} · 12m ${signed(CU.current.ratio_chg12_pct, 0)}%`;

  /* ================= XLIX. Amplitud laboral ================= */
  const lc = LAB.current;
  $("lab-intro").innerHTML =
    `El paro es un titular; la amplitud es otra cosa. El empleo sobre población de ` +
    `25–54 años (EPOP) está en <strong>${fmt(lc.epop.current_pct, 1)}%</strong> al ` +
    `${lc.epop.asof.slice(0, 7)} (percentil ${fmt(lc.epop.percentile, 0)} desde 1948, ` +
    `${signed(lc.epop_vs_2020_02_pp, 1)} pp sobre feb-2020; máximo ${fmt(lc.epop.max_pct, 1)}% ` +
    `en ${lc.epop.max_date.slice(0, 7)}), mientras la participación total es ` +
    `${fmt(lc.participation.current_pct, 1)}% (${signed(lc.part_vs_2020_02_pp, 1)} pp vs ` +
    `feb-2020: envejecimiento, no solo ciclo). Las renuncias (quits JOLTS) bajaron a ` +
    `<strong>${fmt(lc.quits.current_pct, 1)}%</strong> al ${lc.quits.asof.slice(0, 7)} ` +
    `(${signed(lc.quits_vs_peak_pp, 1)} pp bajo el pico de ${fmt(lc.quits.max_pct, 1)}% de ` +
    `${lc.quits.max_date.slice(0, 7)}) y las vacantes a ${fmt(lc.openings.current_pct, 1)}%. ` +
    `El salario medio crece ${fmt(lc.wage_yoy.current_pct, 1)}% interanual y el ECI ` +
    `${fmt(lc.eci_yoy.current_pct, 1)}%: mercado laboral amplio pero ya sin la fiebre de 2021–22.`;
  numbers("lab-numbers", [
    ["EPOP 25–54", fmt(lc.epop.current_pct, 1) + "%", ""],
    ["Participación", fmt(lc.participation.current_pct, 1) + "%", ""],
    ["Quits", fmt(lc.quits.current_pct, 1) + "%", ""],
    ["Salario i.a.", fmt(lc.wage_yoy.current_pct, 1) + "%", ""],
  ]);
  function laborBucket(quitsPct) {
    return nearest(LAB.scenario_grid, "quits_pct", quitsPct);
  }
  function renderLabScenario() {
    const b = laborBucket(Number($("lab-scenario").value));
    $("lab-scenario-out").textContent = fmt(b.quits_pct, 1) + "%";
    $("lab-readout").textContent =
      `Quits de ${fmt(b.quits_pct, 1)}% = bucket «${b.bucket}» (${fmt(b.months, 0)} meses): ` +
      `salario interanual mediano 12 meses después ${fmt(b.wage_yoy_fwd12_median_pct, 1)}% y ` +
      `EPOP ${signed(b.epop_chg_fwd12_median_pp, 1)} pp en el año. Consulta de tabla histórica, no predicción.`;
    return b.wage_yoy_fwd12_median_pct;
  }
  $("lab-scenario").addEventListener("input", renderLabScenario);
  $("lab-controls").addEventListener("submit", e => e.preventDefault());
  renderLabScenario();
  $("lab-note").textContent = `1948 → ${lc.epop.asof.slice(0, 7)} · FRED mensual`;
  const labChart = makeChart($("lab-chart"), $("lab-tip"), $("lab-chart-readout"), () => {
    const series = [];
    if ($("lab-show-epop").checked) series.push({ label: "EPOP 25–54", color: "#14532d",
      width: 2.2, data: LAB.series.epop, fmt: v => fmt(v, 1) + "%" });
    if ($("lab-show-part").checked) series.push({ label: "Participación", color: "#8c2f1b",
      width: 1.6, data: LAB.series.participation, fmt: v => fmt(v, 1) + "%" });
    return { dates: LAB.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["lab-show-epop", "lab-show-part"].forEach(id =>
    $(id).addEventListener("change", () => labChart.draw()));
  labChart.draw();
  $("lab-lag-table").querySelector("tbody").innerHTML =
    LAB.lead_lag_monthly.map(r =>
      `<tr${r.lag === lc.best_lag_months.lag ? ' class="hl"' : ""}><td>${signed(r.lag, 0)}</td>` +
      `<td>${fmt(r.n, 0)}</td><td>${fmt(r.corr, 2)}</td></tr>`).join("");
  $("lab-facts").textContent =
    `Lead-lag honesto: corr(quits, salario i.a.) contemporánea ${fmt(lc.corr_quits_wage_same, 2)}, ` +
    `máxima ${fmt(lc.best_lag_months.corr, 2)} con el salario ${fmt(lc.best_lag_months.lag, 0)} meses ` +
    `después; con ECI trimestral, ${fmt(lc.corr_quits_eci_same, 2)} contemporánea y ` +
    `${fmt(lc.best_lag_quarters_eci.corr, 2)} a ${fmt(lc.best_lag_quarters_eci.lag, 0)} trimestres. ` +
    `Pero la muestra JOLTS empieza en 2000 y la domina el ciclo COVID, y el salario interanual ` +
    `suaviza 12 meses: parte del «adelanto» es aritmética del suavizado, no causalidad. ` +
    `Código: macro/labor_breadth.py.`;

  /* ================= L. SLOOS ================= */
  const sc = SLO.current;
  $("slo-intro").innerHTML =
    `Cada trimestre la Fed pregunta a los bancos si endurecen el crédito a empresas. ` +
    `Al ${sc.asof_quarter.slice(0, 7)} el neto es <strong>${signed(sc.sloos_large_pct, 1)}%</strong> ` +
    `en grandes/medianas (percentil ${fmt(sc.percentile_large, 0)} desde 1990; mediana histórica ` +
    `${fmt(sc.median_large_pct, 0)}%) y ${signed(sc.sloos_small_pct, 1)}% en pequeñas: ni ` +
    `endurecimiento ni aflojamiento. El crédito C&amp;I crece ${signed(sc.loan_yoy_pct, 1)}% ` +
    `interanual al ${sc.loan_yoy_asof.slice(0, 7)}. La encuesta adelanta al crédito, no ` +
    `necesariamente a la recesión: de ${fmt(sc.episodes, 0)} episodios de endurecimiento ` +
    `≥20%, solo ${fmt(sc.episodes_with_recession_8q, 0)} trajeron recesión NBER en 8 trimestres ` +
    `(1998 y 2022–23 sin recesión detrás; en 2020 el endurecimiento llegó tras el inicio de la recesión, no antes).`;
  numbers("slo-numbers", [
    ["SLOOS grandes", signed(sc.sloos_large_pct, 1) + "% neto", cls(-sc.sloos_large_pct)],
    ["SLOOS pequeñas", signed(sc.sloos_small_pct, 1) + "% neto", cls(-sc.sloos_small_pct)],
    ["Crédito C&I i.a.", signed(sc.loan_yoy_pct, 1) + "%", cls(sc.loan_yoy_pct)],
    ["Pico histórico", fmt(sc.max_large_pct, 0) + "% (" + sc.max_large_date.slice(0, 7) + ")", ""],
  ]);
  function sloosBucket(tighteningPct) {
    return nearest(SLO.scenario_grid, "tightening_pct", tighteningPct);
  }
  function renderSloScenario() {
    const b = sloosBucket(Number($("slo-scenario").value));
    $("slo-scenario-out").textContent = signed(b.tightening_pct, 0) + "% neto";
    $("slo-readout").textContent =
      `Endurecimiento de ${signed(b.tightening_pct, 0)}% = bucket «${b.bucket}» ` +
      `(${fmt(b.quarters, 0)} trimestres): crédito C&I interanual mediano 4 trimestres después ` +
      `${signed(b.loan_yoy_fwd4q_median_pct, 1)}%, con recesión en los 8 trimestres siguientes ` +
      `el ${fmt(b.pct_recession_next8q, 0)}% de las veces (solapado). Consulta histórica, no predicción.`;
    return b.loan_yoy_fwd4q_median_pct;
  }
  $("slo-scenario").addEventListener("input", renderSloScenario);
  $("slo-controls").addEventListener("submit", e => e.preventDefault());
  renderSloScenario();
  $("slo-note").textContent = `1990 → ${sc.asof_quarter.slice(0, 7)} · FRED trimestral`;
  const sloChart = makeChart($("slo-chart"), $("slo-tip"), $("slo-chart-readout"), () => {
    const series = [];
    if ($("slo-show-large").checked) series.push({ label: "SLOOS grandes", color: "#8c2f1b",
      width: 2.2, data: SLO.series.large, fmt: v => signed(v, 1) + "%" });
    if ($("slo-show-small").checked) series.push({ label: "SLOOS pequeñas", color: "#b07d2b",
      width: 1.6, data: SLO.series.small, fmt: v => signed(v, 1) + "%" });
    if ($("slo-show-loan").checked) series.push({ label: "Crédito i.a.", color: "#14532d",
      width: 1.6, dash: [5, 4], data: SLO.series.loan_yoy, fmt: v => signed(v, 1) + "%" });
    return { dates: SLO.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["slo-show-large", "slo-show-small", "slo-show-loan"].forEach(id =>
    $(id).addEventListener("change", () => sloChart.draw()));
  sloChart.draw();
  $("slo-episode-table").querySelector("tbody").innerHTML =
    SLO.episodes.map(e =>
      `<tr${e.recession_within_8q ? "" : ' class="hl"'}><td>${e.start.slice(0, 7)} → ${e.end.slice(0, 7)}</td>` +
      `<td>${fmt(e.quarters_above, 0)}</td><td>${fmt(e.peak_pct, 0)}%</td>` +
      `<td>${e.recession_start ? e.recession_start.slice(0, 7) : "— (sin recesión en 8T)"}</td>` +
      `<td>${e.loan_yoy_fwd4q_pct == null ? "—" : signed(e.loan_yoy_fwd4q_pct, 1) + "%"}</td></tr>`).join("");
  $("slo-facts").textContent =
    `Donde sí manda la encuesta es en el crédito: corr(endurecimiento, crédito i.a.) ` +
    `${fmt(sc.corr_sloos_loan_same, 2)} contemporánea y ${fmt(sc.corr_sloos_loan_fwd4q, 2)} ` +
    `cuatro trimestres después. Con neto >30% el crédito interanual mediano un año después fue ` +
    `negativo; aflojando, de dos dígitos. El % neto mide dirección, no magnitud ni demanda. ` +
    `Código: macro/sloos_credit.py.`;

  /* ================= LI. Equiponderado ================= */
  const ec = EW.current;
  $("ew-intro").innerHTML =
    `El mismo S&amp;P 500, dos pesos: por capitalización (SPY) mandan los gigantes; ` +
    `equiponderado (RSP) cada empresa pesa igual y se rebalancea vendiendo ganadores. ` +
    `Desde ${ec.start_month.slice(0, 7)} casi empatan en absoluto (RSP ${fmt(EW.assets.RSP.multiple, 1)}×, ` +
    `SPY ${fmt(EW.assets.SPY.multiple, 1)}×), pero el ratio RSP/SPY está ` +
    `<strong>${fmt(Math.abs(ec.vs_peak_pct), 0)}% bajo su pico de ${ec.ratio_peak_date.slice(0, 7)}</strong>: ` +
    `una década top-heavy. En rodante a 3 años RSP pierde ${fmt(Math.abs(ec.roll36_current_pp), 1)} pp ` +
    `anuales y solo ha ganado el ${fmt(ec.roll36_pct_positive, 0)}% de las ventanas; el exceso ` +
    `del último año, eso sí, es ${signed(ec.excess_last12_pct, 1)}%. RSP no cubre el dot-com ` +
    `(nace en 2003) y carga sesgo a tamaño medio: proxy de concentración, no medida pura.`;
  numbers("ew-numbers", [
    ["RSP/SPY vs pico", signed(ec.vs_peak_pct, 1) + "%", "neg"],
    ["Exceso 3a", signed(ec.roll36_current_pp, 1) + " pp/año", cls(ec.roll36_current_pp)],
    ["Exceso 12m", signed(ec.excess_last12_pct, 1) + "%", cls(ec.excess_last12_pct)],
    ["Corr. mensual", fmt(ec.corr_monthly, 2), ""],
  ]);
  function blendRow(weightPct) {
    return nearest(EW.blend_grid, "rsp_weight_pct", weightPct);
  }
  function renderEwScenario() {
    const r = blendRow(Number($("ew-scenario").value)), w = r.rsp_weight_pct;
    $("ew-scenario-out").textContent = fmt(w, 0) + "% RSP";
    $("ew-readout").textContent =
      `Mezcla ${fmt(w, 0)}% RSP / ${fmt(100 - w, 0)}% SPY desde ${ec.start_month.slice(0, 7)}: ` +
      `${fmt(r.multiple, 2)}×, CAGR ${fmt(r.cagr_pct, 2)}%, vol ${fmt(r.vol_pct, 1)}%, ` +
      `drawdown ${fmt(r.max_dd_pct, 1)}% (mensual, sin costes). Equiponderar pagó más ` +
      `volatilidad y más drawdown por casi el mismo CAGR: desconcentrar no salió gratis.`;
    return r.cagr_pct;
  }
  $("ew-scenario").addEventListener("input", renderEwScenario);
  $("ew-controls").addEventListener("submit", e => e.preventDefault());
  renderEwScenario();
  $("ew-note").textContent = `${ec.start_month.slice(0, 7)} → ${ec.asof_month.slice(0, 7)} · mensual, 100 = inicio`;
  const ewChart = makeChart($("ew-chart"), $("ew-tip"), $("ew-chart-readout"), () => {
    const series = [];
    if ($("ew-show-ratio").checked) series.push({ label: "RSP/SPY", color: "#14532d",
      width: 2.2, data: EW.series.rsp_spy, fmt: v => fmt(v, 1) });
    return { dates: EW.series.dates, series, log: true, yFmt: v => fmt(v, 0) };
  });
  $("ew-show-ratio").addEventListener("change", () => ewChart.draw());
  ewChart.draw();
  $("ew-era-table").querySelector("tbody").innerHTML = EW.eras.map(e =>
    `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
    `<td>${signed(e.rsp_cagr_pct, 1)}%</td><td>${signed(e.spy_cagr_pct, 1)}%</td>` +
    `<td class="${cls(e.excess_cagr_pp)}">${signed(e.excess_cagr_pp, 1)} pp</td></tr>`).join("");
  $("ew-rev-table").querySelector("tbody").innerHTML = EW.reversion_buckets.map(b =>
    `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
    `<td>${signed(b.past12_median_pct, 1)}%</td>` +
    `<td class="${cls(b.fwd12_median_pct)}">${signed(b.fwd12_median_pct, 1)}%</td>` +
    `<td>${fmt(b.fwd12_pct_positive, 0)}%</td></tr>`).join("");
  $("ew-facts").textContent =
    `Sin reversión explotable en esta muestra: corr(exceso 12m pasado, forward) ` +
    `${fmt(ec.corr_past12_fwd12_excess, 2)} — que RSP venga rezagado no predice que rebote; ` +
    `el cuartil líder siguió ganando más a menudo que el rezagado. Drawdown relativo máximo ` +
    `${fmt(ec.max_rel_dd_pct, 1)}% (valle ${ec.max_rel_dd_date.slice(0, 7)}). ` +
    `Código: strategies/equal_weight_concentration.py.`;

  /* ================= LII. Cobre/oro ================= */
  const cc = CU.current;
  const era20 = CU.eras[2];
  $("cu-intro").innerHTML =
    `El relato dice que el cobre (industria) sobre el oro (refugio) anticipa el rendimiento ` +
    `a 10 años. El ratio está en percentil <strong>${fmt(cc.ratio_percentile, 0)}</strong> ` +
    `desde ${cc.start_month.slice(0, 7)} — el oro ha corrido mucho más que el cobre — aunque ` +
    `sube ${signed(cc.ratio_chg12_pct, 0)}% en 12 meses, con el 10a en ${fmt(cc.y10_pct, 2)}% ` +
    `(media mensual, ${signed(cc.y_chg12_pp, 2)} pp en el año). La correlación de cambios a ` +
    `12 meses es ${fmt(cc.corr_changes12, 2)} contemporánea, pero forward se deshace: los ` +
    `buckets apenas separan el cambio siguiente del 10a y el ${fmt(cc.strong_up_false_pct, 0)}% ` +
    `de las subidas fuertes del ratio fueron falsas señales. Coincide con el ciclo; no lo predice.`;
  numbers("cu-numbers", [
    ["Ratio (×1000)", fmt(cc.ratio_x1000, 2), ""],
    ["Percentil ratio", fmt(cc.ratio_percentile, 0), ""],
    ["Ratio 12m", signed(cc.ratio_chg12_pct, 1) + "%", cls(cc.ratio_chg12_pct)],
    ["10a (media mes)", fmt(cc.y10_pct, 2) + "%", ""],
  ]);
  function copperBucket(chgPct) {
    return nearest(CU.scenario_grid, "ratio_chg_pct", chgPct);
  }
  function renderCuScenario() {
    const b = copperBucket(Number($("cu-scenario").value));
    $("cu-scenario-out").textContent = signed(b.ratio_chg_pct, 0) + "%";
    $("cu-readout").textContent =
      `Cambio 12m de ${signed(b.ratio_chg_pct, 0)}% = bucket «${b.bucket}» (${fmt(b.months, 0)} meses): ` +
      `el 10a cambió una mediana de ${signed(b.y_fwd12_median_pp, 2)} pp en los 12 meses ` +
      `siguientes y subió el ${fmt(b.pct_y_up_fwd12, 0)}% de las veces. Consulta histórica ` +
      `solapada, no predicción: la señal contemporánea no sobrevive al forward.`;
    return b.y_fwd12_median_pp;
  }
  $("cu-scenario").addEventListener("input", renderCuScenario);
  $("cu-controls").addEventListener("submit", e => e.preventDefault());
  renderCuScenario();
  $("cu-note").textContent = `${cc.start_month.slice(0, 7)} → ${cc.asof_month.slice(0, 7)} · mensual, futuros continuos`;
  const cuChart = makeChart($("cu-chart"), $("cu-tip"), $("cu-chart-readout"), () => {
    const series = [];
    if ($("cu-show-ratio").checked) series.push({ label: "Cu/Au", color: "#b07d2b",
      width: 2.2, data: CU.series.ratio_index, fmt: v => fmt(v, 1) });
    return { dates: CU.series.dates, series, log: true, yFmt: v => fmt(v, 0) };
  });
  $("cu-show-ratio").addEventListener("change", () => cuChart.draw());
  cuChart.draw();
  $("cu-bucket-table").querySelector("tbody").innerHTML = CU.buckets.map(b =>
    `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
    `<td class="${cls(b.y_chg12_same_median_pp)}">${signed(b.y_chg12_same_median_pp, 2)} pp</td>` +
    `<td class="${cls(b.y_fwd12_median_pp)}">${signed(b.y_fwd12_median_pp, 2)} pp</td>` +
    `<td>${fmt(b.pct_y_up_fwd12, 0)}%</td></tr>`).join("");
  $("cu-facts").textContent =
    `Por eras, la corr. de cambios fue ${fmt(CU.eras[0].corr_changes12, 2)} (2000s), ` +
    `${fmt(CU.eras[1].corr_changes12, 2)} (2010s) y ${fmt(era20.corr_changes12, 2)} (2020–2026); ` +
    `la de niveles en 2020s es ${fmt(era20.corr_levels, 2)}: el signo depende de la ventana. ` +
    `Corr. rodante 36m hoy ${fmt(cc.roll36_corr_current, 2)} (mediana ${fmt(cc.roll36_corr_median, 2)}, ` +
    `negativa el ${fmt(cc.roll36_pct_negative, 0)}% del tiempo). Futuros continuos HG=F/GC=F con ` +
    `roll, no spot. Código: macro/copper_gold_ratio.py.`;

  window.FA_WAVE13 = { laborBucket, sloosBucket, blendRow, copperBucket };
})();
