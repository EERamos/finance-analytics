"use strict";
/* Polish 43 (ola 46) — sigue a polish42 sin tocar números:
   buscador de la tira de edición (filtra por texto, sin
   acentos, con conteo y tecla «/» para enfocar), distintivo
   «nuevo» movido a las 4 secciones de la ola y filtro
   «solo nuevas». Todo progresivo: sin JS la tira se ve
   entera. Sin gradientes ni dependencias nuevas. */
(function () {
  const NEW_IDS = ["pce-social-religioso", "estructuras-oficina-salud",
                   "japon-ewj-dxj", "hdv-vym"];

  /* ---------- helpers puros (validados en validate_wave46) ---------- */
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
  window.FA_POLISH43 = { normalizeText, matchesQuery, filterItems,
                         countLabel, isNewSection, NEW_IDS };

  if (typeof document.querySelectorAll !== "function") return;
  const strip = document.querySelector(".edition-strip");
  if (!strip) return;
  const links = Array.prototype.slice.call(
    strip.querySelectorAll("a"));

  /* ---------- distintivo «nuevo»: fuera el de la ola 45 ---------- */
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

  /* ---------- buscador + solo nuevas ---------- */
  const bar = document.createElement("div");
  bar.className = "strip-tools";
  const label = document.createElement("label");
  label.className = "strip-search-label";
  label.textContent = "Buscar en la edición ";
  const input = document.createElement("input");
  input.type = "search";
  input.className = "strip-search";
  input.setAttribute("aria-label",
    "Buscar secciones de la edición (tecla / para enfocar)");
  input.setAttribute("placeholder", "p. ej. Japón, dividendo, PCE…");
  label.appendChild(input);
  const onlyLabel = document.createElement("label");
  onlyLabel.className = "strip-only-new";
  const only = document.createElement("input");
  only.type = "checkbox";
  onlyLabel.appendChild(only);
  onlyLabel.appendChild(document.createTextNode(" Solo nuevas"));
  const count = document.createElement("p");
  count.className = "strip-count mono";
  count.setAttribute("aria-live", "polite");
  bar.appendChild(label);
  bar.appendChild(onlyLabel);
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

  document.addEventListener("keydown", e => {
    const tag = e.target && e.target.tagName;
    if (e.key === "/" && tag !== "INPUT" && tag !== "TEXTAREA" &&
        tag !== "SELECT") {
      e.preventDefault();
      input.focus();
    } else if (e.key === "Escape" && document.activeElement === input) {
      input.value = "";
      only.checked = false;
      applyFilter();
      input.blur();
    }
  });
})();
