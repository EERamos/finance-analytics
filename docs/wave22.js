"use strict";
/* Finance Analytics ola 22 — rotación laboral JOLTS (XCIV),
   amplitud de la inflación por componentes (XCV), infraestructura
   PAVE/IGF ante tipos (XCVI) y momentum MTUM contra calidad QUAL
   (XCVII). Datos reales FRED/yfinance; escenarios = consulta de
   tabla, aritmética beta o mezcla histórica etiquetada.
   Validado en tests/validate_wave22.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const JT = window.JOLTS_DATA, IB = window.BREADTH_DATA,
        IP = window.INFRA_DATA, MQ = window.MOMQUAL_DATA;
  if (!JT || !IB || !IP || !MQ) {
    $("jt-intro").textContent = "No se pudieron cargar los datos de la ola 22. " +
      "Ejecuta macro/labor_turnover_jolts.py, macro/inflation_breadth.py, " +
      "strategies/infrastructure_rates.py y strategies/momentum_quality_live.py.";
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

  /* tira de edición XCIV–XCVII */
  $("strip-jolts").textContent =
    `contrata ${fmt(JT.current.hires_rate_pct, 1)}% · despide ${fmt(JT.current.layoff_rate_pct, 1)}%`;
  $("strip-breadth").textContent =
    `${fmt(IB.current.components_above_3, 0)}/8 componentes >3% · IPC ${fmt(IB.current.headline_pct, 1)}%`;
  $("strip-infra").textContent =
    `beta PAVE a Δ10a ${signed(IP.current.beta_pave_10, 1)}%/pp`;
  $("strip-momqual").textContent =
    `MTUM ${fmt(MQ.current.mtum.cagr_pct, 1)}% vs QUAL ${fmt(MQ.current.qual.cagr_pct, 1)}% CAGR`;

  /* ================= XCIV. Rotación laboral JOLTS ================= */
  const jt = JT.current;
  $("jt-intro").innerHTML =
    `Mercado laboral congelado, no roto: al ${jt.asof.slice(0, 7)} se contrataron ` +
    `<strong>${fmt(jt.hires_k, 0)} mil personas (${fmt(jt.hires_rate_pct, 1)}%, percentil ` +
    `${fmt(jt.hires_rate_percentile, 0)} desde 2000)</strong> y se despidió a ` +
    `${fmt(jt.layoffs_k, 0)} mil (${fmt(jt.layoff_rate_pct, 1)}%, percentil ` +
    `${fmt(jt.layoff_rate_percentile, 0)}): ${fmt(jt.hires_per_layoff, 1)} contrataciones ` +
    `por despido y rotación bruta ${fmt(jt.churn_pct, 1)}%. Vacantes ` +
    `${fmt(jt.openings_k, 0)} mil (${fmt(jt.openings_per_hire, 1)} por contratación), ` +
    `renuncias ${fmt(jt.quits_rate_pct, 1)}% y paro ${fmt(jt.unrate_pct, 1)}% ese mes ` +
    `(${fmt(jt.unrate_latest_pct, 1)}% al ${jt.unrate_asof.slice(0, 7)}). La contratación ` +
    `fría no ha anunciado paro: corr. con el cambio del paro a 6 meses ` +
    `${fmt(jt.corr_hires_dunrate6, 2)}; el bucket caliente concentra más recesión ` +
    `posterior que el frío.`;
  numbers("jt-numbers", [
    ["Tasa contratación", fmt(jt.hires_rate_pct, 1) + "%", ""],
    ["Tasa despido", fmt(jt.layoff_rate_pct, 1) + "%", ""],
    ["Contrataciones/despido", fmt(jt.hires_per_layoff, 1) + "×", ""],
    ["Desempleo", fmt(jt.unrate_latest_pct, 1) + "%", ""],
  ]);
  function joltsRow(rate) {
    return nearest(JT.scenario_grid, "hires_rate_pct", rate);
  }
  function renderJtScenario() {
    const r = joltsRow(Number($("jt-scenario").value));
    $("jt-scenario-out").textContent = fmt(r.hires_rate_pct, 1) + "%";
    $("jt-readout").textContent =
      `Contratación al ${fmt(r.hires_rate_pct, 1)}% = régimen «${r.bucket}» ` +
      `(${fmt(r.months, 0)} meses desde 2000, rezago 2 meses por publicación): el paro ` +
      `cambió mediano ${signed(r.unrate_chg6_median_pp, 1)} pp a 6 meses, el empleo creció ` +
      `${signed(r.payems_fwd6_median_pct, 1)}% anualizado y hubo recesión en los 12 meses ` +
      `siguientes el ${fmt(r.recession_share_pct, 0)}% de las veces (solapado, 3 recesiones). ` +
      `Congelación no es despido: consulta histórica, no previsión.`;
    return r.unrate_chg6_median_pp;
  }
  $("jt-scenario").addEventListener("input", renderJtScenario);
  $("jt-controls").addEventListener("submit", e => e.preventDefault());
  renderJtScenario();
  $("jt-note").textContent = `2000 → ${jt.asof.slice(0, 7)} · mensual, %`;
  const jtChart = makeChart($("jt-chart"), $("jt-tip"), $("jt-chart-readout"), () => {
    const series = [];
    if ($("jt-show-hrate").checked) series.push({ label: "Tasa contratación", color: "#14532d",
      width: 2.2, data: JT.series.hrate, fmt: v => fmt(v, 1) + "%" });
    if ($("jt-show-lrate").checked) series.push({ label: "Tasa despido", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: JT.series.lrate, fmt: v => fmt(v, 1) + "%" });
    if ($("jt-show-unrate").checked) series.push({ label: "Desempleo", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: JT.series.unrate, fmt: v => fmt(v, 1) + "%" });
    return { dates: JT.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["jt-show-hrate", "jt-show-lrate", "jt-show-unrate"].forEach(id =>
    $(id).addEventListener("change", () => jtChart.draw()));
  jtChart.draw();
  $("jt-bucket-table").querySelector("tbody").innerHTML =
    JT.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.unrate_chg6_median_pp)}">${signed(b.unrate_chg6_median_pp, 1)} pp</td>` +
      `<td class="${cls(b.payems_fwd6_median_pct)}">${signed(b.payems_fwd6_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("jt-era-table").querySelector("tbody").innerHTML =
    JT.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td>${fmt(e.hires_rate_median_pct, 1)}%</td>` +
      `<td>${fmt(e.layoff_rate_median_pct, 1)}%</td>` +
      `<td>${fmt(e.hires_per_layoff_median, 1)}×</td></tr>`).join("");
  $("jt-facts").textContent =
    `Picos COVID: despidos ${fmt(jt.layoffs_peak_k, 0)} mil en ` +
    `${jt.layoffs_peak_date.slice(0, 7)} y contrataciones ${fmt(jt.hires_peak_k, 0)} mil en ` +
    `${jt.hires_peak_date.slice(0, 7)} dominan cualquier media. Corr. contratación-paro ` +
    `${fmt(jt.corr_hires_unrate, 2)} contemporánea contra despido-paro ` +
    `${fmt(jt.corr_layoff_unrate, 2)}: el despido, no la contratación fría, es el termómetro ` +
    `del paro. Despidos son parte de las separaciones, no el total. ` +
    `Código: macro/labor_turnover_jolts.py.`;

  /* ================= XCV. Amplitud de la inflación ================= */
  const ib = IB.current;
  $("ib-intro").innerHTML =
    `La inflación vuelve a ser ancha: <strong>${fmt(ib.components_above_3, 0)} de 8 ` +
    `componentes del IPC suben más del 3% interanual al ${ib.asof.slice(0, 7)} ` +
    `(${fmt(ib.breadth3_pct, 0)}%, percentil ${fmt(ib.breadth3_percentile, 0)} desde 1994; ` +
    `${fmt(ib.breadth2_pct, 0)}% sobre el 2%)</strong>, con mediana de componentes ` +
    `${fmt(ib.median_component_pct, 1)}% e IPC general ${fmt(ib.headline_pct, 1)}% contra ` +
    `subyacente ${fmt(ib.core_pct, 1)}%. Las medidas de centro discrepan: IPC mediano ` +
    `${fmt(ib.median_cpi_pct, 1)}%, sticky ${fmt(ib.sticky_pct, 1)}%, PCE subyacente ` +
    `${fmt(ib.pce_core_pct, 1)}% y trimmed mean PCE ${fmt(ib.trimmed_pct, 1)}% ` +
    `(${ib.trimmed_asof.slice(0, 7)}). Amplitud alta coincidió con IPC alto ` +
    `(corr. ${fmt(ib.corr_breadth_headline, 2)}) pero precedió bajadas ` +
    `(corr. con el cambio a 12 meses ${fmt(ib.corr_breadth_cpi_chg12, 2)}): reversión tras ` +
    `shock, no ley. Proxy sin ponderar de componentes solapados, declarado.`;
  numbers("ib-numbers", [
    ["Amplitud >3%", fmt(ib.breadth3_pct, 0) + "%", ""],
    ["Mediana componentes", fmt(ib.median_component_pct, 1) + "%", cls(ib.median_component_pct)],
    ["IPC general", fmt(ib.headline_pct, 1) + "%", cls(ib.headline_pct)],
    ["Trimmed PCE", fmt(ib.trimmed_pct, 1) + "%", cls(ib.trimmed_pct)],
  ]);
  function breadthRow(breadth) {
    return nearest(IB.scenario_grid, "breadth_pct", breadth);
  }
  function renderIbScenario() {
    const r = breadthRow(Number($("ib-scenario").value));
    $("ib-scenario-out").textContent = fmt(r.breadth_pct, 0) + "%";
    $("ib-readout").textContent =
      `Amplitud del ${fmt(r.breadth_pct, 0)}% = bucket «${r.bucket}» (${fmt(r.months, 0)} ` +
      `meses desde 1994, rezago 1 mes): el IPC general 12 meses después fue mediano ` +
      `${fmt(r.cpi_fwd12_median_pct, 1)}% interanual, un cambio de ` +
      `${signed(r.cpi_chg12_median_pp, 1)} pp (solapado). La amplitud extrema marca el shock ` +
      `ya ocurrido: consulta histórica, no previsión de desinflación.`;
    return r.cpi_fwd12_median_pct;
  }
  $("ib-scenario").addEventListener("input", renderIbScenario);
  $("ib-controls").addEventListener("submit", e => e.preventDefault());
  renderIbScenario();
  $("ib-note").textContent = `1994 → ${ib.asof.slice(0, 7)} · mensual, % (mediana/IPC en la misma escala)`;
  const ibChart = makeChart($("ib-chart"), $("ib-tip"), $("ib-chart-readout"), () => {
    const series = [];
    if ($("ib-show-breadth").checked) series.push({ label: "Amplitud >3%", color: "#14532d",
      width: 2.2, data: IB.series.breadth, fmt: v => fmt(v, 0) + "%" });
    if ($("ib-show-median").checked) series.push({ label: "Mediana componentes i.a.", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: IB.series.median, fmt: v => fmt(v, 1) + "%" });
    if ($("ib-show-headline").checked) series.push({ label: "IPC general i.a.", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: IB.series.headline, fmt: v => fmt(v, 1) + "%" });
    return { dates: IB.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["ib-show-breadth", "ib-show-median", "ib-show-headline"].forEach(id =>
    $(id).addEventListener("change", () => ibChart.draw()));
  ibChart.draw();
  $("ib-bucket-table").querySelector("tbody").innerHTML =
    IB.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.cpi_fwd12_median_pct)}">${fmt(b.cpi_fwd12_median_pct, 1)}%</td>` +
      `<td class="${cls(b.cpi_chg12_median_pp)}">${signed(b.cpi_chg12_median_pp, 1)} pp</td>` +
      `<td>${fmt(b.trim_fwd12_median_pct, 1)}%</td></tr>`).join("");
  $("ib-component-table").querySelector("tbody").innerHTML =
    IB.components.map(c =>
      `<tr><td>${c.component}</td>` +
      `<td class="${cls(c.yoy_pct)}">${signed(c.yoy_pct, 1)}%</td>` +
      `<td>${fmt(c.percentile, 0)}</td><td>${c.above_3 ? "sí" : "no"}</td></tr>`).join("");
  $("ib-facts").textContent =
    `Energía lidera (${signed(IB.components[0].yoy_pct, 0)}% interanual) y medicina es el ` +
    `freno (${signed(IB.components[IB.components.length - 1].yoy_pct, 1)}%, percentil ` +
    `${fmt(IB.components[IB.components.length - 1].percentile, 0)}); dispersión entre ` +
    `componentes (IQR) ${fmt(ib.iqr_pp, 1)} pp. Los ocho componentes se solapan —energía vive ` +
    `dentro de transporte y vivienda— y no llevan pesos de gasto: amplitud proxy, no ` +
    `partición oficial. Código: macro/inflation_breadth.py.`;

  /* ================= XCVI. Infraestructura PAVE/IGF ================= */
  const ip = IP.current;
  $("ip-intro").innerHTML =
    `Infraestructura cotizada desde ${ip.start.slice(0, 4)} (sin GFC en el bloque común): ` +
    `PAVE rindió <strong>${fmt(ip.pave.multiple, 1)}×, CAGR ${fmt(ip.pave.cagr_pct, 1)}%</strong> ` +
    `contra IGF ${fmt(ip.igf.multiple, 1)}×, ${fmt(ip.igf.cagr_pct, 1)}% y SPY ` +
    `${fmt(ip.spy.multiple, 1)}×, ${fmt(ip.spy.cagr_pct, 1)}% (ratio PAVE/SPY en ` +
    `${fmt(ip.ratio_end, 2)} tras pico ${fmt(ip.ratio_max, 2)} en ` +
    `${ip.ratio_max_date.slice(0, 7)}). Beta al cambio mensual del 10 años: PAVE ` +
    `<strong>${signed(ip.beta_pave_10, 1)}% por pp</strong> (rodante ` +
    `${signed(ip.beta_roll36, 1)}), IGF ${signed(ip.beta_igf_10, 1)}, SPY ` +
    `${signed(ip.beta_spy_10, 1)}, TLT ${signed(ip.beta_tlt_10, 0)}; corr. PAVE-SPY ` +
    `${fmt(ip.corr_pave_spy, 2)}. Yield de distribución PAVE ` +
    `${fmt(ip.pave_dist_yield_pct, 1)}% e IGF ${fmt(ip.igf_dist_yield_pct, 1)}% contra SPY ` +
    `${fmt(ip.spy_dist_yield_pct, 1)}%, con el 10 años en ${fmt(ip.y10_pct, 2)}% ` +
    `(media mensual): acción cíclica con sesgo a tipos, no la obra.`;
  numbers("ip-numbers", [
    ["PAVE CAGR", fmt(ip.pave.cagr_pct, 1) + "%", cls(ip.pave.cagr_pct)],
    ["SPY CAGR", fmt(ip.spy.cagr_pct, 1) + "%", cls(ip.spy.cagr_pct)],
    ["Beta PAVE a Δ10a", signed(ip.beta_pave_10, 1) + "%/pp", cls(ip.beta_pave_10)],
    ["Yield dist. IGF", fmt(ip.igf_dist_yield_pct, 1) + "%", ""],
  ]);
  function infraRow(change) {
    return nearest(IP.scenario_grid, "d10_pp", change);
  }
  function renderIpScenario() {
    const r = infraRow(Number($("ip-scenario").value));
    $("ip-scenario-out").textContent = signed(r.d10_pp, 2) + " pp";
    $("ip-readout").textContent =
      `Si el rendimiento a 10 años se moviera ${signed(r.d10_pp, 2)} pp en un mes, la beta ` +
      `completa implicaría PAVE ${signed(r.pave_implied_beta_pct, 1)}% e IGF ` +
      `${signed(r.igf_implied_beta_pct, 1)}%; la rodante 36 meses de PAVE ` +
      `(${signed(ip.beta_roll36, 2)}%/pp) ${signed(r.pave_implied_roll_pct, 1)}%: aritmética ` +
      `beta × cambio, sin alfa. No es duración publicada ni previsión de tipos.`;
    return r.pave_implied_beta_pct;
  }
  $("ip-scenario").addEventListener("input", renderIpScenario);
  $("ip-controls").addEventListener("submit", e => e.preventDefault());
  renderIpScenario();
  $("ip-note").textContent = `${ip.start.slice(0, 4)} → ${ip.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const ipChart = makeChart($("ip-chart"), $("ip-tip"), $("ip-chart-readout"), () => {
    const series = [];
    if ($("ip-show-pave").checked) series.push({ label: "PAVE", color: "#14532d",
      width: 2.2, data: IP.series.pave, fmt: v => fmt(v, 2) + "×" });
    if ($("ip-show-igf").checked) series.push({ label: "IGF", color: "#8c2f1b",
      width: 2.0, data: IP.series.igf, fmt: v => fmt(v, 2) + "×" });
    if ($("ip-show-spy").checked) series.push({ label: "SPY", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: IP.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: IP.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["ip-show-pave", "ip-show-igf", "ip-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => ipChart.draw()));
  ipChart.draw();
  $("ip-asset-table").querySelector("tbody").innerHTML =
    IP.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td class="${cls(a.beta_d10)}">${signed(a.beta_d10, 1)}</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td></tr>`).join("");
  $("ip-bucket-table").querySelector("tbody").innerHTML =
    IP.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.pave_median_pct)}">${signed(b.pave_median_pct, 1)}%</td>` +
      `<td class="${cls(b.igf_median_pct)}">${signed(b.igf_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_median_pct)}">${signed(b.spy_median_pct, 1)}%</td>` +
      `<td>${fmt(b.pave_win_spy_pct, 0)}%</td></tr>`).join("");
  $("ip-facts").textContent =
    `Betas por era (PAVE/IGF a Δ10a): ${IP.eras.map(e =>
      `${e.era} ${signed(e.beta_pave_10, 1)}/${signed(e.beta_igf_10, 1)}`).join("; ")}. ` +
    `IGF en bloque largo desde ${ip.igf_long_start.slice(0, 4)}: ` +
    `${fmt(ip.igf_long.multiple, 1)}×, CAGR ${fmt(ip.igf_long.cagr_pct, 1)}% contra SPY ` +
    `${fmt(ip.spy_long.cagr_pct, 1)}%, beta a tipos ${signed(ip.beta_igf_long_10, 1)}%/pp y ` +
    `drawdown mensual ${fmt(ip.igf_long.max_dd_monthly_pct, 0)}%: con GFC, la foto defensiva ` +
    `se rompe. Yield de distribución TTM, no SEC. Código: strategies/infrastructure_rates.py.`;

  /* ================= XCVII. MTUM contra QUAL ================= */
  const mq = MQ.current;
  $("mq-intro").innerHTML =
    `Dos factores en vivo desde ${mq.start.slice(0, 4)} (sin GFC): MTUM rindió ` +
    `<strong>${fmt(mq.mtum.multiple, 1)}×, CAGR ${fmt(mq.mtum.cagr_pct, 1)}%</strong> contra ` +
    `QUAL ${fmt(mq.qual.multiple, 1)}×, ${fmt(mq.qual.cagr_pct, 1)}% y SPY ` +
    `${fmt(mq.spy.multiple, 1)}×, ${fmt(mq.spy.cagr_pct, 1)}%. Pero corr. MTUM-QUAL ` +
    `<strong>${fmt(mq.corr_mtum_qual, 2)}</strong> y betas a SPY ` +
    `${fmt(mq.beta_mtum_spy, 2)}/${fmt(mq.beta_qual_spy, 2)}: misma beta de mercado con ` +
    `distinto nombre. Captura mensual MTUM ${fmt(mq.mtum_capture.up_capture, 2)} en subida y ` +
    `${fmt(mq.mtum_capture.down_capture, 2)} en bajada; QUAL ` +
    `${fmt(mq.qual_capture.up_capture, 2)}/${fmt(mq.qual_capture.down_capture, 2)}. ` +
    `Exceso MTUM a 36 meses ${signed(mq.excess36_pct, 1)}% (gana el ` +
    `${fmt(mq.excess36_win_pct, 0)}% de ventanas); yield de distribución MTUM ` +
    `${fmt(mq.mtum_dist_yield_pct, 1)}% contra QUAL ${fmt(mq.qual_dist_yield_pct, 1)}%.`;
  numbers("mq-numbers", [
    ["MTUM CAGR", fmt(mq.mtum.cagr_pct, 1) + "%", cls(mq.mtum.cagr_pct)],
    ["QUAL CAGR", fmt(mq.qual.cagr_pct, 1) + "%", cls(mq.qual.cagr_pct)],
    ["Corr. MTUM-QUAL", fmt(mq.corr_mtum_qual, 2), ""],
    ["Exceso 36 meses", signed(mq.excess36_pct, 1) + "%", cls(mq.excess36_pct)],
  ]);
  function momQualRow(weight) {
    return nearest(MQ.scenario_grid, "weight_mtum_pct", weight);
  }
  function renderMqScenario() {
    const r = momQualRow(Number($("mq-scenario").value));
    $("mq-scenario-out").textContent = fmt(r.weight_mtum_pct, 0) + "%";
    $("mq-readout").textContent =
      `Mezcla ${fmt(r.weight_mtum_pct, 0)}% MTUM / ${fmt(100 - r.weight_mtum_pct, 0)}% QUAL ` +
      `rebalanceada cada mes desde ${mq.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(mq.corr_mtum_qual, 2)} mezclar reparte el nombre, no el riesgo: historia de una ` +
      `década alcista, no prima prometida.`;
    return r.cagr_pct;
  }
  $("mq-scenario").addEventListener("input", renderMqScenario);
  $("mq-controls").addEventListener("submit", e => e.preventDefault());
  renderMqScenario();
  $("mq-note").textContent = `${mq.start.slice(0, 4)} → ${mq.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const mqChart = makeChart($("mq-chart"), $("mq-tip"), $("mq-chart-readout"), () => {
    const series = [];
    if ($("mq-show-mtum").checked) series.push({ label: "MTUM momentum", color: "#14532d",
      width: 2.2, data: MQ.series.mtum, fmt: v => fmt(v, 2) + "×" });
    if ($("mq-show-qual").checked) series.push({ label: "QUAL calidad", color: "#8c2f1b",
      width: 2.0, data: MQ.series.qual, fmt: v => fmt(v, 2) + "×" });
    if ($("mq-show-spy").checked) series.push({ label: "SPY", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: MQ.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: MQ.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["mq-show-mtum", "mq-show-qual", "mq-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => mqChart.draw()));
  mqChart.draw();
  $("mq-asset-table").querySelector("tbody").innerHTML =
    MQ.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td></tr>`).join("");
  $("mq-era-table").querySelector("tbody").innerHTML =
    MQ.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.mtum_pct)}">${signed(e.mtum_pct, 0)}%</td>` +
      `<td class="${cls(e.qual_pct)}">${signed(e.qual_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.corr_mtum_qual, 2)}</td></tr>`).join("");
  $("mq-facts").textContent =
    `MTUM gana el ${fmt(mq.win_months_pct, 0)}% de los meses y el ratio relativo está en ` +
    `${fmt(mq.ratio_end, 2)} tras pico ${fmt(mq.ratio_max, 2)} en ` +
    `${mq.ratio_max_date.slice(0, 7)}; exceso 36m mediano ` +
    `${signed(mq.excess36_median_pct, 1)}%. ETF long-only con reglas cambiantes, no factores ` +
    `académicos long-short; USMV/VLUE en la tabla como contraste. Yield de distribución TTM, ` +
    `no SEC. Código: strategies/momentum_quality_live.py.`;

  window.FA_WAVE22 = { joltsRow, breadthRow, infraRow, momQualRow };
})();
