"use strict";
/* Finance Analytics ola 54 — dental PCE precio contra
   volumen anual (CCXXXI, hospitales en CCXIX, médicos
   en CCXXIII, residencias en CCXXVII), estructuras
   educación contra comercial anual (CCXXXII),
   Tailandia THD contra ASEA (CCXXXIII, THD nuevo,
   ASEA titular en CCXXIX, contraste regional
   declarado) y SDOG contra VYM (CCXXXIV, SDOG nuevo,
   VYM titular en CLXXXXVIII/CCII/CCVI/CCX/CCXIV/
   CCXVIII/CCXXII/CCXXVI/CCXXX, SCHD contraste, sin
   GFC). Datos reales FRED/yfinance; escenarios =
   consulta de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave54.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PH = window.PCEDENTAL_DATA,
        SM = window.STRUCTEDUCCOMM_DATA,
        MX = window.THAILAND_DATA, RG = window.SDOGVYM_DATA;
  if (!PH || !SM || !MX || !RG) {
    $("den-intro").textContent = "No se pudieron cargar los datos de la ola 54. " +
      "Ejecuta macro/pce_dental_price_volume.py, " +
      "macro/structures_education_commercial.py, " +
      "strategies/thailand_thd_asea.py y " +
      "strategies/dividend_sdog_vym.py.";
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
  $("strip-pcedental").textContent =
    `precio ${fmt(PH.current.since["2019"].price_share_log_pct, 0)}% del crecimiento desde 2019 · anual`;
  $("strip-structeduccomm").textContent =
    `comercial ${fmt(SM.current.comm_pair_pct, 0)}% educ.+comercial · anual`;
  $("strip-thailand").textContent =
    `THD ${fmt(MX.current.thd.cagr_pct, 1)}% vs ASEA ${fmt(MX.current.asea.cagr_pct, 1)}% CAGR`;
  $("strip-sdogvym").textContent =
    `SDOG ${fmt(RG.current.sdog.cagr_pct, 1)}% vs VYM ${fmt(RG.current.vym.cagr_pct, 1)}% CAGR`;

  const den = PH.current, s19 = den.since["2019"], s00 = den.since["2000"];
  $("den-intro").innerHTML =
    `Dental del PCE por dentro, anual ${den.asof} ` +
    `(hospitales precio/volumen ya salió en CCXIX, ` +
    `médicos en CCXXIII y residencias en CCXXVII; el ` +
    `detalle trimestral no existe en FRED): el gasto ` +
    `dental es <strong>${fmt(den.dent_bn, 0)} miles de millones, ` +
    `${fmt(den.dent_pce_pct, 1)}% del PCE</strong>, y creció ` +
    `${signed(den.dent_yoy_pct, 1)}% en el año, con precio ` +
    `${signed(den.price_yoy_pct, 1)}% y volumen ` +
    `${signed(den.qty_yoy_pct, 1)}%. Desde 2019 el nominal ` +
    `multiplicó por ${fmt(s19.nominal_multiple, 2)}: el ` +
    `precio explica ${fmt(s19.price_share_log_pct, 0)}% de ` +
    `ese crecimiento y el volumen ` +
    `${fmt(s19.qty_share_log_pct, 0)}%. En médicos, desde ` +
    `2019 el precio explica ` +
    `${fmt(den.phys_since["2019"].price_share_log_pct, 0)}%. ` +
    `La correlación de la inflación dental con SPY ` +
    `del año siguiente es ${fmt(den.corr_forward_spy, 2)}.`;
  numbers("den-numbers", [
    ["Precio desde 2019", fmt(s19.price_share_log_pct, 0) + "% del crecimiento", ""],
    ["Volumen desde 2019", fmt(s19.qty_share_log_pct, 0) + "%", ""],
    ["Precio i.a.", signed(den.price_yoy_pct, 1) + "%", ""],
    ["Dental en el PCE", fmt(den.dent_pce_pct, 1) + "%", ""],
  ]);
  function dentalRow(v) { return nearest(PH.scenario_grid, "price_yoy_pct", v); }
  function renderDenScenario() {
    const r = dentalRow(Number($("den-scenario").value));
    $("den-scenario-out").textContent = fmt(r.price_yoy_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("den-readout").textContent =
      `Precio dental al ${fmt(r.price_yoy_pct, 0)}% i.a. = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("den-scenario").addEventListener("input", renderDenScenario);
  $("den-controls").addEventListener("submit", e => e.preventDefault());
  renderDenScenario();
  $("den-note").textContent = `1929 → ${den.asof} · anual, % i.a.`;
  const denChart = makeChart($("den-chart"), $("den-tip"), $("den-chart-readout"), () => {
    const series = [];
    if ($("den-show-nominal").checked) series.push({ label: "Nominal dental", color: "#14532d",
      width: 2.2, data: PH.series.nominal, fmt: v => fmt(v, 1) + "%" });
    if ($("den-show-price").checked) series.push({ label: "Precio dental", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PH.series.price, fmt: v => fmt(v, 1) + "%" });
    if ($("den-show-qty").checked) series.push({ label: "Volumen dental", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PH.series.qty, fmt: v => fmt(v, 1) + "%" });
    if ($("den-show-hospprice").checked) series.push({ label: "Precio hospitales", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PH.series.hospprice, fmt: v => fmt(v, 1) + "%" });
    return { dates: PH.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["den-show-nominal", "den-show-price",
   "den-show-qty", "den-show-hospprice"].forEach(id =>
    $(id).addEventListener("change", () => denChart.draw()));
  denChart.draw();
  $("den-bucket-table").querySelector("tbody").innerHTML =
    PH.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("den-era-table").querySelector("tbody").innerHTML =
    PH.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.dent_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.price_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.qty_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.hosp_price_yoy_median_pct, 1)}%</td>` +
      `<td>${e.dent_pce_median_pct === null ? "—" : fmt(e.dent_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("den-facts").textContent =
    `Dental es ${fmt(den.dent_health_pct, 1)}% de la salud PCE ` +
    `(${fmt(den.health_bn, 0)} miles de millones; hospitales ` +
    `${fmt(den.hosp_bn, 0)} y médicos ${fmt(den.phys_bn, 0)}). ` +
    `Desde 2000 el nominal dental multiplicó por ` +
    `${fmt(s00.nominal_multiple, 1)} con precio ` +
    `${fmt(s00.price_share_log_pct, 0)}% y volumen ` +
    `${fmt(s00.qty_share_log_pct, 0)}% del crecimiento; en hospitales ` +
    `el precio fue ${fmt(den.hosp_since["2000"].price_share_log_pct, 0)}%. ` +
    `El precio dental tocó ${fmt(den.price_max_pct, 1)}% i.a. en ` +
    `${den.price_max_year} y el volumen cayó ${fmt(den.qty_min_pct, 1)}% ` +
    `en ${den.qty_min_year}. Hospitales está en CCXIX y residencias en CCXXVII. ` +
    `Código: macro/pce_dental_price_volume.py.`;

  const sec = SM.current;
  $("sec-intro").innerHTML =
    `Estructuras por dentro, anual ${sec.asof} (educación ` +
    `ya fue contra salud en CLXXXVIII, oficina en ` +
    `CLXXXIV y manufactura en CCXXVIII; comercial contra ` +
    `manufactura y otras: el par educación/comercial es ` +
    `nuevo): comercial es ` +
    `<strong>${fmt(sec.comm_pair_pct, 0)}% de educación+` +
    `comercial contra ${fmt(sec.educ_pair_pct, 0)}% de ` +
    `educación (ratio ${fmt(sec.ratio_comm_educ, 1)}×, ` +
    `percentil ${fmt(sec.comm_percentile, 0)} desde 1929)</strong>. ` +
    `El par es ${fmt(sec.pair_total_pct, 0)}% de las estructuras. ` +
    `I.a. comercial ${signed(sec.comm_yoy_pct, 1)}% y ` +
    `educación ${signed(sec.educ_yoy_pct, 1)}% en nominal, ` +
    `con el total ${signed(sec.total_yoy_pct, 1)}%. La ` +
    `correlación con SPY del año siguiente es ` +
    `${fmt(sec.corr_forward_spy, 2)}.`;
  numbers("sec-numbers", [
    ["Comercial", fmt(sec.comm_pair_pct, 0) + "% educ.+comercial", ""],
    ["Educación", fmt(sec.educ_pair_pct, 0) + "% educ.+comercial", ""],
    ["Par/estructuras", fmt(sec.pair_total_pct, 0) + "%", ""],
    ["Ratio comercial/educ.", fmt(sec.ratio_comm_educ, 1) + "×", ""],
  ]);
  function educCommRow(v) { return nearest(SM.scenario_grid, "comm_share_pct", v); }
  function renderSecScenario() {
    const r = educCommRow(Number($("sec-scenario").value));
    $("sec-scenario-out").textContent = fmt(r.comm_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("sec-readout").textContent =
      `Comercial al ${fmt(r.comm_share_pct, 0)}% de educación+comercial = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("sec-scenario").addEventListener("input", renderSecScenario);
  $("sec-controls").addEventListener("submit", e => e.preventDefault());
  renderSecScenario();
  $("sec-note").textContent = `1929 → ${sec.asof} · anual, % nominal`;
  const secChart = makeChart($("sec-chart"), $("sec-tip"), $("sec-chart-readout"), () => {
    const series = [];
    if ($("sec-show-comm").checked) series.push({ label: "Comercial en el par", color: "#14532d",
      width: 2.2, data: SM.series.comm, fmt: v => fmt(v, 1) + "%" });
    if ($("sec-show-educ").checked) series.push({ label: "Educación en el par", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SM.series.educ, fmt: v => fmt(v, 1) + "%" });
    if ($("sec-show-commtotal").checked) series.push({ label: "Comercial en estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SM.series.commtotal, fmt: v => fmt(v, 1) + "%" });
    if ($("sec-show-pairtotal").checked) series.push({ label: "Par en estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SM.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SM.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["sec-show-comm", "sec-show-educ",
   "sec-show-commtotal", "sec-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => secChart.draw()));
  secChart.draw();
  $("sec-bucket-table").querySelector("tbody").innerHTML =
    SM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("sec-era-table").querySelector("tbody").innerHTML =
    SM.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.comm_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.educ_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.comm_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.educ_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 0)}%</td></tr>`).join("");
  $("sec-facts").textContent =
    `Comercial y salud ${fmt(sec.comm_bn, 0)} miles de millones y ` +
    `educación ${fmt(sec.educ_bn, 0)}, sobre estructuras ` +
    `totales de ${fmt(sec.total_bn, 0)} (otras ` +
    `${fmt(sec.other_bn, 0)} con educación dentro, manufactura ` +
    `${fmt(sec.manuf_bn, 0)} de contexto). La cuota comercial tocó ` +
    `${fmt(sec.comm_max_pct, 0)}% del par en ${sec.comm_max_year} ` +
    `y ${fmt(sec.comm_min_pct, 0)}% en ${sec.comm_min_year}. ` +
    `Educación contra manufactura está en CCXXVIII. ` +
    `Código: macro/structures_education_commercial.py.`;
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

  const thaRow = etfSection({
    data: MX, prefix: "tha", a: "THD", b: "ASEA",
    aKey: "thd", bKey: "asea", weightKey: "weight_thd_pct",
    aLabel: "THD Tailandia MSCI", bLabel: "ASEA Sudeste Asiático FTSE",
    intro: c =>
      `Tailandia puro contra su región, desde ` +
      `${c.start.slice(0, 4)} y sin la crisis de 2008 en el común ` +
      `(THD nuevo en el repo desde 2008, con la cola de la GFC en ` +
      `su bloque propio; ASEA ya era titular en CCXXIX contra EWS y ` +
      `queda de contraste regional declarado, con Tailandia como ` +
      `un país de varios y no el único; SPY contraste): THD rindió ` +
      `<strong>${fmt(c.thd.multiple, 2)}×, CAGR ${fmt(c.thd.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.thd.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.thd.max_dd_monthly_pct, 0)}%; ASEA ${fmt(c.asea.multiple, 2)}× ` +
      `y ${fmt(c.asea.cagr_pct, 1)}% con vol ${fmt(c.asea.vol_pct, 0)}%; ` +
      `SPY (contraste) ${fmt(c.spy.cagr_pct, 1)}%. Corr. THD-ASEA ` +
      `${fmt(c.corr_thd_asea, 2)}, betas a SPY ` +
      `${fmt(c.beta_thd_spy, 2)}/${fmt(c.beta_asea_spy, 2)}. ` +
      `Comisiones declaradas THD 0,59% y ASEA 0,65%.`,
    numbers: c => [
      ["THD CAGR", fmt(c.thd.cagr_pct, 1) + "%", cls(c.thd.cagr_pct)],
      ["ASEA CAGR", fmt(c.asea.cagr_pct, 1) + "%", cls(c.asea.cagr_pct)],
      ["Corr. THD-ASEA", fmt(c.corr_thd_asea, 2), ""],
      ["DD mensual THD", fmt(c.thd.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_thd_asea, 2)} mezclar reparte país y ` +
      `región, no divisa: bloque común sin GFC.`,
    facts: c =>
      `THD en su propio bloque desde ${c.thd_own_start.slice(0, 7)}, con la ` +
      `cola de la GFC dentro: ${fmt(c.thd_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.thd_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.thd_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. Beta rodante THD a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso THD/ASEA a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución THD ${fmt(c.thd_dist_yield_pct, 1)}% y ASEA ` +
      `${fmt(c.asea_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2019–2025 ` +
      `${fmt(c.thd_dist_growth_pct, 1)}% contra ${fmt(c.asea_dist_growth_pct, 1)}%. ` +
      `Código: strategies/thailand_thd_asea.py.`,
  });

  const sdogVymRow = etfSection({
    data: RG, prefix: "sdo", a: "SDOG", b: "VYM",
    aKey: "sdog", bKey: "vym", weightKey: "weight_sdog_pct",
    aLabel: "SDOG perros de dividendo", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de dividendo sin la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (SDOG nuevo en el repo, ` +
      `los cinco de mayor yield por sector del S&P 500 ` +
      `equiponderados; ` +
      `VYM ya era titular en CLXXXXVIII contra VIG, en CCII contra ` +
      `HDV, en CCVI contra SPYD, en CCX contra DIV, en CCXIV ` +
      `contra PEY, en CCXVIII contra FVD, en CCXXII contra RDVY, ` +
      `en CCXXVI contra REGL y en CCXXX contra SMDV; SPY y SCHD de ` +
      `contraste, SCHD desde 2011 sin truncar el común: declarado): ` +
      `SDOG rindió ` +
      `<strong>${fmt(c.sdog.multiple, 2)}×, CAGR ${fmt(c.sdog.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.sdog.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.sdog.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_sdog_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. SDOG-VYM ${fmt(c.corr_sdog_vym, 2)}. Comisiones declaradas SDOG 0,36% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["SDOG CAGR", fmt(c.sdog.cagr_pct, 1) + "%", cls(c.sdog.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. SDOG-VYM", fmt(c.corr_sdog_vym, 2), ""],
      ["DD mensual SDOG", fmt(c.sdog.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_sdog_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común sin GFC.`,
    facts: c =>
      `SDOG en su propio bloque desde ${c.sdog_own_start.slice(0, 7)} ` +
      `coincide con el común; VYM propio desde ${c.vym_own_start.slice(0, 7)}, ` +
      `con la GFC dentro: CAGR ${fmt(c.vym_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.vym_own.max_dd_monthly_pct, 0)}%. ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `SDOG−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y SDOG ganó el ` +
      `${fmt(c.sdog_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución SDOG ` +
      `${fmt(c.sdog_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.sdog_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/dividend_sdog_vym.py.`,
  });

  window.FA_WAVE54 = { dentalRow, educCommRow,
                       thaRow, sdogVymRow };
})();
