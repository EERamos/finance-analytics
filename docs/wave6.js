"use strict";
/* Finance Analytics ola 6 — dividendos vs recompra (XX, datos reales),
   oro/bitcoin (XXI, datos reales), eventos FOMC (XXII, datos reales +
   fechas oficiales Fed) y tax-loss harvesting (XXIII, modelo).
   Validado en tests/validate_wave6.js. */
(function () {
  const { makeChart, fmt, pct, $ } = window.FA;
  const DIV = window.DIVIDEND_DATA, GB = window.GOLDBTC_DATA,
        FOMC = window.FOMC_DATA, TLH = window.TLH_DATA;
  if (!DIV || !GB || !FOMC || !TLH) {
    $("div-intro").textContent = "No se pudieron cargar los datos de la ola 6. " +
      "Ejecuta strategies/dividend_vs_buyback.py, " +
      "risk/gold_bitcoin_diversification.py, macro/fomc_event_study.py y " +
      "risk/tax_loss_harvesting.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);
  const row = (rows, key, val) => rows.find(r => r[key] === val);

  /* tira de edición XX–XXIII */
  const nobl = row(DIV.rows, "ticker", "NOBL"), pkw = row(DIV.rows, "ticker", "PKW"),
        spyD = row(DIV.rows, "ticker", "SPY");
  const btc5 = row(GB.rows, "key", "btc5"), spyG = row(GB.rows, "key", "spy100"),
        gold10 = row(GB.rows, "key", "gold10");
  const fomcDay = FOMC.by_offset.find(r => r.offset === 0);
  $("strip-dividendos").textContent =
    `NOBL CAGR ${fmt(nobl.cagr_pct, 1)}% · PKW ${fmt(pkw.cagr_pct, 1)}% · SPY ${fmt(spyD.cagr_pct, 1)}%`;
  $("strip-orobtc").textContent =
    `5% BTC: ${fmt(btc5.final_multiple, 1)}× vs SPY ${fmt(spyG.final_multiple, 1)}× (desde 2014)`;
  $("strip-fomc").textContent =
    `día FOMC ${signed(fomcDay.mean_pct, 2)}% media · t ${fmt(fomcDay.t_stat, 2)} · n ${FOMC.meta.events}`;
  $("strip-tlh").textContent =
    `ahorro hoy ${fmt(TLH.base.saving_now, 0)} · neto al mismo tipo ${fmt(TLH.base.net_if_same_rate, 0)} (modelo)`;

  /* ================= XX. Dividendos vs recompra ================= */
  const schd = row(DIV.rows, "ticker", "SCHD");
  const covid = DIV.windows[0], bear = DIV.windows[1];
  $("div-intro").innerHTML =
    `Dos formas de devolver caja al accionista, mismo periodo común ` +
    `(${DIV.meta.common_start} → ${DIV.meta.cutoff}, retorno total): los aristócratas ` +
    `del dividendo (NOBL) hicieron <strong>${fmt(nobl.final_multiple, 2)}×, CAGR ` +
    `${fmt(nobl.cagr_pct, 2)}%</strong> y el proxy de recompra (PKW) ` +
    `<strong>${fmt(pkw.final_multiple, 2)}×, ${fmt(pkw.cagr_pct, 2)}%</strong>, ambos ` +
    `por detrás de SPY (${fmt(spyD.final_multiple, 2)}×, ${fmt(spyD.cagr_pct, 2)}%) y de ` +
    `SCHD (${fmt(schd.final_multiple, 2)}×). En ventanas rodantes de 3 años NOBL solo ` +
    `batió a SPY el ${fmt(DIV.rolling_3y.NOBL.win_pct, 1)}% de las veces y PKW el ` +
    `${fmt(DIV.rolling_3y.PKW.win_pct, 1)}%. No es que devolver caja sea malo: es que ` +
    `seleccionar por cómo se devuelve no batió al mercado en un régimen dominado por ` +
    `pocas megacaps de crecimiento.`;
  $("div-note").textContent =
    `${DIV.meta.common_start} → ${DIV.meta.cutoff} · retorno total ajustado`;
  const divChart = makeChart($("div-chart"), $("div-tip"), $("div-readout"), () => {
    const series = [];
    if ($("div-show-nobl").checked) series.push({ label: "NOBL", color: "#14532d",
      width: 2.2, data: DIV.series.nobl, fmt: v => fmt(v, 2) + "×" });
    if ($("div-show-pkw").checked) series.push({ label: "PKW", color: "#b07d2b",
      width: 2, data: DIV.series.pkw, fmt: v => fmt(v, 2) + "×" });
    if ($("div-show-schd").checked) series.push({ label: "SCHD", color: "#3d5a80",
      width: 1.6, dash: [5, 4], data: DIV.series.schd, fmt: v => fmt(v, 2) + "×" });
    if ($("div-show-spy").checked) series.push({ label: "SPY", color: "#8c2f1b",
      width: 1.6, data: DIV.series.spy, fmt: v => fmt(v, 2) + "×" });
    return { dates: DIV.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  ["div-show-nobl", "div-show-pkw", "div-show-schd", "div-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => divChart.draw()));
  $("div-controls").addEventListener("submit", e => e.preventDefault());
  divChart.draw();
  $("div-caption").textContent =
    `Periodo común ${DIV.meta.common_start} → ${DIV.meta.cutoff} ` +
    `(${fmt(DIV.meta.sessions, 0)} sesiones). Sharpe con tasa libre de riesgo = 0.`;
  $("div-table").querySelector("tbody").innerHTML = DIV.rows.map(r =>
    `<tr${r.ticker === "SPY" ? ' class="hl"' : ""}><td>${r.label}</td>` +
    `<td>${fmt(r.final_multiple, 2)}×</td><td>${fmt(r.cagr_pct, 2)}%</td>` +
    `<td>${fmt(r.vol_pct, 1)}%</td><td>${fmt(r.sharpe, 2)}</td>` +
    `<td class="neg">${fmt(r.max_dd_pct, 1)}%</td>` +
    `<td>${r.ticker === "SPY" ? "—" : fmt(DIV.corr_vs_spy[r.ticker], 2)}</td>` +
    `<td>${r.ticker === "SPY" ? "—" : fmt(DIV.rolling_3y[r.ticker].win_pct, 1) + "%"}</td></tr>`
  ).join("");
  $("div-windows-table").querySelector("tbody").innerHTML = DIV.windows.map(w =>
    `<tr><td>${w.window}<span class="sub">${w.start} → ${w.end}</span></td>` +
    ["NOBL", "PKW", "SCHD", "SPY"].map(t =>
      `<td class="${w[t] < 0 ? "neg" : "pos"}">${signed(w[t], 1)}%</td>`).join("") +
    `</tr>`).join("");
  $("div-facts").textContent =
    `En el COVID cayeron más que SPY (NOBL ${signed(covid.NOBL, 1)}%, PKW ` +
    `${signed(covid.PKW, 1)}% vs SPY ${signed(covid.SPY, 1)}%); en 2022 amortiguaron ` +
    `(NOBL ${signed(bear.NOBL, 1)}%, PKW ${signed(bear.PKW, 1)}% vs SPY ` +
    `${signed(bear.SPY, 1)}%). Correlaciones con SPY de ` +
    `${fmt(DIV.corr_vs_spy.NOBL, 2)}–${fmt(DIV.corr_vs_spy.PKW, 2)}: no diversifican, ` +
    `inclinan. Sin 2008 (NOBL nace en 2013 en los datos) y PKW es proxy cotizado, ` +
    `no buyback yield contable. Código: strategies/dividend_vs_buyback.py.`;

  /* ================= XXI. Oro y bitcoin ================= */
  const soloBtc = GB.solo["BTC-USD"], soloGold = GB.solo["GLD"];
  const goldLong20 = GB.gold_long[2], goldLongSpy = GB.gold_long[0];
  $("gb-intro").innerHTML =
    `Desde que BTC existe en Yahoo (${GB.meta.common_start} → ${GB.meta.cutoff}), ` +
    `añadir 5% de BTC rebalanceado cada año a SPY convirtió ` +
    `<strong>${fmt(spyG.final_multiple, 2)}× en ${fmt(btc5.final_multiple, 2)}×</strong> ` +
    `(CAGR ${fmt(btc5.cagr_pct, 2)}% vs ${fmt(spyG.cagr_pct, 2)}%) con drawdown parecido ` +
    `(${fmt(btc5.max_dd_pct, 1)}% vs ${fmt(spyG.max_dd_pct, 1)}%). Suena a diversificación ` +
    `gratis hasta que miras el motor: BTC solo hizo ${fmt(soloBtc.final_multiple, 0)}× ` +
    `con drawdown ${fmt(soloBtc.max_dd_pct, 0)}% y peor día ${fmt(soloBtc.worst_day_pct, 1)}%. ` +
    `El oro hizo lo contrario: 10% recortó vol y drawdown ` +
    `(${fmt(gold10.vol_pct, 1)}% y ${fmt(gold10.max_dd_pct, 1)}% vs ` +
    `${fmt(spyG.vol_pct, 1)}% y ${fmt(spyG.max_dd_pct, 1)}%) a cambio de un poco de CAGR. ` +
    `Uno añade un motor, el otro un amortiguador.`;
  $("gb-note").textContent =
    `${GB.meta.common_start} → ${GB.meta.cutoff} · rebalanceo anual · coste ${GB.meta.cost_bp} pb`;
  function renderGb() {
    const w = Number($("gb-btc").value);
    const g = GB.btc_grid.find(x => x.btc_pct === w);
    $("gb-btc-out").textContent = w + "% BTC";
    const nums = [
      ["Múltiplo final", fmt(g.final_multiple, 2) + "×", "pos"],
      ["CAGR", fmt(g.cagr_pct, 2) + "%", ""],
      ["Volatilidad / Sharpe", fmt(g.vol_pct, 1) + "% · " + fmt(g.sharpe, 2), ""],
      ["Max drawdown", fmt(g.max_dd_pct, 1) + "%", "neg"]];
    $("gb-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    $("gb-readout").textContent =
      `${100 - w}% SPY + ${w}% BTC rebalanceado cada año: ${fmt(g.final_multiple, 2)}×, ` +
      `CAGR ${fmt(g.cagr_pct, 2)}%, vol ${fmt(g.vol_pct, 1)}%, Sharpe ${fmt(g.sharpe, 2)}, ` +
      `max DD ${fmt(g.max_dd_pct, 1)}% (${GB.meta.common_start} → ${GB.meta.cutoff}). ` +
      `El deslizador recorre una rejilla precalculada, no un pronóstico.`;
    return g;
  }
  const gbChart = makeChart($("gb-chart"), $("gb-tip"), $("gb-readout"), () => {
    const series = [
      { label: "95/5 BTC", color: "#b07d2b", width: 2.2,
        data: GB.series.btc5, fmt: v => fmt(v, 2) + "×" },
      { label: "90/10 BTC", color: "#8c2f1b", width: 1.4, dash: [2, 3],
        data: GB.series.btc10, fmt: v => fmt(v, 2) + "×" }];
    if ($("gb-show-gold").checked) series.push({ label: "90/10 oro", color: "#14532d",
      width: 1.8, data: GB.series.gold10, fmt: v => fmt(v, 2) + "×" });
    if ($("gb-show-mix").checked) series.push({ label: "90/5/5", color: "#3d5a80",
      width: 1.6, dash: [5, 4], data: GB.series.mix, fmt: v => fmt(v, 2) + "×" });
    if ($("gb-show-spy").checked) series.push({ label: "SPY", color: "#7a7f72",
      width: 1.6, data: GB.series.spy100, fmt: v => fmt(v, 2) + "×" });
    return { dates: GB.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  $("gb-btc").addEventListener("input", renderGb);
  ["gb-show-gold", "gb-show-mix", "gb-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => gbChart.draw()));
  $("gb-controls").addEventListener("submit", e => e.preventDefault());
  renderGb(); gbChart.draw();
  const gbRow = r =>
    `<tr><td>${r.label}</td><td>${fmt(r.final_multiple, 2)}×</td>` +
    `<td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct, 1)}%</td>` +
    `<td>${fmt(r.sharpe, 2)}</td><td class="neg">${fmt(r.max_dd_pct, 1)}%</td></tr>`;
  $("gb-caption").textContent =
    `${GB.meta.common_start} → ${GB.meta.cutoff}, rebalanceo anual, coste ${GB.meta.cost_bp} pb.`;
  $("gb-table").querySelector("tbody").innerHTML = GB.rows.map(gbRow).join("");
  $("gb-gold-caption").textContent =
    `${GB.gold_long[0].start} → ${GB.gold_long[0].end} (incluye 2008).`;
  $("gb-gold-table").querySelector("tbody").innerHTML = GB.gold_long.map(gbRow).join("");
  const gbCovid = GB.windows[0], gbBear = GB.windows[1];
  $("gb-facts").textContent =
    `Correlación diaria vs SPY: oro ${fmt(GB.corr_vs_spy.GLD, 2)}, BTC ` +
    `${fmt(GB.corr_vs_spy["BTC-USD"], 2)}. En el COVID: SPY ${signed(gbCovid.SPY, 1)}%, ` +
    `oro ${signed(gbCovid.GLD, 1)}%, BTC ${signed(gbCovid["BTC-USD"], 1)}%; en 2022: ` +
    `SPY ${signed(gbBear.SPY, 1)}%, oro ${signed(gbBear.GLD, 1)}%, BTC ` +
    `${signed(gbBear["BTC-USD"], 1)}%. En historia larga, 20% oro: CAGR ` +
    `${fmt(goldLong20.cagr_pct, 2)}% vs ${fmt(goldLongSpy.cagr_pct, 2)}% y drawdown ` +
    `${fmt(goldLong20.max_dd_pct, 1)}% vs ${fmt(goldLongSpy.max_dd_pct, 1)}%. ` +
    `BTC muestreado en sesiones SPY; sin custodia, spreads ni impuestos. ` +
    `Código: risk/gold_bitcoin_diversification.py.`;

  /* ================= XXII. Eventos FOMC ================= */
  const pre = FOMC.by_offset.find(r => r.offset === -1);
  const maxT = Math.max(...FOMC.by_offset.map(r => Math.abs(r.t_stat)));
  $("fomc-intro").innerHTML =
    `Con ${FOMC.meta.events} decisiones programadas (${FOMC.meta.first_event} → ` +
    `${FOMC.meta.last_event}, fechas del calendario oficial de la Fed), el día FOMC ` +
    `SPY rindió de media <strong>${signed(fomcDay.mean_pct, 3)}%</strong> ` +
    `(t = ${fmt(fomcDay.t_stat, 2)}, positivo el ${fmt(fomcDay.positive_pct, 1)}% de las ` +
    `veces), frente a ${signed(FOMC.non_fomc.mean_pct, 3)}% en días normales. El día ` +
    `previo: ${signed(pre.mean_pct, 3)}% (t = ${fmt(pre.t_stat, 2)}). Ningún offset de ` +
    `−5 a +5 supera |t| = ${fmt(maxT, 2)}: en esta muestra no hay deriva que cobrar. ` +
    `Lo que sí hay es más volatilidad el día de la decisión (desv. ` +
    `${fmt(fomcDay.std_pct, 2)}% vs ${fmt(FOMC.non_fomc.std_pct, 2)}% normal).`;
  $("fomc-note").textContent =
    `n = ${FOMC.meta.events} eventos · media en % · borde = día de decisión`;
  const maxAbs = Math.max(...FOMC.by_offset.map(r => Math.abs(r.mean_pct)), 0.01);
  $("fomc-bars").innerHTML = FOMC.by_offset.map(r => {
    const h = Math.max(4, Math.round(Math.abs(r.mean_pct) / maxAbs * 110));
    const lab = r.offset === 0 ? "FOMC" : (r.offset > 0 ? "+" + r.offset : "" + r.offset);
    return `<div class="fomc-bar${r.mean_pct < 0 ? " neg" : ""}` +
      `${r.offset === 0 ? " day0" : ""}">` +
      `<span class="val">${signed(r.mean_pct, 2)}</span>` +
      `<span class="bar" style="height:${h}px"></span><span>${lab}</span></div>`;
  }).join("");
  $("fomc-readout").textContent =
    `Acumulado medio −5..+5: ${signed(FOMC.cumulative_mean[10].cum_pct, 2)}% en 11 sesiones, ` +
    `compatible con la deriva normal del mercado en el periodo. Sin costes ni slippage: ` +
    `operar la ventana pagaría peaje por una media indistinguible de cero.`;
  $("fomc-caption").textContent =
    `SPY, ${FOMC.meta.events} eventos; t de una muestra sobre la media.`;
  $("fomc-table").querySelector("tbody").innerHTML = FOMC.by_offset.map(r =>
    `<tr${r.offset === 0 ? ' class="hl"' : ""}><td>${r.offset === 0 ? "0 · FOMC" : signed(r.offset, 0)}</td>` +
    `<td class="${r.mean_pct < 0 ? "neg" : "pos"}">${signed(r.mean_pct, 3)}%</td>` +
    `<td>${signed(r.median_pct, 3)}%</td><td>${fmt(r.std_pct, 2)}%</td>` +
    `<td>${fmt(r.t_stat, 2)}</td><td>${fmt(r.positive_pct, 1)}%</td></tr>`).join("");
  $("fomc-year-table").querySelector("tbody").innerHTML = FOMC.by_year.map(r =>
    `<tr><td>${r.year}</td><td>${r.n}</td>` +
    `<td class="${r.fomc_day_mean_pct < 0 ? "neg" : "pos"}">${signed(r.fomc_day_mean_pct, 3)}%</td>` +
    `<td>${fmt(r.positive_pct, 1)}%</td></tr>`).join("");
  $("fomc-events-table").querySelector("tbody").innerHTML = FOMC.events_list.map(e =>
    `<tr><td>${e.date}</td><td>${signed(e.spy_pre_pct, 2)}%</td>` +
    `<td class="${e.spy_day_pct < 0 ? "neg" : "pos"}">${signed(e.spy_day_pct, 2)}%</td>` +
    `<td>${signed(e.spy_post5_pct, 2)}%</td>` +
    `<td>${e.vix_day_change == null ? "—" : signed(e.vix_day_change, 2)}</td></tr>`).join("");
  const worst = FOMC.events_list.reduce((a, b) => b.spy_day_pct < a.spy_day_pct ? b : a);
  const best = FOMC.events_list.reduce((a, b) => b.spy_day_pct > a.spy_day_pct ? b : a);
  $("fomc-facts").textContent =
    `Extremos del día FOMC: ${signed(best.spy_day_pct, 2)}% (${best.date}) y ` +
    `${signed(worst.spy_day_pct, 2)}% (${worst.date}). La media esconde la dispersión: ` +
    `desv. ${fmt(fomcDay.std_pct, 2)}% en un día. 2020 fuera (emergencias), diciembre ` +
    `2026 fuera (ventana incompleta al corte ${FOMC.meta.cutoff}). ` +
    `Código: macro/fomc_event_study.py.`;

  /* ================= XXIII. Tax-loss harvesting (modelo) ================= */
  function harvest(loss, gain, ratePct, ordinaryLimit) {
    const rate = ratePct / 100;
    const offsetGain = Math.min(loss, gain);
    const offsetOrdinary = Math.min(loss - offsetGain, ordinaryLimit);
    const carried = loss - offsetGain - offsetOrdinary;
    const savingNow = (offsetGain + offsetOrdinary) * rate;
    const futureCost = Math.max(loss - carried, 0) * rate;
    return { offset_gain: offsetGain, offset_ordinary: offsetOrdinary,
             carried_forward: carried, saving_now: savingNow,
             future_cost_if_recovers: futureCost,
             net_if_same_rate: savingNow - futureCost };
  }
  $("tlh-intro").innerHTML =
    `<strong>Modelo aritmético etiquetado</strong> (sin datos de mercado ni de nadie): ` +
    `con una pérdida cosechable de ${fmt(TLH.base.loss, 0)}, una ganancia de ` +
    `${fmt(TLH.base.gain, 0)} y un tipo genérico del ${fmt(TLH.base.rate_pct, 0)}%, el ` +
    `ahorro hoy es <strong>${fmt(TLH.base.saving_now, 0)}</strong> y quedan ` +
    `${fmt(TLH.base.carried_forward, 0)} de pérdida arrastrada. Pero la base del ` +
    `sustituto baja en la pérdida: si recupera y vendes al mismo tipo, el coste ` +
    `futuro es ${fmt(TLH.base.future_cost_if_recovers, 0)} y el neto, ` +
    `${fmt(TLH.base.net_if_same_rate, 0)}. El valor real es diferir (y, si acaso, ` +
    `compensar hoy a un tipo mayor que el de mañana).`;
  function renderTlh() {
    const loss = Number($("tlh-loss").value), gain = Number($("tlh-gain").value),
          rate = Number($("tlh-rate").value), limit = Number($("tlh-limit").value);
    $("tlh-loss-out").textContent = fmt(loss, 0);
    $("tlh-gain-out").textContent = fmt(gain, 0);
    $("tlh-rate-out").textContent = rate + "%";
    $("tlh-limit-out").textContent = fmt(limit, 0);
    const r = harvest(loss, gain, rate, limit);
    const nums = [
      ["Ahorro hoy", fmt(r.saving_now, 0), "pos"],
      ["Pérdida arrastrada", fmt(r.carried_forward, 0), ""],
      ["Coste futuro si recupera", fmt(r.future_cost_if_recovers, 0), "neg"],
      ["Neto al mismo tipo", fmt(r.net_if_same_rate, 0), ""]];
    $("tlh-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    $("tlh-readout").textContent =
      `Compensa ${fmt(r.offset_gain, 0)} de ganancia + ${fmt(r.offset_ordinary, 0)} ` +
      `contra ingreso ordinario (límite ${fmt(limit, 0)}); arrastra ` +
      `${fmt(r.carried_forward, 0)}. Ahorro hoy ${fmt(r.saving_now, 0)} al ${rate}%; ` +
      `si el sustituto recupera todo y vendes al mismo tipo, devuelves ` +
      `${fmt(r.future_cost_if_recovers, 0)}.`;
    return r;
  }
  ["tlh-loss", "tlh-gain", "tlh-rate", "tlh-limit"].forEach(id =>
    $(id).addEventListener("input", renderTlh));
  $("tlh-controls").addEventListener("submit", e => e.preventDefault());
  renderTlh();
  $("tlh-facts").textContent =
    `Cuándo sí crea valor: compensar ganancias a tipo alto hoy y realizar la ganancia ` +
    `del sustituto a tipo menor (o nunca, según reglas de herencia/step-up donde ` +
    `apliquen), usar el arrastre contra ganancias futuras, o el simple valor temporal ` +
    `de pagar después. Cuándo lo destruye: wash sale que anula la pérdida, sustituto ` +
    `que se desvía del original, o cosechar sin ganancia que compensar y olvidar el ` +
    `arrastre. No es asesoramiento fiscal. Código: risk/tax_loss_harvesting.py.`;

  window.FA_WAVE6 = { harvest };
})();
