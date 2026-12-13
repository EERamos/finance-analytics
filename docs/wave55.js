"use strict";
/* Finance Analytics ola 55 — electricidad PCE precio contra
   volumen anual (CCXXXV, hospitales en CCXIX, médicos
   en CCXXIII, residencias en CCXXVII, dental en
   CCXXXI), estructuras educación contra energía
   anual (CCXXXVI, par nuevo), Indonesia EIDO contra
   ASEA (CCXXXVII, EIDO nuevo, ASEA titular en
   CCXXIX/CCXXXIII, contraste regional declarado;
   EWM Malasia contraste en CCXXV) y DHS contra VYM
   (CCXXXVIII, DHS nuevo, VYM titular en
   CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/CCXXII/
   CCXXVI/CCXXX/CCXXXIV, SCHD contraste, con GFC). Datos reales FRED/yfinance; escenarios =
   consulta de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave55.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PH = window.PCEEELEC_DATA,
        SM = window.STRUCTEDUCPOWER_DATA,
        MX = window.INDONESIA_DATA, RG = window.DHSVYM_DATA;
  if (!PH || !SM || !MX || !RG) {
    $("ele-intro").textContent = "No se pudieron cargar los datos de la ola 55. " +
      "Ejecuta macro/pce_electricity_price_volume.py, " +
      "macro/structures_education_power.py, " +
      "strategies/indonesia_eido_asea.py y " +
      "strategies/dividend_dhs_vym.py.";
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
  $("strip-pceelec").textContent =
    `precio ${fmt(PH.current.since["2019"].price_share_log_pct, 0)}% del crecimiento desde 2019 · anual`;
  $("strip-structeducpower").textContent =
    `energía ${fmt(SM.current.power_pair_pct, 0)}% educ.+energía · anual`;
  $("strip-indonesia").textContent =
    `EIDO ${fmt(MX.current.eido.cagr_pct, 1)}% vs ASEA ${fmt(MX.current.asea.cagr_pct, 1)}% CAGR`;
  $("strip-dhsvym").textContent =
    `DHS ${fmt(RG.current.dhs.cagr_pct, 1)}% vs VYM ${fmt(RG.current.vym.cagr_pct, 1)}% CAGR`;

  const ele = PH.current, s19 = ele.since["2019"], s00 = ele.since["2000"];
  $("ele-intro").innerHTML =
    `Electricidad del PCE por dentro, anual ${ele.asof} ` +
    `(hospitales precio/volumen ya salió en CCXIX, ` +
    `médicos en CCXXIII, residencias en CCXXVII y ` +
    `dental en CCXXXI; anual declarado): el gasto en ` +
    `electricidad es <strong>${fmt(ele.elec_bn, 0)} miles de millones, ` +
    `${fmt(ele.elec_pce_pct, 1)}% del PCE</strong>, y creció ` +
    `${signed(ele.elec_yoy_pct, 1)}% en el año, con precio ` +
    `${signed(ele.price_yoy_pct, 1)}% y volumen ` +
    `${signed(ele.qty_yoy_pct, 1)}%. Desde 2019 el nominal ` +
    `multiplicó por ${fmt(s19.nominal_multiple, 2)}: el ` +
    `precio explica ${fmt(s19.price_share_log_pct, 0)}% de ` +
    `ese crecimiento y el volumen ` +
    `${fmt(s19.qty_share_log_pct, 0)}%. En médicos, desde ` +
    `2019 el precio explica ` +
    `${fmt(ele.phys_since["2019"].price_share_log_pct, 0)}%. ` +
    `La correlación de la inflación eléctrica con SPY ` +
    `del año siguiente es ${fmt(ele.corr_forward_spy, 2)}.`;
  numbers("ele-numbers", [
    ["Precio desde 2019", fmt(s19.price_share_log_pct, 0) + "% del crecimiento", ""],
    ["Volumen desde 2019", fmt(s19.qty_share_log_pct, 0) + "%", ""],
    ["Precio i.a.", signed(ele.price_yoy_pct, 1) + "%", ""],
    ["Electricidad en el PCE", fmt(ele.elec_pce_pct, 1) + "%", ""],
  ]);
  function elecRow(v) { return nearest(PH.scenario_grid, "price_yoy_pct", v); }
  function renderEleScenario() {
    const r = elecRow(Number($("ele-scenario").value));
    $("ele-scenario-out").textContent = fmt(r.price_yoy_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("ele-readout").textContent =
      `Precio electricidad al ${fmt(r.price_yoy_pct, 0)}% i.a. = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("ele-scenario").addEventListener("input", renderEleScenario);
  $("ele-controls").addEventListener("submit", e => e.preventDefault());
  renderEleScenario();
  $("ele-note").textContent = `1929 → ${ele.asof} · anual, % i.a.`;
  const eleChart = makeChart($("ele-chart"), $("ele-tip"), $("ele-chart-readout"), () => {
    const series = [];
    if ($("ele-show-nominal").checked) series.push({ label: "Nominal eléctrico", color: "#14532d",
      width: 2.2, data: PH.series.nominal, fmt: v => fmt(v, 1) + "%" });
    if ($("ele-show-price").checked) series.push({ label: "Precio electricidad", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PH.series.price, fmt: v => fmt(v, 1) + "%" });
    if ($("ele-show-qty").checked) series.push({ label: "Volumen electricidad", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PH.series.qty, fmt: v => fmt(v, 1) + "%" });
    if ($("ele-show-dentprice").checked) series.push({ label: "Precio dental", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PH.series.dentprice, fmt: v => fmt(v, 1) + "%" });
    return { dates: PH.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["ele-show-nominal", "ele-show-price",
   "ele-show-qty", "ele-show-dentprice"].forEach(id =>
    $(id).addEventListener("change", () => eleChart.draw()));
  eleChart.draw();
  $("ele-bucket-table").querySelector("tbody").innerHTML =
    PH.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("ele-era-table").querySelector("tbody").innerHTML =
    PH.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.elec_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.price_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.qty_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.dent_price_yoy_median_pct, 1)}%</td>` +
      `<td>${e.elec_pce_median_pct === null ? "—" : fmt(e.elec_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("ele-facts").textContent =
    `La electricidad es ${fmt(ele.elec_util_pct, 1)}% de los suministros del hogar ` +
    `(${fmt(ele.util_bn, 0)} miles de millones; dental ` +
    `${fmt(ele.dent_bn, 0)} y médicos ${fmt(ele.phys_bn, 0)}). ` +
    `Desde 2000 el nominal eléctrico multiplicó por ` +
    `${fmt(s00.nominal_multiple, 1)} con precio ` +
    `${fmt(s00.price_share_log_pct, 0)}% y volumen ` +
    `${fmt(s00.qty_share_log_pct, 0)}% del crecimiento; en dental ` +
    `el precio fue ${fmt(ele.dent_since["2000"].price_share_log_pct, 0)}%. ` +
    `El precio eléctrico tocó ${fmt(ele.price_max_pct, 1)}% i.a. en ` +
    `${ele.price_max_year} y el volumen cayó ${fmt(ele.qty_min_pct, 1)}% ` +
    `en ${ele.qty_min_year}. Dental está en CCXXXI y residencias en CCXXVII. ` +
    `Código: macro/pce_electricity_price_volume.py.`;

  const sep = SM.current;
  $("sep-intro").innerHTML =
    `Estructuras por dentro, anual ${sep.asof} (educación ` +
    `ya fue contra salud en CLXXXVIII, oficina en ` +
    `CLXXXIV, manufactura en CCXXVIII y comercial en ` +
    `CCXXXII; energía contra comunicación, minería y ` +
    `manufactura: el par educación/energía es ` +
    `nuevo): energía es ` +
    `<strong>${fmt(sep.power_pair_pct, 0)}% de educación+` +
    `energía contra ${fmt(sep.educ_pair_pct, 0)}% de ` +
    `educación (ratio ${fmt(sep.ratio_power_educ, 1)}×, ` +
    `percentil ${fmt(sep.power_percentile, 0)} desde 1929)</strong>. ` +
    `El par es ${fmt(sep.pair_total_pct, 0)}% de las estructuras. ` +
    `I.a. energía ${signed(sep.power_yoy_pct, 1)}% y ` +
    `educación ${signed(sep.educ_yoy_pct, 1)}% en nominal, ` +
    `con el total ${signed(sep.total_yoy_pct, 1)}%. La ` +
    `correlación con SPY del año siguiente es ` +
    `${fmt(sep.corr_forward_spy, 2)}.`;
  numbers("sep-numbers", [
    ["Energía", fmt(sep.power_pair_pct, 0) + "% educ.+energía", ""],
    ["Educación", fmt(sep.educ_pair_pct, 0) + "% educ.+energía", ""],
    ["Par/estructuras", fmt(sep.pair_total_pct, 0) + "%", ""],
    ["Ratio energía/educ.", fmt(sep.ratio_power_educ, 1) + "×", ""],
  ]);
  function educPowerRow(v) { return nearest(SM.scenario_grid, "power_share_pct", v); }
  function renderSepScenario() {
    const r = educPowerRow(Number($("sep-scenario").value));
    $("sep-scenario-out").textContent = fmt(r.power_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("sep-readout").textContent =
      `Energía al ${fmt(r.power_share_pct, 0)}% de educación+energía = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("sep-scenario").addEventListener("input", renderSepScenario);
  $("sep-controls").addEventListener("submit", e => e.preventDefault());
  renderSepScenario();
  $("sep-note").textContent = `1929 → ${sep.asof} · anual, % nominal`;
  const sepChart = makeChart($("sep-chart"), $("sep-tip"), $("sep-chart-readout"), () => {
    const series = [];
    if ($("sep-show-power").checked) series.push({ label: "Energía en el par", color: "#14532d",
      width: 2.2, data: SM.series.power, fmt: v => fmt(v, 1) + "%" });
    if ($("sep-show-educ").checked) series.push({ label: "Educación en el par", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SM.series.educ, fmt: v => fmt(v, 1) + "%" });
    if ($("sep-show-powertotal").checked) series.push({ label: "Energía en estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SM.series.powertotal, fmt: v => fmt(v, 1) + "%" });
    if ($("sep-show-pairtotal").checked) series.push({ label: "Par en estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SM.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SM.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["sep-show-power", "sep-show-educ",
   "sep-show-powertotal", "sep-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => sepChart.draw()));
  sepChart.draw();
  $("sep-bucket-table").querySelector("tbody").innerHTML =
    SM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("sep-era-table").querySelector("tbody").innerHTML =
    SM.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.power_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.educ_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.power_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.educ_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 0)}%</td></tr>`).join("");
  $("sep-facts").textContent =
    `Energía ${fmt(sep.power_bn, 0)} miles de millones y ` +
    `educación ${fmt(sep.educ_bn, 0)}, sobre estructuras ` +
    `totales de ${fmt(sep.total_bn, 0)} (otras ` +
    `${fmt(sep.other_bn, 0)} con educación dentro, energía y ` +
    `comunicación ${fmt(sep.parent_bn, 0)} de contexto). La cuota de energía tocó ` +
    `${fmt(sep.power_max_pct, 0)}% del par en ${sep.power_max_year} ` +
    `y ${fmt(sep.power_min_pct, 0)}% en ${sep.power_min_year}. ` +
    `Educación contra comercial está en CCXXXII. ` +
    `Código: macro/structures_education_power.py.`;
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

  const idoRow = etfSection({
    data: MX, prefix: "ido", a: "EIDO", b: "ASEA",
    aKey: "eido", bKey: "asea", weightKey: "weight_eido_pct",
    aLabel: "EIDO Indonesia MSCI", bLabel: "ASEA Sudeste Asiático FTSE",
    intro: c =>
      `Indonesia puro contra su región, desde ` +
      `${c.start.slice(0, 4)} y sin la crisis de 2008 en el común ` +
      `(EIDO nuevo en el repo desde 2010, también sin GFC en ` +
      `su bloque propio; EWM Malasia ya fue contraste en CCXXV; ` +
      `ASEA ya era titular en CCXXIX contra EWS y en CCXXXIII contra THD y ` +
      `queda de contraste regional declarado, con Indonesia como ` +
      `un país de varios y no el único; SPY contraste): EIDO rindió ` +
      `<strong>${fmt(c.eido.multiple, 2)}×, CAGR ${fmt(c.eido.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.eido.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.eido.max_dd_monthly_pct, 0)}%; ASEA ${fmt(c.asea.multiple, 2)}× ` +
      `y ${fmt(c.asea.cagr_pct, 1)}% con vol ${fmt(c.asea.vol_pct, 0)}%; ` +
      `SPY (contraste) ${fmt(c.spy.cagr_pct, 1)}%. Corr. EIDO-ASEA ` +
      `${fmt(c.corr_eido_asea, 2)}, betas a SPY ` +
      `${fmt(c.beta_eido_spy, 2)}/${fmt(c.beta_asea_spy, 2)}. ` +
      `Comisiones declaradas EIDO 0,59% y ASEA 0,65%.`,
    numbers: c => [
      ["EIDO CAGR", fmt(c.eido.cagr_pct, 1) + "%", cls(c.eido.cagr_pct)],
      ["ASEA CAGR", fmt(c.asea.cagr_pct, 1) + "%", cls(c.asea.cagr_pct)],
      ["Corr. EIDO-ASEA", fmt(c.corr_eido_asea, 2), ""],
      ["DD mensual EIDO", fmt(c.eido.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_eido_asea, 2)} mezclar reparte país y ` +
      `región, no divisa: bloque común sin GFC.`,
    facts: c =>
      `EIDO en su propio bloque desde ${c.eido_own_start.slice(0, 7)}, sin la ` +
      `GFC dentro (nace en 2010): ${fmt(c.eido_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.eido_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.eido_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. Beta rodante EIDO a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso EIDO/ASEA a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución EIDO ${fmt(c.eido_dist_yield_pct, 1)}% y ASEA ` +
      `${fmt(c.asea_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2019–2025 ` +
      `${fmt(c.eido_dist_growth_pct, 1)}% contra ${fmt(c.asea_dist_growth_pct, 1)}%. ` +
      `Código: strategies/indonesia_eido_asea.py.`,
  });

  const dhsVymRow = etfSection({
    data: RG, prefix: "dhs", a: "DHS", b: "VYM",
    aKey: "dhs", bKey: "vym", weightKey: "weight_dhs_pct",
    aLabel: "DHS alto dividendo WisdomTree", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de dividendo con la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (DHS nuevo en el repo, ` +
      `alto dividendo WisdomTree desde 2006; ` +
      `VYM ya era titular en CLXXXXVIII contra VIG, en CCII contra ` +
      `HDV, en CCVI contra SPYD, en CCX contra DIV, en CCXIV ` +
      `contra PEY, en CCXVIII contra FVD, en CCXXII contra RDVY, ` +
      `en CCXXVI contra REGL, en CCXXX contra SMDV y en CCXXXIV contra SDOG; SPY y SCHD de ` +
      `contraste, SCHD desde 2011 sin truncar el común: declarado): ` +
      `DHS rindió ` +
      `<strong>${fmt(c.dhs.multiple, 2)}×, CAGR ${fmt(c.dhs.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.dhs.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.dhs.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_dhs_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. DHS-VYM ${fmt(c.corr_dhs_vym, 2)}. Comisiones declaradas DHS 0,38% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["DHS CAGR", fmt(c.dhs.cagr_pct, 1) + "%", cls(c.dhs.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. DHS-VYM", fmt(c.corr_dhs_vym, 2), ""],
      ["DD mensual DHS", fmt(c.dhs.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_dhs_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común con GFC.`,
    facts: c =>
      `DHS en su propio bloque desde ${c.dhs_own_start.slice(0, 7)}, ` +
      `con la GFC dentro: CAGR ${fmt(c.dhs_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.dhs_own.max_dd_monthly_pct, 0)}%; VYM propio desde ${c.vym_own_start.slice(0, 7)}, ` +
      `con la GFC dentro: CAGR ${fmt(c.vym_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.vym_own.max_dd_monthly_pct, 0)}%. ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `DHS−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y DHS ganó el ` +
      `${fmt(c.dhs_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución DHS ` +
      `${fmt(c.dhs_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.dhs_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/dividend_dhs_vym.py.`,
  });

  window.FA_WAVE55 = { elecRow, educPowerRow,
                       idoRow, dhsVymRow };
})();
