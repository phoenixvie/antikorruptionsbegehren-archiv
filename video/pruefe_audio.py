#!/usr/bin/env python3
"""Prüft Sprachaufnahmen mit Whisper (lokal, faster-whisper).

  transcribe(pfad)                -> Wörter mit Zeiten; Zahlen als Ziffern (normale Schreibweise)
  transcribe(pfad, woerter=True)  -> Zahlen als gesprochene Wörter. Dafür werden Ziffern-Tokens unterdrückt;
                                     so zeigt sich, was wirklich gesagt wurde (z. B. verschliffene Jahreszahlen).
  python3 video/pruefe_audio.py datei.mp3 …   -> beide Transkripte und unsichere Wörter
"""
import sys, re, subprocess
import numpy as np
from faster_whisper import WhisperModel

MODEL = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
_tok = MODEL.hf_tokenizer
ZIFFERN = [i for i in range(_tok.get_vocab_size()) if (lambda s: s and not s.startswith("<|") and re.search(r"[0-9]", s))(_tok.id_to_token(i))]

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)

def transcribe(path, woerter=False):
    segs, _ = MODEL.transcribe(load(path), language="de", word_timestamps=True, beam_size=5, vad_filter=False,
                               condition_on_previous_text=False, temperature=0.0,
                               suppress_tokens=([-1] + ZIFFERN) if woerter else [-1])
    return [{"w": w.word.strip(), "a": round(float(w.start), 2), "b": round(float(w.end), 2), "p": round(float(w.probability), 2)} for s in segs for w in s.words]

if __name__ == "__main__":
    for f in sys.argv[1:]:
        for mode in (False, True):
            ws = transcribe(f, woerter=mode)
            print("==", f, "(Zahlen als Wörter)" if mode else "")
            print("  ", " ".join(w["w"] for w in ws))
            low = [f'{w["w"]}({w["p"]})' for w in ws if w["p"] < 0.6]
            if low: print("   unsicher:", ", ".join(low))
