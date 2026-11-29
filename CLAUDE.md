# Regeln für dieses Projekt

- Die Website wird mit `python3 site-src/build.py` nach `docs/` gebaut; `docs/` nie von Hand ändern.
- **Rechtliches ist Pflicht:** Jede Seite verlinkt im Fuß auf `impressum.html` (Offenlegung nach § 25 MedienG, Datenschutzerklärung nach Art. 13 DSGVO).
  Die Angaben stehen in `site-src/config.json` unter `impressum`. Nie erfinden; fehlende Angaben beim Betreiber erfragen.
- Wird ein neuer Dienst eingebunden (Analyse, Schriften, Videos, Formulare, Karten), zuerst die Datenschutzerklärung in `build_impressum()` ergänzen.
  Bevorzugt nichts von Dritten laden.
- Die Seite ist ein **inoffizielles** Archiv und muss als solches erkennbar bleiben (Kopfzeile, Über-Seite, Social-Card).
- Inhalte nur mit Quelle; keine Porträtfotos übernehmen (Bildrechte).
