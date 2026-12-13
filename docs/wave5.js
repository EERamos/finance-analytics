"use strict";
/* Finance Analytics ola 5 — momentum sectorial (XVI, datos reales),
   curva de tipos (XVII, datos reales), peso/dólar (XVIII, datos
   reales) y retiro Monte Carlo (XIX, modelo con semilla compartida
   con Python). Validado en tests/validate_wave5.js. */
(function () {
  const { makeChart, fmt, pct, $ } = window.FA;
  const MOM = window.MOMENTUM_DATA, YC = window.YIELD_DATA,
        MXN = window.MXN_DATA, WD = window.WITHDRAWAL_DATA;
  if (!MOM || !YC || !MXN || !WD) {
    $("mom-intro").textContent = "No se pudieron cargar los datos de la ola 5. " +
      "Ejecuta strategies/sector_momentum.py, macro/yield_curve.py, " +
      "macro/mxn_decomposition.py y risk/withdrawal_mc.py.";
    return;
  }
  const signed = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d);

  /* ---------- mini gráfica genérica para ejes numéricos ---------- */
  function lineChart(canvas, series, opts) {
    const dpr = window.devicePixelRatio || 1;
    const W = canvas.clientWidth, H = canvas.clientHeight;
    if (!W || !H) return;
    canvas.width = W * dpr; canvas.height = H * dpr;
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const padL = 52, padR = 16, padT = 16, padB = 30;
    const iw = W - padL - padR, ih = H - padT - padB;
    let lo = Infinity, hi = -Infinity;
    series.forEach(s => s.points.forEach(p => {
      lo = Math.min(lo, p[1]); hi = Math.max(hi, p[1]);
    }));
    if (opts.zero) { lo = Math.min(lo, 0); hi = Math.max(hi, 0); }
    const span = (hi - lo) || 1; lo -= span * 0.06; hi += span * 0.06;
    const X = v => padL + iw * (v - opts.xMin) / (opts.xMax - opts.xMin);
    const Y = v => padT + ih * (1 - (v - lo) / (hi - lo));
    ctx.font = "11.5px 'IBM Plex Mono', monospace";
    for (let g = 0; g <= 4; g++) {
      const t = lo + (hi - lo) * g / 4, y = padT + ih * (1 - g / 4);
      ctx.strokeStyle = "#ddd3b8"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.fillStyle = "#3d4238"; ctx.textAlign = "right";
      ctx.fillText(opts.yFmt(t), padL - 8, y + 4);
    }
    ctx.textAlign = "center";
    opts.xTicks.forEach(t => {
      ctx.fillStyle = "#3d4238";
      ctx.fillText(t.label, X(t.value), H - 9);
      ctx.strokeStyle = "#e6dec8";
      ctx.beginPath(); ctx.moveTo(X(t.value), padT);
      ctx.lineTo(X(t.value), padT + ih); ctx.stroke();
    });
    if (opts.zero && lo < 0 && hi > 0) {
      ctx.strokeStyle = "#191d17";
      ctx.beginPath(); ctx.moveTo(padL, Y(0)); ctx.lineTo(W - padR, Y(0)); ctx.stroke();
    }
    series.forEach(s => {
      ctx.beginPath(); ctx.strokeStyle = s.color; ctx.lineWidth = s.width || 2;
      ctx.setLineDash(s.dash || []);
      s.points.forEach((p, i) =>
        i ? ctx.lineTo(X(p[0]), Y(p[1])) : ctx.moveTo(X(p[0]), Y(p[1])));
      ctx.stroke(); ctx.setLineDash([]);
      if (s.dots) s.points.forEach(p => {
        ctx.beginPath(); ctx.fillStyle = s.color;
        ctx.arc(X(p[0]), Y(p[1]), 4.5, 0, 7); ctx.fill();
        ctx.strokeStyle = "#f3eee1"; ctx.stroke();
      });
      if (s.label) {
        const last = s.points[s.points.length - 1];
        ctx.fillStyle = s.color; ctx.textAlign = "right";
        ctx.font = "bold 12px 'IBM Plex Mono', monospace";
        ctx.fillText(s.label, W - padR - 2, Math.max(padT + 10, Y(last[1]) - 7));
        ctx.font = "11.5px 'IBM Plex Mono', monospace";
      }
    });
  }

  /* ================= hero: sparkline + tira de novedades ================= */
  const momRow = MOM.rows.find(r => r.key === "momentum_top3");
  const ewRow = MOM.rows.find(r => r.key === "equal_weight");
  const spyRow = MOM.rows.find(r => r.key === "spy");
  const lowRow = MOM.rows.find(r => r.key === "lowvol_top3");
  function drawHero() {
    const n = MOM.series.dates.length;
    const pts = key => MOM.series[key].map((v, i) =>
      [i, Math.log10(Math.max(v, 1e-6))]);
    lineChart($("hero-spark"), [
      { label: "Momentum " + fmt(momRow.final_multiple, 1) + "×",
        color: "#14532d", width: 2.2, points: pts("momentum") },
      { label: "SPY " + fmt(spyRow.final_multiple, 1) + "×",
        color: "#8c2f1b", width: 1.5, dash: [5, 4], points: pts("spy") },
    ], { xMin: 0, xMax: n - 1, zero: true,
         yFmt: v => fmt(Math.pow(10, v), v < 0.5 ? 1 : 0) + "×",
         xTicks: [0, 0.25, 0.5, 0.75, 1].map(f => {
           const i = Math.round(f * (n - 1));
           return { value: i, label: MOM.series.dates[i].slice(0, 4) };
         }) });
    $("hero-spark-readout").textContent =
      `${MOM.series.dates[0]} → ${MOM.series.dates[n - 1]} · momentum ` +
      `${fmt(momRow.final_multiple, 2)}× (CAGR ${fmt(momRow.cagr_pct, 2)}%) vs SPY ` +
      `${fmt(spyRow.final_multiple, 2)}× (${fmt(spyRow.cagr_pct, 2)}%) · escala log`;
  }
  drawHero();
  $("strip-momentum").textContent =
    `CAGR ${fmt(momRow.cagr_pct, 2)}% · turnover ${fmt(momRow.turnover_per_year, 1)}×/año`;
  $("strip-curva").textContent =
    `${signed(YC.meta.current_spread_pp, 2)} pp · percentil ${fmt(YC.meta.current_spread_percentile, 0)}`;
  $("strip-peso").textContent =
    `SPY en MXN CAGR ${fmt(MXN.meta.cagr_mxn_pct, 2)}% vs ${fmt(MXN.meta.cagr_usd_pct, 2)}% en USD`;
  $("strip-retiro").textContent =
    `éxito ${fmt(WD.base.success_pct, 1)}% a 30 años (μ 5%, σ 15%)`;

  /* ================= XVI. Momentum sectorial ================= */
  const cost0 = MOM.cost_grid.find(c => c.cost_bp === 0);
  const cost25 = MOM.cost_grid.find(c => c.cost_bp === 25);
  const fragCagrs = MOM.fragility.map(f => f.cagr_pct);
  $("mom-intro").innerHTML =
    `Comprar los sectores que mejor lo han hecho (12 meses, saltando el último) y rotar ` +
    `cada mes: en ${momRow.months} meses (${momRow.start_month} → ${momRow.end_month}) el ` +
    `top 3 hizo <strong>${fmt(momRow.final_multiple, 2)}×, CAGR ${fmt(momRow.cagr_pct, 2)}%</strong>, ` +
    `por encima de SPY (${fmt(spyRow.final_multiple, 2)}×, ${fmt(spyRow.cagr_pct, 2)}%) y con ` +
    `drawdown mensual menor (${fmt(momRow.max_drawdown_pct)}% vs ${fmt(spyRow.max_drawdown_pct)}%). ` +
    `Pero el comparador aburrido gana: equiponderar todos los sectores elegibles, casi sin ` +
    `rotar, hizo <strong>${fmt(ewRow.final_multiple, 2)}× (CAGR ${fmt(ewRow.cagr_pct, 2)}%, ` +
    `Sharpe ${fmt(ewRow.sharpe, 2)} vs ${fmt(momRow.sharpe, 2)})</strong>. ¿Por qué? El momentum ` +
    `mueve ${fmt(momRow.turnover_per_year, 1)}× el capital al año; a coste cero su CAGR sería ` +
    `${fmt(cost0.cagr_pct, 2)}% y a 25 pb cae a ${fmt(cost25.cagr_pct, 2)}%. La señal existe ` +
    `en bruto; el peaje se la come. Batió a SPY en el ${fmt(MOM.meta.beat_spy_months_pct)}% de ` +
    `los meses, y la baja volatilidad sectorial (${fmt(lowRow.final_multiple, 2)}×) no fue refugio.`;
  $("mom-note").textContent =
    `${momRow.start_month} → ${momRow.end_month} · escala log · coste ${MOM.meta.cost_bp} pb`;
  $("mom-caption").textContent =
    `Momentum y comparadores, mismos meses y mismo coste (${MOM.meta.cost_bp} pb sobre turnover; SPY paga coste inicial)`;
  $("mom-table").querySelector("tbody").innerHTML = MOM.rows.map(r =>
    `<tr${r.key === "momentum_top3" ? ' class="hl"' : ""}>` +
    `<td>${r.label}</td><td>${fmt(r.final_multiple, 2)}×</td>` +
    `<td>${fmt(r.cagr_pct, 2)}%</td><td>${fmt(r.vol_pct)}%</td>` +
    `<td>${fmt(r.sharpe, 2)}</td><td class="neg">${fmt(r.max_drawdown_pct)}%</td>` +
    `<td>${fmt(r.turnover_per_year, 2)}×</td></tr>`).join("");
  $("mom-fragility-table").querySelector("tbody").innerHTML =
    MOM.fragility.map(f =>
      `<tr${f.lookback_months === 12 && f.top_n === 3 ? ' class="hl"' : ""}>` +
      `<td>${f.lookback_months}-1 meses</td><td>top ${f.top_n}</td>` +
      `<td>${fmt(f.cagr_pct, 2)}%</td><td>${fmt(f.sharpe, 2)}</td>` +
      `<td class="neg">${fmt(f.max_drawdown_pct)}%</td>` +
      `<td>${fmt(f.turnover_per_year, 1)}×</td></tr>`).join("");
  const freq = {};
  MOM.holding_freq.forEach(h => { freq[h.ticker] = h.months_held_pct; });
  $("mom-ranking-title").textContent =
    `Ranking 12-1 al cierre de ${MOM.meta.current_signal_month}`;
  $("mom-ranking-table").querySelector("tbody").innerHTML =
    MOM.current_ranking.map((c, i) =>
      `<tr${i < 3 ? ' class="hl"' : ""}><td>${c.ticker} · ${c.name}</td>` +
      `<td class="${c.signal_12_1_pct >= 0 ? "pos" : "neg"}">${signed(c.signal_12_1_pct)}%</td>` +
      `<td>${fmt(freq[c.ticker])}%</td></tr>`).join("");
  $("mom-facts").textContent =
    `Subperiodos (CAGR momentum vs SPY): ` +
    MOM.subperiods.map(s => `${s.label} ${fmt(s.momentum_cagr_pct)}% vs ${fmt(s.spy_cagr_pct)}%`).join(" · ") +
    `. Fragilidad: la rejilla lookback×top da CAGR entre ${fmt(Math.min(...fragCagrs), 2)}% y ` +
    `${fmt(Math.max(...fragCagrs), 2)}% — ninguna celda rescata la ventaja tras costes frente a ` +
    `equiponderar. Drawdown sobre cierres mensuales (el intra-mes fue más profundo). ` +
    `${MOM.meta.universe_note}. Sin impuestos. Fuente: ${MOM.meta.source}. ` +
    `Código: strategies/sector_momentum.py.`;
  const momChart = makeChart($("mom-chart"), $("mom-tip"), $("mom-readout"), () => {
    const series = [{ label: "Momentum top 3", color: "#14532d", width: 2.4,
      data: MOM.series.momentum, fmt: v => fmt(v, 2) + "×" }];
    if ($("mom-show-ew").checked) series.push({ label: "Equiponderado",
      color: "#7a7f72", width: 1.6, data: MOM.series.equal_weight,
      fmt: v => fmt(v, 2) + "×" });
    if ($("mom-show-lowvol").checked) series.push({ label: "Baja vol",
      color: "#b07d2b", width: 1.5, dash: [2, 3], data: MOM.series.lowvol,
      fmt: v => fmt(v, 2) + "×" });
    if ($("mom-show-spy").checked) series.push({ label: "SPY",
      color: "#8c2f1b", width: 1.5, dash: [5, 4], data: MOM.series.spy,
      fmt: v => fmt(v, 2) + "×" });
    return { dates: MOM.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  ["mom-show-ew", "mom-show-lowvol", "mom-show-spy"].forEach(id =>
    $(id).addEventListener("change", () => momChart.draw()));
  $("mom-controls").addEventListener("submit", e => e.preventDefault());
  momChart.draw();

  /* ================= XVII. Curva de tipos ================= */
  const longest = YC.meta.longest_episode;
  const fwd = YC.forward_after_inversion;
  $("yc-intro").innerHTML =
    `Al corte (${YC.meta.cutoff}) la curva paga ${fmt(YC.meta.latest_yields["3 meses"], 2)}% a ` +
    `3 meses, ${fmt(YC.meta.latest_yields["5 años"], 2)}% a 5 años, ` +
    `${fmt(YC.meta.latest_yields["10 años"], 2)}% a 10 y ${fmt(YC.meta.latest_yields["30 años"], 2)}% ` +
    `a 30: spread 10a−3m de <strong>${signed(YC.meta.current_spread_pp, 2)} pp</strong> ` +
    `(percentil ${fmt(YC.meta.current_spread_percentile, 0)} desde ${YC.meta.spread_start.slice(0, 4)}; ` +
    `mediana ${signed(YC.meta.spread_median_pp, 2)} pp). La curva ha estado invertida el ` +
    `<strong>${fmt(YC.meta.inverted_days_pct)}% de los días</strong> en ` +
    `${YC.meta.n_episodes_20} episodios de ≥20 sesiones (más ${YC.meta.n_flickers_under_20} ` +
    `amagos cortos). El más largo fue ${longest.start} → ${longest.end} ` +
    `(${longest.sessions} sesiones, mínimo ${fmt(longest.min_spread_pp, 2)} pp); el más profundo, ` +
    `${fmt(YC.meta.deepest.spread_pp, 2)} pp el ${YC.meta.deepest.date}. Invertida no significa ` +
    `«cae mañana»: mira la tabla de retornos posteriores.`;
  const ycState = { key: "latest" };
  const ycSeg = $("yc-seg");
  YC.snapshots.forEach(snap => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = snap.label;
    b.setAttribute("aria-pressed", String(snap.key === ycState.key));
    b.addEventListener("click", () => {
      ycState.key = snap.key;
      ycSeg.querySelectorAll("button").forEach(x =>
        x.setAttribute("aria-pressed", String(x === b)));
      renderCurve();
    });
    ycSeg.appendChild(b);
  });
  function renderCurve() {
    const snap = YC.snapshots.find(s => s.key === ycState.key);
    const median = YC.snapshots.find(s => s.key === "median");
    const toPts = c => c.map(p => [Math.log10(p.years * 12), p.yield_pct]);
    const series = [];
    if (snap.key !== "median") series.push({ label: "Mediana",
      color: "#7a7f72", width: 1.5, dash: [5, 4], points: toPts(median.curve) });
    series.push({ label: snap.key === "median" ? "Mediana" : "Elegida",
      color: "#14532d", width: 2.4, dots: true, points: toPts(snap.curve) });
    lineChart($("yc-curve-chart"), series, {
      xMin: Math.log10(2), xMax: Math.log10(420), zero: true,
      yFmt: v => fmt(v, 0) + "%",
      xTicks: snap.curve.map(p => ({ value: Math.log10(p.years * 12),
                                     label: p.tenor })) });
    $("yc-curve-note").textContent = snap.label +
      (snap.key !== "median" ? " · gris discontinuo: mediana histórica" : "");
    $("yc-curve-readout").textContent = snap.curve.map(p =>
      `${p.tenor}: ${fmt(p.yield_pct, 2)}%`).join("   ·   ") +
      `   ·   spread 10a−3m: ${signed(snap.curve[2].yield_pct - snap.curve[0].yield_pct, 2)} pp`;
  }
  renderCurve();
  $("yc-controls").addEventListener("submit", e => e.preventDefault());
  const spreadChart = makeChart($("yc-spread-chart"), $("yc-spread-tip"),
    $("yc-spread-readout"), () => ({
      dates: YC.series.dates, log: false, zero: true,
      series: [{ label: "10a−3m", color: "#14532d", width: 1.8,
                 data: YC.series.spread_pp, fmt: v => signed(v, 2) + " pp" }],
      yFmt: v => fmt(v, 0) + " pp" }));
  spreadChart.draw();
  $("yc-episodes-caption").textContent =
    `${YC.meta.n_episodes_20} episodios ≥20 sesiones desde ${YC.meta.spread_start}; ` +
    `los amagos de <20 sesiones (${YC.meta.n_flickers_under_20}) no se listan`;
  $("yc-episodes-table").querySelector("tbody").innerHTML =
    YC.episodes.slice().reverse().map(e =>
      `<tr${e.sessions === longest.sessions ? ' class="hl"' : ""}>` +
      `<td>${e.start}</td><td>${e.end}</td><td>${e.sessions}</td>` +
      `<td class="neg">${fmt(e.min_spread_pp, 2)} pp</td></tr>`).join("");
  $("yc-forward-caption").textContent =
    `Episodios ≥60 sesiones con SPY disponible (n=${fwd.length}); mediana de todos ` +
    `los días SPY: +6m ${signed(YC.meta.base_forward.spy_fwd_6m_median_pct)}%, ` +
    `+12m ${signed(YC.meta.base_forward.spy_fwd_12m_median_pct)}%, ` +
    `+24m ${signed(YC.meta.base_forward.spy_fwd_24m_median_pct)}%`;
  $("yc-forward-table").querySelector("tbody").innerHTML = fwd.map(r =>
    `<tr><td>${r.episode_start}</td>` +
    [r.spy_fwd_6m_pct, r.spy_fwd_12m_pct, r.spy_fwd_24m_pct].map(v =>
      v === null ? "<td>—</td>" :
      `<td class="${v >= 0 ? "pos" : "neg"}">${signed(v)}%</td>`).join("") +
    "</tr>").join("");
  $("yc-facts").textContent =
    `El episodio 2022–2024 duró ${longest.sessions} sesiones y SPY subió después; el de 2000 ` +
    `precedió a dos años malos; el de 2006, a uno bueno y luego malo. Con n=${fwd.length} no hay ` +
    `señal explotable aquí, solo contexto. ${YC.meta.irx_note}. Fuente: ${YC.meta.source}. ` +
    `Código: macro/yield_curve.py.`;

  /* ================= XVIII. Peso/dólar ================= */
  const gfc = MXN.windows[0], covid = MXN.windows[1], y2022 = MXN.windows[2];
  $("mxn-intro").innerHTML =
    `Desde ${MXN.meta.start} (${fmt(MXN.meta.years, 0)} años), SPY rindió ` +
    `<strong>${fmt(MXN.meta.cagr_usd_pct, 2)}% anual en dólares</strong> y el peso se depreció ` +
    `${fmt(MXN.meta.cagr_fx_pct, 2)}% anual frente al dólar (${fmt(MXN.meta.fx_start, 2)} → ` +
    `${fmt(MXN.meta.fx_latest, 2)} MXN/USD): combinado, <strong>${fmt(MXN.meta.cagr_mxn_pct, 2)}% ` +
    `anual en pesos</strong> sin cobertura. Y con menos susto del esperado: vol ` +
    `${fmt(MXN.meta.vol_mxn_pct)}% en MXN vs ${fmt(MXN.meta.vol_usd_pct)}% en USD, y peor ` +
    `drawdown ${fmt(MXN.meta.max_dd_mxn_pct)}% vs ${fmt(MXN.meta.max_dd_usd_pct)}%. La razón: ` +
    `correlación diaria activo-divisa de ${fmt(MXN.meta.corr_daily_asset_fx, 2)} — cuando la ` +
    `bolsa cae, el peso suele depreciarse y amortigua. En la GFC: SPY ${fmt(gfc.spy_usd_pct)}% ` +
    `en USD pero ${fmt(gfc.spy_mxn_pct)}% en MXN; en el COVID, ${fmt(covid.spy_usd_pct)}% → ` +
    `${fmt(covid.spy_mxn_pct)}%. No siempre: en 2022 el peso se apreció y empeoró el golpe ` +
    `(${fmt(y2022.spy_usd_pct)}% → ${fmt(y2022.spy_mxn_pct)}%).`;
  $("mxn-note").textContent =
    `${MXN.meta.start} → ${MXN.meta.cutoff} · escala log · dividendos incluidos (SPY ajustado)`;
  const mxnChart = makeChart($("mxn-chart"), $("mxn-tip"), $("mxn-readout"), () => {
    const series = [];
    if ($("mxn-show-mxn").checked) series.push({ label: "SPY en MXN",
      color: "#14532d", width: 2.4, data: MXN.series.spy_mxn,
      fmt: v => fmt(v, 2) + "×" });
    if ($("mxn-show-usd").checked) series.push({ label: "SPY en USD",
      color: "#8c2f1b", width: 1.6, dash: [5, 4], data: MXN.series.spy_usd,
      fmt: v => fmt(v, 2) + "×" });
    if (!series.length) series.push({ label: "SPY en MXN", color: "#14532d",
      width: 2.4, data: MXN.series.spy_mxn, fmt: v => fmt(v, 2) + "×" });
    return { dates: MXN.series.dates, series, log: true,
             yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
  });
  ["mxn-show-usd", "mxn-show-mxn"].forEach(id =>
    $(id).addEventListener("change", () => mxnChart.draw()));
  $("mxn-controls").addEventListener("submit", e => e.preventDefault());
  mxnChart.draw();
  const cell = v => `<td class="${v >= 0 ? "pos" : "neg"}">${signed(v)}%</td>`;
  $("mxn-windows-table").querySelector("tbody").innerHTML =
    MXN.windows.map(w => `<tr><td>${w.label}</td>${cell(w.spy_usd_pct)}` +
      `${cell(w.fx_pct)}${cell(w.spy_mxn_pct)}` +
      `<td>${fmt(w.fx_start, 2)} → ${fmt(w.fx_end, 2)}</td></tr>`).join("");
  $("mxn-annual-table").querySelector("tbody").innerHTML =
    MXN.annual.slice().reverse().map(r =>
      `<tr><td>${r.year}${r.partial ? " (parcial)" : ""}</td>` +
      `${cell(r.spy_usd_pct)}${cell(r.fx_pct)}${cell(r.spy_mxn_pct)}</tr>`).join("");
  $("mxn-facts").textContent =
    `En ${MXN.meta.down_years} años naturales SPY cayó en USD; el peso amortiguó en ` +
    `${MXN.meta.down_years_fx_cushioned} de ellos. Beta diaria de la divisa sobre el activo: ` +
    `${fmt(MXN.meta.beta_fx_on_asset, 2)} (un −10% de SPY se asocia, en promedio histórico, a ` +
    `≈+${fmt(Math.abs(MXN.meta.beta_fx_on_asset) * 10)}% de USD/MXN). Cobertura cambiaria ` +
    `eliminaría tanto el colchón como el viento de cola, y cuesta el diferencial de tipos. ` +
    `Fuente: ${MXN.meta.source}. Código: macro/mxn_decomposition.py.`;

  /* ================= XIX. Retiro Monte Carlo (modelo) ================= */
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function simulate(mu, sigma, rate, years, paths = WD.meta.paths,
                    seed = WD.meta.seed, initial = WD.meta.initial) {
    const rand = mulberry32(seed);
    const normal = () => {
      const u = Math.max(rand(), 1e-12), v = rand();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    };
    const w = rate * initial;
    const drift = Math.log1p(mu) - 0.5 * sigma * sigma;
    let balances = new Array(paths).fill(initial);
    const ruined = new Array(paths).fill(false);
    const fanCols = [balances.slice()];
    for (let yr = 1; yr <= years; yr++) {
      balances = balances.map((bal, i) => {
        const z = normal();  // se consume siempre: flujo idéntico a Python
        if (ruined[i]) return 0;
        bal -= w;
        if (bal < 0) { ruined[i] = true; return 0; }
        return bal * Math.exp(drift + sigma * z);
      });
      fanCols.push(balances.slice());
    }
    const pctOf = (arr, p) => {
      const s = arr.slice().sort((a, b) => a - b);
      return s[Math.min(paths - 1, Math.floor(p * paths))];
    };
    const fan = {};
    [["p10", 0.10], ["p25", 0.25], ["p50", 0.50], ["p75", 0.75], ["p90", 0.90]]
      .forEach(([k, p]) => { fan[k] = fanCols.map(c => pctOf(c, p)); });
    return {
      success_pct: 100 * ruined.filter(r => !r).length / paths,
      median_final: pctOf(balances, 0.50), p10_final: pctOf(balances, 0.10),
      p90_final: pctOf(balances, 0.90), fan,
    };
  }
  const g3 = WD.withdrawal_grid.find(g => g.withdrawal_rate_pct === 3);
  const g5 = WD.withdrawal_grid.find(g => g.withdrawal_rate_pct === 5);
  $("wd-intro").innerHTML =
    `<strong>Modelo, no historia:</strong> capital 100 en términos reales, retiro fijo cada año ` +
    `y retornos lognormales. Con μ real 5% y σ 15%, retirar el 4% inicial durante 30 años ` +
    `sobrevive en el <strong>${fmt(WD.base.success_pct)}% de ${fmt(WD.meta.paths, 0)} trayectorias</strong> ` +
    `(saldo final mediano ${fmt(WD.base.median_final, 0)}, percentil 10 en ` +
    `${fmt(WD.base.p10_final, 0)}: éxito no es comodidad). Retirar 3% sube el éxito a ` +
    `${fmt(g3.success_pct)}%; retirar 5% lo baja a ${fmt(g5.success_pct)}%. Y el supuesto manda: ` +
    `con σ 25% el 4% solo acierta el ${fmt(WD.sensitivity.find(s => s.sigma_pct === 25).success_pct)}%. ` +
    `Mueve los deslizadores: la fragilidad es el mensaje.`;
  $("wd-grid-caption").textContent =
    `Referencia Python (μ 5% real, σ 15%, ${fmt(WD.meta.paths, 0)} trayectorias, semilla ${WD.meta.seed}); ` +
    `el simulador de arriba reproduce la fila del 4% con los valores por defecto`;
  $("wd-grid-table").querySelector("tbody").innerHTML =
    WD.withdrawal_grid.map(g =>
      `<tr${g.withdrawal_rate_pct === 4 ? ' class="hl"' : ""}>` +
      `<td>${fmt(g.withdrawal_rate_pct, 1)}%</td><td>${fmt(g.success_pct)}%</td>` +
      `<td>${fmt(g.median_final, 1)}</td><td>${fmt(g.p10_final, 1)}</td></tr>`).join("");
  function renderWd() {
    const mu = Number($("wd-mu").value), sigma = Number($("wd-sigma").value);
    const rate = Number($("wd-rate").value), years = Number($("wd-years").value);
    $("wd-mu-out").textContent = fmt(mu, 1) + "% real";
    $("wd-sigma-out").textContent = fmt(sigma, 0) + "%";
    $("wd-rate-out").textContent = fmt(rate, 2) + "%";
    $("wd-years-out").textContent = years + " años";
    const r = simulate(mu / 100, sigma / 100, rate / 100, years);
    const nums = [
      ["Éxito (paga todos los retiros)", fmt(r.success_pct) + "%",
       r.success_pct >= 80 ? "pos" : "neg"],
      ["Saldo final mediano", fmt(r.median_final, 0), ""],
      ["Percentil 10 final", fmt(r.p10_final, 0), ""],
      ["Percentil 90 final", fmt(r.p90_final, 0), ""]];
    $("wd-numbers").innerHTML = nums.map(([k, v, c]) =>
      `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
    const pts = key => r.fan[key].map((v, i) => [i, v]);
    lineChart($("wd-chart"), [
      { label: "p90", color: "#7a7f72", width: 1.3, dash: [5, 4], points: pts("p90") },
      { label: "p75", color: "#7a7f72", width: 1.3, points: pts("p75") },
      { label: "Mediana", color: "#14532d", width: 2.4, points: pts("p50") },
      { label: "p25", color: "#b07d2b", width: 1.3, points: pts("p25") },
      { label: "p10", color: "#8c2f1b", width: 1.6, points: pts("p10") },
    ], { xMin: 0, xMax: years, zero: true, yFmt: v => fmt(v, 0),
         xTicks: [0, 0.25, 0.5, 0.75, 1].map(f => {
           const yr = Math.round(f * years);
           return { value: yr, label: "año " + yr };
         }) });
    $("wd-note").textContent =
      `μ ${fmt(mu, 1)}% real · σ ${fmt(sigma, 0)}% · retiro ${fmt(rate, 2)}% · ${years} años`;
    $("wd-readout").textContent =
      `Éxito ${fmt(r.success_pct)}% · mediana final ${fmt(r.median_final, 1)} · ` +
      `p10 ${fmt(r.p10_final, 1)} · p90 ${fmt(r.p90_final, 1)} (capital inicial 100, ` +
      `términos reales, ${fmt(WD.meta.paths, 0)} trayectorias, semilla ${WD.meta.seed})`;
    return r;
  }
  ["wd-mu", "wd-sigma", "wd-rate", "wd-years"].forEach(id =>
    $(id).addEventListener("input", renderWd));
  $("wd-controls").addEventListener("submit", e => e.preventDefault());
  renderWd();
  $("wd-facts").textContent =
    `Sensibilidad (retiro 4%, 30 años): ` +
    WD.sensitivity.map(s => `μ ${fmt(s.mu_pct, 0)}%/σ ${fmt(s.sigma_pct, 0)}% → ${fmt(s.success_pct)}%`).join(" · ") +
    `. El orden de los retornos importa más que la media: una mala primera década con retiros ` +
    `fijos deja poco capital para recuperarse. Sin impuestos, comisiones, pensión, vivienda ni ` +
    `recorte de gasto en años malos — todo eso movería el resultado. Código: risk/withdrawal_mc.py.`;

  /* ---------- polish 2: volver arriba + redibujo hero ---------- */
  const toTop = $("to-top");
  if (toTop) {
    const onScroll = () => { toTop.hidden = (window.scrollY || 0) < 900; };
    window.addEventListener("scroll", onScroll, { passive: true });
    toTop.addEventListener("click", () =>
      window.scrollTo({ top: 0, behavior: "smooth" }));
    onScroll();
  }
  window.addEventListener("resize", () => { drawHero(); renderCurve(); renderWd(); });

  window.FA_WAVE5 = { simulate, mulberry32 };
})();
