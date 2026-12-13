"use strict";
/* Finance Analytics ola 10 — regímenes de inflación (XXXVI), dólar
   DXY (XXXVII), prima de volatilidad a fondo (XXXVIII) y convexidad/
   inmunización modelo (XXXIX). Datos reales FRED + yfinance; el modelo
   de bonos se etiqueta como tal. Validado en tests/validate_wave10.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const INFL = window.INFLATION_DATA, DXY = window.DOLLAR_DATA,
        VRP = window.VRP_DATA, CONV = window.CONVEXITY_DATA;
  if (!INFL || !DXY || !VRP || !CONV) {
    $("infl-intro").textContent = "No se pudieron cargar los datos de la ola 10. " +
      "Ejecuta macro/inflation_regimes.py, macro/dollar_regimes.py, " +
      "risk/vol_premium_deep.py y macro/bond_convexity_immunization.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
  const cls = x => x < 0 ? "neg" : "pos";

  /* tira de edición XXXVI–XXXIX */
  const h21 = VRP.horizons.find(h => h.horizon_sessions === 21);
  const bond30 = CONV.bonds.find(b => b.years === 30);
  $("strip-inflacion").textContent =
    `IPC ${fmt(INFL.current.inflation_yoy_pct, 1)}% i.a. · régimen ${INFL.current.regime.split(" ")[0].toLowerCase()}`;
  $("strip-dolar").textContent =
    `DXY ${fmt(DXY.current.dxy, 1)} · percentil ${fmt(DXY.current.percentile_since_1971, 0)} desde 1971`;
  $("strip-vrp").textContent =
    `VIX ${fmt(VRP.current.vix, 1)} · prima mediana ${signed(h21.premium_vol.median, 1)} pp`;
  $("strip-convexidad").textContent =
    `10a ${fmt(CONV.curve.nominal[2].yield_pct, 2)}% · duración 30a ${fmt(bond30.modified_duration, 1)} (modelo)`;

  /* ================= XXXVI. Inflación ================= */
  const reg = Object.fromEntries(INFL.regimes.map(r => [r.regime, r]));
  const low = reg["Baja <2%"], high = reg["Muy alta >6%"], mid = reg["Moderada 2–4%"];
  $("infl-intro").innerHTML =
    `La inflación manda sobre qué activo «defensivo» defiende. Al ` +
    `${INFL.current.asof_month.slice(0, 7)} el IPC interanual es ` +
    `<strong>${fmt(INFL.current.inflation_yoy_pct, 2)}%</strong> (régimen ` +
    `${INFL.current.regime.toLowerCase()}; máximo histórico FRED ` +
    `${fmt(INFL.current.max_yoy_pct, 1)}% en ${INFL.current.max_yoy_date.slice(0, 7)}). ` +
    `En el bloque común ${INFL.meta.common_start} → ${INFL.meta.cutoff} ` +
    `(${fmt(INFL.meta.months, 0)} meses, régimen con IPC rezagado un mes), con inflación ` +
    `baja SPY rindió en real ${signed(low.SPY.real_ann_mean_pct, 1)}% anualizado (media ` +
    `mensual ×12) y TLT ${signed(low.TLT.real_ann_mean_pct, 1)}%; con inflación muy alta ` +
    `(&gt;6%, solo ${fmt(high.months, 0)} meses de 2021–2023: los ETF no existían en los ` +
    `setenta, declarado) SPY ${signed(high.SPY.real_ann_mean_pct, 1)}%, TLT ` +
    `${signed(high.TLT.real_ann_mean_pct, 1)}%, TIP ${signed(high.TIP.real_ann_mean_pct, 1)}% ` +
    `y solo DBC aguantó en real (${signed(high.DBC.real_ann_mean_pct, 1)}%). ` +
    `Ni los TIPS protegen del precio cuando el tipo real sube.`;
  $("infl-numbers").innerHTML = [
    ["IPC interanual", fmt(INFL.current.inflation_yoy_pct, 2) + "%", ""],
    ["Régimen actual", INFL.current.regime.split(" ")[0], ""],
    ["Meses >6% desde 1948", fmt(INFL.current.pct_months_above_6_since_1948, 1) + "%", ""],
    ["SPY real, régimen >6%", signed(high.SPY.real_ann_mean_pct, 1) + "%", "neg"],
  ].map(([k, v, c]) => `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function inflRealFisher(inflationPct) {
    return ((1 + INFL.scenario_nominal_pct / 100) /
            (1 + inflationPct / 100) - 1) * 100;
  }
  function renderInflScenario() {
    const infl = Number($("infl-scenario").value);
    const real = inflRealFisher(infl);
    $("infl-scenario-out").textContent = fmt(infl, 0) + "% anual";
    $("infl-readout").textContent =
      `Con nominal del ${fmt(INFL.scenario_nominal_pct, 1)}% (media de BIL en régimen ` +
      `moderado) e inflación del ${fmt(infl, 0)}%, el real Fisher sería ` +
      `${signed(real, 2)}% anual, antes de impuestos. Aritmética etiquetada: ` +
      `el nominal futuro no es la media pasada.`;
    return real;
  }
  $("infl-scenario").addEventListener("input", renderInflScenario);
  $("infl-controls").addEventListener("submit", e => e.preventDefault());
  renderInflScenario();
  $("infl-note").textContent = `${INFL.meta.common_start} → ${INFL.meta.cutoff} · IPC FRED mensual`;
  const inflChart = makeChart($("infl-chart"), $("infl-tip"), $("infl-chart-readout"), () => {
    const series = [];
    const n = INFL.series.dates.length;
    if ($("infl-show-infl").checked) series.push({ label: "IPC i.a.", color: "#8c2f1b",
      width: 2.2, data: INFL.series.inflation, fmt: v => fmt(v, 2) + "%" });
    if ($("infl-show-spy").checked) series.push({ label: "2%", color: "#14532d",
      width: 1.4, dash: [5, 4], data: Array(n).fill(2), fmt: v => fmt(v, 0) + "%" });
    if ($("infl-show-dbc").checked) series.push({ label: "6%", color: "#b07d2b",
      width: 1.4, dash: [2, 3], data: Array(n).fill(6), fmt: v => fmt(v, 0) + "%" });
    return { dates: INFL.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["infl-show-infl", "infl-show-spy", "infl-show-dbc"].forEach(id =>
    $(id).addEventListener("change", () => inflChart.draw()));
  inflChart.draw();
  $("infl-caption").textContent =
    `Retorno real anualizado (media mensual deflactada ×12, no CAGR) por régimen de ` +
    `inflación rezagada, bloque común desde ${INFL.meta.common_start}. El régimen >6% ` +
    `son ${fmt(high.months, 0)} meses: muestra corta, no ley física.`;
  $("infl-table").querySelector("tbody").innerHTML = INFL.regimes.map(r =>
    `<tr${r.regime === INFL.current.regime ? ' class="hl"' : ""}><td>${r.regime}</td>` +
    `<td>${fmt(r.months, 0)}</td>` +
    ["SPY", "IEF", "TLT", "GLD", "DBC", "BIL", "TIP"].map(t =>
      `<td class="${cls(r[t].real_ann_mean_pct)}">${signed(r[t].real_ann_mean_pct, 1)}%</td>`
    ).join("") + `</tr>`).join("");
  $("infl-fwd-table").querySelector("tbody").innerHTML =
    INFL.forward_12m_median.map(r =>
      `<tr><td>${r.regime}</td><td>${fmt(r.months, 0)}</td>` +
      ["SPY", "IEF", "TLT", "GLD", "DBC", "TIP"].map(t =>
        `<td class="${cls(r[t])}">${signed(r[t], 1)}%</td>`).join("") + `</tr>`).join("");
  const fwdHigh = INFL.forward_12m_median[3];
  $("infl-facts").textContent =
    `Matiz forward: tras meses de inflación >6%, SPY rindió después una mediana de ` +
    `${signed(fwdHigh.SPY, 1)}% a 12 meses (el castigo ya había ocurrido) mientras TLT ` +
    `siguió cayendo (${signed(fwdHigh.TLT, 1)}%). Correlación mensual SPY-inflación ` +
    `${fmt(INFL.corr_vs_inflation.SPY.vs_infl_yoy, 2)}; BIL es el único con correlación ` +
    `positiva clara (${signed(INFL.corr_vs_inflation.BIL.vs_infl_yoy, 2)}: las letras ` +
    `reprecian). En régimen moderado, GLD rindió en real ` +
    `${signed(mid.GLD.real_ann_mean_pct, 1)}% anualizado: oro no es cobertura de IPC, ` +
    `es cobertura de tipos reales a la baja. Código: macro/inflation_regimes.py.`;

  /* ================= XXXVII. Dólar ================= */
  const dreg = Object.fromEntries(DXY.regimes.map(r => [r.regime, r]));
  const weak = DXY.regimes[0], strong = DXY.regimes[2];
  $("dxy-intro").innerHTML =
    `El dólar es el viento: a favor de EE. UU., en contra de casi todo lo demás. ` +
    `Al ${DXY.current.asof} el DXY cotiza a <strong>${fmt(DXY.current.dxy, 2)}</strong> ` +
    `(percentil ${fmt(DXY.current.percentile_since_1971, 0)} desde 1971, ` +
    `${fmt(DXY.current.dd_from_max_pct, 1)}% bajo su máximo de ` +
    `${fmt(DXY.current.max, 1)} en ${DXY.current.max_date.slice(0, 7)}; variación ` +
    `interanual al cierre mensual ${signed(DXY.current.yoy_pct, 1)}%). El dólar amplio ` +
    `de la Fed está en percentil ${fmt(DXY.current.broad_percentile, 0)}: el DXY ` +
    `(57.6% euro) y el dólar amplio no cuentan lo mismo. En meses de dólar fuerte ` +
    `(DXY i.a. &gt;+5% rezagado, bloque desde ${DXY.meta.common_start}) DBC rindió ` +
    `${signed(strong.DBC.ann_mean_pct, 1)}% anualizado y EEM solo ` +
    `${signed(strong.EEM.ann_mean_pct, 1)}%; con dólar débil, DBC ` +
    `${signed(weak.DBC.ann_mean_pct, 1)}% y GLD ${signed(weak.GLD.ann_mean_pct, 1)}%.`;
  $("dxy-numbers").innerHTML = [
    ["DXY", fmt(DXY.current.dxy, 2), ""],
    ["Percentil desde 1971", fmt(DXY.current.percentile_since_1971, 0), ""],
    ["DXY i.a. (cierre mensual)", signed(DXY.current.yoy_pct, 1) + "%", ""],
    ["Dólar amplio FRED, percentil", fmt(DXY.current.broad_percentile, 0), "neg"],
  ].map(([k, v, c]) => `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function dxyImpact(beta, shockPct) { return beta * shockPct; }
  function renderDxyScenario() {
    const shock = Number($("dxy-shock").value);
    const eem = dxyImpact(DXY.betas.EEM.beta_vs_dxy_monthly, shock);
    const spy = dxyImpact(DXY.betas.SPY.beta_vs_dxy_monthly, shock);
    $("dxy-shock-out").textContent = signed(shock, 0) + "%";
    $("dxy-readout").textContent =
      `Shock DXY ${signed(shock, 0)}% × beta mensual histórica: EEM ` +
      `${signed(eem, 1)}%, EFA ${signed(dxyImpact(DXY.betas.EFA.beta_vs_dxy_monthly, shock), 1)}%, ` +
      `GLD ${signed(dxyImpact(DXY.betas.GLD.beta_vs_dxy_monthly, shock), 1)}%, SPY ` +
      `${signed(spy, 1)}%, TLT ${signed(dxyImpact(DXY.betas.TLT.beta_vs_dxy_monthly, shock), 1)}%. ` +
      `Aritmética de beta media: un shock por crisis no impacta como la media.`;
    return eem;
  }
  $("dxy-shock").addEventListener("input", renderDxyScenario);
  $("dxy-controls").addEventListener("submit", e => e.preventDefault());
  renderDxyScenario();
  $("dxy-note").textContent = `${DXY.meta.dxy_start} → ${DXY.current.asof} · semanal`;
  const dxyChart = makeChart($("dxy-chart"), $("dxy-tip"), $("dxy-chart-readout"), () => {
    const series = [];
    const n = DXY.series.dxy_dates.length;
    if ($("dxy-show-dxy").checked) series.push({ label: "DXY", color: "#14532d",
      width: 2.2, data: DXY.series.dxy, fmt: v => fmt(v, 1) });
    if ($("dxy-show-eem").checked) series.push({ label: "máx 1985", color: "#8c2f1b",
      width: 1.4, dash: [5, 4], data: Array(n).fill(DXY.current.max),
      fmt: v => fmt(v, 1) });
    if ($("dxy-show-gld").checked) series.push({ label: "mín 2008", color: "#b07d2b",
      width: 1.4, dash: [2, 3], data: Array(n).fill(DXY.current.min),
      fmt: v => fmt(v, 1) });
    return { dates: DXY.series.dxy_dates, series, yFmt: v => fmt(v, 0) };
  });
  ["dxy-show-dxy", "dxy-show-eem", "dxy-show-gld"].forEach(id =>
    $(id).addEventListener("change", () => dxyChart.draw()));
  dxyChart.draw();
  $("dxy-caption").textContent =
    `Retorno nominal anualizado (media mensual ×12) por régimen de DXY interanual ` +
    `rezagado, bloque común ${DXY.meta.common_start} → ${DXY.meta.cutoff} (mes en curso ` +
    `excluido). Desde 1971 el DXY estuvo en régimen fuerte el ` +
    `${fmt(DXY.episodes.pct_months_strong_since_1971, 0)}% de los meses.`;
  $("dxy-table").querySelector("tbody").innerHTML = DXY.regimes.map(r =>
    `<tr><td>${r.regime}</td><td>${fmt(r.months, 0)}</td>` +
    ["SPY", "EFA", "EEM", "GLD", "DBC", "TLT"].map(t =>
      `<td class="${cls(r[t].ann_mean_pct)}">${signed(r[t].ann_mean_pct, 1)}%</td>`
    ).join("") + `</tr>`).join("");
  $("dxy-beta-table").querySelector("tbody").innerHTML =
    Object.keys(DXY.labels).map(t => {
      const b = DXY.betas[t];
      return `<tr><td>${DXY.labels[t]}</td><td>${fmt(b.beta_vs_dxy_monthly, 2)}</td>` +
        `<td>${fmt(b.corr_vs_dxy_monthly, 2)}</td>` +
        `<td class="${cls(dxyImpact(b.beta_vs_dxy_monthly, 10))}">` +
        `${signed(dxyImpact(b.beta_vs_dxy_monthly, 10), 1)}%</td></tr>`;
    }).join("");
  $("dxy-facts").textContent =
    `El mayor viento a favor del dólar en 12 meses fue ${signed(DXY.episodes.strongest_12m.yoy_pct, 1)}% ` +
    `hasta ${DXY.episodes.strongest_12m.end.slice(0, 7)} (Volcker) y el mayor en contra ` +
    `${signed(DXY.episodes.weakest_12m.yoy_pct, 1)}% hasta ${DXY.episodes.weakest_12m.end.slice(0, 7)} ` +
    `(Acuerdo Plaza). UUP sigue al DXY con correlación diaria ` +
    `${fmt(DXY.uup_vs_dxy.corr_daily, 2)} desde ${DXY.uup_vs_dxy.start}, pero su múltiplo ` +
    `(${fmt(DXY.uup_vs_dxy.uup.final_multiple, 2)}×) difiere del índice ` +
    `(${fmt(DXY.uup_vs_dxy.dxy.final_multiple, 2)}×) por intereses y costes. ` +
    `Forward 12m tras dólar fuerte: EEM mediano ${signed(DXY.forward_12m_median[2].EEM, 1)}% ` +
    `contra ${signed(DXY.forward_12m_median[1].EEM, 1)}% en régimen estable. ` +
    `Código: macro/dollar_regimes.py.`;

  /* ================= XXXVIII. Prima de volatilidad ================= */
  const svxy = VRP.products.SVXY, uvxy = VRP.products.UVXY;
  $("vrp-intro").innerHTML =
    `Vender volatilidad cobra casi siempre y paga de golpe. Desde ` +
    `${VRP.meta.start} la prima ex post a 21 sesiones (VIX − RV futura de SPY) tuvo ` +
    `mediana de <strong>${signed(h21.premium_vol.median, 2)} pp</strong> y fue positiva ` +
    `el ${fmt(h21.premium_vol.pct_positive, 1)}% de los días; en varianza, mediana de ` +
    `${fmt(h21.premium_var_median, 0)} pp². Pero la peor lectura fue ` +
    `${fmt(h21.premium_vol.min, 1)} pp el ${h21.premium_vol.min_date} (VIX en 14, ` +
    `pandemia encima). Al ${VRP.current.asof} el VIX está en ` +
    `<strong>${fmt(VRP.current.vix, 2)}</strong> (percentil ` +
    `${fmt(VRP.current.vix_percentile, 0)}) con RV21 pasada de ` +
    `${fmt(VRP.current.rv21_past, 1)}%: el mercado ya se movió más de lo que el VIX ` +
    `descuenta para el próximo mes. El producto que cobra la prima, SVXY, hizo ` +
    `${fmt(svxy.final_multiple, 1)}× desde 2011 con drawdown de ` +
    `${fmt(svxy.max_dd_pct, 0)}% y un día de ${fmt(svxy.worst_day_pct, 0)}% ` +
    `(${svxy.worst_5_days[0].date}, según Yahoo).`;
  $("vrp-numbers").innerHTML = [
    ["VIX", fmt(VRP.current.vix, 2), ""],
    ["RV21 pasada SPY", fmt(VRP.current.rv21_past, 1) + "%", "neg"],
    ["Prima mediana 21 ses.", signed(h21.premium_vol.median, 1) + " pp", "pos"],
    ["% días prima positiva", fmt(h21.premium_vol.pct_positive, 1) + "%", ""],
  ].map(([k, v, c]) => `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function vrpPremium(rvPct) { return VRP.current.vix - rvPct; }
  function vrpVarPremium(rvPct) { return VRP.current.vix ** 2 - rvPct ** 2; }
  function renderVrpScenario() {
    const rv = Number($("vrp-rv").value);
    $("vrp-rv-out").textContent = fmt(rv, 0) + "%";
    $("vrp-readout").textContent =
      `Si la RV de las próximas 21 sesiones fuera ${fmt(rv, 0)}% con VIX en ` +
      `${fmt(VRP.current.vix, 2)}, la prima ex post sería ${signed(vrpPremium(rv), 2)} pp ` +
      `en volatilidad y ${signed(vrpVarPremium(rv), 0)} pp² en varianza. El equilibrio ` +
      `está en RV = ${fmt(VRP.current.breakeven_rv_pct, 2)}%: por encima, quien vendió ` +
      `volatilidad pagó. Aritmética etiquetada, sin costes de opciones.`;
    return vrpPremium(rv);
  }
  $("vrp-rv").addEventListener("input", renderVrpScenario);
  $("vrp-controls").addEventListener("submit", e => e.preventDefault());
  renderVrpScenario();
  $("vrp-note").textContent = `${VRP.meta.start} → ${VRP.meta.cutoff} · medias mensuales`;
  const vrpChart = makeChart($("vrp-chart"), $("vrp-tip"), $("vrp-chart-readout"), () => {
    const series = [];
    if ($("vrp-show-vix").checked) series.push({ label: "VIX", color: "#8c2f1b",
      width: 2.2, data: VRP.series.vix, fmt: v => fmt(v, 1) });
    if ($("vrp-show-rv").checked) series.push({ label: "RV21", color: "#14532d",
      width: 1.8, data: VRP.series.rv21, fmt: v => fmt(v, 1) + "%" });
    if ($("vrp-show-prem").checked) series.push({ label: "prima", color: "#3d5a80",
      width: 1.6, dash: [5, 4], data: VRP.series.premium,
      fmt: v => signed(v, 1) + " pp" });
    return { dates: VRP.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) };
  });
  ["vrp-show-vix", "vrp-show-rv", "vrp-show-prem"].forEach(id =>
    $(id).addEventListener("change", () => vrpChart.draw()));
  vrpChart.draw();
  $("vrp-horizon-table").querySelector("tbody").innerHTML = VRP.horizons.map(h =>
    `<tr${h.horizon_sessions === 21 ? ' class="hl"' : ""}>` +
    `<td>${fmt(h.horizon_sessions, 0)} sesiones</td>` +
    `<td class="pos">${signed(h.premium_vol.median, 2)} pp</td>` +
    `<td>${signed(h.premium_vol.mean, 2)} pp</td>` +
    `<td>${fmt(h.premium_vol.pct_positive, 1)}%</td>` +
    `<td>${fmt(h.premium_var_median, 0)} pp²</td>` +
    `<td class="neg">${fmt(h.premium_vol.min, 1)} pp (${h.premium_vol.min_date})</td></tr>`
  ).join("");
  $("vrp-quintile-table").querySelector("tbody").innerHTML =
    VRP.by_vix_quintile.map(q =>
      `<tr><td>Q${q.quintile}</td><td>${fmt(q.vix_min, 1)}–${fmt(q.vix_max, 1)}</td>` +
      `<td class="pos">${signed(q.premium_median_pp, 2)} pp</td>` +
      `<td>${fmt(q.pct_positive, 1)}%</td>` +
      `<td class="${cls(q.spy_fwd21_median_pct)}">${signed(q.spy_fwd21_median_pct, 2)}%</td>` +
      `<td>${fmt(q.spy_fwd21_pct_positive, 1)}%</td></tr>`).join("");
  const prodRows = [["SVXY · corto vol −0.5x", svxy], ["UVXY · largo vol 1.5x", uvxy],
                    ["SPY · mismo periodo", VRP.products.SPY_same]];
  $("vrp-product-table").querySelector("tbody").innerHTML = prodRows.map(([label, r]) =>
    `<tr><td>${label}</td><td>${r.start || svxy.start}</td>` +
    `<td>${r.final_multiple < 0.01 ? "≈0×" : fmt(r.final_multiple, 2) + "×"}</td>` +
    `<td class="${cls(r.cagr_pct)}">${signed(r.cagr_pct, 1)}%</td>` +
    `<td>${fmt(r.vol_pct, 0)}%</td><td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td class="neg">${fmt(r.worst_day_pct, 1)}%</td></tr>`).join("");
  const q5 = VRP.by_vix_quintile[4], q1 = VRP.by_vix_quintile[0];
  $("vrp-facts").textContent =
    `Con VIX en el quintil alto la prima mediana fue mayor (${signed(q5.premium_median_pp, 1)} pp ` +
    `contra ${signed(q1.premium_median_pp, 1)} pp en calma) y SPY rindió después una mediana de ` +
    `${signed(q5.spy_fwd21_median_pct, 1)}% en 21 sesiones: el miedo caro suele ser miedo ` +
    `exagerado — hasta que no. UVXY convirtió 1 en prácticamente 0 ` +
    `(CAGR ${fmt(uvxy.cagr_pct, 0)}%): el decay de futuros paga la prima del otro lado. ` +
    `SVXY subió el ${fmt(svxy.pct_days_up, 0)}% de los días y aun así su drawdown fue ` +
    `${fmt(svxy.max_dd_pct, 0)}%. Frecuencia no es seguridad. ` +
    `Código: risk/vol_premium_deep.py.`;

  /* ================= XXXIX. Convexidad (modelo) ================= */
  const imm = CONV.immunization;
  const par100 = imm.parallel_grid.find(r => r.shock_bp === 100);
  const steep = imm.twists[2];
  $("conv-intro").innerHTML =
    `<strong>Modelo etiquetado</strong> con rendimientos reales de partida: al ` +
    `${CONV.curve.asof} (FRED) el Tesoro paga 2a ${fmt(CONV.curve.nominal[0].yield_pct, 2)}%, ` +
    `10a ${fmt(CONV.curve.nominal[2].yield_pct, 2)}%, 30a ` +
    `${fmt(CONV.curve.nominal[3].yield_pct, 2)}% nominal y el TIPS 10a ` +
    `${fmt(CONV.curve.real_tips[1].yield_pct, 2)}% real (breakeven ` +
    `${fmt(CONV.curve.breakeven_10y_pp, 2)} pp). Un bono par hipotético a 30 años tiene ` +
    `duración modificada de ${fmt(bond30.modified_duration, 2)} y convexidad de ` +
    `${fmt(bond30.convexity, 0)}: ante +100 pb paralelos pierde menos de lo que dice la ` +
    `duración sola, y ante −100 gana más. Inmunizar un pasivo a 10 años con un barbell ` +
    `de ceros 2a+30a (misma duración ${fmt(imm.duration_barbell, 0)}, convexidad ` +
    `${fmt(imm.convexity_barbell, 0)} contra ${fmt(imm.convexity_bullet, 0)} del bullet) ` +
    `deja superávit de ${signed(par100.surplus_barbell, 2)} por 100 ante +100 pb ` +
    `paralelos — pero un empinamiento (2a −100, 30a +100) lo deja en ` +
    `${fmt(steep.surplus_barbell, 2)}: la inmunización protege del nivel, no de la forma.`;
  $("conv-numbers").innerHTML = [
    ["Tesoro 10a nominal", fmt(CONV.curve.nominal[2].yield_pct, 2) + "%", ""],
    ["TIPS 10a real", fmt(CONV.curve.real_tips[1].yield_pct, 2) + "%", ""],
    ["Breakeven 10a", fmt(CONV.curve.breakeven_10y_pp, 2) + " pp", ""],
    ["Convexidad barbell / bullet",
     fmt(imm.convexity_barbell, 0) + " / " + fmt(imm.convexity_bullet, 0), ""],
  ].map(([k, v, c]) => `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function convApprox(modDur, conv, shockBp, withConv) {
    const dy = shockBp / 10000;
    return (-modDur * dy + (withConv ? 0.5 * conv * dy * dy : 0)) * 100;
  }
  function renderConvScenario() {
    const shock = Number($("conv-shock").value);
    const g = CONV.shock_grid.find(r => r.shock_bp === shock) || CONV.shock_grid[8];
    const par = imm.parallel_grid.find(r => r.shock_bp === g.shock_bp);
    $("conv-shock-out").textContent = signed(shock, 0) + " pb";
    $("conv-readout").textContent =
      `Shock paralelo ${signed(shock, 0)} pb (modelo): bono par 30a exacto ` +
      `${signed(g.exact_30y_pct, 2)}% (duración sola ${signed(g.dur_30y_pct, 2)}%, ` +
      `duración+convexidad ${signed(g.durconv_30y_pct, 2)}%); 10a exacto ` +
      `${signed(g.exact_10y_pct, 2)}%; 2a ${signed(g.exact_2y_pct, 2)}%. ` +
      `Superávit barbell inmunizado: ${signed(par.surplus_barbell, 3)} por 100 de pasivo ` +
      `(bullet: 0 por construcción).`;
    return g.exact_30y_pct;
  }
  $("conv-shock").addEventListener("input", renderConvScenario);
  $("conv-controls").addEventListener("submit", e => e.preventDefault());
  renderConvScenario();
  $("conv-note").textContent = `FRED mensual · corte ${CONV.curve.asof}`;
  const convChart = makeChart($("conv-chart"), $("conv-tip"), $("conv-chart-readout"), () => {
    const series = [];
    if ($("conv-show-nominal").checked) series.push({ label: "10a nominal",
      color: "#8c2f1b", width: 2.2, data: CONV.series.dgs10,
      fmt: v => fmt(v, 2) + "%" });
    if ($("conv-show-real").checked) series.push({ label: "10a real TIPS",
      color: "#14532d", width: 1.8, dash: [5, 4], data: CONV.series.dfii10,
      fmt: v => fmt(v, 2) + "%" });
    return { dates: CONV.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["conv-show-nominal", "conv-show-real"].forEach(id =>
    $(id).addEventListener("change", () => convChart.draw()));
  convChart.draw();
  $("conv-bond-caption").textContent =
    `Bonos par hipotéticos (cupón anual = rendimiento FRED del corte ${CONV.curve.asof}); ` +
    `modelo etiquetado, no bonos cotizados concretos.`;
  $("conv-bond-table").querySelector("tbody").innerHTML = CONV.bonds.map(b =>
    `<tr><td>Par ${b.years} años</td><td>${fmt(b.yield_pct, 2)}%</td>` +
    `<td>${fmt(b.macaulay, 2)}</td><td>${fmt(b.modified_duration, 2)}</td>` +
    `<td>${fmt(b.convexity, 1)}</td><td>${fmt(b.dv01_per_100, 4)}</td></tr>`).join("");
  $("conv-twist-table").querySelector("tbody").innerHTML = imm.twists.map(t =>
    `<tr><td>${t.name}</td><td>${fmt(t.pv_liability, 2)}</td>` +
    `<td>${signed(t.surplus_bullet, 2)}</td>` +
    `<td class="${cls(t.surplus_barbell)}">${signed(t.surplus_barbell, 2)}</td></tr>`
  ).join("");
  const g200 = CONV.shock_grid.find(r => r.shock_bp === 200);
  $("conv-facts").textContent =
    `A +200 pb el error de la duración sola en el 30a es de ` +
    `${fmt(Math.abs(g200.dur_30y_pct - g200.exact_30y_pct), 1)} pp ` +
    `(${signed(g200.dur_30y_pct, 1)}% aprox. contra ${signed(g200.exact_30y_pct, 1)}% exacto); ` +
    `con convexidad baja a ${fmt(Math.abs(g200.durconv_30y_pct - g200.exact_30y_pct), 1)} pp. ` +
    `El barbell reparte el PV ${fmt(imm.barbell_weight_short_pv_pct, 1)}% en el cero a 2a y ` +
    `${fmt(imm.barbell_weight_long_pv_pct, 1)}% en el de 30a: misma duración que el pasivo, ` +
    `más convexidad, y exposición total a la forma de la curva. La inmunización clásica ` +
    `además exige rebalancear: la duración deriva con el tiempo y los tipos. ` +
    `Código: macro/bond_convexity_immunization.py.`;

  window.FA_WAVE10 = { inflRealFisher, dxyImpact, vrpPremium,
                       vrpVarPremium, convApprox };
})();
