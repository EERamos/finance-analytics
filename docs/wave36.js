"use strict";
/* Finance Analytics ola 36 — detalle de bienes PCE vehículos/
   alimentos (CLIX, composición en CLI, servicios en CLV,
   mensual de vehículos inexistente), equipo contra propiedad
   intelectual dentro de PNFI (CLX, cuotas del PIB en CXXV),
   seguros KIE contra IAK (CLXI, ninguno en el repo, fintech
   en CLVII) y large cap IVV contra VOO (CLXII, mercado total
   en CXLVI). Datos reales FRED/yfinance; escenarios =
   consulta de tabla o mezcla histórica etiquetada.
   Validado en tests/validate_wave36.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const PG = window.PCEGOODS_DATA, EI = window.EQUIPIP_DATA,
        IN = window.INSURANCE_DATA, LG = window.LARGECAP_DATA;
  if (!PG || !EI || !IN || !LG) {
    $("pgd-intro").textContent = "No se pudieron cargar los datos de la ola 36. " +
      "Ejecuta macro/pce_goods_detail.py, " +
      "macro/equipment_ip_investment.py, " +
      "strategies/insurance_kie_iak.py y " +
      "strategies/largecap_ivv_voo.py.";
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

  /* tira de edición CLIX–CLXII */
  $("strip-pcegoods").textContent =
    `vehículos+alimentos ${fmt(PG.current.mf_pce_pct, 1)}% del PCE · alimentos en mínimo`;
  $("strip-equipip").textContent =
    `IP ${fmt(EI.current.ip_equipip_pct, 1)}% de equipo+IP · equipo ${fmt(EI.current.equip_pnfi_pct, 0)}% PNFI`;
  $("strip-insurance").textContent =
    `KIE ${fmt(IN.current.kie.cagr_pct, 1)}% vs IAK ${fmt(IN.current.iak.cagr_pct, 1)}% CAGR`;
  $("strip-largecap").textContent =
    `IVV ${fmt(LG.current.ivv.cagr_pct, 1)}% vs VOO ${fmt(LG.current.voo.cagr_pct, 1)}% CAGR`;

  /* ============ CLIX. Detalle de bienes PCE ============ */
  const pg = PG.current;
  $("pgd-intro").innerHTML =
    `Dentro de bienes, al ${pg.asof.slice(0, 7)}: alimentos fuera del hogar ` +
    `<strong>${fmt(pg.food_pce_pct, 1)}% del PCE, mínimo histórico (percentil ` +
    `${fmt(pg.food_percentile, 0)} desde 1959)</strong> y vehículos y piezas ` +
    `${fmt(pg.motor_pce_pct, 1)}% (percentil ${fmt(pg.motor_percentile, 0)}); ` +
    `juntos ${fmt(pg.mf_pce_pct, 1)}% del PCE y ${fmt(pg.mf_goods_pct, 1)}% de ` +
    `bienes, contra ${fmt(PG.eras[0].mf_median_pct, 1)}% del PCE en 1959–1969. ` +
    `Cuotas nominales trimestrales, precio incluido: composición ya en CLI y ` +
    `servicios en CLV; el mensual de vehículos no existe en FRED. I.a. ` +
    `vehículos ${signed(pg.motor_yoy_pct, 1)}%, alimentos ` +
    `${signed(pg.food_yoy_pct, 1)}%. Forward SPY ${fmt(pg.corr_forward_spy, 2)}: ` +
    `estructura, no señal.`;
  numbers("pgd-numbers", [
    ["Vehículos", fmt(pg.motor_pce_pct, 1) + "% PCE", ""],
    ["Alimentos", fmt(pg.food_pce_pct, 1) + "% PCE", ""],
    ["Juntos", fmt(pg.mf_goods_pct, 1) + "% bienes", ""],
    ["Vehículos/duraderos", fmt(pg.motor_dur_pct, 0) + "%", ""],
  ]);
  function pceGoodsRow(v) { return nearest(PG.scenario_grid, "motor_share_pct", v); }
  function renderPgScenario() {
    const r = pceGoodsRow(Number($("pgd-scenario").value));
    $("pgd-scenario-out").textContent = fmt(r.motor_share_pct, 1) + "%";
    const warn = r.quarters < 10
      ? " Ojo: ese régimen tiene un solo trimestre, no es comparable." : "";
    $("pgd-readout").textContent =
      `Vehículos al ${fmt(r.motor_share_pct, 1)}% del PCE = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano a 4 ` +
      `trimestres y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993).${warn} La cuota cae con la renta y el precio ` +
      `relativo: consulta histórica.`;
    return r.recession_share_pct;
  }
  $("pgd-scenario").addEventListener("input", renderPgScenario);
  $("pgd-controls").addEventListener("submit", e => e.preventDefault());
  renderPgScenario();
  $("pgd-note").textContent = `1959 → ${pg.asof.slice(0, 7)} · trimestral, % del PCE nominal`;
  const pgChart = makeChart($("pgd-chart"), $("pgd-tip"), $("pgd-chart-readout"), () => {
    const series = [];
    if ($("pgd-show-mf").checked) series.push({ label: "Vehículos+alimentos", color: "#14532d",
      width: 2.2, data: PG.series.mf, fmt: v => fmt(v, 1) + "%" });
    if ($("pgd-show-food").checked) series.push({ label: "Alimentos", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: PG.series.food, fmt: v => fmt(v, 1) + "%" });
    if ($("pgd-show-motor").checked) series.push({ label: "Vehículos", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: PG.series.motor, fmt: v => fmt(v, 1) + "%" });
    return { dates: PG.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["pgd-show-mf", "pgd-show-food", "pgd-show-motor"].forEach(id =>
    $(id).addEventListener("change", () => pgChart.draw()));
  pgChart.draw();
  $("pgd-bucket-table").querySelector("tbody").innerHTML =
    PG.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("pgd-era-table").querySelector("tbody").innerHTML =
    PG.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.motor_median_pct, 1)}%</td>` +
      `<td>${fmt(e.food_median_pct, 1)}%</td>` +
      `<td>${fmt(e.mf_median_pct, 1)}%</td>` +
      `<td>${fmt(e.mf_goods_median_pct, 1)}%</td>` +
      `<td>${fmt(e.motor_dur_median_pct, 1)}%</td>` +
      `<td>${fmt(e.food_nondur_median_pct, 1)}%</td></tr>`).join("");
  $("pgd-facts").textContent =
    `Vehículos ${fmt(pg.motor_bn, 0)} miles M SAAR, alimentos ` +
    `${fmt(pg.food_bn, 0)}; resto de bienes (residuo calculado) ` +
    `${fmt(pg.other_goods_share_pct, 1)}% de bienes. Alimentos ` +
    `${fmt(pg.food_nondur_pct, 1)}% de no duraderos; i.a. PCE ` +
    `${signed(pg.pce_yoy_pct, 1)}%. Alimentos máximo ` +
    `${fmt(pg.food_max_pct, 1)}% en ${pg.food_max_date.slice(0, 7)} y mínimo ` +
    `al corte; vehículos máximo ${fmt(pg.motor_max_pct, 1)}% en ` +
    `${pg.motor_max_date.slice(0, 7)}. Denominadores mensuales promediados ` +
    `al trimestre; corr. vehículos-alimentos ${fmt(pg.corr_motor_food, 2)}. ` +
    `Bucket <3% con 1 trimestre, no comparable. ` +
    `Código: macro/pce_goods_detail.py.`;

  /* ============ CLX. Equipo contra IP ============ */
  const ei = EI.current;
  $("eip-intro").innerHTML =
    `Inversión no residencial por dentro, al ${ei.asof.slice(0, 7)}: equipo ` +
    `<strong>${fmt(ei.equip_pnfi_pct, 1)}% de PNFI</strong>, propiedad ` +
    `intelectual ${fmt(ei.ip_pnfi_pct, 1)}% y estructuras ` +
    `${fmt(ei.struct_pnfi_pct, 1)}%; la IP es ${fmt(ei.ip_equipip_pct, 1)}% de ` +
    `equipo+IP (percentil ${fmt(ei.ip_percentile, 0)} desde 1947, ratio ` +
    `${fmt(ei.ratio_ip_equip, 2)}×), tras superar al equipo en ` +
    `${ei.first_ip_above_equip.slice(0, 7)}. Cuotas del PIB ya en CXXV: aquí ` +
    `composición interna. I.a. equipo ${signed(ei.equip_yoy_pct, 1)}%, IP ` +
    `${signed(ei.ip_yoy_pct, 1)}%. Forward SPY ${fmt(ei.corr_forward_spy, 2)}: ` +
    `tendencia, no temporizador.`;
  numbers("eip-numbers", [
    ["Equipo", fmt(ei.equip_pnfi_pct, 1) + "% PNFI", ""],
    ["Prop. intelectual", fmt(ei.ip_pnfi_pct, 1) + "% PNFI", ""],
    ["Estructuras", fmt(ei.struct_pnfi_pct, 1) + "% PNFI", ""],
    ["IP/equipo+IP", fmt(ei.ip_equipip_pct, 1) + "%", ""],
  ]);
  function equipIpRow(v) { return nearest(EI.scenario_grid, "ip_share_pct", v); }
  function renderEiScenario() {
    const r = equipIpRow(Number($("eip-scenario").value));
    $("eip-scenario-out").textContent = fmt(r.ip_share_pct, 0) + "%";
    const spyTxt = r.spy_fwd4_median_pct === null
      ? "sin SPY en ese régimen (antes de 1993)"
      : `SPY ${signed(r.spy_fwd4_median_pct, 1)}% mediano`;
    $("eip-readout").textContent =
      `IP al ${fmt(r.ip_share_pct, 0)}% de equipo+IP = régimen ` +
      `«${r.bucket}» (${fmt(r.quarters, 0)} trimestres, rezago 1 trimestre por ` +
      `publicación): el PIB real rindió mediana ${signed(r.gdp_fwd4_median_pct, 1)}% ` +
      `a 4 trimestres, ${spyTxt} y hubo recesión en 4 trimestres el ` +
      `${fmt(r.recession_share_pct, 0)}% de las veces (solapado; SPY solo ` +
      `submuestra desde 1993). La cuota sube por décadas: consulta histórica.`;
    return r.gdp_fwd4_median_pct;
  }
  $("eip-scenario").addEventListener("input", renderEiScenario);
  $("eip-controls").addEventListener("submit", e => e.preventDefault());
  renderEiScenario();
  $("eip-note").textContent = `1947 → ${ei.asof.slice(0, 7)} · trimestral, % de PNFI nominal`;
  const eiChart = makeChart($("eip-chart"), $("eip-tip"), $("eip-chart-readout"), () => {
    const series = [];
    if ($("eip-show-equip").checked) series.push({ label: "Equipo", color: "#14532d",
      width: 2.2, data: EI.series.equip, fmt: v => fmt(v, 1) + "%" });
    if ($("eip-show-ip").checked) series.push({ label: "Prop. intelectual", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: EI.series.ip, fmt: v => fmt(v, 1) + "%" });
    if ($("eip-show-struct").checked) series.push({ label: "Estructuras", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: EI.series.struct, fmt: v => fmt(v, 1) + "%" });
    return { dates: EI.series.dates, series, yFmt: v => fmt(v, 0) + "%" };
  });
  ["eip-show-equip", "eip-show-ip", "eip-show-struct"].forEach(id =>
    $(id).addEventListener("change", () => eiChart.draw()));
  eiChart.draw();
  $("eip-bucket-table").querySelector("tbody").innerHTML =
    EI.buckets.map(b =>
      `<tr><td>${b.bucket}</td><td>${fmt(b.quarters, 0)}</td>` +
      `<td class="${cls(b.gdp_fwd4_median_pct)}">${signed(b.gdp_fwd4_median_pct, 1)}%</td>` +
      `<td>${b.spy_fwd4_median_pct === null ? "—" : signed(b.spy_fwd4_median_pct, 1) + "%"}</td>` +
      `<td>${fmt(b.recession_share_pct, 0)}%</td></tr>`).join("");
  $("eip-era-table").querySelector("tbody").innerHTML =
    EI.eras.map(e =>
      `<tr><td>${e.era}</td><td>${fmt(e.quarters, 0)}</td>` +
      `<td>${fmt(e.equip_pnfi_median_pct, 1)}%</td>` +
      `<td>${fmt(e.ip_pnfi_median_pct, 1)}%</td>` +
      `<td>${fmt(e.struct_pnfi_median_pct, 1)}%</td>` +
      `<td>${fmt(e.ip_equipip_median_pct, 1)}%</td></tr>`).join("");
  $("eip-facts").textContent =
    `Equipo ${fmt(ei.equip_bn, 0)} miles M SAAR, IP ${fmt(ei.ip_bn, 0)}, ` +
    `estructuras ${fmt(ei.struct_bn, 0)}, PNFI ${fmt(ei.pnfi_bn, 0)}; ` +
    `contexto PIB: equipo ${fmt(ei.equip_gdp_pct, 1)}%, IP ` +
    `${fmt(ei.ip_gdp_pct, 1)}% (CXXV). IP máximo ${fmt(ei.ip_max_pct, 1)}% de ` +
    `equipo+IP en ${ei.ip_max_date.slice(0, 7)}, mínimo ` +
    `${fmt(ei.ip_min_pct, 1)}% en ${ei.ip_min_date.slice(0, 7)}; cruce ` +
    `sostenido ${ei.first_sustained_cross.slice(0, 7)}. I.a. estructuras ` +
    `${signed(ei.struct_yoy_pct, 1)}%, PNFI ${signed(ei.pnfi_yoy_pct, 1)}%; ` +
    `forward PIB ${fmt(ei.corr_forward_gdp, 2)}. ` +
    `Código: macro/equipment_ip_investment.py.`;

  /* ============ CLXI. Seguros KIE vs IAK ============ */
  const ins = IN.current;
  $("ins-intro").innerHTML =
    `Aseguradoras cotizadas, desde ${ins.start.slice(0, 4)}: KIE rindió ` +
    `<strong>${fmt(ins.kie.multiple, 2)}×, CAGR ${fmt(ins.kie.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(ins.kie.vol_pct, 0)}% y DD mensual ${fmt(ins.kie.max_dd_monthly_pct, 0)}%; ` +
    `IAK ${fmt(ins.iak.multiple, 2)}×, ${fmt(ins.iak.cagr_pct, 1)}% con vol ` +
    `${fmt(ins.iak.vol_pct, 0)}%; SPY (contraste) ${fmt(ins.spy.cagr_pct, 1)}% y XLF ` +
    `(financiero amplio) ${fmt(ins.xlf.cagr_pct, 1)}%. Corr. KIE-IAK ` +
    `${fmt(ins.corr_kie_iak, 2)}, betas a SPY ${fmt(ins.beta_kie_spy, 2)}/` +
    `${fmt(ins.beta_iak_spy, 2)}: beta financiera con GFC incluida. ` +
    `Comisiones declaradas KIE 0,35% e IAK 0,37% (KIE propio desde ` +
    `${ins.kie_own_start.slice(0, 7)}). Ninguno aparecía en el repo; ` +
    `fintech ya en CLVII.`;
  numbers("ins-numbers", [
    ["KIE CAGR", fmt(ins.kie.cagr_pct, 1) + "%", cls(ins.kie.cagr_pct)],
    ["IAK CAGR", fmt(ins.iak.cagr_pct, 1) + "%", cls(ins.iak.cagr_pct)],
    ["Corr. KIE-IAK", fmt(ins.corr_kie_iak, 2), ""],
    ["DD mensual KIE", fmt(ins.kie.max_dd_monthly_pct, 0) + "%", "neg"],
  ]);
  function insuranceRow(w) { return nearest(IN.scenario_grid, "weight_kie_pct", w); }
  function renderInsScenario() {
    const r = insuranceRow(Number($("ins-scenario").value));
    $("ins-scenario-out").textContent = fmt(r.weight_kie_pct, 0) + "%";
    $("ins-readout").textContent =
      `Mezcla ${fmt(r.weight_kie_pct, 0)}% KIE / ${fmt(100 - r.weight_kie_pct, 0)}% ` +
      `IAK rebalanceada cada mes desde ${ins.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(ins.corr_kie_iak, 2)} mezclar reparte el envoltorio, no el riesgo: ` +
      `historia desde 2006, con GFC.`;
    return r.cagr_pct;
  }
  $("ins-scenario").addEventListener("input", renderInsScenario);
  $("ins-controls").addEventListener("submit", e => e.preventDefault());
  renderInsScenario();
  $("ins-note").textContent = `${ins.start.slice(0, 4)} → ${ins.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const insChart = makeChart($("ins-chart"), $("ins-tip"), $("ins-chart-readout"), () => {
    const series = [];
    if ($("ins-show-kie").checked) series.push({ label: "KIE seguros S&P", color: "#14532d",
      width: 2.2, data: IN.series.kie, fmt: v => fmt(v, 2) + "×" });
    if ($("ins-show-iak").checked) series.push({ label: "IAK seguros iShares", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: IN.series.iak, fmt: v => fmt(v, 2) + "×" });
    if ($("ins-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: IN.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: IN.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["ins-show-kie", "ins-show-iak", "ins-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => insChart.draw()));
  insChart.draw();
  $("ins-asset-table").querySelector("tbody").innerHTML =
    IN.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("ins-era-table").querySelector("tbody").innerHTML =
    IN.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.kie_pct)}">${signed(e.kie_pct, 0)}%</td>` +
      `<td class="${cls(e.iak_pct)}">${signed(e.iak_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_kie_spy, 2)}</td><td>${fmt(e.beta_iak_spy, 2)}</td></tr>`).join("");
  $("ins-facts").textContent =
    `KIE en su propio bloque desde ${ins.kie_own_start.slice(0, 7)}: ` +
    `${fmt(ins.kie_own.multiple, 2)}×, CAGR ${fmt(ins.kie_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(ins.kie_own.max_dd_monthly_pct, 0)}% (no comparable); XLF propio ` +
    `desde ${ins.xlf_own_start.slice(0, 7)}: CAGR ${fmt(ins.xlf_own.cagr_pct, 1)}% con ` +
    `GFC. Beta rodante KIE a SPY ${fmt(ins.beta_roll36, 2)} (mediana ` +
    `${fmt(ins.beta_roll36_median, 2)}); exceso KIE/IAK a 36 meses ` +
    `${signed(ins.excess36_pct, 1)}%. Yield de distribución KIE ` +
    `${fmt(ins.kie_dist_yield_pct, 1)}% e IAK ${fmt(ins.iak_dist_yield_pct, 1)}% ` +
    `(TTM, no SEC); crecimiento 2010–2025 ${fmt(ins.kie_dist_growth_pct, 1)}% ` +
    `contra ${fmt(ins.iak_dist_growth_pct, 1)}%. ` +
    `Código: strategies/insurance_kie_iak.py.`;

  /* ============ CLXII. Large cap IVV vs VOO ============ */
  const lg = LG.current;
  $("lgc-intro").innerHTML =
    `Large cap puro, desde ${lg.start.slice(0, 4)}: IVV (iShares S&amp;P 500) ` +
    `rindió <strong>${fmt(lg.ivv.multiple, 1)}×, CAGR ${fmt(lg.ivv.cagr_pct, 1)}%</strong> ` +
    `con vol ${fmt(lg.ivv.vol_pct, 1)}%; VOO (Vanguard S&amp;P 500) ${fmt(lg.voo.multiple, 1)}×, ` +
    `${fmt(lg.voo.cagr_pct, 1)}%; SPY (contraste) ${fmt(lg.spy.cagr_pct, 1)}%. ` +
    `Betas a SPY ${fmt(lg.beta_ivv_spy, 2)}/${fmt(lg.beta_voo_spy, 2)}, corr. IVV-VOO ` +
    `${fmt(lg.corr_ivv_voo, 2)}: mismo índice, envoltorio distinto, mismo retorno. ` +
    `Comisiones declaradas IVV 0,03% y VOO 0,03%; yield de distribución ` +
    `${fmt(lg.ivv_dist_yield_pct, 1)}% contra ${fmt(lg.voo_dist_yield_pct, 1)}%. ` +
    `Mercado total ya en CXLVI; ninguno era titular en el repo.`;
  numbers("lgc-numbers", [
    ["IVV CAGR", fmt(lg.ivv.cagr_pct, 1) + "%", cls(lg.ivv.cagr_pct)],
    ["VOO CAGR", fmt(lg.voo.cagr_pct, 1) + "%", cls(lg.voo.cagr_pct)],
    ["Corr. IVV-VOO", fmt(lg.corr_ivv_voo, 2), ""],
    ["Vol diferencia", fmt(lg.tracking_te_pct, 2) + "%", ""],
  ]);
  function largecapRow(w) { return nearest(LG.scenario_grid, "weight_ivv_pct", w); }
  function renderLgScenario() {
    const r = largecapRow(Number($("lgc-scenario").value));
    $("lgc-scenario-out").textContent = fmt(r.weight_ivv_pct, 0) + "%";
    $("lgc-readout").textContent =
      `Mezcla ${fmt(r.weight_ivv_pct, 0)}% IVV / ${fmt(100 - r.weight_ivv_pct, 0)}% ` +
      `VOO rebalanceada cada mes desde ${lg.start.slice(0, 4)}: ${fmt(r.multiple, 2)}×, ` +
      `CAGR ${fmt(r.cagr_pct, 1)}%, volatilidad ${fmt(r.vol_pct, 1)}% y drawdown ` +
      `mensual ${fmt(r.max_dd_monthly_pct, 0)}%, sin costes ni impuestos. Con corr. ` +
      `${fmt(lg.corr_ivv_voo, 2)} mezclar cambia el envoltorio, no el índice: ` +
      `común sin GFC, propio con GFC.`;
    return r.cagr_pct;
  }
  $("lgc-scenario").addEventListener("input", renderLgScenario);
  $("lgc-controls").addEventListener("submit", e => e.preventDefault());
  renderLgScenario();
  $("lgc-note").textContent = `${lg.start.slice(0, 4)} → ${lg.asof.slice(0, 7)} · mensual, índice 1, escala log`;
  const lgChart = makeChart($("lgc-chart"), $("lgc-tip"), $("lgc-chart-readout"), () => {
    const series = [];
    if ($("lgc-show-ivv").checked) series.push({ label: "IVV S&P 500", color: "#14532d",
      width: 2.2, data: LG.series.ivv, fmt: v => fmt(v, 2) + "×" });
    if ($("lgc-show-voo").checked) series.push({ label: "VOO S&P 500", color: "#8c2f1b",
      width: 2.0, dash: [5, 4], data: LG.series.voo, fmt: v => fmt(v, 2) + "×" });
    if ($("lgc-show-spy").checked) series.push({ label: "SPY contraste", color: "#b07d2b",
      width: 1.6, dash: [2, 3], data: LG.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: LG.series.dates, series, log: true, yFmt: v => fmt(v, 1) + "×" };
  });
  ["lgc-show-ivv", "lgc-show-voo", "lgc-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => lgChart.draw()));
  lgChart.draw();
  $("lgc-asset-table").querySelector("tbody").innerHTML =
    LG.assets.map(a =>
      `<tr><td>${a.ticker}</td><td>${fmt(a.multiple, 2)}×</td>` +
      `<td class="${cls(a.cagr_pct)}">${signed(a.cagr_pct, 1)}%</td>` +
      `<td>${fmt(a.vol_pct, 0)}%</td><td>${fmt(a.max_dd_monthly_pct, 0)}%</td>` +
      `<td>${fmt(a.beta_spy, 2)}</td>` +
      `<td>${fmt(a.up_capture, 2)}/${fmt(a.down_capture, 2)}</td>` +
      `<td>${fmt(a.dist_yield_pct, 1)}%</td>` +
      `<td>${a.dist_growth_pct === null ? "—" : fmt(a.dist_growth_pct, 1) + "%"}</td></tr>`).join("");
  $("lgc-era-table").querySelector("tbody").innerHTML =
    LG.eras.map(e =>
      `<tr><td>${e.era}</td>` +
      `<td class="${cls(e.ivv_pct)}">${signed(e.ivv_pct, 0)}%</td>` +
      `<td class="${cls(e.voo_pct)}">${signed(e.voo_pct, 0)}%</td>` +
      `<td class="${cls(e.spy_pct)}">${signed(e.spy_pct, 0)}%</td>` +
      `<td>${fmt(e.beta_ivv_spy, 2)}</td><td>${fmt(e.beta_voo_spy, 2)}</td></tr>`).join("");
  $("lgc-facts").textContent =
    `IVV en su propio bloque desde ${lg.ivv_own_start.slice(0, 7)}: ` +
    `${fmt(lg.ivv_own.multiple, 1)}×, CAGR ${fmt(lg.ivv_own.cagr_pct, 1)}%, DD ` +
    `mensual ${fmt(lg.ivv_own.max_dd_monthly_pct, 0)}% con GFC (no comparable); SPY propio ` +
    `desde ${lg.spyown_own_start.slice(0, 7)}: CAGR ${fmt(lg.spyown_own.cagr_pct, 1)}%. ` +
    `Diferencia mensual IVV−VOO mediana ${signed(lg.tracking_diff_median_pp, 2)} pp, ` +
    `volatilidad de la diferencia anualizada ${fmt(lg.tracking_te_pct, 2)}% e IVV ` +
    `ganó el ${fmt(lg.ivv_win_months_pct, 0)}% de meses; exceso a 36 meses ` +
    `${signed(lg.excess36_pct, 1)}%. Crecimiento de distribución 2012–2025 IVV ` +
    `${fmt(lg.ivv_dist_growth_pct, 1)}% contra VOO ${fmt(lg.voo_dist_growth_pct, 1)}% ` +
    `(yield TTM, no SEC). Código: strategies/largecap_ivv_voo.py.`;

  window.FA_WAVE36 = { pceGoodsRow, equipIpRow, insuranceRow, largecapRow };
})();
