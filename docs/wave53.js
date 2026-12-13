"use strict";
/* Finance Analytics ola 53 — residencias PCE precio
   contra volumen anual (CCXXVII, hospitales en
   CCXIX, médicos en CCXXIII), estructuras educación
   contra manufactura anual (CCXXVIII), Singapur EWS
   contra ASEA (CCXXIX, pivote verificado: FLSG no
   existe, ASEA contraste regional declarado) y SMDV
   contra VYM (CCXXX, SMDV nuevo, VYM titular en
   CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
   CCXXVI, SCHD contraste, sin GFC).
   Datos reales FRED/yfinance; escenarios = consulta
   de tabla o mezcla histórica etiquetada. Validado
   en tests/validate_wave53.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PH = window.PCENURSING_DATA,
        SM = window.STRUCTEDUCMANUF_DATA,
        MX = window.SINGAPORE_DATA, RG = window.SMDVVYM_DATA;
  if (!PH || !SM || !MX || !RG) {
    $("nur-intro").textContent = "No se pudieron cargar los datos de la ola 53. " +
      "Ejecuta macro/pce_nursing_price_volume.py, " +
      "macro/structures_education_manufacturing.py, " +
      "strategies/singapore_ews_asea.py y " +
      "strategies/dividend_smdv_vym.py.";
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
  $("strip-pcenursing").textContent =
    `precio ${fmt(PH.current.since["2019"].price_share_log_pct, 0)}% del crecimiento desde 2019 · anual`;
  $("strip-structeducmanuf").textContent =
    `manufactura ${fmt(SM.current.manuf_pair_pct, 0)}% educ.+manuf. · anual`;
  $("strip-singapore").textContent =
    `EWS ${fmt(MX.current.ews.cagr_pct, 1)}% vs ASEA ${fmt(MX.current.asea.cagr_pct, 1)}% CAGR`;
  $("strip-smdvvym").textContent =
    `SMDV ${fmt(RG.current.smdv.cagr_pct, 1)}% vs VYM ${fmt(RG.current.vym.cagr_pct, 1)}% CAGR`;

  const phy = PH.current, s19 = phy.since["2019"], s00 = phy.since["2000"];
  $("nur-intro").innerHTML =
    `Residencias del PCE por dentro, anual ${phy.asof} ` +
    `(hospitales precio/volumen ya salió en CCXIX y ` +
    `médicos en CCXXIII; el ` +
    `detalle trimestral no existe en FRED): el gasto ` +
    `en residencias ` +
    `es <strong>${fmt(phy.nurs_bn, 0)} miles de millones, ` +
    `${fmt(phy.nurs_pce_pct, 1)}% del PCE</strong>, y creció ` +
    `${signed(phy.nurs_yoy_pct, 1)}% en el año, con precio ` +
    `${signed(phy.price_yoy_pct, 1)}% y volumen ` +
    `${signed(phy.qty_yoy_pct, 1)}%. Desde 2019 el nominal ` +
    `multiplicó por ${fmt(s19.nominal_multiple, 2)}: el ` +
    `precio explica ${fmt(s19.price_share_log_pct, 0)}% de ` +
    `ese crecimiento y el volumen ` +
    `${fmt(s19.qty_share_log_pct, 0)}%. En hospitales, desde ` +
    `2019 el precio explica ` +
    `${fmt(phy.hosp_since["2019"].price_share_log_pct, 0)}%. ` +
    `La correlación de la inflación de residencias con SPY ` +
    `del año siguiente es ${fmt(phy.corr_forward_spy, 2)}.`;
  numbers("nur-numbers", [
    ["Precio desde 2019", fmt(s19.price_share_log_pct, 0) + "% del crecimiento", ""],
    ["Volumen desde 2019", fmt(s19.qty_share_log_pct, 0) + "%", ""],
    ["Precio i.a.", signed(phy.price_yoy_pct, 1) + "%", ""],
    ["Residencias en el PCE", fmt(phy.nurs_pce_pct, 1) + "%", ""],
  ]);
  function nursingRow(v) { return nearest(PH.scenario_grid, "price_yoy_pct", v); }
  function renderPhyScenario() {
    const r = nursingRow(Number($("nur-scenario").value));
    $("nur-scenario-out").textContent = fmt(r.price_yoy_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("nur-readout").textContent =
      `Precio de residencias al ${fmt(r.price_yoy_pct, 0)}% i.a. = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("nur-scenario").addEventListener("input", renderPhyScenario);
  $("nur-controls").addEventListener("submit", e => e.preventDefault());
  renderPhyScenario();
  $("nur-note").textContent = `1929 → ${phy.asof} · anual, % i.a.`;
  const phyChart = makeChart($("nur-chart"), $("nur-tip"), $("nur-chart-readout"), () => {
    const series = [];
    if ($("nur-show-nominal").checked) series.push({ label: "Nominal residencias", color: "#14532d",
      width: 2.2, data: PH.series.nominal, fmt: v => fmt(v, 1) + "%" });
    if ($("nur-show-price").checked) series.push({ label: "Precio residencias", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PH.series.price, fmt: v => fmt(v, 1) + "%" });
    if ($("nur-show-qty").checked) series.push({ label: "Volumen residencias", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PH.series.qty, fmt: v => fmt(v, 1) + "%" });
    if ($("nur-show-hospprice").checked) series.push({ label: "Precio hospitales", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PH.series.hospprice, fmt: v => fmt(v, 1) + "%" });
    return { dates: PH.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["nur-show-nominal", "nur-show-price",
   "nur-show-qty", "nur-show-hospprice"].forEach(id =>
    $(id).addEventListener("change", () => phyChart.draw()));
  phyChart.draw();
  $("nur-bucket-table").querySelector("tbody").innerHTML =
    PH.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("nur-era-table").querySelector("tbody").innerHTML =
    PH.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.nurs_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.price_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.qty_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.hosp_price_yoy_median_pct, 1)}%</td>` +
      `<td>${e.nurs_pce_median_pct === null ? "—" : fmt(e.nurs_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("nur-facts").textContent =
    `Hospitales+residencias suma ${fmt(phy.hospnurs_bn, 0)} miles de ` +
    `millones; residencias directo, ${fmt(phy.nursing_bn, 0)} ` +
    `(${fmt(phy.nursing_hospnurs_pct, 1)}% del par, ` +
    `${signed(phy.nursing_yoy_pct, 1)}% i.a.). Desde 2000 el nominal ` +
    `de residencias multiplicó por ${fmt(s00.nominal_multiple, 1)} con ` +
    `precio ${fmt(s00.price_share_log_pct, 0)}% y volumen ` +
    `${fmt(s00.qty_share_log_pct, 0)}% del crecimiento; en residencias ` +
    `el precio fue ${fmt(phy.hosp_since["2000"].price_share_log_pct, 0)}%. ` +
    `El precio de residencias tocó ${fmt(phy.price_max_pct, 1)}% i.a. en ` +
    `${phy.price_max_year} y el volumen cayó ${fmt(phy.qty_min_pct, 1)}% ` +
    `en ${phy.qty_min_year}. Hospitales está en CCXIX y médicos en CCXXIII. ` +
    `Código: macro/pce_nursing_price_volume.py.`;

  const shm = SM.current;
  $("sem-intro").innerHTML =
    `Estructuras por dentro, anual ${shm.asof} (educación ` +
    `ya fue contra salud en CLXXXVIII y oficina en ` +
    `CLXXXIV; manufactura contra comercial, minería, ` +
    `energía, alojamiento y salud: el par ` +
    `educación/manufactura es nuevo): manufactura es ` +
    `<strong>${fmt(shm.manuf_pair_pct, 0)}% de salud+` +
    `manufactura contra ${fmt(shm.educ_pair_pct, 0)}% de ` +
    `educación (ratio ${fmt(shm.ratio_manuf_educ, 1)}×, ` +
    `percentil ${fmt(shm.manuf_percentile, 0)} desde 1929)</strong>. ` +
    `El par es ${fmt(shm.pair_total_pct, 0)}% de las estructuras. ` +
    `I.a. manufactura ${signed(shm.manuf_yoy_pct, 1)}% y ` +
    `educación ${signed(shm.educ_yoy_pct, 1)}% en nominal, ` +
    `con el total ${signed(shm.total_yoy_pct, 1)}%. La ` +
    `correlación con SPY del año siguiente es ` +
    `${fmt(shm.corr_forward_spy, 2)}.`;
  numbers("sem-numbers", [
    ["Manufactura", fmt(shm.manuf_pair_pct, 0) + "% educ.+manuf.", ""],
    ["Educación", fmt(shm.educ_pair_pct, 0) + "% educ.+manuf.", ""],
    ["Par/estructuras", fmt(shm.pair_total_pct, 0) + "%", ""],
    ["Ratio manuf./educ.", fmt(shm.ratio_manuf_educ, 1) + "×", ""],
  ]);
  function educManufRow(v) { return nearest(SM.scenario_grid, "manuf_share_pct", v); }
  function renderShmScenario() {
    const r = educManufRow(Number($("sem-scenario").value));
    $("sem-scenario-out").textContent = fmt(r.manuf_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("sem-readout").textContent =
      `Manufactura al ${fmt(r.manuf_share_pct, 0)}% de educación+manufactura = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("sem-scenario").addEventListener("input", renderShmScenario);
  $("sem-controls").addEventListener("submit", e => e.preventDefault());
  renderShmScenario();
  $("sem-note").textContent = `1929 → ${shm.asof} · anual, % nominal`;
  const shmChart = makeChart($("sem-chart"), $("sem-tip"), $("sem-chart-readout"), () => {
    const series = [];
    if ($("sem-show-manuf").checked) series.push({ label: "Manufactura en el par", color: "#14532d",
      width: 2.2, data: SM.series.manuf, fmt: v => fmt(v, 1) + "%" });
    if ($("sem-show-educ").checked) series.push({ label: "Educación en el par", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SM.series.educ, fmt: v => fmt(v, 1) + "%" });
    if ($("sem-show-manuftotal").checked) series.push({ label: "Manufactura en estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SM.series.manuftotal, fmt: v => fmt(v, 1) + "%" });
    if ($("sem-show-pairtotal").checked) series.push({ label: "Par en estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SM.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SM.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["sem-show-manuf", "sem-show-educ",
   "sem-show-manuftotal", "sem-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => shmChart.draw()));
  shmChart.draw();
  $("sem-bucket-table").querySelector("tbody").innerHTML =
    SM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("sem-era-table").querySelector("tbody").innerHTML =
    SM.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.manuf_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.educ_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.manuf_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.educ_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 0)}%</td></tr>`).join("");
  $("sem-facts").textContent =
    `Manufactura ${fmt(shm.manuf_bn, 0)} miles de millones y ` +
    `educación ${fmt(shm.educ_bn, 0)}, sobre estructuras ` +
    `totales de ${fmt(shm.total_bn, 0)} (otras ` +
    `${fmt(shm.other_bn, 0)} con educación dentro, comercial y salud ` +
    `${fmt(shm.comm_bn, 0)}). La cuota de manufactura tocó ` +
    `${fmt(shm.manuf_max_pct, 0)}% del par en ${shm.manuf_max_year} ` +
    `y ${fmt(shm.manuf_min_pct, 0)}% en ${shm.manuf_min_year}. ` +
    `Educación contra salud está en CLXXXVIII y manufactura contra salud en CCXXIV. ` +
    `Código: macro/structures_education_manufacturing.py.`;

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

  const sgpRow = etfSection({
    data: MX, prefix: "sgp", a: "EWS", b: "ASEA",
    aKey: "ews", bKey: "asea", weightKey: "weight_ews_pct",
    aLabel: "EWS Singapur MSCI", bLabel: "ASEA Sudeste Asiático FTSE",
    intro: c =>
      `Singapur puro contra su región, desde ` +
      `${c.start.slice(0, 4)} y sin la crisis de 2008 en el común ` +
      `(pivote verificado: FLSG no existe en Yahoo, 404 y sin ` +
      `historia, así que no hay Franklin FTSE Singapore en EE. UU. ` +
      `y no se inventa; EWS es el único ETF USA puro de Singapur ` +
      `y ASEA queda de contraste regional declarado, con Singapur ` +
      `como mayor peso y no como único país; SPY contraste): EWS rindió ` +
      `<strong>${fmt(c.ews.multiple, 2)}×, CAGR ${fmt(c.ews.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.ews.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.ews.max_dd_monthly_pct, 0)}%; ASEA ${fmt(c.asea.multiple, 2)}× ` +
      `y ${fmt(c.asea.cagr_pct, 1)}% con vol ${fmt(c.asea.vol_pct, 0)}%; ` +
      `SPY (contraste) ${fmt(c.spy.cagr_pct, 1)}%. Corr. EWS-ASEA ` +
      `${fmt(c.corr_ews_asea, 2)}, betas a SPY ` +
      `${fmt(c.beta_ews_spy, 2)}/${fmt(c.beta_asea_spy, 2)}. ` +
      `Comisiones declaradas EWS 0,50% y ASEA 0,65%.`,
    numbers: c => [
      ["EWS CAGR", fmt(c.ews.cagr_pct, 1) + "%", cls(c.ews.cagr_pct)],
      ["ASEA CAGR", fmt(c.asea.cagr_pct, 1) + "%", cls(c.asea.cagr_pct)],
      ["Corr. EWS-ASEA", fmt(c.corr_ews_asea, 2), ""],
      ["DD mensual EWS", fmt(c.ews.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_ews_asea, 2)} mezclar reparte país y ` +
      `región, no divisa: bloque común sin GFC.`,
    facts: c =>
      `EWS en su propio bloque desde ${c.ews_own_start.slice(0, 7)}, con la ` +
      `GFC dentro: ${fmt(c.ews_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.ews_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.ews_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. Beta rodante EWS a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso EWS/ASEA a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución EWS ${fmt(c.ews_dist_yield_pct, 1)}% y ASEA ` +
      `${fmt(c.asea_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2019–2025 ` +
      `${fmt(c.ews_dist_growth_pct, 1)}% contra ${fmt(c.asea_dist_growth_pct, 1)}%. ` +
      `Código: strategies/singapore_ews_asea.py.`,
  });

  const smdvVymRow = etfSection({
    data: RG, prefix: "sdv", a: "SMDV", b: "VYM",
    aKey: "smdv", bKey: "vym", weightKey: "weight_smdv_pct",
    aLabel: "SMDV aristócratas small-cap", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de dividendo sin la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (SMDV nuevo en el repo, ` +
      `aristócratas de dividendo small-cap; REGL, el mid-cap, ya ` +
      `salió en CCXXVI; ` +
      `VYM ya era titular en CLXXXXVIII contra VIG, en CCII contra ` +
      `HDV, en CCVI contra SPYD, en CCX contra DIV, en CCXIV ` +
      `contra PEY, en CCXVIII contra FVD, en CCXXII contra RDVY ` +
      `y en CCXXVI contra REGL; SPY y SCHD de ` +
      `contraste, SCHD desde 2011 sin truncar el común: declarado): ` +
      `SMDV rindió ` +
      `<strong>${fmt(c.smdv.multiple, 2)}×, CAGR ${fmt(c.smdv.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.smdv.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.smdv.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_smdv_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. SMDV-VYM ${fmt(c.corr_smdv_vym, 2)}. Comisiones declaradas SMDV 0,40% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["SMDV CAGR", fmt(c.smdv.cagr_pct, 1) + "%", cls(c.smdv.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. SMDV-VYM", fmt(c.corr_smdv_vym, 2), ""],
      ["DD mensual SMDV", fmt(c.smdv.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_smdv_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común sin GFC.`,
    facts: c =>
      `SMDV en su propio bloque desde ${c.smdv_own_start.slice(0, 7)} ` +
      `coincide con el común; VYM propio desde ${c.vym_own_start.slice(0, 7)}, ` +
      `con la GFC dentro: CAGR ${fmt(c.vym_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.vym_own.max_dd_monthly_pct, 0)}%. ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `SMDV−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y SMDV ganó el ` +
      `${fmt(c.smdv_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución SMDV ` +
      `${fmt(c.smdv_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.smdv_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/dividend_smdv_vym.py.`,
  });

  window.FA_WAVE53 = { nursingRow, educManufRow,
                       sgpRow, smdvVymRow };
})();
