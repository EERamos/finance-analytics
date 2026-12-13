"use strict";
/* Finance Analytics ola 2 — drawdowns, correlaciones en crisis, prima de
   volatilidad. Todos los números vienen de drawdown-data.js,
   correlation-data.js y vol-data.js (Python: risk/*.py). */
(function () {
  const { makeChart, fmt, pct, $ } = window.FA;
  const DD = window.DRAWDOWN_DATA, CO = window.CORRELATION_DATA, VO = window.VOL_DATA;
  if (!DD || !CO || !VO) {
    $("dd-intro").textContent =
      "No se pudieron cargar los datos de riesgo. Ejecuta python risk/drawdowns.py, " +
      "risk/correlations.py y risk/vol_premium.py.";
    return;
  }
  const COLORS = { SPY: "#14532d", XLP: "#7a7f72", SOXL: "#8c2f1b",
                   SMH: "#8c2f1b", TLT: "#14532d", IEF: "#7a7f72" };
  const BANDS = CO.crisis_bands.map(b => ({
    start: b.start, end: b.end,
    label: b.label.split(":")[0].replace("Crisis financiera ", "GFC ") }));

  /* ---------- VII. Drawdowns ---------- */
  const spy = DD.assets.SPY, xlp = DD.assets.XLP, soxl = DD.assets.SOXL;
  const spyWorst = spy.worst_episodes[0], soxlWorst = soxl.worst_episodes[0];
  $("dd-intro").innerHTML =
    `El peor drawdown no es solo «cuánto cae»: es <strong>cuánto tiempo pasas bajo el agua</strong>. ` +
    `SPY cayó <strong>${fmt(spy.max_drawdown_pct)}%</strong> hasta el ${spy.max_dd_date} y tardó ` +
    `<strong>${fmt(spyWorst.years_underwater)} años</strong> en recuperar su máximo de ${spyWorst.peak_date}; ` +
    `su episodio más largo (${spy.longest_episode.peak_date} → ${spy.longest_episode.recovery_date}) duró ` +
    `${fmt(spy.longest_episode.years_underwater)} años con una caída de ${fmt(spy.longest_episode.depth_pct)}%. ` +
    `XLP, el «defensivo», cayó ${fmt(xlp.max_drawdown_pct)}% en su peor episodio. Y SOXL: ` +
    `<strong>${fmt(soxl.max_drawdown_pct)}%</strong> (${soxlWorst.peak_date} → ${soxlWorst.trough_date}), ` +
    `recuperado el ${soxlWorst.recovery_date} tras ${fmt(soxlWorst.years_underwater)} años — desde el valle ` +
    `hacía falta subir <strong>+${fmt(soxlWorst.gain_needed_from_trough_pct, 0)}%</strong> solo para empatar. ` +
    `Al corte (${DD.cutoff}) SPY está ${fmt(spy.current_dd_pct)}% bajo su máximo y SOXL ${fmt(soxl.current_dd_pct)}%.`;

  const ddChart = makeChart($("dd2-chart"), $("dd2-tip"), $("dd2-readout"), () => {
    const series = [];
    [["SPY", "dd-spy"], ["XLP", "dd-xlp"], ["SOXL", "dd-soxl"]].forEach(([a, id]) => {
      if ($(id).checked) series.push({ label: a, color: COLORS[a],
        width: a === "SOXL" ? 1.6 : 2,
        data: DD.series[a.toLowerCase()], fmt: v => fmt(v, 1) + "%" });
    });
    return { dates: DD.series.dates, series, log: false, zero: true, bands: BANDS,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["dd-spy", "dd-xlp", "dd-soxl"].forEach(id =>
    $(id).addEventListener("change", () => ddChart.reset()));
  $("dd-controls").addEventListener("submit", e => e.preventDefault());

  $("dd-summary-caption").textContent =
    `Drawdown por activo, precios ajustados (dividendos reinvertidos), corte ${DD.cutoff}`;
  $("dd-summary-table").querySelector("tbody").innerHTML =
    ["SPY", "XLP", "SOXL"].map(a => {
      const x = DD.assets[a], L = x.longest_episode;
      return `<tr><td>${a}<span class="sub">desde ${x.start}</span></td>` +
        `<td class="neg">${fmt(x.max_drawdown_pct)}%<span class="sub">${x.max_dd_date}</span></td>` +
        `<td class="${x.current_dd_pct < 0 ? "neg" : "pos"}">${fmt(x.current_dd_pct)}%</td>` +
        `<td>${fmt(x.pct_sessions_dd10)}%</td><td>${fmt(x.pct_sessions_dd20)}%</td>` +
        `<td>${x.n_episodes_deeper_20pct}</td>` +
        `<td>${fmt(L.years_underwater)} años<span class="sub">${L.peak_date} → ${L.recovery_date || "sin recuperar"}</span></td></tr>`;
    }).join("");
  $("dd-episodes-table").querySelector("tbody").innerHTML =
    ["SPY", "XLP", "SOXL"].flatMap(a =>
      DD.assets[a].worst_episodes.slice(0, 5).map(e =>
        `<tr><td>${a}</td><td>${e.peak_date}</td><td>${e.trough_date}</td>` +
        `<td class="neg">${fmt(e.depth_pct)}%</td>` +
        `<td>${e.recovery_date || "sin recuperar al corte"}</td>` +
        `<td>${fmt(e.years_underwater)}</td>` +
        `<td>+${fmt(e.gain_needed_from_trough_pct, 0)}%</td></tr>`)).join("");
  $("dd-facts").textContent =
    `Sesiones bajo el máximo (drawdown < −0.1%): SPY ${fmt(spy.pct_sessions_underwater)}% · ` +
    `XLP ${fmt(xlp.pct_sessions_underwater)}% · SOXL ${fmt(soxl.pct_sessions_underwater)}%. ` +
    `Mediana de años bajo el agua en episodios ≤ −10% ya cerrados: SPY ${fmt(spy.median_years_underwater_deep10)} · ` +
    `XLP ${fmt(xlp.median_years_underwater_deep10)} · SOXL ${fmt(soxl.median_years_underwater_deep10)}. ` +
    `Fuente: ${DD.source}. Código: risk/drawdowns.py.`;

  /* ---------- VIII. Correlaciones ---------- */
  const tlt = CO.pairs.TLT, xlpC = CO.pairs.XLP;
  const gfc = CO.windows.gfc.assets, cov = CO.windows.covid.assets,
        y22 = CO.windows.y2022.assets;
  $("corr-intro").innerHTML =
    `La diversificación «funciona» hasta que cambia el tipo de crisis. En la crisis financiera ` +
    `(${CO.windows.gfc.start} → ${CO.windows.gfc.end}) SPY cayó ${fmt(gfc.SPY.return_pct)}% y los bonos largos ` +
    `(TLT) subieron <strong>${pct(gfc.TLT.return_pct)}</strong> con correlación ${fmt(gfc.TLT.corr_vs_spy, 2)}; ` +
    `en el COVID (${CO.windows.covid.start} → ${CO.windows.covid.end}) TLT subió ${pct(cov.TLT.return_pct)} ` +
    `mientras SPY caía ${fmt(cov.SPY.return_pct)}%. Pero en <strong>2022</strong>, crisis de inflación y tasas, ` +
    `TLT cayó <strong>${fmt(y22.TLT.return_pct)}%</strong> junto a SPY (${fmt(y22.SPY.return_pct)}%): la cobertura ` +
    `de bonos se rompió. Y lo «defensivo» de acciones no cubre, solo amortigua: XLP correlacionó ` +
    `${fmt(cov.XLP.corr_vs_spy, 2)} con SPY en el COVID y cayó ${fmt(cov.XLP.return_pct)}%. ` +
    `SOXL no existía en 2008 (desde ${CO.availability.SOXL}); SMH hace de testigo de semiconductores en esa ventana.`;

  const corrState = { pair: "TLT", win: "252" };
  const corrChart = makeChart($("corr-chart"), $("corr-tip"), $("corr-readout"), () => ({
    dates: CO.series.dates, log: false, zero: true, bands: BANDS,
    series: [{ label: "SPY–" + corrState.pair, color: COLORS[corrState.pair] || "#14532d",
               width: 2, data: CO.series[(corrState.pair + corrState.win).toLowerCase()],
               fmt: v => fmt(v, 2) }],
    yFmt: v => fmt(v, 1)
  }));
  function segmented(id, options, current, onPick) {
    const box = $(id);
    options.forEach(([value, label]) => {
      const b = document.createElement("button");
      b.type = "button"; b.textContent = label; b.dataset.value = value;
      b.setAttribute("aria-pressed", String(value === current));
      b.addEventListener("click", () => {
        box.querySelectorAll("button").forEach(x =>
          x.setAttribute("aria-pressed", String(x === b)));
        onPick(value);
      });
      box.appendChild(b);
    });
  }
  function corrNote() {
    const p = CO.pairs[corrState.pair];
    $("corr-note").textContent =
      `· ventana ${corrState.win} sesiones · hoy ${fmt(corrState.win === "63" ? p.corr63_now : p.corr252_now, 2)}` +
      ` · mediana histórica (252) ${fmt(p.corr252_median, 2)} · rango ${fmt(p.corr252_min, 2)} a ${fmt(p.corr252_max, 2)}`;
  }
  segmented("corr-pair-seg",
    [["XLP", "XLP"], ["SMH", "SMH"], ["SOXL", "SOXL"], ["TLT", "TLT"], ["IEF", "IEF"]],
    corrState.pair, v => { corrState.pair = v; corrNote(); corrChart.reset(); });
  segmented("corr-win-seg", [["63", "63 sesiones"], ["252", "252 sesiones"]],
    corrState.win, v => { corrState.win = v; corrNote(); corrChart.reset(); });
  $("corr-controls").addEventListener("submit", e => e.preventDefault());
  corrNote();

  $("corr-windows-caption").textContent =
    "Retorno en la ventana y, entre paréntesis, correlación diaria vs SPY dentro de la ventana. " +
    "Ventanas elegidas y documentadas en risk/correlations.py, no optimizadas.";
  $("corr-windows-table").querySelector("tbody").innerHTML =
    Object.values(CO.windows).map(w => {
      const cell = a => {
        const x = w.assets[a];
        if (!x) return `<td>no existía</td>`;
        const corr = x.corr_vs_spy == null ? "" :
          `<span class="sub">corr ${fmt(x.corr_vs_spy, 2)}</span>`;
        return `<td class="${x.return_pct >= 0 ? "pos" : "neg"}">${pct(x.return_pct)}${corr}</td>`;
      };
      return `<tr><td>${w.label}<span class="sub">${w.start} → ${w.end}</span></td>` +
        ["SPY", "XLP", "SMH", "SOXL", "TLT", "IEF"].map(cell).join("") + "</tr>";
    }).join("");
  $("corr-facts").textContent =
    `Correlación 252 sesiones negativa ${fmt(tlt.pct_time_corr252_negative, 0)}% del tiempo para SPY–TLT ` +
    `(mediana ${fmt(tlt.corr252_median, 2)}, hoy ${fmt(tlt.corr252_now, 2)}); SPY–XLP nunca fue negativa en ` +
    `ventana 252 (mínimo ${fmt(xlpC.corr252_min, 2)} el ${xlpC.corr252_min_date}, mediana ${fmt(xlpC.corr252_median, 2)}). ` +
    `Correlación ≠ cobertura: importa también cuánto cae cada pata (tabla). Fuente: ${CO.source}. Código: risk/correlations.py.`;

  /* ---------- IX. Volatilidad ---------- */
  const prem = VO.premium_expost;
  $("vol-intro").innerHTML =
    `El mercado de opciones cobra, de media, más volatilidad de la que luego ocurre. Desde ${VO.start}, ` +
    `el VIX mediano fue <strong>${fmt(VO.vix.median)}</strong> y la volatilidad realizada de SPY en las ` +
    `21 sesiones siguientes quedó por debajo el <strong>${fmt(prem.pct_time_positive, 0)}%</strong> de los días: ` +
    `prima ex post mediana de <strong>+${fmt(prem.median)} puntos</strong> (media +${fmt(prem.mean)}). ` +
    `Esa prima es el «sueldo» de quien vende volatilidad — y se paga con colas: la peor lectura fue ` +
    `<strong>${fmt(prem.min)} puntos el ${prem.min_date}</strong> (VIX ${fmt(VO.worst_premium_days[0].vix)} ` +
    `antes del desplome COVID; la RV siguiente fue ${fmt(VO.worst_premium_days[0].rv_fwd)}). ` +
    `Al corte (${VO.cutoff}): VIX ${fmt(VO.vix_now)} vs RV pasada ${fmt(VO.rv_now)}. ` +
    `Ojo: el VIX es del S&amp;P 500, <strong>no de SOXL</strong> — no hay historia gratuita de IV de SOXL ` +
    `(yfinance solo da la cadena vigente), así que SOXL entra solo con su RV realizada: mediana ` +
    `${fmt(VO.soxl_rv.median)}% frente a ${fmt(VO.spy_rv_same_window_median)}% de SPY en el mismo periodo.`;

  const volChart = makeChart($("vol-chart"), $("vol-tip"), $("vol-readout"), () => {
    const series = [
      { label: "VIX", color: "#14532d", width: 2.2, data: VO.series.vix,
        fmt: v => fmt(v, 1) },
      { label: "RV SPY 21s", color: "#8c2f1b", width: 1.6, data: VO.series.rv,
        fmt: v => fmt(v, 1) }];
    if ($("vol-rvfwd").checked) series.push(
      { label: "RV futura 21s", color: "#7a7f72", width: 1.3, dash: [5, 4],
        data: VO.series.rvfwd, fmt: v => fmt(v, 1) });
    if ($("vol-soxl").checked) series.push(
      { label: "RV SOXL 21s", color: "#191d17", width: 1.3, dash: [2, 3],
        data: VO.series.soxlrv, fmt: v => fmt(v, 0) });
    return { dates: VO.series.dates, series, log: false, bands: BANDS,
             yFmt: v => fmt(v, 0) };
  });
  ["vol-rvfwd", "vol-soxl"].forEach(id =>
    $(id).addEventListener("change", () => volChart.reset()));
  $("vol-controls").addEventListener("submit", e => e.preventDefault());

  $("vol-decade-table").querySelector("tbody").innerHTML = VO.by_decade.map(d =>
    `<tr><td>${d.decade}</td><td>${fmt(d.vix_median)}</td><td>${fmt(d.rv_fwd_median)}</td>` +
    `<td class="pos">+${fmt(d.premium_median)}</td><td>+${fmt(d.premium_mean)}</td>` +
    `<td>${fmt(d.pct_positive, 0)}%</td></tr>`).join("");
  $("vol-facts").textContent =
    `VIX vs RV pasada: el VIX estuvo por encima ${fmt(VO.spread_vs_past.pct_time_positive, 0)}% del tiempo ` +
    `(mediana +${fmt(VO.spread_vs_past.median)} puntos). Correlación VIX–RV pasada ${fmt(VO.corr_vix_rv_past, 2)}; ` +
    `VIX–RV futura ${fmt(VO.corr_vix_rv_fwd, 2)}: el VIX reacciona a lo que pasó más de lo que anticipa lo que viene. ` +
    `RV con cierres diarios (ignora intradía); 30 días naturales ≈ 21 sesiones. Fuente: ${VO.source}. Código: risk/vol_premium.py.`;

  ddChart.draw(); corrChart.draw(); volChart.draw();
})();
