"use strict";
/* Finance Analytics ola 16 — productividad y coste laboral (LXIV),
   dinero y liquidez (LXV), asequibilidad de la vivienda (LXVI) y
   rendimientos internacionales DE/JP vs EE. UU. (LXVII). Datos
   reales FRED/yfinance; escenarios = consulta de tabla o aritmética
   etiquetada. Validado en tests/validate_wave16.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PR = window.PRODUCTIVITY_DATA, LQ = window.LIQUIDITY_DATA,
        AF = window.AFFORDABILITY_DATA, IY = window.INTLYIELDS_DATA;
  if (!PR || !LQ || !AF || !IY) {
    $("prod-intro").textContent = "No se pudieron cargar los datos de la ola 16. " +
      "Ejecuta macro/productivity_unit_labor.py, macro/money_liquidity.py, " +
      "macro/housing_affordability.py y macro/international_yields.py.";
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

  /* tira de edición LXIV–LXVII */
  $("strip-productivity").textContent =
    `productividad ${signed(PR.current.productivity_yoy_pct, 1)}% i.a. · ULC ${signed(PR.current.ulc_yoy_pct, 1)}%`;
  $("strip-liquidity").textContent =
    `M2 ${signed(LQ.current.m2_yoy_pct, 1)}% i.a. · balance Fed ${fmt(LQ.current.walcl_trn, 1)} billones USD`;
  $("strip-affordability").textContent =
    `precio/ingreso ${fmt(AF.current.ratio, 1)} años (${AF.current.ratio_year}) · alquiler ${signed(AF.current.rent_yoy_pct, 1)}% i.a.`;
  $("strip-intlyields").textContent =
    `dif. 10a US−DE ${fmt(IY.current.diff_de.current, 1)} pp · US−JP ${fmt(IY.current.diff_jp.current, 1)} pp`;

  /* ================= LXIV. Productividad y coste laboral ================= */
  const pc = PR.current;
  $("prod-intro").innerHTML =
    `La productividad es el único antiinflacionario sin coste: producción por hora ` +
    `<strong>${signed(pc.productivity_yoy_pct, 1)}% interanual</strong> al ${pc.asof.slice(0, 7)} ` +
    `(CAGR 5 años ${signed(pc.productivity_cagr_5y_pct, 1)}%, 10 años ` +
    `${signed(pc.productivity_cagr_10y_pct, 1)}%), compensación real ` +
    `${signed(pc.real_comp_yoy_pct, 1)}% y coste laboral unitario ` +
    `<strong>${signed(pc.ulc_yoy_pct, 1)}% interanual</strong> (percentil ` +
    `${fmt(pc.ulc_yoy_percentile, 0)} desde 1948) frente a un IPC de ` +
    `${fmt(pc.cpi_yoy_pct, 1)}%. Desde ${pc.gap_start.slice(0, 4)} la productividad se ` +
    `multiplicó por ${fmt(pc.prod_multiple_since_start, 1)} y la compensación real por ` +
    `${fmt(pc.comp_multiple_since_start, 1)}: el ratio compensación/productividad es ` +
    `${fmt(pc.gap_ratio_now, 0)} (100 = sin brecha; en 1973 era ${fmt(pc.gap_ratio_1973, 0)}), ` +
    `con la letra pequeña de que cada serie usa su deflactor.`;
  numbers("prod-numbers", [
    ["Productividad i.a.", signed(pc.productivity_yoy_pct, 1) + "%", cls(pc.productivity_yoy_pct)],
    ["Coste laboral unitario i.a.", signed(pc.ulc_yoy_pct, 1) + "%", ""],
    ["Compensación real i.a.", signed(pc.real_comp_yoy_pct, 1) + "%", cls(pc.real_comp_yoy_pct)],
    ["Brecha comp./productividad", fmt(pc.gap_ratio_now, 0) + " (1973: " + fmt(pc.gap_ratio_1973, 0) + ")", ""],
  ]);
  function productivityRow(prodPct) {
    return nearest(PR.scenario_grid, "productivity_pct", prodPct);
  }
  function renderProdScenario() {
    const r = productivityRow(Number($("prod-scenario").value));
    $("prod-scenario-out").textContent = fmt(r.productivity_pct, 1) + "% anual";
    $("prod-readout").textContent =
      `Con compensación nominal creciendo al ritmo medio de 5 años ` +
      `(${signed(pc.nominal_comp_yoy_mean_5y_pct, 1)}% i.a.) y productividad de ` +
      `${fmt(r.productivity_pct, 1)}%, el coste laboral unitario implícito es ` +
      `${signed(r.implied_ulc_pct, 1)}% (identidad: compensación − productividad), bucket ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres desde 1948): el IPC interanual mediano ` +
      `4 trimestres después fue ${fmt(r.cpi_fwd4q_median_pct, 1)}%. Aritmética + consulta ` +
      `histórica solapada, no previsión: márgenes y precios de importación también cuentan.`;
    return r.implied_ulc_pct;
  }
  $("prod-scenario").addEventListener("input", renderProdScenario);
  $("prod-controls").addEventListener("submit", e => e.preventDefault());
  renderProdScenario();
  $("prod-note").textContent = `1970 → ${pc.asof.slice(0, 7)} · trimestral, índice 1947 = 100, escala log`;
  const prodChart = makeChart($("prod-chart"), $("prod-tip"), $("prod-chart-readout"), () => {
    const series = [];
    if ($("prod-show-prod").checked) series.push({ label: "Productividad", color: "#14532d",
      width: 2.2, data: PR.series.productivity, fmt: v => fmt(v, 0) });
    if ($("prod-show-comp").checked) series.push({ label: "Compensación real", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: PR.series.real_comp, fmt: v => fmt(v, 0) });
    return { dates: PR.series.dates, series, log: true, yFmt: v => fmt(v, 0) };
  });
  ["prod-show-prod", "prod-show-comp"].forEach(id =>
    $(id).addEventListener("change", () => prodChart.draw()));
  prodChart.draw();
  $("prod-era-table").querySelector("tbody").innerHTML =
    PR.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.productivity_cagr_pct)}">${signed(e.productivity_cagr_pct, 1)}%</td>` +
      `<td class="${cls(e.real_comp_cagr_pct)}">${signed(e.real_comp_cagr_pct, 1)}%</td>` +
      `<td>${signed(e.ulc_yoy_mean_pct, 1)}%</td>` +
      `<td>${fmt(e.cpi_yoy_mean_pct, 1)}%</td></tr>`).join("");
  $("prod-bucket-table").querySelector("tbody").innerHTML =
    PR.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${fmt(b.cpi_same_median_pct, 1)}%</td>` +
      `<td>${fmt(b.cpi_fwd4q_median_pct, 1)}%</td>` +
      `<td class="${cls(b.cpi_change_fwd4q_median_pp)}">${signed(b.cpi_change_fwd4q_median_pp, 1)} pp</td></tr>`).join("");
  $("prod-facts").textContent =
    `Enlace con inflación: corr. coste unitario–IPC interanual ${fmt(pc.corr_ulc_cpi_same, 2)} ` +
    `contemporánea y máxima ${fmt(pc.best_lag_corr, 2)} a ${fmt(pc.best_lag_quarters, 0)} ` +
    `trimestres de rezago (${fmt(pc.common_quarters, 0)} trimestres): coincide más que adelanta, ` +
    `y el interanual suaviza ambas. La identidad cierra con residuo de ` +
    `${signed(pc.identity_residual_pp, 1)} pp al corte. Brecha: ratio ` +
    `${fmt(pc.gap_ratio_2000, 0)} en 2000 y ${fmt(pc.gap_ratio_2019, 0)} en 2019 — parte es ` +
    `deflactor (IPC vs producción) y parte reparto real; no es una cifra de «robo salarial» ` +
    `ni de lo contrario. Código: macro/productivity_unit_labor.py.`;

  /* ================= LXV. Dinero y liquidez ================= */
  const lc = LQ.current;
  $("liq-intro").innerHTML =
    `«Imprimir» no es un interruptor: M2 crece <strong>${signed(lc.m2_yoy_pct, 1)}% interanual</strong> ` +
    `al ${lc.m2_asof.slice(0, 7)} (percentil ${fmt(lc.m2_yoy_percentile, 0)}; máximo ` +
    `${signed(lc.m2_yoy_max_pct, 0)}% en ${lc.m2_yoy_max_date.slice(0, 7)} y mínimo ` +
    `${signed(lc.m2_yoy_min_pct, 1)}% en ${lc.m2_yoy_min_date.slice(0, 7)}), el balance de la Fed ` +
    `es ${fmt(lc.walcl_trn, 2)} billones USD (${fmt(lc.walcl_vs_peak_pct, 0)}% bajo su pico de ` +
    `${lc.walcl_peak_date.slice(0, 7)}; en 2007 era ${fmt(lc.walcl_2007_trn, 1)} billones), las ` +
    `reservas ${fmt(lc.reserves_trn, 2)} billones y el repo inverso casi vacío ` +
    `(${fmt(lc.onrrp_busd, 1)} mil millones contra pico de ${fmt(lc.onrrp_peak_trn, 1)} billones). ` +
    `¿Adelanta a la bolsa? La correlación de M2 con SPY a 12 meses es ` +
    `${fmt(lc.corr_m2_spy_same_12m, 2)} contemporánea y ${fmt(lc.corr_m2_spy_fwd12, 2)} forward: ` +
    `coincide con la crisis, no la anticipa.`;
  numbers("liq-numbers", [
    ["M2 i.a.", signed(lc.m2_yoy_pct, 1) + "%", cls(lc.m2_yoy_pct)],
    ["Balance Fed", fmt(lc.walcl_trn, 1) + " billones USD", ""],
    ["Reservas", fmt(lc.reserves_trn, 1) + " billones USD", ""],
    ["Repo inverso ON", fmt(lc.onrrp_busd, 1) + " mil M USD", ""],
  ]);
  function liquidityRow(m2Yoy) {
    return nearest(LQ.scenario_grid, "m2_yoy_pct", m2Yoy);
  }
  function renderLiqScenario() {
    const r = liquidityRow(Number($("liq-scenario").value));
    $("liq-scenario-out").textContent = signed(r.m2_yoy_pct, 1) + "% i.a.";
    $("liq-readout").textContent =
      `M2 creciendo ${signed(r.m2_yoy_pct, 1)}% interanual = bucket «${r.bucket}» ` +
      `(${fmt(r.months, 0)} meses con SPY forward, dato macro rezagado 1 mes): SPY +12m ` +
      `mediano ${signed(r.spy_fwd12_median_pct, 1)}%, positivo el ${fmt(r.pct_positive, 0)}% de ` +
      `las veces (solapado). El bucket extremo mezcla crisis y respuesta de política: es ` +
      `termómetro del régimen, no señal de compra. Consulta histórica, no predicción.`;
    return r.spy_fwd12_median_pct;
  }
  $("liq-scenario").addEventListener("input", renderLiqScenario);
  $("liq-controls").addEventListener("submit", e => e.preventDefault());
  renderLiqScenario();
  $("liq-note").textContent = `1990 → ${lc.m2_asof.slice(0, 7)} · mensual, crecimiento interanual %`;
  const liqChart = makeChart($("liq-chart"), $("liq-tip"), $("liq-chart-readout"), () => {
    const series = [];
    if ($("liq-show-m2").checked) series.push({ label: "M2 i.a.", color: "#14532d",
      width: 2.2, data: LQ.series.m2_yoy, fmt: v => signed(v, 1) + "%" });
    if ($("liq-show-walcl").checked) series.push({ label: "Balance Fed i.a.", color: "#8c2f1b",
      width: 1.8, dash: [5, 4], data: LQ.series.walcl_yoy,
      fmt: v => signed(v, 1) + "%" });
    return { dates: LQ.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["liq-show-m2", "liq-show-walcl"].forEach(id =>
    $(id).addEventListener("change", () => liqChart.draw()));
  liqChart.draw();
  $("liq-bucket-table").querySelector("tbody").innerHTML =
    LQ.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.spy_fwd12_median_pct)}">${signed(b.spy_fwd12_median_pct, 1)}%</td>` +
      `<td class="${cls(b.spy_fwd12_mean_pct)}">${signed(b.spy_fwd12_mean_pct, 1)}%</td>` +
      `<td>${fmt(b.pct_positive, 0)}%</td></tr>`).join("");
  $("liq-m2-table").querySelector("tbody").innerHTML =
    LQ.m2_buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td class="${cls(b.spy_fwd12_median_pct)}">${signed(b.spy_fwd12_median_pct, 1)}%</td>` +
      `<td>${fmt(b.pct_positive, 0)}%</td></tr>`).join("");
  $("liq-facts").textContent =
    `Correlaciones honestas: balance Fed–SPY ${fmt(lc.corr_walcl_spy_same_12m, 2)} ` +
    `contemporánea a 12 meses y ${fmt(lc.corr_walcl_spy_fwd12, 2)} forward ` +
    `(${fmt(lc.months_walcl, 0)} meses desde 2003): el QE llega cuando la bolsa ya cayó, así ` +
    `que el forward «bueno» es rebote, no causalidad. M2 negativo interanual solo el ` +
    `${fmt(lc.pct_months_negative_yoy, 0)}% de los meses desde 1960, y su redefinición de 2020 ` +
    `(ahorros dentro) infla el máximo: salto contable, no emisión. Reservas pico ` +
    `${fmt(lc.reserves_peak_trn, 1)} billones en ${lc.reserves_peak_date.slice(0, 7)}. ` +
    `Código: macro/money_liquidity.py.`;

  /* ================= LXVI. Asequibilidad de la vivienda ================= */
  const ac = AF.current;
  $("aff-intro").innerHTML =
    `La casa mediana nueva cuesta <strong>${fmt(ac.ratio, 1)} años de ingreso mediano</strong> ` +
    `en ${ac.ratio_year} (${fmt(ac.price_median_usd, 0)} USD contra ` +
    `${fmt(ac.income_median_usd, 0)} USD; percentil ${fmt(ac.ratio_percentile, 0)} desde 1984, ` +
    `mediana ${fmt(ac.ratio_median, 1)}, máximo ${fmt(ac.ratio_max, 1)} en ${ac.ratio_max_year} y ` +
    `${fmt(ac.ratio_2012, 1)} en 2012). Al corte Case-Shiller sube ` +
    `${signed(ac.cs_yoy_pct, 1)}% interanual contra ingreso disponible ` +
    `${signed(ac.dspi_yoy_pct, 1)}% (brecha ${signed(ac.cs_vs_income_gap_pp, 1)} pp), y en ` +
    `términos reales está ${signed(ac.cs_real_vs_2006_peak_pct, 0)}% frente al pico de 2006. ` +
    `En el IPC, el alquiler sube ${signed(ac.rent_yoy_pct, 1)}% y el OER ` +
    `${signed(ac.oer_yoy_pct, 1)}%: brecha de ${signed(ac.gap_pp, 1)} pp entre dos series ` +
    `suavizadas que en interanual se mueven casi a la vez.`;
  numbers("aff-numbers", [
    ["Precio / ingreso", fmt(ac.ratio, 1) + " años", ""],
    ["Case-Shiller i.a.", signed(ac.cs_yoy_pct, 1) + "%", cls(ac.cs_yoy_pct)],
    ["Alquiler IPC i.a.", signed(ac.rent_yoy_pct, 1) + "%", ""],
    ["OER i.a.", signed(ac.oer_yoy_pct, 1) + "%", ""],
  ]);
  function affordabilityRow(priceChange) {
    return nearest(AF.scenario_grid, "price_change_pct", priceChange);
  }
  function renderAffScenario() {
    const r = affordabilityRow(Number($("aff-scenario").value));
    $("aff-scenario-out").textContent = signed(r.price_change_pct, 0) + "% precio";
    $("aff-readout").textContent =
      `Si el precio mediano variara ${signed(r.price_change_pct, 0)}% en un año y el ingreso ` +
      `mediano creciera como el ingreso disponible al corte ` +
      `(${signed(r.income_growth_pct, 1)}%), el ratio pasaría de ${fmt(ac.ratio, 1)} a ` +
      `${fmt(r.new_ratio, 1)} años de ingreso (mediana histórica ${fmt(ac.ratio_median, 1)}). ` +
      `Aritmética etiquetada: ignora tipo hipotecario (sección XLII), impuestos, seguros y ` +
      `que la vivienda nueva no es todo el parque. No es una previsión de precios.`;
    return r.new_ratio;
  }
  $("aff-scenario").addEventListener("input", renderAffScenario);
  $("aff-controls").addEventListener("submit", e => e.preventDefault());
  renderAffScenario();
  $("aff-note").textContent = `1990 → ${ac.rent_asof.slice(0, 7)} · mensual, interanual % (IPC, series suavizadas)`;
  const affChart = makeChart($("aff-chart"), $("aff-tip"), $("aff-chart-readout"), () => {
    const series = [];
    if ($("aff-show-rent").checked) series.push({ label: "Alquiler i.a.", color: "#8c2f1b",
      width: 2.0, data: AF.series.rent_yoy, fmt: v => signed(v, 1) + "%" });
    if ($("aff-show-oer").checked) series.push({ label: "OER i.a.", color: "#14532d",
      width: 2.2, data: AF.series.oer_yoy, fmt: v => signed(v, 1) + "%" });
    return { dates: AF.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["aff-show-rent", "aff-show-oer"].forEach(id =>
    $(id).addEventListener("change", () => affChart.draw()));
  affChart.draw();
  $("aff-decade-table").querySelector("tbody").innerHTML =
    AF.decades.map(d =>
      `<tr><td>${d.era}</td><td>${fmt(d.ratio_mean, 1)}</td>` +
      `<td>${fmt(d.ratio_max, 1)}</td><td>${fmt(d.ratio_end, 1)}</td></tr>`).join("");
  $("aff-bucket-table").querySelector("tbody").innerHTML =
    AF.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td>${fmt(b.oer_same_median_pct, 1)}%</td>` +
      `<td class="${cls(b.oer_change_fwd12_median_pp)}">${signed(b.oer_change_fwd12_median_pp, 1)} pp</td>` +
      `<td>${fmt(b.rent_fwd12_median_pct, 1)}%</td></tr>`).join("");
  $("aff-facts").textContent =
    `Rezago alquiler→OER: corr. interanual ${fmt(ac.corr_rent_oer_same, 2)} contemporánea, ` +
    `que es también el máximo entre −24 y +24 meses (${fmt(ac.common_months, 0)} meses): en ` +
    `interanual el suavizado del BLS borra el rezago, aunque la correlación cae más despacio ` +
    `hacia adelante (alquiler adelanta) que hacia atrás. El bucket de brecha >1 pp además no ` +
    `es monótono. El alquiler de mercado en tiempo real no está en FRED, no se finge. ` +
    `Case-Shiller real ` +
    `${signed(ac.cs_real_vs_2012_trough_pct, 0)}% sobre el valle de 2012. ` +
    `Código: macro/housing_affordability.py.`;

  /* ================= LXVII. Rendimientos internacionales ================= */
  const ic = IY.current, hd = ic.hedge_de, hj = ic.hedge_jp;
  $("iy-intro").innerHTML =
    `El 10 años paga ${fmt(ic.us.current, 1)}% en EE. UU., ${fmt(ic.de.current, 1)}% en ` +
    `Alemania y ${fmt(ic.jp.current, 1)}% en Japón al ${ic.us.asof.slice(0, 7)}: diferenciales ` +
    `de <strong>${fmt(ic.diff_de.current, 1)} pp (US−DE, percentil ` +
    `${fmt(ic.diff_de.percentile, 0)})</strong> y <strong>${fmt(ic.diff_jp.current, 1)} pp ` +
    `(US−JP, percentil ${fmt(ic.diff_jp.percentile, 0)})</strong>. Pero cubierto a dólares la ` +
    `foto cambia: Bund cubierto ≈ ${fmt(hd.hedged_yield_pct, 1)}% ` +
    `(${signed(hd.hedged_vs_us_pp, 1)} pp vs Treasury) y JGB cubierto ≈ ` +
    `${fmt(hj.hedged_yield_pct, 1)}% (${signed(hj.hedged_vs_us_pp, 1)} pp; corto JP con ` +
    `rezago, base ${hj.asof.slice(0, 7)}), porque la ` +
    `cobertura paga el diferencial de tipos cortos. El rendimiento extranjero «barato» sin ` +
    `cubrir es, en gran parte, una apuesta de divisa.`;
  numbers("iy-numbers", [
    ["10a EE. UU.", fmt(ic.us.current, 1) + "%", ""],
    ["10a Alemania", fmt(ic.de.current, 1) + "%", ""],
    ["10a Japón", fmt(ic.jp.current, 1) + "%", ""],
    ["Bund cubierto ≈", fmt(hd.hedged_yield_pct, 1) + "%", ""],
  ]);
  function intlRow(pickup) {
    return nearest(IY.scenario_grid, "hedge_pickup_pp", pickup);
  }
  function renderIyScenario() {
    const r = intlRow(Number($("iy-scenario").value));
    $("iy-scenario-out").textContent = signed(r.hedge_pickup_pp, 0) + " pp";
    $("iy-readout").textContent =
      `Con un pickup de cobertura de ${signed(r.hedge_pickup_pp, 0)} pp (tipo corto US menos ` +
      `corto extranjero; hoy DE ${signed(hd.hedge_pickup_pp, 1)} pp y JP ` +
      `${signed(hj.hedge_pickup_pp, 1)} pp), el Bund cubierto rendiría ≈ ` +
      `${fmt(r.de_hedged_yield_pct, 1)}% (${signed(r.de_vs_us_pp, 1)} pp vs Treasury ` +
      `${fmt(hd.us_10y_pct, 1)}%) y el JGB cubierto ≈ ${fmt(r.jp_hedged_yield_pct, 1)}% ` +
      `(${signed(r.jp_vs_us_pp, 1)} pp). Aritmética de paridad cubierta: ignora base ` +
      `cross-currency, duración/roll-down y costes; no es precio ejecutable.`;
    return r.de_hedged_yield_pct;
  }
  $("iy-scenario").addEventListener("input", renderIyScenario);
  $("iy-controls").addEventListener("submit", e => e.preventDefault());
  renderIyScenario();
  $("iy-note").textContent = `1990 → ${ic.us.asof.slice(0, 7)} · mensual OCDE, rendimiento 10a %`;
  const iyChart = makeChart($("iy-chart"), $("iy-tip"), $("iy-chart-readout"), () => {
    const series = [];
    if ($("iy-show-us").checked) series.push({ label: "EE. UU. 10a", color: "#14532d",
      width: 2.2, data: IY.series.us, fmt: v => fmt(v, 1) + "%" });
    if ($("iy-show-de").checked) series.push({ label: "Alemania 10a", color: "#8c2f1b",
      width: 1.8, data: IY.series.de, fmt: v => fmt(v, 1) + "%" });
    if ($("iy-show-jp").checked) series.push({ label: "Japón 10a", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: IY.series.jp, fmt: v => fmt(v, 1) + "%" });
    return { dates: IY.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["iy-show-us", "iy-show-de", "iy-show-jp"].forEach(id =>
    $(id).addEventListener("change", () => iyChart.draw()));
  iyChart.draw();
  $("iy-era-table").querySelector("tbody").innerHTML =
    IY.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.us_mean_pct, 1)}%</td>` +
      `<td>${fmt(e.de_mean_pct, 1)}%</td><td>${fmt(e.jp_mean_pct, 1)}%</td>` +
      `<td>${signed(e.diff_de_mean_pp, 1)} pp</td>` +
      `<td>${signed(e.diff_jp_mean_pp, 1)} pp</td></tr>`).join("");
  const bucketRows = rows => rows.map(b =>
    `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
    `<td>${fmt(b.diff_median_pp, 1)} pp</td>` +
    `<td class="${cls(b.diff_change_fwd12_median_pp)}">${signed(b.diff_change_fwd12_median_pp, 1)} pp</td>` +
    `<td>${fmt(b.pct_diff_widens_fwd12, 0)}%</td></tr>`).join("");
  $("iy-bucket-de-table").querySelector("tbody").innerHTML =
    bucketRows(IY.buckets_de);
  $("iy-bucket-jp-table").querySelector("tbody").innerHTML =
    bucketRows(IY.buckets_jp);
  $("iy-facts").textContent =
    `Comovimiento: corr. de cambios a 12 meses DE–US ${fmt(ic.corr_change12_de_us, 2)} ` +
    `(${fmt(ic.months_de, 0)} meses) y JP–US ${fmt(ic.corr_change12_jp_us, 2)}: el ciclo global ` +
    `de tipos existe, pero el nivel lo pone cada banco central. Japón cotizó en negativo el ` +
    `${fmt(ic.pct_months_jp_negative, 0)}% de los meses (${(ic.jp_negative_first || "").slice(0, 7)} a ` +
    `${(ic.jp_negative_last || "").slice(0, 7)}); el diferencial US−DE superó 2 pp el ` +
    `${fmt(ic.pct_months_diff_de_above_2, 0)}% de los meses desde 1956. Que un diferencial ` +
    `ancho se cierre no es ley: mira los buckets. Código: macro/international_yields.py.`;

  window.FA_WAVE16 = { productivityRow, liquidityRow,
                       affordabilityRow, intlRow };
})();
