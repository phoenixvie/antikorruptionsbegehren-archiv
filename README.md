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
| `data/` | Strukturierte Daten (JSON): `forderungen.json`, `presse.json`, `archiv.json`, `website_beitraege.json`, `termine.json`, `unterstuetzer.json`, `neos_antwort.json`, `parteien_matrix.json` (+ Übertragung `parteien_matrix_quelle.py`) |
| `site-src/` | Generator (`build.py`), Icons, CSS, JS, Schriften |
| `docs/` | Fertige statische Website (wird von GitHub Pages ausgeliefert) |

## Bauen

```bash
python3 tools/parse_volksbegehren.py   # nur nötig, wenn sich die Quellen ändern
python3 tools/parse_presse.py
python3 tools/parse_wayback.py quellen/wayback
python3 tools/build_parteien_matrix.py # Parteien-Matrix (JSON) und Excel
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

## Parteien-Check: Detailtabelle

Die Detailtabelle des Parteien-Checks (Stand 28. Juli 2021) wurde nie vom Internet Archive gesichert. Sie ist von einem
erhaltenen Ausdruck übertragen (Fotos in `quellen/parteien-tabelle/`, Übertragung in `data/parteien_matrix_quelle.py`).
Kontrolle: Die Werte ergeben für alle fünf Parteien exakt die 2021 veröffentlichten Punktzahlen (ÖVP 37, SPÖ 70,
FPÖ 51,5, Grüne 64,5, NEOS 68), genau die 31 als „Parl. Mehrheit“ markierten Forderungen (nachgerechnet aus der
Sitzverteilung) und decken sich mit dem NEOS-Brief (Begründungen genau zu den 6 Forderungen ohne „Ja“).

## Noch offen

- Begleitschreiben von ÖVP, SPÖ, FPÖ und Grünen zum Parteien-Check (die Positionen selbst sind über die Detailtabelle erhalten).
  Wer sie noch hat, bitte als Issue melden.
- Interviews und Medienberichte

## Erklärvideo

`video/` enthält alles, um das Erklärvideo neu zu erzeugen:

```bash
python3 video/sprecher.py          # Sprecherstimme je Szene (ElevenLabs), mehrere Takes, automatisch geprüft -> szenen.json
python3 video/mix_audio.py         # Stimme + Musik -> audio/mix.wav
python3 video/build_video.py quer  # Animation als HTML (auch: hoch)
node video/render.cjs video/video-quer.html /tmp/frames 1920 1080 25
ffmpeg -framerate 25 -i /tmp/frames/%05d.jpg -i video/audio/mix.wav -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a aac -shortest out.mp4
```

Qualitätssicherung der Stimme: Jeder Take wird zweifach geprüft – mit Whisper (stimmen die Wörter?) und mit einem
lautgetreuen wav2vec2-Modell (ist jede Zahl sauber ausgesprochen?). Zahlen stehen im Sprechertext ausgeschrieben, weil das
Sprachmodell Ziffern, vor allem Jahreszahlen, sonst verschleift. Die Einblendungen sind an die gemessenen Wortzeiten gekoppelt.
Benötigt: `faster-whisper`, `torch`, `transformers`, Playwright, ffmpeg. Fertige Dateien: `site-src/assets/video/`.
