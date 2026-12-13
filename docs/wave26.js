"use strict";
/* Finance Analytics ola 26 — inventarios como contribución al PIB
   (CXIV, distinto del ratio de la LXXV), cuota de duraderos en el
   PCE (CXV), nube SKYY/WCLD (CXVI, distinto de ciberseguridad
   CXI y software IGV) y calidad/dividendo emergente QEMM/DGRE
   (CXVII, distinto de EMLC LXXI y VYMI XCII). Datos reales
   FRED/yfinance; escenarios = consulta de tabla o mezcla
   histórica etiquetada. Validado en tests/validate_wave26.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const IV = window.INVENTORYGDP_DATA, DU = window.DURABLES_DATA,
        CL = window.CLOUD_DATA, EQ = window.EMQUALITY_DATA;
  if (!IV || !DU || !CL || !EQ) {
    $("iv-intro").textContent = "No se pudieron cargar los datos de la ola 26. " +
      "Ejecuta macro/inventory_gdp_contribution.py, macro/pce_durables_share.py, " +
      "strategies/cloud_skyy_wcld.py y strategies/em_quality_dividend.py.";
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

  /* tira de edición CXIV–CXVII */
  $("strip-inventorygdp").textContent =
    `contribución inventarios ${signed(IV.current.contrib_pp, 1)} pp al PIB`;
  $("strip-durables").textContent =
    `duraderos ${fmt(DU.current.share_pct, 1)}% del PCE · real ${signed(DU.current.dur_real_yoy_pct, 1)}% i.a.`;
  $("strip-cloud").textContent =
    `SKYY ${fmt(CL.current.skyy.cagr_pct, 1)}% vs WCLD ${fmt(CL.current.wcld.cagr_pct, 1)}% CAGR`;
  $("strip-emquality").textContent =
    `QEMM ${fmt(EQ.current.qemm.cagr_pct, 1)}% vs DGRE ${fmt(EQ.current.dgre.cagr_pct, 1)}% CAGR`;

  /* ================= CXIV. Inventarios y PIB ================= */
  const iv = IV.current;
  $("iv-intro").innerHTML =
    `Flujo, no stock, al ${iv.asof.slice(0, 7)}: los inventarios privados ` +
    `<strong>aportaron ${signed(iv.contrib_pp, 1)} pp al crecimiento real del PIB ` +
    `(antes ${signed(iv.contrib_prev_pp, 1)} pp; flujo nominal ${fmt(iv.cbi_busd, 0)} ` +
    `miles M SAAR, real ${fmt(iv.cbic_busd, 0)})</strong> con el PIB creciendo ` +
    `${signed(iv.gdp_growth_pct, 1)}% anualizado. La contribución es aritmética del PIB, ` +
    `no una señal: corr. con el crecimiento del PIB ${fmt(iv.corr_pp_gdp_growth, 2)} ` +
    `contemporánea y forward con SPY a 4 trimestres ${fmt(iv.corr_forward_spy, 2)}. ` +
    `Liquidar existencias fue lo normal el ${fmt(iv.liquidation_share_pct, 0)}% de los ` +
    `trimestres desde 1947. El ratio inventarios/ventas ya mandó en la LXXV ` +
    `(ISRATIO ${fmt(iv.isr, 2)} al ${iv.isr_asof.slice(0, 7)}, contraste); aquí manda el flujo.`;
  numbers("iv-numbers", [
    ["Contribución al PIB", signed(iv.contrib_pp, 1) + " pp", cls(iv.contrib_pp)],
    ["Flujo nominal SAAR", fmt(iv.cbi_busd, 0) + " mil M", cls(iv.cbi_busd)],
    ["Corr. con crec. PIB", fmt(iv.corr_pp_gdp_growth, 2), ""],
    ["Corr. forward SPY", fmt(iv.corr_forward_spy, 2), ""],
  ]);
  function inventoryRow(pp) {
    return nearest(IV.scenario_grid, "contrib_pp", pp);
  }
  function renderIvScenario() {
    const r = inventoryRow(Number($("iv-scenario").value));
    $("iv-scenario-out").textContent = signed(r.contrib_pp, 2) + " pp";
    $("iv-readout").textContent =
      `Contribución de inventarios de ${signed(r.contrib_pp, 2)} pp = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano y hubo recesión ` +
      `en 4 trimestres el ${fmt(r.recession_share_pct, 0)}% de las veces (solapado; ` +
      `SPY solo submuestra desde 1993). ` +
      `Liquidar marca el golpe ya dado; acumular, el atracón por digerir: consulta histórica.`;
    return r.spy_fwd4_median_pct;
  }
  $("iv-scenario").addEventListener("input", renderIvScenario);
  $("iv-controls").addEventListener("submit", e => e.preventDefault());
  renderIvScenario();
  $("iv-note").textContent = `1947 → ${iv.asof.slice(0, 7)} · trimestral, pp al crecimiento real del PIB`;
  const ivChart = makeChart($("iv-chart"), $("iv-tip"), $("iv-chart-readout"), () => {
    const series = [];
    if ($("iv-show-pp").checked) series.push({ label: "Contribución trimestral", color: "#14532d",
      width: 2.0, data: IV.series.pp, fmt: v => signed(v, 1) + " pp" });
    if ($("iv-show-pp4").checked) series.push({ label: "Media 4 trimestres", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: IV.series.pp4, fmt: v => signed(v, 1) + " pp" });
    return { dates: IV.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + " pp" };
  });
  ["iv-show-pp", "iv-show-pp4"].forEach(id =>
    $(id).addEventListener("change", () => ivChart.draw()));
  ivChart.draw();
  $("iv-bucket-table").querySelector("tbody").innerHTML =
    IV.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd4_median_pct)}">${signed(b.spy_fwd4_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("iv-era-table").querySelector("tbody").innerHTML =
    IV.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td class="${cls(e.pp_median)}">${signed(e.pp_median, 1)} pp</td>` +
      `<td>${fmt(e.pp_std, 1)} pp</td>` +
      `<td>${fmt(e.liquidation_share_pct, 0)}%</td>` +
      `<td>${fmt(e.cbi_median_busd, 0)} mil M</td></tr>`).join("");
  $("iv-facts").textContent =
    `Extremos de contribución: ${signed(iv.contrib_max_pp, 1)} pp en ` +
    `${iv.contrib_max_date.slice(0, 7)} y ${signed(iv.contrib_min_pp, 1)} pp en ` +
    `${iv.contrib_min_date.slice(0, 7)} (desv. típica ${fmt(iv.contrib_std_pp, 1)} pp). ` +
    `Flujo real ${fmt(iv.cbi_share_gdp_pct, 1)}% del PIB real (encadenado, aproximado); ` +
    `stock empresarial ${fmt(iv.businv_trn, 1)} billones USD e ISRATIO ${fmt(iv.isr, 2)} ` +
    `de contraste (LXXV). Corr. con producción industrial ${fmt(iv.corr_pp_indpro, 2)}. ` +
    `Código: macro/inventory_gdp_contribution.py.`;

  /* ================= CXV. Duraderos en el PCE ================= */
  const du = DU.current;
  $("du-intro").innerHTML =
    `Lo posponible, al ${du.asof.slice(0, 7)}: los duraderos son el ` +
    `<strong>${fmt(du.share_pct, 1)}% del PCE (percentil ${fmt(du.share_percentile, 0)}; ` +
    `máximo ${fmt(du.share_max_pct, 1)}% en ${du.share_max_date.slice(0, 4)}, mínimo ` +
    `${fmt(du.share_min_pct, 1)}% en ${du.share_min_date.slice(0, 4)})</strong> con ` +
    `${fmt(du.dur_busd, 0)} miles M SAAR (${signed(du.dur_yoy_pct, 1)}% nominal ` +
    `interanual, ${signed(du.dur_real_yoy_pct, 1)}% real aproximado; su precio ` +
    `${signed(du.dur_price_yoy_pct, 1)}% contra PCEPI ${signed(du.pcepi_yoy_pct, 1)}%). ` +
    `Servicios ya son el ${fmt(du.serv_share_pct, 0)}% y no duraderos el ` +
    `${fmt(du.nondur_share_pct, 0)}%. La cuota coincide con el ciclo (corr. con el ` +
    `crecimiento del PCE ${fmt(du.corr_share_pce_yoy, 2)}) y forward con SPY ` +
    `${fmt(du.corr_forward_spy, 2)}. Bienes ya en LXXXIX y autos en CV; aquí la cuota.`;
  numbers("du-numbers", [
    ["Cuota duraderos/PCE", fmt(du.share_pct, 1) + "%", ""],
    ["Real aprox. i.a.", signed(du.dur_real_yoy_pct, 1) + "%", cls(du.dur_real_yoy_pct)],
    ["Precio duraderos i.a.", signed(du.dur_price_yoy_pct, 1) + "%", cls(du.dur_price_yoy_pct)],
    ["Corr. forward SPY", fmt(du.corr_forward_spy, 2), ""],
  ]);
  function durablesRow(yoy) {
    return nearest(DU.scenario_grid, "real_yoy_pct", yoy);
  }
  function renderDuScenario() {
    const r = durablesRow(Number($("du-scenario").value));
    $("du-scenario-out").textContent = signed(r.real_yoy_pct, 1) + "%";
    $("du-readout").textContent =
      `Duraderos reales al ${signed(r.real_yoy_pct, 1)}% interanual (media 3m) = régimen ` +
      `«${r.bucket}» (${fmt(r.months, 0)} meses, rezago 1 mes por publicación): el PCE ` +
      `real aproximado rindió mediana ${signed(r.pce_fwd12_median_pct, 1)}% a 12 meses, ` +
      `SPY ${signed(r.spy_fwd12_median_pct, 1)}% mediano y hubo recesión en 12 meses el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo submuestra ` +
      `desde 1993). El desplome marca la ` +
      `recesión ya en marcha; el boom, ciclo maduro: consulta histórica.`;
    return r.spy_fwd12_median_pct;
  }
  $("du-scenario").addEventListener("input", renderDuScenario);
  $("du-controls").addEventListener("submit", e => e.preventDefault());
  renderDuScenario();
  $("du-note").textContent = `1959 → ${du.asof.slice(0, 7)} · mensual, % del PCE nominal`;
  const duChart = makeChart($("du-chart"), $("du-tip"), $("du-chart-readout"), () => {
    const series = [];
    if ($("du-show-share").checked) series.push({ label: "Duraderos", color: "#14532d",
      width: 2.2, data: DU.series.share, fmt: v => fmt(v, 1) + "%" });
    if ($("du-show-nondur").checked) series.push({ label: "No duraderos", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: DU.series.nondur, fmt: v => fmt(v, 1) + "%" });
    if ($("du-show-serv").checked) series.push({ label: "Servicios", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: DU.series.serv, fmt: v => fmt(v, 1) + "%" });
    return { dates: DU.series.dates, series,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["du-show-share", "du-show-nondur", "du-show-serv"].forEach(id =>
    $(id).addEventListener("change", () => duChart.draw()));
  duChart.draw();
  $("du-bucket-table").querySelector("tbody").innerHTML =
    DU.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.pce_fwd12_median_pct)}">${signed(b.pce_fwd12_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd12_median_pct)}">${signed(b.spy_fwd12_median_pct, 1)}%</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("du-era-table").querySelector("tbody").innerHTML =
    DU.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td>${fmt(e.share_median_pct, 1)}%</td>` +
      `<td>${fmt(e.share_end_pct, 1)}%</td>` +
      `<td class="${cls(e.dur_real_yoy_median_pct)}">${signed(e.dur_real_yoy_median_pct, 1)}%</td>` +
      `<td>${fmt(e.serv_share_median_pct, 0)}%</td></tr>`).join("");
  $("du-facts").textContent =
    `Cuota real encadenada oficial ${fmt(du.real_share_pct, 1)}% al ` +
    `${du.real_share_asof.slice(0, 7)} (serie desde 2007 en FRED; el real largo es ` +
    `aproximado deflactando por el índice de precios propio). Salto COVID de cuota: ` +
    `${fmt(du.covid_pre_share_pct, 1)}% en 2019 a ${fmt(du.covid_peak_share_pct, 1)}% ` +
    `de pico 2020–2021. PCE total ${signed(du.pce_yoy_pct, 1)}% interanual, no duraderos ` +
    `${signed(du.nondur_yoy_pct, 1)}% y servicios ${signed(du.serv_yoy_pct, 1)}%. ` +
    `DPCERO3M086SBEA no existe con ese id en FRED. Código: macro/pce_durables_share.py.`;

  /* ================= CXVI. Nube SKYY/WCLD ================= */
  const cl = CL.current;
  $("cl-intro").innerHTML =
    `Nube o software con otro envoltorio desde ${cl.start.slice(0, 4)}: SKYY rindió ` +
    `<strong>${fmt(cl.skyy.multiple, 1)}×, CAGR ${fmt(cl.skyy.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(cl.skyy.vol_pct, 0)}%; WCLD ${fmt(cl.wcld.multiple, 1)}×, ` +
    `${fmt(cl.wcld.cagr_pct, 1)}%; IGV (software) ${fmt(cl.igv.cagr_pct, 1)}%, QQQ ` +
    `${fmt(cl.qqq.multiple, 1)}×, ${fmt(cl.qqq.cagr_pct, 1)}% y SPY ` +
    `${fmt(cl.spy.cagr_pct, 1)}%. Corr. SKYY-WCLD ${fmt(cl.corr_skyy_wcld, 2)}, con IGV ` +
    `${fmt(cl.corr_skyy_igv, 2)} y con CIBR (ciberseguridad, CXI) ` +
    `${fmt(cl.corr_skyy_cibr, 2)}: mismo riesgo temático, betas a SPY ` +
    `${fmt(cl.beta_skyy_spy, 2)}/${fmt(cl.beta_wcld_spy, 2)} y captura SKYY ` +
    `${fmt(cl.skyy_capture.up_capture, 2)} en subida y ` +
    `${fmt(cl.skyy_capture.down_capture, 2)} en bajada.`;
  numbers("cl-numbers", [
    ["SKYY CAGR", fmt(cl.skyy.cagr_pct, 1) + "%", cls(cl.skyy.cagr_pct)],
    ["WCLD CAGR", fmt(cl.wcld.cagr_pct, 1) + "%", cls(cl.wcld.cagr_pct)],
    ["Corr. SKYY-WCLD", fmt(cl.corr_skyy_wcld, 2), ""],
    ["Captura bajista SKYY", fmt(cl.skyy_capture.down_capture, 2), ""],
  ]);
  function cloudRow(weight) {
    return nearest(CL.scenario_grid, "weight_skyy_pct", weight);
  }
  function renderClScenario() {
    const r = cloudRow(Number($("cl-scenario").value));
    $("cl-scenario-out").textContent = fmt(r.weight_skyy_pct, 0) + "%";
    $("cl-readout").textContent =
      `Mezcla ${fmt(r.weight_skyy_pct, 0)}% SKYY / ${fmt(100 - r.weight_skyy_pct, 0)}% WCLD ` +
      `rebalanceada cada mes desde ${cl.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(cl.corr_skyy_wcld, 2)} mezclar reparte el envoltorio, no el riesgo: ` +
      `historia desde 2019, sin GFC ni dot-com, no prima prometida.`;
    return r.cagr_pct;
  }
  $("cl-scenario").addEventListener("input", renderClScenario);
  $("cl-controls").addEventListener("submit", e => e.preventDefault());
  renderClScenario();
  $("cl-note").textContent = `${cl.start.slice(0, 4)} → ${cl.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const clChart = makeChart($("cl-chart"), $("cl-tip"), $("cl-chart-readout"), () => {
    const series = [];
    if ($("cl-show-skyy").checked) series.push({ label: "SKYY", color: "#14532d",
      width: 2.2, data: CL.series.skyy, fmt: v => fmt(v, 2) + "×" });
    if ($("cl-show-wcld").checked) series.push({ label: "WCLD", color: "#8c2f1b",
      width: 2.0, data: CL.series.wcld, fmt: v => fmt(v, 2) + "×" });
    if ($("cl-show-qqq").checked) series.push({ label: "QQQ contraste", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: CL.series.qqq, fmt: v => fmt(v, 2) + "×" });
    return { dates: CL.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["cl-show-skyy", "cl-show-wcld", "cl-show-qqq"].forEach(id =>
    $(id).addEventListener("change", () => clChart.draw()));
  clChart.draw();
  $("cl-asset-table").querySelector("tbody").innerHTML =
    CL.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td></tr>`).join("");
  $("cl-era-table").querySelector("tbody").innerHTML =
    CL.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.skyy_pct)}">${signed(e.skyy_pct, 0)}%</td>` +
      `<td class="${cls(e.wcld_pct)}">${signed(e.wcld_pct, 0)}%</td>` +
      `<td class="${cls(e.qqq_pct)}">${signed(e.qqq_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_skyy_spy, 2)}</td><td>${fmt(e.beta_wcld_spy, 2)}</td></tr>`).join("");
  $("cl-facts").textContent =
    `SKYY en su propio bloque desde ${cl.skyy_own_start.slice(0, 7)}: ` +
    `${fmt(cl.skyy_own.multiple, 1)}×, CAGR ${fmt(cl.skyy_own.cagr_pct, 1)}%, vol ` +
    `${fmt(cl.skyy_own.vol_pct, 0)}% (no comparable con el bloque común); CLOU desde ` +
    `${cl.clou_start.slice(0, 7)}: ${fmt(cl.clou.cagr_pct, 1)}% CAGR. Beta rodante SKYY ` +
    `${fmt(cl.beta_roll36, 2)} (mediana ${fmt(cl.beta_roll36_median, 2)}); exceso ` +
    `SKYY/WCLD a 36 meses ${signed(cl.excess36_pct, 1)}%, ratio en ` +
    `${fmt(cl.ratio_end, 2)} tras pico ${fmt(cl.ratio_max, 2)} en ` +
    `${cl.ratio_max_date.slice(0, 7)}. Yield de distribución SKYY ` +
    `${fmt(cl.skyy_dist_yield_pct, 1)}% y WCLD ${fmt(cl.wcld_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC; SKYY/WCLD 0% TTM en Yahoo, WCLD sin distribuciones). ` +
    `Código: strategies/cloud_skyy_wcld.py.`;

  /* ================= CXVII. Calidad/dividendo emergente ================= */
  const eq = EQ.current;
  $("eq-intro").innerHTML =
    `Calidad contra dividendo creciente, en emergentes, desde ${eq.start.slice(0, 4)} ` +
    `(sin GFC): QEMM rindió <strong>${fmt(eq.qemm.multiple, 1)}×, CAGR ` +
    `${fmt(eq.qemm.cagr_pct, 1)}%</strong> con vol ${fmt(eq.qemm.vol_pct, 1)}%; DGRE ` +
    `${fmt(eq.dgre.multiple, 1)}×, ${fmt(eq.dgre.cagr_pct, 1)}%, vol ` +
    `${fmt(eq.dgre.vol_pct, 1)}%; EEM (mercado amplio) ${fmt(eq.eem.cagr_pct, 1)}% y SPY ` +
    `${fmt(eq.spy.cagr_pct, 1)}%. Betas a EEM ${fmt(eq.beta_qemm_eem, 2)}/` +
    `${fmt(eq.beta_dgre_eem, 2)}, corr. QEMM-DGRE ${fmt(eq.corr_qemm_dgre, 2)}, yield ` +
    `QEMM ${fmt(eq.qemm_dist_yield_pct, 1)}% contra DGRE ${fmt(eq.dgre_dist_yield_pct, 1)}% ` +
    `y crecimiento de distribución 2016–2025 ${fmt(eq.qemm_dist_growth_pct, 1)}% contra ` +
    `${fmt(eq.dgre_dist_growth_pct, 1)}%. Distinto del EMLC de deuda local de la LXXI y ` +
    `del VYMI de alto dividendo de la XCII: aquí no se persigue yield.`;
  numbers("eq-numbers", [
    ["QEMM CAGR", fmt(eq.qemm.cagr_pct, 1) + "%", cls(eq.qemm.cagr_pct)],
    ["DGRE CAGR", fmt(eq.dgre.cagr_pct, 1) + "%", cls(eq.dgre.cagr_pct)],
    ["Beta DGRE a EEM", fmt(eq.beta_dgre_eem, 2), ""],
    ["Yield dist. DGRE", fmt(eq.dgre_dist_yield_pct, 1) + "%", ""],
  ]);
  function emRow(weight) {
    return nearest(EQ.scenario_grid, "weight_qemm_pct", weight);
  }
  function renderEqScenario() {
    const r = emRow(Number($("eq-scenario").value));
    $("eq-scenario-out").textContent = fmt(r.weight_qemm_pct, 0) + "%";
    $("eq-readout").textContent =
      `Mezcla ${fmt(r.weight_qemm_pct, 0)}% QEMM / ${fmt(100 - r.weight_qemm_pct, 0)}% DGRE ` +
      `rebalanceada cada mes desde ${eq.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes, impuestos ni retenciones por país. ` +
      `Con corr. ${fmt(eq.corr_qemm_dgre, 2)} mezclar reparte la etiqueta, no el riesgo ` +
      `emergente ni la divisa: historia sin GFC.`;
    return r.cagr_pct;
  }
  $("eq-scenario").addEventListener("input", renderEqScenario);
  $("eq-controls").addEventListener("submit", e => e.preventDefault());
  renderEqScenario();
  $("eq-note").textContent = `${eq.start.slice(0, 4)} → ${eq.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const eqChart = makeChart($("eq-chart"), $("eq-tip"), $("eq-chart-readout"), () => {
    const series = [];
    if ($("eq-show-qemm").checked) series.push({ label: "QEMM calidad", color: "#14532d",
      width: 2.2, data: EQ.series.qemm, fmt: v => fmt(v, 2) + "×" });
    if ($("eq-show-dgre").checked) series.push({ label: "DGRE dividendo creciente", color: "#8c2f1b",
      width: 2.0, data: EQ.series.dgre, fmt: v => fmt(v, 2) + "×" });
    if ($("eq-show-eem").checked) series.push({ label: "EEM mercado amplio", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: EQ.series.eem, fmt: v => fmt(v, 2) + "×" });
    return { dates: EQ.series.dates, series, log: true,
             yFmt: v => fmt(v, 1) + "×" };
  });
  ["eq-show-qemm", "eq-show-dgre", "eq-show-eem"].forEach(id =>
    $(id).addEventListener("change", () => eqChart.draw()));
  eqChart.draw();
  $("eq-asset-table").querySelector("tbody").innerHTML =
    EQ.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_eem, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${fmt(a.dist_growth_pct, 1)}%</td></tr>`).join("");
  $("eq-era-table").querySelector("tbody").innerHTML =
    EQ.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.qemm_pct)}">${signed(e.qemm_pct, 0)}%</td>` +
      `<td class="${cls(e.dgre_pct)}">${signed(e.dgre_pct, 0)}%</td>` +
      `<td class="${cls(e.eem_pct)}">${signed(e.eem_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_qemm_eem, 2)}</td><td>${fmt(e.beta_dgre_eem, 2)}</td></tr>`).join("");
  $("eq-facts").textContent =
    `VWO en el mismo bloque: ${fmt(eq.vwo.multiple, 1)}×, CAGR ${fmt(eq.vwo.cagr_pct, 1)}%. ` +
    `Beta rodante QEMM a EEM ${fmt(eq.beta_roll36, 2)} (mediana ` +
    `${fmt(eq.beta_roll36_median, 2)}); exceso QEMM/DGRE a 36 meses ` +
    `${signed(eq.excess36_pct, 1)}%, ratio en ${fmt(eq.ratio_end, 2)} tras pico ` +
    `${fmt(eq.ratio_max, 2)} en ${eq.ratio_max_date.slice(0, 7)}. Captura contra EEM: QEMM ` +
    `${fmt(eq.qemm_capture_eem.up_capture, 2)}/${fmt(eq.qemm_capture_eem.down_capture, 2)}, ` +
    `DGRE ${fmt(eq.dgre_capture_eem.up_capture, 2)}/${fmt(eq.dgre_capture_eem.down_capture, 2)}. ` +
    `Yield TTM, no SEC. Código: strategies/em_quality_dividend.py.`;

  window.FA_WAVE26 = { inventoryRow, durablesRow, cloudRow, emRow };
})();
