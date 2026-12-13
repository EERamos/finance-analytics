"use strict";
/* Finance Analytics ola 50 — seguro neto de salud
   PCE por dentro anual (CCXV, detalle trimestral
   inexistente en FRED: pivote declarado, detalle
   desde 1959), estructuras energía contra
   manufactura trimestral (CCXVI, energía/minería en
   CLXXVI y manufactura/comercial en CLXIV/CCVIII:
   par nuevo declarado), Canadá EWC contra FLCA
   (CCXVII, pivote: FLCN no es Canadá, es FLCA; BBCA
   contraste) y FVD contra VYM (CCXVIII, FVD nuevo,
   VYM titular en CLXXXXVIII/CCII/CCVI/CCX/CCXIV,
   SCHD contraste declarado, común con GFC). Datos
   reales FRED/yfinance; escenarios = consulta de
   tabla o mezcla histórica etiquetada. Validado en
   tests/validate_wave50.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PC = window.PCEHINS_DATA, SM = window.STRUCTPOWERMANUF_DATA,
        UK = window.CANADA_DATA, DV = window.FVDVYM_DATA;
  if (!PC || !SM || !UK || !DV) {
    $("hsi-intro").textContent = "No se pudieron cargar los datos de la ola 50. " +
      "Ejecuta macro/pce_health_insurance_detail.py, " +
      "macro/structures_power_manufacturing.py, " +
      "strategies/canada_ewc_flca.py y " +
      "strategies/dividend_fvd_vym.py.";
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
  $("strip-pcehins").textContent =
    `médica ${fmt(PC.current.medical_total_pct, 1)}% seguro neto salud · anual`;
  $("strip-structpowermanuf").textContent =
    `energía ${fmt(SM.current.power_powermanuf_pct, 1)}% energía+manuf. · trim.`;
  $("strip-canada").textContent =
    `EWC ${fmt(UK.current.ewc.cagr_pct, 1)}% vs FLCA ${fmt(UK.current.flca.cagr_pct, 1)}% CAGR`;
  $("strip-fvdvym").textContent =
    `FVD ${fmt(DV.current.fvd.cagr_pct, 1)}% vs VYM ${fmt(DV.current.vym.cagr_pct, 1)}% CAGR`;

  const pc = PC.current;
  $("hsi-intro").innerHTML =
    `Seguro neto de salud del PCE por dentro, anual ${pc.asof} ` +
    `(el detalle trimestral no existe en FRED y el detalle ` +
    `anual solo va desde 1959, aunque el total es desde 1929; ` +
    `salud por dentro ya salió en CLXXI y seguros en ` +
    `CLXXXVII): la atención médica y hospitalización es ` +
    `<strong>${fmt(pc.medical_total_pct, 1)}% del seguro neto ` +
    `de salud</strong> (percentil ${fmt(pc.medical_percentile, 0)} ` +
    `desde 1959), la compensación laboral ` +
    `${fmt(pc.workers_total_pct, 1)}% y la pérdida de ingresos ` +
    `${fmt(pc.income_total_pct, 1)}%. El rubro entero es ` +
    `${fmt(pc.total_health_pct, 1)}% de la salud del PCE y ` +
    `${fmt(pc.total_pce_pct, 1)}% del PCE. Es prima menos ` +
    `prestaciones, no gasto médico bruto. I.a. médica ` +
    `${signed(pc.medical_yoy_pct, 1)}%, compensación laboral ` +
    `${signed(pc.workers_yoy_pct, 1)}% y pérdida de ingresos ` +
    `${signed(pc.income_yoy_pct, 1)}% en nominal. La correlación ` +
    `con SPY del año siguiente es ${fmt(pc.corr_forward_spy, 2)}.`;
  numbers("hsi-numbers", [
    ["Atención médica", fmt(pc.medical_total_pct, 1) + "%", ""],
    ["Compensación laboral", fmt(pc.workers_total_pct, 1) + "%", ""],
    ["Pérdida de ingresos", fmt(pc.income_total_pct, 1) + "%", ""],
    ["Seguro neto en el PCE", fmt(pc.total_pce_pct, 1) + "%", ""],
  ]);
  function pceHinsRow(v) { return nearest(PC.scenario_grid, "medical_share_pct", v); }
  function renderPcScenario() {
    const r = pceHinsRow(Number($("hsi-scenario").value));
    $("hsi-scenario-out").textContent = fmt(r.medical_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("hsi-readout").textContent =
      `Médica al ${fmt(r.medical_share_pct, 0)}% del seguro neto = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("hsi-scenario").addEventListener("input", renderPcScenario);
  $("hsi-controls").addEventListener("submit", e => e.preventDefault());
  renderPcScenario();
  $("hsi-note").textContent = `1959 → ${pc.asof} · anual, % nominal`;
  const pcChart = makeChart($("hsi-chart"), $("hsi-tip"), $("hsi-chart-readout"), () => {
    const series = [];
    if ($("hsi-show-medical").checked) series.push({ label: "Atención médica y hospitalización", color: "#14532d",
      width: 2.2, data: PC.series.medical, fmt: v => fmt(v, 1) + "%" });
    if ($("hsi-show-workers").checked) series.push({ label: "Compensación laboral", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PC.series.workers, fmt: v => fmt(v, 1) + "%" });
    if ($("hsi-show-income").checked) series.push({ label: "Pérdida de ingresos", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PC.series.income, fmt: v => fmt(v, 1) + "%" });
    if ($("hsi-show-totalhealth").checked) series.push({ label: "Seguro neto en salud PCE", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PC.series.totalhealth, fmt: v => fmt(v, 1) + "%" });
    return { dates: PC.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["hsi-show-medical", "hsi-show-workers",
   "hsi-show-income", "hsi-show-totalhealth"].forEach(id =>
    $(id).addEventListener("change", () => pcChart.draw()));
  pcChart.draw();
  $("hsi-bucket-table").querySelector("tbody").innerHTML =
    PC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("hsi-era-table").querySelector("tbody").innerHTML =
    PC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.medical_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.workers_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.income_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.total_health_median_pct, 1)}%</td>` +
      `<td>${e.total_pce_median_pct === null ? "—" : fmt(e.total_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("hsi-facts").textContent =
    `El rubro suma ${fmt(pc.total_bn, 0)} miles de millones: médica ` +
    `${fmt(pc.medical_bn, 0)}, compensación laboral ` +
    `${fmt(pc.workers_bn, 0)} y pérdida de ingresos ` +
    `${fmt(pc.income_bn, 0)} (ratio ` +
    `médica/compensación ${fmt(pc.ratio_medical_workers, 2)}×). ` +
    `La cuota médica tocó ${fmt(pc.medical_max_pct, 1)}% en ` +
    `${pc.medical_max_year}; la compensación laboral llegó a ` +
    `${fmt(pc.workers_max_pct, 1)}% en ${pc.workers_max_year}. ` +
    `Salud por dentro está en CLXXI y seguros en CLXXXVII. ` +
    `Código: macro/pce_health_insurance_detail.py.`;

  const sm = SM.current;
  $("spm-intro").innerHTML =
    `Estructuras por dentro, trimestral ${sm.asof} (energía ya fue ` +
    `contra minería en CLXXVI y manufactura contra ` +
    `comercial en CLXIV/CCVIII; el par directo energía/` +
    `manufactura trimestral desde 1958 es nuevo, declarado; ` +
    `energía incluye comunicaciones): energía es ` +
    `<strong>${fmt(sm.power_powermanuf_pct, 0)}% de energía+` +
    `manufactura contra ${fmt(sm.manuf_powermanuf_pct, 0)}% de ` +
    `manufactura (ratio ${fmt(sm.ratio_power_manuf, 2)}×, ` +
    `percentil ${fmt(sm.power_percentile, 0)} desde 1958)</strong>. ` +
    `El par es ${fmt(sm.pair_total_pct, 0)}% de las estructuras. ` +
    `I.a. energía ${signed(sm.power_yoy_pct, 1)}% y manufactura ` +
    `${signed(sm.manuf_yoy_pct, 1)}% en nominal, con el total ` +
    `${signed(sm.struct_yoy_pct, 1)}%. La correlación con SPY a ` +
    `4 trimestres es ${fmt(sm.corr_forward_spy, 2)}.`;
  numbers("spm-numbers", [
    ["Energía", fmt(sm.power_powermanuf_pct, 0) + "% energía+manuf.", ""],
    ["Manufactura", fmt(sm.manuf_powermanuf_pct, 0) + "% energía+manuf.", ""],
    ["Par/estructuras", fmt(sm.pair_total_pct, 0) + "%", ""],
    ["Ratio energía/manuf.", fmt(sm.ratio_power_manuf, 2) + "×", ""],
  ]);
  function structPowerManufRow(v) { return nearest(SM.scenario_grid, "power_share_pct", v); }
  function renderSmScenario() {
    const r = structPowerManufRow(Number($("spm-scenario").value));
    $("spm-scenario-out").textContent = fmt(r.power_share_pct, 0) + "%";
    const gdpTxt = r.gdp_fwd4_median_pct === null
      ? "sin trimestres con ese régimen cerrado todavía"
      : `PIB real ${signed(r.gdp_fwd4_median_pct, 1)}% mediano a 4 trimestres`;
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin trimestres SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano a 4 trimestres`;
    const recTxt = r.recession_share_pct === null
      ? "sin trimestres en ese régimen"
      : `hubo recesión en los 4 trimestres siguientes el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("spm-readout").textContent =
      `Energía al ${fmt(r.power_share_pct, 0)}% de energía+manufactura = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre): ${gdpTxt}, ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("spm-scenario").addEventListener("input", renderSmScenario);
  $("spm-controls").addEventListener("submit", e => e.preventDefault());
  renderSmScenario();
  $("spm-note").textContent = `1958 → ${sm.asof} · trimestral, % de estructuras nominal`;
  const smChart = makeChart($("spm-chart"), $("spm-tip"), $("spm-chart-readout"), () => {
    const series = [];
    if ($("spm-show-power").checked) series.push({ label: "Energía y comunicaciones", color: "#14532d",
      width: 2.2, data: SM.series.power, fmt: v => fmt(v, 1) + "%" });
    if ($("spm-show-manuf").checked) series.push({ label: "Manufactura", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SM.series.manuf, fmt: v => fmt(v, 1) + "%" });
    if ($("spm-show-comm").checked) series.push({ label: "Comercial y salud", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SM.series.comm, fmt: v => fmt(v, 1) + "%" });
    if ($("spm-show-mining").checked) series.push({ label: "Minería", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SM.series.mining, fmt: v => fmt(v, 1) + "%" });
    if ($("spm-show-other").checked) series.push({ label: "Otras estructuras", color: "#6b4a8c",
      width: 1.2, dash: [1, 2], data: SM.series.other, fmt: v => fmt(v, 1) + "%" });
    return { dates: SM.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["spm-show-power", "spm-show-manuf", "spm-show-comm",
   "spm-show-mining", "spm-show-other"].forEach(id =>
    $(id).addEventListener("change", () => smChart.draw()));
  smChart.draw();
  $("spm-bucket-table").querySelector("tbody").innerHTML =
    SM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.gdp_fwd4_median_pct === null ? "—" : signed(b.gdp_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("spm-era-table").querySelector("tbody").innerHTML =
    SM.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.power_median_pct, 1)}%</td><td>${fmt(e.manuf_median_pct, 1)}%</td>` +
      `<td>${fmt(e.comm_median_pct, 1)}%</td>` +
      `<td>${fmt(e.mining_median_pct, 1)}%</td>` +
      `<td>${fmt(e.power_powermanuf_median_pct, 0)}%</td></tr>`).join("");
  $("spm-facts").textContent =
    `Energía ${fmt(sm.power_bn, 0)} miles de millones y manufactura ` +
    `${fmt(sm.manuf_bn, 0)}, sobre estructuras totales de ` +
    `${fmt(sm.struct_bn, 0)} (comercial ${fmt(sm.comm_bn, 0)}, ` +
    `minería ${fmt(sm.mining_bn, 0)}, otras ${fmt(sm.other_bn, 0)}; ` +
    `los cinco suman el total). La cuota de energía tocó ` +
    `${fmt(sm.power_max_pct, 0)}% del par en ${sm.power_max_date} y ` +
    `${fmt(sm.power_min_pct, 0)}% en ${sm.power_min_date}. Energía ` +
    `contra minería está en CLXXVI. ` +
    `Código: macro/structures_power_manufacturing.py.`;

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

  const canRow = etfSection({
    data: UK, prefix: "can", a: "EWC", b: "FLCA",
    aKey: "ewc", bKey: "flca", weightKey: "weight_ewc_pct",
    aLabel: "EWC Canadá MSCI", bLabel: "FLCA Canadá FTSE",
    intro: c =>
      `Canadá sin cubrir en dos fondos, desde ` +
      `${c.start.slice(0, 4)} y sin la crisis de 2008 en el común ` +
      `(pivote declarado: FLCN no es el ETF de Canadá de ` +
      `Franklin, muerto en Yahoo; el Franklin FTSE Canada es ` +
      `FLCA, así que el par es EWC contra FLCA, mismo país con ` +
      `comisión distinta, y BBCA queda de contraste desde 2018 ` +
      `sin truncar el común; SPY contraste): ` +
      `EWC rindió ` +
      `<strong>${fmt(c.ewc.multiple, 2)}×, CAGR ${fmt(c.ewc.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.ewc.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.ewc.max_dd_monthly_pct, 0)}%; FLCA ${fmt(c.flca.multiple, 2)}× ` +
      `y ${fmt(c.flca.cagr_pct, 1)}% con vol ${fmt(c.flca.vol_pct, 0)}%; ` +
      `BBCA ${fmt(c.bbca.cagr_pct, 1)}% desde 2018 y SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}%. Corr. EWC-FLCA ` +
      `${fmt(c.corr_ewc_flca, 2)}, betas a SPY ` +
      `${fmt(c.beta_ewc_spy, 2)}/${fmt(c.beta_flca_spy, 2)}. ` +
      `Comisiones declaradas EWC 0,50% y FLCA 0,09%.`,
    numbers: c => [
      ["EWC CAGR", fmt(c.ewc.cagr_pct, 1) + "%", cls(c.ewc.cagr_pct)],
      ["FLCA CAGR", fmt(c.flca.cagr_pct, 1) + "%", cls(c.flca.cagr_pct)],
      ["Corr. EWC-FLCA", fmt(c.corr_ewc_flca, 2), ""],
      ["DD mensual EWC", fmt(c.ewc.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_ewc_flca, 2)} mezclar reparte índice y ` +
      `comisión, no país ni divisa: bloque común sin GFC.`,
    facts: c =>
      `EWC en su propio bloque desde ${c.ewc_own_start.slice(0, 7)}, con la ` +
      `GFC dentro: ${fmt(c.ewc_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.ewc_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.ewc_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. BBCA contraste desde ` +
      `${c.bbca_start.slice(0, 7)}. Beta rodante EWC a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso EWC/FLCA a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución EWC ${fmt(c.ewc_dist_yield_pct, 1)}% y FLCA ` +
      `${fmt(c.flca_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2019–2025 ` +
      `${fmt(c.ewc_dist_growth_pct, 1)}% contra ${fmt(c.flca_dist_growth_pct, 1)}%. ` +
      `Código: strategies/canada_ewc_flca.py.`,
  });

  const fvdVymRow = etfSection({
    data: DV, prefix: "fvv", a: "FVD", b: "VYM",
    aKey: "fvd", bKey: "vym", weightKey: "weight_fvd_pct",
    aLabel: "FVD dividendo Value Line", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de dividendo con la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (FVD nuevo en el repo, filtro ` +
      `Value Line de dividendo y seguridad; ` +
      `VYM ya era titular en CLXXXXVIII contra VIG, en CCII contra ` +
      `HDV, en CCVI contra SPYD, en CCX contra DIV y en CCXIV ` +
      `contra FVD; SPY y SCHD de ` +
      `contraste, SCHD desde 2011 sin truncar el común: declarado): ` +
      `FVD rindió ` +
      `<strong>${fmt(c.fvd.multiple, 2)}×, CAGR ${fmt(c.fvd.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.fvd.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.fvd.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_fvd_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. FVD-VYM ${fmt(c.corr_fvd_vym, 2)}. Comisiones declaradas FVD 0,62% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["FVD CAGR", fmt(c.fvd.cagr_pct, 1) + "%", cls(c.fvd.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. FVD-VYM", fmt(c.corr_fvd_vym, 2), ""],
      ["DD mensual FVD", fmt(c.fvd.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_fvd_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común con GFC.`,
    facts: c =>
      `FVD en su propio bloque desde ${c.fvd_own_start.slice(0, 7)}: ` +
      `${fmt(c.fvd_own.multiple, 2)}×, CAGR ${fmt(c.fvd_own.cagr_pct, 1)}%, ` +
      `DD mensual ${fmt(c.fvd_own.max_dd_monthly_pct, 0)}%; VYM propio ` +
      `desde ${c.vym_own_start.slice(0, 7)} coincide con el común. ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `FVD−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y FVD ganó el ` +
      `${fmt(c.fvd_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución FVD ` +
      `${fmt(c.fvd_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.fvd_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/dividend_fvd_vym.py.`,
  });

  window.FA_WAVE50 = { pceHinsRow, structPowerManufRow,
                       canRow, fvdVymRow };
})();
