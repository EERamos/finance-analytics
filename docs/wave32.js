"use strict";
/* Finance Analytics ola 32 — gasto federal por función
   (CXLIII, flujos ya en CXXIX, impuestos en CXXXIX),
   contribución de exportaciones netas al PIB real (CXLIV,
   apertura CXXX, precios CXXXV, volúmenes CXL), esports
   NERD/HERO (CXLV, ESPO contraste, comisiones declaradas) y
   mercado total VTI/ITOT (CXLVI, comisiones 0,03% declaradas).
   Datos reales FRED/yfinance; escenarios = consulta de tabla
   o mezcla histórica etiquetada. Validado en
   tests/validate_wave32.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const FE = window.FEDEXP_DATA, NX = window.NETEXPORTS_DATA,
        GM = window.GAMING_DATA, TM = window.TOTALMARKET_DATA;
  if (!FE || !NX || !GM || !TM) {
    $("fe-intro").textContent = "No se pudieron cargar los datos de la ola 32. " +
      "Ejecuta macro/federal_expenditure_composition.py, " +
      "macro/net_exports_contribution.py, " +
      "strategies/esports_gaming_nerd_hero.py y " +
      "strategies/total_market_vti_itot.py.";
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

  /* tira de edición CXLIII–CXLVI */
  $("strip-fedexp").textContent =
    `intereses ${fmt(FE.current.interest_share_pct, 1)}% del gasto fed. · defensa ${fmt(FE.current.defense_share_pct, 0)}%`;
  $("strip-netexports").textContent =
    `netas ${signed(NX.current.net_pp, 1)} pp al PIB · PIB ${signed(NX.current.gdp_pct, 1)}% SAAR`;
  $("strip-gaming").textContent =
    `NERD ${fmt(GM.current.nerd.cagr_pct, 1)}% vs HERO ${fmt(GM.current.hero.cagr_pct, 1)}% CAGR`;
  $("strip-totalmarket").textContent =
    `VTI ${fmt(TM.current.vti.cagr_pct, 1)}% vs ITOT ${fmt(TM.current.itot.cagr_pct, 1)}% CAGR`;

  /* ============ CXLIII. Gasto federal por función ============ */
  const fe = FE.current;
  $("fe-intro").innerHTML =
    `En qué se va el gasto federal, al ${fe.asof.slice(0, 7)}: gasto corriente ` +
    `<strong>${fmt(fe.total_gdp_pct, 1)}% del PIB (percentil ` +
    `${fmt(fe.total_gdp_percentile, 0)} desde 1947)</strong>. Por función, sobre ` +
    `ese gasto: Seguridad Social ${fmt(fe.social_share_pct, 1)}%, salud ` +
    `(Medicare+Medicaid, cota alta federal) ${fmt(fe.health_share_pct, 1)}%, ` +
    `intereses ${fmt(fe.interest_share_pct, 1)}% (percentil ` +
    `${fmt(fe.interest_share_percentile, 0)}) y defensa (consumo+inversión) ` +
    `${fmt(fe.defense_share_pct, 1)}%: intereses menos defensa ` +
    `${signed(fe.interest_vs_defense_pp, 1)} pp. Flujos ya en CXXIX e impuestos ` +
    `en CXXXIX. Defensa y salud, corr. ${fmt(fe.corr_defense_health_share, 2)}; ` +
    `forward SPY ${fmt(fe.corr_forward_spy, 2)}: composición, no señal.`;
  numbers("fe-numbers", [
    ["Gasto fed.", fmt(fe.total_gdp_pct, 1) + "% PIB", ""],
    ["Seg. Social", fmt(fe.social_share_pct, 1) + "% gasto", ""],
    ["Salud", fmt(fe.health_share_pct, 1) + "% gasto", ""],
    ["Intereses", fmt(fe.interest_share_pct, 1) + "% gasto", ""],
  ]);
  function fedExpRow(v) { return nearest(FE.scenario_grid, "interest_share_pct", v); }
  function renderFeScenario() {
    const r = fedExpRow(Number($("fe-scenario").value));
    $("fe-scenario-out").textContent = fmt(r.interest_share_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("fe-readout").textContent =
      `Intereses al ${fmt(r.interest_share_pct, 1)}% del gasto federal = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Cuota de intereses alta = tipos/deuda: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("fe-scenario").addEventListener("input", renderFeScenario);
  $("fe-controls").addEventListener("submit", e => e.preventDefault());
  renderFeScenario();
  $("fe-note").textContent = `1947 → ${fe.asof.slice(0, 7)} · trimestral, % del gasto corriente`;
  const feChart = makeChart($("fe-chart"), $("fe-tip"), $("fe-chart-readout"), () => {
    const series = [];
    if ($("fe-show-defense").checked) series.push({ label: "Defensa", color: "#14532d",
      width: 2.2, data: FE.series.defense, fmt: v => fmt(v, 1) + "%" });
    if ($("fe-show-social").checked) series.push({ label: "Seg. Social", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: FE.series.social, fmt: v => fmt(v, 1) + "%" });
    if ($("fe-show-health").checked) series.push({ label: "Salud", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: FE.series.health, fmt: v => fmt(v, 1) + "%" });
    if ($("fe-show-interest").checked) series.push({ label: "Intereses", color: "#31556e",
      width: 1.6, dash: [8, 3], data: FE.series.interest, fmt: v => fmt(v, 1) + "%" });
    return { dates: FE.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["fe-show-defense", "fe-show-social", "fe-show-health", "fe-show-interest"].forEach(id =>
    $(id).addEventListener("change", () => feChart.draw()));
  feChart.draw();
  $("fe-bucket-table").querySelector("tbody").innerHTML =
    FE.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("fe-era-table").querySelector("tbody").innerHTML =
    FE.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.total_gdp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.defense_median_pct, 1)}%</td>` +
      `<td>${fmt(e.social_median_pct, 1)}%</td>` +
      `<td>${fmt(e.health_median_pct, 1)}%</td>` +
      `<td>${fmt(e.interest_median_pct, 1)}%</td></tr>`).join("");
  $("fe-facts").textContent =
    `Sobre PIB: defensa ${fmt(fe.defense_gdp_pct, 1)}%, Seguridad Social ` +
    `${fmt(fe.social_gdp_pct, 1)}%, salud ${fmt(fe.health_gdp_pct, 1)}% e intereses ` +
    `${fmt(fe.interest_gdp_pct, 1)}%. Medicare ${fmt(fe.medicare_share_pct, 1)}% y ` +
    `Medicaid ${fmt(fe.medicaid_share_pct, 1)}% del gasto (Medicaid compartido: ` +
    `salud es cota alta federal); defensa incluye inversión, así que las cuatro ` +
    `funciones suman ${fmt(fe.assigned_share_pct, 1)}% aproximado, no una identidad. ` +
    `Beneficios sociales federales ${fmt(fe.benefits_share_pct, 1)}% y transferencias ` +
    `${fmt(fe.transfers_share_pct, 1)}%. Intereses i.a. ${signed(fe.interest_yoy_pct, 1)}%, ` +
    `salud ${signed(fe.health_yoy_pct, 1)}%, defensa ${signed(fe.defense_yoy_pct, 1)}%. ` +
    `Defensa llegó al ${fmt(fe.defense_share_max_pct, 1)}% en ` +
    `${fe.defense_share_max_date.slice(0, 7)}; intereses al ` +
    `${fmt(fe.interest_share_max_pct, 1)}% en ${fe.interest_share_max_date.slice(0, 7)}. ` +
    `Código: macro/federal_expenditure_composition.py.`;

  /* ============ CXLIV. Exportaciones netas, contribución ============ */
  const nx = NX.current;
  $("nx-intro").innerHTML =
    `Aritmética del PIB, al ${nx.asof.slice(0, 7)}: las exportaciones netas ` +
    `aportaron <strong>${signed(nx.net_pp, 2)} pp (percentil ` +
    `${fmt(nx.net_percentile, 0)} desde 1947; exportaciones ${signed(nx.exp_pp, 2)} pp, ` +
    `importaciones ${signed(nx.imp_pp, 2)} pp con signo BEA)</strong> a un PIB real ` +
    `de ${signed(nx.gdp_pct, 1)}% SAAR: sin sector exterior, ` +
    `${signed(nx.domestic_pp, 1)} pp. Consumo ${signed(nx.pce_pp, 1)} pp, inversión ` +
    `${signed(nx.inv_pp, 1)} pp, gobierno ${signed(nx.gov_pp, 1)} pp. Apertura ya en ` +
    `CXXX, precios en CXXXV y volúmenes en CXL. Forward SPY ` +
    `${fmt(nx.corr_forward_spy, 2)}: contribución, no señal.`;
  numbers("nx-numbers", [
    ["Netas", signed(nx.net_pp, 2) + " pp", cls(nx.net_pp)],
    ["PIB real", signed(nx.gdp_pct, 1) + "% SAAR", cls(nx.gdp_pct)],
    ["Sin exterior", signed(nx.domestic_pp, 1) + " pp", ""],
    ["Mediana netas", signed(nx.net_median_pp, 2) + " pp", ""],
  ]);
  function netExpRow(v) { return nearest(NX.scenario_grid, "net_pp", v); }
  function renderNxScenario() {
    const r = netExpRow(Number($("nx-scenario").value));
    $("nx-scenario-out").textContent = signed(r.net_pp, 2) + " pp";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("nx-readout").textContent =
      `Contribución neta supuesta de ${signed(r.net_pp, 2)} pp = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Que reste hoy no anuncia mañana: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("nx-scenario").addEventListener("input", renderNxScenario);
  $("nx-controls").addEventListener("submit", e => e.preventDefault());
  renderNxScenario();
  $("nx-note").textContent = `1947 → ${nx.asof.slice(0, 7)} · trimestral, pp SAAR`;
  const nxChart = makeChart($("nx-chart"), $("nx-tip"), $("nx-chart-readout"), () => {
    const series = [];
    if ($("nx-show-net").checked) series.push({ label: "Netas", color: "#14532d",
      width: 2.2, data: NX.series.net, fmt: v => signed(v, 2) + " pp" });
    if ($("nx-show-exp").checked) series.push({ label: "Exportaciones", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: NX.series.exp, fmt: v => signed(v, 2) + " pp" });
    if ($("nx-show-imp").checked) series.push({ label: "Importaciones", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: NX.series.imp, fmt: v => signed(v, 2) + " pp" });
    return { dates: NX.series.dates, series, yFmt: v => fmt(v, 0) + " pp" };
  });
  ["nx-show-net", "nx-show-exp", "nx-show-imp"].forEach(id =>
    $(id).addEventListener("change", () => nxChart.draw()));
  nxChart.draw();
  $("nx-bucket-table").querySelector("tbody").innerHTML =
    NX.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("nx-era-table").querySelector("tbody").innerHTML =
    NX.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${signed(e.net_median_pp, 2)} pp</td>` +
      `<td>${signed(e.net_mean_pp, 2)} pp</td>` +
      `<td>${fmt(e.positive_share_pct, 0)}%</td>` +
      `<td>${fmt(e.gdp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.abs_median_pp, 2)} pp</td></tr>`).join("");
  $("nx-facts").textContent =
    `Media de 4 trimestres ${signed(nx.net_4q_mean_pp, 2)} pp; media histórica ` +
    `${signed(nx.net_mean_pp, 2)} pp y contribución positiva el ` +
    `${fmt(nx.positive_share_pct, 0)}% de trimestres, con |netas| mediana de ` +
    `${fmt(nx.abs_median_pp, 2)} pp. Extremos: ${signed(nx.net_max_pp, 1)} pp en ` +
    `${nx.net_max_date.slice(0, 7)} y ${signed(nx.net_min_pp, 1)} pp en ` +
    `${nx.net_min_date.slice(0, 7)} (trimestres de pandemia/importaciones ` +
    `adelantadas, no tendencia). Identidad X+M−netas: error máximo ` +
    `${fmt(nx.identity_max_err_pp, 2)} pp; suma de contribuciones contra PIB ` +
    `${fmt(nx.sum_max_err_pp, 2)} pp. Corr. netas-PIB contemporánea ` +
    `${fmt(nx.corr_net_gdp, 2)}. Bienes/servicios por separado no existen con ` +
    `código RY en FRED: solo total, declarado. Código: macro/net_exports_contribution.py.`;

  /* ============ CXLV. Esports NERD/HERO ============ */
  const gm = GM.current;
  $("gm-intro").innerHTML =
    `Videojuegos y esports cotizados, desde ${gm.start.slice(0, 4)}: NERD rindió ` +
    `<strong>${fmt(gm.nerd.multiple, 2)}×, CAGR ${fmt(gm.nerd.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(gm.nerd.vol_pct, 0)}% y DD mensual ${fmt(gm.nerd.max_dd_monthly_pct, 0)}%; ` +
    `HERO ${fmt(gm.hero.multiple, 2)}×, ${fmt(gm.hero.cagr_pct, 1)}%; ESPO (contraste) ` +
    `${fmt(gm.espo.cagr_pct, 1)}%, QQQ ${fmt(gm.qqq.cagr_pct, 1)}% y SPY ` +
    `${fmt(gm.spy.cagr_pct, 1)}%. Corr. NERD-HERO ${fmt(gm.corr_nerd_hero, 2)}, con ESPO ` +
    `${fmt(gm.corr_nerd_espo, 2)}: nicho de comunicaciones, betas a SPY ` +
    `${fmt(gm.beta_nerd_spy, 2)}/${fmt(gm.beta_hero_spy, 2)}. Comisiones declaradas ` +
    `NERD/HERO 0,50% y ESPO 0,55%.`;
  numbers("gm-numbers", [
    ["NERD CAGR", fmt(gm.nerd.cagr_pct, 1) + "%", cls(gm.nerd.cagr_pct)],
    ["HERO CAGR", fmt(gm.hero.cagr_pct, 1) + "%", cls(gm.hero.cagr_pct)],
    ["Corr. NERD-HERO", fmt(gm.corr_nerd_hero, 2), ""],
    ["DD mensual NERD", fmt(gm.nerd.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function gamingRow(w) { return nearest(GM.scenario_grid, "weight_nerd_pct", w); }
  function renderGmScenario() {
    const r = gamingRow(Number($("gm-scenario").value));
    $("gm-scenario-out").textContent = fmt(r.weight_nerd_pct, 0) + "%";
    $("gm-readout").textContent =
      `Mezcla ${fmt(r.weight_nerd_pct, 0)}% NERD / ${fmt(100 - r.weight_nerd_pct, 0)}% ` +
      `HERO rebalanceada cada mes desde ${gm.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(gm.corr_nerd_hero, 2)} mezclar reparte el envoltorio, no el riesgo ` +
      `de nicho: historia desde 2019, sin GFC.`;
    return r.cagr_pct;
  }
  $("gm-scenario").addEventListener("input", renderGmScenario);
  $("gm-controls").addEventListener("submit", e => e.preventDefault());
  renderGmScenario();
  $("gm-note").textContent = `${gm.start.slice(0, 4)} → ${gm.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const gmChart = makeChart($("gm-chart"), $("gm-tip"), $("gm-chart-readout"), () => {
    const series = [];
    if ($("gm-show-nerd").checked) series.push({ label: "NERD videojuegos", color: "#14532d",
      width: 2.2, data: GM.series.nerd, fmt: v => fmt(v, 2) + "×" });
    if ($("gm-show-hero").checked) series.push({ label: "HERO esports", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: GM.series.hero, fmt: v => fmt(v, 2) + "×" });
    if ($("gm-show-espo").checked) series.push({ label: "ESPO contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: GM.series.espo, fmt: v => fmt(v, 2) + "×" });
    return { dates: GM.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["gm-show-nerd", "gm-show-hero", "gm-show-espo"].forEach(id =>
    $(id).addEventListener("change", () => gmChart.draw()));
  gmChart.draw();
  $("gm-asset-table").querySelector("tbody").innerHTML =
    GM.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("gm-era-table").querySelector("tbody").innerHTML =
    GM.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.nerd_pct)}">${signed(e.nerd_pct, 0)}%</td>` +
      `<td class="${cls(e.hero_pct)}">${signed(e.hero_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_nerd_spy, 2)}</td><td>${fmt(e.beta_hero_spy, 2)}</td></tr>`).join("");
  $("gm-facts").textContent =
    `ESPO en su propio bloque desde ${gm.espo_own_start.slice(0, 7)}: ` +
    `${fmt(gm.espo_own.multiple, 2)}×, CAGR ${fmt(gm.espo_own.cagr_pct, 1)}% ` +
    `(no comparable). Beta rodante NERD a SPY ` +
    `${fmt(gm.beta_roll36, 2)} (mediana ${fmt(gm.beta_roll36_median, 2)}); exceso ` +
    `NERD/HERO a 36 meses ${signed(gm.excess36_pct, 1)}%. Yield de distribución ` +
    `NERD ${fmt(gm.nerd_dist_yield_pct, 1)}% y HERO ${fmt(gm.hero_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC; distribuciones irregulares). ` +
    `Código: strategies/esports_gaming_nerd_hero.py.`;

  /* ============ CXLVI. Mercado total VTI/ITOT ============ */
  const tm = TM.current;
  $("tm-intro").innerHTML =
    `Mercado total de EE. UU., desde ${tm.start.slice(0, 4)}: VTI rindió ` +
    `<strong>${fmt(tm.vti.multiple, 1)}×, CAGR ${fmt(tm.vti.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(tm.vti.vol_pct, 1)}%; ITOT ${fmt(tm.itot.multiple, 1)}×, ` +
    `${fmt(tm.itot.cagr_pct, 1)}%; SPY (contraste large) ${fmt(tm.spy.cagr_pct, 1)}% y ` +
    `QQQ ${fmt(tm.qqq.cagr_pct, 1)}%. Betas a SPY ${fmt(tm.beta_vti_spy, 2)}/` +
    `${fmt(tm.beta_itot_spy, 2)}, corr. VTI-ITOT ${fmt(tm.corr_vti_itot, 2)}: mismo ` +
    `mercado, dos envoltorios. Comisiones declaradas VTI/ITOT 0,03%/0,03%; ` +
    `yield de distribución ` +
    `${fmt(tm.vti_dist_yield_pct, 1)}% contra ${fmt(tm.itot_dist_yield_pct, 1)}%.`;
  numbers("tm-numbers", [
    ["VTI CAGR", fmt(tm.vti.cagr_pct, 1) + "%", cls(tm.vti.cagr_pct)],
    ["ITOT CAGR", fmt(tm.itot.cagr_pct, 1) + "%", cls(tm.itot.cagr_pct)],
    ["Corr. VTI-ITOT", fmt(tm.corr_vti_itot, 2), ""],
    ["Tracking error", fmt(tm.tracking_te_pct, 2) + "%", ""],
  ]);
  function totalRow(w) { return nearest(TM.scenario_grid, "weight_vti_pct", w); }
  function renderTmScenario() {
    const r = totalRow(Number($("tm-scenario").value));
    $("tm-scenario-out").textContent = fmt(r.weight_vti_pct, 0) + "%";
    $("tm-readout").textContent =
      `Mezcla ${fmt(r.weight_vti_pct, 0)}% VTI / ${fmt(100 - r.weight_vti_pct, 0)}% ` +
      `ITOT rebalanceada cada mes desde ${tm.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(tm.corr_vti_itot, 2)} mezclar reparte el envoltorio, no el mercado: ` +
      `común con GFC incluida.`;
    return r.cagr_pct;
  }
  $("tm-scenario").addEventListener("input", renderTmScenario);
  $("tm-controls").addEventListener("submit", e => e.preventDefault());
  renderTmScenario();
  $("tm-note").textContent = `${tm.start.slice(0, 4)} → ${tm.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const tmChart = makeChart($("tm-chart"), $("tm-tip"), $("tm-chart-readout"), () => {
    const series = [];
    if ($("tm-show-vti").checked) series.push({ label: "VTI mercado total", color: "#14532d",
      width: 2.2, data: TM.series.vti, fmt: v => fmt(v, 2) + "×" });
    if ($("tm-show-itot").checked) series.push({ label: "ITOT mercado total", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: TM.series.itot, fmt: v => fmt(v, 2) + "×" });
    if ($("tm-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: TM.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: TM.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["tm-show-vti", "tm-show-itot", "tm-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => tmChart.draw()));
  tmChart.draw();
  $("tm-asset-table").querySelector("tbody").innerHTML =
    TM.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("tm-era-table").querySelector("tbody").innerHTML =
    TM.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.vti_pct)}">${signed(e.vti_pct, 0)}%</td>` +
      `<td class="${cls(e.itot_pct)}">${signed(e.itot_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_vti_spy, 2)}</td><td>${fmt(e.beta_itot_spy, 2)}</td></tr>`).join("");
  $("tm-facts").textContent =
    `VTI en su propio bloque desde ${tm.vti_own_start.slice(0, 7)}: ` +
    `${fmt(tm.vti_own.multiple, 1)}×, CAGR ${fmt(tm.vti_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(tm.vti_own.max_dd_monthly_pct, 0)}% (no comparable); SCHB propio ` +
    `desde ${tm.schb_own_start.slice(0, 7)}: CAGR ${fmt(tm.schb_own.cagr_pct, 1)}%. ` +
    `Diferencia mensual VTI−ITOT mediana ${signed(tm.tracking_diff_median_pp, 2)} pp, ` +
    `tracking error anualizado ${fmt(tm.tracking_te_pct, 2)}% (inflado por ` +
    `diferencias mensuales de 2012-08/09 en Yahoo) y VTI ganó el ` +
    `${fmt(tm.vti_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(tm.excess36_pct, 1)}%. Crecimiento de distribución 2010–2025 VTI ` +
    `${fmt(tm.vti_dist_growth_pct, 1)}% contra ITOT ${fmt(tm.itot_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/total_market_vti_itot.py.`;

  window.FA_WAVE32 = { fedExpRow, netExpRow, gamingRow, totalRow };
})();
