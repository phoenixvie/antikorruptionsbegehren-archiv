#!/usr/bin/env python3
"""Erzeugt die Sprecherstimme je Szene mit ElevenLabs – mehrere Takes, automatisch geprüft.

Für jede Szene werden TAKES Aufnahmen mit unterschiedlichem Seed erzeugt, mit Whisper transkribiert
und gegen den Solltext verglichen. Gewählt wird der Take, der Wort für Wort stimmt und bei dem die
Spracherkennung am sichersten ist. Zahlen stehen im Sprechertext ausgeschrieben, weil das Sprachmodell
Ziffern (v. a. Jahreszahlen) sonst englisch oder verkürzt liest.

  python3 video/sprecher.py            # alle Szenen
  python3 video/sprecher.py s3 s5      # nur einzelne Szenen neu
"""
import json, re, subprocess, sys, difflib, pathlib
from pruefe_audio import transcribe
from pruefe_laut import laut

V = pathlib.Path(__file__).resolve().parent
VOICE = "J5U94vRbS9drxnawJcoc"   # „Gruber“, österreichische Stimme aus der ElevenLabs-Bibliothek
MODEL = "eleven_multilingual_v2"
TAKES = 3        # so viele Takes werden mindestens verglichen
MAX_TAKES = 7    # so viele werden höchstens erzeugt, wenn keiner fehlerfrei ist
TEMPO = 1.06

# gesprochen (tts) · erwartet (soll, so wie die Spracherkennung es schreibt) · Untertitel (cap)
SZENEN = [
 {"id": "s1",
  "tts": "Österreich, im Jahr zweitausendeinundzwanzig. Zwölf Bürgerinnen und Bürger, darunter eine frühere Präsidentin des Obersten Gerichtshofs und ein früherer Rechnungshofpräsident, sagen: Wir wollen nicht länger zusehen.",
  "soll": "Österreich im Jahr 2021 12 Bürgerinnen und Bürger darunter eine frühere Präsidentin des Obersten Gerichtshofs und ein früherer Rechnungshofpräsident sagen wir wollen nicht länger zusehen",
  "cap": "Österreich, im Jahr 2021. Zwölf Bürgerinnen und Bürger, darunter eine frühere Präsidentin des Obersten Gerichtshofs und ein früherer Rechnungshofpräsident, sagen: Wir wollen nicht länger zusehen."},
 {"id": "s2",
  "tts": "Sie starten das Rechtsstaat- und Antikorruptionsvolksbegehren. Mit zweiundsiebzig konkreten Forderungen: für Anstand in der Politik, eine unabhängige Justiz, mehr Transparenz und freie Medien.",
  "soll": "Sie starten das Rechtsstaat und Antikorruptionsvolksbegehren mit 72 konkreten Forderungen für Anstand in der Politik eine unabhängige Justiz mehr Transparenz und freie Medien",
  "cap": "Sie starten das Rechtsstaat- und Anti-Korruptionsvolksbegehren. Mit 72 konkreten Forderungen: für Anstand in der Politik, eine unabhängige Justiz, mehr Transparenz und freie Medien."},
 {"id": "s3",
  "tts": "Im Mai zweitausendzweiundzwanzig unterschreiben dreihundertsiebentausend sechshundertneunundzwanzig Menschen.",
  "soll": "Im Mai 2022 unterschreiben 307629 Menschen",
  "cap": "Im Mai 2022 unterschreiben 307.629 Menschen."},
 {"id": "s4",
  "tts": "Und die Parteien? Übereinstimmung mit den Forderungen: SPÖ siebenundneunzig Prozent, NEOS vierundneunzig, Grüne neunzig, FPÖ zweiundsiebzig, ÖVP einundfünfzig.",
  "soll": "Und die Parteien Übereinstimmung mit den Forderungen SPÖ 97 Prozent NEOS 94 Grüne 90 FPÖ 72 ÖVP 51",
  "cap": "Und die Parteien? Übereinstimmung mit den Forderungen: SPÖ 97 %, NEOS 94, Grüne 90, FPÖ 72, ÖVP 51."},
 {"id": "s5",
  "tts": "Anfang zweitausenddreiundzwanzig nimmt der Nationalrat das Volksbegehren zur Kenntnis.",
  "soll": "Anfang 2023 nimmt der Nationalrat das Volksbegehren zur Kenntnis",
  "cap": "Anfang 2023 nimmt der Nationalrat das Volksbegehren zur Kenntnis."},
 {"id": "s6",
  "tts": "Fünf Jahre später ziehen die Initiatoren Bilanz: Nur fünf Forderungen sind vollständig umgesetzt, dreiunddreißig teilweise, vierunddreißig gar nicht.",
  "soll": "5 Jahre später ziehen die Initiatoren Bilanz nur 5 Forderungen sind vollständig umgesetzt 33 teilweise 34 gar nicht",
  "cap": "Fünf Jahre später ziehen die Initiatoren Bilanz: Nur 5 Forderungen sind vollständig umgesetzt, 33 teilweise, 34 gar nicht."},
 {"id": "s7",
  "tts": "Alle Forderungen, der Parteien-Check und die Bilanz: im Archiv, auf antikorruptionsbegehren-archiv Punkt, A, Te.",
  "seeds": [7002, 7001, 7003], "muss": ["punktate"],   # „.at“ muss als „Punkt a-te“ zu hören sein
  "soll": "Alle Forderungen der Parteiencheck und die Bilanz im Archiv auf antikorruptionsbegehrenarchiv.at",
  "cap": "Alle Forderungen, der Parteien-Check und die Bilanz: im Archiv, auf antikorruptionsbegehren-archiv.at"},
]
ZAHLWORT = {"null": "0", "eins": "1", "zwei": "2", "drei": "3", "vier": "4", "fünf": "5", "sechs": "6", "sieben": "7", "acht": "8", "neun": "9", "zehn": "10", "elf": "11", "zwölf": "12"}
def norm(s):
    s = s.lower().replace("%", " prozent ").replace("punkt at", ".at").replace("punkt a t", ".at")
    s = " ".join(ZAHLWORT.get(w, w) for w in re.findall(r"[a-zäöüß0-9]+", s))
    return s.replace(" ", "")
def norm_w(s):
    """Vergleich in Wortform: nur Buchstaben, ohne Leerzeichen; .at = punkt a t"""
    s = s.lower().replace("ß", "ss")
    return "".join(re.findall(r"[a-zäöü]+", s))
def dauer(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)

def tts(sz, i, seed, out):
    body = {"text": sz["tts"], "model_id": MODEL, "seed": seed,
            "voice_settings": {"stability": 0.55, "similarity_boost": 0.8, "style": 0.1, "use_speaker_boost": True}}
    if i > 0: body["previous_text"] = SZENEN[i-1]["tts"]
    if i + 1 < len(SZENEN): body["next_text"] = SZENEN[i+1]["tts"]
    r = subprocess.run(["curl", "-sS", "-m", "120", "-o", str(out), "-w", "%{http_code}", "-H", "xi-api-key: placeholder", "-H", "content-type: application/json",
                        "-d", json.dumps(body), f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128"], capture_output=True, text=True)
    return r.stdout.strip()

def zahlwoerter(text):
    """Alle ausgeschriebenen Zahlen im Sprechertext – sie müssen lautgetreu wiedererkannt werden."""
    return [w for w in re.findall(r"[a-zäöüß]+", text.lower()) if re.search(r"(zig|ßig|tausend|hundert)$|^(zwölf|fünf)$", w)]

def bewerte(sz, pfad):
    """Zwei unabhängige Prüfungen:
       1. Whisper (normale Schreibweise) gegen 'soll'  -> stimmen die Wörter?
       2. wav2vec2 (lautgetreu) gegen den Sprechertext -> ist jede Zahl sauber ausgesprochen?"""
    w1 = transcribe(pfad)
    r1 = difflib.SequenceMatcher(None, norm(sz["soll"]), norm(" ".join(w["w"] for w in w1))).ratio()
    gehoert = laut(pfad)
    g = norm_w(gehoert)
    r2 = difflib.SequenceMatcher(None, norm_w(sz["tts"]), g).ratio()
    fehlend = [z for z in zahlwoerter(sz["tts"]) + sz.get("muss", []) if norm_w(z) not in g]
    pmin = min([w["p"] for w in w1], default=0)
    return r1, r2, pmin, gehoert, fehlend

def main():
    nur = set(sys.argv[1:])
    takes_dir = V / "audio/takes"; takes_dir.mkdir(parents=True, exist_ok=True)
    wahl_p = V / "audio/wahl.json"
    wahl = json.loads(wahl_p.read_text()) if wahl_p.exists() else {}
    for i, sz in enumerate(SZENEN):
        if nur and sz["id"] not in nur: continue
        best, k = None, 0
        while k < MAX_TAKES:
            seed = sz["seeds"][k] if k < len(sz.get("seeds", [])) else 1000 * (i + 1) + 17 * k
            f = takes_dir / f'{sz["id"]}_t{k}.mp3'
            if not f.exists() or f.stat().st_size < 2000:
                code = tts(sz, i, seed, f)
                if code != "200": print(sz["id"], "Take", k, "HTTP", code, f.read_text()[:200]); k += 1; continue
            r1, r2, pmin, gehoert, fehlend = bewerte(sz, str(f))
            ok = r1 >= 0.985 and r2 >= 0.93 and not fehlend
            print(f'{sz["id"]} Take {k}: Wörter {r1:.3f}, lautgetreu {r2:.3f}, unsicherstes Wort {pmin:.2f}, {dauer(f):.1f} s', "" if ok else "  <-- NICHT OK", ("| undeutlich: " + ", ".join(fehlend)) if fehlend else "")
            print("     gehört:", gehoert)
            score = (ok, round(r2, 3), pmin)
            if best is None or score > best[0]: best = (score, f, seed, gehoert)
            k += 1
            # mindestens TAKES Versuche; weitere nur, solange keiner fehlerfrei ist
            if k >= TAKES and best[0][0]: break
        (score, f, seed, gehoert) = best
        subprocess.run(["cp", str(f), str(V / f'audio/{sz["id"]}.mp3')], check=True)
        wahl[sz["id"]] = {"take": f.name, "seed": seed, "ok": bool(score[0]), "uebereinstimmung": round(score[1], 3), "p_min": score[2], "gehoert": gehoert}
        print(f'  -> gewählt: {f.name}', "(OK)" if score[0] else "(KEIN Take fehlerfrei!)")
    wahl_p.write_text(json.dumps(wahl, ensure_ascii=False, indent=1))

    # Nachbearbeitung: Stille am Rand kappen, leicht straffen, Wortzeiten messen, Zeitachse berechnen
    (V / "audio/proc").mkdir(exist_ok=True)
    out, t = [], 0.0
    for sz in SZENEN:
        src, dst = V / f'audio/{sz["id"]}.mp3', V / f'audio/proc/{sz["id"]}.wav'
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af",
                        f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={TEMPO}",
                        "-ar", "44100", "-ac", "2", str(dst)], check=True)
        d = dauer(dst); words = transcribe(str(dst))
        out.append({"id": sz["id"], "text": sz["tts"], "cap": sz["cap"], "dauer": round(d, 2), "start": round(t, 2), "voice_at": round(t + 0.5, 2),
                    "woerter": [{"w": w["w"], "t": round(0.5 + w["a"], 2)} for w in words]})
        t += 0.5 + d + 0.7
    out[-1]["ende"] = round(t + 1.5, 2)
    (V / "szenen.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Gesamtlänge:", out[-1]["ende"], "s")

if __name__ == "__main__":
    main()
