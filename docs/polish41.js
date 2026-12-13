"use strict";
/* Polish 41 (ola 44) — interacción editorial sin tocar números:
   tema claro/oscuro persistente, ticker con cifras reales de la
   tira de edición (pausable), contadores derivados del DOM,
   count-up del hero, draw-in de gráficas al entrar, descarga
   PNG/CSV de cada gráfica (datos de su propio cfg) y pausa de
   movimiento. Todo progresivo: sin JS o con reduced-motion el
   contenido se ve igual. Sin gradientes ni dependencias. */
(function () {
  const reduced = typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = id => document.getElementById(id);

  /* ---------- helpers puros (validados en validate_wave44) ---------- */
  function buildCsv(dates, series) {
    const esc = v => v == null ? "" : String(v);
    const head = ["fecha"].concat(series.map(s => s.label)).join(",");
    const rows = dates.map((d, i) =>
      [d].concat(series.map(s => esc(s.data[i]))).join(","));
    return head + "\n" + rows.join("\n") + "\n";
  }
  function tickerItems(stripTexts) {
    return stripTexts.filter(t => t && t.trim() && t.trim() !== "—");
  }
  function countUpValue(from, to, t) {
    const e = 1 - Math.pow(1 - t, 3);
    return from + (to - from) * e;
  }
  window.FA_POLISH41 = { buildCsv, tickerItems, countUpValue };

  /* ---------- tema claro/oscuro ---------- */
  const root = document.documentElement;
  function applyTheme(theme) {
    if (root && root.dataset) root.dataset.theme = theme;
    const btn = $("theme-toggle");
    if (btn) {
      btn.setAttribute("aria-pressed", String(theme === "dark"));
      btn.textContent = theme === "dark" ? "Tema claro" : "Tema oscuro";
    }
    try { window.localStorage.setItem("fa-theme", theme); } catch (e) { /* sin storage */ }
  }
  let initial = "light";
  try {
    initial = window.localStorage.getItem("fa-theme") ||
      (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
        ? "dark" : "light");
  } catch (e) { initial = "light"; }
  applyTheme(initial === "dark" ? "dark" : "light");
  const themeBtn = $("theme-toggle");
  if (themeBtn) themeBtn.addEventListener("click", () => {
    applyTheme(root.dataset && root.dataset.theme === "dark" ? "light" : "dark");
    window.dispatchEvent(new window.Event("resize")); /* redibuja canvas con tema */
  });

  /* ---------- pausa de movimiento ---------- */
  const motionBtn = $("motion-toggle");
  if (motionBtn) {
    if (reduced) {
      motionBtn.textContent = "Movimiento reducido";
      motionBtn.setAttribute("aria-pressed", "true");
      if (root.classList) root.classList.add("motion-paused");
    }
    motionBtn.addEventListener("click", () => {
      const paused = root.classList && root.classList.toggle("motion-paused");
      motionBtn.setAttribute("aria-pressed", String(!!paused));
      motionBtn.textContent = paused ? "Reanudar movimiento" : "Pausar movimiento";
    });
  }

  /* ---------- ticker de cifras reales (tira de edición) ---------- */
  const track = $("ticker-track");
  if (track && typeof document.querySelectorAll === "function") {
    const texts = [];
    document.querySelectorAll(".edition-strip strong").forEach(el => {
      const label = el.parentElement && el.parentElement.querySelector("span");
      texts.push((label ? label.textContent + " · " : "") + el.textContent);
    });
    const items = tickerItems(texts).slice(-24);
    if (items.length) {
      const html = items.map(t => `<span class="ticker-item">${t}</span>`).join("");
      track.innerHTML = html + `<span aria-hidden="true">${html}</span>`;
      const wrap = $("ticker");
      if (wrap) wrap.hidden = false;
    }
  }

  /* ---------- contadores derivados del DOM (reales) ---------- */
  const counters = $("live-counters");
  if (counters && typeof document.querySelectorAll === "function") {
    const sections = document.querySelectorAll("main .section").length;
    const charts = document.querySelectorAll("canvas").length;
    const strip = document.querySelectorAll(".edition-strip a").length;
    counters.innerHTML =
      `<span><strong data-count="${sections}">${sections}</strong> secciones</span>` +
      `<span><strong data-count="${charts}">${charts}</strong> gráficas interactivas</span>` +
      `<span><strong data-count="${strip}">${strip}</strong> titulares en la tira</span>` +
      `<span>crosshair, toggles y sliders en cada análisis</span>`;
  }

  /* ---------- count-up (hero + contadores), exacto al final ---------- */
  function animateCount(el, to, suffix, decimals) {
    if (reduced || typeof window.requestAnimationFrame !== "function") {
      el.textContent = to.toLocaleString("es-MX",
        { minimumFractionDigits: decimals, maximumFractionDigits: decimals }) + suffix;
      return;
    }
    const start = performance.now(), dur = 1100;
    function frame(now) {
      const t = Math.min(1, (now - start) / dur);
      const v = countUpValue(0, to, t);
      el.textContent = v.toLocaleString("es-MX",
        { minimumFractionDigits: decimals, maximumFractionDigits: decimals }) + suffix;
      if (t < 1) window.requestAnimationFrame(frame);
    }
    window.requestAnimationFrame(frame);
  }
  if (typeof document.querySelectorAll === "function" &&
      typeof IntersectionObserver === "function" && !reduced) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        io.unobserve(e.target);
        const raw = e.target.textContent.trim();
        const m = raw.replace(/\./g, "").replace(",", ".")
          .match(/^(-?\d+(?:\.\d+)?)(.*)$/);
        if (m) animateCount(e.target, parseFloat(m[1]), m[2] || "",
                            (m[1].split(".")[1] || "").length);
      });
    }, { threshold: 0.4 });
    document.querySelectorAll("#big-numbers dd, #live-counters strong")
      .forEach(el => io.observe(el));

    /* draw-in de gráficas al entrar en pantalla */
    const cio = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          e.target.classList.add("chart-in");
          cio.unobserve(e.target);
        }
      });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.08 });
    document.querySelectorAll(".chart-block, .hero-viz").forEach(fig => {
      fig.classList.add("chart-draw");
      cio.observe(fig);
    });
  }

  /* ---------- descarga PNG/CSV por gráfica ---------- */
  function download(name, href) {
    const a = document.createElement("a");
    a.href = href; a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
  }
  if (typeof document.querySelectorAll === "function") {
    document.querySelectorAll(".chart-block, .hero-viz").forEach(fig => {
      const canvas = fig.querySelector && fig.querySelector("canvas");
      if (!canvas || !canvas.id) return;
      const bar = document.createElement("div");
      bar.className = "chart-tools";
      const png = document.createElement("button");
      png.type = "button"; png.textContent = "Descargar PNG";
      png.setAttribute("aria-label", "Descargar gráfica " + canvas.id + " como PNG");
      png.addEventListener("click", () => {
        if (canvas.toDataURL) download(canvas.id + ".png", canvas.toDataURL("image/png"));
      });
      const csv = document.createElement("button");
      csv.type = "button"; csv.textContent = "Descargar CSV";
      csv.setAttribute("aria-label", "Descargar datos de la gráfica " + canvas.id + " como CSV");
      csv.addEventListener("click", () => {
        const cfg = canvas._cfg;
        if (!cfg) return;
        const blob = new window.Blob([buildCsv(cfg.dates, cfg.series)],
                                     { type: "text/csv" });
        download(canvas.id + ".csv", window.URL.createObjectURL(blob));
      });
      bar.appendChild(png); bar.appendChild(csv);
      fig.appendChild(bar);
    });
  }
})();
