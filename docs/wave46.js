"use strict";
/* Finance Analytics ola 46 — PCE social y religioso anual
   (CLXXXXIX, trimestral DSOC inexistente en FRED y reparto
   religioso/bienestar no es serie PCE: pivote declarado con
   detalle NPISH por tipo), estructuras oficina contra salud
   anual (CC, oficina en CLXXXIV y salud en CLXXXVIII/
   CLXXXXVI: par nuevo), Japón EWJ contra DXJ (CCI, nuevos,
   EFA contraste ya en XXXII) y HDV contra VYM (CCII, HDV
   titular en CLXX y VYM en CLXXXXVIII, SCHD contraste
   declarado). Datos reales FRED/yfinance; escenarios =
   consulta de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave46.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PS = window.PCESOCREL_DATA, SO = window.STRUCTOFFICEHEALTH_DATA,
        JP = window.JAPAN_DATA, HV = window.HDVVYM_DATA;
  if (!PS || !SO || !JP || !HV) {
    $("psr-intro").textContent = "No se pudieron cargar los datos de la ola 46. " +
      "Ejecuta macro/pce_social_religious_detail.py, " +
      "macro/structures_office_health.py, " +
      "strategies/japan_ewj_dxj.py y " +
      "strategies/high_dividend_hdv_vym.py.";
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
  $("strip-pcesocrel").textContent =
    `social/relig. ${fmt(PS.current.soc_other_pct, 1)}% otros serv. · anual`;
  $("strip-structofficehealth").textContent =
    `salud ${fmt(SO.current.health_pair_pct, 1)}% of.+salud · anual`;
  $("strip-japan").textContent =
    `EWJ ${fmt(JP.current.ewj.cagr_pct, 1)}% vs DXJ ${fmt(JP.current.dxj.cagr_pct, 1)}% CAGR`;
  $("strip-hdvvym").textContent =
    `HDV ${fmt(HV.current.hdv.cagr_pct, 1)}% vs VYM ${fmt(HV.current.vym.cagr_pct, 1)}% CAGR`;

  const ps = PS.current;
  $("psr-intro").innerHTML =
    `Servicios sociales y actividades religiosas del PCE, anual ${ps.asof} ` +
    `(el detalle trimestral no existe en FRED y el reparto religioso contra ` +
    `bienestar tampoco es una serie PCE: aquí va el agregado, con el detalle ` +
    `NPISH por tipo de organización al lado, que es otra clasificación): ` +
    `son <strong>${fmt(ps.soc_other_pct, 1)}% de otros servicios, el máximo ` +
    `desde 1929, y ${fmt(ps.soc_pce_pct, 1)}% del PCE</strong>. En el detalle ` +
    `NPISH, el consumo final religioso es ${fmt(ps.rel_pair_pct, 0)}% del par ` +
    `religioso+servicios sociales y el social ${fmt(ps.ss_pair_pct, 0)}%. ` +
    `Las religiosas venden poco: sus ingresos son ${fmt(ps.rel_rec_gross_pct, 1)}% ` +
    `de su producción bruta, contra ${fmt(ps.ss_rec_gross_pct, 0)}% en servicios ` +
    `sociales. I.a. el rubro PCE sube ${signed(ps.soc_yoy_pct, 1)}%. La ` +
    `correlación con SPY del año siguiente es ${fmt(ps.corr_forward_spy, 2)}.`;
  numbers("psr-numbers", [
    ["Social/relig. en otros serv.", fmt(ps.soc_other_pct, 1) + "%", ""],
    ["Social/relig. en el PCE", fmt(ps.soc_pce_pct, 1) + "%", ""],
    ["NPISH religioso, final", fmt(ps.rel_pair_pct, 0) + "% del par", ""],
    ["Ingresos/bruta religiosas", fmt(ps.rel_rec_gross_pct, 1) + "%", ""],
  ]);
  function pceSocRelRow(v) { return nearest(PS.scenario_grid, "soc_share_pct", v); }
  function renderPsScenario() {
    const r = pceSocRelRow(Number($("psr-scenario").value));
    $("psr-scenario-out").textContent = fmt(r.soc_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("psr-readout").textContent =
      `Social/religioso al ${fmt(r.soc_share_pct, 0)}% de otros servicios = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("psr-scenario").addEventListener("input", renderPsScenario);
  $("psr-controls").addEventListener("submit", e => e.preventDefault());
  renderPsScenario();
  $("psr-note").textContent = `1929 → ${ps.asof} · anual, % nominal`;
  const psChart = makeChart($("psr-chart"), $("psr-tip"), $("psr-chart-readout"), () => {
    const series = [];
    if ($("psr-show-socother").checked) series.push({ label: "Social/relig. en otros serv.", color: "#14532d",
      width: 2.2, data: PS.series.socother, fmt: v => fmt(v, 1) + "%" });
    if ($("psr-show-socpce").checked) series.push({ label: "Social/relig. en el PCE", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PS.series.socpce, fmt: v => fmt(v, 1) + "%" });
    if ($("psr-show-relpair").checked) series.push({ label: "NPISH religioso final, % del par", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PS.series.relpair, fmt: v => fmt(v, 1) + "%" });
    if ($("psr-show-sspair").checked) series.push({ label: "NPISH social final, % del par", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PS.series.sspair, fmt: v => fmt(v, 1) + "%" });
    return { dates: PS.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["psr-show-socother", "psr-show-socpce", "psr-show-relpair",
   "psr-show-sspair"].forEach(id =>
    $(id).addEventListener("change", () => psChart.draw()));
  psChart.draw();
  $("psr-bucket-table").querySelector("tbody").innerHTML =
    PS.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("psr-era-table").querySelector("tbody").innerHTML =
    PS.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.soc_other_median_pct, 1)}%</td>` +
      `<td>${e.soc_pce_median_pct === null ? "—" : fmt(e.soc_pce_median_pct, 1) + "%"}</td>` +
      `<td>${e.rel_pair_median_pct === null ? "—" : fmt(e.rel_pair_median_pct, 0) + "%"}</td>` +
      `<td>${e.ss_pair_median_pct === null ? "—" : fmt(e.ss_pair_median_pct, 0) + "%"}</td>` +
      `<td>${e.rel_rec_gross_median_pct === null ? "—" : fmt(e.rel_rec_gross_median_pct, 1) + "%"}</td>` +
      `<td>${e.ss_rec_gross_median_pct === null ? "—" : fmt(e.ss_rec_gross_median_pct, 0) + "%"}</td></tr>`).join("");
  $("psr-facts").textContent =
    `El rubro PCE suma ${fmt(ps.soc_bn, 0)} miles de millones sobre otros ` +
    `servicios de ${fmt(ps.other_bn, 0)}; su cuota era ${fmt(ps.soc_min_pct, 1)}% ` +
    `en ${ps.soc_min_year} y hoy está en máximo. Detalle NPISH (otra ` +
    `clasificación, no sumable con el rubro): religiosas producen ` +
    `${fmt(ps.rel_gross_bn, 0)} y venden ${fmt(ps.rel_rec_bn, 0)}, final ` +
    `${fmt(ps.rel_final_bn, 0)}; servicios sociales producen ` +
    `${fmt(ps.ss_gross_bn, 0)} y venden ${fmt(ps.ss_rec_bn, 0)}, final ` +
    `${fmt(ps.ss_final_bn, 0)}. En los sesenta el final religioso era cerca ` +
    `del 89% del par; hoy es ${fmt(ps.rel_pair_pct, 0)}%. ` +
    `Código: macro/pce_social_religious_detail.py.`;

  const so = SO.current;
  $("soh-intro").innerHTML =
    `Estructuras por dentro, anual ${so.asof} (el detalle trimestral de ` +
    `oficina y salud no existe en FRED; oficina ya salió contra alojamiento ` +
    `en CLXXXIV y salud contra educación en CLXXXVIII y contra alojamiento ` +
    `en CLXXXXVI): la oficina sigue mandando con ` +
    `<strong>${fmt(so.office_pair_pct, 0)}% de oficina+salud contra ` +
    `${fmt(so.health_pair_pct, 0)}% de salud (ratio salud/oficina ` +
    `${fmt(so.ratio_health_office, 2)}×, percentil ` +
    `${fmt(so.health_percentile, 0)} desde 1929)</strong>. El par es ` +
    `${fmt(so.pair_total_pct, 1)}% de las estructuras. I.a. oficina ` +
    `${signed(so.office_yoy_pct, 1)}% y salud ${signed(so.health_yoy_pct, 1)}% ` +
    `en nominal. La correlación con SPY del año siguiente es ` +
    `${fmt(so.corr_forward_spy, 2)}.`;
  numbers("soh-numbers", [
    ["Oficina", fmt(so.office_pair_pct, 0) + "% of.+salud", ""],
    ["Salud", fmt(so.health_pair_pct, 0) + "% of.+salud", ""],
    ["Par/estructuras", fmt(so.pair_total_pct, 1) + "%", ""],
    ["Ratio salud/oficina", fmt(so.ratio_health_office, 2) + "×", ""],
  ]);
  function structOfficeHealthRow(v) { return nearest(SO.scenario_grid, "health_share_pct", v); }
  function renderSoScenario() {
    const r = structOfficeHealthRow(Number($("soh-scenario").value));
    $("soh-scenario-out").textContent = fmt(r.health_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("soh-readout").textContent =
      `Salud al ${fmt(r.health_share_pct, 0)}% de oficina+salud = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("soh-scenario").addEventListener("input", renderSoScenario);
  $("soh-controls").addEventListener("submit", e => e.preventDefault());
  renderSoScenario();
  $("soh-note").textContent = `1929 → ${so.asof} · anual, % de oficina+salud nominal`;
  const soChart = makeChart($("soh-chart"), $("soh-tip"), $("soh-chart-readout"), () => {
    const series = [];
    if ($("soh-show-office").checked) series.push({ label: "Oficina", color: "#14532d",
      width: 2.2, data: SO.series.office, fmt: v => fmt(v, 1) + "%" });
    if ($("soh-show-health").checked) series.push({ label: "Salud", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SO.series.health, fmt: v => fmt(v, 1) + "%" });
    if ($("soh-show-healthtotal").checked) series.push({ label: "Salud/estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SO.series.healthtotal, fmt: v => fmt(v, 1) + "%" });
    if ($("soh-show-pairtotal").checked) series.push({ label: "Par/estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SO.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SO.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["soh-show-office", "soh-show-health", "soh-show-healthtotal",
   "soh-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => soChart.draw()));
  soChart.draw();
  $("soh-bucket-table").querySelector("tbody").innerHTML =
    SO.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("soh-era-table").querySelector("tbody").innerHTML =
    SO.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.office_pair_median_pct, 0)}%</td><td>${fmt(e.health_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.office_total_median_pct, 1)}%</td><td>${fmt(e.health_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 1)}%</td></tr>`).join("");
  $("soh-facts").textContent =
    `Oficina ${fmt(so.office_bn, 0)} miles de millones y salud ` +
    `${fmt(so.health_bn, 0)}, ambas dentro de comercial y salud ` +
    `${fmt(so.commhealth_bn, 0)} (oficina el ${fmt(so.office_commhealth_pct, 0)}%, ` +
    `salud el ${fmt(so.health_commhealth_pct, 0)}%), sobre estructuras ` +
    `totales de ${fmt(so.total_bn, 0)}. La cuota de salud tocó ` +
    `${fmt(so.health_max_pct, 0)}% del par en ${so.health_max_year} y ` +
    `${fmt(so.health_min_pct, 0)}% en ${so.health_min_year}. ` +
    `Código: macro/structures_office_health.py.`;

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

  const japanRow = etfSection({
    data: JP, prefix: "jap", a: "EWJ", b: "DXJ",
    aKey: "ewj", bKey: "dxj", weightKey: "weight_ewj_pct",
    aLabel: "EWJ Japón sin cobertura", bLabel: "DXJ Japón yen cubierto",
    intro: c =>
      `Japón con la crisis de 2008 dentro del bloque común, desde ` +
      `${c.start.slice(0, 4)} (EWJ y DXJ nuevos en el repo; SPY y EFA de ` +
      `contraste, EFA ya en la sección XXXII): EWJ, sin cubrir el yen, rindió ` +
      `<strong>${fmt(c.ewj.multiple, 2)}×, CAGR ${fmt(c.ewj.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.ewj.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.ewj.max_dd_monthly_pct, 0)}%; DXJ, con el yen cubierto, ` +
      `${fmt(c.dxj.multiple, 2)}× y ${fmt(c.dxj.cagr_pct, 1)}% con vol ` +
      `${fmt(c.dxj.vol_pct, 0)}%; SPY (contraste) ${fmt(c.spy.cagr_pct, 1)}% ` +
      `y EFA ${fmt(c.efa.cagr_pct, 1)}%. Corr. EWJ-DXJ ` +
      `${fmt(c.corr_ewj_dxj, 2)}, betas a SPY ` +
      `${fmt(c.beta_ewj_spy, 2)}/${fmt(c.beta_dxj_spy, 2)}. ` +
      `Comisiones declaradas EWJ 0,49% y DXJ 0,48%.`,
    numbers: c => [
      ["EWJ CAGR", fmt(c.ewj.cagr_pct, 1) + "%", cls(c.ewj.cagr_pct)],
      ["DXJ CAGR", fmt(c.dxj.cagr_pct, 1) + "%", cls(c.dxj.cagr_pct)],
      ["Corr. EWJ-DXJ", fmt(c.corr_ewj_dxj, 2), ""],
      ["DD mensual EWJ", fmt(c.ewj.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_ewj_dxj, 2)} mezclar reparte la decisión del ` +
      `yen: bloque común con GFC.`,
    facts: c =>
      `EWJ en su propio bloque desde ${c.ewj_own_start.slice(0, 7)}: ` +
      `${fmt(c.ewj_own.multiple, 2)}×, CAGR ${fmt(c.ewj_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.ewj_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. Beta rodante EWJ a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso EWJ/DXJ a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución EWJ ${fmt(c.ewj_dist_yield_pct, 1)}% y DXJ ` +
      `${fmt(c.dxj_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2016–2025 ` +
      `${fmt(c.ewj_dist_growth_pct, 1)}% contra ${fmt(c.dxj_dist_growth_pct, 1)}%. ` +
      `Código: strategies/japan_ewj_dxj.py.`,
  });

  const hdvVymRow = etfSection({
    data: HV, prefix: "hvv", a: "HDV", b: "VYM",
    aKey: "hdv", bKey: "vym", weightKey: "weight_hdv_pct",
    aLabel: "HDV alto dividendo core", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de alto dividendo sin la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (HDV ya era titular en CLXX contra SPHD y ` +
      `VYM en CLXXXXVIII contra VIG; SPY y SCHD de contraste, SCHD desde 2011 ` +
      `sin truncar el común: declarado): HDV rindió ` +
      `<strong>${fmt(c.hdv.multiple, 2)}×, CAGR ${fmt(c.hdv.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.hdv.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.hdv.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_hdv_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. HDV-VYM ${fmt(c.corr_hdv_vym, 2)}. Comisiones declaradas HDV 0,08% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["HDV CAGR", fmt(c.hdv.cagr_pct, 1) + "%", cls(c.hdv.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. HDV-VYM", fmt(c.corr_hdv_vym, 2), ""],
      ["DD mensual HDV", fmt(c.hdv.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_hdv_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común sin GFC.`,
    facts: c =>
      `VYM en su propio bloque desde ${c.vym_own_start.slice(0, 7)}, con la ` +
      `GFC dentro: ${fmt(c.vym_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.vym_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.vym_own.max_dd_monthly_pct, 0)}% (no comparable con el común). ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `HDV−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y HDV ganó el ` +
      `${fmt(c.hdv_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución HDV ` +
      `${fmt(c.hdv_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.hdv_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/high_dividend_hdv_vym.py.`,
  });

  window.FA_WAVE46 = { pceSocRelRow, structOfficeHealthRow,
                       japanRow, hdvVymRow };
})();
