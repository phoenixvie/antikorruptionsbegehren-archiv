"""Wertet die Wayback-Sicherung von antikorruptionsbegehren.at aus.

Aufruf:  python3 tools/parse_wayback.py <pfad-zum-ordner-wayback>

Erzeugt:
  data/website_beitraege.json  – Blogbeiträge der Website (bereinigtes HTML)
  data/termine.json            – Veranstaltungen aus dem Terminkalender
  data/unterstuetzer.json      – Unterstützer:innen mit Zitat (ohne Fotos)
  data/neos_antwort.json       – einzige erhaltene Partei-Antwort zum Parteien-Check
"""
import sys, re, json, html, pathlib, datetime, difflib, subprocess
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
WB = pathlib.Path(sys.argv[1]).resolve()
HTML = WB / "html"
SITE = "https://antikorruptionsbegehren.at"

# Dokumente, die das Volksbegehren selbst veröffentlicht hat und hier lokal mitgeliefert werden
LOCAL_DOCS = {
    "2021/10/72_Forderungen_Antikorruptionsbegehren.pdf": "72-forderungen.pdf",
    "2021/06/Text_Volksbegehren.pdf": "text-volksbegehren.pdf",
    "2021/08/Text_Volksbegehren.pdf": "text-volksbegehren.pdf",
    "2021/07/B5_Antwort_NEOS.pdf": "parteien-check-antwort-neos.pdf",
    "2021/12/Öffentlicher-Appell_Erklärung-2.pdf": "oeffentlicher-appell-2021-12.pdf",
    "2022/04/Öffentlicher-Appell-Urgenz-040422-cum-annex.pdf": "urgenz-appell-2022-04.pdf",
    "2022/04/Urgenz_Oeffentlicher_Appell.pdf": "urgenz-appell-2022-04.pdf",
    "2022/06/PopularbeschwerdeORF.pdf": "popularbeschwerde-orf-2022-06.pdf",
    "2022/12/Offener-Brief_091222.pdf": "offener-brief-2022-12-09.pdf",
    "2022/12/Offener-Brief_091222_2.pdf": "offener-brief-2022-12-09.pdf",
}

MON = {"jänner": 1, "januar": 1, "februar": 2, "märz": 3, "april": 4, "mai": 5, "juni": 6, "juli": 7,
       "august": 8, "september": 9, "oktober": 10, "november": 11, "dezember": 12}

def read(p):
    return p.read_text(encoding="utf-8", errors="replace")

def map_link(href):
    h = html.unescape(href).strip()
    m = re.match(r"https?://(?:www\.)?antikorruptionsbegehren\.at/wp-content/uploads/(.+)$", h)
    if m:
        key = re.sub(r"\?.*$", "", m.group(1))
        from urllib.parse import unquote
        key = unquote(key)
        if key in LOCAL_DOCS:
            return "@doc/" + LOCAL_DOCS[key]
        return "https://web.archive.org/web/2023/" + h
    if re.match(r"https?://(?:www\.)?antikorruptionsbegehren\.at", h):
        return "https://web.archive.org/web/2023/" + h
    if h.startswith(("http://", "https://", "mailto:")):
        return None if h.startswith("mailto:") else h
    return None

ALLOWED = {"p", "br", "b", "strong", "i", "em", "ul", "ol", "li", "a", "h2", "h3", "h4", "blockquote", "figcaption"}
MAP = {"b": "strong", "i": "em", "h2": "h3", "h4": "h3", "figcaption": "p"}

class San(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.out = []; self.skip = 0; self.a_open = []
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "svg", "noscript", "form", "iframe", "button"):
            self.skip += 1; return
        if self.skip: return
        if tag == "img":
            return
        if tag not in ALLOWED: return
        t = MAP.get(tag, tag)
        if t == "a":
            href = map_link(dict(attrs).get("href", "") or "")
            self.a_open.append(bool(href))
            if href:
                self.out.append(f'<a href="{html.escape(href)}" rel="noopener">')
            return
        self.out.append("<br>" if t == "br" else f"<{t}>")
    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg", "noscript", "form", "iframe", "button"):
            self.skip = max(0, self.skip - 1); return
        if self.skip or tag not in ALLOWED or tag == "br": return
        if tag == "a":
            if self.a_open and self.a_open.pop(): self.out.append("</a>")
            return
        self.out.append(f"</{MAP.get(tag, tag)}>")
    def handle_data(self, d):
        if not self.skip: self.out.append(html.escape(d, quote=False))

def sanitize(fragment):
    s = San(); s.feed(fragment); out = "".join(s.out).replace("\xa0", " ")
    for _ in range(3):
        out = re.sub(r"<(strong|em|p|li|h3|blockquote)>\s*(<br>\s*)*</\1>", "", out)
    out = re.sub(r"(<br>\s*)+</p>", "</p>", out)
    out = re.sub(r"<p>\s*(<br>\s*)+", "<p>", out)
    out = re.sub(r"\s+\n", "\n", out)
    return out.strip()

def plain(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()

def meta(src, prop):
    m = re.search(rf'<meta[^>]+property="{prop}"[^>]+content="([^"]*)"', src)
    return html.unescape(m.group(1)) if m else None

def ohne_doppelten_titel(body, title):
    """Entfernt die erste Überschrift nur, wenn sie der Titel ist; eine echte Zwischenüberschrift bleibt."""
    norm = lambda s: re.sub(r"\W+", "", plain(s)).lower()
    m = re.match(r"\s*<h3>(.*?)</h3>\s*", body, re.S)
    return body[m.end():] if m and norm(m.group(1)) == norm(title) else body

# ------------------------------------------------------------ Blogbeiträge
def blog():
    posts = []
    for f in sorted(HTML.glob("20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]_*.html")):
        if "__" in f.stem:  # Varianten (Erstfassung, fbclid)
            continue
        src = read(f)
        m = re.search(r'<div class="post-content-single">(.*?)<(?:nav|div) class="navigation post-navigation"', src, re.S)
        if not m: print("kein Inhalt:", f.name); continue
        block = m.group(1)
        tm = re.search(r'<h\d[^>]*class="post-title"[^>]*>(.*?)</h\d>', block, re.S)
        title = plain(tm.group(1)) if tm else plain(meta(src, "og:title") or f.stem)
        title = re.sub(r"\s*-\s*Antikorruptionsbegehren\.at$", "", title)
        if tm: block = block.replace(tm.group(0), "")
        body = sanitize(block)
        body = ohne_doppelten_titel(body, title)
        pub = meta(src, "article:published_time") or f.stem[:10]
        docs = sorted(set(re.findall(r'href="@doc/([^"]+)"', body)))
        posts.append({"datum": pub[:10], "slug": f.stem[11:], "titel": title, "html": body,
                      "kurz": plain(body)[:260], "woerter": len(plain(body).split()),
                      "url_alt": f"{SITE}/{pub[:4]}/{pub[5:7]}/{pub[8:10]}/{f.stem[11:]}/", "dokumente": docs})
    return posts

# ------------------------------------------------------------ Termine
def parse_datum(s):
    m = re.search(r"(\d{1,2})\.\s*([A-Za-zäöüÄÖÜ]+)\s+(\d{4})(?:\s+(\d{1,2}:\d{2}))?", s)
    if not m: return None, None
    d = datetime.date(int(m.group(3)), MON[m.group(2).lower()], int(m.group(1)))
    return d.isoformat(), m.group(4)

def termine():
    out = []
    for f in sorted(HTML.glob("termine_termin_*.html")):
        src = read(f)
        m = re.search(r'id="page-content"[^>]*>(.*?)class="footer"', src, re.S)
        if not m: print("kein Inhalt:", f.name); continue
        block = m.group(1)
        title = re.sub(r"\s*-\s*Antikorruptionsbegehren\.at$", "", plain(meta(src, "og:title") or ""))
        txt = plain(block)
        dm = re.search(r"Datum:\s*(.+?)(?:Ort:|Kategorie|$)", txt)
        om = re.search(r"Ort:\s*(.+?)(?:\s{2,}|Kategorie|Proponent|Anmerkung|$)", txt)
        if not dm: continue
        iso, zeit = parse_datum(dm.group(1))
        if not iso: continue
        # Beschreibung: alles nach der Detailliste
        desc_html = ""
        dl = re.search(r'</ul>(.*)', block, re.S)
        if dl:
            desc_html = sanitize(dl.group(1))
            desc_html = re.sub(r"<p>\s*©.*$", "", desc_html, flags=re.S)
        ort = None
        om2 = re.search(r"Ort:\s*</strong>\s*(?:<a[^>]*>)?([^<]+)", block)
        if om2: ort = plain(om2.group(1))
        elif om: ort = om.group(1).strip()
        out.append({"datum": iso, "zeit": zeit, "titel": title, "ort": ort, "html": desc_html,
                    "text": plain(desc_html)[:400], "url_alt": f"{SITE}/termine/termin/{f.stem[len('termine_termin_'):]}/"})
    out.sort(key=lambda x: (x["datum"], x["zeit"] or ""))
    return out

# ------------------------------------------------------------ Unterstützer:innen
def unterstuetzer():
    src = read(HTML / "testimonials.html")
    m = re.search(r'class="page-content"[^>]*>(.*?)class="footer"', src, re.S)
    block = m.group(1)
    text = re.sub(r"<img[^>]*>", "\n@@IMG@@\n", block)
    text = re.sub(r"<br\s*/?>|</p>|</h\d>|</div>|</figcaption>|</strong>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", text)).replace("\xa0", " ")
    chunks = text.split("@@IMG@@")[1:]
    people = []
    for c in chunks:
        lines = [l.strip() for l in c.split("\n") if l.strip()]
        if not lines: continue
        credit = None
        if lines[0].lower().startswith("foto"):
            credit = lines.pop(0)
        if len(lines) < 2: continue
        name = lines[0]
        rest = lines[1:]
        qi = next((i for i, l in enumerate(rest) if l.startswith(("„", '"', "»", "“"))), None)
        if qi is None: continue
        funktion = " ".join(rest[:qi]).strip()
        zitat = " ".join(rest[qi:]).strip()
        zitat = re.split(r"\s©\s|\s+Kontakt und Impressum", zitat)[0].strip()
        zitat = re.sub(r"\s*<.*$", "", zitat, flags=re.S)
        zitat = zitat.strip("„“\"»« ")
        nm = re.match(r"(.*?)([A-ZÄÖÜ][A-ZÄÖÜß\-]+(?:\s[A-ZÄÖÜ][A-ZÄÖÜß\-]+)*)\s*(.*)$", name)
        if nm and nm.group(2):
            nachname = nm.group(2).title().replace("-", "-")
            name = (nm.group(1) + nachname + (" " + nm.group(3) if nm.group(3) else "")).strip()
        people.append({"name": name, "funktion": funktion, "zitat": zitat, "foto_credit": credit})
    return people

# ------------------------------------------------------------ NEOS-Antwort
def neos(forderungen):
    pdf = WB / "uploads/2021/07/B5_Antwort_NEOS.pdf"
    txt = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout
    txt = txt.replace("\f", "\n")
    head, _, anhang = txt.partition("\nAnhang\n")
    eingang = re.search(r"\(eingelangt am ([^)]+)\)", head)
    intro = [re.sub(r"\s*\n\s*", " ", p).strip() for p in re.split(r"\n\s*\n", head.split(")", 1)[1]) if p.strip()]
    by_nr = {f["gesamt_nr"]: f for t in forderungen["themen"] for f in t["forderungen"]}
    items = []
    for m in re.finditer(r"Forderung (\d+):\s*„(.*?)[\"“]\s*\n(.*?)(?=\nForderung \d+:|\Z)", anhang, re.S):
        nr = int(m.group(1))
        f = by_nr.get(nr)
        stellung = re.sub(r"\s*\n\s*", " ", m.group(3)).strip()
        items.append({"gesamt_nr": nr, "id": f["id"] if f else None, "stellungnahme": stellung})
    if len(items) != 6 or len({x["id"] for x in items if x["id"]}) != 6:  # die Seite spricht von sechs Vorbehalten
        sys.exit(f"Abgebrochen, data/ unverändert: {len(items)} statt 6 Stellungnahmen in der NEOS-Antwort erkannt")
    return {"quelle": "Antwort des NEOS-Parlamentsklubs auf die Anfrage des Volksbegehrens, eingelangt am " + (eingang.group(1) if eingang else "?"),
            "eingelangt": eingang.group(1) if eingang else None, "einleitung": intro, "vorbehalte": items,
            "pdf": "parteien-check-antwort-neos.pdf"}

if __name__ == "__main__":
    F = json.loads((ROOT / "data/forderungen.json").read_text(encoding="utf-8"))
    b, t, u, n = blog(), termine(), unterstuetzer(), neos(F)
    for name, obj in [("website_beitraege", b), ("termine", t), ("unterstuetzer", u), ("neos_antwort", n)]:
        (ROOT / f"data/{name}.json").write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Beiträge: {len(b)}  Termine: {len(t)}  Unterstützer:innen: {len(u)}  NEOS-Vorbehalte: {len(n['vorbehalte'])}")
