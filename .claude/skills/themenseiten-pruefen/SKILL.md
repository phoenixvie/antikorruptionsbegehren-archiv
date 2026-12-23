---
name: themenseiten-pruefen
description: Prüft die Themenseiten des Antikorruptionsbegehren-Archivs auf Neuigkeiten und Fehler. Benutzen, wenn der Stand älter als zwei Monate ist, nach einer Plenarwoche oder wenn eine Aussage angezweifelt wird.
---

# Themenseiten prüfen

1. `python3 tools/daten_pruefen.py` zeigt Fehler und veraltete Stände.
2. Neuigkeiten suchen: je Thema die Gegenstandsseiten des Parlaments (Status, letzter Schritt), Parlamentskorrespondenz, ORF, Rechnungshof.
3. Gegenprüfen lassen: Ein unabhängiger Helfer (starkes Modell) bekommt nur die JSON-Datei und die Quellen, nicht die eigene Meinung.
   Urteil je Aussage: stimmt, ungenau, falsch, überholt, Quelle nicht lesbar. Alle Aussagen aufführen, nicht nur Fehler.
4. Wichtige Treffer selbst an der Quelle nachlesen, dann in `data/themen/<thema>.json` ändern und `stand` setzen.
   Form: `[Datum, Text, Quellentitel, Adresse, weiterer Titel, weitere Adresse …]`.
5. `python3 site-src/build.py`, `python3 tools/test_archiv.py`, auf eigenem Zweig committen. Live (`main`) nur mit Ja des Eigentümers.

Typische Fehler (Gegenprüfung 22.12.2026, 34 von 116 Aussagen):
- Quelle belegt den Inhalt nicht oder nur einen Teil. Zweite Quelle dazu.
- Zitat an den Satz angepasst. In Anführungszeichen steht nur der genaue Wortlaut.
- Einschätzung von Befragten als Urteil der Behörde ausgegeben.
- Ausschuss statt Plenum, Kundmachung statt Inkrafttreten.
- Beträge ohne Inflationsanpassung (Parteiengesetz: Liste des Rechnungshofs).
- Personen und Verfahren: Rechtskraft, Rechtsmittel, Unschuldsvermutung.
