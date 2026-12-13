"use strict";
/* Finance Analytics ola 47 — PCE profesional y otros por
   dentro anual (CCIII, detalle trimestral inexistente en
   FRED: pivote declarado, resto residuo calculado),
   estructuras comercial contra otras anual (CCIV, par
   trimestral de padres vivo desde 1958: anual desde
   1929 declarado), Alemania EWG contra eurozona cubierta
   HEZU (CCV, pivote: HEWG muerto en Yahoo y liquidado
   en 2024-08, DBGR/DXGE también muertos) y SPYD contra
   VYM (CCVI, SPYD nuevo, VYM titular en CLXXXXVIII/CCII,
   SCHD contraste declarado). Datos reales FRED/yfinance;
   escenarios = consulta de tabla o mezcla histórica
   etiquetada. Validado en tests/validate_wave47.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PP = window.PCEPROF_DATA, SC = window.STRUCTCOMMOTHER_DATA,
        GE = window.GERMANY_DATA, SV = window.SPYDVYM_DATA;
  if (!PP || !SC || !GE || !SV) {
    $("ppd-intro").textContent = "No se pudieron cargar los datos de la ola 47. " +
      "Ejecuta macro/pce_professional_detail.py, " +
      "macro/structures_commercial_other.py, " +
      "strategies/germany_ewg_hezu.py y " +
      "strategies/high_dividend_spyd_vym.py.";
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
  $("strip-pceprof").textContent =
    `legal ${fmt(PP.current.legal_prof_pct, 1)}% profesional · anual`;
  $("strip-structcommother").textContent =
    `comercial ${fmt(SC.current.comm_pair_pct, 1)}% com.+otras · anual`;
  $("strip-germany").textContent =
    `EWG ${fmt(GE.current.ewg.cagr_pct, 1)}% vs HEZU ${fmt(GE.current.hezu.cagr_pct, 1)}% CAGR`;
  $("strip-spydvym").textContent =
    `SPYD ${fmt(SV.current.spyd.cagr_pct, 1)}% vs VYM ${fmt(SV.current.vym.cagr_pct, 1)}% CAGR`;

  const pp = PP.current;
  $("ppd-intro").innerHTML =
    `Profesional y otros del PCE por dentro, anual ${pp.asof} ` +
    `(el detalle trimestral no existe en FRED; el resto es residuo ` +
    `calculado, total menos legal menos contabilidad): lo legal es ` +
    `<strong>${fmt(pp.legal_prof_pct, 1)}% del rubro, percentil ` +
    `${fmt(pp.legal_percentile, 0)} desde 1959</strong>, la contabilidad ` +
    `y otros servicios empresariales ${fmt(pp.acct_prof_pct, 1)}% y el ` +
    `resto ${fmt(pp.resid_prof_pct, 1)}%. El rubro entero es ` +
    `${fmt(pp.prof_other_pct, 1)}% de otros servicios y ` +
    `${fmt(pp.prof_pce_pct, 1)}% del PCE. En los sesenta la ` +
    `contabilidad era cerca del 6% del rubro; hoy es una cuarta parte. ` +
    `I.a. legal ${signed(pp.legal_yoy_pct, 1)}% y contabilidad ` +
    `${signed(pp.acct_yoy_pct, 1)}% en nominal. La correlación con SPY ` +
    `del año siguiente es ${fmt(pp.corr_forward_spy, 2)}.`;
  numbers("ppd-numbers", [
    ["Legal en profesional", fmt(pp.legal_prof_pct, 1) + "%", ""],
    ["Contabilidad en profesional", fmt(pp.acct_prof_pct, 1) + "%", ""],
    ["Resto residuo", fmt(pp.resid_prof_pct, 1) + "%", ""],
    ["Profesional en el PCE", fmt(pp.prof_pce_pct, 1) + "%", ""],
  ]);
  function pceProfRow(v) { return nearest(PP.scenario_grid, "legal_share_pct", v); }
  function renderPpScenario() {
    const r = pceProfRow(Number($("ppd-scenario").value));
    $("ppd-scenario-out").textContent = fmt(r.legal_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY con ese régimen cerrado todavía"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("ppd-readout").textContent =
      `Legal al ${fmt(r.legal_share_pct, 0)}% de profesional = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("ppd-scenario").addEventListener("input", renderPpScenario);
  $("ppd-controls").addEventListener("submit", e => e.preventDefault());
  renderPpScenario();
  $("ppd-note").textContent = `1959 → ${pp.asof} · anual, % nominal`;
  const ppChart = makeChart($("ppd-chart"), $("ppd-tip"), $("ppd-chart-readout"), () => {
    const series = [];
    if ($("ppd-show-legal").checked) series.push({ label: "Legal", color: "#14532d",
      width: 2.2, data: PP.series.legal, fmt: v => fmt(v, 1) + "%" });
    if ($("ppd-show-acct").checked) series.push({ label: "Contabilidad y otros empresariales", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PP.series.acct, fmt: v => fmt(v, 1) + "%" });
    if ($("ppd-show-resid").checked) series.push({ label: "Resto residuo", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PP.series.resid, fmt: v => fmt(v, 1) + "%" });
    if ($("ppd-show-profother").checked) series.push({ label: "Profesional en otros servicios", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: PP.series.profother, fmt: v => fmt(v, 1) + "%" });
    return { dates: PP.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["ppd-show-legal", "ppd-show-acct", "ppd-show-resid",
   "ppd-show-profother"].forEach(id =>
    $(id).addEventListener("change", () => ppChart.draw()));
  ppChart.draw();
  $("ppd-bucket-table").querySelector("tbody").innerHTML =
    PP.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("ppd-era-table").querySelector("tbody").innerHTML =
    PP.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.legal_prof_median_pct, 1)}%</td>` +
      `<td>${fmt(e.acct_prof_median_pct, 1)}%</td>` +
      `<td>${fmt(e.resid_prof_median_pct, 1)}%</td>` +
      `<td>${fmt(e.prof_other_median_pct, 1)}%</td>` +
      `<td>${e.prof_pce_median_pct === null ? "—" : fmt(e.prof_pce_median_pct, 1) + "%"}</td></tr>`).join("");
  $("ppd-facts").textContent =
    `El rubro suma ${fmt(pp.prof_bn, 0)} miles de millones: legal ` +
    `${fmt(pp.legal_bn, 0)}, contabilidad ${fmt(pp.acct_bn, 0)} y resto ` +
    `residuo ${fmt(pp.resid_bn, 0)} (ratio legal/contabilidad ` +
    `${fmt(pp.ratio_legal_acct, 2)}×; en los sesenta era cerca de 7×). ` +
    `La cuota legal tocó ${fmt(pp.legal_max_pct, 1)}% en ` +
    `${pp.legal_max_year} y ${fmt(pp.legal_min_pct, 1)}% en ` +
    `${pp.legal_min_year}. Otros servicios ya salió en CLXXXXI con este ` +
    `rubro como una cuota más. Código: macro/pce_professional_detail.py.`;

  const sc = SC.current;
  $("sco-intro").innerHTML =
    `Estructuras por dentro, anual ${sc.asof} (el par trimestral de los ` +
    `padres sí vive en FRED desde 1958; aquí anual desde 1929 para ver ` +
    `el par completo; comercial ya era contexto en CLXIV/CLXXVI y otras ` +
    `padre en CLXXXIV/CLXXXVIII): comercial y salud es ` +
    `<strong>${fmt(sc.comm_pair_pct, 0)}% de comercial+otras contra ` +
    `${fmt(sc.other_pair_pct, 0)}% de otras (ratio ` +
    `${fmt(sc.ratio_comm_other, 2)}×, percentil ` +
    `${fmt(sc.comm_percentile, 0)} desde 1929)</strong>. El par es ` +
    `${fmt(sc.pair_total_pct, 0)}% de las estructuras. I.a. comercial ` +
    `${signed(sc.comm_yoy_pct, 1)}% y otras ${signed(sc.other_yoy_pct, 1)}% ` +
    `en nominal, con el total ${signed(sc.total_yoy_pct, 1)}%. La ` +
    `correlación con SPY del año siguiente es ${fmt(sc.corr_forward_spy, 2)}.`;
  numbers("sco-numbers", [
    ["Comercial y salud", fmt(sc.comm_pair_pct, 0) + "% com.+otras", ""],
    ["Otras estructuras", fmt(sc.other_pair_pct, 0) + "% com.+otras", ""],
    ["Par/estructuras", fmt(sc.pair_total_pct, 0) + "%", ""],
    ["Ratio comercial/otras", fmt(sc.ratio_comm_other, 2) + "×", ""],
  ]);
  function structCommOtherRow(v) { return nearest(SC.scenario_grid, "comm_share_pct", v); }
  function renderScScenario() {
    const r = structCommOtherRow(Number($("sco-scenario").value));
    $("sco-scenario-out").textContent = fmt(r.comm_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY en ese régimen"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    const recTxt = r.recession_share_pct === null
      ? "sin años en ese régimen"
      : `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% de las veces`;
    $("sco-readout").textContent =
      `Comercial al ${fmt(r.comm_share_pct, 0)}% de comercial+otras = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ${recTxt}.`;
    return r.recession_share_pct;
  }
  $("sco-scenario").addEventListener("input", renderScScenario);
  $("sco-controls").addEventListener("submit", e => e.preventDefault());
  renderScScenario();
  $("sco-note").textContent = `1929 → ${sc.asof} · anual, % de comercial+otras nominal`;
  const scChart = makeChart($("sco-chart"), $("sco-tip"), $("sco-chart-readout"), () => {
    const series = [];
    if ($("sco-show-comm").checked) series.push({ label: "Comercial y salud", color: "#14532d",
      width: 2.2, data: SC.series.comm, fmt: v => fmt(v, 1) + "%" });
    if ($("sco-show-other").checked) series.push({ label: "Otras", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SC.series.other, fmt: v => fmt(v, 1) + "%" });
    if ($("sco-show-commtotal").checked) series.push({ label: "Comercial/estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SC.series.commtotal, fmt: v => fmt(v, 1) + "%" });
    if ($("sco-show-pairtotal").checked) series.push({ label: "Par/estructuras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: SC.series.pairtotal, fmt: v => fmt(v, 1) + "%" });
    return { dates: SC.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["sco-show-comm", "sco-show-other", "sco-show-commtotal",
   "sco-show-pairtotal"].forEach(id =>
    $(id).addEventListener("change", () => scChart.draw()));
  scChart.draw();
  $("sco-bucket-table").querySelector("tbody").innerHTML =
    SC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("sco-era-table").querySelector("tbody").innerHTML =
    SC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.comm_pair_median_pct, 0)}%</td><td>${fmt(e.other_pair_median_pct, 0)}%</td>` +
      `<td>${fmt(e.comm_total_median_pct, 1)}%</td><td>${fmt(e.other_total_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 1)}%</td></tr>`).join("");
  $("sco-facts").textContent =
    `Comercial y salud ${fmt(sc.comm_bn, 0)} miles de millones y otras ` +
    `${fmt(sc.other_bn, 0)}, sobre estructuras totales de ` +
    `${fmt(sc.total_bn, 0)}. La cuota comercial tocó ` +
    `${fmt(sc.comm_max_pct, 0)}% del par en ${sc.comm_max_year} y ` +
    `${fmt(sc.comm_min_pct, 0)}% en ${sc.comm_min_year}, en plena guerra. ` +
    `Código: macro/structures_commercial_other.py.`;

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

  const germanyRow = etfSection({
    data: GE, prefix: "ger", a: "EWG", b: "HEZU",
    aKey: "ewg", bKey: "hezu", weightKey: "weight_ewg_pct",
    aLabel: "EWG Alemania sin cobertura", bLabel: "HEZU eurozona euro cubierto",
    intro: c =>
      `Alemania sin cubrir contra eurozona cubierta, desde ` +
      `${c.start.slice(0, 4)} y sin la crisis de 2008 en el común ` +
      `(pivote declarado: HEWG, Alemania cubierta, está muerto en Yahoo ` +
      `y se liquidó en agosto de 2024; DBGR y DXGE también están ` +
      `muertos, así que el cubierto es HEZU, eurozona y no solo ` +
      `Alemania; SPY y EZU de contraste en el común): EWG rindió ` +
      `<strong>${fmt(c.ewg.multiple, 2)}×, CAGR ${fmt(c.ewg.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.ewg.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.ewg.max_dd_monthly_pct, 0)}%; HEZU ${fmt(c.hezu.multiple, 2)}× ` +
      `y ${fmt(c.hezu.cagr_pct, 1)}% con vol ${fmt(c.hezu.vol_pct, 0)}%; ` +
      `EZU sin cubrir ${fmt(c.ezu.cagr_pct, 1)}% y SPY (contraste) ` +
      `${fmt(c.spy.cagr_pct, 1)}%. Corr. EWG-HEZU ` +
      `${fmt(c.corr_ewg_hezu, 2)}, betas a SPY ` +
      `${fmt(c.beta_ewg_spy, 2)}/${fmt(c.beta_hezu_spy, 2)}. ` +
      `Comisiones declaradas EWG 0,49% y HEZU 0,53%.`,
    numbers: c => [
      ["EWG CAGR", fmt(c.ewg.cagr_pct, 1) + "%", cls(c.ewg.cagr_pct)],
      ["HEZU CAGR", fmt(c.hezu.cagr_pct, 1) + "%", cls(c.hezu.cagr_pct)],
      ["Corr. EWG-HEZU", fmt(c.corr_ewg_hezu, 2), ""],
      ["DD mensual EWG", fmt(c.ewg.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_ewg_hezu, 2)} mezclar reparte país, región ` +
      `y divisa a la vez: bloque común sin GFC.`,
    facts: c =>
      `EWG en su propio bloque desde ${c.ewg_own_start.slice(0, 7)}: ` +
      `${fmt(c.ewg_own.multiple, 2)}×, CAGR ${fmt(c.ewg_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.ewg_own.max_dd_monthly_pct, 0)}% (no comparable con el común); ` +
      `SPY propio desde ${c.spyown_own_start.slice(0, 7)}: CAGR ` +
      `${fmt(c.spyown_own.cagr_pct, 1)}%. Dentro de la eurozona, cubrir ` +
      `el euro sumó: HEZU ${fmt(c.hezu.cagr_pct, 1)}% contra EZU ` +
      `${fmt(c.ezu.cagr_pct, 1)}% en el mismo común. Beta rodante EWG a SPY ` +
      `${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso EWG/HEZU a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de ` +
      `distribución EWG ${fmt(c.ewg_dist_yield_pct, 1)}% y HEZU ` +
      `${fmt(c.hezu_dist_yield_pct, 1)}% (TTM, no SEC); crecimiento 2016–2025 ` +
      `${fmt(c.ewg_dist_growth_pct, 1)}% contra ${fmt(c.hezu_dist_growth_pct, 1)}%. ` +
      `Código: strategies/germany_ewg_hezu.py.`,
  });

  const spydVymRow = etfSection({
    data: SV, prefix: "spv", a: "SPYD", b: "VYM",
    aKey: "spyd", bKey: "vym", weightKey: "weight_spyd_pct",
    aLabel: "SPYD alto dividendo S&P 500", bLabel: "VYM alto dividendo",
    intro: c =>
      `Dos fondos de alto dividendo sin la crisis de 2008 (GFC) en el bloque común, ` +
      `desde ${c.start.slice(0, 4)} (SPYD nuevo en el repo; VYM ya era ` +
      `titular en CLXXXXVIII contra VIG y en CCII contra HDV; SPY y SCHD ` +
      `de contraste, SCHD desde 2011 sin truncar el común: declarado): ` +
      `SPYD rindió ` +
      `<strong>${fmt(c.spyd.multiple, 2)}×, CAGR ${fmt(c.spyd.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.spyd.vol_pct, 1)}% y DD mensual ` +
      `${fmt(c.spyd.max_dd_monthly_pct, 0)}%; VYM ${fmt(c.vym.multiple, 2)}× y ` +
      `${fmt(c.vym.cagr_pct, 1)}% con vol ${fmt(c.vym.vol_pct, 1)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y SCHD ${fmt(c.schd.cagr_pct, 1)}% ` +
      `desde 2011. Betas a SPY ${fmt(c.beta_spyd_spy, 2)}/${fmt(c.beta_vym_spy, 2)}, ` +
      `corr. SPYD-VYM ${fmt(c.corr_spyd_vym, 2)}. Comisiones declaradas SPYD 0,07% ` +
      `y VYM 0,04%.`,
    numbers: c => [
      ["SPYD CAGR", fmt(c.spyd.cagr_pct, 1) + "%", cls(c.spyd.cagr_pct)],
      ["VYM CAGR", fmt(c.vym.cagr_pct, 1) + "%", cls(c.vym.cagr_pct)],
      ["Corr. SPYD-VYM", fmt(c.corr_spyd_vym, 2), ""],
      ["DD mensual SPYD", fmt(c.spyd.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_spyd_vym, 2)} mezclar reparte el filtro de ` +
      `dividendo: bloque común sin GFC.`,
    facts: c =>
      `VYM en su propio bloque desde ${c.vym_own_start.slice(0, 7)}, con la ` +
      `GFC dentro: ${fmt(c.vym_own.multiple, 2)}×, CAGR ` +
      `${fmt(c.vym_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.vym_own.max_dd_monthly_pct, 0)}% (no comparable con el común). ` +
      `SCHD contraste desde ${c.schd_start.slice(0, 7)}. Diferencia mensual ` +
      `SPYD−VYM mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad ` +
      `de la diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y SPYD ganó el ` +
      `${fmt(c.spyd_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Yield de distribución SPYD ` +
      `${fmt(c.spyd_dist_yield_pct, 1)}% y VYM ${fmt(c.vym_dist_yield_pct, 1)}% ` +
      `(TTM, no SEC); crecimiento 2016–2025 ${fmt(c.spyd_dist_growth_pct, 1)}% ` +
      `contra ${fmt(c.vym_dist_growth_pct, 1)}%. ` +
      `Código: strategies/high_dividend_spyd_vym.py.`,
  });

  window.FA_WAVE47 = { pceProfRow, structCommOtherRow,
                       germanyRow, spydVymRow };
})();
