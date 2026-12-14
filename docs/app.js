"use strict";
/* Finance Analytics, gráficas canvas + controles sobre rejilla precalculada.
   Todos los números vienen de soxl-data.js / sector-data.js (Python). */
const D = window.SOXL_DATA, S = window.SECTOR_DATA;
const $ = (id) => document.getElementById(id);
const fmt = (x, d = 1) => Number(x).toLocaleString("es-MX",
  { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (x, d = 1) => (x > 0 ? "+" : "") + fmt(x, d) + "%";
const COSTS = [0, 5, 10, 25, 50], VOLS = [0.03, 0.04, 0.05, 0.06, 0.08];
const state = { costIdx: 2, vol: 0.05 };

if (!D || !S) {
  $("hero-lede").textContent = "No se pudieron cargar los datos. Ejecuta python strategies/soxl_timing.py y strategies/sector_rotation.py.";
  throw new Error("datos no cargados");
}

/* ---------- gráfica genérica con crosshair ---------- */
function makeChart(canvas, tip, readout, cfg) {
  let cursor = -1;
  function draw() {
    const dpr = window.devicePixelRatio || 1;
    const W = canvas.clientWidth, H = canvas.clientHeight;
    if (!W || !H) return;
    canvas.width = W * dpr; canvas.height = H * dpr;
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const cfgObj = cfg();
    canvas._cfg = cfgObj;
    const { dates, series, log, yFmt, fillFirst, bands, zero } = cfgObj;
    const dark = document.documentElement && document.documentElement.dataset &&
      document.documentElement.dataset.theme === "dark";
    const gridCol = dark ? "#3a4034" : "#ddd3b8";
    const labelCol = dark ? "#d8d2bd" : "#3d4238";
    const cursorCol = dark ? "#f3eee1" : "#191d17";
    const padL = 58, padR = 14, padT = 14, padB = 30;
    const iw = W - padL - padR, ih = H - padT - padB;
    let vals = [];
    series.forEach(s => { vals = vals.concat(s.data.filter(v => v != null)); });
    let lo = Math.min(...vals), hi = Math.max(...vals);
    if (log) { lo = Math.log10(Math.max(lo, 1e-6)); hi = Math.log10(hi); }
    const span = (hi - lo) || 1; lo -= span * 0.04; hi += span * 0.04;
    const X = i => padL + iw * i / (dates.length - 1);
    const Y = v => padT + ih * (1 - (((log ? Math.log10(Math.max(v, 1e-6)) : v) - lo) / (hi - lo)));
    ctx.font = "11.5px 'IBM Plex Mono', monospace";
    // rejilla horizontal + etiquetas Y
    for (let g = 0; g <= 4; g++) {
      const t = lo + (hi - lo) * g / 4, y = padT + ih * (1 - g / 4);
      ctx.strokeStyle = gridCol; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.fillStyle = labelCol; ctx.textAlign = "right";
      ctx.fillText(yFmt(log ? Math.pow(10, t) : t), padL - 8, y + 4);
    }
    // años en X
    ctx.textAlign = "center"; let lastYear = "";
    dates.forEach((d, i) => {
      const y = d.slice(0, 4);
      if (y !== lastYear && (i === 0 || +y % 2 === 0)) {
        lastYear = y;
        ctx.fillStyle = labelCol; ctx.fillText(y, X(i), H - 9);
        ctx.strokeStyle = gridCol;
        ctx.beginPath(); ctx.moveTo(X(i), padT); ctx.lineTo(X(i), padT + ih); ctx.stroke();
      } else if (y !== lastYear) lastYear = y;
    });
    // bandas de crisis (ola 2): sombreado + etiqueta
    (bands || []).forEach(b => {
      let i0 = dates.findIndex(d => d >= b.start);
      let i1 = dates.length - 1;
      while (i1 > 0 && dates[i1] > b.end) i1--;
      if (i0 < 0 || i1 < i0) return;
      ctx.fillStyle = "rgba(140,47,27,.10)";
      ctx.fillRect(X(i0), padT, Math.max(2, X(i1) - X(i0)), ih);
      ctx.fillStyle = "#8c2f1b"; ctx.textAlign = "left";
      ctx.fillText(b.label, X(i0) + 4, padT + 12);
    });
    if (zero && lo < 0 && hi > 0) {
      ctx.strokeStyle = cursorCol; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(padL, Y(0)); ctx.lineTo(W - padR, Y(0)); ctx.stroke();
    }
    // series (null = el activo aún no existía: se salta el tramo)
    series.forEach((s, si) => {
      if (fillFirst && si === 0) {
        ctx.beginPath();
        s.data.forEach((v, i) => i ? ctx.lineTo(X(i), Y(v)) : ctx.moveTo(X(i), Y(v)));
        ctx.lineTo(X(dates.length - 1), Y(0)); ctx.lineTo(X(0), Y(0)); ctx.closePath();
        ctx.fillStyle = "rgba(140,47,27,.16)"; ctx.fill();
      }
      ctx.beginPath();
      ctx.strokeStyle = s.color; ctx.lineWidth = s.width || 1.6;
      ctx.setLineDash(s.dash || []);
      let pen = false, lastI = -1;
      s.data.forEach((v, i) => {
        if (v == null) { pen = false; return; }
        if (pen) ctx.lineTo(X(i), Y(v)); else ctx.moveTo(X(i), Y(v));
        pen = true; lastI = i;
      });
      ctx.stroke(); ctx.setLineDash([]);
      // etiqueta al final de la línea (último valor válido)
      if (lastI >= 0) {
        ctx.fillStyle = s.color; ctx.textAlign = "right"; ctx.font = "bold 12px 'IBM Plex Mono', monospace";
        ctx.fillText(s.label, W - padR - 2, Math.max(padT + 10, Y(s.data[lastI]) - 6));
      }
      ctx.font = "11.5px 'IBM Plex Mono', monospace";
    });
    // cursor
    if (cursor >= 0 && cursor < dates.length) {
      const x = X(cursor);
      ctx.strokeStyle = cursorCol; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, padT + ih); ctx.stroke();
      series.forEach(s => {
        if (s.data[cursor] == null) return;
        ctx.beginPath(); ctx.fillStyle = s.color;
        ctx.arc(x, Y(s.data[cursor]), 4, 0, 7); ctx.fill();
        ctx.strokeStyle = "#f3eee1"; ctx.stroke();
      });
      const lines = [dates[cursor]].concat(
        series.map(s => s.label + "  " +
          (s.data[cursor] == null ? "sin datos" : s.fmt(s.data[cursor]))));
      tip.innerHTML = lines.join("<br>");
      tip.hidden = false;
      tip.style.left = Math.min(Math.max(x, 80), W - 80) + "px";
      tip.style.top = (padT + 46) + "px";
      readout.textContent = lines.join("   ·   ");
    } else { tip.hidden = true; }
    canvas._geom = { padL, iw, n: dates.length };
  }
  function setCursorFromEvent(e) {
    const r = canvas.getBoundingClientRect(), g = canvas._geom;
    if (!g) return;
    const x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left;
    cursor = Math.round((x - g.padL) / g.iw * (g.n - 1));
    cursor = Math.max(0, Math.min(g.n - 1, cursor));
    draw();
  }
  canvas.addEventListener("mousemove", setCursorFromEvent);
  canvas.addEventListener("touchmove", e => { setCursorFromEvent(e); }, { passive: true });
  canvas.addEventListener("mouseleave", () => { cursor = -1; draw(); });
  canvas.addEventListener("keydown", e => {
    const n = cfg().dates.length;
    if (cursor < 0) cursor = n - 1;
    if (e.key === "ArrowLeft") cursor = Math.max(0, cursor - (e.shiftKey ? 52 : 4));
    else if (e.key === "ArrowRight") cursor = Math.min(n - 1, cursor + (e.shiftKey ? 52 : 4));
    else if (e.key === "Home") cursor = 0;
    else if (e.key === "End") cursor = n - 1;
    else return;
    e.preventDefault(); draw();
  });
  window.addEventListener("resize", draw);
  return { draw, reset() { cursor = -1; draw(); } };
}

/* ---------- estado / rejilla ---------- */
const gridKey = () => COSTS[state.costIdx] + "|" + state.vol;
const cell = () => D.grid[gridKey()];
const base = D.summary;

const equityChart = makeChart($("equity-chart"), $("equity-tip"), $("equity-readout"), () => {
  const series = [{ label: "Estrategia", color: "#14532d", width: 2.4,
    data: cell().strategy, fmt: v => fmt(v, 2) + "×" }];
  if ($("show-soxl").checked) series.push({ label: "SOXL B&H", color: "#8c2f1b",
    width: 1.4, dash: [5, 4], data: D.series.soxl, fmt: v => fmt(v, 2) + "×" });
  if ($("show-spy").checked) series.push({ label: "SPY B&H", color: "#7a7f72",
    width: 1.4, data: D.series.spy, fmt: v => fmt(v, 2) + "×" });
  return { dates: D.series.dates, series, log: $("log-scale").checked,
           yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×" };
});
const ddChart = makeChart($("dd-chart"), $("dd-tip"), $("dd-readout"), () => ({
  dates: D.series.dates, log: false, fillFirst: true,
  series: [{ label: "Drawdown", color: "#8c2f1b", width: 1.8,
             data: cell().drawdown_pct, fmt: v => fmt(v, 1) + "%" }],
  yFmt: v => fmt(v, 0) + "%"
}));
const decayChart = makeChart($("decay-chart"), $("decay-tip"), $("decay-readout"), () => ({
  dates: D.decay.series.dates, log: true,
  series: [
    { label: "3x hipotético", color: "#7a7f72", width: 1.4, dash: [5, 4],
      data: D.decay.series.hypo, fmt: v => fmt(v, 1) + "×" },
    { label: "SOXL real", color: "#8c2f1b", width: 2.2,
      data: D.decay.series.soxl, fmt: v => fmt(v, 1) + "×" },
    { label: "SOXX", color: "#14532d", width: 2,
      data: D.decay.series.soxx, fmt: v => fmt(v, 1) + "×" }],
  yFmt: v => fmt(v, v < 10 ? 1 : 0) + "×"
}));
const sectorChart = makeChart($("sector-chart"), $("sector-tip"), $("sector-readout"), () => ({
  dates: S.series.dates, log: true,
  series: [{ label: "XLK/XLP", color: "#14532d", width: 2.2,
             data: S.series.ratio, fmt: v => fmt(v, 2) + "×" }],
  yFmt: v => fmt(v, 1) + "×"
}));

/* ---------- textos y tablas dinámicas ---------- */
function renderHero() {
  const s = base.strategy, b = base.buy_hold_soxl, p = base.buy_hold_spy;
  $("mast-cutoff").textContent = "Datos hasta " + D.meta.cutoff;
  $("hero-range").textContent = base.start + " → " + base.end;
  $("hero-lede").innerHTML =
    `Tres filtros -tendencia, liderazgo y calma- revisados cada semana durante ` +
    `<strong>${fmt((new Date(base.end) - new Date(base.start)) / 31557600000, 1)} años</strong>. ` +
    `La estrategia multiplicó el capital por <strong>${fmt(s.final_multiple, 1)}×</strong> ` +
    `(CAGR ${fmt(s.cagr_pct)}%) frente a ${fmt(b.final_multiple, 1)}× de comprar SOXL y aguantar ` +
    `y ${fmt(p.final_multiple, 1)}× del S&amp;P 500, con coste de 10 pb por operación. ` +
    `La letra pequeña está justo debajo, en números grandes.`;
  $("verdict-text").innerHTML =
    `El timing <strong>mejoró el múltiplo final</strong> y recortó el peor drawdown ` +
    `(${fmt(s.max_drawdown_pct)}% vs ${fmt(b.max_drawdown_pct)}%), pero el Sharpe apenas se movió ` +
    `(${fmt(s.sharpe, 2)} vs ${fmt(b.sharpe, 2)}; SPY: ${fmt(p.sharpe, 2)}) y solo ` +
    `${fmt(base.win_rate_pct)}% de las operaciones ganaron. Filtrar no convirtió un 3x en algo tranquilo.`;
  const nums = [
    ["Estrategia, múltiplo final", fmt(s.final_multiple, 1) + "×", "pos"],
    ["Peor drawdown estrategia", fmt(s.max_drawdown_pct) + "%", "neg"],
    ["Operaciones cerradas", String(base.n_closed), ""],
    ["Tiempo dentro del mercado", fmt(base.time_in_market_pct) + "%", ""]];
  $("big-numbers").innerHTML = nums.map(([k, v, c]) =>
    `<div><dt>${k}</dt><dd class="${c}">${v}</dd></div>`).join("");
  $("source-line").textContent =
    `Fuente: ${D.meta.source}. Corte: ${D.meta.cutoff}. Activo SOXL · proxy semis SMH · benchmark SPY.`;
  $("foot-note").textContent =
    `Generado por los scripts de strategies/, risk/ y valuation/ (ver AUDIT.md) · corte ${D.meta.cutoff} · análisis/educación, no asesoramiento.`;
}

function renderStats() {
  const c = cell(), s = c.summary;
  $("cost-out").textContent = COSTS[state.costIdx] + " pb";
  $("equity-note").textContent =
    `· coste ${COSTS[state.costIdx]} pb · umbral de calma ${fmt(state.vol * 100, 0)}%`;
  $("stats-caption-note").textContent =
    `con coste ${COSTS[state.costIdx]} pb y umbral ${fmt(state.vol * 100, 0)}% (rejilla precalculada)`;
  const row = (name, x, hl) => `<tr${hl ? ' class="hl"' : ""}><td>${name}</td>` +
    `<td>${fmt(x.final_multiple, 2)}×</td><td>${fmt(x.cagr_pct, 2)}%</td>` +
    `<td>${fmt(x.vol_pct)}%</td><td>${fmt(x.sharpe, 2)}</td>` +
    `<td class="neg">${fmt(x.max_drawdown_pct)}%</td></tr>`;
  $("stats-table").querySelector("tbody").innerHTML =
    row("Estrategia 3 señales", s.strategy, true) +
    row("Buy & hold SOXL", s.buy_hold_soxl) +
    row("Buy & hold SPY", s.buy_hold_spy);
  $("facts-line").textContent =
    `Operaciones cerradas: ${s.n_closed} · aciertos: ${fmt(s.win_rate_pct)}% · ` +
    `tiempo en mercado: ${fmt(s.time_in_market_pct)}% · peor drawdown el ${s.strategy.max_dd_date}. ` +
    `Backtest histórico: no muestra la posición vigente de la regla.`;
  // Solo operaciones cerradas: una operación abierta al corte sería una señal vigente.
  $("trades-table").querySelector("tbody").innerHTML = c.trades.filter(t => t.exit_date).map((t, i) =>
    `<tr><td>${i + 1}</td><td>${t.signal_date}</td><td>${t.entry_date}</td>` +
    `<td>${fmt(t.entry_price, 2)}</td><td>${t.exit_date}</td>` +
    `<td>${fmt(t.exit_price, 2)}</td>` +
    `<td class="${t.return_pct >= 0 ? "pos" : "neg"}">${pct(t.return_pct)}</td></tr>`).join("");
}

function renderReading() {
  const s = base.strategy, b = base.buy_hold_soxl, p = base.buy_hold_spy;
  const sorted = D.trades.filter(t => t.exit_date).sort((a, z) => z.return_pct - a.return_pct);
  const best = sorted[0], worst = sorted[sorted.length - 1];
  const cagrAt = v => D.grid["10|" + v].summary.strategy.cagr_pct;
  $("reading-cols").innerHTML = `
    <div><span class="stat">Sharpe ${fmt(s.sharpe, 2)} vs SPY ${fmt(p.sharpe, 2)}</span>
      <h3>Más retorno, no mejor retorno por riesgo</h3>
      <p>La estrategia ganó en múltiplo (${fmt(s.final_multiple, 1)}× vs ${fmt(b.final_multiple, 1)}×),
      pero su volatilidad fue ${fmt(s.vol_pct)}% anual y su Sharpe no superó al del índice amplio.
      Quien busca eficiencia riesgo/retorno no encuentra aquí una ganga.</p></div>
    <div><span class="stat">Mejor op. ${pct(best.return_pct, 0)} · peor ${pct(worst.return_pct, 0)}</span>
      <h3>Pocas operaciones cargan el resultado</h3>
      <p>Solo ${fmt(base.win_rate_pct)}% de ${base.n_closed} operaciones cerradas ganaron. La mejor
      (${best.entry_date} → ${best.exit_date}) rindió ${pct(best.return_pct, 0)}; sin las dos mejores,
      la historia sería otra. Es un sistema de «aguanta los latigazos y no te pierdas el ciclo».</p></div>
    <div><span class="stat">CAGR según umbral: ${fmt(cagrAt(0.03))}% – ${fmt(cagrAt(0.08))}%</span>
      <h3>El parámetro manda demasiado</h3>
      <p>Con umbral de calma de 3% el CAGR fue ${fmt(cagrAt(0.03))}%; con 4%, ${fmt(cagrAt(0.04))}%;
      con 8%, ${fmt(cagrAt(0.08))}%. Esa dispersión es la firma de un resultado frágil:
      el 5% «base» no tiene nada de mágico. Mueve el control y compruébalo.</p></div>`;
}

function renderDecay() {
  const d = D.decay;
  $("decay-intro").innerHTML =
    `Desde ${d.start}, SOXX (el ETF sin apalancar que replica el mismo índice que SOXL) se multiplicó por ` +
    `<strong>${fmt(d.soxx_multiple, 1)}×</strong> y SOXL por <strong>${fmt(d.soxl_multiple, 1)}×</strong>. ` +
    `Un 3x diario hipotético sobre SOXX, sin comisiones ni costo de financiamiento, habría llegado a ` +
    `<strong>${fmt(d.hypo3x_soxx_multiple, 0)}×</strong>. La distancia entre el hipotético y SOXL es lo que ` +
    `costó replicar el 3x en la vida real (comisiones, financiamiento del apalancamiento y dividendos que el ` +
    `hipotético sí reinvierte), no un índice distinto. ` +
    `La lección de fondo: <strong>3x diario no es 3 veces el retorno de largo plazo</strong>.`;
  $("decay-years").querySelector("tbody").innerHTML = d.years.map(y =>
    `<tr><td>${y.year}</td><td class="${y.soxx_pct >= 0 ? "pos" : "neg"}">${pct(y.soxx_pct)}</td>` +
    `<td class="${y.soxl_pct >= 0 ? "pos" : "neg"}">${pct(y.soxl_pct)}</td>` +
    `<td>${pct(3 * y.soxx_pct)}</td></tr>`).join("");
}

function renderSector() {
  $("sector-intro").innerHTML =
    `Entre ${S.start} y ${S.end}, tecnología (XLK) multiplicó por <strong>${fmt(S.XLK.multiple, 1)}×</strong> ` +
    `y consumo defensivo (XLP) por <strong>${fmt(S.XLP.multiple, 1)}×</strong> (SPY: ${fmt(S.SPY.multiple, 1)}×). ` +
    `El ratio XLK/XLP está en el percentil <strong>${fmt(S.ratio_percentile, 0)}</strong> de su historia ` +
    `(máximo ${fmt(S.ratio_max, 2)} el ${S.ratio_max_date}; mínimo ${fmt(S.ratio_min, 2)} el ${S.ratio_min_date}). ` +
    `En ventanas rodantes de 12 meses, XLK ganó ${fmt(S.rolling12m.xlk_wins_pct)}% de las veces; ` +
    `en los últimos 12 meses: XLP ${pct(S.rolling12m.xlp_now_pct)} vs XLK ${pct(S.rolling12m.xlk_now_pct)}. ` +
    `Correlación rodante actual (252 sesiones): ${fmt(S.corr252_now, 2)} frente a una mediana histórica de ${fmt(S.corr252_median, 2)}. ` +
    `Medir la rotación no es predecirla: el ratio extremo describe el pasado, no promete reversión.`;
  $("sector-caption").textContent = `XLP vs XLK vs SPY, ${S.start} → ${S.end}, precios ajustados`;
  const row = (n, x) => `<tr><td>${n}</td><td>${fmt(x.multiple, 2)}×</td><td>${fmt(x.cagr_pct, 2)}%</td>` +
    `<td>${fmt(x.vol_pct)}%</td><td class="neg">${fmt(x.max_drawdown_pct)}%</td></tr>`;
  $("sector-table").querySelector("tbody").innerHTML =
    row("XLK tecnología", S.XLK) + row("XLP defensivo", S.XLP) + row("SPY", S.SPY);
  $("sector-years").querySelector("tbody").innerHTML = S.years.map(y =>
    `<tr><td>${y.year}</td><td class="${y.xlp_pct >= 0 ? "pos" : "neg"}">${pct(y.xlp_pct)}</td>` +
    `<td class="${y.xlk_pct >= 0 ? "pos" : "neg"}">${pct(y.xlk_pct)}</td><td>${y.winner}</td></tr>`).join("");
}

/* ---------- controles ---------- */
const seg = $("vol-seg");
VOLS.forEach(v => {
  const b = document.createElement("button");
  b.type = "button"; b.textContent = fmt(v * 100, 0) + "%";
  b.setAttribute("aria-pressed", String(v === state.vol));
  b.addEventListener("click", () => {
    state.vol = v;
    seg.querySelectorAll("button").forEach(x =>
      x.setAttribute("aria-pressed", String(x === b)));
    renderStats(); equityChart.reset(); ddChart.reset();
  });
  seg.appendChild(b);
});
$("cost").addEventListener("input", e => {
  state.costIdx = +e.target.value;
  renderStats(); equityChart.reset(); ddChart.reset();
});
["show-soxl", "show-spy", "log-scale"].forEach(id =>
  $(id).addEventListener("change", () => equityChart.reset()));
$("controls").addEventListener("submit", e => e.preventDefault());

renderHero(); renderStats(); renderReading(); renderDecay(); renderSector();
equityChart.draw(); ddChart.draw(); decayChart.draw(); sectorChart.draw();

/* helpers compartidos con risk.js (secciones VII–IX) */
window.FA = { makeChart, fmt, pct, $ };
