"use strict";
/* Polish 42 (ola 45) — sigue a polish41 sin tocar números:
   botón para copiar el enlace de cada sección, tira de
   edición con la sección activa marcada y distintivo
   «nuevo» en las 4 secciones de la ola. Todo progresivo:
   sin JS el contenido se ve igual. Sin gradientes ni
   dependencias nuevas. */
(function () {
  const NEW_IDS = ["pce-sin-fines-lucro", "estructuras-alojamiento-salud",
                   "india-inda-indy", "vig-vym"];

  /* ---------- helpers puros (validados en validate_wave45) ---------- */
  function sectionHash(id) { return "#" + id; }
  function copyLabel(copied) {
    return copied ? "Enlace copiado" : "Copiar enlace";
  }
  function isNewSection(id) { return NEW_IDS.indexOf(id) !== -1; }
  window.FA_POLISH42 = { sectionHash, copyLabel, isNewSection, NEW_IDS };

  if (typeof document.querySelectorAll !== "function") return;

  /* ---------- distintivo «nuevo» en la tira ---------- */
  document.querySelectorAll(".edition-strip a").forEach(a => {
    const href = a.getAttribute && a.getAttribute("href");
    if (!href || href[0] !== "#") return;
    if (isNewSection(href.slice(1))) {
      a.classList.add("strip-new");
      const badge = document.createElement("em");
      badge.className = "strip-badge";
      badge.textContent = "nuevo";
      a.appendChild(badge);
    }
  });

  /* ---------- copiar enlace por sección ---------- */
  document.querySelectorAll("main .section").forEach(sec => {
    if (!sec.id) return;
    const h2 = sec.querySelector && sec.querySelector("h2");
    if (!h2 || typeof document.createElement !== "function") return;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "section-link";
    btn.textContent = copyLabel(false);
    btn.setAttribute("aria-label",
      "Copiar enlace a esta sección (" + sectionHash(sec.id) + ")");
    btn.addEventListener("click", () => {
      const url = (window.location && window.location.href
        ? window.location.href.split("#")[0] : "") + sectionHash(sec.id);
      const done = () => {
        btn.textContent = copyLabel(true);
        if (typeof window.setTimeout === "function") {
          window.setTimeout(() => { btn.textContent = copyLabel(false); }, 1800);
        }
      };
      if (window.navigator && window.navigator.clipboard &&
          window.navigator.clipboard.writeText) {
        window.navigator.clipboard.writeText(url).then(done, () => {
          window.location.hash = sec.id; done();
        });
      } else if (window.location) {
        window.location.hash = sec.id; done();
      }
    });
    h2.appendChild(btn);
  });

  /* ---------- sección activa en la tira ---------- */
  if (typeof IntersectionObserver === "function") {
    const links = {};
    document.querySelectorAll(".edition-strip a").forEach(a => {
      const href = a.getAttribute && a.getAttribute("href");
      if (href && href[0] === "#") links[href.slice(1)] = a;
    });
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting || !e.target.id) return;
        Object.keys(links).forEach(id =>
          links[id].classList.toggle("strip-active", id === e.target.id));
      });
    }, { rootMargin: "-30% 0px -60% 0px" });
    document.querySelectorAll("main .section").forEach(sec => {
      if (sec.id && links[sec.id]) io.observe(sec);
    });
  }
})();
