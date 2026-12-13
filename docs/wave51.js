"use strict";
/* Finance Analytics ola 51 — hospitales PCE precio
   contra volumen anual (CCXIX, nominal en CLXXI),
   estructuras alojamiento contra manufactura anual
   (CCXX, pivote: comercial/manufactura ya en
   CLXIV/CCVIII), Taiwán EWT contra FLTW (CCXXI, EWJ
   contraste regional) y RDVY contra VYM (CCXXII,
   RDVY nuevo, VYM titular en CLXXXXVIII/CCII/CCVI/
   CCX/CCXIV/CCXVIII, SCHD contraste, común sin GFC).
   Datos reales FRED/yfinance; escenarios = consulta
   de tabla o mezcla histórica etiquetada. Validado
   en tests/validate_wave51.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const HO = window.PCEHOSPITALS_DATA,
        LM = window.STRUCTLODGMANUF_DATA,
        TW = window.TAIWAN_DATA, RV = window.RDVYVYM_DATA;
  if (!HO || !LM || !TW || !RV) {
    $("hos-intro").textContent = "No se pudieron cargar los datos de la ola 51. " +
      "Ejecuta macro/pce_hospitals_price_volume.py, " +
      "macro/structures_lodging_manufacturing.py, " +
      "strategies/taiwan_ewt_fltw.py y " +
      "strategies/dividend_rdvy_vym.py.";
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
  $("strip-pcehospitals").textContent =
    `precio ${fmt(HO.current.since["2019"].price_share_log_pct, 0)}% del crecimiento desde 2019 · anual`;
  $("strip-structlodgmanuf").textContent =
    `manufactura ${fmt(LM.current.manuf_pair_pct, 0)}% aloj.+manuf. · anual`;
  $("strip-taiwan").textContent =
    `EWT ${fmt(TW.current.ewt.cagr_pct, 1)}% vs FLTW ${fmt(TW.current.fltw.cagr_pct, 1)}% CAGR`;
  $("strip-rdvyvym").textContent =
    `RDVY ${fmt(RV.current.rdvy.cagr_pct, 1)}% vs VYM ${fmt(RV.current.vym.cagr_pct, 1)}% CAGR`;

  const ho = HO.current, s19 = ho.since["2019"], s00 = ho.since["2000"];
  $("hos-intro").innerHTML =
    `Hospitales del PCE por dentro, anual ${ho.asof} ` +
    `(hospitales contra médicos en nominal ya salió en ` +
    `CLXXI y el seguro neto en CCXV; el detalle ` +
    `trimestral no existe en FRED): el gasto hospitalario ` +
    `es <strong>${fmt(ho.hosp_bn, 0)} miles de millones, ` +
    `${fmt(ho.hosp_pce_pct, 1)}% del PCE</strong>, y creció ` +
    `${signed(ho.hosp_yoy_pct, 1)}% en el año, con precio ` +
    `${signed(ho.price_yoy_pct, 1)}% y volumen ` +
    `${signed(ho.qty_yoy_pct, 1)}%. Desde 2019 el nominal ` +
    `multiplicó por ${fmt(s19.nominal_multiple, 2)}: el ` +
    `precio explica ${fmt(s19.price_share_log_pct, 0)}% de ` +
    `ese crecimiento y el volumen ` +
    `${fmt(s19.qty_share_log_pct, 0)}%. En médicos, desde ` +
    `2019 el precio solo explica ` +
    `${fmt(ho.phys_since["2019"].price_share_log_pct, 0)}%. ` +
    `La correlación de la inflación hospitalaria con SPY ` +
    `del año siguiente es ${fmt(ho.corr_forward_spy, 2)}.`;
  numbers("hos-numbers", [
    ["Precio desde 2019", fmt(s19.price_share_log_pct, 0) + "% del crecimiento", ""],
    ["Volumen desde 2019", fmt(s19.qty_share_log_pct, 0) + "%", ""],
    ["Precio i.a.", signed(ho.price_yoy_pct, 1) + "%", ""],
    ["Hospitales en el PCE", fmt(ho.hosp_pce_pct, 1) + "%", ""],
  ]);
  function hospitalsRow(v) { return nearest(HO.scenario_grid, "price_yoy_pct", v); }
  function renderHoScenario() {
    const r = hospitalsRow(Number($("hos-scenario").value));
    $("hos-scenario-out").textContent = fmt(r.price_yoy_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("hos-readout").textContent =
      `Precio hospitalario al ${fmt(r.price_yoy_pct, 0)}% i.a. = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("hos-scenario").addEventListener("input", renderHoScenario);
  $("hos-controls").addEventListener("submit", e => e.preventDefault());
  renderHoScenario();
  $("hos-note").textContent = `1929 → ${ho.asof} · anual, % i.a.`;
  const hoChart = makeChart($("hos-chart"), $("hos-tip"), $("hos-chart-readout"), () => {
    const series = [];
    if ($("hos-show-nominal").checked) series.push({ label: "Nominal hospitales", color: "#14532d",
      width: 2.2, data: HO.series.nominal, fmt: v => fmt(v, 1) + "%" });
    if ($("hos-show-price").checked) series.push({ label: "Precio hospitales", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: HO.series.price, fmt: v => fmt(v, 1) + "%" });
    if ($("hos-show-qty").checked) series.push({ label: "Volumen hospitales", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: HO.series.qty, fmt: v => fmt(v, 1) + "%" });
    if ($("hos-show-physprice").checked) series.push({ label: "Precio médicos", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: HO.series.physprice, fmt: v => fmt(v, 1) + "%" });
    return { dates: HO.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["hos-show-nominal", "hos-show-price",
   "hos-show-qty", "hos-show-physprice"].forEach(id =>
    $(id).addEventListener("change", () => hoChart.draw()));
  hoChart.draw();
  $("hos-bucket-table").querySelector("tbody").innerHTML =
    HO.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("hos-era-table").querySelector("tbody").innerHTML =
    HO.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.hosp_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.price_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.qty_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.phys_price_yoy_median_pct, 1)}%</td>` +
      `<td>${e.hosp_pce_median_pct === null ? "—" : fmt(e.hosp_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("hos-facts").textContent =
    `Hospitales+residencias suma ${fmt(ho.hospnurs_bn, 0)} miles de ` +
    `millones; residencias, el residuo, ${fmt(ho.nursing_bn, 0)} ` +
    `(${fmt(ho.nursing_hospnurs_pct, 1)}% del par, ` +
    `${signed(ho.nursing_yoy_pct, 1)}% i.a.). Desde 2000 el nominal ` +
    `hospitalario multiplicó por ${fmt(s00.nominal_multiple, 1)} con ` +
    `precio ${fmt(s00.price_share_log_pct, 0)}% y volumen ` +
    `${fmt(s00.qty_share_log_pct, 0)}% del crecimiento; en médicos ` +
    `el precio fue ${fmt(ho.phys_since["2000"].price_share_log_pct, 0)}%. ` +
    `El precio hospitalario tocó ${fmt(ho.price_max_pct, 1)}% i.a. en ` +
    `${ho.price_max_year} y el volumen cayó ${fmt(ho.qty_min_pct, 1)}% ` +
    `en ${ho.qty_min_year}. Hospitales contra médicos está en CLXXI. ` +
    `Código: macro/pce_hospitals_price_volume.py.`;

  const lm = LM.current;
  $("ldm-intro").innerHTML =
    `Estructuras por dentro, anual ${lm.asof} (pivote ` +
    `declarado: comercial contra manufactura ya salió en ` +
    `CLXIV y CCVIII, así que el par es alojamiento contra ` +
    `manufactura; alojamiento ya fue contra oficina en ` +
    `CLXXXIV y contra salud en CLXXXXVI): manufactura es ` +
    `<strong>${fmt(lm.manuf_pair_pct, 0)}% de alojamiento+` +
    `manufactura contra ${fmt(lm.lodging_pair_pct, 0)}% de ` +
    `alojamiento (ratio ${fmt(lm.ratio_manuf_lodging, 1)}×, ` +
    `percentil ${fmt(lm.manuf_percentile, 0)} desde 1929)</strong>. ` +
    `El par es ${fmt(lm.pair_total_pct, 0)}% de las estructuras. ` +
    `I.a. manufactura ${signed(lm.manuf_yoy_pct, 1)}% y ` +
    `alojamiento ${signed(lm.lodging_yoy_pct, 1)}% en nominal, ` +
    `con el total ${signed(lm.total_yoy_pct, 1)}%. La ` +
    `correlación con SPY del año siguiente es ` +
    `${fmt(lm.corr_forward_spy, 2)}.`;
  numbers("ldm-numbers", [
    ["Manufactura", fmt(lm.manuf_pair_pct, 0) + "% aloj.+manuf.", ""],
    ["Alojamiento", fmt(lm.lodging_pair_pct, 0) + "% aloj.+manuf.", ""],
    ["Par/estructuras", fmt(lm.pair_total_pct, 0) + "%", ""],
    ["Ratio manuf./aloj.", fmt(lm.ratio_manuf_lodging, 1) + "×", ""],
  ]);
  function lodgingManufRow(v) { return nearest(LM.scenario_grid, "manuf_share_pct", v); }
  function renderLmScenario() {
    const r = lodgingManufRow(Number($("ldm-scenario").value));
    $("ldm-scenario-out").textContent = fmt(r.manuf_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("ldm-readout").textContent =
      `Manufactura al ${fmt(r.manuf_share_pct, 0)}% de alojamiento+manufactura = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("ldm-scenario").addEventListener("input", renderLmScenario);
  $("ldm-controls").addEventListener("submit", e => e.preventDefault());
  renderLmScenario();
  $("ldm-note").textContent = `1929 → ${lm.asof} · anual, % nominal`;
  const lmChart = makeChart($("ldm-chart"), $("ldm-tip"), $("ldm-chart-readout"), () => {
    const series = [];
    if ($("ldm-show-manuf").checked) series.push({ label: "Manufactura en el par", color: "#14532d",
      width: 2.2, data: LM.series.manuf, fmt: v => fmt(v, 1) + "%" });
    if ($("ldm-show-lodging").checked) series.push({ label: "Alojamiento en el par", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: LM.series.lodging, fmt: v => fmt(v, 1) + "%" });
    if ($("ldm-show-manuftotal").checked) series.push({ label: "Manufactura en estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: LM.series.manuftotal, fmt: v => fmt(v, 1) + "%" });
    if ($("ldm-show-pairtotal").checked) series.push({ label: "Par en estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: LM.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: LM.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["ldm-show-manuf", "ldm-show-lodging",
   "ldm-show-manuftotal", "ldm-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => lmChart.draw()));
  lmChart.draw();
  $("ldm-bucket-table").querySelector("tbody").innerHTML =
    LM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("ldm-era-table").querySelector("tbody").innerHTML =
    LM.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.manuf_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.lodging_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.manuf_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.lodging_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 0)}%</td></tr>`).join("");
  $("ldm-facts").textContent =
    `Manufactura ${fmt(lm.manuf_bn, 0)} miles de millones y ` +
    `alojamiento ${fmt(lm.lodging_bn, 0)}, sobre estructuras ` +
    `totales de ${fmt(lm.total_bn, 0)} (comercial y salud ` +
    `${fmt(lm.comm_bn, 0)}, otras ${fmt(lm.other_bn, 0)} con el ` +
    `alojamiento dentro). La cuota de manufactura tocó ` +
    `${fmt(lm.manuf_max_pct, 0)}% del par en ${lm.manuf_max_year} ` +
    `y ${fmt(lm.manuf_min_pct, 0)}% en ${lm.manuf_min_year}. ` +
    `Comercial contra manufactura está en CLXIV/CCVIII. ` +
    `Código: macro/structures_lodging_manufacturing.py.`;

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

  const taiRow = etfSection({
    data: TW, prefix: "tai", a: "EWT", b: "FLTW",
    aKey: "ewt", bKey: "fltw", weightKey: "weight_ewt_pct",
    aLabel: "EWT Taiwán MSCI", bLabel: "FLTW Taiwán FTSE",
    intro: c =>
      `Taiwán sin cubrir en dos fondos, desde ` +
      `${c.start.slice(0, 4)} y sin la crisis de 2008 en el común ` +
      `(mismo país, MSCI contra FTSE, comisión distinta; ` +
      `EWJ queda de contraste regional desde 1996 sin ` +
      `truncar el común y ya era titular en CCI; SPY ` +
      `contraste): EWT rindió ` +
      `<strong>${fmt(c.ewt.multiple, 2)}×, CAGR ${fmt(c.ewt.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.ewt.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.ewt.max_dd_monthly_pct, 0)}%; FLTW ${fmt(c.fltw.multiple, 2)}× ` +
      `y ${fmt(c.fltw.cagr_pct, 1)}% con vol ${fmt(c.fltw.vol_pct, 0)}%; ` +
      `SPY (contraste) ${fmt(c.spy.cagr_pct, 1)}%. Corr. EWT-FLTW ` +
      `${fmt(c.corr_ewt_fltw, 2)}, betas a SPY ` +
      `${fmt(c.beta_ewt_spy, 2)}/${fmt(c.beta_fltw_spy, 2)}. ` +
      `Comisiones declaradas EWT 0,59% y FLTW 0,19%.`,
    numbers: c => [
      ["EWT CAGR", fmt(c.ewt.cagr_pct, 1) + "%", cls(c.ewt.cagr_pct)],
      ["FLTW CAGR", fmt(c.fltw.cagr_pct, 1) + "%", cls(c.fltw.cagr_pct)],
      ["Corr. EWT-FLTW", fmt(c.corr_ewt_fltw, 2), ""],
      ["DD mensual EWT", fmt(c.ewt.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_ewt_fltw, 2)} mezclar reparte índice y ` +
      `comisión, no país ni divisa: bloque común sin GFC.`,
    facts: c =>
      `EWT en su propio bloque desde ${c.ewt_own_start.slice(0, 7)}, con la ` +
      `GFC dentro: ${fmt(c.ewt_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.ewt_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.ewt_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. EWJ contraste regional desde ` +
      `${c.ewj_start.slice(0, 7)} en su propio bloque. Beta rodante EWT a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso EWT/FLTW a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución EWT ${fmt(c.ewt_dist_yield_pct, 1)}% y FLTW ` +
      `${fmt(c.fltw_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2019–2025 ` +
      `${fmt(c.ewt_dist_growth_pct, 1)}% contra ${fmt(c.fltw_dist_growth_pct, 1)}%. ` +
      `Código: strategies/taiwan_ewt_fltw.py.`,
  });

  const rdvyVymRow = etfSection({
    data: RV, prefix: "rdv", a: "RDVY", b: "VYM",
    aKey: "rdvy", bKey: "vym", weightKey: "weight_rdvy_pct",
    aLabel: "RDVY dividendo creciente", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de dividendo sin la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (RDVY nuevo en el repo, ` +
      `dividendo que crece con payout contenido; ` +
      `VYM ya era titular en CLXXXXVIII contra VIG, en CCII contra ` +
      `HDV, en CCVI contra SPYD, en CCX contra DIV, en CCXIV ` +
      `contra PEY y en CCXVIII contra FVD; SPY y SCHD de ` +
      `contraste, SCHD desde 2011 sin truncar el común: declarado): ` +
      `RDVY rindió ` +
      `<strong>${fmt(c.rdvy.multiple, 2)}×, CAGR ${fmt(c.rdvy.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.rdvy.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.rdvy.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_rdvy_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. RDVY-VYM ${fmt(c.corr_rdvy_vym, 2)}. Comisiones declaradas RDVY 0,47% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["RDVY CAGR", fmt(c.rdvy.cagr_pct, 1) + "%", cls(c.rdvy.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. RDVY-VYM", fmt(c.corr_rdvy_vym, 2), ""],
      ["DD mensual RDVY", fmt(c.rdvy.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_rdvy_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común sin GFC.`,
    facts: c =>
      `RDVY en su propio bloque desde ${c.rdvy_own_start.slice(0, 7)} ` +
      `coincide con el común; VYM propio desde ${c.vym_own_start.slice(0, 7)}, ` +
      `con la GFC dentro: CAGR ${fmt(c.vym_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.vym_own.max_dd_monthly_pct, 0)}%. ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `RDVY−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y RDVY ganó el ` +
      `${fmt(c.rdvy_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución RDVY ` +
      `${fmt(c.rdvy_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.rdvy_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/dividend_rdvy_vym.py.`,
  });

  window.FA_WAVE51 = { hospitalsRow, lodgingManufRow,
                       taiRow, rdvyVymRow };
})();
