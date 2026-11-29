#!/usr/bin/env python3
"""Mischt Sprecherstimme (audio/proc/*.wav) und Musik (audio/musik.mp3) nach der Zeitachse in szenen.json -> audio/mix.wav"""
import json, subprocess, pathlib
V = pathlib.Path(__file__).resolve().parent
sz = json.loads((V / "szenen.json").read_text(encoding="utf-8")); total = sz[-1]["ende"]; n = len(sz)
cmd = ["ffmpeg", "-y", "-loglevel", "error"]
for s in sz: cmd += ["-i", str(V / f"audio/proc/{s['id']}.wav")]
cmd += ["-i", str(V / "audio/musik.mp3")]
fc = "".join(f"[{i}:a]adelay={int(s['voice_at']*1000)}|{int(s['voice_at']*1000)}[v{i}];" for i, s in enumerate(sz))
fc += "".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total},atrim=0:{total},asplit=2[voice][sc];"
fc += f"[{n}:a]atrim=0:{total},volume=0.55,afade=t=in:d=1.2,afade=t=out:st={total-2.5}:d=2.5[mus];"
fc += "[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[duck];"
fc += "[voice][duck]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[out]"
subprocess.run(cmd + ["-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(V / "audio/mix.wav")], check=True)
print("mix.wav", total, "s")
