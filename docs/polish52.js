"use strict";
/* Polish 52 (ola 55) — sigue a polish51 sin tocar números:
   distintivo «nuevo» movido a las 4 secciones de la ola 55,
   barra de la tira con buscador sin acentos, filtro
   «solo nuevas» ya con las de la ola 55, conteo en vivo,
   botón para limpiar la búsqueda y saltos a la nueva
   anterior/siguiente (teclas «p»/«n»). Rutas limpias
   /macro/ y /estrategias/ actualizadas a la ola 55.
   Lote histórico humanizado: 24 titulares/takeaways
   (CCXI–CCXXXIV) reescritos sin cambiar cifras.
   Todo progresivo: sin JS la tira se ve entera.
   Sin gradientes ni dependencias nuevas. */
(function () {
  const NEW_IDS = ["pce-electricidad-detalle",
                   "estructuras-educacion-energia",
                   "indonesia-eido-asea", "dhs-vym"];

  /* Polish 52 (ola 55) — sigue a polish51 sin tocar números:
   distintivo «nuevo» movido a las 4 secciones de la ola 55,
   barra de la tira con buscador sin acentos, filtro
   «solo nuevas» ya con las de la ola 55, conteo en vivo,
   botón para limpiar la búsqueda y saltos a la nueva
   anterior/siguiente (teclas «p»/«n»). Rutas limpias
   /macro/ y /estrategias/ actualizadas a la ola 55.
   Lote histórico humanizado: 24 titulares/takeaways
   (CCXI–CCXXXIV) reescritos sin cambiar cifras.
   Todo progresivo: sin JS la tira se ve entera.
   Sin gradientes ni dependencias nuevas. */
  function normalizeText(t) {
    return String(t || "").toLowerCase()
      .normalize("NFD").replace(/[̀-ͯ]/g, "").trim();
  }
  function matchesQuery(text, query) {
    const q = normalizeText(query);
    if (!q) return true;
    return q.split(/\s+/).every(word =>
      normalizeText(text).indexOf(word) !== -1);
  }
  function filterItems(items, query, onlyNew) {
    return items.filter(it =>
      matchesQuery(it.text, query) &&
      (!onlyNew || NEW_IDS.indexOf(it.id) !== -1));
  }
  function countLabel(shown, total) {
    return shown === total
      ? total + " secciones en la tira"
      : shown + " de " + total + " secciones";
  }
  function isNewSection(id) { return NEW_IDS.indexOf(id) !== -1; }
  function nextNewId(currentId) {
    const i = NEW_IDS.indexOf(currentId);
    return NEW_IDS[(i + 1) % NEW_IDS.length];
  }
  function prevNewId(currentId) {
    const i = NEW_IDS.indexOf(currentId);
    return NEW_IDS[(i - 1 + NEW_IDS.length) % NEW_IDS.length];
  }
  function hasActiveFilter(query, onlyNew) {
    return normalizeText(query) !== "" || !!onlyNew;
  }
  window.FA_POLISH52 = { normalizeText, matchesQuery, filterItems,
                         countLabel, isNewSection, nextNewId,
                         prevNewId, hasActiveFilter, NEW_IDS };

  if (typeof document.querySelectorAll !== "function") return;
  const strip = document.querySelector(".edition-strip");
  if (!strip || !strip.querySelectorAll) return;
  const links = Array.prototype.slice.call(
    strip.querySelectorAll("a"));
  if (!links.length) return;

  /* Polish 52 (ola 55) — sigue a polish51 sin tocar números:
   distintivo «nuevo» movido a las 4 secciones de la ola 55,
   barra de la tira con buscador sin acentos, filtro
   «solo nuevas» ya con las de la ola 55, conteo en vivo,
   botón para limpiar la búsqueda y saltos a la nueva
   anterior/siguiente (teclas «p»/«n»). Rutas limpias
   /macro/ y /estrategias/ actualizadas a la ola 55.
   Lote histórico humanizado: 24 titulares/takeaways
   (CCXI–CCXXXIV) reescritos sin cambiar cifras.
   Todo progresivo: sin JS la tira se ve entera.
   Sin gradientes ni dependencias nuevas. */
  links.forEach(a => {
    const href = a.getAttribute && a.getAttribute("href");
    if (!href || href[0] !== "#") return;
    const id = href.slice(1);
    a.classList.remove("strip-new");
    const old = a.querySelector && a.querySelector(".strip-badge");
    if (old && old.remove) old.remove();
    if (isNewSection(id)) {
      a.classList.add("strip-new");
      const badge = document.createElement("em");
      badge.className = "strip-badge";
      badge.textContent = "nuevo";
      a.appendChild(badge);
    }
  });

  if (!strip.parentNode ||
      typeof document.createTextNode !== "function") return;

  /* Polish 52 (ola 55) — sigue a polish51 sin tocar números:
   distintivo «nuevo» movido a las 4 secciones de la ola 55,
   barra de la tira con buscador sin acentos, filtro
   «solo nuevas» ya con las de la ola 55, conteo en vivo,
   botón para limpiar la búsqueda y saltos a la nueva
   anterior/siguiente (teclas «p»/«n»). Rutas limpias
   /macro/ y /estrategias/ actualizadas a la ola 55.
   Lote histórico humanizado: 24 titulares/takeaways
   (CCXI–CCXXXIV) reescritos sin cambiar cifras.
   Todo progresivo: sin JS la tira se ve entera.
   Sin gradientes ni dependencias nuevas. */
  const oldBar = document.querySelector(".strip-tools");
  if (oldBar && oldBar.remove) oldBar.remove();
  const bar = document.createElement("div");
  bar.className = "strip-tools strip-tools-52";
  const label = document.createElement("label");
  label.className = "strip-search-label";
  label.textContent = "Buscar en la edición ";
  const input = document.createElement("input");
  input.type = "search";
  input.className = "strip-search";
  input.setAttribute("aria-label",
    "Buscar secciones de la edición (tecla / para enfocar)");
  input.setAttribute("placeholder", "p. ej. Indonesia, electricidad, dividendo…");
  label.appendChild(input);
  const onlyLabel = document.createElement("label");
  onlyLabel.className = "strip-only-new";
  const only = document.createElement("input");
  only.type = "checkbox";
  onlyLabel.appendChild(only);
  onlyLabel.appendChild(document.createTextNode(" Solo nuevas"));
  const jump = document.createElement("button");
  jump.type = "button";
  jump.className = "strip-jump-new";
  jump.textContent = "Ir a la siguiente nueva (n)";
  const prev = document.createElement("button");
  prev.type = "button";
  prev.className = "strip-jump-new strip-jump-prev";
  prev.textContent = "Ir a la nueva anterior (p)";
  const clear = document.createElement("button");
  clear.type = "button";
  clear.className = "strip-jump-new strip-clear";
  clear.textContent = "Limpiar búsqueda";
  clear.hidden = true;
  const count = document.createElement("p");
  count.className = "strip-count mono";
  count.setAttribute("aria-live", "polite");
  bar.appendChild(label);
  bar.appendChild(onlyLabel);
  bar.appendChild(prev);
  bar.appendChild(jump);
  bar.appendChild(clear);
  bar.appendChild(count);
  strip.parentNode.insertBefore(bar, strip);

  function applyFilter() {
    const items = links.map(a => ({
      id: (a.getAttribute("href") || "#").slice(1),
      text: a.textContent || "",
      el: a,
    }));
    const shown = filterItems(items, input.value, only.checked);
    const shownSet = {};
    shown.forEach(it => { shownSet[it.id] = true; });
    items.forEach(it => { it.el.hidden = !shownSet[it.id]; });
    count.textContent = countLabel(shown.length, items.length);
    clear.hidden = !hasActiveFilter(input.value, only.checked);
  }
  input.addEventListener("input", applyFilter);
  only.addEventListener("change", applyFilter);
  applyFilter();

  let currentNew = null;
  function jumpToNew(step) {
    currentNew = step < 0 ? prevNewId(currentNew)
                          : nextNewId(currentNew);
    const target = document.getElementById &&
      document.getElementById(currentNew);
    if (target && target.scrollIntoView) {
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    }
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, "", "#" + currentNew);
    }
  }
  jump.addEventListener("click", () => jumpToNew(1));
  prev.addEventListener("click", () => jumpToNew(-1));
  clear.addEventListener("click", () => {
    input.value = "";
    only.checked = false;
    applyFilter();
    input.focus();
  });

  document.addEventListener("keydown", e => {
    const tag = e.target && e.target.tagName;
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") {
      if (e.key === "Escape" && document.activeElement === input) {
        input.value = "";
        only.checked = false;
        applyFilter();
        input.blur();
      }
      return;
    }
    if (e.key === "/") {
      e.preventDefault();
      input.focus();
    } else if (e.key === "n" || e.key === "N") {
      jumpToNew(1);
    } else if (e.key === "p" || e.key === "P") {
      jumpToNew(-1);
    }
  });
})();
