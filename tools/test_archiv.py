"""Prüft Build und Parser. Aufruf: python3 tools/test_archiv.py  (arbeitet nur in einer Kopie, docs/ und data/ bleiben unberührt)

Alle Kontaktangaben hier sind erfunden.
"""
import contextlib, html, importlib.util, io, json, pathlib, re, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent

def lauf(ordner, *args):
    r = subprocess.run([sys.executable, *args], cwd=ordner, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

def modul(name, pfad, argv):
    alt, sys.argv = sys.argv, argv
    sys.path.insert(0, str(pfad.parent))
    try:
        spec = importlib.util.spec_from_file_location(name, pfad); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        return m
    finally: sys.argv = alt; sys.path.pop(0)

class Archiv(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.d = pathlib.Path(t.name)
        for n in ("site-src", "data", "tools", "docs", "quellen/presse"): shutil.copytree(ROOT / n, self.d / n)
        (self.d / "video").mkdir()
        for n in ("szenen.json", "transkript.txt"): shutil.copy(ROOT / "video" / n, self.d / "video" / n)

    def aendere(self, datei, f):
        p = self.d / datei; x = json.loads(p.read_text(encoding="utf-8")); f(x); p.write_text(json.dumps(x, ensure_ascii=False), encoding="utf-8")

    def test_entfernter_beitrag_verschwindet_aus_docs(self):
        slug = json.loads((self.d / "data/presse.json").read_text(encoding="utf-8"))[-1]["slug"]
        seite = self.d / f"docs/presse/{slug}.html"
        self.assertTrue(seite.exists())
        self.aendere("data/presse.json", lambda x: x.pop())
        code, aus = lauf(self.d, "site-src/build.py")
        self.assertEqual(code, 0, aus); self.assertFalse(seite.exists()); self.assertIn(f"nicht mehr im Archiv: presse/{slug}.html", aus)

    def test_viele_verschwundene_dateien_brechen_ab(self):
        for i in range(21): (self.d / f"docs/alt{i}.html").write_text("alt")
        code, aus = lauf(self.d, "site-src/build.py")
        self.assertNotEqual(code, 0); self.assertTrue((self.d / "docs/alt0.html").exists())
        code, aus = lauf(self.d, "site-src/build.py", "--viele-entfernen")
        self.assertEqual(code, 0, aus); self.assertFalse((self.d / "docs/alt0.html").exists())

    def test_kontakt_bricht_ab_ohne_ihn_zu_zeigen(self):
        vorher = (self.d / "docs/index.html").read_bytes()
        self.aendere("data/presse.json", lambda x: x[0].update(html="<p>erika.beispiel@example.org, +43 664 1234567</p>"))
        code, aus = lauf(self.d, "site-src/build.py")
        self.assertNotEqual(code, 0); self.assertIn("PERSÖNLICHER KONTAKT", aus)
        for wert in ("beispiel@", "example.org", "1234567"): self.assertNotIn(wert, aus)
        self.assertEqual((self.d / "docs/index.html").read_bytes(), vorher, "docs/ bleibt bei Abbruch unverändert")

    def test_fremde_galerieadresse_wird_nicht_verlinkt(self):
        def f(x): x[0]["fotogalerie"] = "javascript:alert(1)"; x[1]["fotogalerie"] = "https://www.apa-fotoservice.at.example.org/x"
        self.aendere("data/presse.json", f)
        code, aus = lauf(self.d, "site-src/build.py")
        self.assertEqual(code, 0, aus)
        alles = "".join(p.read_text(encoding="utf-8") for p in (self.d / "docs/presse").glob("*.html"))
        self.assertNotIn("javascript:alert", alles); self.assertNotIn("at.example.org", alles); self.assertIn('href="https://www.apa-fotoservice.at/', alles)

    def test_doppelte_adresse_bricht_ab(self):
        self.aendere("data/presse.json", lambda x: x.append(dict(x[0])))
        code, aus = lauf(self.d, "site-src/build.py")
        self.assertNotEqual(code, 0); self.assertIn("dieselbe Adresse presse/", aus)

    def test_presse_parser_ersetzt_nie_durch_weniger(self):
        ziel = self.d / "data/presse.json"; gut = ziel.read_bytes()
        code, aus = lauf(self.d, "tools/parse_presse.py")
        self.assertEqual(code, 0, aus)
        texte = lambda b: {x["id"]: x["html"].replace("<a>[Kontakt entfernt]</a>", "[Kontakt entfernt]") for x in json.loads(b)}
        self.assertEqual(texte(ziel.read_bytes()), texte(gut), "aus den Quellen entstehen dieselben Texte")
        ziel.write_bytes(gut)
        dateien = sorted((self.d / "quellen/presse/ots-json").glob("*.json"))
        dateien[0].write_text('{"neu": {"anderes": "Format"}}')
        code, aus = lauf(self.d, "tools/parse_presse.py")
        self.assertNotEqual(code, 0); self.assertEqual(ziel.read_bytes(), gut)
        for f in dateien: f.unlink()
        code, aus = lauf(self.d, "tools/parse_presse.py")
        self.assertNotEqual(code, 0); self.assertEqual(ziel.read_bytes(), gut)

    def test_zwischenueberschrift_bleibt(self):
        w = modul("parse_wayback", ROOT / "tools/parse_wayback.py", ["x", "."])
        self.assertEqual(w.ohne_doppelten_titel("<h3>Der  Titel!</h3> <p>a</p>", "Der Titel"), "<p>a</p>")
        self.assertEqual(w.ohne_doppelten_titel("<h3>Erster Abschnitt</h3><p>a</p>", "Der Titel"), "<h3>Erster Abschnitt</h3><p>a</p>")

    def test_kontakte_entfernen(self):
        k = modul("kontakte_entfernen", ROOT / "tools/kontakte_entfernen.py", ["x"])
        werte = {k.pruefwert("erika.beispiel@example.org"), k.pruefwert("+43 664 1234567")}
        self.assertEqual(json.loads(k.saeubern('"a\\nerika.beispiel@example.org\\nb"', werte)), "a\n[Kontakt entfernt]\nb", "JSON bleibt gültig")
        self.assertEqual(k.saeubern("Tel. +43-664-1234567, 0043 664 7654321, x@example.org", werte), "Tel. [Kontakt entfernt], 0043 664 7654321, x@example.org")

    def test_titel_und_beschreibungen_passen_in_die_google_vorschau(self):
        code, aus = lauf(self.d, "site-src/build.py")
        self.assertEqual(code, 0, aus)
        titel = {}
        for p in (self.d / "docs").rglob("*.html"):
            s = p.read_text(encoding="utf-8")
            if "http-equiv" in s and "refresh" in s: continue
            for muster, n in ((r"<title>(.*?)</title>", 64), (r'<meta name="description" content="(.*?)"', 158)):
                m = re.search(muster, s, re.S)
                if not m: continue
                w = html.unescape(m.group(1))
                self.assertLessEqual(len(w), n, f"{p.name}: {w}")
                if n == 64: titel.setdefault(w, []).append(p.name)
        self.assertEqual({t: f for t, f in titel.items() if len(f) > 1}, {}, "jeder Titel nur einmal")

    def test_daten_sind_sauber(self):
        code, aus = lauf(self.d, "tools/daten_pruefen.py")
        self.assertEqual(code, 0, aus)
        def f(x): x["fakten"][0] = x["fakten"][0][:2]; x["offen"][0][0] += " (Forderung 9.9)"
        self.aendere("data/themen/lobbying.json", f)
        self.aendere("data/presse.json", lambda x: x[0].update(datum="27.8.2021"))
        code, aus = lauf(self.d, "tools/daten_pruefen.py")
        self.assertEqual(code, 1); self.assertIn("Quelle fehlt", aus); self.assertIn("9.9", aus); self.assertIn("27.8.2021", aus)

    def test_meldeseite_zaehlt_keine_klicks(self):
        code, aus = lauf(self.d, "site-src/build.py")
        self.assertEqual(code, 0, aus)
        s = (self.d / "docs/korruption-melden.html").read_text(encoding="utf-8")
        self.assertIn("/z.gif?", s); self.assertNotIn("/z.js", s)
        self.assertIn("/z.js", (self.d / "docs/index.html").read_text(encoding="utf-8"))

    def test_chronik_filter_nur_auf_knoepfen(self):
        self.assertIn('$$("button[data-kind]")', (ROOT / "site-src/assets/site.js").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
