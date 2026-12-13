"use strict";
/* Polish ola 4 — progreso de lectura, reveal suave y nav activa.
   Todo progresivo: sin JS (o con prefers-reduced-motion) el contenido
   se ve igual; nada de esto toca los números. */
(function () {
  const reduced = typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* barra de progreso de lectura */
  const bar = document.getElementById("progress");
  function onScroll() {
    if (!bar || !document.documentElement) return;
    const el = document.documentElement;
    const max = (el.scrollHeight || 0) - (window.innerHeight || 0);
    const p = max > 0 ? Math.min(1, Math.max(0, (window.scrollY || 0) / max)) : 0;
    bar.style.transform = "scaleX(" + p.toFixed(4) + ")";
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  if (reduced || typeof IntersectionObserver !== "function" ||
      typeof document.querySelectorAll !== "function") return;

  /* reveal de secciones al entrar en pantalla (una sola vez) */
  const sections = document.querySelectorAll("main .section, .hero");
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add("in");
        io.unobserve(e.target);
      }
    });
  }, { rootMargin: "0px 0px -8% 0px", threshold: 0.04 });
  sections.forEach(s => { s.classList.add("reveal"); io.observe(s); });

  /* enlace de nav de la sección visible */
  const links = {};
  document.querySelectorAll(".mast-nav a").forEach(a => {
    const href = a.getAttribute && a.getAttribute("href");
    if (href && href.charAt(0) === "#") links[href.slice(1)] = a;
  });
  const navIo = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (!e.isIntersecting || !e.target.id) return;
      Object.keys(links).forEach(id =>
        links[id].classList.toggle("active", id === e.target.id));
    });
  }, { rootMargin: "-30% 0px -60% 0px" });
  document.querySelectorAll("main .section[id]").forEach(s => navIo.observe(s));
})();
