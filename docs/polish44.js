"use strict";
/* Polish 44 (ola 47) — sigue a polish43 sin tocar números:
   distintivo «nuevo» movido a las 4 secciones de la ola,
   barra de la tira rehecha (buscador sin acentos, filtro
   «solo nuevas» ya con las de la ola 47, conteo en vivo y
   botón para saltar de una nueva a la siguiente, tecla
   «n»). Todo progresivo: sin JS la tira se ve entera.
   Sin gradientes ni dependencias nuevas. */
(function () {
  const NEW_IDS = ["pce-profesional-detalle",
                   "estructuras-comercial-otras",
                   "alemania-ewg-hezu", "spyd-vym"];

  /* ---------- helpers puros (validados en validate_wave47) ---------- */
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
  window.FA_POLISH44 = { normalizeText, matchesQuery, filterItems,
                         countLabel, isNewSection, nextNewId, NEW_IDS };

  if (typeof document.querySelectorAll !== "function") return;
  const strip = document.querySelector(".edition-strip");
  if (!strip || !strip.querySelectorAll) return;
  const links = Array.prototype.slice.call(
    strip.querySelectorAll("a"));
  if (!links.length) return;

  /* ---------- distintivo «nuevo»: fuera el de la ola 46 ---------- */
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

  /* ---------- barra rehecha: buscador + solo nuevas + saltar ---------- */
  const oldBar = document.querySelector(".strip-tools");
  if (oldBar && oldBar.remove) oldBar.remove();
  const bar = document.createElement("div");
  bar.className = "strip-tools strip-tools-44";
  const label = document.createElement("label");
  label.className = "strip-search-label";
  label.textContent = "Buscar en la edición ";
  const input = document.createElement("input");
  input.type = "search";
  input.className = "strip-search";
  input.setAttribute("aria-label",
    "Buscar secciones de la edición (tecla / para enfocar)");
  input.setAttribute("placeholder", "p. ej. Alemania, dividendo, PCE…");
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
  const count = document.createElement("p");
  count.className = "strip-count mono";
  count.setAttribute("aria-live", "polite");
  bar.appendChild(label);
  bar.appendChild(onlyLabel);
  bar.appendChild(jump);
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
  }
  input.addEventListener("input", applyFilter);
  only.addEventListener("change", applyFilter);
  applyFilter();

  let currentNew = null;
  function jumpToNew() {
    currentNew = nextNewId(currentNew);
    const target = document.getElementById &&
      document.getElementById(currentNew);
    if (target && target.scrollIntoView) {
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    }
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, "", "#" + currentNew);
    }
  }
  jump.addEventListener("click", jumpToNew);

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
      jumpToNew();
    }
  });
})();
