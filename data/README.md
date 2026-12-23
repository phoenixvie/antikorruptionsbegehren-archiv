# Daten des Archivs

Jede Datei hat genau eine Aufgabe; die Website entsteht daraus mit `python3 site-src/build.py`. Prüfen: `python3 tools/daten_pruefen.py`
(läuft auch in `tools/test_archiv.py`). „Skript“ = nicht von Hand ändern, sondern das Skript neu laufen lassen.

| Datei | Inhalt | Herkunft | Stand | Geschrieben von |
|---|---|---|---|---|
| `forderungen.json` | 72 Forderungen im Wortlaut, Begründung | Parlament, 1626 d.B. (XXVII. GP) | 2021, abgeschlossen | Skript `parse_volksbegehren.py` |
| `forderungen_kurztitel.json` | 72 Überschriften des Archivs, nicht Teil des Volksbegehrens | eigene Formulierung | 23.12.2026 | Hand |
| `presse.json` | 42 Presseaussendungen | APA-OTS (`quellen/presse/`) | 2021–2023, abgeschlossen | Skript `parse_presse.py` |
| `website_beitraege.json`, `termine.json`, `unterstuetzer.json` | Beiträge, Termine, Unterstützer:innen der alten Website | Internet Archive (`quellen/wayback/`) | bis 2023, abgeschlossen | Skript `parse_wayback.py` |
| `parteien_matrix_quelle.py` | Parteien-Tabelle, vom Ausdruck übertragen | Erhebung des Volksbegehrens | 28.7.2021 | Hand |
| `parteien_matrix.json` | dieselbe Tabelle, ausgewertet | `parteien_matrix_quelle.py` | 28.7.2021 | Skript `build_parteien_matrix.py` |
| `neos_antwort.json` | Antwort der NEOS zum Parteien-Check | Antwortschreiben (PDF im Archiv) | 1.7.2021 | Hand |
| `archiv.json` | Proponent:innen, Ergebnis, Gallup, Parlament | Quellen in der Datei | 2021–2023 | Hand |
| `archiv_hinweise.json` | Hinweise des Archivs zu alten Texten | Quelle je Hinweis | Feld `stand` je Hinweis | Hand |
| `themen/*.json` | Was seit 2021 passiert ist, sechs Themen | Quelle je Aussage | Feld `stand` je Datei | Hand, siehe Skill `themenseiten-pruefen` |
| `korruption_melden.json` | Offizielle Meldestellen | Quelle je Aussage | Feld `stand` | Hand |
| `entwuerfe/` | Recherche- und Prüfberichte, nicht auf der Website | Quelle je Eintrag | im Dateinamen | Hand |

Originaltexte werden nie umgeschrieben; Berichtigungen stehen als Hinweis des Archivs daneben.
