"use strict";
/* Finance Analytics ola 34 — composición del PCE duraderos/no
   duraderos/servicios (CLI, duraderos ya en CXV), inventarios
   contra inversión fija dentro de I (CLII, inventarios/PIB ya
   en CXIV, C/I/G en CXLVIII), blockchain BLOK contra BKCH
   (CLIII, bitcoin ya en LXXII, BITQ vivo en bloque propio) y
   small cap IJR contra VB (CLIV, small/value ya en XLVII).
   Datos reales FRED/yfinance; escenarios = consulta de tabla
   o mezcla histórica etiquetada. Validado en
   tests/validate_wave34.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PC = window.PCECOMP_DATA, IV = window.INVFIXED_DATA,
        BC = window.BLOCKCHAIN_DATA, SC = window.SMALLCAP_DATA;
  if (!PC || !IV || !BC || !SC) {
    $("pc-intro").textContent = "No se pudieron cargar los datos de la ola 34. " +
      "Ejecuta macro/pce_composition.py, " +
      "macro/inventory_fixed_investment.py, " +
      "strategies/blockchain_blok_bkch.py y " +
      "strategies/smallcap_ijr_vb.py.";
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

  /* tira de edición CLI–CLIV */
  $("strip-pcecomp").textContent =
    `servicios ${fmt(PC.current.serv_share_pct, 1)}% del PCE · bienes ${fmt(PC.current.goods_share_pct, 0)}%`;
  $("strip-invfixed").textContent =
    `inventarios ${signed(IV.current.inv_pp, 1)} pp · fija ${signed(IV.current.fixed_pp, 1)} pp al PIB`;
  $("strip-blockchain").textContent =
    `BLOK ${fmt(BC.current.blok.cagr_pct, 1)}% vs BKCH ${fmt(BC.current.bkch.cagr_pct, 1)}% CAGR`;
  $("strip-smallcap").textContent =
    `IJR ${fmt(SC.current.ijr.cagr_pct, 1)}% vs VB ${fmt(SC.current.vb.cagr_pct, 1)}% CAGR`;

  /* ============ CLI. Composición del PCE ============ */
  const pc = PC.current;
  $("pc-intro").innerHTML =
    `De qué está hecho el consumo, al ${pc.asof.slice(0, 7)}: servicios ` +
    `<strong>${fmt(pc.serv_share_pct, 1)}% del PCE nominal (percentil ` +
    `${fmt(pc.serv_percentile, 0)} desde 1959)</strong>, no duraderos ` +
    `${fmt(pc.nondur_share_pct, 1)}% (percentil ${fmt(pc.nondur_percentile, 0)}) ` +
    `y duraderos ${fmt(pc.dur_share_pct, 1)}% (percentil ` +
    `${fmt(pc.dur_percentile, 0)}); bienes en total ` +
    `${fmt(pc.goods_share_pct, 1)}%. Cuotas nominales, precio incluido: ` +
    `duraderos solos ya en CXV y ventas/control en LXXXIX. Crecimiento ` +
    `nominal i.a. total ${signed(pc.total_yoy_pct, 1)}%, servicios ` +
    `${signed(pc.serv_yoy_pct, 1)}%. Forward SPY ` +
    `${fmt(pc.corr_forward_spy, 2)}: composición, no señal.`;
  numbers("pc-numbers", [
    ["Servicios", fmt(pc.serv_share_pct, 1) + "% PCE", ""],
    ["No duraderos", fmt(pc.nondur_share_pct, 1) + "% PCE", ""],
    ["Duraderos", fmt(pc.dur_share_pct, 1) + "% PCE", ""],
    ["Bienes total", fmt(pc.goods_share_pct, 1) + "% PCE", ""],
  ]);
  function pceCompRow(v) { return nearest(PC.scenario_grid, "services_share_pct", v); }
  function renderPcScenario() {
    const r = pceCompRow(Number($("pc-scenario").value));
    $("pc-scenario-out").textContent = fmt(r.services_share_pct, 1) + "%";
    const spyTxt = r.spy_fwd12_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd12_median_pct, 1)}% mediano`;
    $("pc-readout").textContent =
      `Servicios al ${fmt(r.services_share_pct, 1)}% del PCE = régimen ` +
      `«${r.bucket}» (${fmt(r.months, 0)} meses, rezago 1 mes por ` +
      `publicación): ${spyTxt} a 12 meses y hubo recesión en 12 meses el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). La cuota sube con la renta y el precio ` +
      `relativo de servicios: consulta histórica.`;
    return r.recession_share_pct;
  }
  $("pc-scenario").addEventListener("input", renderPcScenario);
  $("pc-controls").addEventListener("submit", e => e.preventDefault());
  renderPcScenario();
  $("pc-note").textContent = `1959 → ${pc.asof.slice(0, 7)} · mensual, % del PCE nominal`;
  const pcChart = makeChart($("pc-chart"), $("pc-tip"), $("pc-chart-readout"), () => {
    const series = [];
    if ($("pc-show-serv").checked) series.push({ label: "Servicios", color: "#14532d",
      width: 2.2, data: PC.series.serv, fmt: v => fmt(v, 1) + "%" });
    if ($("pc-show-nondur").checked) series.push({ label: "No duraderos", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PC.series.nondur, fmt: v => fmt(v, 1) + "%" });
    if ($("pc-show-dur").checked) series.push({ label: "Duraderos", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PC.series.dur, fmt: v => fmt(v, 1) + "%" });
    if ($("pc-show-goods").checked) series.push({ label: "Bienes total", color: "#31556e",
      width: 1.6, dash: [8, 3], data: PC.series.goods, fmt: v => fmt(v, 1) + "%" });
    return { dates: PC.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["pc-show-serv", "pc-show-nondur", "pc-show-dur", "pc-show-goods"].forEach(id =>
    $(id).addEventListener("change", () => pcChart.draw()));
  pcChart.draw();
  $("pc-bucket-table").querySelector("tbody").innerHTML =
    PC.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.months, 0)}</td>` +
      `<td>${b.spy_fwd12_median_pct === null ? "—" : signed(b.spy_fwd12_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("pc-era-table").querySelector("tbody").innerHTML =
    PC.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.months, 0)}</td>` +
      `<td>${fmt(e.dur_median_pct, 1)}%</td>` +
      `<td>${fmt(e.nondur_median_pct, 1)}%</td>` +
      `<td>${fmt(e.serv_median_pct, 1)}%</td>` +
      `<td>${fmt(e.goods_median_pct, 1)}%</td></tr>`).join("");
  $("pc-facts").textContent =
    `PCE nominal ${fmt(pc.total_bn, 0)} miles M SAAR; i.a. duraderos ` +
    `${signed(pc.dur_yoy_pct, 1)}%, no duraderos ${signed(pc.nondur_yoy_pct, 1)}%, ` +
    `servicios ${signed(pc.serv_yoy_pct, 1)}%. Servicios tocaron máximo ` +
    `${fmt(pc.serv_max_pct, 1)}% en ${pc.serv_max_date.slice(0, 7)} y mínimo ` +
    `${fmt(pc.serv_min_pct, 1)}% en ${pc.serv_min_date.slice(0, 7)}; duraderos ` +
    `máximo ${fmt(pc.dur_max_pct, 1)}% en ${pc.dur_max_date.slice(0, 7)} y no ` +
    `duraderos ${fmt(pc.nondur_max_pct, 1)}% en ${pc.nondur_max_date.slice(0, 7)}: ` +
    `el desplazamiento bienes→servicios es de décadas, no del ciclo. Las tres ` +
    `cuotas suman el total (error identidad máximo ` +
    `${fmt(pc.identity_max_err_pct, 2)}%); corr. duraderos-no duraderos ` +
    `${fmt(pc.corr_dur_nondur, 2)}. Bucket <60% sin SPY (antes de 1993), no ` +
    `comparable. Código: macro/pce_composition.py.`;

  /* ============ CLII. Inventarios contra inversión fija ============ */
  const iv = IV.current;
  $("ifx-intro").innerHTML =
    `Dentro de la inversión, al ${iv.asof.slice(0, 7)}: fija ` +
    `${signed(iv.fixed_pp, 2)} pp (no residencial ${signed(iv.nonres_pp, 2)}: ` +
    `estructuras ${signed(iv.struct_pp, 2)} + equipo/IP ` +
    `${signed(iv.equip_ip_pp, 2)} residuo calculado; residencial ` +
    `${signed(iv.resid_pp, 2)}) + inventarios <strong>${signed(iv.inv_pp, 2)} pp ` +
    `(percentil ${fmt(iv.inv_percentile, 0)})</strong> = I ` +
    `${signed(iv.total_i_pp, 2)} pp, con PIB real ${signed(iv.gdp_pct, 1)}% SAAR. ` +
    `Inventarios/PIB ya en CXIV y C/I/G en CXLVIII. Forward SPY ` +
    `${fmt(iv.corr_forward_spy, 2)}: la estantería revierte, no anuncia.`;
  numbers("ifx-numbers", [
    ["Inversión fija", signed(iv.fixed_pp, 2) + " pp", cls(iv.fixed_pp)],
    ["Inventarios", signed(iv.inv_pp, 2) + " pp", cls(iv.inv_pp)],
    ["No residencial", signed(iv.nonres_pp, 2) + " pp", ""],
    ["Residencial", signed(iv.resid_pp, 2) + " pp", cls(iv.resid_pp)],
  ]);
  function invFixedRow(v) { return nearest(IV.scenario_grid, "inv_pp", v); }
  function renderIvScenario() {
    const r = invFixedRow(Number($("ifx-scenario").value));
    $("ifx-scenario-out").textContent = signed(r.inv_pp, 2) + " pp";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("ifx-readout").textContent =
      `Contribución de inventarios supuesta de ${signed(r.inv_pp, 2)} pp = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). Acumular hoy resta mañana: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("ifx-scenario").addEventListener("input", renderIvScenario);
  $("ifx-controls").addEventListener("submit", e => e.preventDefault());
  renderIvScenario();
  $("ifx-note").textContent = `1947 → ${iv.asof.slice(0, 7)} · trimestral, pp SAAR`;
  const ivChart = makeChart($("ifx-chart"), $("ifx-tip"), $("ifx-chart-readout"), () => {
    const series = [];
    if ($("ifx-show-fixed").checked) series.push({ label: "Fija", color: "#14532d",
      width: 2.2, data: IV.series.fixed, fmt: v => signed(v, 2) + " pp" });
    if ($("ifx-show-inv").checked) series.push({ label: "Inventarios", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: IV.series.inv, fmt: v => signed(v, 2) + " pp" });
    if ($("ifx-show-nonres").checked) series.push({ label: "No residencial", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: IV.series.nonres, fmt: v => signed(v, 2) + " pp" });
    if ($("ifx-show-resid").checked) series.push({ label: "Residencial", color: "#31556e",
      width: 1.6, dash: [8, 3], data: IV.series.resid, fmt: v => signed(v, 2) + " pp" });
    return { dates: IV.series.dates, series, yFmt: v => fmt(v, 0) + " pp" };
  });
  ["ifx-show-fixed", "ifx-show-inv", "ifx-show-nonres", "ifx-show-resid"].forEach(id =>
    $(id).addEventListener("change", () => ivChart.draw()));
  ivChart.draw();
  $("ifx-bucket-table").querySelector("tbody").innerHTML =
    IV.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("ifx-era-table").querySelector("tbody").innerHTML =
    IV.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${signed(e.fixed_median_pp, 2)} pp</td>` +
      `<td>${signed(e.nonres_median_pp, 2)} pp</td>` +
      `<td>${signed(e.resid_median_pp, 2)} pp</td>` +
      `<td>${signed(e.inv_median_pp, 2)} pp</td>` +
      `<td>${fmt(e.inv_abs_median_pp, 2)} pp</td></tr>`).join("");
  $("ifx-facts").textContent =
    `Medianas fija/inventarios ${signed(iv.fixed_median_pp, 2)}/` +
    `${signed(iv.inv_median_pp, 2)} pp; |inventarios| mediana ` +
    `${fmt(iv.inv_abs_median_pp, 2)} pp contra |fija| ` +
    `${fmt(iv.fixed_abs_median_pp, 2)} pp, positiva el ` +
    `${fmt(iv.inv_positive_pct, 0)}% contra ${fmt(iv.fixed_positive_pct, 0)}% de ` +
    `trimestres: inventarios oscilan alrededor de cero. No agrícola ` +
    `${signed(iv.nonfarm_inv_pp, 2)} pp de los ${signed(iv.inv_pp, 2)} pp. ` +
    `Extremos ${signed(iv.inv_max_pp, 1)} pp en ${iv.inv_max_date.slice(0, 7)} y ` +
    `${signed(iv.inv_min_pp, 1)} pp en ${iv.inv_min_date.slice(0, 7)}. Identidades ` +
    `fija+inventarios=I y no residencial+residencial=fija: error máximo ` +
    `${fmt(iv.identity_total_max_err_pp, 2)} pp. Equipo+IP es residuo calculado ` +
    `(la serie de equipo muere en 2013 en FRED). Corr. inventarios-fija ` +
    `${fmt(iv.corr_inv_fixed, 2)}. Código: macro/inventory_fixed_investment.py.`;

  /* ============ CLIII. Blockchain BLOK vs BKCH ============ */
  const bc = BC.current;
  $("blk-intro").innerHTML =
    `Blockchain cotizado, desde ${bc.start.slice(0, 4)}: BLOK rindió ` +
    `<strong>${fmt(bc.blok.multiple, 2)}×, CAGR ${fmt(bc.blok.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(bc.blok.vol_pct, 0)}% y DD mensual ${fmt(bc.blok.max_dd_monthly_pct, 0)}%; ` +
    `BKCH ${fmt(bc.bkch.multiple, 2)}×, ${fmt(bc.bkch.cagr_pct, 1)}% con vol ` +
    `${fmt(bc.bkch.vol_pct, 0)}%; QQQ (contraste) ${fmt(bc.qqq.cagr_pct, 1)}% y SPY ` +
    `${fmt(bc.spy.cagr_pct, 1)}%. Corr. BLOK-BKCH ${fmt(bc.corr_blok_bkch, 2)}, ` +
    `betas a SPY ${fmt(bc.beta_blok_spy, 2)}/${fmt(bc.beta_bkch_spy, 2)}: beta ` +
    `cripto en envoltorio de acciones. Comisiones declaradas BLOK 0,70% y BKCH ` +
    `0,50% (BITQ vivo desde ${bc.bitq_own_start.slice(0, 7)}, bloque propio). ` +
    `Bitcoin ya en LXXII.`;
  numbers("blk-numbers", [
    ["BLOK CAGR", fmt(bc.blok.cagr_pct, 1) + "%", cls(bc.blok.cagr_pct)],
    ["BKCH CAGR", fmt(bc.bkch.cagr_pct, 1) + "%", cls(bc.bkch.cagr_pct)],
    ["Corr. BLOK-BKCH", fmt(bc.corr_blok_bkch, 2), ""],
    ["DD mensual BKCH", fmt(bc.bkch.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function blockchainRow(w) { return nearest(BC.scenario_grid, "weight_blok_pct", w); }
  function renderBcScenario() {
    const r = blockchainRow(Number($("blk-scenario").value));
    $("blk-scenario-out").textContent = fmt(r.weight_blok_pct, 0) + "%";
    $("blk-readout").textContent =
      `Mezcla ${fmt(r.weight_blok_pct, 0)}% BLOK / ${fmt(100 - r.weight_blok_pct, 0)}% ` +
      `BKCH rebalanceada cada mes desde ${bc.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(bc.corr_blok_bkch, 2)} mezclar reparte el envoltorio, no el riesgo ` +
      `cripto: historia desde 2021, sin GFC.`;
    return r.cagr_pct;
  }
  $("blk-scenario").addEventListener("input", renderBcScenario);
  $("blk-controls").addEventListener("submit", e => e.preventDefault());
  renderBcScenario();
  $("blk-note").textContent = `${bc.start.slice(0, 4)} → ${bc.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const bcChart = makeChart($("blk-chart"), $("blk-tip"), $("blk-chart-readout"), () => {
    const series = [];
    if ($("blk-show-blok").checked) series.push({ label: "BLOK blockchain", color: "#14532d",
      width: 2.2, data: BC.series.blok, fmt: v => fmt(v, 2) + "×" });
    if ($("blk-show-bkch").checked) series.push({ label: "BKCH blockchain", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: BC.series.bkch, fmt: v => fmt(v, 2) + "×" });
    if ($("blk-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: BC.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: BC.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["blk-show-blok", "blk-show-bkch", "blk-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => bcChart.draw()));
  bcChart.draw();
  $("blk-asset-table").querySelector("tbody").innerHTML =
    BC.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("blk-era-table").querySelector("tbody").innerHTML =
    BC.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.blok_pct)}">${signed(e.blok_pct, 0)}%</td>` +
      `<td class="${cls(e.bkch_pct)}">${signed(e.bkch_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_blok_spy, 2)}</td><td>${fmt(e.beta_bkch_spy, 2)}</td></tr>`).join("");
  $("blk-facts").textContent =
    `BLOK en su propio bloque desde ${bc.blok_own_start.slice(0, 7)}: ` +
    `${fmt(bc.blok_own.multiple, 2)}×, CAGR ${fmt(bc.blok_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(bc.blok_own.max_dd_monthly_pct, 0)}% (no comparable); BITQ propio ` +
    `desde ${bc.bitq_own_start.slice(0, 7)}: ${fmt(bc.bitq_own.multiple, 2)}×, vol ` +
    `${fmt(bc.bitq_own.vol_pct, 0)}%, DD ${fmt(bc.bitq_own.max_dd_monthly_pct, 0)}%. ` +
    `Beta rodante BLOK a SPY ${fmt(bc.beta_roll36, 2)} (mediana ` +
    `${fmt(bc.beta_roll36_median, 2)}); exceso BLOK/BKCH a 36 meses ` +
    `${signed(bc.excess36_pct, 1)}%. Yield de distribución BLOK ` +
    `${fmt(bc.blok_dist_yield_pct, 1)}% y BKCH ${fmt(bc.bkch_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC; irregular, crecimiento no calculable en BLOK). ` +
    `Código: strategies/blockchain_blok_bkch.py.`;

  /* ============ CLIV. Small cap IJR vs VB ============ */
  const sc = SC.current;
  $("sml-intro").innerHTML =
    `Small cap puro, desde ${sc.start.slice(0, 4)}: IJR (S&amp;P SmallCap 600) ` +
    `rindió <strong>${fmt(sc.ijr.multiple, 1)}×, CAGR ${fmt(sc.ijr.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(sc.ijr.vol_pct, 1)}%; VB (Morningstar) ${fmt(sc.vb.multiple, 1)}×, ` +
    `${fmt(sc.vb.cagr_pct, 1)}%; SPY (contraste large) ${fmt(sc.spy.cagr_pct, 1)}% e ` +
    `IWM (Russell 2000) ${fmt(sc.iwm.cagr_pct, 1)}%. Betas a SPY ` +
    `${fmt(sc.beta_ijr_spy, 2)}/${fmt(sc.beta_vb_spy, 2)}, corr. IJR-VB ` +
    `${fmt(sc.corr_ijr_vb, 2)}: mismo tamaño, índice distinto, casi mismo retorno. ` +
    `Comisiones declaradas IJR 0,06% y VB 0,03%; yield de distribución ` +
    `${fmt(sc.ijr_dist_yield_pct, 1)}% contra ${fmt(sc.vb_dist_yield_pct, 1)}%. ` +
    `Small/value ya en XLVII.`;
  numbers("sml-numbers", [
    ["IJR CAGR", fmt(sc.ijr.cagr_pct, 1) + "%", cls(sc.ijr.cagr_pct)],
    ["VB CAGR", fmt(sc.vb.cagr_pct, 1) + "%", cls(sc.vb.cagr_pct)],
    ["Corr. IJR-VB", fmt(sc.corr_ijr_vb, 2), ""],
    ["Vol diferencia", fmt(sc.tracking_te_pct, 2) + "%", ""],
  ]);
  function smallcapRow(w) { return nearest(SC.scenario_grid, "weight_ijr_pct", w); }
  function renderScScenario() {
    const r = smallcapRow(Number($("sml-scenario").value));
    $("sml-scenario-out").textContent = fmt(r.weight_ijr_pct, 0) + "%";
    $("sml-readout").textContent =
      `Mezcla ${fmt(r.weight_ijr_pct, 0)}% IJR / ${fmt(100 - r.weight_ijr_pct, 0)}% ` +
      `VB rebalanceada cada mes desde ${sc.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(sc.corr_ijr_vb, 2)} mezclar cambia el índice, no el tamaño: ` +
      `común con GFC incluida.`;
    return r.cagr_pct;
  }
  $("sml-scenario").addEventListener("input", renderScScenario);
  $("sml-controls").addEventListener("submit", e => e.preventDefault());
  renderScScenario();
  $("sml-note").textContent = `${sc.start.slice(0, 4)} → ${sc.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const scChart = makeChart($("sml-chart"), $("sml-tip"), $("sml-chart-readout"), () => {
    const series = [];
    if ($("sml-show-ijr").checked) series.push({ label: "IJR S&P SmallCap", color: "#14532d",
      width: 2.2, data: SC.series.ijr, fmt: v => fmt(v, 2) + "×" });
    if ($("sml-show-vb").checked) series.push({ label: "VB Morningstar", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: SC.series.vb, fmt: v => fmt(v, 2) + "×" });
    if ($("sml-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: SC.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: SC.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["sml-show-ijr", "sml-show-vb", "sml-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => scChart.draw()));
  scChart.draw();
  $("sml-asset-table").querySelector("tbody").innerHTML =
    SC.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("sml-era-table").querySelector("tbody").innerHTML =
    SC.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.ijr_pct)}">${signed(e.ijr_pct, 0)}%</td>` +
      `<td class="${cls(e.vb_pct)}">${signed(e.vb_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_ijr_spy, 2)}</td><td>${fmt(e.beta_vb_spy, 2)}</td></tr>`).join("");
  $("sml-facts").textContent =
    `IJR en su propio bloque desde ${sc.ijr_own_start.slice(0, 7)}: ` +
    `${fmt(sc.ijr_own.multiple, 1)}×, CAGR ${fmt(sc.ijr_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(sc.ijr_own.max_dd_monthly_pct, 0)}% (no comparable); IWM propio ` +
    `desde ${sc.iwm_own_start.slice(0, 7)}: CAGR ${fmt(sc.iwm_own.cagr_pct, 1)}%. ` +
    `Diferencia mensual IJR−VB mediana ${signed(sc.tracking_diff_median_pp, 2)} pp, ` +
    `volatilidad de la diferencia anualizada ${fmt(sc.tracking_te_pct, 2)}% e IJR ` +
    `ganó el ${fmt(sc.ijr_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(sc.excess36_pct, 1)}%. Crecimiento de distribución 2010–2025 IJR ` +
    `${fmt(sc.ijr_dist_growth_pct, 1)}% contra VB ${fmt(sc.vb_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/smallcap_ijr_vb.py.`;

  window.FA_WAVE34 = { pceCompRow, invFixedRow, blockchainRow, smallcapRow };
})();
