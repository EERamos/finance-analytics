/* Gráficas canvas de la serie backtests: líneas con cursor, barras, histograma. */
(function () {
  "use strict";
  const INK = "#191d17", HAIR = "#c9c0a6";
  function setup(c) {
    const dpr = window.devicePixelRatio || 1, w = c.clientWidth || 960, h = 420;
    c.width = w * dpr; c.height = h * dpr; c.style.height = h + "px";
    const x = c.getContext("2d"); x.scale(dpr, dpr);
    x.font = "12px 'IBM Plex Mono',monospace";
    return { x, w, h, p: 58 };
  }
  function tip(c) {
    let t = c.parentNode.querySelector(".bt-tip");
    if (!t) { t = document.createElement("div"); t.className = "bt-tip";
      t.style.cssText = "position:absolute;pointer-events:none;background:#191d17;color:#f3eee1;" +
        "font:12px 'IBM Plex Mono',monospace;padding:6px 9px;display:none;white-space:pre;z-index:3";
      c.parentNode.style.position = "relative"; c.parentNode.appendChild(t); }
    return t;
  }
  window.btLine = function (id, dates, series, opts) {
    opts = opts || {}; const c = document.getElementById(id); if (!c) return;
    function draw(hover) {
      const { x, w, h, p } = setup(c);
      const all = series.flatMap(s => s.values);
      let lo = Math.min(...all), hi = Math.max(...all);
      const tr = opts.log ? Math.log10 : v => v;
      if (!opts.log) lo = Math.min(lo, 0);
      const X = i => p + i / (dates.length - 1) * (w - p - 14);
      const Y = v => h - 34 - (tr(v) - tr(Math.max(lo, 1e-9))) /
        (tr(hi) - tr(Math.max(lo, 1e-9))) * (h - 70);
      x.strokeStyle = HAIR; x.fillStyle = INK;
      [0, .25, .5, .75, 1].forEach(f => {
        const v = opts.log ? Math.pow(10, tr(Math.max(lo,1e-9)) + f * (tr(hi) - tr(Math.max(lo,1e-9))))
                           : lo + f * (hi - lo);
        x.beginPath(); x.moveTo(p, Y(v)); x.lineTo(w - 14, Y(v)); x.stroke();
        x.fillText(Math.round(v), 8, Y(v) + 4); });
      x.fillText(dates[0].slice(0, 4), p, h - 12);
      x.fillText(dates.at(-1).slice(0, 4), w - 52, h - 12);
      series.forEach(s => { x.beginPath();
        s.values.forEach((v, i) => i ? x.lineTo(X(i), Y(v)) : x.moveTo(X(i), Y(v)));
        x.strokeStyle = s.color; x.lineWidth = s.width || 2; x.stroke(); });
      if (hover != null) { x.strokeStyle = INK; x.lineWidth = 1;
        x.beginPath(); x.moveTo(X(hover), 20); x.lineTo(X(hover), h - 34); x.stroke();
        series.forEach(s => { x.fillStyle = s.color; x.beginPath();
          x.arc(X(hover), Y(s.values[hover]), 4, 0, 7); x.fill(); }); }
      // leyenda
      let lx = p; series.forEach(s => { x.fillStyle = s.color;
        x.fillRect(lx, 6, 18, 4); x.fillStyle = INK;
        x.fillText(s.label, lx + 23, 12); lx += 30 + x.measureText(s.label).width + 18; });
    }
    draw(null);
    c.addEventListener("mousemove", e => {
      const r = c.getBoundingClientRect(), p = 58;
      const i = Math.round((e.clientX - r.left - p) / (r.width - p - 14) * (dates.length - 1));
      if (i < 0 || i >= dates.length) return; draw(i);
      const t = tip(c); t.style.display = "block";
      t.textContent = dates[i] + "\n" + series.map(s =>
        s.label + ": " + s.values[i].toFixed(1)).join("\n");
      t.style.left = Math.min(e.clientX - r.left + 14, r.width - 190) + "px";
      t.style.top = (e.clientY - r.top + 12) + "px"; });
    c.addEventListener("mouseleave", () => { draw(null); tip(c).style.display = "none"; });
    window.addEventListener("resize", () => draw(null));
  };
  window.btBars = function (id, labels, values, unit) {
    const c = document.getElementById(id); if (!c) return;
    const { x, w, h, p } = setup(c);
    const hi = Math.max(...values, 0), lo = Math.min(...values, 0);
    const Y = v => 26 + (hi - v) / (hi - lo || 1) * (h - 80);
    x.strokeStyle = INK; x.beginPath(); x.moveTo(p, Y(0)); x.lineTo(w - 10, Y(0)); x.stroke();
    const bw = (w - p - 14) / values.length;
    values.forEach((v, i) => { x.fillStyle = v >= 0 ? "#14532d" : "#8c2f1b";
      x.fillRect(p + i * bw + 1, Math.min(Y(v), Y(0)), Math.max(bw - 2, 1),
                 Math.abs(Y(v) - Y(0)) || 1);
      if (i % Math.ceil(values.length / 12) === 0) { x.fillStyle = INK;
        x.fillText(labels[i], p + i * bw, h - 12); } });
    x.fillStyle = INK; x.fillText(hi.toFixed(0) + (unit || "%"), 8, Y(hi) + 4);
    x.fillText(lo.toFixed(0) + (unit || "%"), 8, Y(lo) + 4);
    c.setAttribute("aria-label", "Barras: máximo " + hi.toFixed(1) +
      ", mínimo " + lo.toFixed(1));
  };
  window.btHist = function (id, edges, counts) {
    const labels = edges.slice(0, -1).map(v => v.toFixed(0));
    const c = document.getElementById(id); if (!c) return;
    const { x, w, h, p } = setup(c), hi = Math.max(...counts);
    const bw = (w - p - 14) / counts.length;
    counts.forEach((v, i) => { const mid = (edges[i] + edges[i + 1]) / 2;
      x.fillStyle = mid > 0 ? "#14532d" : "#8c2f1b";
      const bh = v / hi * (h - 90);
      x.fillRect(p + i * bw + 1, h - 44 - bh, Math.max(bw - 2, 1), bh); });
    // línea del cero
    const zi = edges.findIndex((e, i) => i && edges[i - 1] < 0 && e >= 0);
    if (zi > 0) { const zx = p + (zi - 1 + (0 - edges[zi - 1]) /
        (edges[zi] - edges[zi - 1])) * bw;
      x.strokeStyle = INK; x.beginPath(); x.moveTo(zx, 20); x.lineTo(zx, h - 44); x.stroke();
      x.fillStyle = INK; x.fillText("0%", zx - 8, h - 26); }
    x.fillStyle = INK;
    x.fillText(edges[0].toFixed(0) + "%", p, h - 26);
    x.fillText("+" + edges.at(-1).toFixed(0) + "%", w - 60, h - 26);
    x.fillText("← ganó DCA        ganó lump sum →", p + 70, 16);
    c.setAttribute("aria-label", "Histograma de " + counts.reduce((a, b) => a + b, 0) +
      " ventanas; verde a la derecha del cero: ganó invertir de golpe.");
  };
  window.btTable = function (id, head, rows) {
    document.getElementById(id).innerHTML = "<table><thead><tr>" +
      head.map(h => "<th>" + h + "</th>").join("") + "</tr></thead><tbody>" +
      rows.map(r => "<tr>" + r.map(v => "<td>" + v + "</td>").join("") +
        "</tr>").join("") + "</tbody></table>";
  };
})();
