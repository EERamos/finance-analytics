"use strict";
/* Finance Analytics ola 28 — margen corporativo no financiero
   sobre valor añadido (CXXIV, distinto de la cuota CPATAX/GDI
   de la LXX), inversión empresarial equipo/estructuras/IP
   (CXXV, distinto de pedidos core XCIX), genómica ARKG/IDNA
   (CXXVI, XBI/IBB contraste biotech) y mid cap
   calidad/dividendo XMHQ/DON (CXXVII, distinto del small
   CXXII). Datos reales FRED/yfinance; escenarios = consulta
   de tabla o mezcla histórica etiquetada. Validado en
   tests/validate_wave28.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const CM = window.CORPMARGIN_DATA, BI = window.BIZINVEST_DATA,
        GN = window.GENOMICS_DATA, MQ = window.MIDCAPQUALITY_DATA;
  if (!CM || !BI || !GN || !MQ) {
    $("cm-intro").textContent = "No se pudieron cargar los datos de la ola 28. " +
      "Ejecuta macro/corporate_margin_valueadded.py, " +
      "macro/business_investment_equipment.py, " +
      "strategies/genomics_arkg_idna.py y " +
      "strategies/midcap_quality_dividend.py.";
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

  /* tira de edición CXXIV–CXXVII */
  $("strip-corpmargin").textContent =
    `margen ${fmt(CM.current.margin_after_pct, 1)}% del VA · p${fmt(CM.current.margin_percentile, 0)}`;
  $("strip-bizinvest").textContent =
    `equipo ${fmt(BI.current.equip_share_pct, 1)}% del PIB · IP ${fmt(BI.current.ip_share_pct, 1)}%`;
  $("strip-genomics").textContent =
    `ARKG ${fmt(GN.current.arkg.cagr_pct, 1)}% vs IDNA ${fmt(GN.current.idna.cagr_pct, 1)}% CAGR`;
  $("strip-midcapquality").textContent =
    `XMHQ ${fmt(MQ.current.xmhq.cagr_pct, 1)}% vs DON ${fmt(MQ.current.don.cagr_pct, 1)}% CAGR`;

  /* ================= CXXIV. Margen corporativo ================= */
  const cm = CM.current;
  $("cm-intro").innerHTML =
    `Margen, no cuota del ingreso, al ${cm.asof.slice(0, 7)}: beneficio no ` +
    `financiero tras impuestos <strong>${fmt(cm.margin_after_pct, 1)}% del valor ` +
    `añadido bruto (percentil ${fmt(cm.margin_percentile, 0)} desde 1947; máximo ` +
    `${fmt(cm.margin_max_pct, 1)}% en ${cm.margin_max_date.slice(0, 7)}, mediana ` +
    `${fmt(cm.margin_median_pct, 1)}%)</strong>, antes de impuestos ` +
    `${fmt(cm.margin_pre_pct, 1)}%, compensación ${fmt(cm.comp_share_pct, 1)}% del VA, ` +
    `tipo efectivo ${fmt(cm.tax_rate_pct, 1)}% y payout ${fmt(cm.payout_pct, 1)}%. ` +
    `La cuota CPATAX/GDI de la LXX era ${fmt(cm.share_gdi_pct, 1)}%: otro denominador. ` +
    `Margen y cuota salarial se espejan (corr. ${fmt(cm.corr_margin_comp, 2)}); ` +
    `forward con SPY ${fmt(cm.corr_forward_spy, 2)} y con PIB real ` +
    `${fmt(cm.corr_forward_gdp, 2)}: marca el ciclo, no lo anuncia.`;
  numbers("cm-numbers", [
    ["Margen tras impuestos", fmt(cm.margin_after_pct, 1) + "% VA", ""],
    ["Margen antes impuestos", fmt(cm.margin_pre_pct, 1) + "% VA", ""],
    ["Compensación / VA", fmt(cm.comp_share_pct, 1) + "%", ""],
    ["Payout dividendos", fmt(cm.payout_pct, 1) + "%", ""],
  ]);
  function marginRow(v) { return nearest(CM.scenario_grid, "margin_pct", v); }
  function renderCmScenario() {
    const r = marginRow(Number($("cm-scenario").value));
    $("cm-scenario-out").textContent = fmt(r.margin_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("cm-readout").textContent =
      `Margen al ${fmt(r.margin_pct, 1)}% del valor añadido = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Margen alto = ciclo maduro ya cobrado: ` +
      `consulta histórica, no señal de venta.`;
    return r.gdp_fwd4_median_pct;
  }
  $("cm-scenario").addEventListener("input", renderCmScenario);
  $("cm-controls").addEventListener("submit", e => e.preventDefault());
  renderCmScenario();
  $("cm-note").textContent = `1947 → ${cm.asof.slice(0, 7)} · trimestral, % del valor añadido`;
  const cmChart = makeChart($("cm-chart"), $("cm-tip"), $("cm-chart-readout"), () => {
    const series = [];
    if ($("cm-show-margin").checked) series.push({ label: "Margen tras impuestos", color: "#14532d",
      width: 2.2, data: CM.series.margin, fmt: v => fmt(v, 1) + "%" });
    if ($("cm-show-pre").checked) series.push({ label: "Margen antes de impuestos", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: CM.series.pre, fmt: v => fmt(v, 1) + "%" });
    if ($("cm-show-comp").checked) series.push({ label: "Compensación / VA", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: CM.series.comp, fmt: v => fmt(v, 1) + "%" });
    return { dates: CM.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["cm-show-margin", "cm-show-pre", "cm-show-comp"].forEach(id =>
    $(id).addEventListener("change", () => cmChart.draw()));
  cmChart.draw();
  $("cm-bucket-table").querySelector("tbody").innerHTML =
    CM.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("cm-era-table").querySelector("tbody").innerHTML =
    CM.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.margin_median_pct, 1)}%</td>` +
      `<td>${fmt(e.margin_end_pct, 1)}%</td>` +
      `<td>${fmt(e.comp_median_pct, 1)}%</td>` +
      `<td>${fmt(e.tax_median_pct, 1)}%</td>` +
      `<td>${fmt(e.payout_median_pct, 1)}%</td></tr>`).join("");
  $("cm-facts").textContent =
    `Valor añadido no financiero ${fmt(cm.va_busd, 0)} miles M SAAR; beneficio ` +
    `${signed(cm.after_yoy_pct, 1)}% interanual contra VA ${signed(cm.va_yoy_pct, 1)}%. ` +
    `Beneficio por unidad real ${fmt(cm.unit_profit, 3)} USD; VA financiero ` +
    `${fmt(cm.fin_share_pct, 1)}% del VA corporativo total; retenido ` +
    `${fmt(cm.retained_pct, 1)}% tras dividendos. Margen mínimo ` +
    `${fmt(cm.margin_min_pct, 1)}% en ${cm.margin_min_date.slice(0, 7)}. ` +
    `Código: macro/corporate_margin_valueadded.py.`;

  /* ================= CXXV. Inversión empresarial ================= */
  const bi = BI.current;
  $("bi-intro").innerHTML =
    `Gasto realizado, no pedidos, al ${bi.asof.slice(0, 7)}: inversión no ` +
    `residencial <strong>${fmt(bi.pnfi_share_pct, 1)}% del PIB (percentil ` +
    `${fmt(bi.pnfi_percentile, 0)}), equipo ${fmt(bi.equip_share_pct, 1)}% ` +
    `(percentil ${fmt(bi.equip_percentile, 0)}; máximo ${fmt(bi.equip_max_pct, 1)}% ` +
    `en ${bi.equip_max_date.slice(0, 7)}), estructuras ${fmt(bi.struct_share_pct, 1)}% ` +
    `y propiedad intelectual ${fmt(bi.ip_share_pct, 1)}% (percentil ` +
    `${fmt(bi.ip_percentile, 0)})</strong>. Mezcla interna equipo/estructuras/IP ` +
    `${fmt(bi.equip_mix_pct, 0)}/${fmt(bi.struct_mix_pct, 0)}/${fmt(bi.ip_mix_pct, 0)}. ` +
    `Equipo real ${signed(bi.equip_real_yoy_pct, 1)}% interanual. Cuota de equipo ` +
    `e IP se mueven en sentidos opuestos (corr. ${fmt(bi.corr_equip_ip_share, 2)}); ` +
    `forward SPY ${fmt(bi.corr_forward_spy, 2)}. Pedidos core ya en XCIX.`;
  numbers("bi-numbers", [
    ["PNFI / PIB", fmt(bi.pnfi_share_pct, 1) + "%", ""],
    ["Equipo / PIB", fmt(bi.equip_share_pct, 1) + "%", ""],
    ["IP / PIB", fmt(bi.ip_share_pct, 1) + "%", ""],
    ["Equipo real i.a.", signed(bi.equip_real_yoy_pct, 1) + "%", cls(bi.equip_real_yoy_pct)],
  ]);
  function equipRow(v) { return nearest(BI.scenario_grid, "equip_share_pct", v); }
  function renderBiScenario() {
    const r = equipRow(Number($("bi-scenario").value));
    $("bi-scenario-out").textContent = fmt(r.equip_share_pct, 1) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("bi-readout").textContent =
      `Equipo al ${fmt(r.equip_share_pct, 1)}% del PIB = régimen «${r.bucket}» ` +
      `(${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por publicación): el ` +
      `PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% a 4 trimestres, ` +
      `${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Cuota alta = capex ya gastado en ciclo maduro: ` +
      `consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("bi-scenario").addEventListener("input", renderBiScenario);
  $("bi-controls").addEventListener("submit", e => e.preventDefault());
  renderBiScenario();
  $("bi-note").textContent = `1947 → ${bi.asof.slice(0, 7)} · trimestral, % del PIB`;
  const biChart = makeChart($("bi-chart"), $("bi-tip"), $("bi-chart-readout"), () => {
    const series = [];
    if ($("bi-show-equip").checked) series.push({ label: "Equipo / PIB", color: "#14532d",
      width: 2.2, data: BI.series.equip, fmt: v => fmt(v, 1) + "%" });
    if ($("bi-show-struct").checked) series.push({ label: "Estructuras / PIB", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: BI.series.struct, fmt: v => fmt(v, 1) + "%" });
    if ($("bi-show-ip").checked) series.push({ label: "Propiedad intelectual / PIB", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: BI.series.ip, fmt: v => fmt(v, 1) + "%" });
    return { dates: BI.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["bi-show-equip", "bi-show-struct", "bi-show-ip"].forEach(id =>
    $(id).addEventListener("change", () => biChart.draw()));
  biChart.draw();
  $("bi-bucket-table").querySelector("tbody").innerHTML =
    BI.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("bi-era-table").querySelector("tbody").innerHTML =
    BI.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.equip_median_pct, 1)}%</td>` +
      `<td>${fmt(e.equip_end_pct, 1)}%</td>` +
      `<td>${fmt(e.pnfi_median_pct, 1)}%</td>` +
      `<td>${fmt(e.ip_median_pct, 1)}%</td>` +
      `<td>${fmt(e.struct_median_pct, 1)}%</td></tr>`).join("");
  $("bi-facts").textContent =
    `PNFI ${fmt(bi.pnfi_busd, 0)} miles M SAAR, ${signed(bi.pnfi_yoy_pct, 1)}% ` +
    `interanual nominal; equipo ${signed(bi.equip_yoy_pct, 1)}%, estructuras ` +
    `${signed(bi.struct_yoy_pct, 1)}%, IP ${signed(bi.ip_yoy_pct, 1)}%. ` +
    `Contribución aprox. del equipo al crecimiento nominal del PIB ` +
    `${signed(bi.equip_contrib_pp, 2)} pp; cuota publicada BEA ` +
    `${fmt(bi.equip_share_pub_pct, 1)}% (contraste). Equipo mínimo ` +
    `${fmt(bi.equip_min_pct, 1)}% en ${bi.equip_min_date.slice(0, 7)}. ` +
    `Y032RC1Q027SBEA no existe con ese id y PNFIC96 está discontinuada. ` +
    `Código: macro/business_investment_equipment.py.`;

  /* ================= CXXVI. Genómica ARKG/IDNA ================= */
  const gn = GN.current;
  $("gn-intro").innerHTML =
    `Genómica o biotecnología con beta, desde ${gn.start.slice(0, 4)}: ARKG rindió ` +
    `<strong>${fmt(gn.arkg.multiple, 2)}×, CAGR ${fmt(gn.arkg.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(gn.arkg.vol_pct, 0)}% y DD mensual ${fmt(gn.arkg.max_dd_monthly_pct, 0)}%; ` +
    `IDNA ${fmt(gn.idna.multiple, 2)}×, ${fmt(gn.idna.cagr_pct, 1)}%; XBI (biotech ` +
    `amplia) ${fmt(gn.xbi.cagr_pct, 1)}%, IBB ${fmt(gn.ibb.cagr_pct, 1)}%, QQQ ` +
    `${fmt(gn.qqq.cagr_pct, 1)}% y SPY ${fmt(gn.spy.cagr_pct, 1)}%. Corr. ARKG-IDNA ` +
    `${fmt(gn.corr_arkg_idna, 2)}, con XBI ${fmt(gn.corr_arkg_xbi, 2)}/` +
    `${fmt(gn.corr_idna_xbi, 2)}: mismo riesgo biotech, betas a XBI ` +
    `${fmt(gn.beta_arkg_xbi, 2)}/${fmt(gn.beta_idna_xbi, 2)}. Sin sección previa ` +
    `de biotech; robótica ya en CXXI.`;
  numbers("gn-numbers", [
    ["ARKG CAGR", fmt(gn.arkg.cagr_pct, 1) + "%", cls(gn.arkg.cagr_pct)],
    ["IDNA CAGR", fmt(gn.idna.cagr_pct, 1) + "%", cls(gn.idna.cagr_pct)],
    ["Corr. ARKG-IDNA", fmt(gn.corr_arkg_idna, 2), ""],
    ["DD mensual ARKG", fmt(gn.arkg.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function genomicsRow(w) { return nearest(GN.scenario_grid, "weight_arkg_pct", w); }
  function renderGnScenario() {
    const r = genomicsRow(Number($("gn-scenario").value));
    $("gn-scenario-out").textContent = fmt(r.weight_arkg_pct, 0) + "%";
    $("gn-readout").textContent =
      `Mezcla ${fmt(r.weight_arkg_pct, 0)}% ARKG / ${fmt(100 - r.weight_arkg_pct, 0)}% ` +
      `IDNA rebalanceada cada mes desde ${gn.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(gn.corr_arkg_idna, 2)} mezclar reparte el envoltorio, no el riesgo ` +
      `biotech: historia desde 2019, sin GFC.`;
    return r.cagr_pct;
  }
  $("gn-scenario").addEventListener("input", renderGnScenario);
  $("gn-controls").addEventListener("submit", e => e.preventDefault());
  renderGnScenario();
  $("gn-note").textContent = `${gn.start.slice(0, 4)} → ${gn.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const gnChart = makeChart($("gn-chart"), $("gn-tip"), $("gn-chart-readout"), () => {
    const series = [];
    if ($("gn-show-arkg").checked) series.push({ label: "ARKG", color: "#14532d",
      width: 2.2, data: GN.series.arkg, fmt: v => fmt(v, 2) + "×" });
    if ($("gn-show-idna").checked) series.push({ label: "IDNA", color: "#8c2f1b",
      width: 2.0, data: GN.series.idna, fmt: v => fmt(v, 2) + "×" });
    if ($("gn-show-xbi").checked) series.push({ label: "XBI contraste", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: GN.series.xbi, fmt: v => fmt(v, 2) + "×" });
    return { dates: GN.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["gn-show-arkg", "gn-show-idna", "gn-show-xbi"].forEach(id =>
    $(id).addEventListener("change", () => gnChart.draw()));
  gnChart.draw();
  $("gn-asset-table").querySelector("tbody").innerHTML =
    GN.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_xbi, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${fmt(a.dist_growth_pct, 1)}%</td></tr>`).join("");
  $("gn-era-table").querySelector("tbody").innerHTML =
    GN.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.arkg_pct)}">${signed(e.arkg_pct, 0)}%</td>` +
      `<td class="${cls(e.idna_pct)}">${signed(e.idna_pct, 0)}%</td>` +
      `<td class="${cls(e.xbi_pct)}">${signed(e.xbi_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_arkg_xbi, 2)}</td><td>${fmt(e.beta_idna_xbi, 2)}</td></tr>`).join("");
  $("gn-facts").textContent =
    `ARKG en su propio bloque desde ${gn.arkg_own_start.slice(0, 7)}: ` +
    `${fmt(gn.arkg_own.multiple, 2)}×, CAGR ${fmt(gn.arkg_own.cagr_pct, 1)}%, vol ` +
    `${fmt(gn.arkg_own.vol_pct, 0)}% (no comparable con el bloque común). ` +
    `Beta rodante ARKG a XBI ${fmt(gn.beta_roll36, 2)} (mediana ` +
    `${fmt(gn.beta_roll36_median, 2)}); exceso ARKG/IDNA a 36 meses ` +
    `${signed(gn.excess36_pct, 1)}%, ratio en ${fmt(gn.ratio_end, 2)} tras pico ` +
    `${fmt(gn.ratio_max, 2)} en ${gn.ratio_max_date.slice(0, 7)}. Yield de ` +
    `distribución ARKG ${fmt(gn.arkg_dist_yield_pct, 1)}% (sin distribuciones desde 2022; crecimiento 2020–2025 −100%) e IDNA ` +
    `${fmt(gn.idna_dist_yield_pct, 1)}% (TTM, no SEC). ` +
    `Código: strategies/genomics_arkg_idna.py.`;

  /* ================= CXXVII. Mid cap calidad/dividendo ================= */
  const mq = MQ.current;
  $("mc-intro").innerHTML =
    `Calidad contra dividendo, dentro del mid cap y con GFC, desde ` +
    `${mq.start.slice(0, 4)}: XMHQ rindió <strong>${fmt(mq.xmhq.multiple, 1)}×, CAGR ` +
    `${fmt(mq.xmhq.cagr_pct, 1)}%</strong> con vol ${fmt(mq.xmhq.vol_pct, 1)}%; DON ` +
    `${fmt(mq.don.multiple, 1)}×, ${fmt(mq.don.cagr_pct, 1)}%, vol ` +
    `${fmt(mq.don.vol_pct, 1)}%; IJH (mid amplio) ${fmt(mq.ijh.cagr_pct, 1)}% y SPY ` +
    `${fmt(mq.spy.cagr_pct, 1)}%. Betas a IJH ${fmt(mq.beta_xmhq_ijh, 2)}/` +
    `${fmt(mq.beta_don_ijh, 2)}, corr. XMHQ-DON ${fmt(mq.corr_xmhq_don, 2)}, yield ` +
    `XMHQ ${fmt(mq.xmhq_dist_yield_pct, 1)}% contra DON ${fmt(mq.don_dist_yield_pct, 1)}% ` +
    `y crecimiento de distribución 2010–2025 ${fmt(mq.xmhq_dist_growth_pct, 1)}% ` +
    `contra ${fmt(mq.don_dist_growth_pct, 1)}%. Small calidad ya en CXXII (desde ` +
    `2016, sin GFC) y SCHD large en LXXXII.`;
  numbers("mc-numbers", [
    ["XMHQ CAGR", fmt(mq.xmhq.cagr_pct, 1) + "%", cls(mq.xmhq.cagr_pct)],
    ["DON CAGR", fmt(mq.don.cagr_pct, 1) + "%", cls(mq.don.cagr_pct)],
    ["Beta DON a IJH", fmt(mq.beta_don_ijh, 2), ""],
    ["Yield dist. DON", fmt(mq.don_dist_yield_pct, 1) + "%", ""],
  ]);
  function midcapRow(w) { return nearest(MQ.scenario_grid, "weight_xmhq_pct", w); }
  function renderMqScenario() {
    const r = midcapRow(Number($("mc-scenario").value));
    $("mc-scenario-out").textContent = fmt(r.weight_xmhq_pct, 0) + "%";
    $("mc-readout").textContent =
      `Mezcla ${fmt(r.weight_xmhq_pct, 0)}% XMHQ / ${fmt(100 - r.weight_xmhq_pct, 0)}% ` +
      `DON rebalanceada cada mes desde ${mq.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(mq.corr_xmhq_don, 2)} mezclar reparte la etiqueta, no el riesgo mid: ` +
      `historia con GFC incluida.`;
    return r.cagr_pct;
  }
  $("mc-scenario").addEventListener("input", renderMqScenario);
  $("mc-controls").addEventListener("submit", e => e.preventDefault());
  renderMqScenario();
  $("mc-note").textContent = `${mq.start.slice(0, 4)} → ${mq.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const mqChart = makeChart($("mc-chart"), $("mc-tip"), $("mc-chart-readout"), () => {
    const series = [];
    if ($("mc-show-xmhq").checked) series.push({ label: "XMHQ calidad mid", color: "#14532d",
      width: 2.2, data: MQ.series.xmhq, fmt: v => fmt(v, 2) + "×" });
    if ($("mc-show-don").checked) series.push({ label: "DON dividendo mid", color: "#8c2f1b",
      width: 2.0, data: MQ.series.don, fmt: v => fmt(v, 2) + "×" });
    if ($("mc-show-ijh").checked) series.push({ label: "IJH mid amplio", color: "#b07d2b",
      width: 1.6, dash: [5, 4], data: MQ.series.ijh, fmt: v => fmt(v, 2) + "×" });
    return { dates: MQ.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["mc-show-xmhq", "mc-show-don", "mc-show-ijh"].forEach(id =>
    $(id).addEventListener("change", () => mqChart.draw()));
  mqChart.draw();
  $("mc-asset-table").querySelector("tbody").innerHTML =
    MQ.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_ijh, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${fmt(a.dist_growth_pct, 1)}%</td></tr>`).join("");
  $("mc-era-table").querySelector("tbody").innerHTML =
    MQ.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.xmhq_pct)}">${signed(e.xmhq_pct, 0)}%</td>` +
      `<td class="${cls(e.don_pct)}">${signed(e.don_pct, 0)}%</td>` +
      `<td class="${cls(e.ijh_pct)}">${signed(e.ijh_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_xmhq_ijh, 2)}</td><td>${fmt(e.beta_don_ijh, 2)}</td></tr>`).join("");
  $("mc-facts").textContent =
    `Beta rodante XMHQ a IJH ${fmt(mq.beta_roll36, 2)} (mediana ` +
    `${fmt(mq.beta_roll36_median, 2)}); exceso XMHQ/DON a 36 meses ` +
    `${signed(mq.excess36_pct, 1)}%, ratio en ${fmt(mq.ratio_end, 2)} tras pico ` +
    `${fmt(mq.ratio_max, 2)} en ${mq.ratio_max_date.slice(0, 7)}. Captura contra IJH: ` +
    `XMHQ ${fmt(mq.xmhq_capture_ijh.up_capture, 2)}/` +
    `${fmt(mq.xmhq_capture_ijh.down_capture, 2)}, DON ` +
    `${fmt(mq.don_capture_ijh.up_capture, 2)}/` +
    `${fmt(mq.don_capture_ijh.down_capture, 2)}. Yield TTM, no SEC. ` +
    `Código: strategies/midcap_quality_dividend.py.`;

  window.FA_WAVE28 = { marginRow, equipRow, genomicsRow, midcapRow };
})();
