"use strict";
/* Finance Analytics ola 8 — estacionalidad (XXVIII), REITs/commodities
   (XXIX), convertibles/preferentes (XXX) y TIPS/breakeven (XXXI).
   Datos reales yfinance + FRED. Validado en tests/validate_wave8.js. */
(function () {
  const { makeChart, fmt, $ } = window.FA;
  const SEA = window.SEASONALITY_DATA, REI = window.REITCOMMODITY_DATA,
        CON = window.CONVERTIBLE_DATA, TIP = window.TIPS_DATA;
  if (!SEA || !REI || !CON || !TIP) {
    $("sea-intro").textContent = "No se pudieron cargar los datos de la ola 8. " +
      "Ejecuta strategies/seasonality.py, risk/reit_commodity.py, " +
      "strategies/convertible_preferred.py y macro/tips_breakeven.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
  const row = (rows, key, val) => rows.find(r => r[key] === val);

  /* tira de edición XXVIII–XXXI */
  const seaBh = row(SEA.strategies, "key", "bh"),
        seaW = row(SEA.strategies, "key", "nov_abr");
  const reiBase = row(REI.rows, "key", "base6040"),
        reiBoth = row(REI.rows, "key", "both10");
  const cwb = row(CON.solo, "ticker", "CWB"),
        pff = row(CON.solo, "ticker", "PFF");
  $("strip-estacionalidad").textContent =
    `nov–abr vs may–oct: t ${fmt(SEA.halves.welch_t, 1)} (no significativo)`;
  $("strip-reit").textContent =
    `60/40 Sharpe ${fmt(reiBase.sharpe, 2)} · +VNQ/DBC ${fmt(reiBoth.sharpe, 2)}`;
  $("strip-convertibles").textContent =
    `CWB CAGR ${fmt(cwb.cagr_pct, 1)}% · PFF ${fmt(pff.cagr_pct, 1)}% (desde 2009)`;
  $("strip-tips").textContent =
    `breakeven 10a ${fmt(TIP.current.breakeven10_pct, 2)}% · real ${fmt(TIP.current.real10_pct, 2)}%`;

  /* ================= XXVIII. Estacionalidad ================= */
  const nov = SEA.by_month[10], sep = SEA.by_month[8];
  $("sea-intro").innerHTML =
    `«Sell in May» tiene algo de verdad y mucho de cuento. En ${fmt(SEA.meta.months, 0)} meses ` +
    `de SPY (${SEA.meta.monthly_first.slice(0, 7)} → ${SEA.meta.monthly_last.slice(0, 7)}, ` +
    `retorno total) nov–abr rindió de media <strong>${fmt(SEA.halves.nov_abr.mean_pct, 2)}% ` +
    `mensual</strong> contra ${fmt(SEA.halves.may_oct.mean_pct, 2)}% de may–oct: diferencia ` +
    `de ${fmt(SEA.halves.diff_mean_pp, 2)} pp con t de Welch ${fmt(SEA.halves.welch_t, 2)} — ` +
    `lejos de significativa, y menor en 2010–corte (t ${fmt(SEA.subperiods[1].welch_t, 2)}) que ` +
    `en 1993–2009 (t ${fmt(SEA.subperiods[0].welch_t, 2)}). El mejor mes medio es noviembre ` +
    `(${signed(nov.mean_pct, 2)}%, t ${fmt(nov.t, 2)}, el único que supera el listón de ` +
    `Bonferroni) y el peor septiembre (${signed(sep.mean_pct, 2)}%, t ${fmt(sep.t, 2)}). ` +
    `Operarlo sale caro en oportunidad: solo nov–abr hizo ${fmt(seaW.final_multiple, 1)}× ` +
    `(CAGR ${fmt(seaW.cagr_pct, 1)}%, DD ${fmt(seaW.max_dd_pct, 0)}%) contra ` +
    `${fmt(seaBh.final_multiple, 1)}× de buy &amp; hold (${fmt(seaBh.cagr_pct, 1)}%, ` +
    `DD ${fmt(seaBh.max_dd_pct, 0)}%). Menos drawdown, mucho menos capital.`;
  const maxMean = Math.max(...SEA.by_month.map(m => Math.abs(m.mean_pct)));
  $("sea-bars").innerHTML = SEA.by_month.map(m =>
    `<div class="sea-bar${m.mean_pct < 0 ? " neg" : ""}">` +
    `<span class="val">${signed(m.mean_pct, 1)}%</span>` +
    `<span class="bar" style="height:${Math.max(4, Math.abs(m.mean_pct) / maxMean * 110)}px"></span>` +
    `<span>${m.label}</span></div>`).join("");
  $("sea-month-caption").textContent =
    `Retorno mensual de SPY por mes natural, ${SEA.meta.monthly_first} → ` +
    `${SEA.meta.monthly_last} (mes parcial final excluido). t contra cero; ` +
    `Bonferroni para 12 meses: |t| ≳ 2.9.`;
  $("sea-month-table").querySelector("tbody").innerHTML = SEA.by_month.map(m =>
    `<tr><td>${m.label}</td><td>${m.n}</td>` +
    `<td class="${m.mean_pct < 0 ? "neg" : "pos"}">${signed(m.mean_pct, 2)}%</td>` +
    `<td>${signed(m.median_pct, 2)}%</td><td>${fmt(m.sd_pct, 1)}%</td>` +
    `<td>${fmt(m.pos_pct, 0)}%</td><td>${fmt(m.t, 2)}</td>` +
    `<td class="neg">${fmt(m.worst_pct, 1)}%</td><td>${signed(m.best_pct, 1)}%</td></tr>`
  ).join("");
  $("sea-note").textContent = `${SEA.meta.start} → ${SEA.meta.cutoff} · escala log`;
  const seaChart = makeChart($("sea-chart"), $("sea-tip"), $("sea-readout"), () => {
    const series = [];
    if ($("sea-show-bh").checked) series.push({ label: "Buy & hold", color: "#8c2f1b",
      width: 2, data: SEA.series.bh, fmt: v => fmt(v, 1) + "×" });
    if ($("sea-show-winter").checked) series.push({ label: "Solo nov–abr", color: "#14532d",
      width: 2.2, data: SEA.series.nov_abr, fmt: v => fmt(v, 1) + "×" });
    if ($("sea-show-summer").checked) series.push({ label: "Solo may–oct", color: "#b07d2b",
      width: 1.8, dash: [5, 4], data: SEA.series.may_oct, fmt: v => fmt(v, 1) + "×" });
    return { dates: SEA.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  ["sea-show-bh", "sea-show-winter", "sea-show-summer"].forEach(id =>
    $(id).addEventListener("change", () => seaChart.draw()));
  $("sea-controls").addEventListener("submit", e => e.preventDefault());
  seaChart.draw();
  $("sea-table").querySelector("tbody").innerHTML = SEA.strategies.map(s =>
    `<tr${s.key === "bh" ? ' class="hl"' : ""}><td>${s.label}</td>` +
    `<td>${fmt(s.final_multiple, 2)}×</td><td>${fmt(s.cagr_pct, 2)}%</td>` +
    `<td>${fmt(s.vol_pct, 1)}%</td><td>${fmt(s.sharpe, 2)}</td>` +
    `<td class="neg">${fmt(s.max_dd_pct, 1)}%</td></tr>`).join("");
  const tom = SEA.turn_of_month;
  $("sea-dow-table").querySelector("tbody").innerHTML =
    SEA.by_dow.map(d =>
      `<tr><td>${d.label}</td><td>${fmt(d.n, 0)}</td>` +
      `<td class="${d.mean_bp < 0 ? "neg" : "pos"}">${signed(d.mean_bp, 1)}</td>` +
      `<td>${signed(d.median_bp, 1)}</td><td>${fmt(d.pos_pct, 0)}%</td>` +
      `<td>${fmt(d.t, 2)}</td></tr>`).join("") +
    `<tr><td>cambio de mes (últ. + 3 primeras)</td><td>${fmt(tom.tom_days.n, 0)}</td>` +
    `<td class="pos">${signed(tom.tom_days.mean_bp, 1)}</td>` +
    `<td>${signed(tom.tom_days.median_bp, 1)}</td><td>${fmt(tom.tom_days.pos_pct, 0)}%</td>` +
    `<td>${fmt(tom.tom_days.t, 2)}</td></tr>` +
    `<tr><td>resto de sesiones</td><td>${fmt(tom.rest_days.n, 0)}</td>` +
    `<td>${signed(tom.rest_days.mean_bp, 1)}</td>` +
    `<td>${signed(tom.rest_days.median_bp, 1)}</td><td>${fmt(tom.rest_days.pos_pct, 0)}%</td>` +
    `<td>${fmt(tom.rest_days.t, 2)}</td></tr>`;
  $("sea-facts").textContent =
    `Efecto enero: media ${signed(SEA.january.jan.mean_pct, 2)}% contra ` +
    `${signed(SEA.january.rest.mean_pct, 2)}% del resto (t ${fmt(SEA.january.welch_t, 2)}): ` +
    `en SPY desde 1993 no hay efecto enero. Cambio de mes: ${signed(tom.tom_days.mean_bp, 1)} pb ` +
    `diarios en el ${fmt(tom.share_days_pct, 0)}% de sesiones contra ` +
    `${signed(tom.rest_days.mean_bp, 1)} pb el resto (t de Welch ${fmt(tom.welch_t, 2)}), el ` +
    `efecto más persistente de la tabla — y aun así son pb diarios que pagan spread e ` +
    `impuestos al operarlos. Solo nov–abr batió a buy &amp; hold en ` +
    `${SEA.year_wins.beat_bh_years} de ${SEA.year_wins.years} años naturales completos. ` +
    `Código: strategies/seasonality.py.`;

  /* ================= XXIX. REITs y commodities ================= */
  const vnq = row(REI.solo, "ticker", "VNQ"), dbc = row(REI.solo, "ticker", "DBC");
  const reiReit = row(REI.rows, "key", "reit10"), reiDbc = row(REI.rows, "key", "dbc10");
  const gfc = REI.windows[0], infl = REI.windows[3];
  $("rei-intro").innerHTML =
    `Diversificar con activos que rinden poco también diversifica el retorno. En el periodo ` +
    `común (${REI.meta.common_start} → ${REI.meta.cutoff}) el 60/40 SPY/AGG hizo ` +
    `<strong>${fmt(reiBase.final_multiple, 2)}×, CAGR ${fmt(reiBase.cagr_pct, 2)}%, Sharpe ` +
    `${fmt(reiBase.sharpe, 2)}, DD ${fmt(reiBase.max_dd_pct, 0)}%</strong>. Meter 10% de VNQ ` +
    `(REITs cotizados) dejó el CAGR igual (${fmt(reiReit.cagr_pct, 2)}%) con más vol ` +
    `(${fmt(reiReit.vol_pct, 1)}% vs ${fmt(reiBase.vol_pct, 1)}%) y peor DD ` +
    `(${fmt(reiReit.max_dd_pct, 0)}%); 10% de DBC (futuros de materias primas) bajó el CAGR a ` +
    `${fmt(reiDbc.cagr_pct, 2)}%. VNQ solo: CAGR ${fmt(vnq.cagr_pct, 1)}% con vol ` +
    `${fmt(vnq.vol_pct, 0)}%, beta ${fmt(vnq.beta_vs_spy, 2)} y DD ${fmt(vnq.max_dd_pct, 0)}% — ` +
    `es bolsa con otro nombre. DBC solo: ${fmt(dbc.cagr_pct, 1)}% anual con DD ` +
    `${fmt(dbc.max_dd_pct, 0)}%: el roll de futuros se come el spot.`;
  function renderReiGrid() {
    const pct = Number($("rei-dbc").value);
    const g = REI.grid_dbc.find(x => x.pct === pct) || REI.grid_dbc[0];
    const gv = REI.grid_vnq.find(x => x.pct === pct) || REI.grid_vnq[0];
    $("rei-dbc-out").textContent = fmt(g.pct, 0) + "% DBC";
    const nums = [["CAGR con DBC", fmt(g.cagr_pct, 2) + "%", ""],
                  ["Sharpe con DBC", fmt(g.sharpe, 2), ""],
                  ["Max DD con DBC", fmt(g.max_dd_pct, 0) + "%", "neg"],
                  ["Sharpe con VNQ (mismo %)", fmt(gv.sharpe, 2), ""]];
    $("rei-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    $("rei-readout").textContent =
      `${fmt(60 - g.pct, 0)}% SPY / 40% AGG / ${fmt(g.pct, 0)}% DBC: CAGR ` +
      `${fmt(g.cagr_pct, 2)}%, vol ${fmt(g.vol_pct, 1)}%, Sharpe ${fmt(g.sharpe, 2)}, ` +
      `DD ${fmt(g.max_dd_pct, 1)}% (60/40 base: ${fmt(reiBase.cagr_pct, 2)}% / ` +
      `${fmt(reiBase.sharpe, 2)} / ${fmt(reiBase.max_dd_pct, 1)}%). Con VNQ en vez de DBC: ` +
      `CAGR ${fmt(gv.cagr_pct, 2)}%, Sharpe ${fmt(gv.sharpe, 2)}.`;
    return g;
  }
  $("rei-dbc").addEventListener("input", renderReiGrid);
  $("rei-controls").addEventListener("submit", e => e.preventDefault());
  renderReiGrid();
  $("rei-note").textContent = `${REI.meta.common_start} → ${REI.meta.cutoff} · rebalanceo anual`;
  const reiChart = makeChart($("rei-chart"), $("rei-tip"), $("rei-chart-readout"), () => {
    const series = [];
    if ($("rei-show-base").checked) series.push({ label: "60/40", color: "#8c2f1b", width: 2,
      data: REI.series.base6040, fmt: v => fmt(v, 2) + "×" });
    if ($("rei-show-reit").checked) series.push({ label: "+10% VNQ", color: "#14532d", width: 2,
      data: REI.series.reit10, fmt: v => fmt(v, 2) + "×" });
    if ($("rei-show-dbc").checked) series.push({ label: "+10% DBC", color: "#b07d2b", width: 2,
      data: REI.series.dbc10, fmt: v => fmt(v, 2) + "×" });
    if ($("rei-show-both").checked) series.push({ label: "+10/10", color: "#3d5a80", width: 1.8,
      dash: [5, 4], data: REI.series.both10, fmt: v => fmt(v, 2) + "×" });
    return { dates: REI.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  ["rei-show-base", "rei-show-reit", "rei-show-dbc", "rei-show-both"].forEach(id =>
    $(id).addEventListener("change", () => reiChart.draw()));
  reiChart.draw();
  $("rei-caption").textContent =
    `Periodo común ${REI.meta.common_start} → ${REI.meta.cutoff}, rebalanceo anual, coste 10 pb.`;
  $("rei-table").querySelector("tbody").innerHTML = REI.rows.map(r =>
    `<tr${r.key === "base6040" ? ' class="hl"' : ""}><td>${r.label}</td>` +
    `<td>${fmt(r.final_multiple, 2)}×</td><td>${fmt(r.cagr_pct, 2)}%</td>` +
    `<td>${fmt(r.vol_pct, 1)}%</td><td>${fmt(r.sharpe, 2)}</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${fmt(r.turnover_per_year, 2)}×</td></tr>`).join("");
  $("rei-solo-table").querySelector("tbody").innerHTML = REI.solo.map(r =>
    `<tr><td>${r.label}</td><td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct, 1)}%</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${r.beta_vs_spy == null ? "—" : fmt(r.beta_vs_spy, 2)}</td>` +
    `<td>${r.corr_vs_spy == null ? "—" : fmt(r.corr_vs_spy, 2)}</td>` +
    `<td>${fmt(r.corr_vs_agg, 2)}</td></tr>`).join("");
  $("rei-window-table").querySelector("tbody").innerHTML = REI.windows.map(w =>
    `<tr><td>${w.window}</td>` + ["SPY", "AGG", "VNQ", "DBC"].map(t =>
      `<td class="${w[t] < 0 ? "neg" : "pos"}">${signed(w[t], 1)}%</td>`).join("") + `</tr>`
  ).join("");
  $("rei-facts").textContent =
    `En la GFC VNQ cayó ${signed(gfc.VNQ, 0)}% (SPY ${signed(gfc.SPY, 0)}%, AGG ` +
    `${signed(gfc.AGG, 0)}%): el «activo real» cotizado no cubrió nada. DBC sí amortiguó ` +
    `en 2021–2022 (${signed(infl.DBC, 0)}% contra AGG ${signed(infl.AGG, 0)}%), que es su ` +
    `único trabajo claro: inflación de oferta. Correlación rodante 3a con SPY: VNQ mediana ` +
    `${fmt(REI.rolling_corr_3y.VNQ.median, 2)} (hoy ${fmt(REI.rolling_corr_3y.VNQ.current, 2)}), ` +
    `DBC mediana ${fmt(REI.rolling_corr_3y.DBC.median, 2)} (hoy ` +
    `${fmt(REI.rolling_corr_3y.DBC.current, 2)}). Correlación baja con retorno bajo no es ` +
    `diversificación, es lastre con buena prensa. Código: risk/reit_commodity.py.`;

  /* ================= XXX. Convertibles y preferentes ================= */
  const conBase = row(CON.rows, "key", "base6040");
  const longGfc = CON.long_windows[0];
  $("con-intro").innerHTML =
    `El híbrido promete cupón de bono y subida de acción; cobra en estrés. Desde ` +
    `${CON.meta.common_start} (CWB en Yahoo no va más atrás: el periodo común se pierde el ` +
    `valle de la GFC, declarado) CWB hizo <strong>${fmt(cwb.final_multiple, 2)}×, CAGR ` +
    `${fmt(cwb.cagr_pct, 2)}%, vol ${fmt(cwb.vol_pct, 1)}%, DD ${fmt(cwb.max_dd_pct, 0)}%</strong> ` +
    `con beta ${fmt(cwb.beta_vs_spy, 2)} y captura alcista/bajista mensual ` +
    `${fmt(cwb.up_capture_pct, 0)}%/${fmt(cwb.down_capture_pct, 0)}%: simétrica, no convexa ` +
    `gratis. PFF: ${fmt(pff.final_multiple, 2)}×, CAGR ${fmt(pff.cagr_pct, 2)}%, DD ` +
    `${fmt(pff.max_dd_pct, 0)}%, captura ${fmt(pff.up_capture_pct, 0)}%/${fmt(pff.down_capture_pct, 0)}%. ` +
    `Contra AGG ambos ganan casi siempre a 3 años (CWB ${fmt(cwb.rolling_3y_vs_agg.win_pct, 0)}%, ` +
    `PFF ${fmt(pff.rolling_3y_vs_agg.win_pct, 0)}% de ventanas) porque son más riesgo, no ` +
    `porque sean mejor bono.`;
  function renderConGrid() {
    const pct = Number($("con-cwb").value);
    const g = CON.grid_cwb.find(x => x.cwb_pct === pct) || CON.grid_cwb[0];
    $("con-cwb-out").textContent = fmt(g.cwb_pct, 0) + "% CWB / " +
      fmt(40 - g.cwb_pct, 0) + "% AGG";
    const nums = [["CAGR cartera", fmt(g.cagr_pct, 2) + "%", ""],
                  ["Vol cartera", fmt(g.vol_pct, 1) + "%", ""],
                  ["Sharpe", fmt(g.sharpe, 2), ""],
                  ["Max DD", fmt(g.max_dd_pct, 0) + "%", "neg"]];
    $("con-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    $("con-readout").textContent =
      `60% SPY / ${fmt(40 - g.cwb_pct, 0)}% AGG / ${fmt(g.cwb_pct, 0)}% CWB: CAGR ` +
      `${fmt(g.cagr_pct, 2)}%, vol ${fmt(g.vol_pct, 1)}%, DD ${fmt(g.max_dd_pct, 1)}% ` +
      `(60/40 base: ${fmt(conBase.cagr_pct, 2)}% / ${fmt(conBase.vol_pct, 1)}% / ` +
      `${fmt(conBase.max_dd_pct, 1)}%). Subir CWB en la pata de bonos es subir beta ` +
      `disfrazada de renta fija.`;
    return g;
  }
  $("con-cwb").addEventListener("input", renderConGrid);
  $("con-controls").addEventListener("submit", e => e.preventDefault());
  renderConGrid();
  $("con-note").textContent = `${CON.meta.common_start} → ${CON.meta.cutoff} · rebalanceo anual`;
  const conChart = makeChart($("con-chart"), $("con-tip"), $("con-chart-readout"), () => {
    const series = [];
    if ($("con-show-base").checked) series.push({ label: "60/40", color: "#8c2f1b", width: 2,
      data: CON.series.base6040, fmt: v => fmt(v, 2) + "×" });
    if ($("con-show-cwb").checked) series.push({ label: "20% CWB", color: "#14532d", width: 2.2,
      data: CON.series.cwb_bond, fmt: v => fmt(v, 2) + "×" });
    if ($("con-show-pff").checked) series.push({ label: "20% PFF", color: "#b07d2b", width: 2,
      data: CON.series.pff_bond, fmt: v => fmt(v, 2) + "×" });
    if ($("con-show-spy").checked) series.push({ label: "SPY", color: "#3d5a80", width: 1.6,
      dash: [5, 4], data: CON.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: CON.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  ["con-show-base", "con-show-cwb", "con-show-pff", "con-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => conChart.draw()));
  conChart.draw();
  $("con-caption").textContent =
    `Periodo común ${CON.meta.common_start} → ${CON.meta.cutoff} (sin valle GFC para CWB). ` +
    `Captura mensual vs SPY.`;
  $("con-solo-table").querySelector("tbody").innerHTML = CON.solo.map(r =>
    `<tr><td>${r.label}</td><td>${fmt(r.final_multiple, 2)}×</td>` +
    `<td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct, 1)}%</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${r.beta_vs_spy == null ? "—" : fmt(r.beta_vs_spy, 2)}</td>` +
    `<td>${r.up_capture_pct == null ? "—" :
      fmt(r.up_capture_pct, 0) + "%/" + fmt(r.down_capture_pct, 0) + "%"}</td>` +
    `<td>${r.rolling_3y_vs_agg == null ? "—" :
      fmt(r.rolling_3y_vs_agg.win_pct, 1) + "%"}</td></tr>`).join("");
  $("con-table").querySelector("tbody").innerHTML = CON.rows.map(r =>
    `<tr${r.key === "base6040" ? ' class="hl"' : ""}><td>${r.label}</td>` +
    `<td>${fmt(r.final_multiple, 2)}×</td><td>${fmt(r.cagr_pct, 2)}%</td>` +
    `<td>${fmt(r.vol_pct, 1)}%</td><td>${fmt(r.sharpe, 2)}</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td></tr>`).join("");
  $("con-window-table").querySelector("tbody").innerHTML =
    CON.windows.map(w =>
      `<tr><td>${w.window}</td>` + ["CWB", "PFF", "SPY", "AGG", "HYG"].map(t =>
        `<td class="${w[t] < 0 ? "neg" : "pos"}">${signed(w[t], 1)}%</td>`).join("") + `</tr>`
    ).join("") +
    CON.long_windows.map(w =>
      `<tr><td>${w.window} (largo)</td><td>—</td>` +
      ["PFF", "SPY", "AGG", "HYG"].map(t =>
        `<td class="${w[t] < 0 ? "neg" : "pos"}">${signed(w[t], 1)}%</td>`).join("") + `</tr>`
    ).join("");
  $("con-facts").textContent =
    `El bloque largo desde ${CON.meta.long_start} cuenta la otra mitad: en la GFC PFF hizo ` +
    `${signed(longGfc.PFF, 0)}% (SPY ${signed(longGfc.SPY, 0)}%, AGG ${signed(longGfc.AGG, 0)}%, ` +
    `HYG ${signed(longGfc.HYG, 0)}%): la preferente fue crédito financiero en el peor ` +
    `momento. Correlación con SPY: CWB ${fmt(cwb.corr_vs_spy, 2)}, PFF ` +
    `${fmt(pff.corr_vs_spy, 2)}; con AGG: ${fmt(cwb.corr_vs_agg, 2)} y ` +
    `${fmt(pff.corr_vs_agg, 2)}. Si entra en cartera, que sea contando como riesgo de ` +
    `acción/crédito, no como bono. Código: strategies/convertible_preferred.py.`;

  /* ================= XXXI. TIPS y breakeven ================= */
  const cur = TIP.current, rvb = TIP.realized_vs_breakeven;
  const realStats = TIP.stats.DFII10, beStats = TIP.stats.T10YIE;
  const tipEtf = row(TIP.solo, "ticker", "TIP"), ief = row(TIP.solo, "ticker", "IEF");
  const inflWin = TIP.windows[2];
  $("tip-intro").innerHTML =
    `Al ${TIP.meta.asof} (FRED) el bono nominal a 10 años paga ` +
    `<strong>${fmt(cur.nominal10_pct, 2)}%</strong>, el TIPS a 10 años un rendimiento real de ` +
    `<strong>${fmt(cur.real10_pct, 2)}%</strong> y la diferencia — el breakeven — es ` +
    `<strong>${fmt(cur.breakeven10_pct, 2)}%</strong> anual (a 5 años: nominal ` +
    `${fmt(cur.nominal5_pct, 2)}%, real ${fmt(cur.real5_pct, 2)}%, breakeven ` +
    `${fmt(cur.breakeven5_pct, 2)}%). Traducción: si la inflación media de la próxima década ` +
    `supera el ${fmt(cur.breakeven10_pct, 2)}%, el TIPS gana al nominal de igual plazo; si ` +
    `queda por debajo, pierde. El real actual está en el percentil ` +
    `${fmt(realStats.percentile, 0)} desde 2003 (mediana ${fmt(realStats.median_pct, 2)}%, ` +
    `negativo el ${fmt(realStats.pct_negative, 0)}% del tiempo): hoy el mercado paga por ` +
    `encima de la inflación esperada, algo raro en la era 2010–2021.`;
  const tipNums = [
    ["Nominal 10a", fmt(cur.nominal10_pct, 2) + "%", ""],
    ["Real 10a (TIPS)", fmt(cur.real10_pct, 2) + "%", "pos"],
    ["Breakeven 10a", fmt(cur.breakeven10_pct, 2) + "%", ""],
    ["Breakeven 5a", fmt(cur.breakeven5_pct, 2) + "%", ""]];
  $("tip-numbers").innerHTML = tipNums.map(([k, v, c]) =>
    `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  function scenarioExcess(inflationPct) {
    return inflationPct - cur.breakeven10_pct;
  }
  function renderTipScenario() {
    const infl = Number($("tip-inflation").value);
    const excess = scenarioExcess(infl);
    $("tip-inflation-out").textContent = fmt(infl, 1) + "% anual";
    $("tip-readout").textContent =
      `Con inflación media del ${fmt(infl, 1)}% a 10 años, el TIPS superaría al nominal ` +
      `en aprox. ${signed(excess, 2)} pp/año (breakeven ${fmt(cur.breakeven10_pct, 2)}%). ` +
      `Aritmética sin efecto precio: si el tipo real sube, el TIPS cotizado cae aunque ` +
      `la inflación cumpla.`;
    return excess;
  }
  $("tip-inflation").addEventListener("input", renderTipScenario);
  $("tip-controls").addEventListener("submit", e => e.preventDefault());
  renderTipScenario();
  $("tip-note").textContent = `FRED mensual · corte ${TIP.meta.asof}`;
  const tipChart = makeChart($("tip-chart"), $("tip-tip"), $("tip-chart-readout"), () => {
    const series = [];
    if ($("tip-show-nominal").checked) series.push({ label: "Nominal 10a", color: "#8c2f1b",
      width: 2, data: TIP.series.nominal10, fmt: v => fmt(v, 2) + "%" });
    if ($("tip-show-real").checked) series.push({ label: "Real 10a", color: "#14532d",
      width: 2.2, data: TIP.series.real10, fmt: v => fmt(v, 2) + "%" });
    if ($("tip-show-be").checked) series.push({ label: "Breakeven 10a", color: "#b07d2b",
      width: 1.8, dash: [5, 4], data: TIP.series.breakeven10, fmt: v => fmt(v, 2) + "%" });
    return { dates: TIP.series.dates, series, zero: true,
             yFmt: v => fmt(v, 0) + "%" };
  });
  ["tip-show-nominal", "tip-show-real", "tip-show-be"].forEach(id =>
    $(id).addEventListener("change", () => tipChart.draw()));
  tipChart.draw();
  $("tip-era-caption").textContent =
    `Breakeven 10a (T10YIE, FRED) por era; mediana histórica ` +
    `${fmt(beStats.median_pct, 2)}%, rango ${fmt(beStats.min_pct, 2)}% ` +
    `(${beStats.min_date}) a ${fmt(beStats.max_pct, 2)}% (${beStats.max_date}).`;
  $("tip-era-table").querySelector("tbody").innerHTML = TIP.eras.map(e =>
    `<tr><td>${e.era}</td><td>${fmt(e.median_pct, 2)}%</td>` +
    `<td>${fmt(e.min_pct, 2)}%</td><td>${fmt(e.max_pct, 2)}%</td>` +
    `<td>${fmt(e.obs, 0)}</td></tr>`).join("");
  $("tip-etf-table").querySelector("tbody").innerHTML = TIP.solo.map(r =>
    `<tr><td>${r.ticker}</td><td>${fmt(r.final_multiple, 2)}×</td>` +
    `<td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct, 1)}%</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${r.corr_vs_spy == null ? "—" : fmt(r.corr_vs_spy, 2)}</td></tr>`).join("");
  $("tip-window-table").querySelector("tbody").innerHTML = TIP.windows.map(w =>
    `<tr><td>${w.window}</td>` + ["TIP", "IEF", "SPY"].map(t =>
      `<td class="${w[t] < 0 ? "neg" : "pos"}">${signed(w[t], 1)}%</td>`).join("") + `</tr>`
  ).join("");
  $("tip-facts").textContent =
    `¿Acertó el breakeven? En ${fmt(rvb.months, 0)} meses solapados ` +
    `(${rvb.first_end.slice(0, 7)} → ${rvb.last_end.slice(0, 7)}) la inflación realizada a ` +
    `10 años fue de media ${fmt(rvb.mean_realized_pct, 2)}% contra breakeven de hace una ` +
    `década de ${fmt(rvb.mean_breakeven_then_pct, 2)}%: error medio ` +
    `${signed(rvb.mean_error_pp, 2)} pp, pero error absoluto medio ${fmt(rvb.mae_pp, 2)} pp ` +
    `y correlación ${fmt(rvb.corr, 2)} — nivel razonable, timing pobre, como debe ser si ` +
    `mezcla prima de riesgo y liquidez. Cotizado: TIP CAGR ${fmt(tipEtf.cagr_pct, 2)}% vs ` +
    `IEF ${fmt(ief.cagr_pct, 2)}% desde ${TIP.meta.etf_start}, con DD ` +
    `${fmt(tipEtf.max_dd_pct, 0)}% vs ${fmt(ief.max_dd_pct, 0)}%; en 2021–2022 TIP ` +
    `${signed(inflWin.TIP, 0)}% contra IEF ${signed(inflWin.IEF, 0)}% (protegió del IPC, ` +
    `no de la subida del tipo real). Código: macro/tips_breakeven.py.`;

  window.FA_WAVE8 = { scenarioExcess };
})();
