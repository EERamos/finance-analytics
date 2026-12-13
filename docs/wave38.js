"use strict";
/* Finance Analytics ola 38 — comida fuera contra en casa PCE
   (CLXVII, en casa ya en CLIX, recreación en CLXIII), IP
   software contra I+D (CLXVIII, equipo/IP en CLX), mercados
   de capitales KCE contra IAI (CLXIX, ninguno en el repo,
   bancos regionales en CLXV) y alto dividendo SPHD contra
   HDV (CLXX, PFF ya en ola 8 y SPLV en CII: pivote
   declarado). Datos reales FRED/yfinance; escenarios =
   consulta de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave38.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PR = window.PCEFOOD_DATA, ES = window.IPDETAIL_DATA,
        RB = window.CAPMARKETS_DATA, DV = window.HIGHDIV_DATA;
  if (!PR || !ES || !RB || !DV) {
    $("pfd-intro").textContent = "No se pudieron cargar los datos de la ola 38. " +
      "Ejecuta macro/pce_food_services_home.py, macro/ip_software_rd.py, " +
      "strategies/capital_markets_kce_iai.py y strategies/high_dividend_sphd_hdv.py.";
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
  $("strip-pcefood").textContent =
    `servicios ${fmt(PR.current.fserv_food_pct, 1)}% de la comida · empate`;
  $("strip-ipdetail").textContent =
    `I+D ${fmt(ES.current.rd_iptot_pct, 1)}% de IP · software ${fmt(ES.current.soft_iptot_pct, 1)}%`;
  $("strip-capmarkets").textContent =
    `KCE ${fmt(RB.current.kce.cagr_pct, 1)}% vs IAI ${fmt(RB.current.iai.cagr_pct, 1)}% CAGR`;
  $("strip-highdiv").textContent =
    `SPHD ${fmt(DV.current.sphd.cagr_pct, 1)}% vs HDV ${fmt(DV.current.hdv.cagr_pct, 1)}% CAGR`;

  const pr = PR.current;
  $("pfd-intro").innerHTML =
    `Empate histórico al ${pr.asof.slice(0, 7)}: servicios de comida y ` +
    `alojamiento <strong>${fmt(pr.fserv_pce_pct, 1)}% del PCE, ` +
    `${fmt(pr.fserv_food_pct, 1)}% del total comida (máximo desde 1959, ` +
    `ratio ${fmt(pr.ratio_fserv_fhome, 2)}×)</strong> contra comida en casa ` +
    `${fmt(pr.fhome_pce_pct, 1)}% del PCE (percentil ${fmt(pr.fhome_percentile, 0)}, ` +
    `mínimo); juntos ${fmt(pr.food_pce_pct, 1)}% del PCE contra ` +
    `${fmt(PR.eras[0].food_median_pct, 1)}% en 1959–1969, cuando servicios ` +
    `era solo ${fmt(PR.eras[0].fserv_food_median_pct, 0)}% de la comida. ` +
    `Servicios incluye alojamiento (declarado; subserie pura inexistente en ` +
    `FRED); en casa ya en CLIX, recreación en CLXIII. I.a. servicios ` +
    `${signed(pr.fserv_yoy_pct, 1)}%, en casa ${signed(pr.fhome_yoy_pct, 1)}%. ` +
    `Forward SPY ${fmt(pr.corr_forward_spy, 2)}: tendencia, no señal.`;
  numbers("pfd-numbers", [
    ["Servicios+aloj.", fmt(pr.fserv_pce_pct, 1) + "% PCE", ""],
    ["En casa", fmt(pr.fhome_pce_pct, 1) + "% PCE", ""],
    ["Servicios/comida", fmt(pr.fserv_food_pct, 1) + "%", ""],
    ["Ratio fuera/casa", fmt(pr.ratio_fserv_fhome, 2) + "×", ""],
  ]);
  function pceFoodRow(v) { return nearest(PR.scenario_grid, "fserv_share_pct", v); }
  function renderPrScenario() {
    const r = pceFoodRow(Number($("pfd-scenario").value));
    $("pfd-scenario-out").textContent = fmt(r.fserv_share_pct, 0) + "%";
    if (r.quarters === 0) {
      $("pfd-readout").textContent =
        `Servicios al ${fmt(r.fserv_share_pct, 0)}% de la comida = régimen ` +
        `«${r.bucket}» sin trimestres históricos: nunca ha pasado desde 1959, ` +
        `no hay bucket que consultar.`;
      return r.recession_share_pct;
    }
    const warn = r.bucket.includes("<35")
      ? " Ojo: ese régimen tiene un solo trimestre con SPY, no es comparable." : "";
    $("pfd-readout").textContent =
      `Servicios al ${fmt(r.fserv_share_pct, 0)}% de la comida = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano a 4 ` +
      `trimestres y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993).${warn} La cuota sube con la renta: consulta histórica.`;
    return r.recession_share_pct;
  }
  $("pfd-scenario").addEventListener("input", renderPrScenario);
  $("pfd-controls").addEventListener("submit", e => e.preventDefault());
  renderPrScenario();
  $("pfd-note").textContent = `1959 → ${pr.asof.slice(0, 7)} · trimestral, % del PCE nominal`;
  const prChart = makeChart($("pfd-chart"), $("pfd-tip"), $("pfd-chart-readout"), () => {
    const series = [];
    if ($("pfd-show-food").checked) series.push({ label: "Comida total", color: "#14532d",
      width: 2.2, data: PR.series.food, fmt: v => fmt(v, 1) + "%" });
    if ($("pfd-show-fhome").checked) series.push({ label: "En casa", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PR.series.fhome, fmt: v => fmt(v, 1) + "%" });
    if ($("pfd-show-fserv").checked) series.push({ label: "Servicios+alojamiento", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PR.series.fserv, fmt: v => fmt(v, 1) + "%" });
    return { dates: PR.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["pfd-show-food", "pfd-show-fhome", "pfd-show-fserv"].forEach(id =>
    $(id).addEventListener("change", () => prChart.draw()));
  prChart.draw();
  $("pfd-bucket-table").querySelector("tbody").innerHTML =
    PR.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("pfd-era-table").querySelector("tbody").innerHTML =
    PR.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.fserv_median_pct, 1)}%</td><td>${fmt(e.fhome_median_pct, 1)}%</td>` +
      `<td>${fmt(e.food_median_pct, 1)}%</td><td>${fmt(e.fserv_food_median_pct, 1)}%</td>` +
      `<td>${fmt(e.fserv_serv_median_pct, 1)}%</td><td>${fmt(e.fhome_nondur_median_pct, 1)}%</td></tr>`).join("");
  $("pfd-facts").textContent =
    `Servicios+alojamiento ${fmt(pr.fserv_bn, 0)} miles M SAAR, en casa ` +
    `${fmt(pr.fhome_bn, 0)}; servicios ${fmt(pr.fserv_serv_pct, 1)}% de servicios ` +
    `PCE, en casa ${fmt(pr.fhome_nondur_pct, 1)}% de no duraderos; i.a. PCE ` +
    `${signed(pr.pce_yoy_pct, 1)}%. En casa máximo ${fmt(pr.fhome_max_pct, 1)}% del ` +
    `PCE en ${pr.fhome_max_date.slice(0, 7)} y mínimo hoy; servicios/comida mínimo ` +
    `${fmt(pr.fserv_food_min_pct, 1)}% en ${pr.fserv_food_min_date.slice(0, 7)}. ` +
    `Denominadores mensuales promediados al trimestre; corr. fuera-casa ` +
    `${fmt(pr.corr_fserv_fhome, 2)}. Bucket <35% con 1 trimestre SPY, >55% sin ` +
    `trimestres. Código: macro/pce_food_services_home.py.`;

  const es = ES.current;
  $("ipd-intro").innerHTML =
    `IP por dentro, al ${es.asof.slice(0, 7)}: I+D ` +
    `<strong>${fmt(es.rd_iptot_pct, 1)}% de la IP</strong>, software ` +
    `${fmt(es.soft_iptot_pct, 1)}% y originals (residuo) ${fmt(es.orig_iptot_pct, 1)}%; ` +
    `I+D es ${fmt(es.rd_softrd_pct, 1)}% de software+I+D (percentil ` +
    `${fmt(es.rd_percentile, 0)} desde 1959, ratio ${fmt(es.ratio_rd_soft, 2)}×, ` +
    `mínimo ${fmt(es.rd_min_pct, 1)}% en ${es.rd_min_date.slice(0, 7)}): software ` +
    `recortó décadas, I+D repunta. Equipo/IP ya en CLX: aquí dentro de IP. I.a. ` +
    `software ${signed(es.soft_yoy_pct, 1)}%, I+D ${signed(es.rd_yoy_pct, 1)}%. ` +
    `Forward SPY ${fmt(es.corr_forward_spy, 2)}: composición, no temporizador.`;
  numbers("ipd-numbers", [
    ["Software", fmt(es.soft_iptot_pct, 1) + "% IP", ""],
    ["I+D", fmt(es.rd_iptot_pct, 1) + "% IP", ""],
    ["Originals", fmt(es.orig_iptot_pct, 1) + "% IP", ""],
    ["I+D/software+I+D", fmt(es.rd_softrd_pct, 1) + "%", ""],
  ]);
  function ipDetailRow(v) { return nearest(ES.scenario_grid, "rd_share_pct", v); }
  function renderEsScenario() {
    const r = ipDetailRow(Number($("ipd-scenario").value));
    $("ipd-scenario-out").textContent = fmt(r.rd_share_pct, 0) + "%";
    if (r.quarters === 0) {
      $("ipd-readout").textContent =
        `I+D al ${fmt(r.rd_share_pct, 0)}% de software+I+D = régimen «${r.bucket}» ` +
        `sin trimestres históricos: el software nunca ha pesado tanto desde 1959, ` +
        `no hay bucket que consultar.`;
      return r.gdp_fwd4_median_pct;
    }
    $("ipd-readout").textContent =
      `I+D al ${fmt(r.rd_share_pct, 0)}% de software+I+D = régimen «${r.bucket}» ` +
      `(${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por publicación): el PIB ` +
      `real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% a 4 trimestres, SPY ` +
      `${signed(r.spy_fwd4_median_pct, 1)}% mediano y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo submuestra ` +
      `desde 1993). La cuota baja cuando el software crece: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("ipd-scenario").addEventListener("input", renderEsScenario);
  $("ipd-controls").addEventListener("submit", e => e.preventDefault());
  renderEsScenario();
  $("ipd-note").textContent = `1959 → ${es.asof.slice(0, 7)} · trimestral, % de IP nominal`;
  const esChart = makeChart($("ipd-chart"), $("ipd-tip"), $("ipd-chart-readout"), () => {
    const series = [];
    if ($("ipd-show-soft").checked) series.push({ label: "Software", color: "#14532d",
      width: 2.2, data: ES.series.soft, fmt: v => fmt(v, 1) + "%" });
    if ($("ipd-show-rd").checked) series.push({ label: "I+D", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: ES.series.rd, fmt: v => fmt(v, 1) + "%" });
    if ($("ipd-show-orig").checked) series.push({ label: "Originals (residuo)", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: ES.series.orig, fmt: v => fmt(v, 1) + "%" });
    return { dates: ES.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["ipd-show-soft", "ipd-show-rd", "ipd-show-orig"].forEach(id =>
    $(id).addEventListener("change", () => esChart.draw()));
  esChart.draw();
  $("ipd-bucket-table").querySelector("tbody").innerHTML =
    ES.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.gdp_fwd4_median_pct === null ? "—" : signed(b.gdp_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${b.recession_share_pct === null ? "—" : fmt(b.recession_share_pct, 0) + "%"}</td></tr>`).join("");
  $("ipd-era-table").querySelector("tbody").innerHTML =
    ES.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.soft_iptot_median_pct, 1)}%</td><td>${fmt(e.rd_iptot_median_pct, 1)}%</td>` +
      `<td>${fmt(e.orig_iptot_median_pct, 1)}%</td><td>${fmt(e.rd_softrd_median_pct, 1)}%</td></tr>`).join("");
  $("ipd-facts").textContent =
    `Software ${fmt(es.soft_bn, 0)} miles M SAAR, I+D ${fmt(es.rd_bn, 0)}, originals ` +
    `${fmt(es.orig_bn, 0)}, IP total ${fmt(es.iptot_bn, 0)} (${fmt(es.iptot_gdp_pct, 1)}% ` +
    `del PIB); contexto PIB: software ${fmt(es.soft_gdp_pct, 1)}%, I+D ` +
    `${fmt(es.rd_gdp_pct, 1)}% (CXXV). I+D máximo ${fmt(es.rd_max_pct, 1)}% de ` +
    `software+I+D en ${es.rd_max_date.slice(0, 7)} (software casi cero). I.a. originals ` +
    `${signed(es.orig_yoy_pct, 1)}%, IP ${signed(es.iptot_yoy_pct, 1)}%; forward PIB ` +
    `${fmt(es.corr_forward_gdp, 2)}. Código: macro/ip_software_rd.py.`;

  const rb = RB.current;
  $("cap-intro").innerHTML =
    `Mercados de capitales, desde ${rb.start.slice(0, 4)}: IAI rindió ` +
    `<strong>${fmt(rb.iai.multiple, 2)}×, CAGR ${fmt(rb.iai.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(rb.iai.vol_pct, 0)}% y DD mensual ${fmt(rb.iai.max_dd_monthly_pct, 0)}%; ` +
    `KCE ${fmt(rb.kce.multiple, 2)}×, ${fmt(rb.kce.cagr_pct, 1)}% con vol ` +
    `${fmt(rb.kce.vol_pct, 0)}%; SPY (contraste) ${fmt(rb.spy.cagr_pct, 1)}% y XLF ` +
    `${fmt(rb.xlf.cagr_pct, 1)}%. Corr. KCE-IAI ${fmt(rb.corr_kce_iai, 2)}, betas a SPY ` +
    `${fmt(rb.beta_kce_spy, 2)}/${fmt(rb.beta_iai_spy, 2)}: beta de Wall Street con GFC. ` +
    `Comisiones declaradas KCE 0,35% e IAI 0,37% (KCE propio desde ` +
    `${rb.kce_own_start.slice(0, 7)}). Ninguno aparecía en el repo; bancos regionales ` +
    `ya en CLXV, seguros en CLXI.`;
  numbers("cap-numbers", [
    ["KCE CAGR", fmt(rb.kce.cagr_pct, 1) + "%", cls(rb.kce.cagr_pct)],
    ["IAI CAGR", fmt(rb.iai.cagr_pct, 1) + "%", cls(rb.iai.cagr_pct)],
    ["Corr. KCE-IAI", fmt(rb.corr_kce_iai, 2), ""],
    ["DD mensual IAI", fmt(rb.iai.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function capMarketsRow(w) { return nearest(RB.scenario_grid, "weight_kce_pct", w); }
  function renderRbScenario() {
    const r = capMarketsRow(Number($("cap-scenario").value));
    $("cap-scenario-out").textContent = fmt(r.weight_kce_pct, 0) + "%";
    $("cap-readout").textContent =
      `Mezcla ${fmt(r.weight_kce_pct, 0)}% KCE / ${fmt(100 - r.weight_kce_pct, 0)}% IAI ` +
      `rebalanceada cada mes desde ${rb.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(rb.corr_kce_iai, 2)} mezclar reparte el envoltorio, no el riesgo: historia ` +
      `desde 2006, con GFC.`;
    return r.cagr_pct;
  }
  $("cap-scenario").addEventListener("input", renderRbScenario);
  $("cap-controls").addEventListener("submit", e => e.preventDefault());
  renderRbScenario();
  $("cap-note").textContent = `${rb.start.slice(0, 4)} → ${rb.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const rbChart = makeChart($("cap-chart"), $("cap-tip"), $("cap-chart-readout"), () => {
    const series = [];
    if ($("cap-show-kce").checked) series.push({ label: "KCE mercados capitales", color: "#14532d",
      width: 2.2, data: RB.series.kce, fmt: v => fmt(v, 2) + "×" });
    if ($("cap-show-iai").checked) series.push({ label: "IAI brókeres/bolsas", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: RB.series.iai, fmt: v => fmt(v, 2) + "×" });
    if ($("cap-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: RB.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: RB.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["cap-show-kce", "cap-show-iai", "cap-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => rbChart.draw()));
  rbChart.draw();
  $("cap-asset-table").querySelector("tbody").innerHTML =
    RB.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("cap-era-table").querySelector("tbody").innerHTML =
    RB.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.kce_pct)}">${signed(e.kce_pct, 0)}%</td>` +
      `<td class="${cls(e.iai_pct)}">${signed(e.iai_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_kce_spy, 2)}</td><td>${fmt(e.beta_iai_spy, 2)}</td></tr>`).join("");
  $("cap-facts").textContent =
    `KCE en su propio bloque desde ${rb.kce_own_start.slice(0, 7)}: ` +
    `${fmt(rb.kce_own.multiple, 2)}×, CAGR ${fmt(rb.kce_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(rb.kce_own.max_dd_monthly_pct, 0)}% (no comparable); XLF propio desde ` +
    `${rb.xlf_own_start.slice(0, 7)}: CAGR ${fmt(rb.xlf_own.cagr_pct, 1)}% con GFC. Beta ` +
    `rodante KCE a SPY ${fmt(rb.beta_roll36, 2)} (mediana ${fmt(rb.beta_roll36_median, 2)}); ` +
    `exceso KCE/IAI a 36 meses ${signed(rb.excess36_pct, 1)}%. Yield de distribución KCE ` +
    `${fmt(rb.kce_dist_yield_pct, 1)}% e IAI ${fmt(rb.iai_dist_yield_pct, 1)}% (TTM, no ` +
    `SEC); crecimiento 2010–2025 ${fmt(rb.kce_dist_growth_pct, 1)}% contra ` +
    `${fmt(rb.iai_dist_growth_pct, 1)}%. Código: strategies/capital_markets_kce_iai.py.`;

  const dv = DV.current;
  $("sph-intro").innerHTML =
    `Alto dividendo sin GFC, desde ${dv.start.slice(0, 4)}: HDV rindió ` +
    `<strong>${fmt(dv.hdv.multiple, 1)}×, CAGR ${fmt(dv.hdv.cagr_pct, 1)}%</strong> con ` +
    `vol ${fmt(dv.hdv.vol_pct, 1)}%; SPHD (alto dividendo y baja vol) ` +
    `${fmt(dv.sphd.multiple, 1)}×, ${fmt(dv.sphd.cagr_pct, 1)}% con vol ` +
    `${fmt(dv.sphd.vol_pct, 1)}% — más vol que HDV pese al nombre; SPY (contraste) ` +
    `${fmt(dv.spy.cagr_pct, 1)}%. Betas a SPY ${fmt(dv.beta_sphd_spy, 2)}/` +
    `${fmt(dv.beta_hdv_spy, 2)}, corr. SPHD-HDV ${fmt(dv.corr_sphd_hdv, 2)}. Comisiones ` +
    `declaradas SPHD 0,30% y HDV 0,08%; yield de distribución ` +
    `${fmt(dv.sphd_dist_yield_pct, 1)}% contra ${fmt(dv.hdv_dist_yield_pct, 1)}%: el yield ` +
    `mayor no pagó más retorno. PFF ya en ola 8 y SPLV en CII: pivote declarado.`;
  numbers("sph-numbers", [
    ["SPHD CAGR", fmt(dv.sphd.cagr_pct, 1) + "%", cls(dv.sphd.cagr_pct)],
    ["HDV CAGR", fmt(dv.hdv.cagr_pct, 1) + "%", cls(dv.hdv.cagr_pct)],
    ["Corr. SPHD-HDV", fmt(dv.corr_sphd_hdv, 2), ""],
    ["Vol diferencia", fmt(dv.tracking_te_pct, 2) + "%", ""],
  ]);
  function highDivRow(w) { return nearest(DV.scenario_grid, "weight_sphd_pct", w); }
  function renderDvScenario() {
    const r = highDivRow(Number($("sph-scenario").value));
    $("sph-scenario-out").textContent = fmt(r.weight_sphd_pct, 0) + "%";
    $("sph-readout").textContent =
      `Mezcla ${fmt(r.weight_sphd_pct, 0)}% SPHD / ${fmt(100 - r.weight_sphd_pct, 0)}% HDV ` +
      `rebalanceada cada mes desde ${dv.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, CAGR ` +
      `${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown mensual ` +
      `${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(dv.corr_sphd_hdv, 2)} mezclar reparte el criterio, no el riesgo: común sin GFC.`;
    return r.cagr_pct;
  }
  $("sph-scenario").addEventListener("input", renderDvScenario);
  $("sph-controls").addEventListener("submit", e => e.preventDefault());
  renderDvScenario();
  $("sph-note").textContent = `${dv.start.slice(0, 4)} → ${dv.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const dvChart = makeChart($("sph-chart"), $("sph-tip"), $("sph-chart-readout"), () => {
    const series = [];
    if ($("sph-show-sphd").checked) series.push({ label: "SPHD alto div. baja vol", color: "#14532d",
      width: 2.2, data: DV.series.sphd, fmt: v => fmt(v, 2) + "×" });
    if ($("sph-show-hdv").checked) series.push({ label: "HDV alto dividendo core", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: DV.series.hdv, fmt: v => fmt(v, 2) + "×" });
    if ($("sph-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: DV.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: DV.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["sph-show-sphd", "sph-show-hdv", "sph-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => dvChart.draw()));
  dvChart.draw();
  $("sph-asset-table").querySelector("tbody").innerHTML =
    DV.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td><td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("sph-era-table").querySelector("tbody").innerHTML =
    DV.eras.map(e =>
      `<tr><td>${e.era}</td><td class="${cls(e.sphd_pct)}">${signed(e.sphd_pct, 0)}%</td>` +
      `<td class="${cls(e.hdv_pct)}">${signed(e.hdv_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_sphd_spy, 2)}</td><td>${fmt(e.beta_hdv_spy, 2)}</td></tr>`).join("");
  $("sph-facts").textContent =
    `HDV en su propio bloque desde ${dv.hdv_own_start.slice(0, 7)}: ` +
    `${fmt(dv.hdv_own.multiple, 1)}×, CAGR ${fmt(dv.hdv_own.cagr_pct, 1)}%, DD mensual ` +
    `${fmt(dv.hdv_own.max_dd_monthly_pct, 0)}% sin GFC (no comparable); SPY propio desde ` +
    `${dv.spyown_own_start.slice(0, 7)}: CAGR ${fmt(dv.spyown_own.cagr_pct, 1)}%. Diferencia ` +
    `mensual SPHD−HDV mediana ${signed(dv.tracking_diff_median_pp, 2)} pp, volatilidad de la ` +
    `diferencia anualizada ${fmt(dv.tracking_te_pct, 2)}% y SPHD ganó el ` +
    `${fmt(dv.sphd_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(dv.excess36_pct, 1)}%. Crecimiento de distribución 2013–2025 SPHD ` +
    `${fmt(dv.sphd_dist_growth_pct, 1)}% contra HDV ${fmt(dv.hdv_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/high_dividend_sphd_hdv.py.`;

  window.FA_WAVE38 = { pceFoodRow, ipDetailRow, capMarketsRow, highDivRow };
})();
