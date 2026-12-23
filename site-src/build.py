#!/usr/bin/env python3
"""Erzeugt die statische Website aus data/*.json nach docs/ (für GitHub Pages).

Aufruf:  python3 site-src/build.py
Keine Abhängigkeiten außer der Python-Standardbibliothek.
"""
import json, html, re, shutil, pathlib, datetime, sys, tempfile
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
from icons import icon, LOGO, HERO, THEME_ART, ALL_ART

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "site-src"
OUT = ROOT / "docs"
DATA = ROOT / "data"

F = json.loads((DATA / "forderungen.json").read_text(encoding="utf-8"))
P = json.loads((DATA / "presse.json").read_text(encoding="utf-8"))
A = json.loads((DATA / "archiv.json").read_text(encoding="utf-8"))
def _load(name, default):
    p = DATA / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default
WEB = _load("website_beitraege", [])
TERMINE = _load("termine", [])
UNTERST = _load("unterstuetzer", [])
NEOS = _load("neos_antwort", None)
MATRIX = _load("parteien_matrix", None)
KURZTITEL = _load("forderungen_kurztitel", {})  # Überschriften des Archivs, nicht Teil des Volksbegehrens
HINWEISE = {k: v for k, v in _load("archiv_hinweise", {}).items() if not k.startswith("_")}
MX = {r["id"]: r for r in MATRIX["forderungen"]} if MATRIX else {}
POS_CLS = {"Ja": "ja", "o/mV": "omv", "Nein": "nein"}
POS_SYM = {"Ja": "✓", "o/mV": "~", "Nein": "✕"}
POS_TXT = {"Ja": "Zustimmung", "o/mV": "offen oder mit Vorbehalt", "Nein": "Ablehnung"}
def pos_chip(partei, wert, label=False):
    lab = f'<b>{e(partei)}</b>' if label else ""
    return f'<span class="pchip">{lab}<span class="pos {POS_CLS[wert]}" title="{e(partei)}: {POS_TXT[wert]}" aria-label="{e(partei)}: {POS_TXT[wert]}">{POS_SYM[wert]}</span></span>'

DOKUMENTE = [
    ("text-volksbegehren.pdf", "Text des Volksbegehrens", "Juni 2021", "Begründung, fünf Themen und Forderungen in der ursprünglichen Fassung (6 Seiten)."),
    ("72-forderungen.pdf", "Die 72 Forderungen / Vorschläge", "Oktober 2021", "Alle Detailvorschläge, Ergänzungen und Erläuterungen als Druckversion (14 Seiten)."),
    ("parteien-check-2021.xlsx", "Parteien-Check: Detailtabelle", "Stand 28. Juli 2021", "Position von ÖVP, SPÖ, FPÖ, Grünen und NEOS zu allen 72 Forderungen, mit Auswertung nach Thema und Mehrheiten."),
    ("parteien-check-antwort-neos.pdf", "Parteien-Check: Antwort der NEOS", "1. Juli 2021", "Begleitschreiben der NEOS mit Begründungen zu sechs Forderungen; das einzige erhaltene Partei-Schreiben."),
    ("oeffentlicher-appell-2021-12.pdf", "Öffentlicher Appell der Allianz gegen Machtmissbrauch", "Dezember 2021", "Gemeinsame Erklärung von 13 Organisationen zum Welt-Antikorruptionstag."),
    ("urgenz-appell-2022-04.pdf", "Öffentlicher Appell – Urgenz!", "4. April 2022", "Brief an Regierung und Parteien: „Das erste Quartal ist vorbei – Ergebnisse fehlen.“"),
    ("popularbeschwerde-orf-2022-06.pdf", "Popularbeschwerde zur Unabhängigkeit des ORF", "Juni 2022", "Unterstützungserklärung zur Beschwerde von Presseclub Concordia und Walter Strobl bei der KommAustria."),
    ("offener-brief-2022-12-09.pdf", "Offener Brief zum Welt-Antikorruptionstag", "9. Dezember 2022", "An Bundeskanzler, Vizekanzler, drei Ministerinnen und alle Parlamentsparteien."),
]

def _plain(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()

def _web_only():
    """Website-Beiträge, die nicht bereits als OTS-Aussendung vorhanden sind."""
    import difflib
    res = []
    for w in WEB:
        d = datetime.date.fromisoformat(w["datum"])
        dup = False
        for p in P:
            if abs((datetime.date.fromisoformat(p["datum"]) - d).days) > 3: continue
            if difflib.SequenceMatcher(None, w["titel"].lower(), p["titel"].lower()).ratio() > 0.6 or \
               difflib.SequenceMatcher(None, _plain(w["html"])[:2500], _plain(p["html"])[:2500]).ratio() > 0.5:
                dup = True; break
        if not dup: res.append(w)
    return res
WEB_ONLY = _web_only()

SITE = "Antikorruptionsbegehren-Archiv"
REPO_URL = "https://github.com/"  # aus site-src/config.json
SITE_URL = "https://example.org/"  # aus site-src/config.json, mit abschließendem /
GESCHRIEBEN = set()  # schon vergebene Pfade, gegen doppelte Adressen
PAGES = []  # (pfad, lastmod, priority) für sitemap.xml
CNAME = None
IMPRESSUM = None
INDEXNOW_KEY = ""  # öffentlicher IndexNow-Schlüssel aus config.json
STATISTIK = ""  # Adresse des eigenen Statistik-Servers aus config.json; leer = keine Zählung
BUILD_DATE = datetime.datetime.now(ZoneInfo("Europe/Vienna")).date().isoformat()  # Wiener Kalendertag, auch auf einem UTC-Rechner
e = lambda s: html.escape(str(s), quote=True)

MONATE = ["Jänner", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
def datum(iso, kurz=False):
    d = datetime.date.fromisoformat(iso)
    if kurz:
        return f"{d.day:02d}.{d.month:02d}.{d.year}"
    return f"{d.day}. {MONATE[d.month-1]} {d.year}"

def zahl(n):
    if isinstance(n, float):
        return f"{n:g}".replace(".", ",")
    return f"{n:,}".replace(",", ".")

def pct(x):
    return (f"{x:.1f}" if x != int(x) else f"{int(x)}").replace(".", ",") + " %"

NAV = [("forderungen.html", "Forderungen"), ("themen.html", "Themen"), ("parteien.html", "Parteien"), ("chronik.html", "Chronik"),
       ("menschen.html", "Menschen"), ("ergebnis.html", "Bilanz"), ("material.html", "Dokumente"), ("ueber.html", "Über")]

# Hier wird nur der Seitenaufruf gezählt: keine Klicks (etwa auf Meldestellen), keine Lesezeit. Wer etwas melden will, soll sich sicher fühlen.
NUR_AUFRUFE = {"korruption-melden.html"}

def zaehler(path):
    """Anonyme Besucherzählung über den eigenen Statistik-Server (ohne Cookies, ohne gespeicherte
    IP-Adressen). Läuft nur auf der echten Domain, nicht lokal und nicht in Vorschauen."""
    if not STATISTIK or not CNAME: return ""
    u = STATISTIK.rstrip("/")
    skript = "" if path in NUR_AUFRUFE else (
            f'var z=document.createElement("script");z.src="{u}/z.js";z.dataset.endpoint="{u}/z";document.body.appendChild(z)')
    return (f'<script>if(location.hostname==="{CNAME}"){{new Image().src="{u}/z.gif?s={CNAME}&p="+encodeURIComponent(location.pathname)+"&r="+encodeURIComponent(document.referrer);'
            f'{skript}}}</script>\n')

# Die Domain antikorruptionsbegehren.at betreibt seit Ende 2025 offenbar jemand anderer (Inhaber laut WHOIS nicht offengelegt;
# technischer Kontakt: Bigfish Partners, Hongkong; Zertifikate seit Dezember 2025 über Cloudflare).
# Links aus den Originaltexten dorthin führen wir deshalb auf die Archivkopie bzw. auf unsere eigene PDF-Kopie um.
ALTE_DOMAIN_LOKAL = {"Appell_Erkla": "oeffentlicher-appell-2021-12.pdf", "Urgenz_Oeffentlicher_Appell": "urgenz-appell-2022-04.pdf"}
def alte_domain_umleiten(doc, r):
    def ziel(m):
        u = html.unescape(m.group(1))
        if "bit.ly/antikorruptionsbegehren" in u: u = "https://antikorruptionsbegehren.at/"
        for teil, datei in ALTE_DOMAIN_LOKAL.items():
            if teil in u: return f'href="{r}assets/dokumente/{datei}" title="Kopie in diesem Archiv; die ursprüngliche Adresse betreibt heute offenbar jemand anderer"'
        return f'href="{e("https://web.archive.org/web/2023/" + u)}" title="Archivkopie; die ursprüngliche Adresse betreibt heute offenbar jemand anderer"'
    return re.sub(r'href="(https?://(?:(?:www\.)?antikorruptionsbegehren\.at|bit\.ly/antikorruptionsbegehren)[^"]*)"', ziel, doc)

def kuerzen(text, n):
    """Kürzt an einer Wortgrenze auf höchstens n Zeichen (Google schneidet längere Titel und Beschreibungen ab)."""
    text = " ".join(text.split())
    if len(text) <= n: return text
    satz = max(text.rfind(z, 0, n) for z in (". ", "! ", "? "))
    if satz >= n * 0.6: return text[:satz + 1]
    return text[:n - 1].rsplit(" ", 1)[0].rstrip(" ,;:–-") + " …"

def kopf_titel(title):
    """Titel für Suchmaschinen: mit Namen des Archivs, solange er unter 63 Zeichen bleibt."""
    lang = f"{title} | {SITE}"
    return lang if len(lang) <= 62 else kuerzen(title, 62)

def page(path, title, body, desc, current=None, jsonld=None, og_type="website", lastmod=None, priority="0.6", noindex=False):
    depth = path.count("/")
    r = "../" * depth
    nav = "".join(f'<a href="{r}{h}"{" aria-current=page" if h == current else ""}>{t}</a>' for h, t in NAV)
    desc = kuerzen(desc, 158)
    full_title = kopf_titel(title) if title else "Antikorruptionsvolksbegehren Österreich: das Archiv 2021–2023"
    url = SITE_URL + ("" if path == "index.html" else path)
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Start", "item": SITE_URL}]
    if path != "index.html" and title:
        crumbs.append({"@type": "ListItem", "position": 2, "name": title, "item": url})
    graph = [{"@type": "WebPage", "@id": url, "url": url, "name": full_title, "description": desc, "inLanguage": "de-AT",
              "isPartOf": {"@id": SITE_URL + "#website"}, "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": crumbs}}]
    graph += jsonld or []
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    if not noindex:
        PAGES.append((path, lastmod or BUILD_DATE, priority))
    doc = f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta name="robots" content="{("noindex, nofollow, noimageindex" if noindex == "recht" else "noindex, follow") if noindex else "index, follow, max-image-preview:large, max-snippet:-1"}">
<meta property="og:site_name" content="{e(SITE)}">
<meta property="og:locale" content="de_AT">
<meta property="og:title" content="{e(title or full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{SITE_URL}assets/social-card.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Antikorruptionsbegehren-Archiv: 72 Forderungen, Parteien-Check, Bilanz">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f2f2f2">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}assets/apple-touch-icon.png">
<link rel="alternate" type="text/plain" title="Zusammenfassung für KI-Assistenten (llms.txt)" href="{r}llms.txt">
<script type="application/ld+json">{ld}</script>
<link rel="preload" href="{r}assets/fonts/montserrat-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/style.css">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(_){{}}</script>
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<div class="archive-bar"><div class="wrap">{icon("archive")}<span>Inoffizielles Archiv des Rechtsstaat &amp; Anti-Korruptionsvolksbegehrens (2021–2023) · <a href="{r}ueber.html">Mehr dazu</a></span></div></div>
<header class="site-head">
 <div class="wrap">
  <a class="brand" href="{r or "./"}">{LOGO}<span class="brand-text">Antikorruptions&shy;begehren<span>ARCHIV 2021–2023</span></span></a>
  <button class="nav-toggle" aria-expanded="false" aria-controls="nav">{icon("menu")}<span>Menü</span></button>
  <nav class="nav" id="nav" aria-label="Hauptnavigation">{nav}</nav>
 </div>
</header>
<main id="inhalt">
{body}
</main>
<div class="split-line" aria-hidden="true"></div>
<footer class="site-foot">
 <div class="wrap">
  <div class="foot-grid">
   <div>
    <a class="brand" href="{r or "./"}">{LOGO}<span class="brand-text">Antikorruptions&shy;begehren<span>ARCHIV 2021–2023</span></span></a>
    <p class="foot-claim">72 Forderungen. 307.629 Unterschriften.<br>Damit sie nicht verloren gehen.</p>
    <p class="small muted" style="margin-top:10px">Ein Projekt von <a href="{r}impressum.html">Betreiber: siehe Impressum</a></p>
   </div>
   <div><h4>Inhalte</h4><ul><li><a href="{r}forderungen.html">Die 72 Forderungen</a></li><li><a href="{r}parteien.html">Parteien-Check</a></li><li><a href="{r}chronik.html">Chronik &amp; Presse</a></li><li><a href="{r}material.html">Dokumente &amp; Videos</a></li></ul></div>
   <div><h4>Hintergrund</h4><ul><li><a href="{r}menschen.html">Proponent:innen</a></li><li><a href="{r}ergebnis.html">Ergebnis &amp; Bilanz</a></li><li><a href="{r}ueber.html#quellen">Quellen</a></li></ul></div>
   <div><h4>Archiv</h4><ul><li><a href="{r}ueber.html">Über dieses Archiv</a></li><li><a href="{r}ueber.html#rechte">Rechte &amp; Hinweise</a></li><li><a href="{r}ueber.html#fehlt">Was noch fehlt</a></li><li><a href="{r}impressum.html">Impressum &amp; Datenschutz</a></li></ul></div>
  </div>
  <div class="foot-bottom">
   <span>{icon("nocookie")}{"Keine Cookies, nur anonyme Zählung" if STATISTIK else "Keine Cookies, kein Tracking"}</span>
   <span>{icon("lock")}Videos laden erst nach Klick</span>
   <span>{icon("archive")}Inhalte 2021–2023, ergänzt um die Bilanz vom Juni 2026</span>
   <span><a href="{r}impressum.html">Impressum &amp; Datenschutz</a></span>
   <button class="theme-switch" type="button" data-theme-switch>Hell/Dunkel</button>
  </div>
 </div>
</footer>
<script src="{r}assets/site.js" defer></script>
{zaehler(path)}</body>
</html>
'''
    out = OUT / path
    if path in GESCHRIEBEN: sys.exit(f"Build abgebrochen: zwei Seiten hätten dieselbe Adresse {path}. Die zweite hätte die erste überschrieben.")
    GESCHRIEBEN.add(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(alte_domain_umleiten(doc, r), encoding="utf-8")

def page_hero(eyebrow, h1, lead):
    return f'<section class="page-hero"><div class="wrap"><span class="eyebrow">{eyebrow}</span><h1>{h1}</h1><p class="lead">{lead}</p></div></section>'

THEMEN = F["themen"]
KURZ = {1: "Anstand & Integrität in der Politik", 2: "Stärkung der Rechtsstaatlichkeit", 3: "Unabhängigkeit der Justiz",
        4: "Antikorruptions- & Transparenzgesetze", 5: "Pressefreiheit & Inseratenkorruption"}
TEASER = {
    1: "Funktionsverlust bei Missachtung von Höchstgerichten, Sanktionen bei Verhaltensregeln, strengere Parteienfinanzierung, Grenzen für Kabinette.",
    2: "Ein starkes Parlament, objektive Postenvergaben statt Parteibuchwirtschaft, Compliance-Systeme im öffentlichen Sektor.",
    3: "Verfassungsrechtlich abgesicherte WKStA, unabhängige Bundesstaatsanwaltschaft, Rat der Gerichtsbarkeit, starkes BAK.",
    4: "Mandatskauf strafbar machen, Informationsfreiheit statt Amtsgeheimnis, Lobbying-Register, legislativer Fußabdruck.",
    5: "Objektive Medienförderung und Inseratenvergabe, entpolitisierter ORF-Stiftungsrat, Schutz vor SLAPP-Klagen.",
}
PRESS = [p for p in P if p["art"] != "korrektur"]
B26 = A.get("bilanz_2026")
UMGESETZT_2026 = {x["id"]: x["text"] for x in (B26 or {}).get("genannt_umgesetzt", [])}
VB_THING = {"@type": "Thing", "name": "Rechtsstaat & Antikorruptionsvolksbegehren",
            "description": "Österreichisches Volksbegehren 2021–2023 mit 72 Forderungen gegen Korruption und für Rechtsstaatlichkeit; 307.629 Unterschriften.",
            "sameAs": ["https://www.parlament.gv.at/gegenstand/XXVII/I/1626"]}
def fslug(fid): return fid.replace(".", "-")
def pslug(name):
    import unicodedata
    t = unicodedata.normalize("NFKD", name.replace("ß", "ss")).encode("ascii", "ignore").decode().lower()
    return "p-" + re.sub(r"[^a-z0-9]+", "-", re.sub(r"^(dr|mag|ddr|prof|univ|dipl|ing|em|o)\.?\s+", "", t)).strip("-")

# Themenseiten: recherchierte Entwicklungen seit 2021 (data/themen/*.json, jede Aussage mit Quelle)
THEMEN_REIHE = ["informationsfreiheit", "parteienfinanzierung", "bundesstaatsanwaltschaft", "inseratenkorruption", "postenschacher", "lobbying"]
THEMENSEITEN = [json.loads((ROOT / f"data/themen/{k}.json").read_text(encoding="utf-8")) for k in THEMEN_REIHE if (ROOT / f"data/themen/{k}.json").exists()]
THEMA_ZU_FORDERUNG = {fid: t["slug"] for t in THEMENSEITEN for fid in t["forderungen"]}
THEMEN_STAND = "2026-12-22"

def datum_frei(s):
    """„2026-12-05“ → „5. Dezember 2026“, „2022-09“ → „September 2022“."""
    if len(s) == 10: return datum(s)
    if len(s) == 7: return f"{MONATE[int(s[5:7])-1]} {s[:4]}"
    return s

FAQ = [
 ("Was war das Rechtsstaat & Anti-Korruptionsvolksbegehren?",
  "Ein österreichisches Volksbegehren, das zwölf Proponentinnen und Proponenten, darunter Irmgard Griss, Heinz Mayer, Franz Fiedler, Walter Geyer und Martin Kreutner, am 15. Juni 2021 vorstellten. Es wurde ohne Unterstützung einer Partei organisiert und forderte in fünf Themen 72 konkrete Reformen gegen Korruption und für einen starken Rechtsstaat."),
 ("Was forderte das Antikorruptionsvolksbegehren?",
  "Die 72 Forderungen gliedern sich in fünf Themen: Anstand und Integrität in der Politik (19), Stärkung der Rechtsstaatlichkeit (6), Unabhängigkeit der Justiz und der Ermittlungsbehörden wie WKStA und BAK (15), moderne Antikorruptions- und Transparenzgesetze (24) sowie Pressefreiheit, Medienförderung und Bekämpfung der Inseratenkorruption (8). Zentrale Punkte sind eine unabhängige Bundesstaatsanwaltschaft, ein Informationsfreiheitsgesetz, strengere Regeln zur Parteienfinanzierung, die Strafbarkeit von Mandatskauf und ein entpolitisierter ORF-Stiftungsrat."),
 ("Wie viele Menschen haben das Volksbegehren unterschrieben?",
  "307.629 Stimmberechtigte, das sind 4,84 Prozent. 80.400 davon unterschrieben bereits vorab mit einer Unterstützungserklärung, 227.229 in der Eintragungswoche von 2. bis 9. Mai 2022. Die höchste Beteiligung hatte Wien mit 6,66 Prozent."),
 ("Wie standen die Parteien zu den 72 Forderungen?",
  "Laut Erhebung des Volksbegehrens vom Juli 2021 lag die Übereinstimmung bei SPÖ 97,2 %, NEOS 94,4 %, Grünen 89,6 %, FPÖ 71,5 % und ÖVP 51,4 %. Die ÖVP stimmte nur zwei Forderungen klar zu und hielt sich bei 70 offen. Für 31 Forderungen hätte es nach den Antworten eine Mehrheit im Nationalrat gegeben."),
 ("Was wurde im Parlament daraus?",
  "Der Nationalrat nahm das Volksbegehren am 21. September 2022 in Erste Lesung. Am 19. Jänner 2023 fand im Justizausschuss ein öffentliches Expertenhearing statt. Am 1. Februar 2023 nahm der Nationalrat den Ausschussbericht einstimmig zur Kenntnis; Gesetzesbeschlüsse waren damit nicht verbunden."),
 ("Was ist aus den Forderungen geworden?",
  "Laut Bilanz der Initiatoren vom 24. Juni 2026 sind von 72 Forderungen 5 vollständig, 33 teilweise und 34 gar nicht umgesetzt, in Summe 18,96 Prozent. Umgesetzt wurden unter anderem die Strafbarkeit von Kandidatenbestechung und Mandatskauf sowie die EU-Whistleblower- und die EU-Geldwäscherichtlinie. Offen ist etwa die unabhängige Bundesstaatsanwaltschaft."),
 ("Ist diese Website offiziell?",
  "Nein. Das Antikorruptionsbegehren-Archiv ist eine inoffizielle, private Sammlung. Die ursprüngliche Website antikorruptionsbegehren.at wurde Ende April 2023 geschlossen. Alle Texte stammen aus öffentlichen Quellen wie dem Parlament, APA-OTS und dem Internet Archive und sind mit ihrer Quelle verlinkt."),
]
VIDEO_OK = (SRC / "assets/video/erklaervideo-querformat.mp4").exists()
def _video_sek():
    p = ROOT / "video/szenen.json"
    return round(json.loads(p.read_text(encoding="utf-8"))[-1]["ende"]) if p.exists() else 0
VIDEO_SEK = _video_sek()
def _transkript():
    p = ROOT / "video/transkript.txt"
    return [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []
def video_ld():
    return {"@type": "VideoObject", "name": f"Das Antikorruptionsvolksbegehren in {VIDEO_SEK} Sekunden erklärt",
            "description": "Erklärvideo zum österreichischen Rechtsstaat & Anti-Korruptionsvolksbegehren: 72 Forderungen, 307.629 Unterschriften, Positionen der Parteien und die Umsetzungsbilanz bis 2026.",
            "thumbnailUrl": SITE_URL + "assets/video/erklaervideo-poster.jpg", "uploadDate": "2026-11-29", "duration": f"PT{VIDEO_SEK // 60}M{VIDEO_SEK % 60}S",
            "contentUrl": SITE_URL + "assets/video/erklaervideo-querformat.mp4", "inLanguage": "de-AT", "transcript": " ".join(_transkript())}
def _vid(cls, datei, poster, vtt, w, h):
    return f'''<div class="hero-vid {cls}" hidden><video controls preload="none" playsinline poster="assets/video/{poster}" width="{w}" height="{h}" aria-label="Erklärvideo: Das Antikorruptionsvolksbegehren in {VIDEO_SEK} Sekunden">
    <source src="assets/video/{datei}" type="video/mp4">
    <track kind="subtitles" src="assets/video/{vtt}" srclang="de" label="Deutsch">
    <a href="assets/video/{datei}">Video ansehen (MP4)</a></video></div>'''

def hero_media():
    """Erste Sektion: Illustration mit Play-Knopf; beim Klick spielt das Video an derselben Stelle, randlos."""
    if not VIDEO_OK: return f'<div class="hero-art">{HERO}</div>'
    d = f"{VIDEO_SEK // 60}:{VIDEO_SEK % 60:02d}"
    return f'''<div class="hero-media" id="video">
   <button class="hero-art hero-play" type="button" data-video-open data-z="video_play" aria-label="Erklärvideo abspielen ({VIDEO_SEK} Sekunden)">{HERO}<span class="play-badge" aria-hidden="true">{icon("play")}</span><span class="play-dur" aria-hidden="true">Erklärvideo · {d} Min.</span></button>
   {_vid("vq", "erklaervideo-querformat.mp4", "erklaervideo-poster.jpg", "erklaervideo-untertitel.vtt", 1920, 974)}
   {_vid("vh", "erklaervideo-hochformat.mp4", "erklaervideo-poster-hoch.jpg", "erklaervideo-untertitel-hoch.vtt", 1080, 1768)}
  </div>'''

def hero_video_note():
    if not VIDEO_OK: return ""
    tr = "".join(f"<p>{e(l)}</p>" for l in _transkript())
    return f'''<div class="wrap hero-note">
  <details class="faq"><summary>Erklärvideo ({VIDEO_SEK // 60}:{VIDEO_SEK % 60:02d} Min.): Text des Videos</summary><p class="muted small">Video dieses Archivs, nicht vom Volksbegehren; Sprecherstimme und Musik sind KI-generiert. Untertitel lassen sich im Player einschalten.</p>{tr}</details>
 </div>'''

def video_html():
    if not VIDEO_OK: return ""
    tr = "".join(f"<p>{e(l)}</p>" for l in _transkript())
    return f'''<section class="band band-soft" id="video" style="padding:56px 0"><div class="wrap video-row">
 <div class="video-box video-quer"><video controls preload="none" playsinline poster="assets/video/erklaervideo-poster.jpg" width="1920" height="974" aria-label="Erklärvideo: Das Antikorruptionsvolksbegehren in {VIDEO_SEK} Sekunden (Querformat)">
  <source src="assets/video/erklaervideo-querformat.mp4" type="video/mp4">
  <track kind="subtitles" src="assets/video/erklaervideo-untertitel.vtt" srclang="de" label="Deutsch">
  <a href="assets/video/erklaervideo-querformat.mp4">Video ansehen (MP4)</a></video></div>
 <div class="video-box video-hoch"><video controls preload="none" playsinline poster="assets/video/erklaervideo-poster-hoch.jpg" width="1080" height="1768" aria-label="Erklärvideo: Das Antikorruptionsvolksbegehren in {VIDEO_SEK} Sekunden (Hochformat)">
  <source src="assets/video/erklaervideo-hochformat.mp4" type="video/mp4">
  <track kind="subtitles" src="assets/video/erklaervideo-untertitel-hoch.vtt" srclang="de" label="Deutsch">
  <a href="assets/video/erklaervideo-hochformat.mp4">Video ansehen (MP4)</a></video></div>
 <div>
  <span class="eyebrow">Erklärvideo · {VIDEO_SEK} Sekunden</span>
  <h2>Das Volksbegehren kurz erklärt</h2>
  <p>Wer dahinterstand, was gefordert wurde, wie die Parteien dazu standen und was bis 2026 umgesetzt ist. Untertitel lassen sich im Video einschalten.</p>
  <p class="small"><a href="assets/video/erklaervideo-hochformat.mp4">Hochformat (9:16)</a> · <a href="assets/video/erklaervideo-querformat.mp4">Querformat (16:9)</a></p>
  <details class="faq" style="border-bottom:1px solid var(--line)"><summary>Text des Videos</summary>{tr}</details>
  <p class="muted small" style="margin-top:12px">Video dieses Archivs, nicht vom Volksbegehren. Sprecherstimme und Musik sind KI-generiert.</p>
 </div>
</div></section>'''

def faq_ld():
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
def faq_html():
    items = "".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ)
    return f'''<section class="band band-alt" id="faq"><div class="wrap"><div class="prose-col" style="max-width:52rem">
 <span class="eyebrow">Kurz erklärt</span><h2>Häufige Fragen</h2>{items}</div></div></section>'''
KORREKTUR = {p["id"]: p for p in P if p["art"] == "korrektur"}

# ---------------------------------------------------------------- Startseite
def build_index():
    total = A["ergebnis"]["gesamt"][2]
    cards = ""
    for t in THEMEN:
        cards += f'''<article class="card">
 <div class="card-art">{THEME_ART[t["nr"]]}</div>
 <div class="card-body">
  <span class="meta">Thema {t["nr"]}</span>
  <h3><a href="forderungen.html#thema-{t["nr"]}">{e(KURZ[t["nr"]])}</a></h3>
  <p class="muted small" style="margin:0">{e(TEASER[t["nr"]])}</p>
  <div class="card-foot"><span class="meta">{icon("list")}{len(t["forderungen"])} Forderungen</span><span class="btn btn-primary btn-sm">Lesen {icon("arrow-right")}</span></div>
 </div>
</article>'''
    cards += f'''<article class="card">
 <div class="card-art blue">{ALL_ART}</div>
 <div class="card-body">
  <span class="meta">Volltext</span>
  <h3><a href="forderungen.html">Alle 72 Forderungen</a></h3>
  <p class="muted small" style="margin:0">Der vollständige Text aus dem Parlament, durchsuchbar, mit allen Erläuterungen.</p>
  <div class="card-foot"><span class="meta">{icon("search")}Mit Suche</span>{icon("arrow-right")}</div>
 </div>
</article>'''

    bars = "".join(f'<div class="bar-row"><span class="label">{e(w["partei"])}</span><div class="bar-track" role="img" aria-label="{e(w["partei"])}: {pct(w["prozent"])} Übereinstimmung"><div class="bar-fill" style="width:{w["prozent"]}%"></div></div><span class="val">{pct(w["prozent"])}</span></div>' for w in A["parteien"]["werte"])
    b = A["bilanz"]
    latest = [p for p in PRESS if p["art"] == "presse"][-3:][::-1]
    news = "".join(f'''<article class="card"><div class="card-body">
 <span class="meta">{icon("calendar")}{datum(p["datum"])}</span>
 <h3><a href="presse/{p["slug"]}.html">{e(p["titel"])}</a></h3>
 <p class="muted small" style="margin:0">{e(p["lead"] or p["kurz"][:180] + "…")}</p>
 <div class="card-foot"><span class="meta">{icon("doc")}Presseaussendung</span>{icon("arrow-right")}</div>
</div></article>''' for p in latest)

    body = f'''
<section class="hero">
 <div class="wrap hero-grid">
  <div>
   <span class="eyebrow">Rechtsstaat &amp; Anti-Korruptionsvolksbegehren · 2021–2023</span>
   <h1>Machtmissbrauch<br>verhindern.</h1>
   <p class="lead">Zwölf Bürgerinnen und Bürger haben 72 konkrete Reformen gegen Korruption ausgearbeitet, die Parteien dazu befragt und 307.629 Unterschriften gesammelt. Danach ging die Website offline. Hier sind die Inhalte wieder lesbar.</p>
   <ul class="hero-points"><li>{icon("list")}72 Forderungen</li><li>{icon("pie")}Parteien-Check</li><li>{icon("parliament")}Was daraus wurde</li></ul>
   <div class="btns"><a class="btn btn-primary" href="#themen">Forderungen ansehen {icon("arrow-down")}</a>{f'<button class="btn" type="button" data-video-open data-z="video_play">{icon("play")}Video ansehen · {VIDEO_SEK // 60}:{VIDEO_SEK % 60:02d}</button>' if VIDEO_OK else f'<a class="btn" href="parteien.html">{icon("pie")}Wie stehen die Parteien?</a>'}</div>
  </div>
  {hero_media()}
 </div>
 {hero_video_note()}
</section>

<section class="band-tight">
 <div class="wrap">
  <div class="stats">
   <div class="stat"><b>{zahl(total)}</b><span>Unterschriften (Mai 2022)</span></div>
   <div class="stat"><b>72</b><span>konkrete Forderungen</span></div>
   <div class="stat"><b>12</b><span>Proponent:innen</span></div>
   <div class="stat"><b>{B26["nicht"]} von 72</b><span>Forderungen 2026 noch gar nicht umgesetzt</span></div>
  </div>
 </div>
</section>


<section class="band" id="themen">
 <div class="wrap">
  <div class="section-head"><div><h2>Fünf Themen, 72 Forderungen:</h2><p>Das Volksbegehren hat seine Forderungen in fünf Themen gegliedert.</p></div><a class="arrow-link" href="forderungen.html">Alle Forderungen {icon("arrow-right")}</a></div>
  <div class="cards">{cards}</div>
 </div>
</section>

<section class="band band-alt">
 <div class="wrap two-col">
  <div>
   <span class="eyebrow">Parteien-Check · Juli 2021</span>
   <h2>Wie standen die Parteien zu den Forderungen?</h2>
   <p>Das Volksbegehren hat alle Parlamentsparteien gebeten, zu jeder der 72 Forderungen Stellung zu nehmen. Ein Punkt gab es für Zustimmung, einen halben für eine offene Position oder Zustimmung mit Vorbehalt.</p>
   <p class="muted small">{e(A["parteien"]["mehrheit"])}</p>
   <a class="btn" href="parteien.html">Zum Parteien-Check {icon("arrow-right")}</a>
  </div>
  <div class="bars" aria-label="Übereinstimmung der Parteien mit den Forderungen">{bars}</div>
 </div>
</section>

<section class="band">
 <div class="wrap">
  <span class="eyebrow">Bilanz der Initiatoren · Juni 2026</span>
  <h2>Was ist daraus geworden?</h2>
  <p class="lead">Fünf Jahre nach dem Start zogen die Initiatoren Bilanz: Von 72 Forderungen sind {B26["vollstaendig"]} vollständig umgesetzt, {B26["teilweise"]} teilweise und {B26["nicht"]} gar nicht. In Summe seien {zahl(B26["umgesetzt_prozent"])} % umgesetzt.</p>
  <div class="stack" role="img" aria-label="{B26["vollstaendig"]} vollständig, {B26["teilweise"]} teilweise, {B26["nicht"]} nicht umgesetzt" style="margin-bottom:6px">
   <div style="width:{B26["vollstaendig"]/72*100:.2f}%;background:var(--yes)">{B26["vollstaendig"]}</div>
   <div style="width:{B26["teilweise"]/72*100:.2f}%;background:var(--open)">{B26["teilweise"]}</div>
   <div style="width:{B26["nicht"]/72*100:.2f}%;background:var(--bg-alt);color:var(--ink)">{B26["nicht"]}</div>
  </div>
  <div class="legend" style="margin-bottom:34px"><span><i style="background:var(--yes)"></i>vollständig umgesetzt</span><span><i style="background:var(--open)"></i>teilweise</span><span><i style="background:var(--bg-alt)"></i>nicht umgesetzt</span><span class="muted">Stand 24. Juni 2026</span></div>
  <p class="muted small">Zum Vergleich die Bilanz vom Jänner 2023, die dem Bericht des Justizausschusses beigelegt ist (Anteil der Forderungen):</p>
  <div class="stack" role="img" aria-label="{b["pct_umgesetzt"]} % umgesetzt, {b["pct_teilweise"]} % teilweise, {b["pct_offen"]} % offen">
   <div style="width:{b["pct_umgesetzt"]}%;background:var(--yes)">{b["pct_umgesetzt"]} %</div>
   <div style="width:{b["pct_teilweise"]}%;background:var(--open)">{b["pct_teilweise"]} %</div>
   <div style="width:{b["pct_offen"]}%;background:var(--bg-alt);color:var(--ink)">{b["pct_offen"]} %</div>
  </div>
  <div class="legend"><span><i style="background:var(--yes)"></i>im Wesentlichen umgesetzt</span><span><i style="background:var(--open)"></i>teilweise oder bald wahrscheinlich</span><span><i style="background:var(--bg-alt)"></i>offen</span></div>
  <div class="features" style="margin-top:48px">
   <div class="feature"><div class="icon-circle blue">{icon("check")}</div><h3>Erste Fortschritte</h3><p>Neues Parteiengesetz, ein Entwurf gegen Mandatskauf, mehr Medientransparenz, höhere Strafen für Unternehmen.</p></div>
   <div class="feature"><div class="icon-circle">{icon("scale")}</div><h3>Große Baustellen offen</h3><p>Informationsfreiheit, unabhängige Bundesstaatsanwaltschaft, Archivgesetz gegen „Schreddern“, objektive Postenvergabe.</p></div>
   <div class="feature"><div class="icon-circle red">{icon("parliament")}</div><h3>Im Parlament „zur Kenntnis genommen“</h3><p>Nach Hearing im Justizausschuss nahm der Nationalrat den Bericht am 1. Februar 2023 einstimmig zur Kenntnis.</p></div>
  </div>
  <p style="margin-top:32px"><a class="arrow-link" href="ergebnis.html">Ergebnis, Parlament &amp; Bilanz im Detail {icon("arrow-right")}</a></p>
 </div>
</section>
{faq_html()}

<section class="band">
 <div class="wrap">
  <div class="section-head"><div><span class="eyebrow">Stand Dezember 2026</span><h2>Was ist seit 2021 passiert?</h2><p>Die großen Themen des Volksbegehrens – mit Gesetzen, Entwürfen und offenen Punkten bis heute, jede Aussage mit Quelle.</p></div><a class="arrow-link" href="themen.html">Alle Themen {icon("arrow-right")}</a></div>
  <div class="cards">{"".join(f'<a class="card" href="themen/{t["slug"]}.html"><div class="card-body"><h3>{e(t["titel"])}</h3><p>{e(t["einleitung"][:150].rsplit(" ", 1)[0])} …</p><span class="arrow-link">Zum Thema {icon("arrow-right")}</span></div></a>' for t in THEMENSEITEN)}</div>
  <p style="margin-top:32px"><strong>Sie wissen von einem Fall?</strong> <a class="arrow-link" href="korruption-melden.html">Korruption melden: wo und wie {icon("arrow-right")}</a></p>
 </div>
</section>

<section class="band band-alt">
 <div class="wrap">
  <div class="section-head"><div><h2>Aus der Chronik</h2><p>{len([p for p in PRESS if p["art"]=="presse"])} Presseaussendungen und {len([p for p in PRESS if p["art"]=="termin"])} Termine, Juni 2021 bis Februar 2023.</p></div><a class="arrow-link" href="chronik.html">Ganze Chronik {icon("arrow-right")}</a></div>
  <div class="cards">{news}</div>
 </div>
</section>
'''
    site = {"@type": "WebSite", "@id": SITE_URL + "#website", "url": SITE_URL, "name": SITE, "inLanguage": "de-AT",
            "description": "Inoffizielles Archiv des österreichischen Rechtsstaat & Anti-Korruptionsvolksbegehrens (2021–2023).",
            "about": VB_THING}
    page("index.html", "", body, "Archiv des Rechtsstaat & Anti-Korruptionsvolksbegehrens (Österreich, 2021–2023): alle 72 Forderungen, wie ÖVP, SPÖ, FPÖ, Grüne und NEOS dazu standen, 307.629 Unterschriften und die Bilanz bis 2026.",
         jsonld=[site, faq_ld()] + ([video_ld()] if VIDEO_OK else []), priority="1.0")

# ---------------------------------------------------------------- Forderungen
def build_forderungen():
    chips = '<button class="chip" type="button" data-filter="all" aria-pressed="true">Alle <span class="n">72</span></button>' + "".join(
        f'<a class="chip" href="#thema-{t["nr"]}">{t["nr"]}. {e(KURZ[t["nr"]])} <span class="n">{len(t["forderungen"])}</span></a>' for t in THEMEN)
    blocks = ""
    for t in THEMEN:
        def note(f):
            m = MX.get(f["id"])
            if not m: return ""
            chips = "".join(pos_chip(p, m["positionen"][p], True) for p in MATRIX["parteien"])
            mehr = '<span class="tag mehr">Mehrheit 2021</span>' if m["mehrheit"] else ""
            neos = f' <a class="small" href="parteien.html#neos-{f["id"].replace(".", "-")}">NEOS-Begründung</a>' if m.get("neos_begruendung") else ""
            return f'<a class="partyline" href="parteien.html#m-{f["id"].replace(".", "-")}" aria-label="Positionen der Parteien 2021 zu Forderung {f["id"]}">{chips}{mehr}</a>{neos}'
        items = "".join(f'''<li class="demand" id="f-{t["nr"]}-{f["nr"]}"><span class="nr"><a href="forderung/{fslug(f["id"])}.html" aria-label="Forderung {f["id"]} als eigene Seite">{f["id"]}</a></span><div><p>{e(f["text"])}</p>{note(f)}{'<span class="tag done">Laut Bilanz 2026 umgesetzt</span>' if f["id"] in UMGESETZT_2026 else ""}</div></li>''' for f in t["forderungen"])
        intro = "".join(f"<p>{e(p)}</p>" for p in t["einleitung"])
        blocks += f'''<section class="theme-block" id="thema-{t["nr"]}" data-theme-block>
 <div class="theme-head"><span class="theme-num">{t["nr"]}</span><div><span class="eyebrow" style="margin:6px 0 0">Thema {t["nr"]} · {len(t["forderungen"])} Forderungen</span><h2>{e(t["titel"])}</h2></div></div>
 <details class="intro"><summary>Einleitung zu diesem Thema (aus dem Volksbegehren)</summary><div class="intro-body">{intro}</div></details>
 <ol class="demands" aria-label="Forderungen zu Thema {t["nr"]}">{items}</ol>
</section>'''
    rechte = "".join(f"<li>{e(r)}</li>" for r in F["rechte"])
    begr = "".join(f"<p>{e(p)}</p>" for p in F["begruendung"][:4])
    body = page_hero("Der Volltext", "Die 72 Forderungen", "Das hat das Rechtsstaat &amp; Anti-Korruptionsvolksbegehren gefordert, Wort für Wort. Der Text stammt aus der Parlamentsfassung (1626 d.B.); jede Forderung hat einen eigenen Link zum Teilen.") + f'''
<div class="toolbar"><div class="wrap">
 <div class="chips" role="toolbar" aria-label="Themen">{chips}</div>
 <label class="search">{icon("search")}<span class="visually-hidden">Forderungen durchsuchen</span><input type="search" id="q" placeholder="Durchsuchen, z.&nbsp;B. ORF, WKStA …" autocomplete="off"></label>
</div></div>
<section class="band-tight"><div class="wrap">
 <p class="muted small" id="count" aria-live="polite">72 Forderungen</p>
 <div class="two-col" id="praeambel" style="margin-top:24px">
  <div class="prose-col"><span class="eyebrow">Begründung</span><h2>„Wir wollen nicht länger zusehen.“</h2>{begr}</div>
  <div><span class="eyebrow">Unsere Rechte</span><ul class="checklist">{"".join(f'<li>{icon("check")}<span>{e(r)}</span></li>' for r in F["rechte"])}</ul></div>
 </div>
 {blocks}
 <p class="no-results" id="none" hidden>Keine Forderung passt zu diesem Suchbegriff.</p>
 <div class="source-box"><p><strong>Quelle:</strong> {e(F["quelle"])}. <a href="{F["quelle_url"]}" rel="noopener">Dokument beim Parlament</a> · <a href="https://www.parlament.gv.at/dokument/XXVII/I/1626/fname_1457185.pdf" rel="noopener">PDF</a>. Der eingetragene Kurztext lautete: <em>„{e(F["kurztext"])}“</em></p></div>
</div></section>'''
    lst = {"@type": "ItemList", "name": "Die 72 Forderungen des Rechtsstaat & Antikorruptionsvolksbegehrens", "numberOfItems": 72,
           "itemListElement": [{"@type": "ListItem", "position": f["gesamt_nr"], "url": SITE_URL + f"forderung/{fslug(f['id'])}.html", "name": f"Forderung {f['id']}"} for t in THEMEN for f in t["forderungen"]]}
    page("forderungen.html", "Die 72 Forderungen im Volltext", body, "Alle 72 Forderungen des Rechtsstaat & Anti-Korruptionsvolksbegehrens (2021) im Wortlaut: Anstand in der Politik, Rechtsstaat, unabhängige Justiz, Transparenz und Pressefreiheit. Mit den Positionen der Parteien.", "forderungen.html", jsonld=[lst], priority="0.9")

# ---------------------------------------------------------------- Parteien
def build_parteien():
    pa = A["parteien"]
    rows = "".join(f'''<tr><td><strong>{e(w["partei"])}</strong></td><td>{zahl(w["punkte"])} / 72</td><td>{pct(w["prozent"])}<span class="mini-bar" style="width:{w["prozent"]*1.2:.0f}px;background:var(--yes)"></span></td><td style="white-space:normal;text-align:left">{e(w.get("anmerkung",""))}</td></tr>''' for w in pa["werte"])
    bars = "".join(f'<div class="bar-row"><span class="label">{e(w["partei"])}</span><div class="bar-track"><div class="bar-fill" style="width:{w["prozent"]}%"></div></div><span class="val">{pct(w["prozent"])}</span></div>' for w in pa["werte"])
    beisp = "".join(f'<li>{icon("check")}<span>{linkify_forderung(x)}</span></li>' for x in pa["mehrheit_beispiele"])
    g = A["gallup"]
    gbars = "".join(f'''<div style="margin-bottom:14px"><div class="small" style="font-weight:600;margin-bottom:4px">{e(x["thema"])}</div>
<div class="stack" style="height:26px;border-color:var(--line)" role="img" aria-label="{x["sehr"]} % sehr wichtig, {x["eher"]} % eher wichtig"><div style="width:{x["sehr"]}%;background:var(--blue)">{x["sehr"]} %</div><div style="width:{x["eher"]}%;background:var(--blue-soft);color:var(--ink)">{x["eher"]} %</div></div></div>''' for x in g["wichtigkeit"])
    body = page_hero("Parteien-Check · Juli 2021", "Wie standen die Parteien zum Volksbegehren?", "Im Juni 2021 hat das Volksbegehren alle fünf Parlamentsparteien gebeten, zu jeder einzelnen der 72 Forderungen Stellung zu nehmen. Das Ergebnis wurde am 27. Juli 2021 präsentiert.") + f'''
<section class="band"><div class="wrap two-col">
 <div>
  <h2>Übereinstimmung mit den 72 Forderungen</h2>
  <p>{e(pa["methode"])}</p>
  <div class="bars" style="margin:24px 0">{bars}</div>
  <div class="callout blue"><p><strong>{e(pa["mehrheit"])}</strong> Beispiele, die das Volksbegehren nannte:</p><ul class="checklist" style="margin-top:10px">{beisp}</ul></div>
 </div>
 <figure>
  <a href="assets/img/parteien-infografik.jpg"><img class="figure-frame" src="assets/img/parteien-infografik.jpg" width="1753" height="1240" loading="lazy" alt="Original-Infografik des Volksbegehrens: Für ÖVP, SPÖ, FPÖ, Grüne und NEOS zeigt je ein Tortendiagramm pro Themenblock den Anteil an Zustimmung (grün), offener Position oder Zustimmung mit Vorbehalt (gelb) und Ablehnung (rot). Gesamtübereinstimmung: ÖVP 51,4 %, SPÖ 97,2 %, FPÖ 71,5 %, Grüne 89,6 %, NEOS 94,4 %. Die ÖVP-Diagramme sind fast vollständig gelb; Ablehnungen gab es vereinzelt bei FPÖ, Grünen und NEOS."></a>
  <figcaption>Original-Infografik des Volksbegehrens vom 27. Juli 2021, nach Themenblock. Grün: Zustimmung · Gelb: offen oder mit Vorbehalt · Rot: Ablehnung. Zum Vergrößern anklicken.<br>Quelle: <a href="https://www.ots.at/presseaussendung/OBS_20210727_OBS0026" rel="noopener">OTS-Aussendung des Volksbegehrens vom 27.7.2021</a>.</figcaption>
 </figure>
</div></section>

{matrix_block()}

<section class="band band-alt"><div class="wrap">
 <h2>Die Zahlen im Überblick</h2>
 <div class="table-wrap"><table><thead><tr><th>Partei</th><th>Punkte</th><th>Übereinstimmung</th><th style="text-align:left">Anmerkung des Volksbegehrens</th></tr></thead><tbody>{rows}</tbody></table></div>
 <p class="muted small" style="margin-top:12px">Quelle: {e(pa["quelle"])}.</p>
 {neos_block()}
</div></section>

<section class="band"><div class="wrap two-col">
 <div>
  <span class="eyebrow">Meinungsumfrage · Juli 2021</span>
  <h2>Was die Bevölkerung dachte</h2>
  <p>Das Österreichische Gallup Institut hat von 6. bis 12. Juli 2021 1.000 Personen ab 16 Jahren befragt und die Ergebnisse dem Volksbegehren unentgeltlich zur Verfügung gestellt.</p>
  <div class="stats" style="grid-template-columns:1fr 1fr;margin:20px 0">
   <div class="stat"><b>{g["bekanntheit"]} %</b><span>hatten nach vier Wochen schon davon gehört</span></div>
   <div class="stat" style="border-right:0"><b>{g["unterschreiben_sicher"]} %</b><span>wollten „auf jeden Fall“ unterschreiben</span></div>
  </div>
  <p class="small muted">„Auf jeden Fall unterschreiben“ nach Parteinähe: {", ".join(f"{p} {v} %" for p, v in g["unterschreiben_nach_partei"])}.</p>
 </div>
 <div>
  <h3>Wie wichtig sind die Anliegen?</h3>
  {gbars}
  <div class="legend"><span><i style="background:var(--blue)"></i>sehr wichtig</span><span><i style="background:var(--blue-soft)"></i>eher wichtig</span></div>
  <p class="muted small" style="margin-top:12px">Quelle: {e(g["quelle"])}.</p>
 </div>
</div></section>'''
    ds = {"@type": "Dataset", "name": "Parteien-Check 2021: Positionen der österreichischen Parlamentsparteien zu den 72 Forderungen des Antikorruptionsvolksbegehrens",
          "description": "Position von ÖVP, SPÖ, FPÖ, Grünen und NEOS (Ja, offen/mit Vorbehalt, Nein) zu jeder der 72 Forderungen, eigene Erhebung des Volksbegehrens, Stand 28. Juli 2021.",
          "temporalCoverage": "2021-06/2021-07", "spatialCoverage": "Österreich", "inLanguage": "de",
          "creator": {"@type": "Organization", "name": "Rechtsstaat & Antikorruptionsvolksbegehren"},
          "isAccessibleForFree": True, "url": SITE_URL + "parteien.html",
          "distribution": [{"@type": "DataDownload", "encodingFormat": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "contentUrl": SITE_URL + "assets/dokumente/parteien-check-2021.xlsx"},
                           {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE_URL + "daten/parteien-check-2021.csv"},
                           {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE_URL + "daten/parteien_matrix.json"}]}
    page("parteien.html", "Parteien-Check 2021: Wer war für welche Antikorruptions-Regel?", body, "Wie ÖVP, SPÖ, FPÖ, Grüne und NEOS 2021 zu jeder der 72 Forderungen des Antikorruptionsvolksbegehrens standen: SPÖ 97,2 %, NEOS 94,4 %, Grüne 89,6 %, FPÖ 71,5 %, ÖVP 51,4 %. Mit Excel-Download.", "parteien.html", jsonld=[ds], priority="0.9")

def matrix_block():
    if not MATRIX: return ""
    P_ = MATRIX["parteien"]
    S = MATRIX["zusammenfassung"]
    # Themen-Heatmap
    hrows = ""
    for t_ in THEMEN:
        cells = ""
        for p in P_:
            z = S[p]["themen"][str(t_["nr"])]
            n = len(t_["forderungen"]); val = (z["ja"] + 0.5 * z["omv"]) / n
            cells += f'<td class="heat" style="--v:{val:.3f}"><b>{round(val*100)} %</b><small>{z["ja"]}✓ {z["omv"]}~ {z["nein"]}✕</small></td>'
        hrows += f'<tr><th scope="row"><a href="#mt-{t_["nr"]}">{t_["nr"]}. {e(KURZ[t_["nr"]])}</a></th>{cells}</tr>'
    tot = "".join(f'<td class="heat" style="--v:{S[p]["punkte"]/72:.3f}"><b>{pct(round(S[p]["punkte"]/72*100,1))}</b><small>{S[p]["ja"]}✓ {S[p]["omv"]}~ {S[p]["nein"]}✕</small></td>' for p in P_)
    heat = f'''<div class="table-wrap"><table class="heat-table"><thead><tr><th>Thema</th>{"".join(f"<th>{e(p)}</th>" for p in P_)}</tr></thead><tbody>{hrows}</tbody><tfoot><tr><td>Gesamt</td>{tot}</tr></tfoot></table></div>'''
    # Detailmatrix
    blocks = ""
    for t_ in THEMEN:
        trs = ""
        for f in t_["forderungen"]:
            m = MX[f["id"]]
            nein = any(v == "Nein" for v in m["positionen"].values())
            short = f["text"] if len(f["text"]) <= 150 else f["text"][:150].rsplit(" ", 1)[0] + " …"
            cells = "".join(f'<td>{pos_chip(p, m["positionen"][p])}</td>' for p in P_)
            trs += f'''<tr id="m-{f["id"].replace(".", "-")}" data-mehr="{int(m["mehrheit"])}" data-nein="{int(nein)}"><th scope="row"><a href="forderung/{fslug(f["id"])}.html">{f["id"]}</a></th><td class="mt-text">{e(short)}</td>{cells}<td>{'<span class="tag mehr">Mehrheit</span>' if m["mehrheit"] else ""}</td></tr>'''
        blocks += f'''<h3 id="mt-{t_["nr"]}" class="mt-head" data-mt-head>{t_["nr"]}. {e(t_["titel"])}</h3>
<div class="table-wrap"><table class="matrix"><thead><tr><th>Nr.</th><th class="mt-text">Forderung</th>{"".join(f"<th>{e(p)}</th>" for p in P_)}<th>Parl.<br>Mehrheit</th></tr></thead><tbody>{trs}</tbody></table></div>'''
    nn = sum(1 for r in MATRIX["forderungen"] if any(v == "Nein" for v in r["positionen"].values()))
    return f'''<section class="band band-soft" id="matrix"><div class="wrap">
 <span class="eyebrow">Wiedergefunden · Stand 28. Juli 2021</span>
 <h2>Jede Partei, jede Forderung</h2>
 <p class="lead">Die Detailauswertung des Volksbegehrens: wie ÖVP, SPÖ, FPÖ, Grüne und NEOS zu jeder einzelnen der 72 Forderungen standen.</p>
 <div class="legend" style="margin:6px 0 22px"><span>{pos_chip("", "Ja")} Zustimmung</span><span>{pos_chip("", "o/mV")} offen oder mit Vorbehalt</span><span>{pos_chip("", "Nein")} Ablehnung</span><span><span class="tag mehr" style="margin:0">Mehrheit</span> die Ja-Parteien hatten zusammen eine Mehrheit im Nationalrat</span></div>
 <h3>Übereinstimmung nach Thema</h3>
 {heat}
 <p class="btns" style="margin:22px 0 34px"><a class="btn btn-primary" href="assets/dokumente/parteien-check-2021.xlsx">{icon("arrow-down")}Als Excel herunterladen</a></p>
 <div class="chips" role="toolbar" aria-label="Filter" style="margin-bottom:8px">
  <button class="chip" type="button" data-mfilter="all" aria-pressed="true">Alle <span class="n">72</span></button>
  <button class="chip" type="button" data-mfilter="mehr" aria-pressed="false">Mit Mehrheit <span class="n">{MATRIX["mehrheit_anzahl"]}</span></button>
  <button class="chip" type="button" data-mfilter="nein" aria-pressed="false">Mit Ablehnung <span class="n">{nn}</span></button>
 </div>
 <p class="mt-hint small muted">Tipp: Die Nummer führt zum vollständigen Text der Forderung.</p>
 {blocks}
 <div class="source-box"><p><strong>Quelle:</strong> {e(MATRIX["quelle"])} Kontrolle: Die übertragenen Positionen ergeben für alle fünf Parteien exakt die veröffentlichten Punktzahlen und genau die 31 als „Parl. Mehrheit“ markierten Forderungen.</p></div>
</div></section>'''

def neos_block():
    pa = A["parteien"]
    lost = f'''<div class="callout" id="detail"><h3>Die Begleitschreiben von ÖVP, SPÖ, FPÖ und Grünen fehlen noch</h3><p>Auf der alten Website standen die schriftlichen Stellungnahmen aller fünf Parteien als PDF. Das Internet Archive hat nur die der NEOS gesichert. Die Positionen aller Parteien zu jeder Forderung sind über die wiedergefundene Detailtabelle oben vollständig erhalten; es fehlen nur die Begründungstexte. Wer sie noch hat, möge sich bitte melden. Ursprüngliche Seite: <a href="{e("https://web.archive.org/web/2023/" + pa["detail_url_alt"])}" rel="noopener">Parteienvergleich in der Wayback Machine</a>.</p></div>'''
    if not NEOS:
        return lost
    intro = "".join(f"<p>{e(p)}</p>" for p in NEOS["einleitung"])
    vb = ""
    by_id = {f["id"]: f for t in THEMEN for f in t["forderungen"]}
    for v in NEOS["vorbehalte"]:
        f = by_id.get(v["id"])
        vb += f'''<li class="demand" id="neos-{v["id"].replace(".", "-")}" style="grid-template-columns:58px 1fr"><span class="nr"><a href="forderungen.html#f-{v["id"].replace(".", "-")}">{v["id"]}</a></span><div><p class="small muted" style="margin-bottom:.5em"><strong>Forderung:</strong> {e(f["text"]) if f else ""}</p><p><strong>NEOS:</strong> {e(v["stellungnahme"])}</p></div></li>'''
    return f'''<div id="neos" style="margin-top:40px">
 <span class="eyebrow">Einzige erhaltene Partei-Antwort</span>
 <h2>Die Antwort der NEOS</h2>
 <p class="muted">Eingelangt am {e(NEOS["eingelangt"])}. Die NEOS stimmten 66 Forderungen zu und begründeten ihre Haltung zu den übrigen sechs (in der Tabelle: viermal „offen“, zweimal „Nein“).</p>
 <div class="two-col">
  <div class="prose">{intro}<p><a class="btn btn-sm" href="assets/dokumente/{NEOS["pdf"]}">{icon("doc")}Antwort als PDF</a></p></div>
  <div><h3 style="font-size:1.05rem">Vorbehalte zu {len(NEOS["vorbehalte"])} Forderungen</h3><ol class="demands" style="margin:0">{vb}</ol></div>
 </div>
</div>
{lost}'''

def linkify_forderung(text):
    def rep(m):
        ids = re.findall(r"(\d)\.(\d+)", m.group(0))
        return re.sub(r"(\d)\.(\d+)", lambda k: f'<a href="forderungen.html#f-{k.group(1)}-{k.group(2)}">{k.group(0)}</a>', m.group(0))
    return re.sub(r"\(Forderung(?:en)? [^)]+\)", rep, e(text))

# ---------------------------------------------------------------- Chronik
def events():
    ev = []
    ev.append({"datum": "2021-06-15", "art": "meilenstein", "titel": "Volksbegehren vorgestellt", "text": "Zwölf Proponentinnen und Proponenten präsentieren das „Rechtsstaat & Anti-Korruptionsvolksbegehren“ mit fünf Themenblöcken und 72 Forderungen."})
    ev.append({"datum": "2022-05-02", "art": "meilenstein", "titel": "Eintragungswoche beginnt", "text": "Bis 9. Mai kann das Volksbegehren auf jedem Gemeindeamt oder online unterschrieben werden."})
    for p in PRESS:
        ev.append({"datum": p["datum"], "art": "presse" if p["art"] == "presse" else "termin", "titel": p["titel"], "text": p["lead"] or p["kurz"][:200] + "…", "url": f'presse/{p["slug"]}.html'})
    for s in A["parlament"]["schritte"]:
        ev.append({"datum": s["datum"], "art": "parlament", "titel": s["titel"], "text": s["text"], "url": s.get("url")})
    for w in WEB_ONLY:
        ev.append({"datum": w["datum"], "art": "website", "titel": w["titel"], "text": w["kurz"][:200] + ("…" if len(w["kurz"]) > 200 else ""), "url": f'beitrag/{w["slug"]}.html'})
    for t in TERMINE:
        ort = f' · {t["ort"]}' if t.get("ort") else ""
        zeit = f', {t["zeit"]} Uhr' if t.get("zeit") else ""
        txt = (t["text"][:180] + "…") if len(t["text"]) > 180 else t["text"]
        meta = " · ".join(x for x in [f'{t["zeit"]} Uhr' if t.get("zeit") else "", t.get("ort") or ""] if x)
        ev.append({"datum": t["datum"], "art": "veranstaltung", "titel": t["titel"], "text": txt, "meta": meta, "url": None, "alt": t["url_alt"]})
    order = {"meilenstein": 0, "parlament": 1, "presse": 2, "website": 3, "termin": 4, "veranstaltung": 5}
    ev.sort(key=lambda x: (x["datum"], order[x["art"]]))
    return ev

def build_chronik():
    ev = events()
    labels = {"presse": "Presse", "website": "Website", "veranstaltung": "Veranstaltung", "termin": "Presse-Termin", "parlament": "Parlament", "meilenstein": "Meilenstein"}
    counts = {k: sum(1 for x in ev if x["art"] == k) for k in labels}
    chips = f'<button class="chip" type="button" data-kind="all" aria-pressed="true">Alle <span class="n">{len(ev)}</span></button>' + "".join(
        f'<button class="chip" type="button" data-kind="{k}" aria-pressed="false">{v} <span class="n">{counts[k]}</span></button>' for k, v in labels.items())
    items, year = "", None
    for x in ev:
        y = x["datum"][:4]
        if y != year:
            items += f'<li class="year-mark" data-year="{y}">{y}</li>'; year = y
        t = e(x["titel"])
        if x.get("url"):
            ext = x["url"].startswith("http")
            t = f'<a href="{e(x["url"])}"{" rel=noopener" if ext else ""}>{t}</a>'
        alt = f' <a class="small muted" href="{e("https://web.archive.org/web/2023/" + x["alt"])}" rel="noopener">Originalseite im Archiv</a>' if x.get("alt") else ""
        items += f'''<li class="tl {x["art"]}" data-kind="{x["art"]}" data-year="{y}"><time datetime="{x["datum"]}">{datum(x["datum"], True)}</time><span class="dot" aria-hidden="true"></span><div class="tl-body"><span class="tag">{labels[x["art"]]}</span><h3>{t}</h3>{f'<p class="small muted" style="margin-bottom:2px">{icon("calendar")} {e(x["meta"])}</p>' if x.get("meta") else ""}<p>{e(x["text"])}{alt}</p></div></li>'''
    body = page_hero("Chronik", "Von der Einreichung bis zum Parlament", f"Alle Presseaussendungen, Website-Beiträge, {counts['veranstaltung']} Veranstaltungen und die parlamentarischen Schritte von Juni 2021 bis April 2023, in zeitlicher Reihenfolge. Die Texte sind vollständig archiviert.") + f'''
<div class="toolbar"><div class="wrap"><div class="chips" role="toolbar" aria-label="Filter">{chips}</div></div></div>
<section class="band-tight"><div class="wrap"><ol class="timeline" style="margin-top:12px">{items}</ol></div></section>'''
    page("chronik.html", "Chronik 2021–2023: Presse, Veranstaltungen, Parlament", body, "Chronik des Antikorruptionsvolksbegehrens 2021–2023: alle Presseaussendungen, Termine und parlamentarischen Schritte.", "chronik.html")

def archiv_kopf(iso, key):
    """Kopfzeile für archivierte Texte der Initiative + ggf. redaktioneller Hinweis des Archivs."""
    out = f'<div class="archiv-kopf"><p>Archivierter Text der Initiative im Originalwortlaut vom {datum(iso)}. Keine Aussage des Archivs; spätere Entwicklungen sind nicht berücksichtigt.</p></div>'
    h = HINWEISE.get(key)
    if isinstance(h, str): h = HINWEISE.get(h)
    if h:
        q = " ".join(f'<a href="{e(u)}" rel="noopener">{e(t)}</a>.' for t, u in h["quellen"])
        out += f'<div class="archiv-hinweis"><p><strong>Hinweis des Archivs (Stand {datum(h["stand"])}):</strong> {h["html"]} <span class="small">Quellen: {q}</span></p></div>'
    return out

GALERIE_HOSTS = {"www.apa-fotoservice.at", "apa-fotoservice.at"}
def galerie_url(u):
    """Nur https-Adressen der APA-Fotogalerie werden verlinkt, alles andere (auch javascript:) fällt weg."""
    try: t = urlsplit(str(u or ""))
    except ValueError: return None
    return u if t.scheme == "https" and t.netloc in GALERIE_HOSTS else None

def build_presse():
    for i, p in enumerate(PRESS):
        prev = PRESS[i-1] if i > 0 else None
        nxt = PRESS[i+1] if i < len(PRESS)-1 else None
        korr = ""
        if p["id"] == "OTS_20211127_OTS0013" and "OTS_20211127_OTS0018" in KORREKTUR:
            k = KORREKTUR["OTS_20211127_OTS0018"]
            korr = f'<div class="callout"><h3>Korrektur vom selben Tag</h3><div class="prose">{k["html"]}</div></div>'
        pager = '<nav class="pager" aria-label="Weitere Aussendungen">'
        if prev: pager += f'<a href="{prev["slug"]}.html"><small>← Vorherige</small>{e(prev["titel"])}</a>'
        if nxt: pager += f'<a class="next" href="{nxt["slug"]}.html"><small>Nächste →</small>{e(nxt["titel"])}</a>'
        pager += "</nav>"
        gal = f' · <a href="{e(p["fotogalerie"])}" rel="noopener">Fotos in der APA-Fotogalerie</a>' if galerie_url(p.get("fotogalerie")) else ""
        art = "Termin-Ankündigung" if p["art"] == "termin" else "Presseaussendung"
        body = f'''<section class="band-tight band-alt"><div class="wrap"><a class="arrow-link" href="../chronik.html">{icon("arrow-left")} Zur Chronik</a></div></section>
<section class="band" style="padding-top:40px"><div class="wrap"><article class="article">
 <div class="article-meta"><span>{icon("calendar", "")} {datum(p["datum"])}, {p["zeit"]} Uhr</span><span>{art}</span><span>{p["woerter"]} Wörter</span></div>
 {archiv_kopf(p["datum"], p["id"])}
 <h1>{e(p["titel"])}</h1>
 {f'<p class="lead">{e(p["lead"])}</p>' if p["lead"] else ""}
 <div class="prose">{p["html"]}</div>
 {korr}
 <div class="source-box"><p><strong>Quelle:</strong> Presseaussendung des Rechtsstaat &amp; Anti-Korruptionsvolksbegehrens über APA-OTS, {datum(p["datum"])} ({p["id"].replace("_", " ")}). <a href="{e(p["ots_url"])}" rel="noopener">Original bei OTS.at</a>{gal}. Kontaktangaben für Journalist:innen wurden weggelassen; Links im Text zeigen auf die ursprünglichen Ziele und funktionieren teils nicht mehr.</p></div>
 {pager}
</article></div></section>'''
        art_ld = {"@type": "NewsArticle", "headline": p["titel"][:110], "datePublished": p["datum"], "inLanguage": "de-AT",
                  "author": {"@type": "Organization", "name": "Rechtsstaat & Antikorruptionsvolksbegehren"},
                  "isBasedOn": p["ots_url"], "description": p["lead"] or p["kurz"][:200], "image": SITE_URL + "assets/social-card.png"}
        page(f'presse/{p["slug"]}.html', p["titel"], body, p["lead"] or p["kurz"][:160], "chronik.html", jsonld=[art_ld], og_type="article", lastmod=p["datum"], priority="0.5")

def build_beitraege():
    items = sorted(WEB_ONLY, key=lambda w: w["datum"])
    for i, w in enumerate(items):
        prev = items[i-1] if i > 0 else None
        nxt = items[i+1] if i < len(items)-1 else None
        body_html = w["html"].replace('href="@doc/', 'href="../assets/dokumente/')
        pager = '<nav class="pager" aria-label="Weitere Website-Beiträge">'
        if prev: pager += f'<a href="{prev["slug"]}.html"><small>← Vorheriger Beitrag</small>{e(prev["titel"])}</a>'
        if nxt: pager += f'<a class="next" href="{nxt["slug"]}.html"><small>Nächster Beitrag →</small>{e(nxt["titel"])}</a>'
        pager += "</nav>"
        body = f'''<section class="band-tight band-alt"><div class="wrap"><a class="arrow-link" href="../chronik.html">{icon("arrow-left")} Zur Chronik</a></div></section>
<section class="band" style="padding-top:40px"><div class="wrap"><article class="article">
 <div class="article-meta"><span>{icon("calendar")} {datum(w["datum"])}</span><span>Beitrag auf antikorruptionsbegehren.at</span><span>{w["woerter"]} Wörter</span></div>
 {archiv_kopf(w["datum"], w["slug"])}
 <h1>{e(w["titel"])}</h1>
 <div class="prose">{body_html}</div>
 <div class="source-box"><p><strong>Quelle:</strong> Beitrag auf der Website des Rechtsstaat &amp; Anti-Korruptionsvolksbegehrens, {datum(w["datum"])}, gesichert über das Internet Archive: <a href="{e("https://web.archive.org/web/2023/" + w["url_alt"])}" rel="noopener">Originalseite in der Wayback Machine</a>. Bilder wurden nicht übernommen; Links zur alten Website führen ins Archiv.</p></div>
 {pager}
</article></div></section>'''
        art_ld = {"@type": "Article", "headline": w["titel"][:110], "datePublished": w["datum"], "inLanguage": "de-AT",
                  "author": {"@type": "Organization", "name": "Rechtsstaat & Antikorruptionsvolksbegehren"},
                  "isBasedOn": "https://web.archive.org/web/2023/" + w["url_alt"], "description": w["kurz"][:200], "image": SITE_URL + "assets/social-card.png"}
        page(f'beitrag/{w["slug"]}.html', w["titel"], body, w["kurz"][:160], "chronik.html", jsonld=[art_ld], og_type="article", lastmod=w["datum"], priority="0.5")

# ---------------------------------------------------------------- Dokumente & Videos
def build_material():
    docs = "".join(f'''<article class="card"><div class="card-body">
 <span class="meta">{icon("doc")}{e(d)}</span>
 <h3><a href="assets/dokumente/{f}">{e(t)}</a></h3>
 <p class="muted small" style="margin:0">{e(desc)}</p>
 <div class="card-foot"><span class="meta">{"Excel" if f.endswith(".xlsx") else "PDF"} · {(SRC / "assets/dokumente" / f).stat().st_size // 1024} KB</span>{icon("arrow-down")}</div>
</div></article>''' for f, t, d, desc in DOKUMENTE)
    vids = "".join(f'''<article class="video"><div class="video-frame" data-yt="{v["id"]}"><button type="button" aria-label="Video abspielen: {e(v["titel"])}"><span><span class="play">{icon("play")}</span><small>Beim Abspielen wird eine Verbindung zu YouTube hergestellt.</small></span></button></div><div class="card-body"><h3>{e(v["titel"])}</h3><a class="meta" href="https://www.youtube.com/watch?v={v["id"]}" rel="noopener">{icon("external")}Auf YouTube ansehen</a></div></article>''' for v in A["videos"])
    k = A["kanaele"]
    body = page_hero("Dokumente &amp; Videos", "Originaldokumente zum Nachlesen", "Die PDFs, die das Volksbegehren veröffentlicht hat, gesichert aus dem Internet Archive, dazu die Parlamentsdokumente und die Videos.") + f'''
<section class="band"><div class="wrap">
 <div class="section-head"><div><h2>Dokumente des Volksbegehrens</h2><p>Unverändert, wie sie auf antikorruptionsbegehren.at zum Download standen.</p></div></div>
 <div class="cards">{docs}</div>
 <div class="two-col" style="margin-top:40px">
  <div><h3>Parlament</h3><ul class="checklist">
   <li>{icon("parliament")}<span><a href="https://www.parlament.gv.at/dokument/XXVII/I/1626/fname_1457185.pdf" rel="noopener">1626 d.B.: Volksbegehren samt Ergebnis</a> (PDF)</span></li>
   <li>{icon("parliament")}<span><a href="https://www.parlament.gv.at/dokument/XXVII/I/1910/fname_1513940.pdf" rel="noopener">1910 d.B.: Bericht des Justizausschusses</a> (PDF)</span></li>
   <li>{icon("parliament")}<span><a href="https://www.parlament.gv.at/dokument/XXVII/I/1910/imfname_1513941.pdf" rel="noopener">Anlage 1: Stellungnahme des Bevollmächtigten</a> (PDF)</span></li>
  </ul></div>
  <div><h3>Umfrage</h3><ul class="checklist">
   <li>{icon("pie")}<span><a href="https://web.archive.org/web/20210727112530/https://antikorruptionsbegehren.at/wp-content/uploads/2021/07/Umfrage_Volksbegehren_Juli-2021.pdf" rel="noopener">Gallup-Umfrage „Rechtsstaat &amp; Anti-Korruptionsvolksbegehren“, Juli 2021</a> (PDF in der Wayback Machine; Rechte beim Österreichischen Gallup Institut)</span></li>
  </ul></div>
 </div>
</div></section>
<section class="band band-alt" id="videos"><div class="wrap">
 <div class="section-head"><div><h2>Videos</h2><p>Noch auf dem YouTube-Kanal des Volksbegehrens online. Jedes Video lädt erst nach einem Klick.</p></div></div>
 <div class="cards">{vids}</div>
 <p class="muted small" style="margin-top:28px">Weitere Kanäle des Volksbegehrens (Stand 2023): <a href="{k["youtube"]}" rel="noopener">YouTube</a> · <a href="{k["twitter"]}" rel="noopener">X/Twitter @antikorruption1</a> · <a href="{k["instagram"]}" rel="noopener">Instagram</a>.</p>
</div></section>'''
    page("material.html", "Dokumente & Videos", body, "Originaldokumente (PDF) und Videos des Rechtsstaat & Anti-Korruptionsvolksbegehrens.", "material.html")
    # alte Adresse weiterleiten
    (OUT / "videos.html").write_text('<!doctype html><html lang="de"><meta charset="utf-8"><title>Weiterleitung</title><meta http-equiv="refresh" content="0; url=material.html#videos"><link rel="canonical" href="material.html#videos"><p><a href="material.html#videos">Zu den Videos</a></p></html>\n', encoding="utf-8")

def vollname(x):
    pre, _, suf = x["titel"].partition(", ")
    return f'{pre} {x["name"]}' + (f", {suf}" if suf else "")

# ---------------------------------------------------------------- Menschen
def build_menschen():
    pr = A["proponenten"]
    def ini(n):
        parts = n.split()
        return (parts[0][0] + parts[-1][0]).upper()
    cards = "".join(f'''<article class="person" id="{pslug(x["name"])}"><blockquote>{e(x["zitat"])}</blockquote><div class="who"><span class="avatar" aria-hidden="true">{ini(x["name"])}</span><div><h3 class="pname">{e(vollname(x))}</h3><span>{e(x["funktion"])}</span></div></div></article>''' for x in pr["personen"])
    org = "".join(f"<li>{e(o)}</li>" for o in A["allianz"]["organisationen"])
    body = page_hero("Menschen", "Wer hinter dem Volksbegehren stand", "Zwölf Proponentinnen und Proponenten, viele mit jahrzehntelanger Erfahrung in Justiz, Rechnungshof, Politik, Wissenschaft und Medien, ohne eine Partei oder große Organisation im Rücken.") + f'''
<section class="band"><div class="wrap">
 <div class="quote-grid">{cards}</div>
 <p class="muted small" style="margin-top:8px">{e(pr["bevollmaechtigte"])}. Zitate von der Startseite der ursprünglichen Website (Stand April 2022).</p>
</div></section>
<section class="band band-soft" id="unterstuetzer"><div class="wrap">
 <div class="section-head"><div><span class="eyebrow">Unterstützer:innen</span><h2>{len(UNTERST)} bekannte Stimmen für das Volksbegehren</h2><p>Auszug, wie ihn die Website zuletzt (2023) zeigte, in alphabetischer Reihenfolge.</p></div></div>
 <nav class="namen" aria-label="Alle Unterstützer:innen">{" · ".join(f'<a href="#{pslug(u["name"])}">{e(u["name"])}</a>' for u in UNTERST)}</nav>
 <div class="quote-grid">{"".join(f'<article class="person" id="{pslug(u["name"])}"><blockquote>{e(u["zitat"])}</blockquote><div class="who"><span class="avatar" aria-hidden="true">{ini(u["name"])}</span><div><h3 class="pname">{e(u["name"])}</h3><span>{e(u["funktion"])}</span></div></div></article>' for u in sorted(UNTERST, key=lambda u: u["name"].split()[-1]))}</div>
 <p class="muted small" style="margin-top:24px">Quelle: Seite „Unterstützer/innen“ auf antikorruptionsbegehren.at, gesichert über das Internet Archive. Die Porträtfotos wurden nicht übernommen.</p>
</div></section>
<section class="band band-alt"><div class="wrap two-col">
 <div><span class="eyebrow">Dezember 2021</span><h2>Breite Allianz gegen Machtmissbrauch</h2><p>Zum Welt-Antikorruptionstag am 9. Dezember 2021 haben sich zwölf zivilgesellschaftliche Organisationen dem Volksbegehren angeschlossen und eine gemeinsame Erklärung unterzeichnet: „Es ist genug – so wollen wir nicht sein!“</p><a class="btn" href="presse/{next(p["slug"] for p in PRESS if p["id"]=="OTS_20211207_OTS0144")}.html">Zur Erklärung {icon("arrow-right")}</a></div>
 <ul class="pill-list" aria-label="Organisationen der Allianz">{org}</ul>
</div></section>
<section class="band"><div class="wrap features">
 <div class="feature"><div class="icon-circle blue">{icon("users")}</div><h3>Ohne Partei im Rücken</h3><p>Laut Proponent:innen das erste Volksbegehren dieser Art ohne formelle Unterstützung einer Partei oder größeren Organisation.</p></div>
 <div class="feature"><div class="icon-circle">{icon("megaphone")}</div><h3>Ohne Werbekampagne</h3><p>Finanziert aus eigenen Mitteln und Kleinspenden; geplant waren „deutlich weniger als 100.000 Euro“. Gesetzt wurde auf „die Kraft der Argumente“.</p></div>
 <div class="feature"><div class="icon-circle red">{icon("calendar")}</div><h3>Aktionen statt Plakate</h3><p>Pressekonferenzen, Kinoabende zur Ibiza-Affäre, eine Matinée vor der Eintragungswoche und die Medienaktion „Justitia in Not“.</p></div>
</div></section>'''
    personen_ld = {"@type": "ItemList", "name": "Proponent:innen und Unterstützer:innen des Rechtsstaat & Antikorruptionsvolksbegehrens",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Person", "name": n, "description": f, "url": SITE_URL + "menschen.html#" + pslug(n)}}
                            for i, (n, f) in enumerate([(vollname(x), x["funktion"]) for x in pr["personen"]] + [(u["name"], u["funktion"]) for u in UNTERST])]}
    page("menschen.html", "Menschen hinter dem Antikorruptionsvolksbegehren", body, "Wer hinter dem Antikorruptionsvolksbegehren stand: Irmgard Griss, Heinz Mayer, Franz Fiedler, Walter Geyer, Martin Kreutner, Heide Schmidt und weitere Proponent:innen sowie 53 bekannte Unterstützer:innen.", "menschen.html", jsonld=[personen_ld])

# ---------------------------------------------------------------- Ergebnis & Bilanz
def build_ergebnis():
    er = A["ergebnis"]
    mx = max(r[3] for r in er["laender"])
    rows = "".join(f'<tr><td>{r[0]}</td><td>{zahl(r[1])}</td><td><strong>{zahl(r[2])}</strong></td><td>{str(r[3]).replace(".", ",")} %<span class="mini-bar" style="width:{r[3]/mx*70:.0f}px"></span></td><td>{zahl(r[4])}</td><td>{zahl(r[5])}</td></tr>' for r in er["laender"])
    g = er["gesamt"]
    foot = f'<tr><td>{g[0]}</td><td>{zahl(g[1])}</td><td>{zahl(g[2])}</td><td>{str(g[3]).replace(".", ",")} %</td><td>{zahl(g[4])}</td><td>{zahl(g[5])}</td></tr>'
    steps = "".join(f'''<li class="tl parlament"><time datetime="{s["datum"]}">{datum(s["datum"], True)}</time><span class="dot" aria-hidden="true"></span><div class="tl-body"><h3>{f'<a href="{s["url"]}" rel="noopener">{e(s["titel"])}</a>' if s.get("url") else e(s["titel"])}</h3><p>{e(s["text"])}</p></div></li>''' for s in A["parlament"]["schritte"])
    b = A["bilanz"]
    anerk = "".join(f'<li>{icon("check")}<span>{e(x)}</span></li>' for x in b["anerkannt"])
    offen = "".join(f'<li>{icon("x")}<span>{e(x)}</span></li>' for x in b["offene_punkte"])
    exp = "".join(f"<li>{e(x)}</li>" for x in A["parlament"]["experten"])
    body = page_hero("Ergebnis &amp; Bilanz", "307.629 Unterschriften – und dann?", "Wie das Volksbegehren abgeschnitten hat, wie das Parlament damit umgegangen ist und was die Initiatoren Anfang 2023 als Bilanz zogen.") + f'''
<section class="band"><div class="wrap">
 <div class="stats">
  <div class="stat"><b>{zahl(g[2])}</b><span>gültige Unterschriften</span></div>
  <div class="stat"><b>{str(g[3]).replace(".", ",")} %</b><span>der Stimmberechtigten</span></div>
  <div class="stat"><b>{zahl(g[4])}</b><span>Unterstützungserklärungen vorab</span></div>
  <div class="stat"><b>{zahl(g[5])}</b><span>Eintragungen 2.–9. Mai 2022</span></div>
 </div>
 <h2 style="margin-top:48px">Ergebnis nach Bundesländern</h2>
 <div class="table-wrap"><table><thead><tr>{"".join(f"<th>{c}</th>" for c in er["spalten"])}</tr></thead><tbody>{rows}</tbody><tfoot>{foot}</tfoot></table></div>
 <p class="muted small" style="margin-top:12px">Quelle: {e(er["quelle"])}. Ab 100.000 Unterschriften muss der Nationalrat ein Volksbegehren behandeln (Art. 41 Abs. 2 B-VG).</p>
</div></section>

<section class="band band-alt"><div class="wrap two-col">
 <div><span class="eyebrow">Parlamentarische Behandlung</span><h2>Der Weg durch den Nationalrat</h2><ol class="timeline" style="margin-top:24px">{steps}</ol></div>
 <div><h3>Expert:innen im Hearing am 19. Jänner 2023</h3><p class="muted small">Von allen Klubs nominiert, einstimmig beigezogen:</p><ul class="pill-list">{exp}</ul>
 <div class="callout blue" style="margin-top:28px"><p>„Allgemeine Wortspenden und Ankündigungen sind noch keine harte und ehrliche Währung. Darum werden wir beharrlich dranbleiben, bis die berechtigten Anliegen der Bevölkerung umgesetzt werden.“</p><p class="small muted">Martin Kreutner nach dem Hearing, 19. Jänner 2023</p></div></div>
</div></section>

{bilanz26_html()}

<section class="band"><div class="wrap">
 <span class="eyebrow">Bilanz der Initiatoren · 30. Jänner 2023</span>
 <h2>11 % umgesetzt, 61 % offen</h2>
 <p class="lead">{e(b["text"])}</p>
 <div class="stack" role="img" aria-label="{b["pct_umgesetzt"]} % umgesetzt, {b["pct_teilweise"]} % teilweise, {b["pct_offen"]} % offen" style="margin-top:20px">
  <div style="width:{b["pct_umgesetzt"]}%;background:var(--yes)">{b["pct_umgesetzt"]} %</div><div style="width:{b["pct_teilweise"]}%;background:var(--open)">{b["pct_teilweise"]} %</div><div style="width:{b["pct_offen"]}%;background:var(--bg-alt);color:var(--ink)">{b["pct_offen"]} %</div>
 </div>
 <div class="legend"><span><i style="background:var(--yes)"></i>im Wesentlichen umgesetzt</span><span><i style="background:var(--open)"></i>teilweise oder bald wahrscheinlich</span><span><i style="background:var(--bg-alt)"></i>offen</span></div>
 <div class="two-col" style="margin-top:44px">
  <div><h3>Anerkannte Fortschritte</h3><ul class="checklist">{anerk}</ul></div>
  <div><h3>Offene Baustellen</h3><ul class="checklist">{offen}</ul></div>
 </div>
 <p class="muted small" style="margin-top:28px">Quelle: {e(b["quelle"])}, <a href="https://www.parlament.gv.at/dokument/XXVII/I/1910/imfname_1513941.pdf" rel="noopener">PDF</a>. Diese Einschätzung bildet den Stand von Jänner 2023 ab; spätere Gesetze (etwa das 2024 beschlossene Informationsfreiheitsgesetz) sind hier nicht berücksichtigt.</p>
</div></section>'''
    page("ergebnis.html", "Ergebnis: 307.629 Unterschriften und was umgesetzt wurde", body, "Ergebnis des Antikorruptionsvolksbegehrens nach Bundesländern (307.629 Unterschriften), die Behandlung im Nationalrat 2022/23 und die Bilanz der Initiatoren: 2026 erst 5 von 72 Forderungen vollständig umgesetzt.", "ergebnis.html")

def bilanz26_html():
    if not B26: return ""
    gen = "".join(f'<li>{icon("check")}<span><a href="forderung/{fslug(x["id"])}.html">Forderung {x["id"]}</a>: {e(x["text"])}</span></li>' for x in B26["genannt_umgesetzt"])
    emp = "".join(f'<li>{icon("arrow-right")}<span>{e(x)}</span></li>' for x in B26["empfehlungen"])
    q = " · ".join(f'<a href="{e(s["url"])}" rel="noopener">{e(s["titel"])}</a>' for s in B26["quellen"])
    return f'''<section class="band band-soft" id="bilanz-2026"><div class="wrap">
 <span class="eyebrow">Fünf Jahre danach · {datum(B26["datum"])}</span>
 <h2>{zahl(B26["umgesetzt_prozent"])} % umgesetzt</h2>
 <p class="lead">Bei einer {e(B26["anlass"])} zogen {e(", ".join(B26["podium"][:-1]))} und {e(B26["podium"][-1])} Bilanz: Von 72 Forderungen sind nur {B26["vollstaendig"]} vollständig umgesetzt, {B26["teilweise"]} teilweise und {B26["nicht"]} gar nicht.</p>
 <div class="stats" style="margin:24px 0">
  <div class="stat"><b>{zahl(B26["umgesetzt_prozent"])} %</b><span>umgesetzt (laut Initiatoren)</span></div>
  <div class="stat"><b>{B26["vollstaendig"]}</b><span>vollständig umgesetzt</span></div>
  <div class="stat"><b>{B26["teilweise"]}</b><span>teilweise umgesetzt</span></div>
  <div class="stat"><b>{B26["nicht"]}</b><span>gar nicht umgesetzt</span></div>
 </div>
 <div class="two-col" style="margin-top:32px">
  <div><h3>Ausdrücklich als umgesetzt genannt</h3><ul class="checklist">{gen}</ul><p class="small muted" style="margin-top:12px">Positiv hervorgehoben wurden außerdem die {e(B26["positiv_hervorgehoben"])}.</p></div>
  <div><h3>Zehn neue Empfehlungen an die Politik</h3><p class="small muted">{e(B26["empfehlungen_einleitung"])}</p><ul class="checklist">{emp}</ul></div>
 </div>
 <p class="muted small" style="margin-top:24px">{e(B26["hinweis"])} Quellen: {q}.</p>
</div></section>'''

# ---------------------------------------------------------------- Einzelseiten je Forderung
def build_forderung_pages():
    flat = [(t_, f) for t_ in THEMEN for f in t_["forderungen"]]
    for i, (t_, f) in enumerate(flat):
        m = MX.get(f["id"])
        prev = flat[i-1][1] if i > 0 else None
        nxt = flat[i+1][1] if i < len(flat)-1 else None
        rows = ""
        if m:
            for p in MATRIX["parteien"]:
                v = m["positionen"][p]
                rows += f'<tr><th scope="row">{e(p)}</th><td>{pos_chip(p, v)}</td><td style="text-align:left">{POS_TXT[v][0].upper() + POS_TXT[v][1:]}</td></tr>'
        mehr = ""
        if m:
            mehr = ('<p><span class="tag mehr">Mehrheit</span> Nach den Antworten der Parteien hätte diese Forderung 2021 eine Mehrheit im Nationalrat gehabt.</p>'
                    if m["mehrheit"] else '<p class="muted small">Nach den Antworten der Parteien gab es 2021 für diese Forderung keine sichere Mehrheit im Nationalrat.</p>')
        neos = f'<div class="callout blue"><h3>Begründung der NEOS</h3><p>{e(m["neos_begruendung"])}</p><p class="small muted">Aus dem Antwortschreiben vom 1. Juli 2021 · <a href="../assets/dokumente/parteien-check-antwort-neos.pdf">PDF</a></p></div>' if m and m.get("neos_begruendung") else ""
        status = f'<div class="callout" style="border-left-color:var(--yes);background:var(--bg-soft)"><h3>Laut Bilanz 2026 umgesetzt</h3><p>{e(UMGESETZT_2026[f["id"]])}</p><p class="small muted">Bilanz der Initiatoren vom 24. Juni 2026 · <a href="../ergebnis.html#bilanz-2026">mehr dazu</a></p></div>' if f["id"] in UMGESETZT_2026 else ""
        thema_link = ""
        if f["id"] in THEMA_ZU_FORDERUNG:
            tt = next(x for x in THEMENSEITEN if x["slug"] == THEMA_ZU_FORDERUNG[f["id"]])
            thema_link = f'<div class="callout"><h3>Was ist seither passiert?</h3><p>Die Entwicklung seit 2021 – Gesetze, Entwürfe, offene Punkte – steht auf der Themenseite <a href="../themen/{tt["slug"]}.html">{e(tt["titel"])}</a>.</p></div>'
        title = f'Forderung {f["id"]}: {KURZTITEL[f["id"]]}'
        pager = '<nav class="pager" aria-label="Weitere Forderungen">'
        if prev: pager += f'<a href="{fslug(prev["id"])}.html"><small>← Forderung {prev["id"]}</small>{e(KURZTITEL[prev["id"]])}</a>'
        if nxt: pager += f'<a class="next" href="{fslug(nxt["id"])}.html"><small>Forderung {nxt["id"]} →</small>{e(KURZTITEL[nxt["id"]])}</a>'
        pager += "</nav>"
        if f["id"] == "4.16":
            thema_link += '<div class="callout"><h3>Selbst etwas melden?</h3><p>Welche Stelle zuständig ist und wer heute vor Kündigung geschützt ist, steht unter <a href="../korruption-melden.html">Korruption melden: wo und wie</a>.</p></div>'
        body = f'''<section class="band-tight band-alt"><div class="wrap"><a class="arrow-link" href="../forderungen.html#thema-{t_["nr"]}">{icon("arrow-left")} Alle Forderungen zu Thema {t_["nr"]}</a></div></section>
<section class="band" style="padding-top:40px"><div class="wrap"><article class="article">
 <div class="article-meta"><span>Thema {t_["nr"]}: {e(t_["titel"])}</span><span>Forderung {f["gesamt_nr"]} von 72</span></div>
 <h1>{e(title)}</h1>
 <p class="small muted">Überschrift vom Archiv. Wortlaut des Volksbegehrens:</p>
 <blockquote class="demand-quote">{e(f["text"])}</blockquote>
 {status}
 {thema_link}
 <h2 style="font-size:1.3rem;margin-top:2rem">Wie standen die Parteien dazu? (Juli 2021)</h2>
 <div class="table-wrap" style="max-width:30rem"><table><tbody>{rows}</tbody></table></div>
 {mehr}
 {neos}
 <div class="source-box"><p><strong>Quelle:</strong> Text des Volksbegehrens, <a href="https://www.parlament.gv.at/gegenstand/XXVII/I/1626" rel="noopener">1626 d.B., Parlament Österreich</a>. Positionen der Parteien: <a href="../parteien.html#m-{fslug(f["id"])}">Parteien-Check des Volksbegehrens, Stand 28. Juli 2021</a>.</p></div>
 {pager}
</article></div></section>'''
        desc = f'{KURZTITEL[f["id"]]}: Forderung {f["id"]} des Antikorruptionsvolksbegehrens 2021 im Wortlaut und wie ÖVP, SPÖ, FPÖ, Grüne und NEOS dazu standen.'
        cw = {"@type": "CreativeWork", "name": f'Forderung {f["id"]} des Rechtsstaat & Antikorruptionsvolksbegehrens', "text": f["text"], "inLanguage": "de",
              "isPartOf": {"@type": "CreativeWork", "name": "Die 72 Forderungen des Rechtsstaat & Antikorruptionsvolksbegehrens", "url": SITE_URL + "forderungen.html"},
              "author": {"@type": "Organization", "name": "Rechtsstaat & Antikorruptionsvolksbegehren"}, "dateCreated": "2021-06-15"}
        page(f'forderung/{fslug(f["id"])}.html', title, body, desc, "forderungen.html", jsonld=[cw], priority="0.7")

# ---------------------------------------------------------------- Dateien für Suchmaschinen und KI
def build_themen():
    """Themenseiten: Was das Volksbegehren forderte – und was seit 2021 passiert ist (mit Quellen)."""
    if not THEMENSEITEN: return
    alle = {f["id"]: (t_, f) for t_ in THEMEN for f in t_["forderungen"]}
    def quelle(titel, url):
        return f'<a href="{e(url)}" rel="noopener">{e(titel)}</a>' if url else e(titel)
    def quellen(l):  # [Titel, Adresse, Titel, Adresse, …]
        return ", ".join(quelle(l[i], l[i+1]) for i in range(0, len(l), 2))
    for t in THEMENSEITEN:
        stand = t.get("stand", THEMEN_STAND)
        dem = ""
        for fid in sorted(t["forderungen"], key=lambda x: [int(n) for n in x.split(".")]):
            if fid not in alle: continue
            _, f = alle[fid]; m = MX.get(fid)
            chips = "".join(pos_chip(p, m["positionen"][p], label=True) for p in MATRIX["parteien"]) if m else ""
            badge = '<span class="tag mehr">2021 Mehrheit möglich</span>' if m and m.get("mehrheit") else ""
            ums = '<span class="tag" style="background:var(--yes);color:#fff">laut Bilanz 2026 umgesetzt</span>' if fid in UMGESETZT_2026 else ""
            dem += f'''<li class="thema-forderung"><a class="fid" href="forderung/{fslug(fid)}.html">Forderung {fid}</a> {ums}<p>{e(f["text"])}</p>{('<div class="chips-row" aria-label="Positionen der Parteien 2021">' + chips + " " + badge + "</div>") if chips else ""}</li>'''
        kd = lambda d: datum(d, True) if len(d) == 10 else (f"{d[5:7]}.{d[:4]}" if len(d) == 7 else d)
        zeit = "".join(f'''<li class="tl parlament"><time datetime="{d}">{kd(d)}</time><span class="dot" aria-hidden="true"></span><div class="tl-body"><p>{e(txt)}</p><p class="small muted">Quelle: {quellen(q)}</p></div></li>''' for d, txt, *q in sorted(t["fakten"], key=lambda x: x[0]))
        regel = ""
        if t.get("regelung"):
            regel = '<h2>So regelt es das Gesetz</h2><ul class="thema-liste">' + "".join(f"<li>{e(x)}</li>" for x in t["regelung"]) + f'</ul><p class="small muted">Quelle: {quellen(t["regelung_quelle"])}</p>'
        offen = "".join(f'<li>{e(txt)} <span class="small muted">– {quellen(q)}</span></li>' for txt, *q in t["offen"])
        rp = t.get("regierungsprogramm")
        rp_html = f'<h2>Was die Regierung plant</h2><p>{e(rp[0])}</p><p class="small muted">Quelle: {quelle(rp[1], rp[2])}</p>' if rp else ""
        ini = t.get("initiatoren_2026")
        ini_html = f'<div class="callout blue"><h3>Was die Initiatoren 2026 sagen</h3><p>{e(ini[0])}</p><p class="small muted">Quelle: {quellen(ini[1:])} · <a href="ergebnis.html#bilanz-2026">Bilanz 2026 im Archiv</a></p></div>' if ini else ""
        andere = " · ".join(f'<a href="themen/{x["slug"]}.html">{e(x["kurz"])}</a>' for x in THEMENSEITEN if x["slug"] != t["slug"])
        body = page_hero("Thema", e(t["titel"]), e(t["einleitung"])) + f'''
<section class="band"><div class="wrap"><article class="article">
 <p class="small muted">Stand: {datum(stand)} · Zusammenstellung dieses inoffiziellen Archivs aus öffentlichen Quellen, keine Stellungnahme der Initiatoren.</p>
 <h2>Was seit 2021 passiert ist</h2>
 <ol class="timeline thema-zeit">{zeit}</ol>
 {regel}
 <h2>Was offen ist</h2>
 <ul class="thema-liste">{offen}</ul>
 {rp_html}
 {ini_html}
 <h2>Was das Volksbegehren 2021 forderte</h2>
 <ul class="thema-forderungen">{dem}</ul>
 <p class="small muted">Positionen der Parteien laut <a href="parteien.html">Parteien-Check vom Juli 2021</a>: ✓ Zustimmung · ~ offen oder mit Vorbehalt · ✕ Ablehnung.</p>
 <div class="source-box"><p><strong>Hinweis:</strong> Jede Aussage auf dieser Seite ist mit ihrer Quelle verlinkt. Fehler oder Neuigkeiten bitte an die Adresse im <a href="impressum.html">Impressum</a>.</p></div>
 <p style="margin-top:28px"><strong>Weitere Themen:</strong> {andere} · <a href="themen.html">Alle Themen</a></p>
 <p><strong>Sie wissen von einem Fall?</strong> <a href="korruption-melden.html">Korruption melden: wo und wie</a></p>
</article></div></section>'''
        body = body.replace('href="themen/', 'href="').replace('href="forderung/', 'href="../forderung/').replace('href="parteien.html', 'href="../parteien.html').replace('href="ergebnis.html', 'href="../ergebnis.html').replace('href="impressum.html', 'href="../impressum.html').replace('href="themen.html', 'href="../themen.html').replace('href="korruption-melden.html', 'href="../korruption-melden.html')
        art = {"@type": "Article", "headline": t["seo_titel"], "description": t["beschreibung"], "inLanguage": "de-AT",
               "dateModified": stand, "datePublished": "2026-12-05", "about": t["titel"],
               "author": {"@type": "Organization", "name": "Antikorruptionsbegehren-Archiv (inoffiziell)", "url": SITE_URL},
               "citation": sorted({x[3] for x in t["fakten"] if x[3]})}
        page(f'themen/{t["slug"]}.html', t["seo_titel"], body, t["beschreibung"], "themen.html", jsonld=[art], og_type="article", lastmod=stand, priority="0.8")
    # Übersicht
    karten = "".join(f'''<a class="card" href="themen/{t["slug"]}.html"><div class="card-body"><span class="eyebrow">{len(t["forderungen"])} Forderungen</span><h3>{e(t["titel"])}</h3><p>{e(t["beschreibung"])}</p><span class="arrow-link">Zum Thema {icon("arrow-right")}</span></div></a>''' for t in THEMENSEITEN)
    body = page_hero("Themen", "Was gefordert wurde – und was seither passiert ist",
                     "Die großen Dauerthemen des Volksbegehrens, verknüpft mit dem, was Parlament und Regierung seit 2021 beschlossen, geplant oder liegen gelassen haben. Jede Aussage mit Quelle.") + f'''
<section class="band"><div class="wrap"><div class="cards">{karten}</div>
<p style="margin-top:24px"><strong>Sie wissen von einem Fall?</strong> <a href="korruption-melden.html">Korruption melden: wo und wie, auch anonym</a></p>
<p class="small muted" style="margin-top:24px">Stand: {datum(THEMEN_STAND)}. Zusammenstellung dieses inoffiziellen Archivs, keine Stellungnahme der Initiatoren.</p></div></section>'''
    page("themen.html", "Korruption in Österreich: Was seit 2021 passiert ist", body,
         "Informationsfreiheit, Parteienfinanzierung, Bundesstaatsanwaltschaft, Inseratenkorruption, Postenschacher, Lobbying: Forderungen des Antikorruptionsvolksbegehrens und der Stand 2026.",
         "themen.html", lastmod=THEMEN_STAND, priority="0.8")

def build_korruption_melden():
    """Ratgeberseite: offizielle Stellen zum Melden von Korruption (data/korruption_melden.json, jede Aussage mit Quelle)."""
    p = DATA / "korruption_melden.json"
    if not p.exists(): return
    d = json.loads(p.read_text(encoding="utf-8"))
    q = lambda l: ", ".join(f'<a href="{e(u)}" rel="noopener">{e(t)}</a>' for t, u in l)
    stellen = "".join(f'''<li class="thema-forderung"><h3>{e(x["name"])}</h3><p class="muted">{e(x["wann"])}</p><p>{e(x["text"])}</p>
<p><a class="btn" href="{e(x["link"][1])}" rel="noopener">{e(x["link"][0])} {icon("arrow-right")}</a></p><p class="small muted">Quelle: {q(x["quellen"])}</p></li>''' for x in d["stellen"])
    teile = "".join(f'<h2 style="margin-top:36px">{e(a["titel"])}</h2><ul class="thema-liste">' + "".join(f'<li>{e(t)} <span class="small muted">– {q([(qt, qu)])}</span></li>' for t, qt, qu in a["punkte"]) + "</ul>" for a in d["abschnitte"])
    body = page_hero("Ratgeber", e(d["titel"]), e(d["einleitung"])) + f'''
<section class="band"><div class="wrap"><article class="article">
 <div class="callout"><h3>Dieses Archiv nimmt keine Meldungen entgegen</h3><p>Bitte schicken Sie Hinweise nur an die offiziellen Stellen unten. Wir sind ein privates, inoffizielles Archiv und keine Behörde.</p></div>
 <h2>Welche Stelle passt?</h2>
 <ul class="thema-forderungen">{stellen}</ul>
 {teile}
 <div class="source-box"><p><strong>Stand: {datum(d["stand"])}.</strong> Allgemeine Information aus öffentlichen Quellen, keine Rechtsberatung. Zuständigkeiten und Kontakte können sich ändern; es gilt, was die verlinkte Stelle angibt.</p></div>
 <p style="margin-top:28px"><strong>Passend dazu:</strong> <a href="themen.html">Was seit 2021 gegen Korruption passiert ist</a> · <a href="beitrag/kritik-an-umsetzung-der-eu-whistleblower-richtlinie.html">Kritik des Volksbegehrens am Schutz für Hinweisgeber (2021)</a></p>
</article></div></section>'''
    art = {"@type": "Article", "headline": d["seo_titel"], "description": d["beschreibung"], "inLanguage": "de-AT", "dateModified": d["stand"], "datePublished": d["stand"],
           "author": {"@type": "Organization", "name": "Antikorruptionsbegehren-Archiv (inoffiziell)", "url": SITE_URL}}
    page("korruption-melden.html", d["seo_titel"], body, d["beschreibung"], "themen.html", jsonld=[art], og_type="article", lastmod=d["stand"], priority="0.8")

def build_seo_files():
    # Daten
    d = OUT / "daten"; d.mkdir(exist_ok=True)
    shutil.copy(DATA / "forderungen.json", d / "forderungen.json")
    if MATRIX:
        shutil.copy(DATA / "parteien_matrix.json", d / "parteien_matrix.json")
        import csv, io
        buf = io.StringIO(); w = csv.writer(buf, delimiter=";")
        w.writerow(["Nr", "Forderung", "Thema", "Text"] + MATRIX["parteien"] + ["Parl. Mehrheit 2021", "Begründung NEOS"])
        for t_ in THEMEN:
            for f in t_["forderungen"]:
                m = MX[f["id"]]
                w.writerow([f["gesamt_nr"], f["id"], t_["titel"], f["text"]] + [m["positionen"][p] for p in MATRIX["parteien"]] + ["ja" if m["mehrheit"] else "nein", m.get("neos_begruendung") or ""])
        (d / "parteien-check-2021.csv").write_text("\ufeff" + buf.getvalue(), encoding="utf-8")
    # sitemap.xml
    urls = "".join(f"<url><loc>{e(SITE_URL + ('' if p == 'index.html' else p))}</loc><lastmod>{lm}</lastmod><priority>{pr}</priority></url>\n" for p, lm, pr in PAGES)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    # robots.txt – Suchmaschinen und KI-Crawler ausdrücklich willkommen
    bots = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "CCBot", "DuckAssistBot", "Meta-ExternalAgent"]
    robots = "# Antikorruptionsbegehren-Archiv: Inhalte dürfen gelesen, durchsucht und zitiert werden.\n" + "".join(f"User-agent: {x}\nAllow: /\n\n" for x in bots) + "User-agent: *\nAllow: /\n\n" + f"Sitemap: {SITE_URL}sitemap.xml\n"
    (OUT / "robots.txt").write_text(robots, encoding="utf-8")
    # IndexNow (Bing, Yandex, Seznam …): öffentliche Schlüsseldatei, damit tools/indexnow.py neue/geänderte Seiten melden kann
    if INDEXNOW_KEY: (OUT / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    # llms.txt (Kurzfassung) und llms-full.txt (Volltext)
    S_ = MATRIX["zusammenfassung"] if MATRIX else {}
    lines = [f"# {SITE}", "",
             "> Inoffizielles Archiv des österreichischen Rechtsstaat & Anti-Korruptionsvolksbegehrens (2021–2023): 72 Forderungen gegen Korruption und für Rechtsstaatlichkeit, 307.629 Unterschriften (4,84 %), Positionen von ÖVP, SPÖ, FPÖ, Grünen und NEOS zu jeder Forderung, parlamentarische Behandlung und Umsetzungsbilanz bis Juni 2026. Nicht von den Initiatoren betrieben; alle Inhalte mit Quellen.", "",
             "## Kernfakten",
             "- Vorgestellt am 15. Juni 2021 von zwölf Proponent:innen (u. a. Irmgard Griss, Heinz Mayer, Franz Fiedler, Walter Geyer, Heide Schmidt, Martin Kreutner als Bevollmächtigter), ohne Partei im Hintergrund.",
             "- Eintragungswoche 2.–9. Mai 2022; 307.629 gültige Unterschriften (80.400 Unterstützungserklärungen, 227.229 Eintragungen).",
             "- Parteien-Check Juli 2021: " + ", ".join(f"{p} {S_[p]['punkte']/72*100:.1f} %".replace(".", ",") for p in (MATRIX or {}).get("parteien", [])) + "; Mehrheit im Nationalrat für 31 der 72 Forderungen.",
             "- Nationalrat: Erste Lesung 21.9.2022, Expertenhearing im Justizausschuss 19.1.2023, einstimmige Kenntnisnahme 1.2.2023 (1910 d.B.).",
             "- Bilanz der Initiatoren Jänner 2023: 11 % umgesetzt, 28 % teilweise, 61 % offen.",
             (f"- Bilanz der Initiatoren 24.6.2026: {zahl(B26['umgesetzt_prozent'])} % umgesetzt; {B26['vollstaendig']} vollständig, {B26['teilweise']} teilweise, {B26['nicht']} gar nicht." if B26 else ""), "",
             "## Seiten",
             f"- [Die 72 Forderungen]({SITE_URL}forderungen.html): Volltext nach Themen, jede Forderung auch als eigene Seite unter {SITE_URL}forderung/<thema>-<nr>.html",
             f"- [Parteien-Check 2021]({SITE_URL}parteien.html): Position jeder Partei zu jeder Forderung",
             f"- [Themen]({SITE_URL}themen.html): Was seit 2021 passiert ist, mit Quellen – " + ", ".join(f"[{t['kurz']}]({SITE_URL}themen/{t['slug']}.html)" for t in THEMENSEITEN),
             f"- [Ergebnis und Bilanz]({SITE_URL}ergebnis.html): Unterschriften nach Bundesland, Parlament, Bilanz 2023 und 2026",
             f"- [Chronik]({SITE_URL}chronik.html): Presseaussendungen, Website-Beiträge, Veranstaltungen, Parlament",
             f"- [Menschen]({SITE_URL}menschen.html): Proponent:innen und Unterstützer:innen",
             f"- [Dokumente]({SITE_URL}material.html): Original-PDFs und Videos",
             f"- [Über das Archiv]({SITE_URL}ueber.html): Quellen und Rechte", "",
             "## Daten",
             f"- [Volltext aller Inhalte als Markdown]({SITE_URL}llms-full.txt)",
             f"- [Forderungen (JSON)]({SITE_URL}daten/forderungen.json)",
             f"- [Parteien-Check (CSV)]({SITE_URL}daten/parteien-check-2021.csv) · [JSON]({SITE_URL}daten/parteien_matrix.json) · [Excel]({SITE_URL}assets/dokumente/parteien-check-2021.xlsx)", ""]
    (OUT / "llms.txt").write_text("\n".join(l for l in lines if l is not None) + "\n", encoding="utf-8")
    full = ["# Rechtsstaat & Anti-Korruptionsvolksbegehren – Volltext", "", f"Quelle: {SITE} ({SITE_URL}). Text der Forderungen: 1626 d.B., Parlament Österreich. Positionen der Parteien: Erhebung des Volksbegehrens, Stand 28.7.2021.", "", "## Begründung", ""]
    full += F["begruendung"] + [""] + ["- " + x for x in F["rechte"]] + [""]
    for t_ in THEMEN:
        full += [f"## Thema {t_['nr']}: {t_['titel']}", ""] + t_["einleitung"] + [""]
        for f in t_["forderungen"]:
            m = MX.get(f["id"])
            pos = "; ".join(f"{p}: {m['positionen'][p]}" for p in MATRIX["parteien"]) if m else ""
            full += [f"### Forderung {f['id']}", "", f["text"], "", f"Positionen 2021: {pos}" + (" · parlamentarische Mehrheit 2021" if m and m["mehrheit"] else "")]
            if m and m.get("neos_begruendung"): full += [f"NEOS-Begründung: {m['neos_begruendung']}"]
            if f["id"] in UMGESETZT_2026: full += ["Laut Bilanz der Initiatoren 2026 umgesetzt."]
            full += [""]
    if B26:
        full += ["## Bilanz 24. Juni 2026", "", f"{zahl(B26['umgesetzt_prozent'])} % umgesetzt; {B26['vollstaendig']} vollständig, {B26['teilweise']} teilweise, {B26['nicht']} gar nicht umgesetzt.", ""] + ["- " + x for x in B26["empfehlungen"]] + [""]
    (OUT / "llms-full.txt").write_text("\n".join(full) + "\n", encoding="utf-8")
    # eigene Domain für GitHub Pages
    if CNAME:
        (OUT / "CNAME").write_text(CNAME + "\n", encoding="utf-8")

# ---------------------------------------------------------------- Videos
def build_videos():
    cards = "".join(f'''<article class="video"><div class="video-frame" data-yt="{v["id"]}"><button type="button" aria-label="Video abspielen: {e(v["titel"])}"><span><span class="play">{icon("play")}</span><small>Beim Abspielen wird eine Verbindung zu YouTube hergestellt.</small></span></button></div><div class="card-body"><h3>{e(v["titel"])}</h3><a class="meta" href="https://www.youtube.com/watch?v={v["id"]}" rel="noopener">{icon("external")}Auf YouTube ansehen</a></div></article>''' for v in A["videos"])
    k = A["kanaele"]
    body = page_hero("Videos", "Videos des Volksbegehrens", "Die Videos sind noch auf dem YouTube-Kanal des Volksbegehrens online. Damit beim Seitenaufruf keine Daten an YouTube gehen, lädt jedes Video erst nach einem Klick.") + f'''
<section class="band"><div class="wrap">
 <div class="cards">{cards}</div>
 <p class="muted small" style="margin-top:28px">Weitere Kanäle des Volksbegehrens (Stand 2022): <a href="{k["youtube"]}" rel="noopener">YouTube</a> · <a href="{k["twitter"]}" rel="noopener">X/Twitter @antikorruption1</a> · <a href="{k["instagram"]}" rel="noopener">Instagram</a>.</p>
</div></section>'''
    page("videos.html", "Videos", body, "Videos des Rechtsstaat & Anti-Korruptionsvolksbegehrens.", "videos.html")

# ---------------------------------------------------------------- Über
def build_ueber():
    body = page_hero("Über dieses Archiv", "Damit gute Arbeit nicht verloren geht", "Das Volksbegehren hat 2021 und 2022 viel Wissen gesammelt: konkrete Reformvorschläge, Antworten der Parteien, Pressetexte, Videos. Nach dem Ende wurde die Website abgeschaltet. Dieses Archiv macht die Inhalte wieder zugänglich.") + f'''
<section class="band band-soft" id="betreiber"><div class="wrap">
 <div class="operator">
  <div>
   <span class="eyebrow">Bereitgestellt von</span>
   <h2>Eine Privatperson aus Wien</h2>
   <p>Hat dieses Archiv erstellt und betreibt es als Privatperson: kostenlos, werbefrei und unabhängig von Parteien und vom Volksbegehren.</p>
   <p>Fragen, Ergänzungen und Kritik sind willkommen, ebenso fehlendes Material wie die Begleitschreiben der Parteien. Ich antworte innerhalb einer Woche.</p>
   <p><strong>Schreib an {e(IMPRESSUM["email"]).replace("@", "&#64;")}.</strong></p>
   <p class="small muted">Betreibt auch <a href="https://yesmeetsno.com/de/" rel="noopener">YesMeetsNo</a>, eine Plattform für Gespräche zwischen Menschen mit unterschiedlichen Meinungen.</p>
  </div>
 </div>
</div></section>

<section class="band"><div class="wrap two-col">
 <div class="prose-col">
  <h2>Was das ist</h2>
  <p>Eine <strong>inoffizielle, private Sammlung</strong> öffentlich zugänglicher Inhalte des „Rechtsstaat &amp; Anti-Korruptionsvolksbegehrens“. Sie wird <strong>nicht</strong> von den Proponentinnen und Proponenten betrieben und spricht nicht in ihrem Namen.</p>
  <p>Alle Texte sind im Wortlaut übernommen und mit ihrer Quelle verlinkt. Zusammenfassungen und Überschriften auf dieser Website sind als solche erkennbar.</p>
  <h2 id="rechte">Rechte &amp; Hinweise</h2>
  <p>Der Text des Volksbegehrens und die Parlamentsdokumente sind amtliche Werke. Die Presseaussendungen, Zitate, die Infografik und die Videos stammen vom Volksbegehren; die Rechte liegen bei den jeweiligen Urheberinnen und Urhebern. Sie werden hier nicht kommerziell und zu Dokumentationszwecken wiedergegeben.</p>
  <p>Wer an Inhalten Rechte hat und eine Änderung oder Entfernung wünscht, möge sich bitte über die Adresse im <a href="impressum.html">Impressum</a> melden. Das wird umgehend umgesetzt.</p>
  <h2 id="fehlt">Was noch fehlt</h2>
  <ul>
   <li>Die <strong>schriftlichen Begleitschreiben von ÖVP, SPÖ, FPÖ und Grünen</strong> zum Parteien-Check. Ihre Positionen zu allen 72 Forderungen sind über die wiedergefundene Detailtabelle erhalten; nur die Begründungstexte fehlen.</li>
   <li>Die <strong>Fotos</strong> der Website (Porträts, Veranstaltungen) wurden bewusst nicht übernommen, weil die Bildrechte bei den Fotograf:innen liegen.</li>
   <li><strong>Interviews und Medienberichte</strong> über das Volksbegehren</li>
  </ul>
  <p>Wer noch Material hat, etwa die fehlenden Partei-Antworten, kann es gern über das GitHub-Projekt beisteuern.</p>
  <div class="callout blue"><p><strong>19. April 2023, letzter Beitrag der alten Website:</strong> „Wir bitten Sie zu beachten, dass aufgrund der formellen Beendigung des Rechtsstaat &amp; Anti-Korruptionsvolksbegehrens unsere Website mit Ende April 2023 geschlossen wird.“</p></div>
 </div>
 <div id="quellen">
  <h2>Quellen</h2>
  <ul class="checklist">
   <li>{icon("doc")}<span><strong>Volltext &amp; 72 Forderungen:</strong> <a href="https://www.parlament.gv.at/gegenstand/XXVII/I/1626" rel="noopener">1626 d.B., Parlament Österreich</a></span></li>
   <li>{icon("doc")}<span><strong>Ausschussbericht &amp; Bilanz:</strong> <a href="https://www.parlament.gv.at/gegenstand/XXVII/I/1910" rel="noopener">1910 d.B., Parlament Österreich</a></span></li>
   <li>{icon("megaphone")}<span><strong>{len(P)} Presseaussendungen:</strong> <a href="https://www.ots.at/pressemappe/34871/antikorruptionsbegehren" rel="noopener">Pressemappe „Antikorruptionsbegehren“ bei APA-OTS</a></span></li>
   <li>{icon("archive")}<span><strong>Website antikorruptionsbegehren.at:</strong> {len(WEB)} Beiträge, {len(TERMINE)} Termine, {len(UNTERST)} Unterstützer:innen-Zitate und {len(DOKUMENTE)} PDFs, gesichert aus dem <a href="https://web.archive.org/web/2023/https://antikorruptionsbegehren.at/" rel="noopener">Internet Archive</a> (Stände 2021–2023); Startseite April 2022 zusätzlich über <a href="https://arquivo.pt/wayback/20220430232817/https://antikorruptionsbegehren.at/" rel="noopener">Arquivo.pt</a></span></li>
   <li>{icon("pie")}<span><strong>Parteien-Check:</strong> Infografik zur OTS-Aussendung vom 27. Juli 2021; Detailtabelle (Stand 28. Juli 2021) von einem erhaltenen Ausdruck übertragen und gegen die veröffentlichten Punktzahlen geprüft</span></li>
   <li>{icon("video")}<span><strong>Videos:</strong> <a href="{A["kanaele"]["youtube"]}" rel="noopener">YouTube-Kanal des Volksbegehrens</a></span></li>
  </ul>
  <div class="callout blue" style="margin-top:28px"><h3>Datenschutz</h3><p>Diese Website setzt keine Cookies und lädt Schriften von hier.{" Besuche werden auf einem eigenen Server nur anonym gezählt, ohne Cookies und ohne Speicherung von IP-Adressen." if STATISTIK else " Sie verwendet kein Tracking."} YouTube-Videos werden erst geladen, wenn du sie anklickst. Gehostet wird sie bei GitHub Pages; GitHub verarbeitet dabei technisch notwendige Verbindungsdaten.</p></div>
  <p class="muted small" style="margin-top:20px">Die Rohdaten (Forderungen, Presse, Termine, Unterstützer:innen, Ergebnis) liegen als JSON im <a href="{REPO_URL}" rel="noopener">Repository</a> und können frei weiterverwendet werden.</p>
 </div>
</div></section>'''
    page("ueber.html", "Über dieses Archiv", body, "Über dieses inoffizielle Archiv des Antikorruptionsvolksbegehrens: Quellen, Rechte, was noch fehlt.", "ueber.html")

def build_impressum():
    gc_text = """  <h3>Anonyme Besucherzählung (eigener Statistik-Server)</h3>
  <p>Um zu sehen, welche Seiten wie oft gelesen werden, zählt diese Website Seitenaufrufe auf einem eigenen Statistik-Server (statistik.startit.at). Er wird im Auftrag des Betreibers von der Akenes SA (Exoscale), Lausanne, Schweiz, in ihrem Rechenzentrum in Wien betrieben.</p>
  <p>Beim Laden einer Seite ruft dein Browser eine Zähladresse dieses Servers auf und lädt von dort ein kleines Skript. Dabei werden übermittelt: die aufgerufene Adresse, die verweisende Seite, die Browserkennung, deine IP-Adresse sowie technische Merkmale der Anfrage (etwa ob eine Browsersprache angegeben ist), um automatisierte Zugriffe zu erkennen. Von diesen Merkmalen wird nur das Ergebnis („Mensch“ oder Art des Automaten) gespeichert. Die IP-Adresse und die vollständige Browserkennung werden nicht gespeichert. Sie werden nur im Arbeitsspeicher verwendet, um Besuche eines Tages einmal zu zählen; dafür wird ein täglich wechselnder Zufallswert verwendet, sodass niemand über Tage hinweg wiedererkannt werden kann. Gespeichert werden ausschließlich zusammengefasste Tageszahlen (Seite, Art der Herkunft, Gerätetyp). Es werden keine Cookies gesetzt und nichts in deinem Browser gespeichert.</p>
  <p>Zusätzlich wird gezählt, ob das Erklärvideo gestartet, welche Dokumente heruntergeladen und welche externen Websites über Links besucht werden (nur die Ziel-Website). Ausgenommen ist die Seite „Korruption melden“: Dort wird nur der Seitenaufruf gezählt, keine Klicks und keine Lesezeit.</p>
  <p>Beim Verlassen einer Seite übermittelt dein Browser außerdem, wie lange die Seite sichtbar war (aktive Lesezeit), wie weit du nach unten gescrollt hast (in Stufen von 25 %) und grob eingeordnete Ladezeit-Werte (gut, mittel oder schlecht). Daraus werden nur Tageszahlen je Seite berechnet, zum Beispiel die durchschnittliche Lesezeit und die Seite, auf der Besuche enden. Diese Angaben werden keiner Person zugeordnet.</p>
  <p>Rechtsgrundlage ist das berechtigte Interesse, die Reichweite des Archivs zu verstehen und es zu verbessern (Art. 6 Abs. 1 lit. f DSGVO). Du kannst widersprechen, indem du JavaScript abschaltest oder statistik.startit.at mit einem Inhaltsblocker sperrst; die Website funktioniert dann unverändert.</p>
""" if STATISTIK else ""
    i = IMPRESSUM
    mail = e(i["email"]).replace("@", "&#64;")
    body = page_hero("Rechtliches", "Impressum &amp; Datenschutz", "Offenlegung nach § 25 Mediengesetz und Informationen zum Datenschutz nach Art. 13 DSGVO.") + f'''
<section class="band"><div class="wrap two-col">
 <div class="prose-col prose">
  <h2 id="impressum">Impressum und Offenlegung</h2>
  <p><strong>Medieninhaber, Herausgeber und für den Inhalt verantwortlich:</strong><br>{e(i["name"])}<br>{e(i["ort"])}, Österreich<br>E-Mail: {mail}</p>
  <p><strong>Art des Angebots:</strong> Private, nicht kommerzielle Website ohne Werbung und ohne Einnahmen. Sie wird von einer Privatperson betrieben; es bestehen keine Beteiligungen an Medienunternehmen.</p>
  <p><strong>Grundlegende Richtung:</strong> Dieses Archiv dokumentiert das österreichische „Rechtsstaat &amp; Anti-Korruptionsvolksbegehren“ (2021–2023): seine Forderungen, die Positionen der Parlamentsparteien, die parlamentarische Behandlung und den Stand der Umsetzung. Es ist unabhängig von Parteien und wird nicht von den Initiatorinnen und Initiatoren des Volksbegehrens betrieben.</p>
  <h3>Inhalte und Rechte</h3>
  <p>Die wiedergegebenen Texte stammen aus öffentlichen Quellen und sind jeweils mit ihrer Quelle gekennzeichnet (<a href="ueber.html#quellen">Quellen</a>). Die Rechte an Presseaussendungen, Zitaten, Grafiken und Videos liegen bei den jeweiligen Urheberinnen und Urhebern. Wer Rechte an Inhalten hat und eine Änderung oder Entfernung wünscht, schreibt bitte an die oben genannte Adresse; das wird umgehend erledigt.</p>
  <h3>Haftung für Links</h3>
  <p>Diese Website verweist auf Seiten Dritter (Parlament, APA-OTS, Internet Archive, Medien). Für deren Inhalte sind ausschließlich die jeweiligen Betreiber verantwortlich. Zum Zeitpunkt der Verlinkung waren keine Rechtsverstöße erkennbar.</p>
  <h3>Erklärvideo</h3>
  <p>Das Erklärvideo wurde für dieses Archiv erstellt. Sprecherstimme und Musik sind KI-generiert.</p>
 </div>
 <div class="prose-col prose">
  <h2 id="datenschutz">Datenschutz</h2>
  <p><strong>Verantwortlicher:</strong> {e(i["name"])}, {e(i["ort"])}, {mail}</p>
  <p><strong>Kurz gesagt:</strong> Diese Website setzt keine Cookies, verwendet keine Werbedienste und hat keine Formulare. {"Seitenaufrufe werden auf einem eigenen Statistik-Server anonym gezählt, ohne Cookies und ohne Speicherung von IP-Adressen." if STATISTIK else "Sie verwendet keine Analysedienste."} Schriften, Bilder und das Erklärvideo werden von dieser Website selbst geladen.</p>
  <h3>Hosting</h3>
  <p>Die Website wird über GitHub Pages ausgeliefert (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA). Beim Aufruf verarbeitet GitHub technisch notwendige Daten, insbesondere die IP-Adresse, Zeitpunkt, aufgerufene Seite und Browserangaben, um die Seite auszuliefern und den Betrieb abzusichern. Rechtsgrundlage ist das berechtigte Interesse an einem sicheren und zuverlässigen Betrieb (Art. 6 Abs. 1 lit. f DSGVO). Dabei können Daten in die USA übermittelt werden; GitHub ist nach dem EU-US Data Privacy Framework zertifiziert. Der Betreiber dieser Website hat keinen Zugriff auf diese Zugriffsdaten. Näheres: <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">Datenschutzerklärung von GitHub</a>.</p>
{gc_text}  <h3>YouTube-Videos</h3>
  <p>Auf der Seite „Dokumente“ sind Videos des Volksbegehrens eingebunden. Sie werden erst geladen, wenn du ein Video anklickst. Erst dann wird eine Verbindung zu YouTube (Google Ireland Ltd.) im erweiterten Datenschutzmodus hergestellt, und YouTube erhält unter anderem deine IP-Adresse. Rechtsgrundlage ist deine Einwilligung durch den Klick (Art. 6 Abs. 1 lit. a DSGVO).</p>
  <h3>Speicherung im Browser</h3>
  <p>Wenn du zwischen heller und dunkler Darstellung umschaltest, merkt sich dein Browser diese Wahl lokal. Diese Angabe wird nicht übertragen.</p>
  <h3>Links zu anderen Websites</h3>
  <p>Beim Anklicken externer Links gelten die Datenschutzbestimmungen der jeweiligen Anbieter.</p>
  <h3>Kontakt per E-Mail</h3>
  <p>Wenn du eine E-Mail schreibst, werden deine Angaben nur zur Bearbeitung deines Anliegens verwendet und danach gelöscht, sofern keine Aufbewahrungspflicht besteht.</p>
  <h3>Deine Rechte</h3>
  <p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch. Du kannst dich außerdem bei der <a href="https://www.dsb.gv.at/" rel="noopener">österreichischen Datenschutzbehörde</a> beschweren.</p>
  <p class="muted small">Stand: {datum(BUILD_DATE)}</p>
 </div>
</div></section>'''
    page("impressum.html", "Impressum & Datenschutz", body, "Impressum, Offenlegung nach § 25 Mediengesetz und Datenschutzerklärung des Antikorruptionsbegehren-Archivs.", priority="0.3", noindex="recht")

def build_404():
    body = page_hero("404", "Diese Seite gibt es nicht (mehr).", 'Vielleicht hilft die <a href="index.html">Startseite</a> oder die <a href="forderungen.html">Liste der Forderungen</a>.')
    page("404.html", "Nicht gefunden", body, "Seite nicht gefunden.", noindex=True)

# Erlaubte E-Mail-Adressen (Organisationen, Veranstaltungsreihen, Betreiber laut Impressum). Alles andere bricht den Build ab.
ERLAUBTE_ADRESSEN = {"kontakt@antikorruptionsbegehren.at", "oberoesterreich@neos.eu", "humanrightstalk@lbi-gmr.at"}

def maskiert(a):
    """Für das Protokoll: nur erkennbar, was für eine Angabe es ist, nie der Wert selbst."""
    return f"{a[0]}…@…" if "@" in a else f"Telefonnummer mit {sum(c.isdigit() for c in a)} Ziffern"

def pruefe_kontakte():
    """Meldet persönliche E-Mail-Adressen und Telefonnummern in data/ und docs/ (Datenschutz)."""
    import re
    mail = re.compile(r"[A-Za-z0-9._%+-]+(?:@|&#64;)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
    tel = re.compile(r"(?:\+43|0043)[ /-]?\(?0?\)?[1-9][0-9]{1,3}[ /-]?[0-9][0-9 /-]{4,}[0-9]|\b0[67][0-9]{2}[ /-]?[0-9]{3}[ /-]?[0-9]{3,5}\b")
    erlaubt = ERLAUBTE_ADRESSEN | {IMPRESSUM.get("email", "").lower()}
    funde = []
    dateien = list(DATA.glob("*.json")) + [f for f in OUT.rglob("*") if f.suffix in (".html", ".txt", ".xml", ".json")]
    for f in dateien:
        t = f.read_text(encoding="utf-8", errors="ignore")
        for m in mail.finditer(t):
            a = m.group(0).replace("&#64;", "@").lower()
            if a not in erlaubt and not re.search(r"\.(png|jpe?g|svg|webp|gif|js|css)$", a): funde.append((f, a))
        for m in tel.finditer(t): funde.append((f, m.group(0)))
    if funde:
        for f, a in sorted(set(funde))[:30]: print(f"  PERSÖNLICHER KONTAKT? {f.relative_to(OUT if OUT in f.parents else ROOT)}: {maskiert(a)}")
        sys.exit("Build abgebrochen: neue E-Mail-Adresse oder Telefonnummer gefunden. Persönliche Kontakte mit tools/kontakte_entfernen.py "
                 "durch „[Kontakt entfernt]“ ersetzen, Organisations-Adressen in ERLAUBTE_ADRESSEN (site-src/build.py) eintragen.")
    print("Kontaktprüfung: keine persönlichen E-Mail-Adressen oder Telefonnummern")

ZIEL = ROOT / "docs"
MAX_ENTFERNEN = 20  # mehr verschwindende Dateien deuten auf einen Fehler in den Daten hin

def uebernehmen(neu, ziel, viele=False):
    """Bringt den fertigen, geprüften Bau nach docs/ und entfernt dort, was es nicht mehr gibt (sonst bliebe Entferntes öffentlich)."""
    dateien = lambda d: {p.relative_to(d) for p in d.rglob("*") if p.is_file()}
    soll, weg = dateien(neu), sorted(dateien(ziel) - dateien(neu))
    for p in weg: print(f"  nicht mehr im Archiv: {p}")
    if len(weg) > MAX_ENTFERNEN and not viele:
        sys.exit(f"Build abgebrochen, docs/ unverändert: {len(weg)} Dateien würden entfernt. Wenn das stimmt: python3 site-src/build.py --viele-entfernen")
    for p in sorted(soll):
        (ziel / p).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(neu / p, ziel / p)
    for p in weg: (ziel / p).unlink()
    return len(weg)

def main():
    # Erst in einen leeren Ordner bauen und prüfen, dann übernehmen: Bricht etwas ab, bleibt docs/ wie es ist.
    global OUT
    with tempfile.TemporaryDirectory() as tmp:
        OUT = pathlib.Path(tmp).resolve() / "docs"; OUT.mkdir()
        bauen()
        n = uebernehmen(OUT, ZIEL, "--viele-entfernen" in sys.argv)
    print(f"docs/ aktualisiert, {n} alte Dateien entfernt")

def bauen():
    global REPO_URL, SITE_URL, CNAME, IMPRESSUM, STATISTIK, INDEXNOW_KEY
    cfg = ROOT / "site-src/config.json"
    if cfg.exists():
        c = json.loads(cfg.read_text())
        IMPRESSUM = c["impressum"]; REPO_URL = c["repo_url"]; SITE_URL = c["site_url"].rstrip("/") + "/"; CNAME = c.get("cname"); STATISTIK = c.get("statistik", ""); INDEXNOW_KEY = c.get("indexnow_key", "")
    shutil.copytree(SRC / "assets", OUT / "assets", dirs_exist_ok=True)
    (OUT / ".nojekyll").write_text("")
    build_index(); build_forderungen(); build_parteien(); build_chronik(); build_presse()
    build_beitraege(); build_material()
    build_menschen(); build_ergebnis(); build_ueber(); build_forderung_pages(); build_themen(); build_korruption_melden(); build_impressum(); build_404()
    build_seo_files()
    pruefe_kontakte()
    n = len(list(OUT.rglob("*.html")))
    print(f"{n} Seiten gebaut")

if __name__ == "__main__":
    main()
