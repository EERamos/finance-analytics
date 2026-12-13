"use strict";
/* Finance Analytics ola 43 — finanzas PCE por dentro
   seguros contra imputados/depositario y otros sin
   pago y cargos anual (CLXXXVII, detalle trimestral
   inexistente en FRED: pivote declarado, total en
   CLV), estructuras salud contra educación anual
   (CLXXXVIII, oficina/alojamiento en CLXXXIV), China
   internet KWEB contra CQQQ (CLXXXIX, FXI contraste,
   ninguno en el repo) y foso ancho MOAT contra MOTI
   internacional (CLXXXX, QUAL contraste en el común
   y COWZ en bloque propio: declarado). Datos reales
   FRED/yfinance; escenarios = consulta de tabla o
   mezcla histórica etiquetada.
   Validado en tests/validate_wave43.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PF = window.PCEFIN_DATA, HD = window.STRUCTHEALTHED_DATA,
        KW = window.CHINAINTERNET_DATA, MO = window.WIDEMOAT_DATA;
  if (!PF || !HD || !KW || !MO) {
    $("pfn-intro").textContent = "No se pudieron cargar los datos de la ola 43. " +
      "Ejecuta macro/pce_financial_detail.py, " +
      "macro/structures_health_education.py, " +
      "strategies/china_internet_kweb_cqqq.py y " +
      "strategies/wide_moat_moat_moti.py.";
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
  $("strip-pcefin").textContent =
    `seguros ${fmt(PF.current.ins_fin_pct, 1)}% de finanzas PCE · anual`;
  $("strip-structhealthed").textContent =
    `salud ${fmt(HD.current.health_pair_pct, 1)}% salud+educ. · anual`;
  $("strip-chinainternet").textContent =
    `KWEB ${fmt(KW.current.kweb.cagr_pct, 1)}% vs CQQQ ${fmt(KW.current.cqqq.cagr_pct, 1)}% CAGR`;
  $("strip-widemoat").textContent =
    `MOAT ${fmt(MO.current.moat.cagr_pct, 1)}% vs MOTI ${fmt(MO.current.moti.cagr_pct, 1)}% CAGR`;

  const pf = PF.current;
  $("pfn-intro").innerHTML =
    `Finanzas PCE por dentro, anual ${pf.asof} (el detalle trimestral no ` +
    `existe en FRED: pivote declarado; el total ya está en CLV): seguros ` +
    `<strong>${fmt(pf.ins_fin_pct, 1)}% del total, mínimo histórico ` +
    `(ratio ${fmt(pf.ratio_ins_other, 2)}× sobre el resto, percentil ` +
    `${fmt(pf.ins_percentile, 0)} desde 1929)</strong> contra imputados sin ` +
    `pago —depositario y otros— ${fmt(pf.imp_fin_pct, 1)}% y cargos y ` +
    `comisiones ${fmt(pf.chg_fin_pct, 1)}%. El total es ` +
    `${fmt(pf.fin_pce_pct, 1)}% del PCE y ${fmt(pf.fin_serv_pct, 1)}% de ` +
    `servicios. I.a. seguros ${signed(pf.ins_yoy_pct, 1)}%, imputados ` +
    `${signed(pf.imp_yoy_pct, 1)}%, cargos ${signed(pf.chg_yoy_pct, 1)}%. ` +
    `Forward SPY ${fmt(pf.corr_forward_spy, 2)}: composición, no señal.`;
  numbers("pfn-numbers", [
    ["Seguros", fmt(pf.ins_fin_pct, 1) + "% finanzas", ""],
    ["Imputados", fmt(pf.imp_fin_pct, 1) + "% finanzas", ""],
    ["Cargos", fmt(pf.chg_fin_pct, 1) + "% finanzas", ""],
    ["Total/PCE", fmt(pf.fin_pce_pct, 1) + "%", ""],
  ]);
  function pceFinRow(v) { return nearest(PF.scenario_grid, "ins_share_pct", v); }
  function renderPfScenario() {
    const r = pceFinRow(Number($("pfn-scenario").value));
    $("pfn-scenario-out").textContent = fmt(r.ins_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("pfn-readout").textContent =
      `Seguros al ${fmt(r.ins_share_pct, 0)}% de finanzas PCE = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces. Consulta histórica anual, no señal.`;
    return r.recession_share_pct;
  }
  $("pfn-scenario").addEventListener("input", renderPfScenario);
  $("pfn-controls").addEventListener("submit", e => e.preventDefault());
  renderPfScenario();
  $("pfn-note").textContent = `1929 → ${pf.asof} · anual, % de finanzas PCE nominal`;
  const pfChart = makeChart($("pfn-chart"), $("pfn-tip"), $("pfn-chart-readout"), () => {
    const series = [];
    if ($("pfn-show-ins").checked) series.push({ label: "Seguros", color: "#14532d",
      width: 2.2, data: PF.series.ins, fmt: v => fmt(v, 1) + "%" });
    if ($("pfn-show-imp").checked) series.push({ label: "Imputados sin pago", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PF.series.imp, fmt: v => fmt(v, 1) + "%" });
    if ($("pfn-show-chg").checked) series.push({ label: "Cargos y comisiones", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PF.series.chg, fmt: v => fmt(v, 1) + "%" });
    return { dates: PF.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["pfn-show-ins", "pfn-show-imp", "pfn-show-chg"].forEach(id =>
    $(id).addEventListener("change", () => pfChart.draw()));
  pfChart.draw();
  $("pfn-bucket-table").querySelector("tbody").innerHTML =
    PF.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("pfn-era-table").querySelector("tbody").innerHTML =
    PF.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.ins_median_pct, 1)}%</td><td>${fmt(e.imp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.chg_median_pct, 1)}%</td>` +
      `<td>${e.fin_pce_median_pct === null ? "—" : fmt(e.fin_pce_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(e.ratio_median, 2)}×</td></tr>`).join("");
  $("pfn-facts").textContent =
    `Seguros ${fmt(pf.ins_bn, 0)} miles M + imputados ${fmt(pf.imp_bn, 0)} + ` +
    `cargos ${fmt(pf.chg_bn, 0)} suman el total ${fmt(pf.fin_bn, 0)} ` +
    `(identidad BEA, residuo máximo ${fmt(pf.identity_resid_max_bn, 3)} miles M); ` +
    `el resto no-seguros es ${fmt(pf.other_fin_pct, 1)}% (${fmt(pf.other_pce_pct, 1)}% ` +
    `del PCE). Seguros máximo ${fmt(pf.ins_max_pct, 1)}% en ${pf.ins_max_year}, ` +
    `mínimo ${fmt(pf.ins_min_pct, 1)}% en ${pf.ins_min_year}. DIMP incluye ` +
    `instituciones de depósito, sociedades de inversión y pensiones: no es ` +
    `depósito puro. Código: macro/pce_financial_detail.py.`;

  const hd = HD.current;
  $("hde-intro").innerHTML =
    `Estructuras por dentro, anual ${hd.asof} (detalle trimestral ` +
    `inexistente en FRED: anual declarado; oficina/alojamiento en ` +
    `CLXXXIV): salud <strong>${fmt(hd.health_pair_pct, 1)}% de ` +
    `salud+educación (ratio ${fmt(hd.ratio_health_education, 2)}× sobre ` +
    `educación, percentil ${fmt(hd.health_percentile, 0)} desde 1929)</strong> ` +
    `contra educación ${fmt(hd.education_pair_pct, 1)}%. Salud es ` +
    `${fmt(hd.health_comm_pct, 1)}% de comercial y salud y educación ` +
    `${fmt(hd.education_other_pct, 1)}% de otras estructuras; juntos ` +
    `${fmt(hd.pair_total_pct, 1)}% de estructuras. I.a. salud ` +
    `${signed(hd.health_yoy_pct, 1)}%, educación ` +
    `${signed(hd.education_yoy_pct, 1)}%. Forward SPY ` +
    `${fmt(hd.corr_forward_spy, 2)}: composición, no señal.`;
  numbers("hde-numbers", [
    ["Salud", fmt(hd.health_pair_pct, 1) + "% salud+educ.", ""],
    ["Educación", fmt(hd.education_pair_pct, 1) + "% salud+educ.", ""],
    ["Salud/comercial", fmt(hd.health_comm_pct, 1) + "%", ""],
    ["Juntos/estructuras", fmt(hd.pair_total_pct, 1) + "%", ""],
  ]);
  function structHealthEdRow(v) { return nearest(HD.scenario_grid, "health_share_pct", v); }
  function renderHdScenario() {
    const r = structHealthEdRow(Number($("hde-scenario").value));
    $("hde-scenario-out").textContent = fmt(r.health_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd1_median_pct === null
      ? "sin años SPY (régimen anterior a 1993 en la práctica)"
      : `SPY ${signed(r.spy_fwd1_median_pct, 1)}% mediano al año siguiente`;
    $("hde-readout").textContent =
      `Salud al ${fmt(r.health_share_pct, 0)}% de salud+educación = régimen ` +
      `«${r.bucket}» (${fmt(r.years, 0)} años, rezago 1 año): ${spyTxt} y ` +
      `hubo recesión al año siguiente el ${fmt(r.recession_share_pct, 0)}% ` +
      `de las veces. Consulta histórica anual, no señal.`;
    return r.recession_share_pct;
  }
  $("hde-scenario").addEventListener("input", renderHdScenario);
  $("hde-controls").addEventListener("submit", e => e.preventDefault());
  renderHdScenario();
  $("hde-note").textContent = `1929 → ${hd.asof} · anual, % de salud+educación nominal`;
  const hdChart = makeChart($("hde-chart"), $("hde-tip"), $("hde-chart-readout"), () => {
    const series = [];
    if ($("hde-show-health").checked) series.push({ label: "Salud", color: "#14532d",
      width: 2.2, data: HD.series.health, fmt: v => fmt(v, 1) + "%" });
    if ($("hde-show-education").checked) series.push({ label: "Educación", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: HD.series.education, fmt: v => fmt(v, 1) + "%" });
    if ($("hde-show-healthcomm").checked) series.push({ label: "Salud/comercial", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: HD.series.healthcomm, fmt: v => fmt(v, 1) + "%" });
    if ($("hde-show-educationother").checked) series.push({ label: "Educación/otras", color: "#4a5d23",
      width: 1.4, dash: [8, 4], data: HD.series.educationother, fmt: v => fmt(v, 1) + "%" });
    return { dates: HD.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["hde-show-health", "hde-show-education", "hde-show-healthcomm",
   "hde-show-educationother"].forEach(id =>
    $(id).addEventListener("change", () => hdChart.draw()));
  hdChart.draw();
  $("hde-bucket-table").querySelector("tbody").innerHTML =
    HD.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.years, 0)}</td>` +
      `<td>${b.spy_fwd1_median_pct === null ? "—" : signed(b.spy_fwd1_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("hde-era-table").querySelector("tbody").innerHTML =
    HD.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.years, 0)}</td>` +
      `<td>${fmt(e.health_pair_median_pct, 1)}%</td><td>${fmt(e.education_pair_median_pct, 1)}%</td>` +
      `<td>${fmt(e.health_comm_median_pct, 1)}%</td><td>${fmt(e.education_other_median_pct, 1)}%</td>` +
      `<td>${fmt(e.pair_total_median_pct, 1)}%</td></tr>`).join("");
  $("hde-facts").textContent =
    `Salud ${fmt(hd.health_bn, 0)} miles M + educación ` +
    `${fmt(hd.education_bn, 0)} suman ${fmt(hd.pair_bn, 0)}; comercial y salud ` +
    `${fmt(hd.comm_bn, 0)} (${fmt(hd.comm_total_pct, 1)}% de estructuras) y otras ` +
    `${fmt(hd.other_bn, 0)} (${fmt(hd.other_total_pct, 1)}%) sobre total ` +
    `${fmt(hd.total_bn, 0)}. Salud máximo ${fmt(hd.health_max_pct, 1)}% de ` +
    `salud+educación en ${hd.health_max_year}, mínimo ` +
    `${fmt(hd.health_min_pct, 1)}% en ${hd.health_min_year}. ` +
    `Código: macro/structures_health_education.py.`;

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

  const chinaInternetRow = etfSection({
    data: KW, prefix: "kwb", a: "KWEB", b: "CQQQ",
    aKey: "kweb", bKey: "cqqq", weightKey: "weight_kweb_pct",
    aLabel: "KWEB internet China", bLabel: "CQQQ tecnología China",
    intro: c =>
      `China internet sin GFC, desde ${c.start.slice(0, 4)} (ninguno titular ` +
      `antes en el repo; FXI contraste en el común): KWEB rindió ` +
      `<strong>${fmt(c.kweb.multiple, 2)}×, CAGR ${fmt(c.kweb.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.kweb.vol_pct, 0)}% y DD mensual ` +
      `${fmt(c.kweb.max_dd_monthly_pct, 0)}%; CQQQ ${fmt(c.cqqq.multiple, 2)}×, ` +
      `${fmt(c.cqqq.cagr_pct, 1)}% con vol ${fmt(c.cqqq.vol_pct, 0)}%; SPY ` +
      `(contraste) ${fmt(c.spy.cagr_pct, 1)}% y FXI ${fmt(c.fxi.cagr_pct, 1)}%. ` +
      `Corr. KWEB-CQQQ ${fmt(c.corr_kweb_cqqq, 2)}, betas a SPY ` +
      `${fmt(c.beta_kweb_spy, 2)}/${fmt(c.beta_cqqq_spy, 2)}: década perdida ` +
      `con beta china, no defensiva. Comisiones declaradas KWEB 0,69% y CQQQ 0,65%.`,
    numbers: c => [
      ["KWEB CAGR", fmt(c.kweb.cagr_pct, 1) + "%", cls(c.kweb.cagr_pct)],
      ["CQQQ CAGR", fmt(c.cqqq.cagr_pct, 1) + "%", cls(c.cqqq.cagr_pct)],
      ["Corr. KWEB-CQQQ", fmt(c.corr_kweb_cqqq, 2), ""],
      ["DD mensual KWEB", fmt(c.kweb.max_dd_monthly_pct, 0) + "%", "neg"],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_kweb_cqqq, 2)} mezclar reparte el envoltorio ` +
      `chino: historia desde 2013, sin GFC.`,
    facts: c =>
      `CQQQ en su propio bloque desde ${c.cqqq_own_start.slice(0, 7)}: ` +
      `${fmt(c.cqqq_own.multiple, 2)}×, CAGR ${fmt(c.cqqq_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.cqqq_own.max_dd_monthly_pct, 0)}% sin GFC (no comparable); SPY propio desde ` +
      `${c.spyown_own_start.slice(0, 7)}: CAGR ${fmt(c.spyown_own.cagr_pct, 1)}%. Beta ` +
      `rodante KWEB a SPY ${fmt(c.beta_roll36, 2)} (mediana ${fmt(c.beta_roll36_median, 2)}); ` +
      `exceso KWEB/CQQQ a 36 meses ${signed(c.excess36_pct, 1)}%. Yield de distribución KWEB ` +
      `${fmt(c.kweb_dist_yield_pct, 1)}% y CQQQ ${fmt(c.cqqq_dist_yield_pct, 1)}% (TTM irregular, no ` +
      `SEC); crecimiento 2016–2025 ${fmt(c.kweb_dist_growth_pct, 1)}% contra ` +
      `${fmt(c.cqqq_dist_growth_pct, 1)}%. ` +
      `Código: strategies/china_internet_kweb_cqqq.py.`,
  });

  const wideMoatRow = etfSection({
    data: MO, prefix: "moa", a: "MOAT", b: "MOTI",
    aKey: "moat", bKey: "moti", weightKey: "weight_moat_pct",
    aLabel: "MOAT foso EE. UU.", bLabel: "MOTI foso internacional",
    intro: c =>
      `Foso ancho sin GFC, desde ${c.start.slice(0, 4)} (MOAT/MOTI ninguno ` +
      `titular antes; QUAL contraste en el común, ya en XCVII/CXXXII, y COWZ ` +
      `contraste en bloque propio, ya en CLXXIV: declarado): MOAT rindió ` +
      `<strong>${fmt(c.moat.multiple, 1)}×, CAGR ${fmt(c.moat.cagr_pct, 1)}%</strong> ` +
      `con vol ${fmt(c.moat.vol_pct, 1)}%; MOTI (alternativa wide-moat ` +
      `internacional) ${fmt(c.moti.multiple, 1)}×, ${fmt(c.moti.cagr_pct, 1)}% ` +
      `con vol ${fmt(c.moti.vol_pct, 1)}%; SPY (contraste) ` +
      `${fmt(c.spy.cagr_pct, 1)}% y QUAL ${fmt(c.qual.cagr_pct, 1)}%. Betas a ` +
      `SPY ${fmt(c.beta_moat_spy, 2)}/${fmt(c.beta_moti_spy, 2)}, corr. ` +
      `MOAT-MOTI ${fmt(c.corr_moat_moti, 2)}: foso es geografía con beta. ` +
      `Comisiones declaradas MOAT 0,46% y MOTI 0,58%.`,
    numbers: c => [
      ["MOAT CAGR", fmt(c.moat.cagr_pct, 1) + "%", cls(c.moat.cagr_pct)],
      ["MOTI CAGR", fmt(c.moti.cagr_pct, 1) + "%", cls(c.moti.cagr_pct)],
      ["Corr. MOAT-MOTI", fmt(c.corr_moat_moti, 2), ""],
      ["Vol diferencia", fmt(c.tracking_te_pct, 2) + "%", ""],
    ],
    mixNote: c =>
      `Con corr. ${fmt(c.corr_moat_moti, 2)} mezclar reparte geografía ` +
      `del foso: común sin GFC.`,
    facts: c =>
      `MOAT en su propio bloque desde ${c.moat_own_start.slice(0, 7)}: ` +
      `${fmt(c.moat_own.multiple, 1)}×, CAGR ${fmt(c.moat_own.cagr_pct, 1)}%, DD mensual ` +
      `${fmt(c.moat_own.max_dd_monthly_pct, 0)}% sin GFC (no comparable); COWZ contraste ` +
      `propio desde ${c.cowz_own_start.slice(0, 7)}: ${fmt(c.cowz_own.multiple, 1)}×, CAGR ` +
      `${fmt(c.cowz_own.cagr_pct, 1)}% sin truncar el común. Diferencia mensual ` +
      `MOAT−MOTI mediana ${signed(c.tracking_diff_median_pp, 2)} pp, volatilidad de la ` +
      `diferencia anualizada ${fmt(c.tracking_te_pct, 2)}% y MOAT ganó el ` +
      `${fmt(c.moat_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
      `${signed(c.excess36_pct, 1)}%. Crecimiento de distribución 2016–2025 MOAT ` +
      `${fmt(c.moat_dist_growth_pct, 1)}% contra MOTI ${fmt(c.moti_dist_growth_pct, 1)}% ` +
      `(yield TTM, no SEC). ` +
      `Código: strategies/wide_moat_moat_moti.py.`,
  });

  window.FA_WAVE43 = { pceFinRow, structHealthEdRow,
                       chinaInternetRow, wideMoatRow };
})();
