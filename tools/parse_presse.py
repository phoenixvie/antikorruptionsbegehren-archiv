"""Wandelt die archivierten APA-OTS-Aussendungen in data/presse.json um (bereinigtes HTML)."""
import json, glob, re, html, pathlib, sys
from urllib.parse import urlsplit
from html.parser import HTMLParser

root = pathlib.Path(__file__).resolve().parent.parent
ALLOWED = {"p", "br", "b", "strong", "i", "em", "ul", "ol", "li", "a", "h2", "h3", "h4", "blockquote"}
MAP = {"b": "strong", "i": "em", "h2": "h3", "h4": "h3"}

class San(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.out = []
    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED: return
        t = MAP.get(tag, tag)
        if t == "a":
            href = dict(attrs).get("href", "")
            if not href.startswith(("http://", "https://")): self.out.append("<a>"); return
            self.out.append(f'<a href="{html.escape(href)}" rel="noopener">'); return
        self.out.append(f"<{t}>")
    def handle_endtag(self, tag):
        if tag in ALLOWED and tag != "br": self.out.append(f"</{MAP.get(tag, tag)}>")
    def handle_data(self, d): self.out.append(html.escape(d, quote=False))

def sanitize(h):
    s = San(); s.feed(h); out = "".join(s.out)
    out = out.replace("\xa0", " ")
    out = re.sub(r"<(strong|em)>\s*</\1>", "", out)
    out = re.sub(r"<p>\s*(<br>\s*)*</p>", "", out)
    out = re.sub(r"(<br>\s*)+</p>", "</p>", out)
    out = re.sub(r"<p>\s*Weitere Bilder in der APA-Fotogalerie\s*</p>", "", out)
    return out.strip()

def plain(h):
    return html.unescape(re.sub(r"<[^>]+>", " ", h)).replace("\xa0", " ")

def galerie(u):
    """Nur https-Adressen der APA-Fotogalerie (die Adresse stammt aus fremden Daten)."""
    t = urlsplit(u or "")
    return u if t.scheme == "https" and t.netloc in ("www.apa-fotoservice.at", "apa-fotoservice.at") else None

items, unerkannt = [], []
for f in sorted(glob.glob(str(root / "quellen/presse/ots-json/*.json"))):
    st = json.load(open(f, encoding="utf-8"))
    r = None
    for v in st.values():
        if isinstance(v, dict) and isinstance(v.get("b"), dict) and isinstance(v["b"].get("result"), dict) and "articleHtml" in v["b"]["result"]:
            r = v["b"]["result"]
    if not r or not r.get("articleHtml") or not r.get("date") or not (r.get("title") or {}).get("content"):
        unerkannt.append(pathlib.Path(f).name); continue
    key = pathlib.Path(f).name.split(".")[0]
    title = (r.get("title") or {}).get("content", "").strip()
    lead = (r.get("lead") or {}).get("content", "").strip()
    body = sanitize(r.get("articleHtml", ""))
    if title.lower().startswith(("aviso", "einladung")):
        art = "termin"
    elif title.lower().startswith("korrektur"):
        art = "korrektur"
    else:
        art = "presse"
    slug = re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-")
    text = plain(body)
    items.append({
        "id": key, "slug": slug, "datum": r.get("date"), "zeit": (r.get("time") or "")[:5],
        "titel": re.sub(r"\s{2,}", " ", title), "lead": lead, "art": art,
        "html": body, "kurz": re.sub(r"\s+", " ", text).strip()[:260],
        "woerter": len(text.split()),
        "ots_url": f"https://www.ots.at/presseaussendung/{key}",
        "fotogalerie": galerie(r.get("apafsGalleryUrl")),
    })

items.sort(key=lambda x: (x["datum"], x["zeit"]))
# Nie eine gute Liste durch eine leere oder unvollständige ersetzen
ziel = root / "data/presse.json"
bisher = {x["id"] for x in json.loads(ziel.read_text(encoding="utf-8"))} if ziel.exists() else set()
fehlend = sorted(bisher - {x["id"] for x in items})
if not items or unerkannt or fehlend:
    sys.exit(f"Abgebrochen, data/presse.json unverändert: {len(items)} Aussendungen gelesen, nicht erkannt: {unerkannt or 'keine'}, gegenüber bisher fehlend: {fehlend or 'keine'}")
ziel.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(items), {a: sum(1 for i in items if i["art"] == a) for a in ("presse", "termin", "korrektur")})
