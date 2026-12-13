"use strict";
/* Finance Analytics ola 49 — educación PCE por
   dentro anual (CCXI, detalle trimestral inexistente
   en FRED: pivote declarado), estructuras minería
   contra manufactura anual (CCXII, minería contra
   energía en CLXXVI y manufactura/comercial en
   CLXIV/CCVIII: par nuevo declarado), Australia
   EWA contra FLAU (CCXIII, pivote: FLAX es Asia ex
   Japan, no Australia; FLAX contraste regional) y
   PEY contra VYM (CCXIV, PEY nuevo, VYM titular en
   CLXXXXVIII/CCII/CCVI/CCX, SCHD contraste
   declarado, común con GFC). Datos reales
   FRED/yfinance; escenarios = consulta de tabla o
   mezcla histórica etiquetada. Validado en
   tests/validate_wave49.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PC = window.PCEEDU_DATA, SM = window.STRUCTMININGMANUF_DATA,
        UK = window.AUSTRALIA_DATA, DV = window.PEYVYM_DATA;
  if (!PC || !SM || !UK || !DV) {
    $("ped-intro").textContent = "No se pudieron cargar los datos de la ola 49. " +
      "Ejecuta macro/pce_education_detail.py, " +
      "macro/structures_mining_manufacturing.py, " +
      "strategies/australia_ewa_flau.py y " +
      "strategies/high_dividend_pey_vym.py.";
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
  $("strip-pceedu").textContent =
    `superior ${fmt(PC.current.higher_edu_pct, 1)}% educación · anual`;
  $("strip-structminingmanuf").textContent =
    `minería ${fmt(SM.current.mining_pair_pct, 1)}% minería+manuf. · anual`;
  $("strip-australia").textContent =
    `EWA ${fmt(UK.current.ewa.cagr_pct, 1)}% vs FLAU ${fmt(UK.current.flau.cagr_pct, 1)}% CAGR`;
  $("strip-peyvym").textContent =
    `PEY ${fmt(DV.current.pey.cagr_pct, 1)}% vs VYM ${fmt(DV.current.vym.cagr_pct, 1)}% CAGR`;

  const pc = PC.current;
  $("ped-intro").innerHTML =
    `Educación del PCE por dentro, anual ${pc.asof} ` +
    `(el detalle trimestral no existe en FRED; educación ya ` +
    `salió en CLXXXXI como cuota de otros servicios): la ` +
    `educación superior es <strong>${fmt(pc.higher_edu_pct, 1)}% ` +
    `del rubro</strong> (percentil ${fmt(pc.higher_percentile, 0)} ` +
    `desde 1929), las escuelas comerciales y vocacionales ` +
    `${fmt(pc.vocational_edu_pct, 1)}% y guardería, primaria y ` +
    `secundaria ${fmt(pc.nursery_edu_pct, 1)}%. El rubro entero es ` +
    `${fmt(pc.edu_other_pct, 1)}% de otros servicios y ` +
    `${fmt(pc.edu_pce_pct, 1)}% del PCE. I.a. guardería/primaria/` +
    `secundaria ${signed(pc.nursery_yoy_pct, 1)}%, vocacional ` +
    `${signed(pc.vocational_yoy_pct, 1)}% y superior ` +
    `${signed(pc.higher_yoy_pct, 1)}% en nominal. La correlación ` +
    `con SPY del año siguiente es ${fmt(pc.corr_forward_spy, 2)}.`;
  numbers("ped-numbers", [
    ["Educación superior", fmt(pc.higher_edu_pct, 1) + "%", ""],
    ["Vocacional", fmt(pc.vocational_edu_pct, 1) + "%", ""],
    ["Guardería/prim./sec.", fmt(pc.nursery_edu_pct, 1) + "%", ""],
    ["Educación en el PCE", fmt(pc.edu_pce_pct, 1) + "%", ""],
  ]);
  function pceEduRow(v) { return nearest(PC.scenario_grid, "higher_share_pct", v); }
  function renderPcScenario() {
    const r = pceEduRow(Number($("ped-scenario").value));
    $("ped-scenario-out").textContent = fmt(r.higher_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("ped-readout").textContent =
      `Superior al ${fmt(r.higher_share_pct, 0)}% de educación = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("ped-scenario").addEventListener("input", renderPcScenario);
  $("ped-controls").addEventListener("submit", e => e.preventDefault());
  renderPcScenario();
  $("ped-note").textContent = `1929 → ${pc.asof} · anual, % nominal`;
  const pcChart = makeChart($("ped-chart"), $("ped-tip"), $("ped-chart-readout"), () => {
    const series = [];
    if ($("ped-show-higher").checked) series.push({ label: "Educación superior", color: "#14532d",
      width: 2.2, data: PC.series.higher, fmt: v => fmt(v, 1) + "%" });
    if ($("ped-show-vocational").checked) series.push({ label: "Comercial y vocacional", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PC.series.vocational, fmt: v => fmt(v, 1) + "%" });
    if ($("ped-show-nursery").checked) series.push({ label: "Guardería/primaria/secundaria", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PC.series.nursery, fmt: v => fmt(v, 1) + "%" });
    if ($("ped-show-eduother").checked) series.push({ label: "Educación en otros servicios", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PC.series.eduother, fmt: v => fmt(v, 1) + "%" });
    return { dates: PC.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["ped-show-higher", "ped-show-vocational", "ped-show-nursery",
   "ped-show-eduother"].forEach(id =>
    $(id).addEventListener("change", () => pcChart.draw()));
  pcChart.draw();
  $("ped-bucket-table").querySelector("tbody").innerHTML =
    PC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("ped-era-table").querySelector("tbody").innerHTML =
    PC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.higher_edu_median_pct, 1)}%</td>` +
      `<td>${fmt(e.vocational_edu_median_pct, 1)}%</td>` +
      `<td>${fmt(e.nursery_edu_median_pct, 1)}%</td>` +
      `<td>${fmt(e.edu_other_median_pct, 1)}%</td>` +
      `<td>${e.edu_pce_median_pct === null ? "—" : fmt(e.edu_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("ped-facts").textContent =
    `El rubro suma ${fmt(pc.edu_bn, 0)} miles de millones: superior ` +
    `${fmt(pc.higher_bn, 0)}, vocacional ${fmt(pc.vocational_bn, 0)} y ` +
    `guardería/primaria/secundaria ${fmt(pc.nursery_bn, 0)} (ratio ` +
    `superior/guardería-primaria-secundaria ${fmt(pc.ratio_higher_nursery, 2)}×). ` +
    `La cuota superior tocó ${fmt(pc.higher_max_pct, 1)}% en ` +
    `${pc.higher_max_year}; la vocacional llegó a ` +
    `${fmt(pc.vocational_max_pct, 1)}% en ${pc.vocational_max_year}. ` +
    `Educación ya salió en CLXXXXI como cuota de otros servicios. ` +
    `Código: macro/pce_education_detail.py.`;

  const sm = SM.current;
  $("smm-intro").innerHTML =
    `Estructuras por dentro, anual ${sm.asof} (minería ya fue ` +
    `contra energía trimestral en CLXXVI y manufactura contra ` +
    `comercial en CLXIV/CCVIII; el par directo minería/` +
    `manufactura anual desde 1929 es nuevo, declarado): minería ` +
    `es <strong>${fmt(sm.mining_pair_pct, 0)}% de minería+` +
    `manufactura contra ${fmt(sm.manuf_pair_pct, 0)}% de ` +
    `manufactura (ratio ${fmt(sm.ratio_manuf_mining, 2)}×, ` +
    `percentil ${fmt(sm.mining_percentile, 0)} desde 1929)</strong>. ` +
    `El par es ${fmt(sm.pair_total_pct, 0)}% de las estructuras. ` +
    `I.a. manufactura ${signed(sm.manuf_yoy_pct, 1)}% y minería ` +
    `${signed(sm.mining_yoy_pct, 1)}% en nominal, con el total ` +
    `${signed(sm.total_yoy_pct, 1)}%. La correlación con SPY del ` +
    `año siguiente es ${fmt(sm.corr_forward_spy, 2)}.`;
  numbers("smm-numbers", [
    ["Minería", fmt(sm.mining_pair_pct, 0) + "% minería+manuf.", ""],
    ["Manufactura", fmt(sm.manuf_pair_pct, 0) + "% minería+manuf.", ""],
    ["Par/estructuras", fmt(sm.pair_total_pct, 0) + "%", ""],
    ["Ratio manuf./minería", fmt(sm.ratio_manuf_mining, 2) + "×", ""],
  ]);
  function structMiningManufRow(v) { return nearest(SM.scenario_grid, "mining_share_pct", v); }
  function renderSmScenario() {
    const r = structMiningManufRow(Number($("smm-scenario").value));
    $("smm-scenario-out").textContent = fmt(r.mining_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("smm-readout").textContent =
      `Minería al ${fmt(r.mining_share_pct, 0)}% de minería+manufactura = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("smm-scenario").addEventListener("input", renderSmScenario);
  $("smm-controls").addEventListener("submit", e => e.preventDefault());
  renderSmScenario();
  $("smm-note").textContent = `1929 → ${sm.asof} · anual, % de minería+manufactura nominal`;
  const smChart = makeChart($("smm-chart"), $("smm-tip"), $("smm-chart-readout"), () => {
    const series = [];
    if ($("smm-show-mining").checked) series.push({ label: "Minería", color: "#14532d",
      width: 2.2, data: SM.series.mining, fmt: v => fmt(v, 1) + "%" });
    if ($("smm-show-manuf").checked) series.push({ label: "Manufactura", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SM.series.manuf, fmt: v => fmt(v, 1) + "%" });
    if ($("smm-show-miningtotal").checked) series.push({ label: "Minería/estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SM.series.miningtotal, fmt: v => fmt(v, 1) + "%" });
    if ($("smm-show-pairtotal").checked) series.push({ label: "Par/estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SM.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SM.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["smm-show-mining", "smm-show-manuf", "smm-show-miningtotal",
   "smm-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => smChart.draw()));
  smChart.draw();
  $("smm-bucket-table").querySelector("tbody").innerHTML =
    SM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("smm-era-table").querySelector("tbody").innerHTML =
    SM.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.mining_pair_median_pct, 0)}%</td><td>${fmt(e.manuf_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.mining_total_median_pct, 1)}%</td><td>${fmt(e.manuf_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 1)}%</td></tr>`).join("");
  $("smm-facts").textContent =
    `Minería ${fmt(sm.mining_bn, 0)} miles de millones y manufactura ` +
    `${fmt(sm.manuf_bn, 0)}, sobre estructuras totales de ` +
    `${fmt(sm.total_bn, 0)}. La cuota minera tocó ` +
    `${fmt(sm.mining_max_pct, 0)}% del par en ${sm.mining_max_year} y ` +
    `${fmt(sm.mining_min_pct, 0)}% en ${sm.mining_min_year}. Minería ` +
    `contra energía está en CLXXVI. ` +
    `Código: macro/structures_mining_manufacturing.py.`;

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

  const ausRow = etfSection({
    data: UK, prefix: "aus", a: "EWA", b: "FLAU",
    aKey: "ewa", bKey: "flau", weightKey: "weight_ewa_pct",
    aLabel: "EWA Australia MSCI", bLabel: "FLAU Australia FTSE",
    intro: c =>
      `Australia sin cubrir en dos fondos, desde ` +
      `${c.start.slice(0, 4)} y sin la crisis de 2008 en el común ` +
      `(pivote declarado: FLAX no es Australia, es Franklin FTSE ` +
      `Asia ex Japan, así que el par es EWA contra FLAU, mismo ` +
      `país con comisión distinta, y FLAX queda de contraste ` +
      `regional desde 2018 sin truncar el común; SPY contraste): ` +
      `EWA rindió ` +
      `<strong>${fmt(c.ewa.multiple, 2)}×, CAGR ${fmt(c.ewa.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.ewa.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.ewa.max_dd_monthly_pct, 0)}%; FLAU ${fmt(c.flau.multiple, 2)}× ` +
      `y ${fmt(c.flau.cagr_pct, 1)}% con vol ${fmt(c.flau.vol_pct, 0)}%; ` +
      `FLAX Asia ex Japan ${fmt(c.flax.cagr_pct, 1)}% desde 2018 y SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}%. Corr. EWA-FLAU ` +
      `${fmt(c.corr_ewa_flau, 2)}, betas a SPY ` +
      `${fmt(c.beta_ewa_spy, 2)}/${fmt(c.beta_flau_spy, 2)}. ` +
      `Comisiones declaradas EWA 0,50% y FLAU 0,09%.`,
    numbers: c => [
      ["EWA CAGR", fmt(c.ewa.cagr_pct, 1) + "%", cls(c.ewa.cagr_pct)],
      ["FLAU CAGR", fmt(c.flau.cagr_pct, 1) + "%", cls(c.flau.cagr_pct)],
      ["Corr. EWA-FLAU", fmt(c.corr_ewa_flau, 2), ""],
      ["DD mensual EWA", fmt(c.ewa.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_ewa_flau, 2)} mezclar reparte índice y ` +
      `comisión, no país ni divisa: bloque común sin GFC.`,
    facts: c =>
      `EWA en su propio bloque desde ${c.ewa_own_start.slice(0, 7)}, con la ` +
      `GFC dentro: ${fmt(c.ewa_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.ewa_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.ewa_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. FLAX contraste desde ` +
      `${c.flax_start.slice(0, 7)}. Beta rodante EWA a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso EWA/FLAU a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución EWA ${fmt(c.ewa_dist_yield_pct, 1)}% y FLAU ` +
      `${fmt(c.flau_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2019–2025 ` +
      `${fmt(c.ewa_dist_growth_pct, 1)}% contra ${fmt(c.flau_dist_growth_pct, 1)}%. ` +
      `Código: strategies/australia_ewa_flau.py.`,
  });

  const peyVymRow = etfSection({
    data: DV, prefix: "pyv", a: "PEY", b: "VYM",
    aKey: "pey", bKey: "vym", weightKey: "weight_pey_pct",
    aLabel: "PEY dividendo creciente", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de dividendo con la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (PEY nuevo en el repo, 50 valores de ` +
      `alto yield con crecimiento de dividendo y distribución mensual; ` +
      `VYM ya era titular en CLXXXXVIII contra VIG, en CCII contra ` +
      `HDV, en CCVI contra SPYD y en CCX contra DIV; SPY y SCHD de ` +
      `contraste, SCHD desde 2011 sin truncar el común: declarado): ` +
      `PEY rindió ` +
      `<strong>${fmt(c.pey.multiple, 2)}×, CAGR ${fmt(c.pey.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.pey.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.pey.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_pey_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. PEY-VYM ${fmt(c.corr_pey_vym, 2)}. Comisiones declaradas PEY 0,68% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["PEY CAGR", fmt(c.pey.cagr_pct, 1) + "%", cls(c.pey.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. PEY-VYM", fmt(c.corr_pey_vym, 2), ""],
      ["DD mensual PEY", fmt(c.pey.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_pey_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común con GFC.`,
    facts: c =>
      `PEY en su propio bloque desde ${c.pey_own_start.slice(0, 7)}: ` +
      `${fmt(c.pey_own.multiple, 2)}×, CAGR ${fmt(c.pey_own.cagr_pct, 1)}%, ` +
      `DD mensual ${fmt(c.pey_own.max_dd_monthly_pct, 0)}%; VYM propio ` +
      `desde ${c.vym_own_start.slice(0, 7)} coincide con el común. ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `PEY−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y PEY ganó el ` +
      `${fmt(c.pey_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución PEY ` +
      `${fmt(c.pey_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.pey_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/high_dividend_pey_vym.py.`,
  });

  window.FA_WAVE49 = { pceEduRow, structMiningManufRow,
                       ausRow, peyVymRow };
})();
