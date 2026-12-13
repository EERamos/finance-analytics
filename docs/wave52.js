"use strict";
/* Finance Analytics ola 52 — médicos PCE precio
   contra volumen anual (CCXXIII, hospitales en
   CCXIX), estructuras salud contra manufactura
   anual (CCXXIV), México EWW contra FLMX (CCXXV,
   pivote verificado: EWM es Malasia, contraste
   declarado) y REGL contra VYM (CCXXVI, REGL
   nuevo, VYM titular en CLXXXXVIII/CCII/CCVI/CCX/
   CCXIV/CCXVIII/CCXXII, SCHD contraste, sin GFC).
   Datos reales FRED/yfinance; escenarios = consulta
   de tabla o mezcla histórica etiquetada. Validado
   en tests/validate_wave52.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PH = window.PCEPHYSICIANS_DATA,
        SM = window.STRUCTHEALTHMANUF_DATA,
        MX = window.MEXICO_DATA, RG = window.REGLVYM_DATA;
  if (!PH || !SM || !MX || !RG) {
    $("phy-intro").textContent = "No se pudieron cargar los datos de la ola 52. " +
      "Ejecuta macro/pce_physicians_price_volume.py, " +
      "macro/structures_health_manufacturing.py, " +
      "strategies/mexico_eww_flmx.py y " +
      "strategies/dividend_regl_vym.py.";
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
  $("strip-pcephysicians").textContent =
    `precio ${fmt(PH.current.since["2019"].price_share_log_pct, 0)}% del crecimiento desde 2019 · anual`;
  $("strip-structhealthmanuf").textContent =
    `manufactura ${fmt(SM.current.manuf_pair_pct, 0)}% salud+manuf. · anual`;
  $("strip-mexico").textContent =
    `EWW ${fmt(MX.current.eww.cagr_pct, 1)}% vs FLMX ${fmt(MX.current.flmx.cagr_pct, 1)}% CAGR`;
  $("strip-reglvym").textContent =
    `REGL ${fmt(RG.current.regl.cagr_pct, 1)}% vs VYM ${fmt(RG.current.vym.cagr_pct, 1)}% CAGR`;

  const phy = PH.current, s19 = phy.since["2019"], s00 = phy.since["2000"];
  $("phy-intro").innerHTML =
    `Médicos del PCE por dentro, anual ${phy.asof} ` +
    `(hospitales precio/volumen ya salió en CCXIX y ` +
    `el nominal hospitales/médicos en CLXXI; el ` +
    `detalle trimestral no existe en FRED): el gasto ` +
    `en médicos ` +
    `es <strong>${fmt(phy.phys_bn, 0)} miles de millones, ` +
    `${fmt(phy.phys_pce_pct, 1)}% del PCE</strong>, y creció ` +
    `${signed(phy.phys_yoy_pct, 1)}% en el año, con precio ` +
    `${signed(phy.price_yoy_pct, 1)}% y volumen ` +
    `${signed(phy.qty_yoy_pct, 1)}%. Desde 2019 el nominal ` +
    `multiplicó por ${fmt(s19.nominal_multiple, 2)}: el ` +
    `precio explica ${fmt(s19.price_share_log_pct, 0)}% de ` +
    `ese crecimiento y el volumen ` +
    `${fmt(s19.qty_share_log_pct, 0)}%. En hospitales, desde ` +
    `2019 el precio explica ` +
    `${fmt(phy.hosp_since["2019"].price_share_log_pct, 0)}%. ` +
    `La correlación de la inflación de médicos con SPY ` +
    `del año siguiente es ${fmt(phy.corr_forward_spy, 2)}.`;
  numbers("phy-numbers", [
    ["Precio desde 2019", fmt(s19.price_share_log_pct, 0) + "% del crecimiento", ""],
    ["Volumen desde 2019", fmt(s19.qty_share_log_pct, 0) + "%", ""],
    ["Precio i.a.", signed(phy.price_yoy_pct, 1) + "%", ""],
    ["Médicos en el PCE", fmt(phy.phys_pce_pct, 1) + "%", ""],
  ]);
  function physiciansRow(v) { return nearest(PH.scenario_grid, "price_yoy_pct", v); }
  function renderPhyScenario() {
    const r = physiciansRow(Number($("phy-scenario").value));
    $("phy-scenario-out").textContent = fmt(r.price_yoy_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("phy-readout").textContent =
      `Precio de médicos al ${fmt(r.price_yoy_pct, 0)}% i.a. = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("phy-scenario").addEventListener("input", renderPhyScenario);
  $("phy-controls").addEventListener("submit", e => e.preventDefault());
  renderPhyScenario();
  $("phy-note").textContent = `1929 → ${phy.asof} · anual, % i.a.`;
  const phyChart = makeChart($("phy-chart"), $("phy-tip"), $("phy-chart-readout"), () => {
    const series = [];
    if ($("phy-show-nominal").checked) series.push({ label: "Nominal médicos", color: "#14532d",
      width: 2.2, data: PH.series.nominal, fmt: v => fmt(v, 1) + "%" });
    if ($("phy-show-price").checked) series.push({ label: "Precio médicos", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PH.series.price, fmt: v => fmt(v, 1) + "%" });
    if ($("phy-show-qty").checked) series.push({ label: "Volumen médicos", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PH.series.qty, fmt: v => fmt(v, 1) + "%" });
    if ($("phy-show-hospprice").checked) series.push({ label: "Precio hospitales", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PH.series.hospprice, fmt: v => fmt(v, 1) + "%" });
    return { dates: PH.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["phy-show-nominal", "phy-show-price",
   "phy-show-qty", "phy-show-hospprice"].forEach(id =>
    $(id).addEventListener("change", () => phyChart.draw()));
  phyChart.draw();
  $("phy-bucket-table").querySelector("tbody").innerHTML =
    PH.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("phy-era-table").querySelector("tbody").innerHTML =
    PH.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.phys_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.price_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.qty_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.hosp_price_yoy_median_pct, 1)}%</td>` +
      `<td>${e.phys_pce_median_pct === null ? "—" : fmt(e.phys_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("phy-facts").textContent =
    `Hospitales+residencias suma ${fmt(phy.hospnurs_bn, 0)} miles de ` +
    `millones; residencias, el residuo, ${fmt(phy.nursing_bn, 0)} ` +
    `(${fmt(phy.nursing_hospnurs_pct, 1)}% del par, ` +
    `${signed(phy.nursing_yoy_pct, 1)}% i.a.). Desde 2000 el nominal ` +
    `de médicos multiplicó por ${fmt(s00.nominal_multiple, 1)} con ` +
    `precio ${fmt(s00.price_share_log_pct, 0)}% y volumen ` +
    `${fmt(s00.qty_share_log_pct, 0)}% del crecimiento; en hospitales ` +
    `el precio fue ${fmt(phy.hosp_since["2000"].price_share_log_pct, 0)}%. ` +
    `El precio de médicos tocó ${fmt(phy.price_max_pct, 1)}% i.a. en ` +
    `${phy.price_max_year} y el volumen cayó ${fmt(phy.qty_min_pct, 1)}% ` +
    `en ${phy.qty_min_year}. Hospitales precio/volumen está en CCXIX. ` +
    `Código: macro/pce_physicians_price_volume.py.`;

  const shm = SM.current;
  $("shm-intro").innerHTML =
    `Estructuras por dentro, anual ${shm.asof} (salud ` +
    `ya fue contra educación en CLXXXVIII, alojamiento ` +
    `en CLXXXXVI y oficina en CC; manufactura contra ` +
    `comercial, minería, energía y alojamiento: el par ` +
    `salud/manufactura es nuevo): manufactura es ` +
    `<strong>${fmt(shm.manuf_pair_pct, 0)}% de salud+` +
    `manufactura contra ${fmt(shm.health_pair_pct, 0)}% de ` +
    `salud (ratio ${fmt(shm.ratio_manuf_health, 1)}×, ` +
    `percentil ${fmt(shm.manuf_percentile, 0)} desde 1929)</strong>. ` +
    `El par es ${fmt(shm.pair_total_pct, 0)}% de las estructuras. ` +
    `I.a. manufactura ${signed(shm.manuf_yoy_pct, 1)}% y ` +
    `salud ${signed(shm.health_yoy_pct, 1)}% en nominal, ` +
    `con el total ${signed(shm.total_yoy_pct, 1)}%. La ` +
    `correlación con SPY del año siguiente es ` +
    `${fmt(shm.corr_forward_spy, 2)}.`;
  numbers("shm-numbers", [
    ["Manufactura", fmt(shm.manuf_pair_pct, 0) + "% salud+manuf.", ""],
    ["Salud", fmt(shm.health_pair_pct, 0) + "% salud+manuf.", ""],
    ["Par/estructuras", fmt(shm.pair_total_pct, 0) + "%", ""],
    ["Ratio manuf./aloj.", fmt(shm.ratio_manuf_health, 1) + "×", ""],
  ]);
  function healthManufRow(v) { return nearest(SM.scenario_grid, "manuf_share_pct", v); }
  function renderShmScenario() {
    const r = healthManufRow(Number($("shm-scenario").value));
    $("shm-scenario-out").textContent = fmt(r.manuf_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("shm-readout").textContent =
      `Manufactura al ${fmt(r.manuf_share_pct, 0)}% de salud+manufactura = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("shm-scenario").addEventListener("input", renderShmScenario);
  $("shm-controls").addEventListener("submit", e => e.preventDefault());
  renderShmScenario();
  $("shm-note").textContent = `1929 → ${shm.asof} · anual, % nominal`;
  const shmChart = makeChart($("shm-chart"), $("shm-tip"), $("shm-chart-readout"), () => {
    const series = [];
    if ($("shm-show-manuf").checked) series.push({ label: "Manufactura en el par", color: "#14532d",
      width: 2.2, data: SM.series.manuf, fmt: v => fmt(v, 1) + "%" });
    if ($("shm-show-health").checked) series.push({ label: "Salud en el par", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SM.series.health, fmt: v => fmt(v, 1) + "%" });
    if ($("shm-show-manuftotal").checked) series.push({ label: "Manufactura en estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SM.series.manuftotal, fmt: v => fmt(v, 1) + "%" });
    if ($("shm-show-pairtotal").checked) series.push({ label: "Par en estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SM.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SM.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["shm-show-manuf", "shm-show-health",
   "shm-show-manuftotal", "shm-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => shmChart.draw()));
  shmChart.draw();
  $("shm-bucket-table").querySelector("tbody").innerHTML =
    SM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("shm-era-table").querySelector("tbody").innerHTML =
    SM.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.manuf_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.health_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.manuf_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.health_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 0)}%</td></tr>`).join("");
  $("shm-facts").textContent =
    `Manufactura ${fmt(shm.manuf_bn, 0)} miles de millones y ` +
    `salud ${fmt(shm.health_bn, 0)}, sobre estructuras ` +
    `totales de ${fmt(shm.total_bn, 0)} (comercial y salud ` +
    `${fmt(shm.comm_bn, 0)} con la salud dentro, otras ` +
    `${fmt(shm.other_bn, 0)}). La cuota de manufactura tocó ` +
    `${fmt(shm.manuf_max_pct, 0)}% del par en ${shm.manuf_max_year} ` +
    `y ${fmt(shm.manuf_min_pct, 0)}% en ${shm.manuf_min_year}. ` +
    `Salud contra oficina está en CC y manufactura contra alojamiento en CCXX. ` +
    `Código: macro/structures_health_manufacturing.py.`;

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

  const mexRow = etfSection({
    data: MX, prefix: "mex", a: "EWW", b: "FLMX",
    aKey: "eww", bKey: "flmx", weightKey: "weight_eww_pct",
    aLabel: "EWW México MSCI", bLabel: "FLMX México FTSE",
    intro: c =>
      `México sin cubrir en dos fondos, desde ` +
      `${c.start.slice(0, 4)} y sin la crisis de 2008 en el común ` +
      `(mismo país, MSCI contra FTSE, comisión distinta; ` +
      `pivote verificado: EWM es Malasia, no México, y ` +
      `queda de contraste declarado desde 1996 sin ` +
      `truncar el común; SPY ` +
      `contraste): EWW rindió ` +
      `<strong>${fmt(c.eww.multiple, 2)}×, CAGR ${fmt(c.eww.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.eww.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.eww.max_dd_monthly_pct, 0)}%; FLMX ${fmt(c.flmx.multiple, 2)}× ` +
      `y ${fmt(c.flmx.cagr_pct, 1)}% con vol ${fmt(c.flmx.vol_pct, 0)}%; ` +
      `SPY (contraste) ${fmt(c.spy.cagr_pct, 1)}%. Corr. EWW-FLMX ` +
      `${fmt(c.corr_eww_flmx, 2)}, betas a SPY ` +
      `${fmt(c.beta_eww_spy, 2)}/${fmt(c.beta_flmx_spy, 2)}. ` +
      `Comisiones declaradas EWW 0,50% y FLMX 0,19%.`,
    numbers: c => [
      ["EWW CAGR", fmt(c.eww.cagr_pct, 1) + "%", cls(c.eww.cagr_pct)],
      ["FLMX CAGR", fmt(c.flmx.cagr_pct, 1) + "%", cls(c.flmx.cagr_pct)],
      ["Corr. EWW-FLMX", fmt(c.corr_eww_flmx, 2), ""],
      ["DD mensual EWW", fmt(c.eww.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_eww_flmx, 2)} mezclar reparte índice y ` +
      `comisión, no país ni divisa: bloque común sin GFC.`,
    facts: c =>
      `EWW en su propio bloque desde ${c.eww_own_start.slice(0, 7)}, con la ` +
      `GFC dentro: ${fmt(c.eww_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.eww_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.eww_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. EWM (Malasia) contraste declarado desde ` +
      `${c.ewm_start.slice(0, 7)} en su propio bloque. Beta rodante EWW a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso EWW/FLMX a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución EWW ${fmt(c.eww_dist_yield_pct, 1)}% y FLMX ` +
      `${fmt(c.flmx_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2019–2025 ` +
      `${fmt(c.eww_dist_growth_pct, 1)}% contra ${fmt(c.flmx_dist_growth_pct, 1)}%. ` +
      `Código: strategies/mexico_eww_flmx.py.`,
  });

  const reglVymRow = etfSection({
    data: RG, prefix: "rgv", a: "REGL", b: "VYM",
    aKey: "regl", bKey: "vym", weightKey: "weight_regl_pct",
    aLabel: "REGL aristócratas mid-cap", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de dividendo sin la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (REGL nuevo en el repo, ` +
      `aristócratas de dividendo mid-cap; ` +
      `VYM ya era titular en CLXXXXVIII contra VIG, en CCII contra ` +
      `HDV, en CCVI contra SPYD, en CCX contra DIV, en CCXIV ` +
      `contra PEY, en CCXVIII contra FVD y en CCXXII ` +
      `contra RDVY; SPY y SCHD de ` +
      `contraste, SCHD desde 2011 sin truncar el común: declarado): ` +
      `REGL rindió ` +
      `<strong>${fmt(c.regl.multiple, 2)}×, CAGR ${fmt(c.regl.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.regl.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.regl.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_regl_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. REGL-VYM ${fmt(c.corr_regl_vym, 2)}. Comisiones declaradas REGL 0,40% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["REGL CAGR", fmt(c.regl.cagr_pct, 1) + "%", cls(c.regl.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. REGL-VYM", fmt(c.corr_regl_vym, 2), ""],
      ["DD mensual REGL", fmt(c.regl.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_regl_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común sin GFC.`,
    facts: c =>
      `REGL en su propio bloque desde ${c.regl_own_start.slice(0, 7)} ` +
      `coincide con el común; VYM propio desde ${c.vym_own_start.slice(0, 7)}, ` +
      `con la GFC dentro: CAGR ${fmt(c.vym_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.vym_own.max_dd_monthly_pct, 0)}%. ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `REGL−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y REGL ganó el ` +
      `${fmt(c.regl_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución REGL ` +
      `${fmt(c.regl_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.regl_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/dividend_regl_vym.py.`,
  });

  window.FA_WAVE52 = { physiciansRow, healthManufRow,
                       mexRow, reglVymRow };
})();
