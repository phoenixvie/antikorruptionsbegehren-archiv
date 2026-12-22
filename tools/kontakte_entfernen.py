#!/usr/bin/env python3
"""Ersetzt persönliche E-Mail-Adressen und Telefonnummern natürlicher Personen durch „[Kontakt entfernt]“.

Wirkt auf data/ und quellen/ (Rohmaterial), damit die Adressen auch nach einem erneuten Parsen nicht zurückkehren.
Organisations-Adressen (z. B. kontakt@antikorruptionsbegehren.at) bleiben. Aufruf: python3 tools/kontakte_entfernen.py

Dieses Repository ist öffentlich: Hier stehen nur Prüfwerte (SHA-256) der zu entfernenden Kontakte, nie die Kontakte selbst.
Neuen Kontakt aufnehmen: python3 tools/kontakte_entfernen.py --pruefwert (fragt die Angabe ab und zeigt nur den Prüfwert).
"""
import getpass, hashlib, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
ERSATZ = "[Kontakt entfernt]"
PRUEFWERTE = {  # E-Mail klein geschrieben, Telefonnummer nur Ziffern mit 43 vorne
    "3e0515c4001fee0581755f75d82fcf026cd8770a77bbeb3c1879cf1666f8fcfa",
    "bcafd65bf357bc7db5d7d7d8a5451a27003d5edf451ad3cf28fe67862c9b62aa",
    "804a72a0f2b176f9e8e0478b5543b6748d465631e6493ee982cc1485991c849f",
    "bbfc126633bc66c35e3550efbcdfecfc9eb0743d52143077d2e9dd2c6880dfcf",
    "9d8f759a48d1e19a86af92b0d7e069cffc8463784d90e4808d44404c59aacff1",
}
ADRESSE = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"
# (\\n)? = maskierter Zeilenumbruch in JSON; sein n gehört nicht zur Adresse und muss stehen bleiben
VOR = r"((?:\\[nrt])*)"
LINK = re.compile(r'<a href=\\?"(?:mailto:|https://www\.ots\.at/email/)[^"\\]*\\?"[^>]*>\s*(' + ADRESSE + r')\s*</a>', re.I)
OTS = re.compile(r"https://www\.ots\.at/email/([A-Za-z0-9._%+-]+)/([A-Za-z0-9.-]+[A-Za-z0-9])", re.I)
MAIL = re.compile(VOR + "(" + ADRESSE + ")")
TEL = re.compile(r"(?:\+|00)43[ /-]?(?:\(0\))?[0-9](?:[ /-]?[0-9]){6,12}")

def pruefwert(s):
    s = s.strip().lower()
    if "@" not in s:
        s = re.sub(r"\D", "", s.replace("(0)", "")).removeprefix("00")
        if s.startswith("0"): s = "43" + s[1:]
    return hashlib.sha256(s.encode()).hexdigest()
def gemeint(s, werte): return pruefwert(s) in werte

def saeubern(s, werte=PRUEFWERTE):
    s = LINK.sub(lambda m: ERSATZ if gemeint(m.group(1), werte) else m.group(0), s)
    s = OTS.sub(lambda m: ERSATZ if gemeint(m.group(1) + "@" + m.group(2), werte) else m.group(0), s)
    s = MAIL.sub(lambda m: m.group(1) + ERSATZ if gemeint(m.group(2), werte) else m.group(0), s)
    s = TEL.sub(lambda m: ERSATZ if gemeint(m.group(0), werte) else m.group(0), s)
    return s.replace(f"<a>{ERSATZ}</a>", ERSATZ)

if __name__ == "__main__":
    if "--pruefwert" in sys.argv:
        print(pruefwert(getpass.getpass("E-Mail-Adresse oder Telefonnummer (unsichtbar): "))); sys.exit()
    n = 0
    for p in list((ROOT / "data").rglob("*.json")) + [p for p in (ROOT / "quellen").rglob("*") if p.suffix in (".json", ".txt", ".html")]:
        alt = p.read_text(encoding="utf-8", errors="surrogateescape"); neu = saeubern(alt)
        if neu != alt: p.write_text(neu, encoding="utf-8", errors="surrogateescape"); n += 1
    print(f"{n} Dateien bereinigt")
