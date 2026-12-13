"use strict";
/* Finance Analytics ola 44 — otros servicios PCE por dentro
   educación/comunicación/profesionales/resto residuo anual
   (CLXXXXI, detalle trimestral inexistente en FRED: pivote
   declarado, solo total DOTS trimestral vive),
   estructuras energía contra comunicación anual
   (CLXXXXII, padre trimestral en CLXXVI), China amplia
   FXI contra MCHI (CLXXXXIII, FXI solo contraste en
   CLXXXIX y EEM contraste ya en CXVII: declarado) y
   dividendo calidad DGRW contra DGRO (CLXXXXIV, DGRO ya
   titular en CVII con VIG/SCHD contraste: declarado).
   Datos reales FRED/yfinance; escenarios = consulta de
   tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave44.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PO = window.PCEOTHER_DATA, SP = window.STRUCTPOWCOMM_DATA,
        CB = window.CHINABROAD_DATA, DQ = window.DIVQUALITY_DATA;
  if (!PO || !SP || !CB || !DQ) {
    $("pot-intro").textContent = "No se pudieron cargar los datos de la ola 44. " +
      "Ejecuta macro/pce_other_detail.py, " +
      "macro/structures_power_communication.py, " +
      "strategies/china_broad_fxi_mchi.py y " +
      "strategies/dividend_quality_dgrw_dgro.py.";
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
  $("strip-pceother").textContent =
    `educación ${fmt(PO.current.edu_share_pct, 1)}% otros serv. PCE · anual`;
  $("strip-structpowcomm").textContent =
    `energía ${fmt(SP.current.power_pair_pct, 1)}% energía+comun. · anual`;
  $("strip-chinabroad").textContent =
    `FXI ${fmt(CB.current.fxi.cagr_pct, 1)}% vs MCHI ${fmt(CB.current.mchi.cagr_pct, 1)}% CAGR`;
  $("strip-divquality").textContent =
    `DGRW ${fmt(DQ.current.dgrw.cagr_pct, 1)}% vs DGRO ${fmt(DQ.current.dgro.cagr_pct, 1)}% CAGR`;

  const po = PO.current;
  $("pot-intro").innerHTML =
    `Otros servicios PCE por dentro, anual ${po.asof} (el detalle trimestral ` +
    `DCOM/DTED/DPRS no existe en FRED: pivote declarado; solo el total DOTS ` +
    `trimestral vive): educación <strong>${fmt(po.edu_share_pct, 1)}% del total ` +
    `(ratio ${fmt(po.ratio_edu_comm, 2)}× sobre comunicación, percentil ` +
    `${fmt(po.edu_percentile, 0)} desde 1929)</strong> contra comunicación ` +
    `${fmt(po.comm_share_pct, 1)}%, profesionales ${fmt(po.prof_share_pct, 1)}% ` +
    `y resto residuo calculado ${fmt(po.resid_share_pct, 1)}%. El total es ` +
    `${fmt(po.total_pce_pct, 1)}% del PCE y ${fmt(po.total_serv_pct, 1)}% de ` +
    `servicios. I.a. educación ${signed(po.edu_yoy_pct, 1)}%, comunicación ` +
    `${signed(po.comm_yoy_pct, 1)}%, profesionales ${signed(po.prof_yoy_pct, 1)}%. ` +
    `La correlación con SPY del año siguiente es ${fmt(po.corr_forward_spy, 2)}.`;
  numbers("pot-numbers", [
    ["Educación", fmt(po.edu_share_pct, 1) + "% otros serv.", ""],
    ["Comunicación", fmt(po.comm_share_pct, 1) + "% otros serv.", ""],
    ["Profesionales", fmt(po.prof_share_pct, 1) + "% otros serv.", ""],
    ["Total/PCE", fmt(po.total_pce_pct, 1) + "%", ""],
  ]);
  function pceOtherRow(v) { return nearest(PO.scenario_grid, "edu_share_pct", v); }
  function renderPoScenario() {
    const r = pceOtherRow(Number($("pot-scenario").value));
    $("pot-scenario-out").textContent = fmt(r.edu_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("pot-readout").textContent =
      `Educación al ${fmt(r.edu_share_pct, 0)}% de otros servicios PCE = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces.`;
    return r.recession_share_pct;
  }
  $("pot-scenario").addEventListener("input", renderPoScenario);
  $("pot-controls").addEventListener("submit", e => e.preventDefault());
  renderPoScenario();
  $("pot-note").textContent = `1929 → ${po.asof} · anual, % de otros servicios PCE nominal`;
  const poChart = makeChart($("pot-chart"), $("pot-tip"), $("pot-chart-readout"), () => {
    const series = [];
    if ($("pot-show-edu").checked) series.push({ label: "Educación", color: "#14532d",
      width: 2.2, data: PO.series.edu, fmt: v => fmt(v, 1) + "%" });
    if ($("pot-show-comm").checked) series.push({ label: "Comunicación", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PO.series.comm, fmt: v => fmt(v, 1) + "%" });
    if ($("pot-show-prof").checked) series.push({ label: "Profesionales", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PO.series.prof, fmt: v => fmt(v, 1) + "%" });
    if ($("pot-show-resid").checked) series.push({ label: "Resto residuo", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PO.series.resid, fmt: v => fmt(v, 1) + "%" });
    return { dates: PO.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["pot-show-edu", "pot-show-comm", "pot-show-prof", "pot-show-resid"].forEach(id =>
    $(id).addEventListener("change", () => poChart.draw()));
  poChart.draw();
  $("pot-bucket-table").querySelector("tbody").innerHTML =
    PO.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("pot-era-table").querySelector("tbody").innerHTML =
    PO.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.edu_median_pct, 1)}%</td><td>${fmt(e.comm_median_pct, 1)}%</td>` +
      `<td>${fmt(e.prof_median_pct, 1)}%</td><td>${fmt(e.resid_median_pct, 1)}%</td>` +
      `<td>${e.total_pce_median_pct === null ? "—" : fmt(e.total_pce_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(e.ratio_median, 2)}×</td></tr>`).join("");
  $("pot-facts").textContent =
    `Educación ${fmt(po.edu_bn, 0)} miles M + comunicación ${fmt(po.comm_bn, 0)} + ` +
    `profesionales ${fmt(po.prof_bn, 0)} + resto residuo ${fmt(po.resid_bn, 0)} ` +
    `suman el total ${fmt(po.total_bn, 0)} (residuo calculado declarado: cuidado ` +
    `personal/ropa, servicios sociales y religiosos, mantenimiento del hogar, ` +
    `viajes netos y demás; no es una serie FRED única). Educación máximo ` +
    `${fmt(po.edu_max_pct, 1)}% en ${po.edu_max_year}, mínimo ` +
    `${fmt(po.edu_min_pct, 1)}% en ${po.edu_min_year}; solo el bucket >21% ` +
    `tiene años SPY. Código: macro/pce_other_detail.py.`;

  const sp = SP.current;
  $("spc-intro").innerHTML =
    `Estructuras por dentro, anual ${sp.asof} (detalle trimestral W028/C314 ` +
    `inexistente en FRED: anual declarado; el padre trimestral contra minería ` +
    `en CLXXVI): energía <strong>${fmt(sp.power_pair_pct, 1)}% de ` +
    `energía+comunicación (ratio ${fmt(sp.ratio_power_comm, 2)}× sobre ` +
    `comunicación, percentil ${fmt(sp.power_percentile, 0)} desde 1929)</strong> ` +
    `contra comunicación ${fmt(sp.comm_pair_pct, 1)}%. El par es ` +
    `${fmt(sp.pair_total_pct, 1)}% de estructuras (energía ` +
    `${fmt(sp.power_total_pct, 1)}%, comunicación ${fmt(sp.comm_total_pct, 1)}%). ` +
    `I.a. energía ${signed(sp.power_yoy_pct, 1)}%, comunicación ` +
    `${signed(sp.comm_yoy_pct, 1)}%. La correlación con SPY del año ` +
    `siguiente es ${fmt(sp.corr_forward_spy, 2)}.`;
  numbers("spc-numbers", [
    ["Energía", fmt(sp.power_pair_pct, 1) + "% energía+comun.", ""],
    ["Comunicación", fmt(sp.comm_pair_pct, 1) + "% energía+comun.", ""],
    ["Par/estructuras", fmt(sp.pair_total_pct, 1) + "%", ""],
    ["Ratio energía/comun.", fmt(sp.ratio_power_comm, 2) + "×", ""],
  ]);
  function structPowCommRow(v) { return nearest(SP.scenario_grid, "power_share_pct", v); }
  function renderSpScenario() {
    const r = structPowCommRow(Number($("spc-scenario").value));
    $("spc-scenario-out").textContent = fmt(r.power_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("spc-readout").textContent =
      `Energía al ${fmt(r.power_share_pct, 0)}% de energía+comunicación = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces.`;
    return r.recession_share_pct;
  }
  $("spc-scenario").addEventListener("input", renderSpScenario);
  $("spc-controls").addEventListener("submit", e => e.preventDefault());
  renderSpScenario();
  $("spc-note").textContent = `1929 → ${sp.asof} · anual, % de energía+comunicación nominal`;
  const spChart = makeChart($("spc-chart"), $("spc-tip"), $("spc-chart-readout"), () => {
    const series = [];
    if ($("spc-show-power").checked) series.push({ label: "Energía", color: "#14532d",
      width: 2.2, data: SP.series.power, fmt: v => fmt(v, 1) + "%" });
    if ($("spc-show-comm").checked) series.push({ label: "Comunicación", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SP.series.comm, fmt: v => fmt(v, 1) + "%" });
    if ($("spc-show-powertotal").checked) series.push({ label: "Energía/estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SP.series.powertotal, fmt: v => fmt(v, 1) + "%" });
    if ($("spc-show-pairtotal").checked) series.push({ label: "Par/estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SP.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SP.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["spc-show-power", "spc-show-comm", "spc-show-powertotal",
   "spc-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => spChart.draw()));
  spChart.draw();
  $("spc-bucket-table").querySelector("tbody").innerHTML =
    SP.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("spc-era-table").querySelector("tbody").innerHTML =
    SP.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.power_pair_median_pct, 1)}%</td><td>${fmt(e.comm_pair_median_pct, 1)}%</td>` +
      `<td>${fmt(e.power_total_median_pct, 1)}%</td><td>${fmt(e.comm_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 1)}%</td></tr>`).join("");
  $("spc-facts").textContent =
    `Energía ${fmt(sp.power_bn, 0)} miles M + comunicación ` +
    `${fmt(sp.comm_bn, 0)} suman el padre ${fmt(sp.parent_bn, 0)} ` +
    `(identidad BEA, residuo máximo ${fmt(sp.identity_resid_max_bn, 3)} miles M) ` +
    `sobre estructuras totales ${fmt(sp.total_bn, 0)}. Energía máximo ` +
    `${fmt(sp.power_max_pct, 1)}% del par en ${sp.power_max_year}, mínimo ` +
    `${fmt(sp.power_min_pct, 1)}% en ${sp.power_min_year}. ` +
    `Código: macro/structures_power_communication.py.`;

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

  const chinaBroadRow = etfSection({
    data: CB, prefix: "fxm", a: "FXI", b: "MCHI",
    aKey: "fxi", bKey: "mchi", weightKey: "weight_fxi_pct",
    aLabel: "FXI China large-cap", bLabel: "MCHI MSCI China",
    intro: c =>
      `China amplia sin GFC en el común, desde ${c.start.slice(0, 4)} (FXI solo ` +
      `contraste antes en CLXXXIX y MCHI nuevo; SPY/EEM contraste, EEM ya en ` +
      `CXVII: declarado): FXI rindió ` +
      `<strong>${fmt(c.fxi.multiple, 2)}×, CAGR ${fmt(c.fxi.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.fxi.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.fxi.max_dd_monthly_pct, 0)}%; MCHI ${fmt(c.mchi.multiple, 2)}×, ` +
      `${fmt(c.mchi.cagr_pct, 1)}% con vol ${fmt(c.mchi.vol_pct, 0)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y EEM ${fmt(c.eem.cagr_pct, 1)}%. ` +
      `Corr. FXI-MCHI ${fmt(c.corr_fxi_mchi, 2)}, betas a SPY ` +
      `${fmt(c.beta_fxi_spy, 2)}/${fmt(c.beta_mchi_spy, 2)}. Comisiones declaradas FXI 0,74% y MCHI 0,59%.`,
    numbers: c => [
      ["FXI CAGR", fmt(c.fxi.cagr_pct, 1) + "%", cls(c.fxi.cagr_pct)],
      ["MCHI CAGR", fmt(c.mchi.cagr_pct, 1) + "%", cls(c.mchi.cagr_pct)],
      ["Corr. FXI-MCHI", fmt(c.corr_fxi_mchi, 2), ""],
      ["DD mensual FXI", fmt(c.fxi.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_fxi_mchi, 2)} mezclar reparte el envoltorio ` +
      `chino: común desde 2011, sin GFC.`,
    facts: c =>
      `FXI en su propio bloque desde ${c.fxi_own_start.slice(0, 7)}: ` +
      `${fmt(c.fxi_own.multiple, 2)}×, CAGR ${fmt(c.fxi_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.fxi_own.max_dd_monthly_pct, 0)}% con GFC incluida (no comparable); SPY propio desde ` +
      `${c.spyown_own_start.slice(0, 7)}: CAGR ${fmt(c.spyown_own.cagr_pct, 1)}%. Beta ` +
      `rodante FXI a SPY ${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso FXI/MCHI a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de distribución FXI ` +
      `${fmt(c.fxi_dist_yield_pct, 1)}% y MCHI ${fmt(c.mchi_dist_yield_pct, 1)}% (TTM, no ` +
      `SEC); crecimiento 2016–2025 ${fmt(c.fxi_dist_growth_pct, 1)}% contra ` +
      `${fmt(c.mchi_dist_growth_pct, 1)}%. ` +
      `Código: strategies/china_broad_fxi_mchi.py.`,
  });

  const divQualityRow = etfSection({
    data: DQ, prefix: "dgw", a: "DGRW", b: "DGRO",
    aKey: "dgrw", bKey: "dgro", weightKey: "weight_dgrw_pct",
    aLabel: "DGRW calidad dividendo", bLabel: "DGRO crecimiento dividendo",
    intro: c =>
      `Dividendo calidad sin GFC, desde ${c.start.slice(0, 4)} (DGRO ya titular ` +
      `en CVII contra VIG con SCHD contraste y DGRW nuevo; SPY/VIG/SCHD ` +
      `contraste en el común: declarado): DGRW rindió ` +
      `<strong>${fmt(c.dgrw.multiple, 1)}×, CAGR ${fmt(c.dgrw.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.dgrw.vol_pct, 1)}%; DGRO ${fmt(c.dgro.multiple, 1)}×, ` +
      `${fmt(c.dgro.cagr_pct, 1)}% con vol ${fmt(c.dgro.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}%, VIG ${fmt(c.vig.cagr_pct, 1)}% y ` +
      `SCHD ${fmt(c.schd.cagr_pct, 1)}%. Betas a SPY ` +
      `${fmt(c.beta_dgrw_spy, 2)}/${fmt(c.beta_dgro_spy, 2)}, corr. ` +
      `DGRW-DGRO ${fmt(c.corr_dgrw_dgro, 2)}. ` +
      `Comisiones declaradas DGRW 0,28% y DGRO 0,08%.`,
    numbers: c => [
      ["DGRW CAGR", fmt(c.dgrw.cagr_pct, 1) + "%", cls(c.dgrw.cagr_pct)],
      ["DGRO CAGR", fmt(c.dgro.cagr_pct, 1) + "%", cls(c.dgro.cagr_pct)],
      ["Corr. DGRW-DGRO", fmt(c.corr_dgrw_dgro, 2), ""],
      ["Vol diferencia", fmt(c.tracking_te_pct, 2) + "%", ""],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_dgrw_dgro, 2)} mezclar reparte el envoltorio ` +
      `de dividendo: común sin GFC.`,
    facts: c =>
      `DGRW en su propio bloque desde ${c.dgrw_own_start.slice(0, 7)}: ` +
      `${fmt(c.dgrw_own.multiple, 1)}×, CAGR ${fmt(c.dgrw_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.dgrw_own.max_dd_monthly_pct, 0)}% sin GFC (no comparable). Diferencia mensual ` +
      `DGRW−DGRO mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad de la ` +
      `diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y DGRW ganó el ` +
      `${fmt(c.dgrw_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución DGRW ` +
      `${fmt(c.dgrw_dist_yield_pct, 1)}% y DGRO ${fmt(c.dgro_dist_yield_pct, 1)}% (TTM, no SEC); ` +
      `crecimiento 2016–2025 ${fmt(c.dgrw_dist_growth_pct, 1)}% contra ` +
      `${fmt(c.dgro_dist_growth_pct, 1)}%. ` +
      `Código: strategies/dividend_quality_dgrw_dgro.py.`,
  });

  window.FA_WAVE44 = { pceOtherRow, structPowCommRow,
                       chinaBroadRow, divQualityRow };
})();
