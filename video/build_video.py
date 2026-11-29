#!/usr/bin/env python3
"""Erzeugt die Animations-Seite für das Erklärvideo aus szenen.json.

  python3 video/build_video.py hoch   ->  video/video-hoch.html  (1080×1920)
  python3 video/build_video.py quer   ->  video/video-quer.html  (1920×1080)

Die Zeitachse wird von render.cjs über window.seek(t) Bild für Bild abgefahren.
"""
import json, base64, pathlib, re, sys, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site-src"))
from icons import THEME_ART, HERO, LOGO

FORMAT = sys.argv[1] if len(sys.argv) > 1 else "hoch"
QUER = FORMAT == "quer"
W, H_ = (1920, 1080) if QUER else (1080, 1920)

V = ROOT / "video"
SZ = json.loads((V / "szenen.json").read_text(encoding="utf-8"))
TOTAL = SZ[-1]["ende"]
fnt = lambda f: "data:font/woff2;base64," + base64.b64encode((ROOT / "site-src/assets/fonts" / f).read_bytes()).decode()

S = {s["id"]: s for s in SZ}
def at(sid, keys, default, lead=0.15, nth=0):
    """Zeit (relativ zum Szenenbeginn), zu der ein Wort gesprochen wird – für lippensynchrone Einblendungen."""
    ms = [w["t"] for w in S[sid].get("woerter", []) if any(w["w"].lower().startswith(k.lower()) for k in keys)]
    return round(max(0.1, ms[nth] - lead), 2) if len(ms) > nth else default

def chunks(text, maxlen):
    parts = re.split(r"(?<=[.:?!,])\s+", text)
    out, cur = [], ""
    for p in parts:
        if len(cur) + len(p) + 1 <= maxlen or not cur:
            cur = (cur + " " + p).strip()
        else:
            out.append(cur); cur = p
    if cur: out.append(cur)
    res = []
    for c in out:
        while len(c) > maxlen + 12:
            cut = c.rfind(" ", 0, maxlen); res.append(c[:cut]); c = c[cut+1:]
        res.append(c)
    return res
# Untertitel: Text mit Ziffern (cap); Beginn jedes Teils an den gemessenen Wortzeiten ausgerichtet
caps = []
for s in SZ:
    txt = s.get("cap", s["text"]); cs = chunks(txt, 62 if QUER else 44)
    ws = s.get("woerter", []); total = sum(len(c.split()) for c in cs); done = 0; starts = []
    for c in cs:
        i = min(len(ws) - 1, round(done / total * len(ws))) if ws else 0
        starts.append(s["start"] + (ws[i]["t"] if ws else 0.5 + s["dauer"] * done / total) - (0.12 if done else 0.0)); done += len(c.split())
    ende = s["voice_at"] + s["dauer"] + 0.25
    for j, c in enumerate(cs):
        caps.append({"a": round(starts[j], 2), "b": round(starts[j+1] if j + 1 < len(cs) else ende, 2), "t": c})
(V / "transkript.txt").write_text("\n".join(s.get("cap", s["text"]) for s in SZ) + "\n", encoding="utf-8")

scenes = [{"id": s["id"], "a": s["start"], "b": (SZ[i+1]["start"] if i + 1 < len(SZ) else TOTAL)} for i, s in enumerate(SZ)]

PROPS = ["IG", "FF", "HM", "WG", "HS", "MK", "WD", "AF", "MI", "CJ", "OS", "HS"]
T1 = at("s1", ["zwölf", "12"], 2.2)
props = "".join(f'<span class="av a" data-d="{T1 + i*0.16:.2f}">{p}</span>' for i, p in enumerate(PROPS))
themes = [(1, "Anstand & Integrität", 19), (2, "Rechtsstaat", 6), (3, "Unabhängige Justiz", 15), (4, "Transparenz-Gesetze", 24), (5, "Freie Medien", 8)]
TC = [at("s2", ["anstand"], 4.6), at("s2", ["anstand"], 4.6) + 0.7, at("s2", ["unabhängige", "justiz"], 7.1), at("s2", ["transparenz"], 8.4), at("s2", ["freie", "medien"], 9.6)]
tcards = "".join(f'<div class="tc a" data-d="{TC[i]:.2f}"><div class="art">{THEME_ART[n]}</div><div><b>{html.escape(t)}</b><span>{c} Forderungen</span></div></div>' for i, (n, t, c) in enumerate(themes))
parties = [("SPÖ", 97.2), ("NEOS", 94.4), ("Grüne", 89.6), ("FPÖ", 71.5), ("ÖVP", 51.4)]
TP = [at("s4", [p], 2.0 + i*1.7) for i, (p, v) in enumerate(parties)]
pbars = "".join(f'<div class="pb a" data-d="{TP[i]:.2f}"><span class="pl">{p}</span><div class="tr"><div class="fi" data-w="{v}" data-d="{TP[i]:.2f}"></div></div><span class="pv" data-count="{v}" data-dec="1" data-d="{TP[i]:.2f}" data-dur="1.1">0</span></div>' for i, (p, v) in enumerate(parties))
T72 = at("s2", ["72"], 3.6)
T3 = at("s3", ["unterschreiben"], 0.6); T3n = at("s3", ["307"], 2.0); T3e = at("s3", ["menschen"], 5.0)
T5 = at("s5", ["nimmt"], 1.0)
T6 = [at("s6", ["fünf", "5"], 2.4, nth=1), at("s6", ["33"], 4.2), at("s6", ["34"], 5.6)]
T7 = at("s7", ["antikorruptionsbegehren"], 1.2, lead=0.4)
TPILL = at("s1", ["präsidentin"], 7.0)

CSS_QUER = '''
.top{height:104px;padding:0 90px;gap:18px}.top svg{width:62px;height:62px}.top b{font-size:32px}.top span{font-size:19px;margin-top:6px}
.bar{height:12px}
.sc{inset:104px 0 12px;padding:40px 90px 170px;grid-template-columns:1fr 1fr;gap:0 80px;align-items:center;align-content:center}
.k{font-size:27px}h1{font-size:86px;margin:22px 0 26px}h2{font-size:66px;margin:18px 0 28px}.q{font-size:90px;margin:28px 0 32px}
.lead{font-size:37px}.big{font-size:190px}.n72{font-size:170px}.n307{font-size:190px;margin-top:10px}.row72 .t{font-size:50px}
.avs{grid-template-columns:repeat(4,1fr);gap:28px 20px;margin-top:0;justify-items:center}.av{width:146px;height:146px;font-size:44px}
.pill{font-size:30px;margin-top:38px}
.tcs{gap:16px;margin-top:0}.tc{grid-template-columns:140px 1fr;gap:26px;padding:12px 22px}.tc .art{height:96px}.tc .art svg{width:112px}.tc b{font-size:42px}.tc span{font-size:28px}
.pbs{gap:36px;margin-top:0}.pb{grid-template-columns:160px 1fr 215px;gap:24px}.pl{font-size:44px}.tr{height:72px}.pv{font-size:52px}
.stack{height:134px;margin:36px 0 0}.stack div{font-size:52px}.leg{gap:36px;font-size:44px}.leg i{width:42px;height:42px}
.src{position:static;margin-top:32px;font-size:22px}
.url{font-size:54px;padding:24px 30px;margin:20px 0 0}
.hero{width:680px;margin:0 auto}.h5{width:600px;margin:0 auto}
.cmp{margin-top:0;gap:30px}.cmp .cb{height:72px;margin-top:10px}.cmp b{font-size:44px}.cmp span{font-size:28px}
#cap{left:160px;right:160px;bottom:40px;min-height:110px}#cap span{font-size:38px;padding:12px 24px}
'''

HTML = f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Erklärvideo</title><style>
@font-face{{font-family:M;src:url({fnt("montserrat-latin-wght-normal.woff2")});font-weight:100 900}}
@font-face{{font-family:O;src:url({fnt("open-sans-latin-wght-normal.woff2")});font-weight:300 800}}
:root{{--bg:#f2f2f2;--ink:#111;--blue:#5cbfeb;--red:#e2564f;--yes:#8f9a4f;--open:#ecc95b;--soft:#fbf8ee;--muted:#5a5a5a}}
*{{box-sizing:border-box;margin:0}}html,body{{width:{W}px;height:{H_}px;overflow:hidden;background:var(--bg);color:var(--ink);font-family:O}}
.top{{position:absolute;left:0;right:0;top:0;height:150px;display:flex;align-items:center;gap:22px;padding:0 80px;background:#fff;box-shadow:0 2px 0 #e4e4e4;z-index:5}}
.top svg{{width:82px;height:82px}}.top b{{font:700 40px/1 M}}.top span{{display:block;font:500 24px M;color:var(--muted);margin-top:8px;letter-spacing:.06em}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:16px;background:linear-gradient(90deg,var(--blue) 0 50%,var(--red) 50%);z-index:5}}
.sc{{position:absolute;inset:150px 0 16px;padding:110px 80px 0;opacity:0;display:grid;grid-template-columns:1fr;align-content:start}}
.l,.r{{min-width:0}}
.k{{font:600 30px M;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}}
h1{{font:700 92px/1.05 M;letter-spacing:-.02em;margin:26px 0 30px}}h2{{font:700 66px/1.08 M;letter-spacing:-.02em;margin:22px 0 24px}}
.big{{font:800 210px/1 M;letter-spacing:-.04em}}.n72{{font-size:170px}}.n307{{font-size:190px;margin-top:120px}}.lead{{font-size:40px;line-height:1.45;color:#333}}
.row72{{display:flex;align-items:baseline;gap:30px}}.row72 .t{{font:700 54px/1.15 M;color:#333}}
.q{{font:700 98px/1.08 M;letter-spacing:-.02em;margin:50px 0 46px}}
.avs{{display:grid;grid-template-columns:repeat(6,1fr);gap:22px;margin-top:40px}}
.av{{width:130px;height:130px;border-radius:50%;border:4px solid var(--ink);display:grid;place-items:center;font:700 40px M;background:#fff}}
.av:nth-child(3n+1){{background:#e5f5fc}}.av:nth-child(3n+2){{background:#fdeceb}}.av:nth-child(3n){{background:var(--soft)}}
.tcs{{display:grid;gap:18px;margin-top:26px}}.tc{{display:grid;grid-template-columns:170px 1fr;gap:28px;align-items:center;background:#fff;border:3px solid #cfcfcf;padding:12px 22px}}
.tc .art{{background:var(--soft);height:104px;display:grid;place-items:center}}.tc .art svg{{width:120px;height:auto}}
.tc b{{display:block;font:700 42px/1.1 M}}.tc span{{font-size:32px;color:var(--muted)}}
.pbs{{display:grid;gap:44px;margin-top:60px}}.pb{{display:grid;grid-template-columns:170px 1fr 230px;gap:26px;align-items:center}}
.pl{{font:700 46px M}}.tr{{height:76px;background:#fff;border:3px solid #cfcfcf}}.fi{{height:100%;width:0;background:var(--yes)}}.pv{{font:800 54px M;text-align:right}}
.stack{{display:flex;height:150px;border:4px solid var(--ink);margin:60px 0 40px;overflow:hidden}}.stack div{{height:100%;width:0;display:grid;place-items:center;font:800 54px M;overflow:hidden}}
.leg{{display:grid;gap:26px;font-size:42px}}.leg i{{display:inline-block;width:42px;height:42px;border-radius:50%;border:3px solid #333;vertical-align:-6px;margin-right:20px}}
.src{{position:absolute;left:80px;right:80px;bottom:420px;font-size:26px;color:var(--muted)}}
.url{{font:800 66px/1.15 M;letter-spacing:-.01em;background:var(--blue);padding:28px 34px;display:inline-block;margin:40px 0 30px;border:4px solid var(--ink)}}
.hero{{width:760px;margin:20px auto 0;display:block}}.hero svg,.h5 svg{{width:100%;height:auto}}.h5{{width:640px;margin:80px auto 0}}
.cmp{{display:grid;gap:22px;margin-top:60px}}.cmp .cb{{height:80px;border:3px solid var(--ink);width:0}}.cmp b{{display:block;font:700 40px M}}.cmp span{{font-size:30px;color:var(--muted)}}
#cap{{position:absolute;left:70px;right:70px;bottom:120px;min-height:190px;display:flex;align-items:flex-end;justify-content:center;z-index:6}}
#cap span{{background:rgba(17,17,17,.88);color:#fff;font:600 46px/1.32 M;padding:16px 28px;text-align:center}}
.pill{{display:inline-block;border:3px solid var(--ink);padding:10px 22px;font:700 34px M;margin-top:30px;background:#fff}}
{CSS_QUER if QUER else ""}
</style></head><body>
<div class="top">{LOGO}<div><b>Antikorruptionsbegehren</b><span>INOFFIZIELLES ARCHIV 2021–2026</span></div></div>

<section class="sc" id="s1">
 <div class="l">
  <div class="k a" data-d="0.3">Österreich · 2021</div>
  <div class="q a" data-d="0.9">„Wir wollen nicht länger zusehen.“</div>
  <div class="lead a" data-d="{max(0.4, T1 - 0.3):.2f}">12 Bürgerinnen und Bürger – aus Justiz, Rechnungshof, Politik, Wissenschaft und Medien.</div>
 </div>
 <div class="r">
  <div class="avs">{props}</div>
  <div class="pill a" data-d="{TPILL:.2f}">u. a. Irmgard Griss · Franz Fiedler · Heinz Mayer</div>
 </div>
</section>

<section class="sc" id="s2">
 <div class="l">
  <div class="k a" data-d="0.2">Das Volksbegehren</div>
  <h2 class="a" data-d="0.4">Rechtsstaat &amp; Anti-Korruptions&shy;volksbegehren</h2>
  <div class="row72 a" data-d="{T72:.2f}"><span class="big n72" data-count="72" data-d="{T72:.2f}" data-dur="1.0">0</span><span class="t">Forderungen<br>in 5 Themen</span></div>
 </div>
 <div class="r"><div class="tcs">{tcards}</div></div>
</section>

<section class="sc" id="s3">
 <div class="l">
  <div class="k a" data-d="0.2">Eintragungswoche · 2.–9. Mai 2022</div>
  <div class="big n307 a" data-d="{T3:.2f}" data-count="307629" data-dur="{max(1.5, T3e - T3):.2f}">0</div>
  <h2 class="a" data-d="{T3:.2f}">Unterschriften</h2>
  <div class="lead a" data-d="{T3e:.2f}">4,84 % aller Stimmberechtigten</div>
  <div class="src a" data-d="1">Quelle: Bundeswahlbehörde, 1626 d.B., Parlament Österreich</div>
 </div>
 <div class="r">
  <div class="cmp">
   <div class="a" data-d="{T3 + 0.4:.2f}"><b>100.000</b><span>nötig, damit der Nationalrat ein Volksbegehren behandeln muss</span><div class="cb" data-w="32.5" data-d="{T3 + 0.6:.2f}" style="background:#fff"></div></div>
   <div class="a" data-d="{T3n:.2f}"><b>307.629</b><span>erreicht – mehr als das Dreifache</span><div class="cb" data-w="100" data-d="{T3n + 0.2:.2f}" data-dur="{max(1.2, T3e - T3n):.2f}" style="background:var(--blue)"></div></div>
  </div>
 </div>
</section>

<section class="sc" id="s4">
 <div class="l">
  <div class="k a" data-d="0.2">Parteien-Check · Juli 2021</div>
  <h2 class="a" data-d="0.4">Wie viel Übereinstimmung mit den 72 Forderungen?</h2>
  <div class="src a" data-d="1">Quelle: Erhebung des Volksbegehrens unter den Parlamentsparteien, Stand 28. Juli 2021</div>
 </div>
 <div class="r"><div class="pbs">{pbars}</div></div>
</section>

<section class="sc" id="s5">
 <div class="l">
  <div class="k a" data-d="0.2">Parlament</div>
  <h1 class="a" data-d="0.4">1. Februar 2023</h1>
  <div class="lead a" data-d="{T5:.2f}">Der Nationalrat nimmt das Volksbegehren einstimmig <b>zur Kenntnis</b>.</div>
  <div class="src a" data-d="1">Quelle: 1910 d.B., 197. Sitzung des Nationalrates</div>
 </div>
 <div class="r"><div class="h5 a" data-d="{T5 + 0.3:.2f}">{THEME_ART[2]}</div></div>
</section>

<section class="sc" id="s6">
 <div class="l">
  <div class="k a" data-d="0.2">Bilanz der Initiatoren · Juni 2026</div>
  <h1 class="a" data-d="0.4">Was ist umgesetzt?</h1>
  <div class="stack a" data-d="0.8"><div class="seg" data-w="{5/72*100:.3f}" data-d="{T6[0]:.2f}" style="background:var(--yes)">5</div><div class="seg" data-w="{33/72*100:.3f}" data-d="{T6[1]:.2f}" style="background:var(--open)">33</div><div class="seg" data-w="{34/72*100:.3f}" data-d="{T6[2]:.2f}" style="background:#fff">34</div></div>
  <div class="src a" data-d="1">Quelle: Pressekonferenz der Initiatoren, 24. Juni 2026 (ORF, APA)</div>
 </div>
 <div class="r">
  <div class="leg">
   <div class="a" data-d="{T6[0]:.2f}"><i style="background:var(--yes)"></i><b>5</b> vollständig umgesetzt</div>
   <div class="a" data-d="{T6[1]:.2f}"><i style="background:var(--open)"></i><b>33</b> teilweise</div>
   <div class="a" data-d="{T6[2]:.2f}"><i style="background:#fff"></i><b>34</b> gar nicht</div>
  </div>
 </div>
</section>

<section class="sc" id="s7">
 <div class="l">
  <div class="k a" data-d="0.2">Zum Nachlesen</div>
  <h2 class="a" data-d="0.4">Alle Forderungen, der Parteien-Check und die Bilanz</h2>
  <div class="url a" data-d="{T7:.2f}">antikorruptions&shy;begehren-archiv.at</div>
 </div>
 <div class="r"><div class="hero a" data-d="2.0">{HERO}</div></div>
</section>

<div id="cap"></div><div class="bar"></div>
<script>
const SC={json.dumps(scenes)}, CAPS={json.dumps(caps, ensure_ascii=False)}, TOTAL={TOTAL};
window.total=TOTAL; window.nocap=false;
const cl=(x)=>Math.max(0,Math.min(1,x)), ease=(x)=>1-Math.pow(1-cl(x),3);
const fmt=(v,dec)=>dec?v.toFixed(dec).replace('.',','):Math.round(v).toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,'.');
window.seek=function(t){{
 SC.forEach(s=>{{
  const el=document.getElementById(s.id); const fin=ease((t-s.a)/0.45), fout=s.b>=TOTAL?1:1-cl((t-(s.b-0.35))/0.35);
  el.style.opacity=Math.min(fin,fout); el.style.display=(t<s.a-0.1||t>s.b+0.1)?'none':'grid';
  const lt=t-s.a;
  el.querySelectorAll('.a').forEach(a=>{{const p=ease((lt-parseFloat(a.dataset.d))/0.55); a.style.opacity=p; a.style.transform=`translateY(${{(1-p)*36}}px)`;}});
  el.querySelectorAll('[data-count]').forEach(c=>{{const p=ease((lt-parseFloat(c.dataset.d))/parseFloat(c.dataset.dur||1)); c.textContent=fmt(parseFloat(c.dataset.count)*p, c.dataset.dec?1:0)+(c.dataset.dec?' %':'');}});
  el.querySelectorAll('.fi,.cb,.seg').forEach(f=>{{const p=ease((lt-parseFloat(f.dataset.d))/parseFloat(f.dataset.dur||1.1)); f.style.width=(parseFloat(f.dataset.w)*p)+'%';}});
 }});
 const c=window.nocap?null:CAPS.find(x=>t>=x.a&&t<x.b); document.getElementById('cap').innerHTML=c?'<span>'+c.t+'</span>':'';
}};
window.seek(0);
</script></body></html>'''
out = V / f"video-{FORMAT}.html"
out.write_text(HTML, encoding="utf-8")
print(out.name, f"{W}×{H_}", "Länge", TOTAL, "s, Untertitel:", len(caps))
