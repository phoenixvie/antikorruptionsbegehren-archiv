#!/usr/bin/env python3
"""Meldet Seiten per IndexNow (Bing, Yandex, Seznam, Naver …) – nach dem Veröffentlichen ausführen.

  python3 tools/indexnow.py            # alle Seiten aus docs/sitemap.xml
  python3 tools/indexnow.py /themen/   # nur Adressen, die diesen Text enthalten

Der Schlüssel ist öffentlich (liegt als <schlüssel>.txt auf der Website) und steht in site-src/config.json.
"""
import json, re, sys, pathlib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((ROOT / "site-src/config.json").read_text(encoding="utf-8"))
key, host, site = cfg["indexnow_key"], cfg["cname"], cfg["site_url"].rstrip("/") + "/"
urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "docs/sitemap.xml").read_text(encoding="utf-8"))
if len(sys.argv) > 1: urls = [u for u in urls if any(a in u for a in sys.argv[1:])]
body = json.dumps({"host": host, "key": key, "keyLocation": f"{site}{key}.txt", "urlList": urls[:10000]}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"content-type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r: print(f"IndexNow: {len(urls)} Adressen gemeldet, Antwort {r.status}")
except urllib.error.HTTPError as e:
    print(f"IndexNow: Antwort {e.code} {e.read()[:200]!r}"); sys.exit(1)
