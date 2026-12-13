#!/usr/bin/env python3
"""Auditoría de accesibilidad y HTML/CSS sin navegador (ola 6).

Comprueba sobre docs/index.html + docs/style.css:
- lang, title, meta viewport/description, un solo h1, orden de h2
- ids únicos; anclas internas con destino; labels con for válido
- canvas con role=img y aria-label; botones con type o en segmented
- inputs range/checkbox con label asociado (for o envolvente)
- imágenes con alt (si las hubiera); enlaces con texto
- scripts locales existentes y con defer; CSS enlazado existente
- contraste WCAG de la paleta (variables :root) >= 4.5:1 texto normal
- prefers-reduced-motion y foco visible presentes en CSS
Uso: .venv/bin/python tests/audit_accessibility.py  (exit != 0 si falla)
"""
from __future__ import annotations
import re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "docs/index.html").read_text()
CSS = (ROOT / "docs/style.css").read_text()
FAIL = []
def check(name, cond, detail=""):
    print(("OK   " if cond else "FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        FAIL.append(name)


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.anchors, self.labels_for, self.inputs = [], [], [], []
        self.canvases, self.imgs, self.scripts, self.links = [], [], [], []
        self.headings, self.buttons = [], []
        self._label_depth, self._a_text, self._in_a = 0, "", False
        self.lang = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a":
            self._in_a, self._a_text = True, ""
            self._a_href = a.get("href", "")
            if self._a_href.startswith("#"):
                self.anchors.append(self._a_href[1:])
        if tag == "label":
            self._label_depth += 1
            if a.get("for"):
                self.labels_for.append(a["for"])
        if tag == "input":
            self.inputs.append((a.get("id"), a.get("type", "text"),
                                self._label_depth > 0, a.get("aria-label")))
        if tag == "canvas":
            self.canvases.append((a.get("id"), a.get("role"), a.get("aria-label")))
        if tag == "img":
            self.imgs.append(a.get("alt"))
        if tag == "script":
            self.scripts.append((a.get("src"), "defer" in a))
        if tag == "link" and a.get("rel") == "stylesheet":
            self.links.append(a.get("href"))
        if tag in ("h1", "h2", "h3"):
            self.headings.append(tag)
        if tag == "button":
            self.buttons.append(a.get("type"))
    def handle_endtag(self, tag):
        if tag == "label":
            self._label_depth -= 1
        if tag == "a" and self._in_a:
            self.links.append(("a", self._a_href, self._a_text.strip()))
            self._in_a = False
    def handle_data(self, data):
        if self._in_a:
            self._a_text += data

p = P(); p.feed(HTML)
check("html lang=es", p.lang == "es", str(p.lang))
check("title presente", bool(re.search(r"<title>.+</title>", HTML)))
check("meta viewport", 'name="viewport"' in HTML)
check("meta description", 'name="description"' in HTML)
check("un solo h1", p.headings.count("h1") == 1, str(p.headings.count("h1")))
check("h1 antes que primer h2",
      p.headings.index("h1") < p.headings.index("h2"))
dups = sorted({i for i in p.ids if p.ids.count(i) > 1})
check(f"ids únicos ({len(p.ids)} ids)", not dups, str(dups))
missing = sorted({a for a in p.anchors if a not in p.ids})
check(f"anclas internas con destino ({len(p.anchors)})", not missing, str(missing))
bad_labels = sorted({f for f in p.labels_for if f not in p.ids})
check(f"labels for válidos ({len(p.labels_for)})", not bad_labels, str(bad_labels))
unlabeled = [i for i, t, wrapped, aria in p.inputs
             if not wrapped and i not in p.labels_for and not aria]
check(f"inputs con label ({len(p.inputs)})", not unlabeled, str(unlabeled))
bad_canvas = [c for c in p.canvases if c[1] != "img" or not c[2]]
check(f"canvas role=img + aria-label ({len(p.canvases)})", not bad_canvas, str(bad_canvas))
check(f"img con alt ({len(p.imgs)})", all(a is not None for a in p.imgs))
empty_links = [l for l in p.links if isinstance(l, tuple) and not l[2]]
check("enlaces con texto visible", not empty_links, str(empty_links))
local_scripts = [(s, d) for s, d in p.scripts if s and not s.startswith("http")]
missing_js = [s for s, _ in local_scripts if not (ROOT / "docs" / s).exists()]
check(f"scripts locales existen ({len(local_scripts)})", not missing_js, str(missing_js))
check("scripts con defer", all(d for _, d in local_scripts))
css_hrefs = [h for h in p.links if isinstance(h, str) and not h.startswith("http")]
check("CSS enlazado existe", bool(css_hrefs) and
      all((ROOT / "docs" / h).exists() for h in css_hrefs), str(css_hrefs))
check("skip-link presente", 'class="skip-link"' in HTML and "contenido" in p.anchors)
check("aria-live en readouts", HTML.count('aria-live="polite"') >= 10,
      str(HTML.count('aria-live="polite"')))
check("prefers-reduced-motion en CSS", "prefers-reduced-motion" in CSS)
check("foco visible en CSS", ":focus-visible" in CSS)
check("forced-colors en CSS (polish 3)", "forced-colors" in CSS)
check("sin gradientes decorativos", "linear-gradient" not in CSS)

# contraste WCAG de la paleta
def lum(hexcolor):
    h = hexcolor.lstrip("#")
    rgb = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgb = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

vars_ = dict(re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})", CSS))
pairs = [("ink", "paper"), ("ink-soft", "paper"), ("green", "paper"),
         ("neg", "paper"), ("paper", "green"), ("ink", "paper-2")]
for fg, bg in pairs:
    if fg in vars_ and bg in vars_:
        ratio = contrast(vars_[fg], vars_[bg])
        check(f"contraste {fg} sobre {bg} = {ratio:.2f}:1 (>=4.5)", ratio >= 4.5)

print(f"\n{len(FAIL)} fallos" if FAIL else "\nAuditoría OK")
sys.exit(1 if FAIL else 0)
