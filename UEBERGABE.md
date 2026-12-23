# Übergabe: antikorruptionsbegehren-archiv.at (Stand 22.12.2026)

Für eine Nachfolge-Sitzung. Zuerst `CLAUDE.md` lesen, dann diese Datei. Dieses Repository ist die Quelle der Website: keine
Zugangsdaten, keine privaten Angaben hier ablegen.

## Aufbau
- `site-src/build.py` baut aus `data/` die Website nach `docs/`. Ein Push auf `main` ist sofort live (GitHub Pages).
- `data/themen/*.json`: sechs Themenseiten, jede Aussage mit Quelle. Feld `stand` je Datei; fehlt es, gilt `THEMEN_STAND` in `build.py`.
- `data/archiv_hinweise.json`: Hinweise des Archivs zu alten Originaltexten. Der Originalwortlaut selbst wird nie geändert.
- `data/entwuerfe/`: Recherche und Prüfberichte, fließen nicht in die Website ein.
- `tools/indexnow.py [filter …]`: meldet Adressen nach dem Veröffentlichen an Bing und andere (nicht an Google).
- Zählung: eigener Statistik-Server statistik.startit.at (Repository `statistik`). Keine Feedback-Frage auf dieser Website.
- Der Build baut zuerst in einen leeren Zwischenordner, prüft und übernimmt erst dann nach `docs/`. Was es nicht mehr gibt, wird dort entfernt
  und aufgelistet; bei mehr als 20 Dateien bricht er ab (`--viele-entfernen`, wenn es stimmt). Tests: `python3 tools/test_archiv.py`.
- Der Build bricht ab, wenn er persönliche E-Mail-Adressen oder Telefonnummern findet (`pruefe_kontakte`).

## Regeln, die schon einmal Ärger gemacht haben
- Betreibername nur im Impressum, kein Porträtfoto.
- Neue Datenarten der Zählung: erst Datenschutzerklärung, dann einschalten.
- Verfahren immer mit Stand und Rechtskraft nennen, Unschuldsvermutung beachten.
- Die Domain antikorruptionsbegehren.at betreibt heute offenbar jemand anderer: nie direkt dorthin verlinken, keine Mails dorthin.

## Live seit 22.12.2026 (Ja des Eigentümers: „Alles live stellen“)
1. Links aus Originaltexten zur alten Domain führen auf die Archivkopie oder die eigenen PDF-Dateien.
2. Warnhinweis bei „Freiwillige vor!“: alte Kontaktadresse nicht mehr verwenden.
3. Themenseite Bundesstaatsanwaltschaft auf den Stand 22.12.2026 gebracht (ÖVP erklärte das Projekt am 13.12. für beendet).
4. Alle sechs Themenseiten nach einer Gegenprüfung korrigiert (116 Aussagen geprüft, 34 geändert; Bericht:
   `data/entwuerfe/gegenpruefung-themen-2026-12.json`). Mehrere Quellen je Aussage sind jetzt möglich: `[…, Titel, Adresse, Titel, Adresse]`.
5. Neue Seite `korruption-melden.html` (Daten: `data/korruption_melden.json`).

Veröffentlichen allgemein: Änderung auf `main`, `python3 site-src/build.py`, pushen, danach `tools/indexnow.py <filter>`.

## Live seit 23.12.2026 (Freigabe Punkt 16, domain-portfolio `docs/urlaub/FREIGABEN_2026-12-23.md`; in der Archiv-Sitzung bestätigt: „Beides umsetzen“)
Seitentitel und Beschreibungen passen in die Google-Vorschau (Test in `tools/test_archiv.py`), 72 Kurztitel des Archivs
(`data/forderungen_kurztitel.json`), Verweise auf „Korruption melden“ von Startseite, Themenseiten und Forderung 4.16, Startseite nur unter `/` verlinkt.
Berichtigt: Der Datenschutztext nennt jetzt die Ausnahme für „Korruption melden“ (nur Seitenaufruf; Beleg: `NUR_AUFRUFE` in `site-src/build.py`).
Monatliche Prüfung der Themenseiten ab Februar 2027 (geplante Aufgabe, Skill `themenseiten-pruefen`); Inhalte ändern nur mit Ja des Eigentümers.

## Vorarbeit für die nächsten Monate (nach Nutzen)
1. Erledigt 22.12.2026: Korrekturen und neue Seite veröffentlicht, an IndexNow gemeldet.
2. Erledigt 22.12.2026: Sitemap neu eingereicht, Themenseiten und „Korruption melden“ bei Google beantragt, Bing vorhanden, SPF und
   DMARC bei INWX gesetzt (die Domain verschickt keine E-Mails). Mitte Jänner prüfen, ob Google die Seiten aufgenommen hat.
3. Verweise von außen: Initiatoren über das Archiv informieren. Wikipedia bringt wenig: Die zwei Artikel mit Links zur alten Domain
   haben sie schon als „offline“ markiert (geprüft 22.12.).
4. Themenseiten alle zwei Monate gegen die Quellen prüfen; Bundesstaatsanwaltschaft nach jeder Plenarwoche (nächste ab Jänner 2027).
5. Suchanfragen in der Statistik ansehen und Titel nachschärfen, frühestens Ende Jänner 2027 (vorher zu wenige Daten).
6. Tote Links in alten Presseaussendungen (acht Fotogalerien der APA, eine Seite auf oesterreich.gv.at): Originaltexte bleiben,
   niedrige Priorität.
