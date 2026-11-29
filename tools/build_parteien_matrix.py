"""Erzeugt aus der übertragenen Parteien-Tabelle (Stand 28.7.2021)
   - data/parteien_matrix.json
   - site-src/assets/dokumente/parteien-check-2021.xlsx
"""
import json, pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path(__file__).resolve().parent.parent
ns = {}
exec((ROOT / "data/parteien_matrix_quelle.py").read_text(encoding="utf-8"), ns)
M, MEHRHEIT = ns["M"], ns["MEHRHEIT"]
F = json.loads((ROOT / "data/forderungen.json").read_text(encoding="utf-8"))
NEOS = json.loads((ROOT / "data/neos_antwort.json").read_text(encoding="utf-8"))
neos_txt = {v["gesamt_nr"]: v["stellungnahme"] for v in NEOS["vorbehalte"]}

PARTEIEN = ["ÖVP", "SPÖ", "FPÖ", "Grüne", "NEOS"]
SITZE = {"ÖVP": 71, "SPÖ": 40, "FPÖ": 30, "Grüne": 26, "NEOS": 15}  # Nationalrat, XXVII. GP (Stand 2021)
CODE = {"J": "Ja", "O": "o/mV", "N": "Nein"}
QUELLE = ("Rechtsstaat & Antikorruptionsvolksbegehren: „Übereinstimmung der im Nationalrat vertretenen Parteien "
          "mit den Forderungen des Rechtsstaat & Antikorruptionsvolksbegehrens“, eigene Erhebung, Stand 28. Juli 2021 "
          "(übertragen von einem Ausdruck der Originaltabelle).")

# ---------------------------------------------------------------- JSON
rows = []
for t in F["themen"]:
    for f in t["forderungen"]:
        n = f["gesamt_nr"]
        rows.append({"gesamt_nr": n, "id": f["id"], "thema": t["nr"],
                     "positionen": {p: CODE[M[p][n - 1]] for p in PARTEIEN},
                     "mehrheit": n in MEHRHEIT,
                     "neos_begruendung": neos_txt.get(n)})
summary = {}
for p in PARTEIEN:
    s = M[p]
    summary[p] = {"ja": s.count("J"), "omv": s.count("O"), "nein": s.count("N"),
                  "punkte": s.count("J") + 0.5 * s.count("O"),
                  "themen": {t["nr"]: {k: sum(1 for f in t["forderungen"] if M[p][f["gesamt_nr"] - 1] == c)
                                       for k, c in (("ja", "J"), ("omv", "O"), ("nein", "N"))} for t in F["themen"]}}
out = {"quelle": QUELLE, "stand": "2021-07-28", "parteien": PARTEIEN, "sitze": SITZE,
       "legende": {"Ja": "Zustimmung", "o/mV": "Position offen oder Zustimmung mit Vorbehalt", "Nein": "Ablehnung"},
       "zusammenfassung": summary, "mehrheit_anzahl": len(MEHRHEIT), "forderungen": rows}
(ROOT / "data/parteien_matrix.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

# ---------------------------------------------------------------- Excel
FONT = "Arial"
f_norm = Font(name=FONT, size=10)
f_bold = Font(name=FONT, size=10, bold=True)
f_head = Font(name=FONT, size=10, bold=True, color="FFFFFF")
f_title = Font(name=FONT, size=14, bold=True)
f_small = Font(name=FONT, size=9, italic=True, color="555555")
f_input = Font(name=FONT, size=10, color="0000FF")
fill_head = PatternFill("solid", fgColor="222222")
fill_theme = PatternFill("solid", fgColor="E8E8E8")
fill_ja = PatternFill("solid", fgColor="A9C47F")
fill_omv = PatternFill("solid", fgColor="F2D86B")
fill_nein = PatternFill("solid", fgColor="D9534F")
fill_mehr = PatternFill("solid", fgColor="CFE3B4")
thin = Side(style="thin", color="BBBBBB")
box = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical="top")
center = Alignment(horizontal="center", vertical="top")

wb = Workbook()

# --- Blatt 1: Forderungen × Parteien
ws = wb.active
ws.title = "Forderungen"
ws["A1"] = "Parteien-Check 2021: Position der Parlamentsparteien zu den 72 Forderungen"
ws["A1"].font = f_title
ws["A2"] = "Quelle: " + QUELLE
ws["A2"].font = f_small
ws["A3"] = "Ja = Zustimmung · o/mV = offen oder mit Vorbehalt · Nein = Ablehnung. Die Parteispalten (blau) sind Eingabezellen; Mehrheit und Auswertungen rechnen automatisch."
ws["A3"].font = f_small
hdr = ["Nr.", "Thema", "Forderung (Nr. im Thema)", "Text der Forderung"] + PARTEIEN + ["Ja-Sitze", "Parl. Mehrheit", "Begründung NEOS (Brief vom 1.7.2021)"]
HR = 5
for c, h in enumerate(hdr, 1):
    cell = ws.cell(HR, c, h); cell.font = f_head; cell.fill = fill_head; cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); cell.border = box
first = HR + 1
r = first
pcol = {p: 5 + i for i, p in enumerate(PARTEIEN)}   # E..I
theme_title = {t["nr"]: t["titel"] for t in F["themen"]}
for row in rows:
    f = next(x for t in F["themen"] for x in t["forderungen"] if x["gesamt_nr"] == row["gesamt_nr"])
    vals = [row["gesamt_nr"], row["thema"], row["id"], f["text"]]
    for c, v in enumerate(vals, 1):
        cell = ws.cell(r, c, v); cell.font = f_norm; cell.border = box; cell.alignment = wrap if c == 4 else center
    for p in PARTEIEN:
        cell = ws.cell(r, pcol[p], row["positionen"][p]); cell.font = f_input; cell.border = box; cell.alignment = center
    seats = "+".join(f'({get_column_letter(pcol[p])}{r}="Ja")*Sitze!$B${3 + i}' for i, p in enumerate(PARTEIEN))
    ws.cell(r, 10, f"={seats}").font = f_norm
    ws.cell(r, 11, f'=IF(J{r}>=Sitze!$B$9,"Mehrheit","")').font = f_bold
    ws.cell(r, 12, row["neos_begruendung"] or "").font = f_norm
    for c in (10, 11, 12):
        ws.cell(r, c).border = box
        ws.cell(r, c).alignment = wrap if c == 12 else center
    r += 1
last = r - 1
rng = f"E{first}:I{last}"
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Ja"'], fill=fill_ja))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"o/mV"'], fill=fill_omv))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Nein"'], fill=fill_nein))
ws.conditional_formatting.add(f"K{first}:K{last}", CellIsRule(operator="equal", formula=['"Mehrheit"'], fill=fill_mehr))
dv = DataValidation(type="list", formula1='"Ja,o/mV,Nein"', allow_blank=True)
ws.add_data_validation(dv); dv.add(rng)
for col, w in zip("ABCDEFGHIJKL", [6, 7, 10, 90, 8, 8, 8, 8, 8, 9, 12, 60]):
    ws.column_dimensions[col].width = w
ws.freeze_panes = ws.cell(first, 5)
ws.auto_filter.ref = f"A{HR}:L{last}"

# --- Blatt 2: Übersicht (Formeln)
ov = wb.create_sheet("Übersicht", 0)
ov["A1"] = "Übereinstimmung der Parlamentsparteien mit den 72 Forderungen"
ov["A1"].font = f_title
ov["A2"] = "Ja = 1 Punkt, o/mV = ½ Punkt, Nein = 0 Punkte (Methode des Volksbegehrens). Alle Werte werden aus dem Blatt „Forderungen“ berechnet."
ov["A2"].font = f_small
heads = ["Partei", "Ja", "o/mV", "Nein", "Punkte (max. 72)", "Übereinstimmung", "Veröffentlichter Wert 2021", "Abweichung"]
for c, h in enumerate(heads, 1):
    cell = ov.cell(4, c, h); cell.font = f_head; cell.fill = fill_head; cell.alignment = Alignment(horizontal="center", wrap_text=True); cell.border = box
published = {"ÖVP": 0.514, "SPÖ": 0.972, "FPÖ": 0.715, "Grüne": 0.896, "NEOS": 0.944}
for i, p in enumerate(PARTEIEN):
    rr = 5 + i; col = get_column_letter(pcol[p])
    rngp = f"Forderungen!${col}${first}:${col}${last}"
    ov.cell(rr, 1, p).font = f_bold
    ov.cell(rr, 2, f'=COUNTIF({rngp},"Ja")')
    ov.cell(rr, 3, f'=COUNTIF({rngp},"o/mV")')
    ov.cell(rr, 4, f'=COUNTIF({rngp},"Nein")')
    ov.cell(rr, 5, f"=B{rr}+0.5*C{rr}")
    ov.cell(rr, 6, f"=E{rr}/72")
    ov.cell(rr, 7, published[p]).font = f_input
    ov.cell(rr, 8, f"=ROUND(F{rr}-G{rr},3)")
    for c in range(1, 9):
        cell = ov.cell(rr, c); cell.border = box
        if c > 1: cell.alignment = Alignment(horizontal="center")
        if c in (2, 3, 4, 5, 8) and not cell.font.bold: cell.font = f_norm
    ov.cell(rr, 6).number_format = "0.0%"; ov.cell(rr, 7).number_format = "0.0%"; ov.cell(rr, 8).number_format = '0.0%;-0.0%;"–"'
    ov.cell(rr, 5).number_format = "0.0"
ov["A11"] = "Forderungen mit parlamentarischer Mehrheit"; ov["A11"].font = f_bold
ov["E11"] = f'=COUNTIF(Forderungen!$K${first}:$K${last},"Mehrheit")'
ov["F11"] = "laut Volksbegehren: 31"; ov["F11"].font = f_small
ov["A12"] = "Mehrheit = Summe der Sitze aller Parteien mit „Ja“ erreicht mindestens 92 von 183 (Blatt „Sitze“)."; ov["A12"].font = f_small
ov["A13"] = "Spalte G: Prozentwerte aus der Presseaussendung vom 27.7.2021 (OTS0075) zur Kontrolle."; ov["A13"].font = f_small
for col, w in zip("ABCDEFGH", [26, 8, 8, 8, 16, 16, 22, 12]):
    ov.column_dimensions[col].width = w

# --- Blatt 3: Themen
th = wb.create_sheet("Themen", 1)
th["A1"] = "Übereinstimmung nach Thema (Punkte in %)"; th["A1"].font = f_title
th.cell(3, 1, "Thema").font = f_head; th.cell(3, 1).fill = fill_head
th.cell(3, 2, "Forderungen").font = f_head; th.cell(3, 2).fill = fill_head
for i, p in enumerate(PARTEIEN):
    c = th.cell(3, 3 + i, p); c.font = f_head; c.fill = fill_head; c.alignment = Alignment(horizontal="center")
for k, t in enumerate(F["themen"]):
    rr = 4 + k
    th.cell(rr, 1, f'{t["nr"]}. {t["titel"]}').font = f_norm
    th.cell(rr, 1).alignment = wrap
    th.cell(rr, 2, f"=COUNTIF(Forderungen!$B${first}:$B${last},{t['nr']})").font = f_norm
    for i, p in enumerate(PARTEIEN):
        col = get_column_letter(pcol[p])
        pr = f"Forderungen!${col}${first}:${col}${last}"; br = f"Forderungen!$B${first}:$B${last}"
        c = th.cell(rr, 3 + i, f'=(COUNTIFS({br},{t["nr"]},{pr},"Ja")+0.5*COUNTIFS({br},{t["nr"]},{pr},"o/mV"))/B{rr}')
        c.number_format = "0%"; c.font = f_norm; c.alignment = Alignment(horizontal="center")
    for c in range(1, 8): th.cell(rr, c).border = box
th.column_dimensions["A"].width = 60; th.column_dimensions["B"].width = 12
for i in range(5): th.column_dimensions[get_column_letter(3 + i)].width = 10
th.conditional_formatting.add("C4:G8", CellIsRule(operator="greaterThanOrEqual", formula=["0.9"], fill=fill_ja))
th.conditional_formatting.add("C4:G8", CellIsRule(operator="lessThan", formula=["0.6"], fill=fill_omv))

# --- Blatt 4: Sitze
si = wb.create_sheet("Sitze")
si["A1"] = "Sitzverteilung im Nationalrat (XXVII. GP, Stand Juli 2021)"; si["A1"].font = f_title
si["A2"] = "Partei"; si["B2"] = "Sitze"
for c in ("A2", "B2"): si[c].font = f_head; si[c].fill = fill_head
for i, p in enumerate(PARTEIEN):
    si.cell(3 + i, 1, p).font = f_norm
    si.cell(3 + i, 2, SITZE[p]).font = f_input
si["A8"] = "Abgeordnete gesamt (inkl. 1 ohne Klub)"; si["B8"] = 183; si["B8"].font = f_input
si["A9"] = "Einfache Mehrheit (mindestens)"; si["B9"] = "=INT(B8/2)+1"; si["A9"].font = f_bold
si["A11"] = "Quelle: Parlament Österreich; ÖVP 71, SPÖ 40, FPÖ 30, Grüne 26, NEOS 15, 1 Abgeordneter ohne Klubzugehörigkeit."; si["A11"].font = f_small
si.column_dimensions["A"].width = 40

# --- Blatt 5: Quelle & Hinweise
q = wb.create_sheet("Quelle")
lines = [
    ("Parteien-Check des Rechtsstaat & Antikorruptionsvolksbegehrens (2021)", f_title),
    ("", f_norm),
    ("Quelle", f_bold), (QUELLE, f_norm),
    ("Am 18. Juni 2021 wurden alle Parlamentsfraktionen aufgefordert, zu den 72 Forderungen Stellung zu beziehen. Präsentiert am 27. Juli 2021.", f_norm),
    ("", f_norm),
    ("Bedienung", f_bold),
    ("Blaue Zellen sind Eingaben: Positionen der Parteien (Blatt „Forderungen“, Auswahl Ja / o/mV / Nein), Sitze und veröffentlichte Vergleichswerte.", f_norm),
    ("Alle anderen Werte (Mehrheit, Punkte, Prozentwerte, Themen) sind Formeln und rechnen automatisch neu.", f_norm),
    ("", f_norm),
    ("Kontrolle", f_bold),
    ("Die übertragenen Werte ergeben für alle fünf Parteien exakt die 2021 veröffentlichten Punktzahlen (ÖVP 37, SPÖ 70, FPÖ 51,5, Grüne 64,5, NEOS 68)", f_norm),
    ("und genau die 31 Forderungen, die auf dem Original als „Parl. Mehrheit“ markiert sind.", f_norm),
    ("", f_norm),
    ("Archiv", f_bold),
    ("https://github.com/phoenixvie/antikorruptionsbegehren-archiv · inoffizielles Archiv, Rechte an Inhalten beim Volksbegehren.", f_norm),
]
for i, (txt, fnt) in enumerate(lines, 1):
    q.cell(i, 1, txt).font = fnt
q.column_dimensions["A"].width = 140

out_x = ROOT / "site-src/assets/dokumente/parteien-check-2021.xlsx"
wb.save(out_x)
print("geschrieben:", out_x.relative_to(ROOT), "und data/parteien_matrix.json")
