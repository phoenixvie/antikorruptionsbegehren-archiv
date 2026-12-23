#!/usr/bin/env python3
"""Prüft die Daten des Archivs: Pflichtfelder, Doppelte, Datumsformat, Quelle je Aussage, gültige Forderungsnummern, Alter.

Aufruf: python3 tools/daten_pruefen.py [ordner]   Ende mit Code 1 bei Fehlern. Hinweise (z. B. alter Stand) sind kein Fehler. Liest nur.
"""
import datetime, json, pathlib, re, sys

HEUTE = datetime.date.today()

def pruefe(data):
    fehler, hinweise = [], []
    lade = lambda n: json.loads((data / n).read_text(encoding="utf-8"))
    def datum(wo, d, teil=False):
        if teil and re.fullmatch(r"\d{4}(-\d{2})?", str(d)): return
        try:
            if datetime.date.fromisoformat(str(d)) > HEUTE and wo.startswith(("themen", "presse")): fehler.append(f"{wo}: Datum {d} liegt in der Zukunft")
        except ValueError: fehler.append(f"{wo}: Datum {d!r} ungültig")
    def quellen(wo, paare):
        if not paare or len(paare) % 2: return fehler.append(f"{wo}: Quelle fehlt oder unvollständig")
        for t, u in zip(paare[::2], paare[1::2]):
            if not str(t).strip() or not re.match(r"https?://|\.\./|[a-z-]+\.html", str(u)): fehler.append(f"{wo}: Quelle ohne Titel oder Adresse ({t!r})")
    def eindeutig(wo, werte):
        doppelt = {w for w in werte if werte.count(w) > 1}
        if doppelt: fehler.append(f"{wo}: doppelt {sorted(doppelt)}")

    ids = [f["id"] for t in lade("forderungen.json")["themen"] for f in t["forderungen"]]
    eindeutig("forderungen.json", ids)
    if len(ids) != 72: fehler.append(f"forderungen.json: {len(ids)} statt 72 Forderungen")
    for n, pflicht in (("presse.json", ("id", "slug", "datum", "titel", "html")), ("website_beitraege.json", ("slug", "datum", "titel", "html", "url_alt")),
                       ("termine.json", ("datum", "titel")), ("unterstuetzer.json", ("name",))):
        liste = lade(n)
        for i, x in enumerate(liste):
            for k in pflicht:
                if not str(x.get(k) or "").strip(): fehler.append(f"{n} Eintrag {i}: {k} fehlt")
            if "datum" in pflicht: datum(f"{n} Eintrag {i}", x.get("datum"))
        if "slug" in pflicht: eindeutig(n, [x["slug"] for x in liste])
    eindeutig("unterstuetzer.json", [x["name"] for x in lade("unterstuetzer.json")])
    for k, h in lade("archiv_hinweise.json").items():
        if isinstance(h, dict):
            datum(f"archiv_hinweise {k}", h["stand"]); quellen(f"archiv_hinweise {k}", [y for q in h["quellen"] for y in q])
    def alter(wo, stand, tage=60):
        datum(wo, stand)
        a = (HEUTE - datetime.date.fromisoformat(stand)).days
        if a > tage: hinweise.append(f"{wo}: Stand ist {a} Tage alt, bitte neu prüfen")
    for p in sorted((data / "themen").glob("*.json")):
        t = lade(f"themen/{p.name}"); wo = f"themen/{p.name}"
        if "stand" in t: alter(wo, t["stand"])
        else: fehler.append(f"{wo}: Feld stand fehlt")
        eindeutig(wo + " forderungen", t["forderungen"])
        for d, text, *q in t["fakten"]: datum(f"{wo} {text[:40]}", d, True); quellen(f"{wo} {text[:40]}", q)
        for text, *q in t["offen"]: quellen(f"{wo} {text[:40]}", q)
        for k in ("regierungsprogramm", "initiatoren_2026"):
            if t.get(k): quellen(f"{wo} {k}", t[k][1:])
        if t.get("regelung"): quellen(f"{wo} regelung", t["regelung_quelle"])
        genannt = set(re.findall(r"Forderung (\d\.\d{1,2})", json.dumps(t, ensure_ascii=False))) | set(t["forderungen"])
        if genannt - set(ids): fehler.append(f"{wo}: unbekannte Forderung {sorted(genannt - set(ids))}")
    k = lade("korruption_melden.json"); alter("korruption_melden.json", k["stand"])
    for s in k["stellen"]: quellen(f"korruption_melden {s['name']}", [y for q in s["quellen"] for y in q])
    for a in k["abschnitte"]:
        for text, *q in a["punkte"]: quellen(f"korruption_melden {text[:40]}", q)
    return fehler, hinweise

if __name__ == "__main__":
    f, h = pruefe(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "data")
    for x in h: print("Hinweis:", x)
    for x in f: print("FEHLER:", x)
    print(f"Datenprüfung: {len(f)} Fehler, {len(h)} Hinweise"); sys.exit(bool(f))
