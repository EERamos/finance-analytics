"use strict";
/* Finance Analytics ola 48 — comunicación PCE por
   dentro anual (CCVII, detalle trimestral inexistente
   en FRED: pivote declarado, internet desde 1987),
   estructuras manufactura contra comercial anual
   (CCVIII, par trimestral ya en CLXIV desde 1958:
   anual desde 1929 declarado), Reino Unido EWU
   contra FLGB (CCIX, pivote: HEWU muerto en Yahoo y
   liquidado en 2023, DBGB también muerto) y DIV
   contra VYM (CCX, DIV nuevo, VYM titular en
   CLXXXXVIII/CCII/CCVI, SCHD contraste declarado).
   Datos reales FRED/yfinance; escenarios = consulta
   de tabla o mezcla histórica etiquetada. Validado
   en tests/validate_wave48.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PC = window.PCECOMM_DATA, SM = window.STRUCTMANUFCOMM_DATA,
        UK = window.UK_DATA, DV = window.DIVVYM_DATA;
  if (!PC || !SM || !UK || !DV) {
    $("pcd-intro").textContent = "No se pudieron cargar los datos de la ola 48. " +
      "Ejecuta macro/pce_communication_detail.py, " +
      "macro/structures_manufacturing_commercial.py, " +
      "strategies/uk_ewu_flgb.py y " +
      "strategies/high_dividend_div_vym.py.";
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
  $("strip-pcecomm").textContent =
    `internet ${fmt(PC.current.internet_comm_pct, 1)}% comunicación · anual`;
  $("strip-structmanufcomm").textContent =
    `comercial ${fmt(SM.current.comm_pair_pct, 1)}% manuf.+com. · anual`;
  $("strip-uk").textContent =
    `EWU ${fmt(UK.current.ewu.cagr_pct, 1)}% vs FLGB ${fmt(UK.current.flgb.cagr_pct, 1)}% CAGR`;
  $("strip-divvym").textContent =
    `DIV ${fmt(DV.current.div.cagr_pct, 1)}% vs VYM ${fmt(DV.current.vym.cagr_pct, 1)}% CAGR`;

  const pc = PC.current;
  $("pcd-intro").innerHTML =
    `Comunicación del PCE por dentro, anual ${pc.asof} ` +
    `(el detalle trimestral no existe en FRED; internet lo ` +
    `contabiliza la BEA desde 1987 y antes vale cero): la ` +
    `telecomunicación es <strong>${fmt(pc.telecom_comm_pct, 1)}% ` +
    `del rubro</strong>, el acceso a internet ` +
    `${fmt(pc.internet_comm_pct, 1)}% (percentil ` +
    `${fmt(pc.internet_percentile, 0)} desde 1929) y lo postal y ` +
    `de entrega ${fmt(pc.postal_comm_pct, 1)}%. El rubro entero es ` +
    `${fmt(pc.comm_other_pct, 1)}% de otros servicios y ` +
    `${fmt(pc.comm_pce_pct, 1)}% del PCE. I.a. internet ` +
    `${signed(pc.internet_yoy_pct, 1)}%, telecomunicación ` +
    `${signed(pc.telecom_yoy_pct, 1)}% y postal ` +
    `${signed(pc.postal_yoy_pct, 1)}% en nominal. La correlación ` +
    `con SPY del año siguiente es ${fmt(pc.corr_forward_spy, 2)}.`;
  numbers("pcd-numbers", [
    ["Telecomunicación", fmt(pc.telecom_comm_pct, 1) + "%", ""],
    ["Internet", fmt(pc.internet_comm_pct, 1) + "%", ""],
    ["Postal y entrega", fmt(pc.postal_comm_pct, 1) + "%", ""],
    ["Comunicación en el PCE", fmt(pc.comm_pce_pct, 1) + "%", ""],
  ]);
  function pceCommRow(v) { return nearest(PC.scenario_grid, "internet_share_pct", v); }
  function renderPcScenario() {
    const r = pceCommRow(Number($("pcd-scenario").value));
    $("pcd-scenario-out").textContent = fmt(r.internet_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("pcd-readout").textContent =
      `Internet al ${fmt(r.internet_share_pct, 0)}% de comunicación = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("pcd-scenario").addEventListener("input", renderPcScenario);
  $("pcd-controls").addEventListener("submit", e => e.preventDefault());
  renderPcScenario();
  $("pcd-note").textContent = `1929 → ${pc.asof} · anual, % nominal`;
  const pcChart = makeChart($("pcd-chart"), $("pcd-tip"), $("pcd-chart-readout"), () => {
    const series = [];
    if ($("pcd-show-telecom").checked) series.push({ label: "Telecomunicación", color: "#14532d",
      width: 2.2, data: PC.series.telecom, fmt: v => fmt(v, 1) + "%" });
    if ($("pcd-show-internet").checked) series.push({ label: "Acceso a internet", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PC.series.internet, fmt: v => fmt(v, 1) + "%" });
    if ($("pcd-show-postal").checked) series.push({ label: "Postal y entrega", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PC.series.postal, fmt: v => fmt(v, 1) + "%" });
    if ($("pcd-show-commother").checked) series.push({ label: "Comunicación en otros servicios", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PC.series.commother, fmt: v => fmt(v, 1) + "%" });
    return { dates: PC.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["pcd-show-telecom", "pcd-show-internet", "pcd-show-postal",
   "pcd-show-commother"].forEach(id =>
    $(id).addEventListener("change", () => pcChart.draw()));
  pcChart.draw();
  $("pcd-bucket-table").querySelector("tbody").innerHTML =
    PC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("pcd-era-table").querySelector("tbody").innerHTML =
    PC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.telecom_comm_median_pct, 1)}%</td>` +
      `<td>${fmt(e.internet_comm_median_pct, 1)}%</td>` +
      `<td>${fmt(e.postal_comm_median_pct, 1)}%</td>` +
      `<td>${fmt(e.comm_other_median_pct, 1)}%</td>` +
      `<td>${e.comm_pce_median_pct === null ? "—" : fmt(e.comm_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("pcd-facts").textContent =
    `El rubro suma ${fmt(pc.comm_bn, 0)} miles de millones: telecomunicación ` +
    `${fmt(pc.telecom_bn, 0)}, internet ${fmt(pc.internet_bn, 0)} y postal ` +
    `${fmt(pc.postal_bn, 0)} (ratio telecom/internet ` +
    `${fmt(pc.ratio_telecom_internet, 2)}×). La cuota de internet tocó ` +
    `${fmt(pc.internet_max_pct, 1)}% en ${pc.internet_max_year}; la de ` +
    `telecomunicación llegó a ${fmt(pc.telecom_max_pct, 1)}% en ` +
    `${pc.telecom_max_year}. Comunicación ya salió en CLXXXXI como cuota ` +
    `de otros servicios. Código: macro/pce_communication_detail.py.`;

  const sm = SM.current;
  $("smc-intro").innerHTML =
    `Estructuras por dentro, anual ${sm.asof} (el par trimestral ya ` +
    `salió en CLXIV desde 1958; aquí anual desde 1929 para ver la ` +
    `guerra y la posguerra, duplicado declarado): comercial y salud es ` +
    `<strong>${fmt(sm.comm_pair_pct, 0)}% de manufactura+comercial ` +
    `contra ${fmt(sm.manuf_pair_pct, 0)}% de manufactura (ratio ` +
    `${fmt(sm.ratio_comm_manuf, 2)}×, percentil ` +
    `${fmt(sm.comm_percentile, 0)} desde 1929)</strong>. El par es ` +
    `${fmt(sm.pair_total_pct, 0)}% de las estructuras. I.a. manufactura ` +
    `${signed(sm.manuf_yoy_pct, 1)}% y comercial ` +
    `${signed(sm.comm_yoy_pct, 1)}% en nominal, con el total ` +
    `${signed(sm.total_yoy_pct, 1)}%. La correlación con SPY del año ` +
    `siguiente es ${fmt(sm.corr_forward_spy, 2)}.`;
  numbers("smc-numbers", [
    ["Comercial y salud", fmt(sm.comm_pair_pct, 0) + "% manuf.+com.", ""],
    ["Manufactura", fmt(sm.manuf_pair_pct, 0) + "% manuf.+com.", ""],
    ["Par/estructuras", fmt(sm.pair_total_pct, 0) + "%", ""],
    ["Ratio comercial/manufactura", fmt(sm.ratio_comm_manuf, 2) + "×", ""],
  ]);
  function structManufCommRow(v) { return nearest(SM.scenario_grid, "comm_share_pct", v); }
  function renderSmScenario() {
    const r = structManufCommRow(Number($("smc-scenario").value));
    $("smc-scenario-out").textContent = fmt(r.comm_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("smc-readout").textContent =
      `Comercial al ${fmt(r.comm_share_pct, 0)}% de manufactura+comercial = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("smc-scenario").addEventListener("input", renderSmScenario);
  $("smc-controls").addEventListener("submit", e => e.preventDefault());
  renderSmScenario();
  $("smc-note").textContent = `1929 → ${sm.asof} · anual, % de manufactura+comercial nominal`;
  const smChart = makeChart($("smc-chart"), $("smc-tip"), $("smc-chart-readout"), () => {
    const series = [];
    if ($("smc-show-comm").checked) series.push({ label: "Comercial y salud", color: "#14532d",
      width: 2.2, data: SM.series.comm, fmt: v => fmt(v, 1) + "%" });
    if ($("smc-show-manuf").checked) series.push({ label: "Manufactura", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SM.series.manuf, fmt: v => fmt(v, 1) + "%" });
    if ($("smc-show-commtotal").checked) series.push({ label: "Comercial/estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SM.series.commtotal, fmt: v => fmt(v, 1) + "%" });
    if ($("smc-show-pairtotal").checked) series.push({ label: "Par/estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SM.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SM.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["smc-show-comm", "smc-show-manuf", "smc-show-commtotal",
   "smc-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => smChart.draw()));
  smChart.draw();
  $("smc-bucket-table").querySelector("tbody").innerHTML =
    SM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("smc-era-table").querySelector("tbody").innerHTML =
    SM.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.comm_pair_median_pct, 0)}%</td><td>${fmt(e.manuf_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.comm_total_median_pct, 1)}%</td><td>${fmt(e.manuf_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 1)}%</td></tr>`).join("");
  $("smc-facts").textContent =
    `Manufactura ${fmt(sm.manuf_bn, 0)} miles de millones y comercial y ` +
    `salud ${fmt(sm.comm_bn, 0)}, sobre estructuras totales de ` +
    `${fmt(sm.total_bn, 0)}. La cuota comercial tocó ` +
    `${fmt(sm.comm_max_pct, 0)}% del par en ${sm.comm_max_year} y ` +
    `${fmt(sm.comm_min_pct, 0)}% en ${sm.comm_min_year}. El par trimestral ` +
    `está en CLXIV. Código: macro/structures_manufacturing_commercial.py.`;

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

  const ukRow = etfSection({
    data: UK, prefix: "ukf", a: "EWU", b: "FLGB",
    aKey: "ewu", bKey: "flgb", weightKey: "weight_ewu_pct",
    aLabel: "EWU Reino Unido MSCI", bLabel: "FLGB Reino Unido FTSE",
    intro: c =>
      `Reino Unido sin cubrir en dos fondos, desde ` +
      `${c.start.slice(0, 4)} y sin la crisis de 2008 en el común ` +
      `(pivote declarado: HEWU, Reino Unido con libra cubierta, está ` +
      `muerto en Yahoo y se liquidó en 2023; DBGB también está muerto, ` +
      `así que sin fondo cubierto vivo el par es EWU contra FLGB, ` +
      `mismo país con comisión distinta; SPY y EWUS de contraste en ` +
      `el común): EWU rindió ` +
      `<strong>${fmt(c.ewu.multiple, 2)}×, CAGR ${fmt(c.ewu.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.ewu.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.ewu.max_dd_monthly_pct, 0)}%; FLGB ${fmt(c.flgb.multiple, 2)}× ` +
      `y ${fmt(c.flgb.cagr_pct, 1)}% con vol ${fmt(c.flgb.vol_pct, 0)}%; ` +
      `EWUS small-cap ${fmt(c.ewus.cagr_pct, 1)}% y SPY (contraste) ` +
      `${fmt(c.spy.cagr_pct, 1)}%. Corr. EWU-FLGB ` +
      `${fmt(c.corr_ewu_flgb, 2)}, betas a SPY ` +
      `${fmt(c.beta_ewu_spy, 2)}/${fmt(c.beta_flgb_spy, 2)}. ` +
      `Comisiones declaradas EWU 0,50% y FLGB 0,09%.`,
    numbers: c => [
      ["EWU CAGR", fmt(c.ewu.cagr_pct, 1) + "%", cls(c.ewu.cagr_pct)],
      ["FLGB CAGR", fmt(c.flgb.cagr_pct, 1) + "%", cls(c.flgb.cagr_pct)],
      ["Corr. EWU-FLGB", fmt(c.corr_ewu_flgb, 2), ""],
      ["DD mensual EWU", fmt(c.ewu.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_ewu_flgb, 2)} mezclar reparte índice y ` +
      `comisión, no país ni divisa: bloque común sin GFC.`,
    facts: c =>
      `EWU en su propio bloque desde ${c.ewu_own_start.slice(0, 7)}, con la ` +
      `GFC dentro: ${fmt(c.ewu_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.ewu_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.ewu_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. Beta rodante EWU a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso EWU/FLGB a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución EWU ${fmt(c.ewu_dist_yield_pct, 1)}% y FLGB ` +
      `${fmt(c.flgb_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2019–2025 ` +
      `${fmt(c.ewu_dist_growth_pct, 1)}% contra ${fmt(c.flgb_dist_growth_pct, 1)}%. ` +
      `Código: strategies/uk_ewu_flgb.py.`,
  });

  const divVymRow = etfSection({
    data: DV, prefix: "dvv", a: "DIV", b: "VYM",
    aKey: "div", bKey: "vym", weightKey: "weight_div_pct",
    aLabel: "DIV superdividendo EE. UU.", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de dividendo sin la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (DIV nuevo en el repo, con distribución ` +
      `mensual; VYM ya era titular en CLXXXXVIII contra VIG, en CCII contra ` +
      `HDV y en CCVI contra SPYD; SPY y SCHD de contraste, SCHD desde 2011 ` +
      `sin truncar el común: declarado): DIV rindió ` +
      `<strong>${fmt(c.div.multiple, 2)}×, CAGR ${fmt(c.div.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.div.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.div.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_div_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. DIV-VYM ${fmt(c.corr_div_vym, 2)}. Comisiones declaradas DIV 0,45% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["DIV CAGR", fmt(c.div.cagr_pct, 1) + "%", cls(c.div.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. DIV-VYM", fmt(c.corr_div_vym, 2), ""],
      ["DD mensual DIV", fmt(c.div.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_div_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común sin GFC.`,
    facts: c =>
      `VYM en su propio bloque desde ${c.vym_own_start.slice(0, 7)}, con la ` +
      `GFC dentro: ${fmt(c.vym_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.vym_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.vym_own.max_dd_monthly_pct, 0)}% (no comparable con el común). ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `DIV−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y DIV ganó el ` +
      `${fmt(c.div_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución DIV ` +
      `${fmt(c.div_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.div_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/high_dividend_div_vym.py.`,
  });

  window.FA_WAVE48 = { pceCommRow, structManufCommRow,
                       ukRow, divVymRow };
})();
