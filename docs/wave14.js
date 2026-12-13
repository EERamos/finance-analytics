"use strict";
/* Finance Analytics ola 14 — balance de hogares (LIV), ciclo
   manufacturero sin ISM (LV), carry del peso (LVI) y VVIX/SKEW
   (LVII). Datos reales FRED/yfinance; escenarios = consulta de
   tabla o aritmética etiquetada. Validado en tests/validate_wave14.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const HH = window.HOUSEHOLD_DATA, MF = window.MANUFACTURING_DATA,
        CA = window.MXNCARRY_DATA, TA = window.TAILHEDGE_DATA;
  if (!HH || !MF || !CA || !TA) {
    $("hh-intro").textContent = "No se pudieron cargar los datos de la ola 14. " +
      "Ejecuta macro/household_balance_sheet.py, macro/manufacturing_cycle.py, " +
      "macro/mxn_carry.py y risk/vol_of_vol_skew.py.";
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

  /* tira de edición LIV–LVII */
  $("strip-household").textContent =
    `TDSP ${fmt(HH.current.tdsp.current_pct, 1)}% · tarjetas ${fmt(HH.current.card_delinq.current_pct, 1)}%`;
  $("strip-manufacturing").textContent =
    `IPMAN ${signed(MF.current.ipman_yoy_pct, 1)}% i.a. · TCU ${fmt(MF.current.tcu_pct, 0)}%`;
  $("strip-carry").textContent =
    `diferencial ${fmt(CA.current.diff_pp, 1)} pp (pct ${fmt(CA.current.diff_percentile, 0)})`;
  $("strip-tail").textContent =
    `VVIX ${fmt(TA.current.vvix.current, 0)} · SKEW ${fmt(TA.current.skew.current, 0)}`;

  /* ================= LIV. Balance de los hogares ================= */
  const hc = HH.current;
  $("hh-intro").innerHTML =
    `El hogar medio no está ahogado: el servicio total de deuda (TDSP) es ` +
    `<strong>${fmt(hc.tdsp.current_pct, 1)}% del ingreso disponible</strong> al ` +
    `${hc.tdsp.asof.slice(0, 7)} (percentil ${fmt(hc.tdsp.percentile, 0)} desde 2005; ` +
    `máximo ${fmt(hc.tdsp.max_pct, 1)}% en ${hc.tdsp.max_date.slice(0, 7)}), el hipotecario ` +
    `${fmt(hc.mdsp.current_pct, 1)}% y la deuda de hogares ${fmt(hc.debt_gdp.current_pct, 0)}% ` +
    `del PIB contra ${fmt(hc.debt_gdp.max_pct, 0)}% en el pico. El saldo hipotecario equivale a ` +
    `${fmt(hc.mort_income.current_pct, 0)}% de un año de ingreso disponible, la mitad que el ` +
    `${fmt(hc.mort_income.max_pct, 0)}% de 2007. La morosidad tampoco grita: hipotecaria ` +
    `${fmt(hc.mort_delinq.current_pct, 2)}% y de tarjetas ${fmt(hc.card_delinq.current_pct, 2)}% ` +
    `al ${hc.card_delinq.asof.slice(0, 7)} (percentiles ${fmt(hc.mort_delinq.percentile, 0)} y ` +
    `${fmt(hc.card_delinq.percentile, 0)}). Pero ojo con el timing: en las recesiones desde 1991 ` +
    `la morosidad hipotecaria tocó techo <em>después</em> del inicio en ` +
    `${fmt(hc.mort_peak_after_start, 0)} de ${fmt(hc.recessions_since_1991, 0)} casos — confirma ` +
    `el daño, no lo anticipa con reloj.`;
  numbers("hh-numbers", [
    ["TDSP", fmt(hc.tdsp.current_pct, 1) + "% ingreso", ""],
    ["Morosidad tarjetas", fmt(hc.card_delinq.current_pct, 2) + "%", ""],
    ["Hipoteca / ingreso", fmt(hc.mort_income.current_pct, 0) + "%", ""],
    ["Deuda / PIB", fmt(hc.debt_gdp.current_pct, 0) + "%", ""],
  ]);
  function householdBucket(cardPct) {
    return nearest(HH.scenario_grid, "card_delinq_pct", cardPct);
  }
  function renderHhScenario() {
    const b = householdBucket(Number($("hh-scenario").value));
    $("hh-scenario-out").textContent = fmt(b.card_delinq_pct, 1) + "%";
    $("hh-readout").textContent =
      `Morosidad de tarjetas de ${fmt(b.card_delinq_pct, 1)}% = bucket «${b.bucket}» ` +
      `(${fmt(b.quarters, 0)} trimestres): hubo recesión NBER en los 8 trimestres siguientes el ` +
      `${fmt(b.pct_recession_next8q, 0)}% de las veces (solapado) y la morosidad mediana 4 ` +
      `trimestres después fue ${fmt(b.card_fwd4q_median_pct, 2)}%. El bucket más alto no es el ` +
      `más peligroso en esta tabla: son pocos trimestres de la GFC, con la recesión ya encima. ` +
      `Consulta histórica, no predicción.`;
    return b.pct_recession_next8q;
  }
  $("hh-scenario").addEventListener("input", renderHhScenario);
  $("hh-controls").addEventListener("submit", e => e.preventDefault());
  renderHhScenario();
  $("hh-note").textContent = `2005 → ${hc.tdsp.asof.slice(0, 7)} · FRED trimestral, % del ingreso disponible`;
  const hhChart = makeChart($("hh-chart"), $("hh-tip"), $("hh-chart-readout"), () => {
    const series = [];
    if ($("hh-show-tdsp").checked) series.push({ label: "TDSP total", color: "#14532d",
      width: 2.2, data: HH.series.tdsp, fmt: v => fmt(v, 1) + "%" });
    if ($("hh-show-mdsp").checked) series.push({ label: "MDSP hipotecario", color: "#8c2f1b",
      width: 1.6, data: HH.series.mdsp, fmt: v => fmt(v, 1) + "%" });
    return { dates: HH.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["hh-show-tdsp", "hh-show-mdsp"].forEach(id =>
    $(id).addEventListener("change", () => hhChart.draw()));
  hhChart.draw();
  $("hh-episode-table").querySelector("tbody").innerHTML =
    HH.episodes.map(e =>
      `<tr><td>${e.recession_start.slice(0, 7)}</td>` +
      `<td>${fmt(e.mort_4q_before_pct, 2)}%</td><td>${fmt(e.mort_at_start_pct, 2)}%</td>` +
      `<td>${fmt(e.mort_peak_8q_pct, 2)}% (+${fmt(e.mort_peak_lag_q, 0)}T)</td>` +
      `<td>${fmt(e.card_at_start_pct, 2)}%</td>` +
      `<td>${fmt(e.card_peak_8q_pct, 2)}% (+${fmt(e.card_peak_lag_q, 0)}T)</td></tr>`).join("");
  $("hh-facts").textContent =
    `Correlación del cambio a 4 trimestres de la morosidad de tarjetas con recesión ` +
    `contemporánea ${fmt(hc.corr_card_chg4_recession_same, 2)} y con recesión en los 8 ` +
    `trimestres siguientes ${fmt(hc.corr_card_chg4_recession_next8q, 2)}: asocia, pero el pico ` +
    `llega tarde (en la GFC la hipotecaria pasó de ${fmt(HH.episodes[1].mort_at_start_pct, 1)}% ` +
    `al inicio a ${fmt(HH.episodes[1].mort_peak_8q_pct, 1)}% ocho trimestres después). TDSP y ` +
    `deuda/PIB solo existen desde 2005 en esta descarga: pocos ciclos. Morosidad = saldos en ` +
    `bancos comerciales. Código: macro/household_balance_sheet.py.`;

  /* ================= LV. Ciclo manufacturero ================= */
  const mc = MF.current;
  const leadBest = MF.lead_lag.reduce((a, b) => b.corr > a.corr ? b : a);
  $("mf-intro").innerHTML =
    `El ISM manufacturero (NAPM) ya no está en FRED — serie retirada, verificado — así que ` +
    `esto usa proxies sin disfraz: producción manufacturera (IPMAN) ` +
    `<strong>${signed(mc.ipman_yoy_pct, 1)}% interanual</strong> al ${mc.ipman_asof.slice(0, 7)} ` +
    `(percentil ${fmt(mc.ipman_yoy_percentile, 0)}), utilización de capacidad ` +
    `${fmt(mc.tcu_pct, 1)}% (percentil ${fmt(mc.tcu_percentile, 0)}; mediana histórica ` +
    `${fmt(mc.tcu_median_pct, 0)}%) y pedidos de duraderos ${signed(mc.dgorder_yoy_pct, 1)}% ` +
    `interanual (media 3m, nominal y volátil). Fábrica tibia, no en contracción. Y el forward ` +
    `desmiente el relato simple: la correlación IPMAN–SPY es ${fmt(mc.corr_ip_yoy_spy_same12, 2)} ` +
    `contemporánea a 12 meses pero ${fmt(mc.corr_ip_yoy_spy_fwd12, 2)} hacia adelante — el ` +
    `mercado se mueve <em>antes</em> que la fábrica (corr. máxima con rezago de ` +
    `${fmt(leadBest.lag_months, 0)} meses, es decir, SPY adelantando).`;
  numbers("mf-numbers", [
    ["IPMAN i.a.", signed(mc.ipman_yoy_pct, 1) + "%", cls(mc.ipman_yoy_pct)],
    ["Capacidad TCU", fmt(mc.tcu_pct, 1) + "%", ""],
    ["Pedidos duraderos i.a.", signed(mc.dgorder_yoy_pct, 1) + "%", cls(mc.dgorder_yoy_pct)],
    ["Corr. forward 12m", fmt(mc.corr_ip_yoy_spy_fwd12, 2), ""],
  ]);
  function manufacturingBucket(ipYoy) {
    return nearest(MF.scenario_grid, "ipman_yoy_pct", ipYoy);
  }
  function renderMfScenario() {
    const b = manufacturingBucket(Number($("mf-scenario").value));
    $("mf-scenario-out").textContent = signed(b.ipman_yoy_pct, 0) + "% i.a.";
    $("mf-readout").textContent =
      `IPMAN de ${signed(b.ipman_yoy_pct, 0)}% interanual = bucket «${b.bucket}» ` +
      `(${fmt(b.months, 0)} meses desde ${mc.common_start.slice(0, 7)}, macro rezagada 1 mes): ` +
      `SPY forward 12 meses mediano ${signed(b.spy_fwd12_median_pct, 1)}%, positivo el ` +
      `${fmt(b.spy_fwd12_pct_positive, 0)}% de las veces (solapado). El bucket de contracción ` +
      `rindió más: cuando la fábrica ya cayó, la bolsa ya lo había descontado. ` +
      `Consulta histórica, no predicción.`;
    return b.spy_fwd12_median_pct;
  }
  $("mf-scenario").addEventListener("input", renderMfScenario);
  $("mf-controls").addEventListener("submit", e => e.preventDefault());
  renderMfScenario();
  $("mf-note").textContent = `1993 → ${mc.ipman_asof.slice(0, 7)} · FRED mensual, interanual %`;
  const mfChart = makeChart($("mf-chart"), $("mf-tip"), $("mf-chart-readout"), () => {
    const series = [];
    if ($("mf-show-ip").checked) series.push({ label: "IPMAN i.a.", color: "#14532d",
      width: 2.2, data: MF.series.ip_yoy, fmt: v => signed(v, 1) + "%" });
    if ($("mf-show-dg").checked) series.push({ label: "Duraderos i.a. (3m)", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: MF.series.dg_yoy, fmt: v => signed(v, 1) + "%" });
    return { dates: MF.series.dates, series, zero: true, yFmt: v => fmt(v, 0) + "%" };
  });
  ["mf-show-ip", "mf-show-dg"].forEach(id =>
    $(id).addEventListener("change", () => mfChart.draw()));
  mfChart.draw();
  $("mf-bucket-table").querySelector("tbody").innerHTML =
    MF.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.spy_fwd6_median_pct)}">${signed(b.spy_fwd6_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd12_median_pct)}">${signed(b.spy_fwd12_median_pct, 1)}%</td>` +
      `<td>${fmt(b.spy_fwd12_pct_positive, 0)}%</td></tr>`).join("");
  $("mf-facts").textContent =
    `Capacidad tampoco separa: SPY forward 12m mediano ` +
    `${signed(MF.tcu_buckets[0].spy_fwd12_median_pct, 1)}% con TCU <75% y ` +
    `${signed(MF.tcu_buckets[2].spy_fwd12_median_pct, 1)}% con TCU >80%. IPMAN cayó en ` +
    `interanual el ${fmt(mc.pct_months_ipman_negative, 0)}% de los meses desde 1972 (mínimo ` +
    `${fmt(mc.ipman_yoy_min_pct, 0)}% en ${mc.ipman_yoy_min_date.slice(0, 7)}). Sin EPS: no hay ` +
    `serie gratuita verificada de beneficios en el repo y no se finge una. ` +
    `Código: macro/manufacturing_cycle.py.`;

  /* ================= LVI. Carry del peso ================= */
  const cc = CA.current;
  $("carry-intro").innerHTML =
    `Cobrar tipos mexicanos fondeado en dólares pagó, pero cada vez menos y con sustos: el ` +
    `diferencial interbancario a 3 meses es <strong>${fmt(cc.diff_pp, 2)} pp</strong> al ` +
    `${cc.diff_asof.slice(0, 7)} (México ${fmt(cc.mx_3m_pct, 2)}%, EE. UU. ` +
    `${fmt(cc.us_3m_pct, 2)}%; percentil ${fmt(cc.diff_percentile, 0)} desde 1997, mediana ` +
    `${fmt(cc.diff_median_pp, 1)} pp), con USDMXN en ${fmt(cc.usdmxn, 2)}. Desde ` +
    `${cc.start_month.slice(0, 7)} el carry sin apalancar hizo ${fmt(cc.multiple, 2)}× ` +
    `(CAGR ${fmt(cc.cagr_pct, 1)}%, vol ${fmt(cc.vol_pct, 0)}%, drawdown ` +
    `${fmt(cc.max_dd_pct, 0)}%): el diferencial sumó +${fmt(cc.carry_sum_pct, 0)} puntos log y ` +
    `la depreciación del peso restó ${fmt(cc.fx_sum_pct, 0)}. Positivo el ` +
    `${fmt(cc.pct_months_positive, 0)}% de los meses, asimetría ${fmt(cc.skew_monthly, 2)} y ` +
    `peor mes ${fmt(cc.worst_month_pct, 1)}% en ${cc.worst_month_date.slice(0, 7)}: escalera ` +
    `hacia arriba, ascensor hacia abajo.`;
  numbers("carry-numbers", [
    ["Diferencial 3m", fmt(cc.diff_pp, 2) + " pp", ""],
    ["USDMXN", fmt(cc.usdmxn, 2), ""],
    ["CAGR carry", signed(cc.cagr_pct, 1) + "%", cls(cc.cagr_pct)],
    ["Peor mes", fmt(cc.worst_month_pct, 1) + "%", "neg"],
  ]);
  function carryRow(diffPp) {
    return nearest(CA.scenario_grid, "diff_pp", diffPp);
  }
  function renderCarryScenario() {
    const r = carryRow(Number($("carry-scenario").value));
    $("carry-scenario-out").textContent = fmt(r.diff_pp, 0) + " pp";
    $("carry-readout").textContent =
      `Con diferencial de ${fmt(r.diff_pp, 0)} pp, el retorno aprox. a 12 meses (diferencial ` +
      `menos depreciación, sin costes) sería ${signed(r.ret_dep_m10_pct, 0)}% si el peso se ` +
      `aprecia 10%, ${signed(r.ret_dep_0_pct, 0)}% si no se mueve, ` +
      `${signed(r.ret_dep_10_pct, 0)}% si se deprecia 10% y ${signed(r.ret_dep_20_pct, 0)}% ` +
      `si se deprecia 20%. El colchón anual es el diferencial: un mes como ` +
      `${cc.worst_month_date.slice(0, 7)} se come años de carry. Aritmética, no predicción.`;
    return r.ret_dep_0_pct;
  }
  $("carry-scenario").addEventListener("input", renderCarryScenario);
  $("carry-controls").addEventListener("submit", e => e.preventDefault());
  renderCarryScenario();
  $("carry-note").textContent = `${cc.start_month.slice(0, 7)} → ${cc.usdmxn_asof.slice(0, 7)} · mensual, 100 = inicio`;
  const carryChart = makeChart($("carry-chart"), $("carry-tip"), $("carry-chart-readout"), () => {
    const series = [];
    if ($("carry-show-equity").checked) series.push({ label: "Carry acumulado", color: "#14532d",
      width: 2.2, data: CA.series.carry_equity, fmt: v => fmt(v, 0) });
    if ($("carry-show-fx").checked) series.push({ label: "USDMXN indexado", color: "#8c2f1b",
      width: 1.6, dash: [5, 4], data: CA.series.fx_index, fmt: v => fmt(v, 0) });
    return { dates: CA.series.dates, series, log: true, yFmt: v => fmt(v, 0) };
  });
  ["carry-show-equity", "carry-show-fx"].forEach(id =>
    $(id).addEventListener("change", () => carryChart.draw()));
  carryChart.draw();
  $("carry-era-table").querySelector("tbody").innerHTML =
    CA.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td>${fmt(e.diff_median_pp, 1)} pp</td>` +
      `<td class="${cls(e.total_cagr_pct)}">${signed(e.total_cagr_pct, 1)}%</td>` +
      `<td class="neg">${fmt(e.worst_month_pct, 1)}%</td>` +
      `<td>${fmt(e.pct_months_positive, 0)}%</td></tr>`).join("");
  $("carry-facts").textContent =
    `Enlace con SPY en MXN (sección XVIII): corr(carry mensual, SPY) ` +
    `${fmt(cc.corr_carry_spy, 2)} — el carry cae cuando cae la bolsa (carry mediano ` +
    `${fmt(cc.carry_median_spy_down_pct, 2)}% en meses negativos de SPY y ` +
    `${fmt(cc.carry_median_spy_worst_decile_pct, 2)}% en su peor decil): no diversifica el ` +
    `riesgo que duele. En ${fmt(cc.months_fx_loss_gt_carry, 0)} de ${fmt(cc.months, 0)} meses la ` +
    `pérdida cambiaria superó al carry del mes. Interbancario OCDE, no TIIE/Cetes tradable; ` +
    `sin costes ni impuestos. Código: macro/mxn_carry.py.`;

  /* ================= LVII. VVIX y SKEW ================= */
  const tc = TA.current;
  $("tail-intro").innerHTML =
    `La protección contra la cola está cara, que no es lo mismo que necesaria: VVIX en ` +
    `<strong>${fmt(tc.vvix.current, 0)}</strong> (percentil ${fmt(tc.vvix.percentile, 0)} desde ` +
    `2007) y SKEW en <strong>${fmt(tc.skew.current, 0)}</strong> (percentil ` +
    `${fmt(tc.skew.percentile, 0)} desde 1990), con VIX en ${fmt(tc.vix.current, 1)} al ` +
    `${tc.vvix.asof}. Es decir, las puts fuera de dinero y las opciones sobre el VIX cotizan ` +
    `caras frente a su historia. ¿Anticipan caídas? En mensual, casi nada: corr(VVIX, SPY ` +
    `forward 6m) ${fmt(tc.corr_vvix_fwd6, 2)} y corr(SKEW, forward) ` +
    `${fmt(tc.corr_skew_fwd6, 2)}; los buckets apenas separan el retorno siguiente. Donde sí ` +
    `se nota el extremo es en la profundidad del susto cuando llega, no en su probabilidad.`;
  numbers("tail-numbers", [
    ["VVIX", fmt(tc.vvix.current, 0), ""],
    ["SKEW", fmt(tc.skew.current, 0), ""],
    ["VIX", fmt(tc.vix.current, 1), ""],
    ["VVIX / VIX", fmt(tc.vvix_vix_ratio, 2) + "×", ""],
  ]);
  function tailBucket(vvix) {
    return nearest(TA.scenario_grid, "vvix", vvix);
  }
  function renderTailScenario() {
    const b = tailBucket(Number($("tail-scenario").value));
    $("tail-scenario-out").textContent = fmt(b.vvix, 0);
    $("tail-readout").textContent =
      `VVIX de ${fmt(b.vvix, 0)} = bucket «${b.bucket}» (${fmt(b.months, 0)} meses desde 2007): ` +
      `SPY forward 6 meses mediano ${signed(b.spy_fwd6m_median_pct, 1)}% y peor caída mediana ` +
      `dentro de esos 6 meses ${fmt(b.worst_dd_6m_median_pct, 1)}% (solapado). Nivel alto no ` +
      `fue sinónimo de caída siguiente; fue sinónimo de seguro caro. ` +
      `Consulta histórica, no predicción.`;
    return b.spy_fwd6m_median_pct;
  }
  $("tail-scenario").addEventListener("input", renderTailScenario);
  $("tail-controls").addEventListener("submit", e => e.preventDefault());
  renderTailScenario();
  $("tail-note").textContent = `2007 → ${tc.vvix.asof.slice(0, 7)} · mensual fin de mes, puntos de índice`;
  const tailChart = makeChart($("tail-chart"), $("tail-tip"), $("tail-chart-readout"), () => {
    const series = [];
    if ($("tail-show-vvix").checked) series.push({ label: "VVIX", color: "#8c2f1b",
      width: 2.2, data: TA.series.vvix, fmt: v => fmt(v, 0) });
    if ($("tail-show-skew").checked) series.push({ label: "SKEW", color: "#14532d",
      width: 1.6, data: TA.series.skew, fmt: v => fmt(v, 0) });
    return { dates: TA.series.dates, series, yFmt: v => fmt(v, 0) };
  });
  ["tail-show-vvix", "tail-show-skew"].forEach(id =>
    $(id).addEventListener("change", () => tailChart.draw()));
  tailChart.draw();
  const bucketRows = rows => rows.map(b =>
    `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
    `<td class="${cls(b.spy_fwd6m_median_pct)}">${signed(b.spy_fwd6m_median_pct, 1)}%</td>` +
    `<td>${fmt(b.spy_fwd6m_pct_negative, 0)}%</td>` +
    `<td class="neg">${fmt(b.worst_dd_6m_median_pct, 1)}%</td></tr>`).join("");
  $("tail-vvix-table").querySelector("tbody").innerHTML = bucketRows(TA.vvix_buckets);
  $("tail-skew-table").querySelector("tbody").innerHTML = bucketRows(TA.skew_buckets);
  $("tail-facts").textContent =
    `Máximos: VVIX ${fmt(tc.vvix.max, 0)} el ${tc.vvix.max_date} y SKEW ${fmt(tc.skew.max, 0)} ` +
    `el ${tc.skew.max_date}; medianas ${fmt(tc.vvix.median, 0)} y ${fmt(tc.skew.median, 0)}. ` +
    `Corr. diaria VVIX–VIX ${fmt(tc.corr_vvix_vix_daily, 2)}: la vol de la vol no es solo el ` +
    `nivel del VIX. Índices CBOE vía Yahoo, no precios ejecutables de puts: el coste real de ` +
    `cubrirse depende de strike, vencimiento y spread. Código: risk/vol_of_vol_skew.py.`;

  window.FA_WAVE14 = { householdBucket, manufacturingBucket, carryRow, tailBucket };
})();
