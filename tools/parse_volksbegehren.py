"""Parst den Volltext des Volksbegehrens (Parlament, 1626 d.B.) in data/forderungen.json."""
import re, json, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
raw = (root / "quellen/parlament/vb_raw.txt").read_text(encoding="utf-8")

# Seitenköpfe/-füße entfernen
lines = []
for l in raw.splitlines():
    s = l.strip()
    if re.fullmatch(r"www\.parlament\.gv\.at|\d+ von 12|1626 der Beilagen.*", s):
        continue
    lines.append(s)
text = "\n".join(lines)

def clean(s):
    s = re.sub(r"\s*\n\s*", " ", s.strip())
    s = re.sub(r"([a-zäöüß])- (?!(?:und|oder|bzw|u|sowie|bis)\b)([a-zäöüß])", r"\1\2", s)  # Silbentrennung "Unverein- barkeits"
    s = s.replace("öffentlichrechtl", "öffentlich-rechtl")
    for a, b in FIX.items():
        s = s.replace(a, b)
    s = s.replace("WiEReGNovelle", "WiEReG-Novelle").replace("umfassend. und", "umfassend und")
    s = s.replace("Integrität- & Selbstverpflichtungserklärungen", "Integritäts- & Selbstverpflichtungserklärungen") if False else s
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip()

ABBR = re.compile(r"(bzw|insbes|z\.B|u\.a|etc|vgl|Abs|Art)\.$")
STARTS = {1: "Was moralisch", 2: "Der gewaltentrennende", 3: "Durch die Gewaltentrennung", 4: "Erst kürzlich", 5: "Freie und unabhängige"}
FIX = {"Ver-bänden": "Verbänden", "Rechenschafts-berichte": "Rechenschaftsberichte", "Schaden-ersatzpflicht": "Schadenersatzpflicht",
       "Informationsfreiheits-beauftragten": "Informationsfreiheitsbeauftragten", "Verbandsverantwortlichkeits-gesetzes": "Verbandsverantwortlichkeitsgesetzes",
       "Antikorruptionsund": "Antikorruptions- und", "Unverein- barkeits": "Unvereinbarkeits", "Parteibuch- wirtschaft": "Parteibuchwirtschaft"}
KEEP = {"öffentlich-rechtlichen", "öffentlich-rechtliches", "öffentlich-rechtlichen"}

# --- Präambel / Kurztext
m = re.search(r"Volksbegehren „Rechtsstaat & Antikorruptionsvolksbegehren“\n(Bürger/-innen.*?)Begründung:", text, re.S)
kurztext = m.group(1).strip()

# --- Begründung bis Themen
m = re.search(r"Begründung:\n(.*?)\nThema 1: ", text, re.S)
begr = m.group(1)
paras, bullets, cur = [], [], []
for l in begr.split("\n"):
    if l.startswith("•"):
        if cur: paras.append(clean(" ".join(cur))); cur = []
        bullets.append(l.lstrip("• ").strip()); continue
    if bullets and not cur and not l.startswith("Wir fordern") and l:
        if l and (l[0].islower() or not bullets[-1].endswith(".")):
            bullets[-1] += " " + l; continue
    cur.append(l)
    if l.endswith((".", ":", "!")) and len(l) < 90 and not ABBR.search(l):
        paras.append(clean(" ".join(cur))); cur = []
if cur: paras.append(clean(" ".join(cur)))
bullets = [clean(b) for b in bullets]
paras = [p for p in paras if p]

# --- Themen-Einleitungen
intros = {}
for n in range(1, 6):
    nxt = f"\nThema {n+1}: " if n < 5 else "\nDie 72 Forderungen"
    m = re.search(rf"\nThema {n}: (.*?)\n(.*?){re.escape(nxt)}", text, re.S)
    title_line = m.group(1)
    seg = m.group(0)
    body = seg[seg.index(STARTS[n]):]
    body = body.replace("\nRechtsstaat & Antikorruptionsvolksbegehren", "")
    body = body.split(nxt)[0]
    # Absätze anhand Satzende + kurzer Zeile
    ps, cur = [], []
    for l in body.split("\n"):
        if not l: continue
        cur.append(l)
        if l.endswith((".", "!", ":")) and len(l) < 95 and not ABBR.search(l):
            ps.append(clean(" ".join(cur))); cur = []
    if cur: ps.append(clean(" ".join(cur)))
    intros[n] = {"einleitung": ps}

# --- 72 Forderungen
fsec = text.split("Die 72 Forderungen / Vorschläge", 1)[1]
fsec = fsec.split("\n2.\nNamhaft gemachte Bevollmächtigte", 1)[0]
parts = re.split(r"\nThema (\d) - Detailvorschläge, Ergänzungen und Erläuterungen\n", fsec)
themes_titles = {
    1: "Anstand & Integrität in der Politik",
    2: "Stärkung der Rechtsstaatlichkeit und damit des Wirtschaftsstandortes",
    3: "Stärkung der Unabhängigkeit der Justiz (insbes. der WKStA) sowie der Ermittlungs- und Kontrollbehörden",
    4: "Moderne, umfassende Antikorruptions- & Transparenz-Gesetzgebung",
    5: "Pressefreiheit, Medienförderung & Bekämpfung der Inseratenkorruption",
}
themen = []
total = 0
for i in range(1, len(parts), 2):
    n = int(parts[i]); body = parts[i+1]
    # Folgetitel (nächstes Thema) am Ende abschneiden
    for t in ["Stärkung der Rechtsstaatlichkeit und damit des Wirtschaftsstandortes", "Stärkung der Unabhängigkeit der Justiz (insbes. der WKStA) sowie der Ermittlungs- und\nKontrollbehörden", "Moderne, umfassende Antikorruptions- & Transparenz-Gesetzgebung", "Pressefreiheit, Medienförderung und Inseratenkorruption"]:
        body = body.split("\n" + t)[0]
    items = re.split(r"(?:^|\n)(\d{1,2})\.\n", "\n" + body)
    fs = []
    for j in range(1, len(items), 2):
        fs.append({"nr": int(items[j]), "text": clean(items[j+1])})
    assert [f["nr"] for f in fs] == list(range(1, len(fs)+1)), (n, [f["nr"] for f in fs])
    total += len(fs)
    themen.append({"nr": n, "titel": themes_titles[n], **intros[n], "forderungen": fs})

assert total == 72, total
# laufende Gesamtnummer
k = 0
for t in themen:
    for f in t["forderungen"]:
        k += 1; f["id"] = f"{t['nr']}.{f['nr']}"; f["gesamt_nr"] = k

out = {
    "quelle": "Volksbegehren „Rechtsstaat & Antikorruptionsvolksbegehren“, 1626 der Beilagen XXVII. GP, Parlament Österreich",
    "quelle_url": "https://www.parlament.gv.at/gegenstand/XXVII/I/1626",
    "kurztext": clean(kurztext),
    "begruendung": paras,
    "rechte": bullets,
    "themen": themen,
}
(root / "data/forderungen.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("OK", total, [len(t["forderungen"]) for t in themen])
