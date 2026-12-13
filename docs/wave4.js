"use strict";
/* Finance Analytics ola 4 — volatility targeting (XIII, datos reales),
   griegas Black-Scholes (XIV, modelo) y concentración (XV, pesos del
   lector). Validado contra Python en tests/validate_wave4.js. */
(function () {
  const { makeChart, fmt, pct, $ } = window.FA;
  const VT = window.VOLTARGET_DATA, GK = window.GREEKS_DATA,
        CN = window.CONCENTRATION_DATA;
  if (!VT || !GK || !CN) {
    $("vt-intro").textContent = "No se pudieron cargar los datos de la ola 4. " +
      "Ejecuta python risk/vol_targeting.py, risk/options_greeks.py y risk/concentration.py.";
    return;
  }

  /* ================= XIII. Volatility targeting ================= */
  const row = (ticker, target) => VT.assets[ticker].rows.find(
    r => r.target_vol_pct === target);
  const spyBh = row("SPY", null), spy15 = row("SPY", 15), spy10 = row("SPY", 10);
  const soxBh = row("SOXL", null), sox50 = row("SOXL", 50), sox30 = row("SOXL", 30);
  $("vt-intro").innerHTML =
    `En vez de decidir dentro/fuera, ajustar <em>cuánto</em>: peso = objetivo de ` +
    `volatilidad ÷ volatilidad realizada reciente, con tope 1 (sin apalancar). ` +
    `En SPY (${spyBh.start} → ${VT.meta.cutoff}) apuntar a 15% recortó el peor ` +
    `drawdown de <strong>${fmt(spyBh.max_drawdown_pct)}% a ${fmt(spy15.max_drawdown_pct)}%</strong> ` +
    `y la vol realizada a ${fmt(spy15.vol_pct)}%, pero el múltiplo cayó de ` +
    `${fmt(spyBh.final_multiple, 1)}× a ${fmt(spy15.final_multiple, 1)}×: el freno ` +
    `también frena las subidas. El Sharpe mejoró poco (${fmt(spyBh.sharpe, 2)} → ` +
    `${fmt(spy15.sharpe, 2)}; a objetivo 10%, ${fmt(spy10.sharpe, 2)} con drawdown ` +
    `${fmt(spy10.max_drawdown_pct)}%). En SOXL (${soxBh.start} → ${VT.meta.cutoff}) ` +
    `la historia es otra: objetivo 50% dio <strong>${fmt(sox50.final_multiple, 1)}× ` +
    `frente a ${fmt(soxBh.final_multiple, 1)}×</strong> de buy &amp; hold, con drawdown ` +
    `${fmt(sox50.max_drawdown_pct)}% vs ${fmt(soxBh.max_drawdown_pct)}% y peso medio ` +
    `${fmt(sox50.mean_weight, 2)} — en un activo con vol de ${fmt(soxBh.vol_pct, 0)}%, ` +
    `recortar exposición en las tormentas evitó parte del decay. A objetivo 30% el ` +
    `drawdown bajó a ${fmt(sox30.max_drawdown_pct)}% con ${fmt(sox30.final_multiple, 1)}×. ` +
    `Mismo mecanismo, dos veredictos: depende del activo y del régimen, no es magia.`;
  $("vt-facts").textContent =
    `Regla: ${VT.meta.rule}. RV de ${VT.meta.rv_window_sessions} sesiones (retornos log, ` +
    `anualizada √252), rezagada un día: sin look-ahead. Coste ${VT.meta.cost_bp_on_weight_change} pb ` +
    `sobre |Δpeso|; buy & hold paga un coste inicial equivalente. SPY desde ${spyBh.start} ` +
    `(primera sesión con RV válida); SOXL desde ${soxBh.start} con RV calentada con precios ` +
    `previos. Objetivos fijados a priori y rejilla completa en la tabla. Fuente: ${VT.meta.source}. ` +
    `Código: risk/vol_targeting.py.`;

  const vtState = { ticker: "SOXL" };
  const vtSeg = $("vt-seg");
  ["SPY", "SOXL"].forEach(t => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = t === "SPY" ? "SPY (índice)" : "SOXL (3x)";
    b.setAttribute("aria-pressed", String(t === vtState.ticker));
    b.addEventListener("click", () => {
      vtState.ticker = t;
      vtSeg.querySelectorAll("button").forEach(x =>
        x.setAttribute("aria-pressed", String(x === b)));
      renderVt();
    });
    vtSeg.appendChild(b);
  });

  const vtChart = makeChart($("vt-chart"), $("vt-tip"), $("vt-readout"), () => {
    const w = VT.weekly_series[vtState.ticker];
    return { dates: w.dates, log: true, yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×",
      series: [
        { label: "Vol target " + fmt(w.mid_target_pct, 0) + "%", color: "#14532d",
          width: 2.4, data: w.vol_target_mid, fmt: v => fmt(v, 2) + "×" },
        { label: "Buy & hold", color: "#8c2f1b", width: 1.5, dash: [5, 4],
          data: w.buy_hold, fmt: v => fmt(v, 2) + "×" }] };
  });
  const vtWeight = makeChart($("vt-weight-chart"), $("vt-weight-tip"),
    $("vt-weight-readout"), () => {
      const w = VT.weekly_series[vtState.ticker];
      return { dates: w.weight_dates, log: false, yFmt: v => fmt(v, 1),
        series: [{ label: "Peso " + vtState.ticker, color: "#14532d", width: 1.8,
                   data: w.weight_mid, fmt: v => fmt(v, 2) }] };
    });

  function renderVt() {
    const t = vtState.ticker, rows = VT.assets[t].rows;
    $("vt-note").textContent =
      `${t} · ${rows[0].start} → ${rows[0].end} · escala log · serie semanal`;
    $("vt-caption").textContent =
      `${t}: buy & hold frente a objetivos de volatilidad (coste ${VT.meta.cost_bp_on_weight_change} pb sobre cambios de peso, efectivo al 0%)`;
    $("vt-table").querySelector("tbody").innerHTML = rows.map(r =>
      `<tr${r.target_vol_pct === VT.weekly_series[t].mid_target_pct ? ' class="hl"' : ""}>` +
      `<td>${r.target_vol_pct === null ? "Buy & hold" :
             "Objetivo " + fmt(r.target_vol_pct, 0) + "%"}</td>` +
      `<td>${fmt(r.final_multiple, 2)}×</td><td>${fmt(r.cagr_pct, 2)}%</td>` +
      `<td>${fmt(r.vol_pct)}%</td><td>${fmt(r.sharpe, 2)}</td>` +
      `<td class="neg">${fmt(r.max_drawdown_pct)}%</td>` +
      `<td>${fmt(r.mean_weight, 2)}</td><td>${fmt(r.turnover_per_year, 1)}×</td></tr>`
    ).join("");
    vtChart.reset(); vtWeight.reset();
  }
  $("vt-controls").addEventListener("submit", e => e.preventDefault());
  renderVt();

  /* ================= XIV. Griegas Black-Scholes ================= */
  function ncdf(x) {  // Abramowitz-Stegun 7.1.26 vía erf aprox. de alta precisión
    const t = 1 / (1 + 0.2316419 * Math.abs(x));
    const poly = t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 +
                 t * (-1.821255978 + t * 1.330274429))));
    const p = 1 - Math.exp(-0.5 * x * x) / Math.sqrt(2 * Math.PI) * poly;
    return x >= 0 ? p : 1 - p;
  }
  const npdf = x => Math.exp(-0.5 * x * x) / Math.sqrt(2 * Math.PI);
  function blackScholes(S, K, years, vol, rate, kind) {
    if (years <= 0 || vol <= 0) {
      const intrinsic = kind === "call" ? Math.max(S - K, 0) : Math.max(K - S, 0);
      const delta = kind === "call" ? (S > K ? 1 : 0) : (S < K ? -1 : 0);
      return { price: intrinsic, delta, gamma: 0, theta_per_day: 0,
               vega_per_pp: 0, rho_per_pp: 0 };
    }
    const sq = vol * Math.sqrt(years);
    const d1 = (Math.log(S / K) + (rate + 0.5 * vol * vol) * years) / sq;
    const d2 = d1 - sq, disc = Math.exp(-rate * years);
    let price, delta, theta, rho;
    if (kind === "call") {
      price = S * ncdf(d1) - K * disc * ncdf(d2); delta = ncdf(d1);
      theta = (-S * npdf(d1) * vol / (2 * Math.sqrt(years)) -
               rate * K * disc * ncdf(d2)) / 365;
      rho = K * years * disc * ncdf(d2) / 100;
    } else {
      price = K * disc * ncdf(-d2) - S * ncdf(-d1); delta = ncdf(d1) - 1;
      theta = (-S * npdf(d1) * vol / (2 * Math.sqrt(years)) +
               rate * K * disc * ncdf(-d2)) / 365;
      rho = -K * years * disc * ncdf(-d2) / 100;
    }
    return { price, delta, gamma: npdf(d1) / (S * sq),
             theta_per_day: theta,
             vega_per_pp: S * npdf(d1) * Math.sqrt(years) / 100,
             rho_per_pp: rho };
  }

  const dflt = GK.defaults, ref = GK.reference_at_defaults;
  $("greeks-intro").innerHTML =
    `El payoff de la sección XI es solo el final; antes del vencimiento la opción ` +
    `tiene precio y sensibilidades. Con S=K=${fmt(dflt.spot, 0)}, ${dflt.days} días, ` +
    `σ=${fmt(dflt.vol_pct, 0)}% y tasa ${fmt(dflt.rate_pct, 0)}%, el modelo valora la ` +
    `call en <strong>${fmt(ref.call.price, 2)}</strong> (delta ${fmt(ref.call.delta, 2)}, ` +
    `theta ${fmt(ref.call.theta_per_day, 3)}/día, vega ${fmt(ref.call.vega_per_pp, 2)} por ` +
    `punto de vol) y la put en <strong>${fmt(ref.put.price, 2)}</strong>. La diferencia ` +
    `call−put (${fmt(ref.call.price - ref.put.price, 2)}) es la paridad put-call: ` +
    `S − K·e<sup>−rT</sup>. Mueve los controles y mira qué griega manda en cada zona.`;
  $("greeks-facts").textContent =
    `Modelo: ${GK.meta.kind}. Theta ${GK.meta.theta}; vega ${GK.meta.vega}; rho ${GK.meta.rho}. ` +
    `JS validado contra risk/options_greeks.py en ${GK.scenarios.length} escenarios × call/put ` +
    `(tests/validate_wave4.js). Sin dividendos ni ejercicio anticipado: en opciones reales ` +
    `americanas con dividendos el precio se desvía del modelo.`;

  const gkState = { kind: "call" };
  const gkSeg = $("greeks-seg");
  [["call", "Call"], ["put", "Put"]].forEach(([v, lab]) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = lab;
    b.setAttribute("aria-pressed", String(v === gkState.kind));
    b.addEventListener("click", () => {
      gkState.kind = v;
      gkSeg.querySelectorAll("button").forEach(x =>
        x.setAttribute("aria-pressed", String(x === b)));
      renderGreeks();
    });
    gkSeg.appendChild(b);
  });
  $("gk-spot").value = dflt.spot; $("gk-strike").value = dflt.strike;
  $("gk-days").value = dflt.days; $("gk-vol").value = dflt.vol_pct;
  $("gk-rate").value = dflt.rate_pct;

  function drawGreeks(S, K, years, vol, rate, kind, cur) {
    const canvas = $("greeks-chart");
    const dpr = window.devicePixelRatio || 1;
    const W = canvas.clientWidth, H = canvas.clientHeight;
    if (!W || !H) return;
    canvas.width = W * dpr; canvas.height = H * dpr;
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const padL = 58, padR = 14, padT = 16, padB = 32;
    const iw = W - padL - padR, ih = H - padT - padB;
    const xlo = 60, xhi = 140, pts = [];
    let yhi = 0;
    for (let x = xlo; x <= xhi; x += 1) {
      const g = blackScholes(x, K, years, vol, rate, kind);
      pts.push([x, g.price, g.delta]); yhi = Math.max(yhi, g.price);
    }
    yhi *= 1.12;
    const X = v => padL + iw * (v - xlo) / (xhi - xlo);
    const Y = v => padT + ih * (1 - v / yhi);
    ctx.font = "11.5px 'IBM Plex Mono', monospace";
    for (let g = 0; g <= 4; g++) {
      const t = yhi * g / 4, y = padT + ih * (1 - g / 4);
      ctx.strokeStyle = "#ddd3b8"; ctx.beginPath();
      ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.fillStyle = "#3d4238"; ctx.textAlign = "right";
      ctx.fillText(fmt(t, 0), padL - 8, y + 4);
    }
    [60, 80, 100, 120, 140].forEach(v => {
      ctx.fillStyle = "#3d4238"; ctx.textAlign = "center";
      ctx.fillText(String(v), X(v), H - 10);
    });
    // delta reescalada: -1..1 -> 0..yhi (etiquetado en el figcaption)
    ctx.beginPath(); ctx.strokeStyle = "#8c2f1b"; ctx.lineWidth = 1.6;
    ctx.setLineDash([5, 4]);
    pts.forEach((p, i) => {
      const y = Y((p[2] + 1) / 2 * yhi);
      i ? ctx.lineTo(X(p[0]), y) : ctx.moveTo(X(p[0]), y);
    });
    ctx.stroke(); ctx.setLineDash([]);
    ctx.beginPath(); ctx.strokeStyle = "#14532d"; ctx.lineWidth = 2.6;
    pts.forEach((p, i) => i ? ctx.lineTo(X(p[0]), Y(p[1]))
                            : ctx.moveTo(X(p[0]), Y(p[1])));
    ctx.stroke();
    ctx.beginPath(); ctx.fillStyle = "#8c2f1b";
    ctx.arc(X(S), Y(cur.price), 5.5, 0, 7); ctx.fill();
    ctx.strokeStyle = "#f3eee1"; ctx.lineWidth = 2; ctx.stroke();
    ctx.fillStyle = "#14532d"; ctx.textAlign = "left";
    ctx.font = "bold 12px 'IBM Plex Mono', monospace";
    ctx.fillText("precio", padL + 6, padT + 12);
    ctx.fillStyle = "#8c2f1b";
    ctx.fillText("delta (reescalada)", padL + 70, padT + 12);
  }

  function renderGreeks() {
    const S = +$("gk-spot").value, K = +$("gk-strike").value,
          days = +$("gk-days").value, vol = +$("gk-vol").value / 100,
          rate = +$("gk-rate").value / 100, kind = gkState.kind;
    $("gk-spot-out").textContent = fmt(S, 0);
    $("gk-strike-out").textContent = fmt(K, 0);
    $("gk-days-out").textContent = fmt(days, 0);
    $("gk-vol-out").textContent = fmt(vol * 100, 0) + "%";
    $("gk-rate-out").textContent = fmt(rate * 100, 2) + "%";
    const g = blackScholes(S, K, days / 365, vol, rate, kind);
    const nums = [
      ["Precio teórico", fmt(g.price, 2), "pos"],
      ["Delta", fmt(g.delta, 3), ""],
      ["Gamma", fmt(g.gamma, 4), ""],
      ["Theta / día", fmt(g.theta_per_day, 3), "neg"],
      ["Vega / +1 pp σ", fmt(g.vega_per_pp, 3), ""],
      ["Rho / +1 pp tasa", fmt(g.rho_per_pp, 3), ""]];
    $("greeks-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    const money = Math.abs(S - K) < 1 ? "at-the-money" :
      (kind === "call" ? S > K : S < K) ? "in-the-money" : "out-of-the-money";
    $("greeks-readout").textContent =
      `${kind === "call" ? "Call" : "Put"} ${money}: si S sube 1, la opción se mueve ` +
      `≈${fmt(g.delta, 2)} (delta) y la delta pasa a ≈${fmt(g.delta + g.gamma, 2)} (gamma). ` +
      `Cada día sin cambios cuesta ${fmt(Math.abs(g.theta_per_day), 3)}; ` +
      `+1 pp de vol suma ${fmt(g.vega_per_pp, 2)}. ` +
      `Cobertura delta-neutral ≈ ${fmt(Math.abs(g.delta) * 100, 0)} acciones por contrato (×100).`;
    drawGreeks(S, K, days / 365, vol, rate, kind, g);
  }
  ["gk-spot", "gk-strike", "gk-days", "gk-vol", "gk-rate"].forEach(id =>
    $(id).addEventListener("input", renderGreeks));
  $("greeks-controls").addEventListener("submit", e => e.preventDefault());
  renderGreeks();

  /* ================= XV. Concentración ================= */
  function concentration(weights) {
    const total = weights.reduce((a, b) => a + b, 0);
    if (total <= 0) return null;
    const w = weights.map(x => x / total).sort((a, b) => b - a);
    const n = w.filter(x => x > 0).length;
    const hhi = w.reduce((a, x) => a + x * x, 0);
    const entropy = -w.filter(x => x > 0)
      .reduce((a, x) => a + x * Math.log(x), 0);
    return { n_positions: n, hhi, hhi_10000: hhi * 10000,
             effective_n: 1 / hhi, top1_pct: 100 * w[0],
             top3_pct: 100 * w.slice(0, 3).reduce((a, b) => a + b, 0),
             entropy_norm: n > 1 ? entropy / Math.log(n) : 0,
             shock_top1_minus30_pct: -30 * w[0] };
  }
  const presetRef = CN.reference.preset_ilustrativo;
  $("conc-intro").innerHTML =
    `Contar nombres engaña. El preset ilustrativo de abajo tiene 6 posiciones ` +
    `(${CN.preset.map(p => fmt(p.weight_pct, 0) + "%").join(" · ")}) pero su HHI es ` +
    `<strong>${fmt(presetRef.hhi, 3)}</strong>: se comporta, por pesos, como ` +
    `<strong>${fmt(presetRef.effective_n)} posiciones equiponderadas</strong>, con el ` +
    `${fmt(presetRef.top3_pct, 0)}% en las tres mayores. Si la mayor cae 30% y el resto ` +
    `no se mueve, la cartera pierde ${fmt(Math.abs(presetRef.shock_top1_minus30_pct))}%. ` +
    `Equiponderar las 6 daría HHI ${fmt(CN.reference.equiponderada_6.hhi, 3)} y número ` +
    `efectivo 6. Mueve los pesos: son tuyos, no de ninguna cartera real.`;

  const concState = { weights: CN.preset.map(p => p.weight_pct) };
  const slidersBox = $("conc-sliders");
  slidersBox.innerHTML = CN.preset.map((p, i) =>
    `<label for="conc-w-${i}">${p.name}: <output id="conc-w-${i}-out"></output></label>` +
    `<input type="range" id="conc-w-${i}" min="0" max="100" step="1" ` +
    `value="${p.weight_pct}" aria-label="Peso de ${p.name}">`).join("");
  CN.preset.forEach((p, i) => {
    const el = $("conc-w-" + i);
    el.value = p.weight_pct;
    el.addEventListener("input", () => {
      concState.weights[i] = +el.value;
      concSeg.querySelectorAll("button").forEach(x =>
        x.setAttribute("aria-pressed", "false"));
      renderConc();
    });
  });

  const concSeg = $("conc-seg");
  [["Preset 40·25·15·10·6·4", CN.preset.map(p => p.weight_pct)],
   ["Equiponderada", [1, 1, 1, 1, 1, 1].map(x => x * 10)],
   ["Dominante 90%", [90, 4, 3, 2, 1, 0]]].forEach(([lab, w], idx) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = lab;
    b.setAttribute("aria-pressed", String(idx === 0));
    b.addEventListener("click", () => {
      concState.weights = w.slice();
      w.forEach((v, i) => { $("conc-w-" + i).value = v; });
      concSeg.querySelectorAll("button").forEach(x =>
        x.setAttribute("aria-pressed", String(x === b)));
      renderConc();
    });
    concSeg.appendChild(b);
  });

  function renderConc() {
    const m = concentration(concState.weights);
    const total = concState.weights.reduce((a, b) => a + b, 0) || 1;
    CN.preset.forEach((p, i) => {
      $("conc-w-" + i + "-out").textContent =
        fmt(100 * concState.weights[i] / total) + "%";
    });
    if (!m) {
      $("conc-readout").textContent = "Todos los pesos a cero: sube al menos uno.";
      $("conc-numbers").innerHTML = ""; $("conc-bars").innerHTML = "";
      return;
    }
    const sorted = concState.weights
      .map((w, i) => [100 * w / total, CN.preset[i].name])
      .sort((a, b) => b[0] - a[0]);
    $("conc-bars").innerHTML = sorted.map(([w, name]) =>
      `<div class="conc-bar-row"><span>${name}</span>` +
      `<span class="conc-bar"><span style="width:${w.toFixed(1)}%"></span></span>` +
      `<span class="mono">${fmt(w)}%</span></div>`).join("");
    const nums = [
      ["HHI", fmt(m.hhi, 3), ""],
      ["Posiciones efectivas", fmt(m.effective_n, 2), "pos"],
      ["Top 1", fmt(m.top1_pct) + "%", ""],
      ["Top 3", fmt(m.top3_pct) + "%", ""]];
    $("conc-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    $("conc-readout").textContent =
      `${m.n_positions} posiciones con peso > 0 · HHI ${fmt(m.hhi_10000, 0)} en escala ` +
      `0–10.000 · entropía normalizada ${fmt(m.entropy_norm, 2)} (1 = equiponderada) · ` +
      `si la mayor cae 30% y el resto no se mueve: ${fmt(m.shock_top1_minus30_pct)}% de cartera · ` +
      `si todo cae 20%: −20,0% sea cual sea el reparto. El HHI ignora correlaciones: ` +
      `posiciones que caen juntas concentran más de lo que dice este número.`;
  }
  $("conc-controls").addEventListener("submit", e => e.preventDefault());
  renderConc();

  window.FA_WAVE4 = { blackScholes, concentration };
  window.addEventListener("resize", () => { renderGreeks(); });
})();
