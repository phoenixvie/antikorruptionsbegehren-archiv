#!/usr/bin/env python3
"""Zweite, unabhängige Prüfung: lautgetreue Mitschrift mit einem CTC-Modell (wav2vec2, Deutsch).
Dieses Modell schreibt Buchstabe für Buchstabe, was es hört – ohne Zahlen oder Wörter zu „verbessern“.
  python3 video/pruefe_laut.py datei.mp3 …"""
import sys, subprocess, numpy as np, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
NAME = "jonatasgrosman/wav2vec2-large-xlsr-53-german"
_proc = Wav2Vec2Processor.from_pretrained(NAME); _model = Wav2Vec2ForCTC.from_pretrained(NAME).eval()
def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)
def laut(path):
    x = _proc(load(path), sampling_rate=16000, return_tensors="pt")
    with torch.no_grad():
        logits = _model(x.input_values).logits
    return _proc.batch_decode(torch.argmax(logits, dim=-1))[0]
if __name__ == "__main__":
    for f in sys.argv[1:]:
        print("==", f); print("  ", laut(f))
