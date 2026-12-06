#!/usr/bin/env python3
"""Ersetzt persönliche E-Mail-Adressen und Telefonnummern natürlicher Personen durch „[Kontakt entfernt]“.

Wirkt auf data/ und quellen/ (Rohmaterial), damit die Adressen auch nach einem erneuten Parsen nicht zurückkehren.
Organisations-Adressen (z. B. kontakt@antikorruptionsbegehren.at) bleiben. Aufruf: python3 tools/kontakte_entfernen.py
"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
ERSATZ = "[Kontakt entfernt]"
PERSON = r"(?:n?sengl|hofmann)@skills\.at|magdalena\.stern1@bmj\.gv\.at"
MUSTER = [
    # Links mit der Adresse als Text (auch JSON-maskiert: \")
    re.compile(r'<a href=\\?"(?:mailto:|https://www\.ots\.at/email/)[^"\\]*\\?"[^>]*>\s*(?:' + PERSON + r')\s*</a>', re.I),
    re.compile(r'https://www\.ots\.at/email/(?:hofmann|n?sengl)/skills\.at', re.I),
    re.compile(r'\b(?:' + PERSON + r')', re.I),
    re.compile(r'\+43[ -]?664[ -]?(?:88236197|3104409)'),
]
def saeubern(s):
    for m in MUSTER: s = m.sub(ERSATZ, s)
    return s.replace(f"<a>{ERSATZ}</a>", ERSATZ)
if __name__ == "__main__":
    n = 0
    for p in list((ROOT / "data").rglob("*.json")) + [p for p in (ROOT / "quellen").rglob("*") if p.suffix in (".json", ".txt", ".html")]:
        alt = p.read_text(encoding="utf-8", errors="surrogateescape"); neu = saeubern(alt)
        if neu != alt: p.write_text(neu, encoding="utf-8", errors="surrogateescape"); n += 1
    print(f"{n} Dateien bereinigt")
