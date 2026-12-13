"use strict";
/* Finance Analytics ola 21 — ventas grupo de control vs PCE
   (LXXXIX), confianza empresarial Filadelfia/Empire State sin NFIB
   (XC), utilities XLU como proxy de bono (XCI) y dividendo
   internacional VYMI vs VXUS (XCII). Datos reales FRED/yfinance;
   escenarios = consulta de tabla, aritmética beta o mezcla
   histórica etiquetada. Validado en tests/validate_wave21.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const RP = window.RETAILPCE_DATA, BC = window.BIZCONF_DATA,
        UT = window.UTILITIES_DATA, IY = window.INTLYIELD_DATA;
  if (!RP || !BC || !UT || !IY) {
    $("rp-intro").textContent = "No se pudieron cargar los datos de la ola 21. " +
      "Ejecuta macro/retail_control_pce.py, macro/business_confidence_proxy.py, " +
      "strategies/utilities_bond_proxy.py y strategies/intl_dividend_yield_trap.py.";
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

  /* tira de edición LXXXIX–XCII */
  $("strip-retailpce").textContent =
    `control ${signed(RP.current.control_3m_ann_pct, 1)}% 3m an. · PCE real ${signed(RP.current.pce_real_yoy_pct, 1)}%`;
  $("strip-bizconf").textContent =
    `Filadelfia ${signed(BC.current.philly, 0)} · Empire ${signed(BC.current.empire, 0)}`;
  $("strip-utilities").textContent =
    `beta XLU a Δ10a ${signed(UT.current.beta_xlu_10, 1)}%/pp`;
  $("strip-intlyield").textContent =
    `VYMI yield ${fmt(IY.current.vymi_dist_yield_pct, 1)}% vs VXUS ${fmt(IY.current.vxus_dist_yield_pct, 1)}%`;

  /* ================= LXXXIX. Grupo de control y PCE ================= */
  const rp = RP.current;
  $("rp-intro").innerHTML =
    `El grupo de control (minorista sin vehículos, gasolina ni materiales de obra: ` +
    `la parte que alimenta el consumo de bienes del PIB) sumó ` +
    `<strong>${fmt(rp.control_bn, 0)} mil millones USD</strong> al ${rp.asof.slice(0, 7)}, ` +
    `${signed(rp.control_mom_pct, 1)}% mensual, <strong>${signed(rp.control_3m_ann_pct, 1)}% ` +
    `anualizado a 3 meses</strong> y ${signed(rp.control_yoy_pct, 1)}% interanual ` +
    `(percentil ${fmt(rp.control_yoy_percentile, 0)}). El PCE crece ` +
    `${signed(rp.pce_yoy_pct, 1)}% nominal y ${signed(rp.pce_real_yoy_pct, 1)}% real ` +
    `aproximado al ${rp.pce_asof.slice(0, 7)}, con servicios en el ` +
    `${fmt(rp.services_share_pct, 0)}% del gasto: las ventas miran bienes, el consumo es ` +
    `servicios. Coinciden (corr. interanual ${fmt(rp.corr_ctrl_pce_real_yoy, 2)}) pero el ` +
    `control no adelanta: corr. con el PCE real de los 3 meses siguientes ` +
    `${fmt(rp.corr_ctrl3_pce_fwd3, 2)}.`;
  numbers("rp-numbers", [
    ["Control 3m anualizado", signed(rp.control_3m_ann_pct, 1) + "%", cls(rp.control_3m_ann_pct)],
    ["Control interanual", signed(rp.control_yoy_pct, 1) + "%", cls(rp.control_yoy_pct)],
    ["PCE real interanual", signed(rp.pce_real_yoy_pct, 1) + "%", cls(rp.pce_real_yoy_pct)],
    ["Cuota del control", fmt(rp.control_share_pct, 0) + "%", ""],
  ]);
  function retailRow(growth) {
    return nearest(RP.scenario_grid, "growth_pct", growth);
  }
  function renderRpScenario() {
    const r = retailRow(Number($("rp-scenario").value));
    $("rp-scenario-out").textContent = signed(r.growth_pct, 0) + "%";
    $("rp-readout").textContent =
      `Control creciendo ${signed(r.growth_pct, 0)}% anualizado a 3 meses = régimen ` +
      `«${r.bucket}» (${fmt(r.months, 0)} meses desde 1992, rezago 1 mes por publicación): ` +
      `el PCE real de los 3 meses siguientes fue mediano ` +
      `${signed(r.pce_real_fwd3_median_pct, 1)}% anualizado y hubo recesión en los 6 meses ` +
      `siguientes el ${fmt(r.recession_share_pct, 0)}% de las veces (solapado). El régimen ` +
      `ordena la recesión mejor que el consumo siguiente: consulta histórica, no previsión.`;
    return r.pce_real_fwd3_median_pct;
  }
  $("rp-scenario").addEventListener("input", renderRpScenario);
  $("rp-controls").addEventListener("submit", e => e.preventDefault());
  renderRpScenario();
  $("rp-note").textContent = `1993 → ${rp.asof.slice(0, 7)} · mensual, % interanual`;
  const rpChart = makeChart($("rp-chart"), $("rp-tip"), $("rp-chart-readout"), () => {
    const series = [];
    if ($("rp-show-ctrl").checked) series.push({ label: "Grupo de control i.a.", color: "#14532d",
      width: 2.2, data: RP.series.ctrl, fmt: v => signed(v, 1) + "%" });
    if ($("rp-show-pce").checked) series.push({ label: "PCE nominal i.a.", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: RP.series.pce, fmt: v => signed(v, 1) + "%" });
    if ($("rp-show-real").checked) series.push({ label: "PCE real aprox. i.a.", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: RP.series.real, fmt: v => signed(v, 1) + "%" });
    return { dates: RP.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["rp-show-ctrl", "rp-show-pce", "rp-show-real"].forEach(id =>
    $(id).addEventListener("change", () => rpChart.draw()));
  rpChart.draw();
  $("rp-bucket-table").querySelector("tbody").innerHTML =
    RP.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td>${signed(b.ctrl3_median_pct, 1)}%</td>` +
      `<td class="${cls(b.pce_real_fwd3_median_pct)}">${signed(b.pce_real_fwd3_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("rp-component-table").querySelector("tbody").innerHTML =
    RP.components.map(c =>
      `<tr><td>${c.component}</td><td>${fmt(c.level_bn, 0)}</td>` +
      `<td>${fmt(c.share_pct, 0)}%</td>` +
      `<td class="${cls(c.yoy_pct)}">${signed(c.yoy_pct, 1)}%</td>` +
      `<td class="${cls(c.mom_pct)}">${signed(c.mom_pct, 1)}%</td></tr>`).join("");
  $("rp-facts").textContent =
    `Titular engañoso al corte: gasolina ${signed(RP.components[2].yoy_pct, 0)}% interanual ` +
    `mueve el minorista total (${signed(rp.retail_yoy_pct, 1)}%) sin mover el control. ` +
    `Bienes ${fmt(rp.goods_share_pct, 0)}% del PCE creciendo ${signed(rp.goods_yoy_pct, 1)}% ` +
    `nominal contra servicios ${signed(rp.services_yoy_pct, 1)}%; precios PCE ` +
    `${signed(rp.pce_price_yoy_pct, 1)}% interanual. PCE real = nominal/PCEPI, aproximación ` +
    `declarada, no la serie encadenada BEA. Código: macro/retail_control_pce.py.`;

  /* ================= XC. Confianza empresarial ================= */
  const bc = BC.current;
  $("bc-intro").innerHTML =
    `El optimismo NFIB no está en FRED (OPTIMISM, NFIB y SBOI verificados sin serie) y la ` +
    `confianza CEO no tiene fuente gratuita verificada: proxy declarado, la fábrica ` +
    `encuestada. Filadelfia marca <strong>${signed(bc.philly, 1)}</strong> al ` +
    `${bc.asof.slice(0, 7)} (percentil ${fmt(bc.philly_percentile, 0)} desde 1968, media ` +
    `3 meses ${signed(bc.philly_3m_avg, 0)}) y Empire State ${signed(bc.empire, 1)} ` +
    `(percentil ${fmt(bc.empire_percentile, 0)}); media de difusión ` +
    `${signed(bc.avg_diffusion, 1)}, corr. entre ambas ${fmt(bc.corr_philly_empire, 2)}. ` +
    `La OCDE terminó en ${bc.oecd_asof.slice(0, 7)} (${fmt(bc.oecd_last, 0)}) y el ` +
    `consumidor Michigan está en ${fmt(bc.umcsent, 0)}: la empresa manufacturera respira ` +
    `mejor que el hogar. El nivel ordena producción y recesión; no ordena la bolsa ` +
    `(corr. con SPY a 6 meses ${fmt(bc.corr_philly_spy_fwd6, 2)}).`;
  numbers("bc-numbers", [
    ["Filadelfia", signed(bc.philly, 1), cls(bc.philly)],
    ["Empire State", signed(bc.empire, 1), cls(bc.empire)],
    ["Media difusión", signed(bc.avg_diffusion, 1), cls(bc.avg_diffusion)],
    ["Percentil Filadelfia", fmt(bc.philly_percentile, 0), ""],
  ]);
  function bizConfRow(level) {
    return nearest(BC.scenario_grid, "philly", level);
  }
  function renderBcScenario() {
    const r = bizConfRow(Number($("bc-scenario").value));
    $("bc-scenario-out").textContent = signed(r.philly, 0);
    $("bc-readout").textContent =
      `Filadelfia en ${signed(r.philly, 0)} = bucket «${r.bucket}» (${fmt(r.months, 0)} meses ` +
      `desde 1968, rezago 1 mes): la producción industrial de los 6 meses siguientes creció ` +
      `mediana ${signed(r.indpro_fwd6_median_pct, 1)}% anualizada, SPY rindió mediano ` +
      `${signed(r.spy_fwd6_median_pct, 1)}% a 6 meses y hubo recesión el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado). Pesimismo fabril avisa de ` +
      `recesión y, a la vez, de bolsa ya castigada: consulta histórica, no señal.`;
    return r.indpro_fwd6_median_pct;
  }
  $("bc-scenario").addEventListener("input", renderBcScenario);
  $("bc-controls").addEventListener("submit", e => e.preventDefault());
  renderBcScenario();
  $("bc-note").textContent = `1990 → ${bc.asof.slice(0, 7)} · mensual, difusión (Empire desde 2001)`;
  const bcChart = makeChart($("bc-chart"), $("bc-tip"), $("bc-chart-readout"), () => {
    const series = [];
    if ($("bc-show-philly").checked) series.push({ label: "Filadelfia", color: "#14532d",
      width: 2.2, data: BC.series.philly, fmt: v => signed(v, 0) });
    if ($("bc-show-empire").checked) series.push({ label: "Empire State", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: BC.series.empire, fmt: v => signed(v, 0) });
    return { dates: BC.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) };
  });
  ["bc-show-philly", "bc-show-empire"].forEach(id =>
    $(id).addEventListener("change", () => bcChart.draw()));
  bcChart.draw();
  $("bc-bucket-table").querySelector("tbody").innerHTML =
    BC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.indpro_fwd6_median_pct)}">${signed(b.indpro_fwd6_median_pct, 1)}%</td>` +
      `<td class="${cls(b.payems_fwd6_median_pct)}">${signed(b.payems_fwd6_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd6_median_pct)}">${signed(b.spy_fwd6_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("bc-era-table").querySelector("tbody").innerHTML =
    BC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td>${signed(e.philly_median, 0)}</td>` +
      `<td>${fmt(e.share_negative_pct, 0)}%</td></tr>`).join("");
  $("bc-facts").textContent =
    `Filadelfia negativo el ${fmt(bc.share_negative_pct, 0)}% de los meses desde 1968; corr. ` +
    `con la producción industrial a 6 meses ${fmt(bc.corr_philly_ind_fwd6, 2)}. Esto no es ` +
    `la pequeña empresa ni el CEO: es manufactura regional de dos distritos Fed, y el bucket ` +
    `de contracción concentra recesiones ya en marcha. Código: macro/business_confidence_proxy.py.`;

  /* ================= XCI. XLU como proxy de bono ================= */
  const ut = UT.current;
  $("ut-intro").innerHTML =
    `Utilities contra el bono largo, bloque común desde ${ut.start.slice(0, 4)}: XLU rindió ` +
    `<strong>${fmt(ut.xlu.multiple, 1)}×, CAGR ${fmt(ut.xlu.cagr_pct, 1)}%</strong> contra SPY ` +
    `${fmt(ut.spy.multiple, 1)}×, ${fmt(ut.spy.cagr_pct, 1)}% y TLT ${fmt(ut.tlt.multiple, 1)}×, ` +
    `${fmt(ut.tlt.cagr_pct, 1)}% (ratio XLU/SPY en ${fmt(ut.ratio_end, 2)} tras pico ` +
    `${fmt(ut.ratio_max, 2)} en ${ut.ratio_max_date.slice(0, 7)}). Su beta al cambio mensual ` +
    `del 10 años es <strong>${signed(ut.beta_xlu_10, 1)}% por pp</strong> (rodante 36 meses ` +
    `${signed(ut.beta_roll36, 1)}; TLT ${signed(ut.beta_tlt_10, 0)}, SPY ` +
    `${signed(ut.beta_spy_10, 1)}): signo de bono, tamaño de acción defensiva. Yield de ` +
    `distribución ${fmt(ut.xlu_dist_yield_pct, 1)}% contra SPY ` +
    `${fmt(ut.spy_dist_yield_pct, 1)}%, con el 10 años en ${fmt(ut.y10_pct, 2)}% ` +
    `(media mensual).`;
  numbers("ut-numbers", [
    ["XLU CAGR", fmt(ut.xlu.cagr_pct, 1) + "%", cls(ut.xlu.cagr_pct)],
    ["SPY CAGR", fmt(ut.spy.cagr_pct, 1) + "%", cls(ut.spy.cagr_pct)],
    ["Beta XLU a Δ10a", signed(ut.beta_xlu_10, 1) + "%/pp", cls(ut.beta_xlu_10)],
    ["Yield dist. XLU", fmt(ut.xlu_dist_yield_pct, 1) + "%", ""],
  ]);
  function utilitiesRow(change) {
    return nearest(UT.scenario_grid, "d10_pp", change);
  }
  function renderUtScenario() {
    const r = utilitiesRow(Number($("ut-scenario").value));
    $("ut-scenario-out").textContent = signed(r.d10_pp, 2) + " pp";
    $("ut-readout").textContent =
      `Si el rendimiento a 10 años se moviera ${signed(r.d10_pp, 2)} pp en un mes, la beta ` +
      `completa (${signed(ut.beta_xlu_10, 2)}%/pp) implicaría XLU ` +
      `${signed(r.xlu_implied_beta_pct, 1)}% y la rodante 36 meses ` +
      `(${signed(ut.beta_roll36, 2)}%/pp) ${signed(r.xlu_implied_roll_pct, 1)}%: aritmética ` +
      `beta × cambio, sin alfa — y el alfa histórico fue ${signed(ut.alpha_xlu_pct, 2)}% ` +
      `mensual. No es duración publicada ni previsión de tipos.`;
    return r.xlu_implied_beta_pct;
  }
  $("ut-scenario").addEventListener("input", renderUtScenario);
  $("ut-controls").addEventListener("submit", e => e.preventDefault());
  renderUtScenario();
  $("ut-note").textContent = `${ut.start.slice(0, 4)} → ${ut.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const utChart = makeChart($("ut-chart"), $("ut-tip"), $("ut-chart-readout"), () => {
    const series = [];
    if ($("ut-show-xlu").checked) series.push({ label: "XLU utilities", color: "#14532d",
      width: 2.2, data: UT.series.xlu, fmt: v => fmt(v, 2) + "×" });
    if ($("ut-show-spy").checked) series.push({ label: "SPY", color: "#8c2f1b",
      width: 2.0, data: UT.series.spy, fmt: v => fmt(v, 2) + "×" });
    if ($("ut-show-tlt").checked) series.push({ label: "TLT", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: UT.series.tlt, fmt: v => fmt(v, 2) + "×" });
    return { dates: UT.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["ut-show-xlu", "ut-show-spy", "ut-show-tlt"].forEach(id =>
    $(id).addEventListener("change", () => utChart.draw()));
  utChart.draw();
  $("ut-asset-table").querySelector("tbody").innerHTML =
    UT.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td class="${cls(a.beta_d10)}">${signed(a.beta_d10, 1)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td></tr>`).join("");
  $("ut-bucket-table").querySelector("tbody").innerHTML =
    UT.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.xlu_median_pct)}">${signed(b.xlu_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_median_pct)}">${signed(b.spy_median_pct, 1)}%</td>` +
      `<td class="${cls(b.tlt_median_pct)}">${signed(b.tlt_median_pct, 1)}%</td>` +
      `<td>${fmt(b.xlu_win_spy_pct, 0)}%</td></tr>`).join("");
  $("ut-facts").textContent =
    `Betas por era (XLU a Δ10a): ${UT.eras.map(e =>
      `${e.era} ${signed(e.beta_xlu_10, 1)}`).join("; ")} — la era reciente triplica la ` +
    `completa. Corr. XLU-TLT ${fmt(ut.corr_xlu_tlt, 2)} contra XLU-SPY ` +
    `${fmt(ut.corr_xlu_spy, 2)} (beta a SPY ${fmt(ut.beta_xlu_spy, 2)}): defensiva bursátil ` +
    `con sesgo a tipos, no sustituto del bono. Yield de distribución TTM, no SEC. ` +
    `Código: strategies/utilities_bond_proxy.py.`;

  /* ================= XCII. VYMI vs VXUS ================= */
  const iy = IY.current;
  $("vd-intro").innerHTML =
    `Dividendo internacional alto contra internacional amplio desde ${iy.start.slice(0, 4)} ` +
    `(sin GFC en muestra): VYMI rindió <strong>${fmt(iy.vymi.multiple, 1)}×, CAGR ` +
    `${fmt(iy.vymi.cagr_pct, 1)}%</strong> contra VXUS ${fmt(iy.vxus.multiple, 1)}×, ` +
    `${fmt(iy.vxus.cagr_pct, 1)}% y SPY ${fmt(iy.spy.multiple, 1)}×, ` +
    `${fmt(iy.spy.cagr_pct, 1)}%. Yield de distribución ${fmt(iy.vymi_dist_yield_pct, 1)}% ` +
    `contra ${fmt(iy.vxus_dist_yield_pct, 1)}% (brecha ${signed(iy.yield_gap_pp, 1)} pp) sin ` +
    `trampa en esta década: el solo precio también acompañó ` +
    `(${fmt(iy.vymi_price_multiple, 2)}× contra ${fmt(iy.vxus_price_multiple, 2)}×) y la ` +
    `distribución por acción creció ${signed(iy.vymi_dist_growth_pct, 1)}% anual ` +
    `2017→2025, igual que VXUS. El peaje fue el riesgo: drawdown mensual ` +
    `${fmt(iy.vymi.max_dd_monthly_pct, 0)}% y peor mes ${fmt(iy.vymi.worst_month_pct, 0)}%.`;
  numbers("vd-numbers", [
    ["VYMI CAGR", fmt(iy.vymi.cagr_pct, 1) + "%", cls(iy.vymi.cagr_pct)],
    ["VXUS CAGR", fmt(iy.vxus.cagr_pct, 1) + "%", cls(iy.vxus.cagr_pct)],
    ["Brecha de yield", signed(iy.yield_gap_pp, 1) + " pp", ""],
    ["Exceso 36 meses", signed(iy.excess36_pct, 1) + "%", cls(iy.excess36_pct)],
  ]);
  function intlYieldRow(weight) {
    return nearest(IY.scenario_grid, "weight_vymi_pct", weight);
  }
  function renderIyScenario() {
    const r = intlYieldRow(Number($("vd-scenario").value));
    $("vd-scenario-out").textContent = fmt(r.weight_vymi_pct, 0) + "%";
    $("vd-readout").textContent =
      `Mezcla ${fmt(r.weight_vymi_pct, 0)}% VYMI / ${fmt(100 - r.weight_vymi_pct, 0)}% VXUS ` +
      `rebalanceada cada mes desde ${iy.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni retenciones por país. En esta década ` +
      `más VYMI fue más retorno y más drawdown: historia de un régimen, no prima prometida.`;
    return r.cagr_pct;
  }
  $("vd-scenario").addEventListener("input", renderIyScenario);
  $("vd-controls").addEventListener("submit", e => e.preventDefault());
  renderIyScenario();
  $("vd-note").textContent = `${iy.start.slice(0, 4)} → ${iy.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const iyChart = makeChart($("vd-chart"), $("vd-tip"), $("vd-chart-readout"), () => {
    const series = [];
    if ($("vd-show-vymi").checked) series.push({ label: "VYMI", color: "#14532d",
      width: 2.2, data: IY.series.vymi, fmt: v => fmt(v, 2) + "×" });
    if ($("vd-show-vxus").checked) series.push({ label: "VXUS", color: "#8c2f1b",
      width: 2.0, data: IY.series.vxus, fmt: v => fmt(v, 2) + "×" });
    if ($("vd-show-spy").checked) series.push({ label: "SPY", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: IY.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: IY.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["vd-show-vymi", "vd-show-vxus", "vd-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => iyChart.draw()));
  iyChart.draw();
  $("vd-asset-table").querySelector("tbody").innerHTML =
    IY.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.price_multiple, 2)}×</td>` +
      `<td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td class="${cls(a.dist_growth_pct)}">${signed(a.dist_growth_pct, 1)}%</td></tr>`).join("");
  $("vd-era-table").querySelector("tbody").innerHTML =
    IY.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.vymi_pct)}">${signed(e.vymi_pct, 0)}%</td>` +
      `<td class="${cls(e.vxus_pct)}">${signed(e.vxus_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_vxus, 2)}</td></tr>`).join("");
  $("vd-facts").textContent =
    `Beta VYMI a VXUS ${fmt(iy.beta_vxus, 2)} (rodante ${fmt(iy.beta_roll36, 2)}), corr. ` +
    `${fmt(iy.corr_vxus, 2)}; gana el ${fmt(iy.win_months_pct, 0)}% de los meses y el ` +
    `${fmt(iy.excess36_win_pct, 0)}% de las ventanas de 36 meses (mediana ` +
    `${signed(iy.excess36_median_pct, 1)}%). Ratio relativo en máximo al corte ` +
    `(${fmt(iy.ratio_end, 2)}): comprar el yield tras una década ganadora no es comprar ` +
    `barato. Sin retenciones por país. Código: strategies/intl_dividend_yield_trap.py.`;

  window.FA_WAVE21 = { retailRow, bizConfRow, utilitiesRow, intlYieldRow };
})();
