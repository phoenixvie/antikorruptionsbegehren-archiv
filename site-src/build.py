#!/usr/bin/env python3
"""Erzeugt die statische Website aus data/*.json nach docs/ (für GitHub Pages).

Aufruf:  python3 site-src/build.py
Keine Abhängigkeiten außer der Python-Standardbibliothek.
"""
import json, html, re, shutil, pathlib, datetime
from icons import icon, LOGO, HERO, THEME_ART, ALL_ART

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "site-src"
OUT = ROOT / "docs"
DATA = ROOT / "data"

F = json.loads((DATA / "forderungen.json").read_text(encoding="utf-8"))
P = json.loads((DATA / "presse.json").read_text(encoding="utf-8"))
A = json.loads((DATA / "archiv.json").read_text(encoding="utf-8"))

SITE = "Antikorruptionsbegehren – Archiv"
REPO_URL = "https://github.com/"  # wird beim Veröffentlichen ersetzt (siehe README)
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

NAV = [("forderungen.html", "Forderungen"), ("parteien.html", "Parteien"), ("chronik.html", "Chronik"),
       ("menschen.html", "Menschen"), ("ergebnis.html", "Ergebnis & Bilanz"), ("videos.html", "Videos"), ("ueber.html", "Über")]

def page(path, title, body, desc, current=None):
    depth = path.count("/")
    r = "../" * depth
    nav = "".join(f'<a href="{r}{h}"{" aria-current=page" if h == current else ""}>{t}</a>' for h, t in NAV)
    full_title = f"{title} · {SITE}" if title else SITE
    doc = f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#f2f2f2">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/montserrat-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/style.css">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(_){{}}</script>
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<div class="archive-bar"><div class="wrap">{icon("archive")}<span>Inoffizielles Archiv des Rechtsstaat &amp; Anti-Korruptionsvolksbegehrens (2021–2023) · <a href="{r}ueber.html">Mehr dazu</a></span></div></div>
<header class="site-head">
 <div class="wrap">
  <a class="brand" href="{r}index.html">{LOGO}<span class="brand-text">Antikorruptions&shy;begehren<span>ARCHIV 2021–2023</span></span></a>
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
    <a class="brand" href="{r}index.html">{LOGO}<span class="brand-text">Antikorruptions&shy;begehren<span>ARCHIV 2021–2023</span></span></a>
    <p class="foot-claim">72 Forderungen. 307.629 Unterschriften.<br>Damit sie nicht verloren gehen.</p>
   </div>
   <div><h4>Inhalte</h4><ul><li><a href="{r}forderungen.html">Die 72 Forderungen</a></li><li><a href="{r}parteien.html">Parteien-Check</a></li><li><a href="{r}chronik.html">Chronik &amp; Presse</a></li><li><a href="{r}videos.html">Videos</a></li></ul></div>
   <div><h4>Hintergrund</h4><ul><li><a href="{r}menschen.html">Proponent:innen</a></li><li><a href="{r}ergebnis.html">Ergebnis &amp; Bilanz</a></li><li><a href="{r}ueber.html#quellen">Quellen</a></li></ul></div>
   <div><h4>Archiv</h4><ul><li><a href="{r}ueber.html">Über dieses Archiv</a></li><li><a href="{r}ueber.html#rechte">Rechte &amp; Hinweise</a></li><li><a href="{r}ueber.html#fehlt">Was noch fehlt</a></li></ul></div>
  </div>
  <div class="foot-bottom">
   <span>{icon("nocookie")}Keine Cookies, kein Tracking</span>
   <span>{icon("lock")}Videos laden erst nach Klick</span>
   <span>{icon("archive")}Stand der Inhalte: Februar 2023</span>
   <button class="theme-switch" type="button" data-theme-switch>Hell/Dunkel</button>
  </div>
 </div>
</footer>
<script src="{r}assets/site.js" defer></script>
</body>
</html>
'''
    out = OUT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")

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
   <div class="btns"><a class="btn btn-primary" href="#themen">Forderungen ansehen {icon("arrow-down")}</a><a class="btn" href="parteien.html">{icon("pie")}Wie stehen die Parteien?</a></div>
  </div>
  <div class="hero-art">{HERO}</div>
 </div>
</section>

<section class="band-tight">
 <div class="wrap">
  <div class="stats">
   <div class="stat"><b>{zahl(total)}</b><span>Unterschriften (Mai 2022)</span></div>
   <div class="stat"><b>72</b><span>konkrete Forderungen</span></div>
   <div class="stat"><b>12</b><span>Proponent:innen</span></div>
   <div class="stat"><b>{b["pct_offen"]} %</b><span>der Forderungen Anfang 2023 noch offen</span></div>
  </div>
 </div>
</section>

<section class="band" id="themen" style="padding-top:40px">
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
  <span class="eyebrow">Bilanz des Volksbegehrens · Jänner 2023</span>
  <h2>Was ist daraus geworden?</h2>
  <p class="lead">Laut Bilanz des Bevollmächtigten Martin Kreutner, die dem Bericht des Justizausschusses beigelegt ist:</p>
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

<section class="band band-alt">
 <div class="wrap">
  <div class="section-head"><div><h2>Aus der Chronik</h2><p>{len([p for p in PRESS if p["art"]=="presse"])} Presseaussendungen und {len([p for p in PRESS if p["art"]=="termin"])} Termine, Juni 2021 bis Februar 2023.</p></div><a class="arrow-link" href="chronik.html">Ganze Chronik {icon("arrow-right")}</a></div>
  <div class="cards">{news}</div>
 </div>
</section>
'''
    page("index.html", "", body, "Archiv des Rechtsstaat & Anti-Korruptionsvolksbegehrens: alle 72 Forderungen, Parteien-Check, Chronik, Ergebnis und Bilanz.")

# ---------------------------------------------------------------- Forderungen
def build_forderungen():
    chips = '<button class="chip" type="button" data-filter="all" aria-pressed="true">Alle <span class="n">72</span></button>' + "".join(
        f'<a class="chip" href="#thema-{t["nr"]}">{t["nr"]}. {e(KURZ[t["nr"]])} <span class="n">{len(t["forderungen"])}</span></a>' for t in THEMEN)
    blocks = ""
    for t in THEMEN:
        items = "".join(f'''<li class="demand" id="f-{t["nr"]}-{f["nr"]}"><span class="nr"><a href="#f-{t["nr"]}-{f["nr"]}" aria-label="Link zu Forderung {f["id"]}">{f["id"]}</a></span><p>{e(f["text"])}</p></li>''' for f in t["forderungen"])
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
    page("forderungen.html", "Die 72 Forderungen", body, "Alle 72 Forderungen des Rechtsstaat & Anti-Korruptionsvolksbegehrens im Volltext, nach Themen geordnet und durchsuchbar.", "forderungen.html")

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
  <figcaption>Original-Infografik des Volksbegehrens vom 27. Juli 2021, nach Themenblock. Grün: Zustimmung · Gelb: offen oder mit Vorbehalt · Rot: Ablehnung. Zum Vergrößern anklicken.</figcaption>
 </figure>
</div></section>

<section class="band band-alt"><div class="wrap">
 <h2>Die Zahlen im Überblick</h2>
 <div class="table-wrap"><table><thead><tr><th>Partei</th><th>Punkte</th><th>Übereinstimmung</th><th style="text-align:left">Anmerkung des Volksbegehrens</th></tr></thead><tbody>{rows}</tbody></table></div>
 <p class="muted small" style="margin-top:12px">Quelle: {e(pa["quelle"])}.</p>
 <div class="callout" id="detail"><h3>Die Detailtabelle zu allen 72 Forderungen fehlt noch</h3><p>Auf der alten Website gab es zu jeder Forderung die Antworten und Erläuterungen aller Parteien, außerdem eine Tabelle zum Herunterladen. Diese Seite ist derzeit nur im Internet Archive (Wayback Machine) erhalten und wird hier ergänzt, sobald sie gesichert ist. Ursprüngliche Adresse: <code style="word-break:break-all">{e(pa["detail_url_alt"])}</code></p></div>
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
    page("parteien.html", "Parteien-Check", body, "Wie die Parlamentsparteien 2021 zu den 72 Forderungen des Antikorruptionsvolksbegehrens standen – plus Gallup-Umfrage.", "parteien.html")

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
    order = {"meilenstein": 0, "parlament": 1, "presse": 2, "termin": 3}
    ev.sort(key=lambda x: (x["datum"], order[x["art"]]))
    return ev

def build_chronik():
    ev = events()
    labels = {"presse": "Presse", "termin": "Termin", "parlament": "Parlament", "meilenstein": "Meilenstein"}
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
        items += f'''<li class="tl {x["art"]}" data-kind="{x["art"]}" data-year="{y}"><time datetime="{x["datum"]}">{datum(x["datum"], True)}</time><span class="dot" aria-hidden="true"></span><div class="tl-body"><span class="tag">{labels[x["art"]]}</span><h3>{t}</h3><p>{e(x["text"])}</p></div></li>'''
    body = page_hero("Chronik", "Von der Einreichung bis zum Parlament", "Alle Presseaussendungen, Termine und parlamentarischen Schritte von Juni 2021 bis Februar 2023, in zeitlicher Reihenfolge. Die Pressetexte sind vollständig archiviert.") + f'''
<div class="toolbar"><div class="wrap"><div class="chips" role="toolbar" aria-label="Filter">{chips}</div></div></div>
<section class="band-tight"><div class="wrap"><ol class="timeline" style="margin-top:12px">{items}</ol></div></section>'''
    page("chronik.html", "Chronik", body, "Chronik des Antikorruptionsvolksbegehrens 2021–2023: alle Presseaussendungen, Termine und parlamentarischen Schritte.", "chronik.html")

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
        gal = f' · <a href="{e(p["fotogalerie"])}" rel="noopener">Fotos in der APA-Fotogalerie</a>' if p.get("fotogalerie") else ""
        art = "Termin-Ankündigung" if p["art"] == "termin" else "Presseaussendung"
        body = f'''<section class="band-tight band-alt"><div class="wrap"><a class="arrow-link" href="../chronik.html">{icon("arrow-left")} Zur Chronik</a></div></section>
<section class="band" style="padding-top:40px"><div class="wrap"><article class="article">
 <div class="article-meta"><span>{icon("calendar", "")} {datum(p["datum"])}, {p["zeit"]} Uhr</span><span>{art}</span><span>{p["woerter"]} Wörter</span></div>
 <h1>{e(p["titel"])}</h1>
 {f'<p class="lead">{e(p["lead"])}</p>' if p["lead"] else ""}
 <div class="prose">{p["html"]}</div>
 {korr}
 <div class="source-box"><p><strong>Quelle:</strong> Presseaussendung des Rechtsstaat &amp; Anti-Korruptionsvolksbegehrens über APA-OTS, {datum(p["datum"])} ({p["id"].replace("_", " ")}). <a href="{e(p["ots_url"])}" rel="noopener">Original bei OTS.at</a>{gal}. Kontaktangaben für Journalist:innen wurden weggelassen; Links im Text zeigen auf die ursprünglichen Ziele und funktionieren teils nicht mehr.</p></div>
 {pager}
</article></div></section>'''
        page(f'presse/{p["slug"]}.html', p["titel"], body, p["lead"] or p["kurz"][:160], "chronik.html")

# ---------------------------------------------------------------- Menschen
def build_menschen():
    pr = A["proponenten"]
    def ini(n):
        parts = n.split()
        return (parts[0][0] + parts[-1][0]).upper()
    cards = "".join(f'''<article class="person"><blockquote>{e(x["zitat"])}</blockquote><div class="who"><span class="avatar" aria-hidden="true">{ini(x["name"])}</span><div><b>{e(x["titel"])} {e(x["name"])}</b><span>{e(x["funktion"])}</span></div></div></article>''' for x in pr["personen"])
    org = "".join(f"<li>{e(o)}</li>" for o in A["allianz"]["organisationen"])
    body = page_hero("Menschen", "Wer hinter dem Volksbegehren stand", "Zwölf Proponentinnen und Proponenten, viele mit jahrzehntelanger Erfahrung in Justiz, Rechnungshof, Politik, Wissenschaft und Medien, ohne eine Partei oder große Organisation im Rücken.") + f'''
<section class="band"><div class="wrap">
 <div class="cards">{cards}</div>
 <p class="muted small" style="margin-top:24px">{e(pr["bevollmaechtigte"])}. Zitate von der Startseite der ursprünglichen Website (Stand April 2022).</p>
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
    page("menschen.html", "Menschen", body, "Die zwölf Proponentinnen und Proponenten des Rechtsstaat & Anti-Korruptionsvolksbegehrens und die Allianz der Unterstützer.", "menschen.html")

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
    page("ergebnis.html", "Ergebnis & Bilanz", body, "Ergebnis des Antikorruptionsvolksbegehrens nach Bundesländern, die Behandlung im Nationalrat und die Bilanz der Initiatoren.", "ergebnis.html")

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
<section class="band"><div class="wrap two-col">
 <div class="prose-col">
  <h2>Was das ist</h2>
  <p>Eine <strong>inoffizielle, private Sammlung</strong> öffentlich zugänglicher Inhalte des „Rechtsstaat &amp; Anti-Korruptionsvolksbegehrens“. Sie wird <strong>nicht</strong> von den Proponentinnen und Proponenten betrieben und spricht nicht in ihrem Namen.</p>
  <p>Alle Texte sind im Wortlaut übernommen und mit ihrer Quelle verlinkt. Zusammenfassungen und Überschriften auf dieser Website sind als solche erkennbar.</p>
  <h2 id="rechte">Rechte &amp; Hinweise</h2>
  <p>Der Text des Volksbegehrens und die Parlamentsdokumente sind amtliche Werke. Die Presseaussendungen, Zitate, die Infografik und die Videos stammen vom Volksbegehren; die Rechte liegen bei den jeweiligen Urheberinnen und Urhebern. Sie werden hier nicht kommerziell und zu Dokumentationszwecken wiedergegeben.</p>
  <p>Wer an Inhalten Rechte hat und eine Änderung oder Entfernung wünscht, möge sich bitte über das <a href="{REPO_URL}" rel="noopener">GitHub-Projekt</a> melden. Das wird umgehend umgesetzt.</p>
  <h2 id="fehlt">Was noch fehlt</h2>
  <ul>
   <li>Die <strong>Detailauswertung des Parteien-Checks</strong> mit den Stellungnahmen jeder Partei zu jeder Forderung, samt Tabelle (Excel/PDF)</li>
   <li>Das PDF der <strong>Gallup-Umfrage</strong></li>
   <li>Unterseiten der alten Website: Unterstützer:innen, Termine, Blogbeiträge, die nicht als Presseaussendung erschienen sind</li>
   <li>Interviews und Medienberichte</li>
  </ul>
  <p>Diese Inhalte sind teils im Internet Archive (Wayback Machine) erhalten und sollen nach und nach ergänzt werden. Hinweise und Material sind willkommen.</p>
 </div>
 <div id="quellen">
  <h2>Quellen</h2>
  <ul class="checklist">
   <li>{icon("doc")}<span><strong>Volltext &amp; 72 Forderungen:</strong> <a href="https://www.parlament.gv.at/gegenstand/XXVII/I/1626" rel="noopener">1626 d.B., Parlament Österreich</a></span></li>
   <li>{icon("doc")}<span><strong>Ausschussbericht &amp; Bilanz:</strong> <a href="https://www.parlament.gv.at/gegenstand/XXVII/I/1910" rel="noopener">1910 d.B., Parlament Österreich</a></span></li>
   <li>{icon("megaphone")}<span><strong>{len(P)} Presseaussendungen:</strong> <a href="https://www.ots.at/pressemappe/34871/antikorruptionsbegehren" rel="noopener">Pressemappe „Antikorruptionsbegehren“ bei APA-OTS</a></span></li>
   <li>{icon("archive")}<span><strong>Startseite der Website (April 2022):</strong> <a href="https://arquivo.pt/wayback/20220430232817/https://antikorruptionsbegehren.at/" rel="noopener">Arquivo.pt</a></span></li>
   <li>{icon("pie")}<span><strong>Parteien-Infografik:</strong> Bildmaterial zur OTS-Aussendung vom 27. Juli 2021</span></li>
   <li>{icon("video")}<span><strong>Videos:</strong> <a href="{A["kanaele"]["youtube"]}" rel="noopener">YouTube-Kanal des Volksbegehrens</a></span></li>
  </ul>
  <div class="callout blue" style="margin-top:28px"><h3>Datenschutz</h3><p>Diese Website setzt keine Cookies, verwendet kein Tracking und lädt Schriften von hier. YouTube-Videos werden erst geladen, wenn du sie anklickst. Gehostet wird sie bei GitHub Pages; GitHub verarbeitet dabei technisch notwendige Verbindungsdaten.</p></div>
  <p class="muted small" style="margin-top:20px">Die Rohdaten (Forderungen, Presse, Ergebnis) liegen als JSON im <a href="{REPO_URL}" rel="noopener">Repository</a> und können frei weiterverwendet werden.</p>
 </div>
</div></section>'''
    page("ueber.html", "Über dieses Archiv", body, "Über dieses inoffizielle Archiv des Antikorruptionsvolksbegehrens: Quellen, Rechte, was noch fehlt.", "ueber.html")

def build_404():
    body = page_hero("404", "Diese Seite gibt es nicht (mehr).", 'Vielleicht hilft die <a href="index.html">Startseite</a> oder die <a href="forderungen.html">Liste der Forderungen</a>.')
    page("404.html", "Nicht gefunden", body, "Seite nicht gefunden.")

def main():
    global REPO_URL
    cfg = ROOT / "site-src/config.json"
    if cfg.exists():
        REPO_URL = json.loads(cfg.read_text())["repo_url"]
    shutil.copytree(SRC / "assets", OUT / "assets", dirs_exist_ok=True)
    (OUT / ".nojekyll").write_text("")
    build_index(); build_forderungen(); build_parteien(); build_chronik(); build_presse()
    build_menschen(); build_ergebnis(); build_videos(); build_ueber(); build_404()
    n = len(list(OUT.rglob("*.html")))
    print(f"{n} Seiten nach {OUT} geschrieben")

if __name__ == "__main__":
    main()
