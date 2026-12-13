"use strict";
/* Finance Analytics ola 45 — PCE sin fines de lucro (NPISH)
   por dentro anual (CLXXXXV, detalle trimestral sí existe
   en FRED: declarado), estructuras alojamiento contra
   salud anual (CLXXXXVI, alojamiento en CLXXXIV y salud
   en CLXXXVIII: par nuevo declarado), India INDA contra
   INDY (CLXXXXVII, nuevos, EEM contraste ya en CXVII) y
   VIG contra VYM (CLXXXXVIII, VIG titular en CVII y SCHD
   contraste declarado, VYM nuevo). Datos reales
   FRED/yfinance; escenarios = consulta de tabla o mezcla
   histórica etiquetada. Validado en tests/validate_wave45.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const NP = window.PCENONPROFIT_DATA, SL = window.STRUCTLODGHEALTH_DATA,
        IN = window.INDIA_DATA, VV = window.VIGVYM_DATA;
  if (!NP || !SL || !IN || !VV) {
    $("npf-intro").textContent = "No se pudieron cargar los datos de la ola 45. " +
      "Ejecuta macro/pce_nonprofit_detail.py, " +
      "macro/structures_lodging_health.py, " +
      "strategies/india_inda_indy.py y " +
      "strategies/dividend_growth_yield_vig_vym.py.";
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
  $("strip-pcenonprofit").textContent =
    `NPISH ${fmt(NP.current.final_pce_pct, 1)}% PCE · anual`;
  $("strip-structlodghealth").textContent =
    `salud ${fmt(SL.current.health_pair_pct, 1)}% aloj.+salud · anual`;
  $("strip-india").textContent =
    `INDA ${fmt(IN.current.inda.cagr_pct, 1)}% vs INDY ${fmt(IN.current.indy.cagr_pct, 1)}% CAGR`;
  $("strip-vigvym").textContent =
    `VIG ${fmt(VV.current.vig.cagr_pct, 1)}% vs VYM ${fmt(VV.current.vym.cagr_pct, 1)}% CAGR`;

  const np = NP.current;
  $("npf-intro").innerHTML =
    `PCE sin fines de lucro por dentro, anual ${np.asof} (el detalle trimestral ` +
    `sí existe en FRED desde 1959: aquí el anual, por la identidad y la cuota ` +
    `larga): el consumo final NPISH es <strong>${fmt(np.final_pce_pct, 1)}% del ` +
    `PCE (percentil ${fmt(np.final_pce_percentile, 0)} desde 1959) y ` +
    `${fmt(np.final_serv_pct, 1)}% de servicios</strong>. La producción bruta ` +
    `es ${fmt(np.gross_pce_pct, 1)}% del PCE; los ingresos por ventas cubren ` +
    `${fmt(np.receipts_gross_pct, 1)}% de esa bruta y el resto, ` +
    `${fmt(np.final_gross_pct, 1)}%, es el consumo final. I.a. final ` +
    `${signed(np.final_yoy_pct, 1)}%, bruta ${signed(np.gross_yoy_pct, 1)}%, ` +
    `ingresos ${signed(np.receipts_yoy_pct, 1)}%. La correlación con SPY del ` +
    `año siguiente es ${fmt(np.corr_forward_spy, 2)}.`;
  numbers("npf-numbers", [
    ["Final/PCE", fmt(np.final_pce_pct, 1) + "%", ""],
    ["Final/servicios", fmt(np.final_serv_pct, 1) + "%", ""],
    ["Ingresos/bruta", fmt(np.receipts_gross_pct, 1) + "%", ""],
    ["Bruta/PCE", fmt(np.gross_pce_pct, 1) + "%", ""],
  ]);
  function pceNonprofitRow(v) { return nearest(NP.scenario_grid, "final_pce_pct", v); }
  function renderNpScenario() {
    const r = pceNonprofitRow(Number($("npf-scenario").value));
    $("npf-scenario-out").textContent = fmt(r.final_pce_pct, 1) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("npf-readout").textContent =
      `NPISH al ${fmt(r.final_pce_pct, 1)}% del PCE = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces.`;
    return r.recession_share_pct;
  }
  $("npf-scenario").addEventListener("input", renderNpScenario);
  $("npf-controls").addEventListener("submit", e => e.preventDefault());
  renderNpScenario();
  $("npf-note").textContent = `1959 → ${np.asof} · anual, % nominal`;
  const npChart = makeChart($("npf-chart"), $("npf-tip"), $("npf-chart-readout"), () => {
    const series = [];
    if ($("npf-show-finalpce").checked) series.push({ label: "Final/PCE", color: "#14532d",
      width: 2.2, data: NP.series.finalpce, fmt: v => fmt(v, 1) + "%" });
    if ($("npf-show-finalserv").checked) series.push({ label: "Final/servicios", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: NP.series.finalserv, fmt: v => fmt(v, 1) + "%" });
    if ($("npf-show-receiptsgross").checked) series.push({ label: "Ingresos/bruta", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: NP.series.receiptsgross, fmt: v => fmt(v, 1) + "%" });
    if ($("npf-show-finalgross").checked) series.push({ label: "Final/bruta", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: NP.series.finalgross, fmt: v => fmt(v, 1) + "%" });
    return { dates: NP.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["npf-show-finalpce", "npf-show-finalserv", "npf-show-receiptsgross",
   "npf-show-finalgross"].forEach(id =>
    $(id).addEventListener("change", () => npChart.draw()));
  npChart.draw();
  $("npf-bucket-table").querySelector("tbody").innerHTML =
    NP.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("npf-era-table").querySelector("tbody").innerHTML =
    NP.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.final_pce_median_pct, 1)}%</td><td>${fmt(e.final_serv_median_pct, 1)}%</td>` +
      `<td>${fmt(e.receipts_gross_median_pct, 1)}%</td><td>${fmt(e.final_gross_median_pct, 1)}%</td>` +
      `<td>${fmt(e.gross_pce_median_pct, 1)}%</td>` +
      `<td>${fmt(e.ratio_median, 2)}×</td></tr>`).join("");
  $("npf-facts").textContent =
    `Producción bruta ${fmt(np.gross_bn, 0)} miles M menos ingresos por ventas ` +
    `${fmt(np.receipts_bn, 0)} = consumo final ${fmt(np.final_bn, 0)} ` +
    `(identidad BEA, residuo máximo ${fmt(np.identity_resid_max_bn, 3)} miles M). ` +
    `El final era ${fmt(np.final_1929_bn, 1)} miles M en 1929; cuota del PCE ` +
    `máxima ${fmt(np.final_pce_max_pct, 1)}% en ${np.final_pce_max_year}, mínima ` +
    `${fmt(np.final_pce_min_pct, 1)}% en ${np.final_pce_min_year}. El trimestral ` +
    `más reciente (${np.q_asof}) marca ${fmt(np.q_final_bn_saar, 0)} miles M SAAR. ` +
    `Código: macro/pce_nonprofit_detail.py.`;

  const sl = SL.current;
  $("slh-intro").innerHTML =
    `Estructuras por dentro, anual ${sl.asof} (detalle trimestral W045/W032 ` +
    `inexistente en FRED: anual declarado; alojamiento ya contra oficina en ` +
    `CLXXXIV y salud contra educación en CLXXXVIII): salud es ` +
    `<strong>${fmt(sl.health_pair_pct, 1)}% de alojamiento+salud (ratio ` +
    `${fmt(sl.ratio_health_lodging, 2)}× sobre alojamiento, percentil ` +
    `${fmt(sl.health_percentile, 0)} desde 1929)</strong> contra alojamiento ` +
    `${fmt(sl.lodging_pair_pct, 1)}%. El par es ${fmt(sl.pair_total_pct, 1)}% ` +
    `de estructuras (salud ${fmt(sl.health_total_pct, 1)}%, alojamiento ` +
    `${fmt(sl.lodging_total_pct, 1)}%). I.a. salud ${signed(sl.health_yoy_pct, 1)}%, ` +
    `alojamiento ${signed(sl.lodging_yoy_pct, 1)}%. La correlación con SPY del ` +
    `año siguiente es ${fmt(sl.corr_forward_spy, 2)}.`;
  numbers("slh-numbers", [
    ["Salud", fmt(sl.health_pair_pct, 1) + "% aloj.+salud", ""],
    ["Alojamiento", fmt(sl.lodging_pair_pct, 1) + "% aloj.+salud", ""],
    ["Par/estructuras", fmt(sl.pair_total_pct, 1) + "%", ""],
    ["Ratio salud/aloj.", fmt(sl.ratio_health_lodging, 2) + "×", ""],
  ]);
  function structLodgHealthRow(v) { return nearest(SL.scenario_grid, "health_share_pct", v); }
  function renderSlScenario() {
    const r = structLodgHealthRow(Number($("slh-scenario").value));
    $("slh-scenario-out").textContent = fmt(r.health_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("slh-readout").textContent =
      `Salud al ${fmt(r.health_share_pct, 0)}% de alojamiento+salud = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces.`;
    return r.recession_share_pct;
  }
  $("slh-scenario").addEventListener("input", renderSlScenario);
  $("slh-controls").addEventListener("submit", e => e.preventDefault());
  renderSlScenario();
  $("slh-note").textContent = `1929 → ${sl.asof} · anual, % de alojamiento+salud nominal`;
  const slChart = makeChart($("slh-chart"), $("slh-tip"), $("slh-chart-readout"), () => {
    const series = [];
    if ($("slh-show-health").checked) series.push({ label: "Salud", color: "#14532d",
      width: 2.2, data: SL.series.health, fmt: v => fmt(v, 1) + "%" });
    if ($("slh-show-lodging").checked) series.push({ label: "Alojamiento", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SL.series.lodging, fmt: v => fmt(v, 1) + "%" });
    if ($("slh-show-healthtotal").checked) series.push({ label: "Salud/estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SL.series.healthtotal, fmt: v => fmt(v, 1) + "%" });
    if ($("slh-show-pairtotal").checked) series.push({ label: "Par/estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SL.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SL.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["slh-show-health", "slh-show-lodging", "slh-show-healthtotal",
   "slh-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => slChart.draw()));
  slChart.draw();
  $("slh-bucket-table").querySelector("tbody").innerHTML =
    SL.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("slh-era-table").querySelector("tbody").innerHTML =
    SL.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.health_pair_median_pct, 1)}%</td><td>${fmt(e.lodging_pair_median_pct, 1)}%</td>` +
      `<td>${fmt(e.health_total_median_pct, 1)}%</td><td>${fmt(e.lodging_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 1)}%</td></tr>`).join("");
  $("slh-facts").textContent =
    `Salud ${fmt(sl.health_bn, 0)} miles M (dentro de comercial y salud ` +
    `${fmt(sl.commhealth_bn, 0)}, el ${fmt(sl.health_commhealth_pct, 1)}%) y ` +
    `alojamiento ${fmt(sl.lodging_bn, 0)} (dentro de otras estructuras ` +
    `${fmt(sl.other_bn, 0)}, el ${fmt(sl.lodging_other_pct, 1)}%), sobre ` +
    `estructuras totales ${fmt(sl.total_bn, 0)}. Salud máximo ` +
    `${fmt(sl.health_max_pct, 1)}% del par en ${sl.health_max_year}, mínimo ` +
    `${fmt(sl.health_min_pct, 1)}% en ${sl.health_min_year}. ` +
    `Código: macro/structures_lodging_health.py.`;

  function etfSection(cfg) {
    const D = cfg.data, c = D.current;
    $(cfg.prefix + "-intro").innerHTML = cfg.intro(c);
    numbers(cfg.prefix + "-numbers", cfg.numbers(c));
    const rowFn = w => nearest(D.scenario_grid, cfg.weightKey, w);
    function renderScenario() {
      const r = rowFn(Number($(cfg.prefix + "-scenario").value));
      $(cfg.prefix + "-scenario-out").textContent = fmt(r[cfg.weightKey], 0) + "%";
      $(cfg.prefix + "-readout").textContent =
        `Mezcla ${fmt(r[cfg.weightKey], 0)}% ${cfg.a} / ` +
        `${fmt(100 - r[cfg.weightKey], 0)}% ${cfg.b} rebalanceada cada mes ` +
        `desde ${c.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
        `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
        `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. ` +
        cfg.mixNote(c);
      return r.cagr_pct;
    }
    $(cfg.prefix + "-scenario").addEventListener("input", renderScenario);
    $(cfg.prefix + "-controls").addEventListener("submit", e => e.preventDefault());
    renderScenario();
    $(cfg.prefix + "-note").textContent =
      `${c.start.slice(0, 4)} → ${c.asof.slice(0, 7)} · mensual, índice 1, escala log`;
    const chart = makeChart($(cfg.prefix + "-chart"), $(cfg.prefix + "-tip"),
      $(cfg.prefix + "-chart-readout"), () => {
        const series = [];
        if ($(cfg.prefix + "-show-" + cfg.aKey).checked) series.push({
          label: cfg.aLabel, color: "#14532d", width: 2.2,
          data: D.series[cfg.aKey], fmt: v => fmt(v, 2) + "×" });
        if ($(cfg.prefix + "-show-" + cfg.bKey).checked) series.push({
          label: cfg.bLabel, color: "#8c2f1b", width: 2.0, dash: [5, 4],
          data: D.series[cfg.bKey], fmt: v => fmt(v, 2) + "×" });
        if ($(cfg.prefix + "-show-spy").checked) series.push({
          label: "SPY contraste", color: "#b07d2b", width: 1.6, dash: [2, 3],
          data: D.series.spy, fmt: v => fmt(v, 2) + "×" });
        return { dates: D.series.dates, series, log: true,
                 yFmt: v => fmt(v, 1) + "×" };
      });
    [cfg.prefix + "-show-" + cfg.aKey, cfg.prefix + "-show-" + cfg.bKey,
     cfg.prefix + "-show-spy"].forEach(id =>
      $(id).addEventListener("change", () => chart.draw()));
    chart.draw();
    $(cfg.prefix + "-asset-table").querySelector("tbody").innerHTML =
      D.assets.map(a =>
        `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
        `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
        `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
        `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
        `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
        `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
    $(cfg.prefix + "-era-table").querySelector("tbody").innerHTML =
      D.eras.map(e =>
        `<tr><td>${e.era}</td><td class="${cls(e[cfg.aKey + "_pct"])}">${signed(e[cfg.aKey + "_pct"], 0)}%</td>` +
        `<td class="${cls(e[cfg.bKey + "_pct"])}">${signed(e[cfg.bKey + "_pct"], 0)}%</td>` +
        `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
        `<td>${fmt(e["beta_" + cfg.aKey + "_spy"], 2)}</td>` +
        `<td>${fmt(e["beta_" + cfg.bKey + "_spy"], 2)}</td></tr>`).join("");
    $(cfg.prefix + "-facts").textContent = cfg.facts(c);
    return rowFn;
  }

  const indiaRow = etfSection({
    data: IN, prefix: "ind", a: "INDA", b: "INDY",
    aKey: "inda", bKey: "indy", weightKey: "weight_inda_pct",
    aLabel: "INDA MSCI India", bLabel: "INDY India 50",
    intro: c =>
      `India sin GFC en el común, desde ${c.start.slice(0, 4)} (INDA e INDY ` +
      `nuevos en el repo; SPY/EEM contraste, EEM ya en CXVII: declarado): INDA ` +
      `rindió <strong>${fmt(c.inda.multiple, 2)}×, CAGR ${fmt(c.inda.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.inda.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.inda.max_dd_monthly_pct, 0)}%; INDY ${fmt(c.indy.multiple, 2)}×, ` +
      `${fmt(c.indy.cagr_pct, 1)}% con vol ${fmt(c.indy.vol_pct, 0)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y EEM ${fmt(c.eem.cagr_pct, 1)}%. ` +
      `Corr. INDA-INDY ${fmt(c.corr_inda_indy, 2)}, betas a SPY ` +
      `${fmt(c.beta_inda_spy, 2)}/${fmt(c.beta_indy_spy, 2)}. ` +
      `Comisiones declaradas INDA 0,61% e INDY 0,65%.`,
    numbers: c => [
      ["INDA CAGR", fmt(c.inda.cagr_pct, 1) + "%", cls(c.inda.cagr_pct)],
      ["INDY CAGR", fmt(c.indy.cagr_pct, 1) + "%", cls(c.indy.cagr_pct)],
      ["Corr. INDA-INDY", fmt(c.corr_inda_indy, 2), ""],
      ["DD mensual INDA", fmt(c.inda.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_inda_indy, 2)} mezclar reparte el envoltorio ` +
      `indio: común desde 2012, sin GFC.`,
    facts: c =>
      `INDY en su propio bloque desde ${c.indy_own_start.slice(0, 7)}: ` +
      `${fmt(c.indy_own.multiple, 2)}×, CAGR ${fmt(c.indy_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.indy_own.max_dd_monthly_pct, 0)}% (no comparable); SPY propio desde ` +
      `${c.spyown_own_start.slice(0, 7)}: CAGR ${fmt(c.spyown_own.cagr_pct, 1)}%. Beta ` +
      `rodante INDA a SPY ${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso INDA/INDY a 36 meses ${signed(c.excess36_pct, 1)}%. Distribuciones ` +
      `irregulares: yield TTM INDA ${fmt(c.inda_dist_yield_pct, 1)}% (sin pago en ` +
      `12 meses) e INDY ${fmt(c.indy_dist_yield_pct, 1)}% (pago grande en dic-2025), ` +
      `no SEC ni yield estable. ` +
      `Código: strategies/india_inda_indy.py.`,
  });

  const vigVymRow = etfSection({
    data: VV, prefix: "vvy", a: "VIG", b: "VYM",
    aKey: "vig", bKey: "vym", weightKey: "weight_vig_pct",
    aLabel: "VIG dividendo creciente", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dividendo creciente contra alto dividendo, con GFC en el común desde ` +
      `${c.start.slice(0, 4)} (VIG ya titular en CVII contra DGRO y VYM nuevo; ` +
      `SPY/SCHD contraste, SCHD desde 2011 sin truncar el común: declarado): VIG ` +
      `rindió <strong>${fmt(c.vig.multiple, 1)}×, CAGR ${fmt(c.vig.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.vig.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.vig.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 1)}×, ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}% y DD ` +
      `${fmt(c.vym.max_dd_monthly_pct, 0)}%; SPY (contraste) ` +
      `${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% desde 2011. ` +
      `Betas a SPY ${fmt(c.beta_vig_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, corr. ` +
      `VIG-VYM ${fmt(c.corr_vig_vym, 2)}. Comisiones declaradas VIG 0,04% y VYM 0,04%.`,
    numbers: c => [
      ["VIG CAGR", fmt(c.vig.cagr_pct, 1) + "%", cls(c.vig.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. VIG-VYM", fmt(c.corr_vig_vym, 2), ""],
      ["DD mensual VYM", fmt(c.vym.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_vig_vym, 2)} mezclar reparte el estilo de ` +
      `dividendo: común con GFC.`,
    facts: c =>
      `VIG en su propio bloque desde ${c.vig_own_start.slice(0, 7)}: ` +
      `${fmt(c.vig_own.multiple, 1)}×, CAGR ${fmt(c.vig_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.vig_own.max_dd_monthly_pct, 0)}% con GFC. SCHD contraste desde ` +
      `${c.schd_start.slice(0, 7)} (su CAGR no es comparable con el común 2006). ` +
      `Diferencia mensual VIG−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, ` +
      `volatilidad de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y VIG ` +
      `ganó el ${fmt(c.vig_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución VIG ` +
      `${fmt(c.vig_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.vig_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/dividend_growth_yield_vig_vym.py.`,
  });

  window.FA_WAVE45 = { pceNonprofitRow, structLodgHealthRow,
                       indiaRow, vigVymRow };
})();
