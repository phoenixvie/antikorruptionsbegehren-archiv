# Antikorruptionsbegehren – Archiv

Inoffizielles Archiv des **Rechtsstaat & Anti-Korruptionsvolksbegehrens** (Österreich, 2021–2023).
Nach dem Ende des Volksbegehrens wurde die Website antikorruptionsbegehren.at abgeschaltet.
Dieses Projekt macht die Inhalte wieder zugänglich: die 72 Forderungen, den Parteien-Check,
alle Presseaussendungen, das Ergebnis, die parlamentarische Behandlung und die Bilanz.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `quellen/` | Rohmaterial: Parlaments-PDFs (1626 d.B., 1910 d.B.), 42 APA-OTS-Aussendungen, archivierte Startseite, Infografik, `wayback/` (219 HTML-Seiten und alle PDFs der alten Website aus dem Internet Archive, ohne Fotos) |
| `tools/` | Parser, die aus den Quellen strukturierte Daten erzeugen |
| `data/` | Strukturierte Daten (JSON): `forderungen.json`, `presse.json`, `archiv.json`, `website_beitraege.json`, `termine.json`, `unterstuetzer.json`, `neos_antwort.json` |
| `site-src/` | Generator (`build.py`), Icons, CSS, JS, Schriften |
| `docs/` | Fertige statische Website (wird von GitHub Pages ausgeliefert) |

## Bauen

```bash
python3 tools/parse_volksbegehren.py   # nur nötig, wenn sich die Quellen ändern
python3 tools/parse_presse.py
python3 tools/parse_wayback.py quellen/wayback
python3 site-src/build.py              # schreibt docs/
```

Keine Abhängigkeiten außer Python 3.9+. Lokal ansehen: `cd docs && python3 -m http.server`.

## Veröffentlichen (GitHub Pages)

Repository → Settings → Pages → *Deploy from a branch* → Branch `main`, Ordner `/docs`.
Die Repository-Adresse für Links auf der Seite steht in `site-src/config.json` (`repo_url`).

## Quellen & Rechte

- Volltext und 72 Forderungen: Parlament Österreich, 1626 d.B. (XXVII. GP), amtliches Werk
- Ausschussbericht und Bilanz: Parlament Österreich, 1910 d.B.
- Presseaussendungen: APA-OTS, Pressemappe „Antikorruptionsbegehren“
- Startseite April 2022: arquivo.pt
- Website-Beiträge, Termine, Unterstützer:innen, PDFs: Internet Archive (Wayback Machine), Stände 2021–2023

Presseaussendungen, Zitate, Infografik und Videos stammen vom Volksbegehren; die Rechte liegen bei den
Urheberinnen und Urhebern. Wiedergabe nicht kommerziell zu Dokumentationszwecken. Wünsche nach Änderung
oder Entfernung bitte als Issue melden.

## Noch offen

- Antworten von ÖVP, SPÖ, FPÖ und Grünen zum Parteien-Check sowie die Detailtabelle: nie vom Internet Archive gesichert
  (nur die NEOS-Antwort ist erhalten). Wer sie noch hat, bitte als Issue melden.
- Interviews und Medienberichte
