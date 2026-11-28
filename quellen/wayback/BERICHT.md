# Bericht: Wayback-Sicherung antikorruptionsbegehren.at

Erstellt am 28.11.2026 aus der Wayback Machine (web.archive.org) des Internet Archive.

## Vorgehen

- Liste aller archivierten Adressen mit CDX-Abfrage (`collapse=urlkey`, Status 200), gespeichert als `index.txt` (821 Adressen).
- `collapse=urlkey` liefert jeweils die älteste Aufnahme. Für die **jüngste** Version wurde zusätzlich die vollständige Aufnahmeliste ausgewertet (3.088 Aufnahmen mit Status 200) und pro Adresse die neueste genommen.
- Abruf im Rohformat ohne Wayback-Leiste: `https://web.archive.org/web/<timestamp>id_/<original-url>`.
- Tempo: höchstens etwa 1 Anfrage pro Sekunde (1,1 s Pause, tatsächlich ca. 3 s pro Datei).
- Alle PDFs, JPGs, PNGs und HTML-Dateien wurden auf Vollständigkeit geprüft (PDF-Endmarke %%EOF, JPEG-Endmarke, PNG-IEND, schließendes </html>).

## Ergebnis in Zahlen

| | Anzahl | Größe |
|---|---:|---:|
| HTML-Seiten (`html/`) | 220 | 17,0 MB |
| davon Blogbeiträge 2021–2023 | 42 | |
| Dateien unter /wp-content/uploads/ (`uploads/`) | 129 | 32,6 MB |
| davon PDF | 0 | |
| davon JPG/JPEG | 0 | |
| davon PNG | 0 | |
| davon XLSX/XLS/DOCX | 0 | |
| **Gesamt** | **349** | **49,6 MB** |

Die HTML-Zahl enthält 219 archivierte Adressen und zusätzlich die Erstfassung des Parteienvergleichs. Abrufe fehlgeschlagen: 0.

## Gezielt geprüfte Inhalte

| Inhalt | Datei | Status |
|---|---|---|
| Parteienvergleich (Beitrag 27.07.2021) | `html/2021-07-27_parteienvergleich-wie-stehen-die-parlamentsparteien-zum-volksbegehren.html` | ✅ gesichert (Stand 2023-03-21) |
| Parteienvergleich – Erstfassung vom 27.07.2021 | `html/2021-07-27_parteienvergleich-wie-stehen-die-parlamentsparteien-zum-volksbegehren__fassung-20210727.html` | ✅ gesichert (Stand 2021-07-27) |
| Parteienvergleich – Antwort NEOS (PDF) | `uploads/2021/07/B5_Antwort_NEOS.pdf` | ✅ gesichert (Stand 2021-11-26) |
| Meinungsumfrage (Beitrag 27.07.2021) | `html/2021-07-27_meinungsumfrage-breite-unterstuetzung-fuer-unsere-forderungen.html` | ✅ gesichert (Stand 2023-03-21) |
| Gallup-Umfrage Juli 2021 (PDF) | `uploads/2021/07/Umfrage_Volksbegehren_Juli-2021.pdf` | ✅ gesichert (Stand 2021-07-27) |
| Text des Volksbegehrens (PDF, 2021/06) | `uploads/2021/06/Text_Volksbegehren.pdf` | ✅ gesichert (Stand 2022-03-29) |
| /der-inhalt/ | `html/der-inhalt.html` | ✅ gesichert (Stand 2023-06-04) |
| /die-proponentinnen/ | `html/die-proponentinnen.html` | ✅ gesichert (Stand 2023-06-04) |
| /testimonials/ | `html/testimonials.html` | ✅ gesichert (Stand 2023-06-04) |
| /termine/ | `html/termine.html` | ✅ gesichert (Stand 2023-06-04) |
| /videos/ | `html/videos.html` | ✅ gesichert (Stand 2023-06-04) |
| /unterstuetzen/ | `html/unterstuetzen.html` | ✅ gesichert (Stand 2023-06-04) |
| Alle Blogbeiträge (/2021/, /2022/, /2023/) | `html/20YY-MM-DD_….html` | ✅ 42 von 42 archivierten Beiträgen |

## Wichtigste Funde

- **Text des Volksbegehrens** (`uploads/2021/06/Text_Volksbegehren.pdf`, Kopie unter 2021/08) und die **72 Forderungen** (`uploads/2021/10/72_Forderungen_Antikorruptionsbegehren.pdf`).
- **Gallup-Meinungsumfrage Juli 2021** (`uploads/2021/07/Umfrage_Volksbegehren_Juli-2021.pdf`, 2,7 MB).
- **Parteienvergleich**: Beitrag in jüngster Fassung (März 2023) und in der Erstfassung vom 27.07.2021, dazu die Antwort der NEOS als PDF.
- **Öffentlicher Appell** (Dezember 2021) und **Urgenz** (April 2022), **Popularbeschwerde ORF** (Juni 2022), **Offener Brief** (09.12.2022).
- Inhaltsseiten: /der-inhalt/ mit den 5 Unterseiten zu den Forderungsbereichen, /die-proponentinnen/, /testimonials/, /termine/ (mit Ortsseiten), /videos/, /unterstuetzen/, /jetzt-eintragen/, Impressum, Datenschutz, Kontakt.
- Blogbeiträge vom 14.07.2021 bis zur Ankündigung der Schließung der Website (19.04.2023).

## Was nicht geladen werden konnte

- **Excel-Dateien (XLSX/XLS):** Es gibt im Archiv **keine einzige** Excel- oder Word-Datei der Domain. Auch der Parteienvergleich verlinkt in beiden Fassungen keine Excel-Datei. Er verlinkt nur Anhang-Seiten zu den Antworten der Parteien und eine Infografik (attachment_id=895).
- **Antworten von ÖVP, SPÖ, FPÖ und Grünen (B1–B4):** nie archiviert. Geprüft wurden die Anhang-Seiten /b1_antwort_oevp/ bis /b4_antwort_gruene/ und mehrere naheliegende PDF-Dateinamen, alle mit 404. Nur **B5_Antwort_NEOS.pdf** ist erhalten.
- **/?attachment_id=895** (Infografik-Anhangseite): nicht archiviert. Die Infografik selbst ist gesichert (`uploads/2021/07/AllChannels_AKV-Infografik_rz2-1024x724.jpg`). Die übrigen 5 Bildgrößen (300, 768, 1527, 1536, 2048 px) wurden nie archiviert.
- **BRW405BD87D98D6_001293.pdf** (verlinkt im Beitrag vom 22.12.2021 zur EU-Whistleblower-Richtlinie): nicht archiviert.
- **T-Shirt-Bild** (Beitrag „Kein Leiberl für Korruption“): gesichert ist `uploads/2021/07/TShirts-1024x365.jpeg`. Das Original und 2 weitere Größen wurden nie archiviert.
- Nicht angefragt und daher nicht gesichert: JavaScript, CSS, Schriften, JSON/XML/RSS-Feeds. Die HTML-Dateien sind Rohdateien und verweisen weiterhin auf die Originaladressen, offline fehlen daher Layout und einige Bilder.

## Hinweise zur Datenqualität

- **Gallup-PDF:** Die jüngste Aufnahme (15.08.2022) ist abgeschnitten, genau 1 MiB und ohne PDF-Endmarke. Gesichert wurde deshalb die ältere, vollständige Aufnahme vom 27.07.2021.
- `html/wp-admin_admin-ajax.php__q-…html` ist nur eine leere Server-Antwort (2 Bytes), sie ist der Vollständigkeit halber enthalten.
- Doppelte Uploads:
- `uploads/2021/06/Text_Volksbegehren.pdf` und `uploads/2021/08/Text_Volksbegehren.pdf`: bytegleich (identischer Inhalt)
- `uploads/2022/04/Öffentlicher-Appell-Urgenz-040422-cum-annex.pdf` und `uploads/2022/04/Urgenz_Oeffentlicher_Appell.pdf`: bytegleich (identischer Inhalt)
- `uploads/2022/12/Offener-Brief_091222.pdf` und `uploads/2022/12/Offener-Brief_091222_2.pdf`: bytegleich (identischer Inhalt)

## Dateiliste

| Datei | Aufnahme (Wayback-Zeitstempel) | Bytes |
|---|---|---:|
| `uploads/2021/06/Text_Volksbegehren.pdf` | 20220329233108 | 213744 |
| `uploads/2021/07/B5_Antwort_NEOS.pdf` | 20211126111621 | 32459 |
| `uploads/2021/07/Umfrage_Volksbegehren_Juli-2021.pdf` | 20210727112530 | 2789851 |
| `uploads/2021/08/Text_Volksbegehren.pdf` | 20221217054624 | 213744 |
| `uploads/2021/10/72_Forderungen_Antikorruptionsbegehren.pdf` | 20221217054624 | 220159 |
| `uploads/2021/12/Öffentlicher-Appell_Erklärung-2.pdf` | 20221208234248 | 457977 |
| `uploads/2022/04/Öffentlicher-Appell-Urgenz-040422-cum-annex.pdf` | 20220522190758 | 707775 |
| `uploads/2022/04/Urgenz_Oeffentlicher_Appell.pdf` | 20220404125833 | 707775 |
| `uploads/2022/06/PopularbeschwerdeORF.pdf` | 20221217054622 | 69562 |
| `uploads/2022/12/Offener-Brief_091222.pdf` | 20230130152743 | 433314 |
| `uploads/2021/06/cropped-02102018_MWOe_PK-SORA-c-Menschen.Wuerde.Oesterreich-Niko-Havranek-6.jpg` | 20230526142052 | 78916 |
| `uploads/2021/06/cropped-cropped-Foto-Heide-SCHMIDT-c-Gianmaria-Gava-scaled-e1623661324953.jpg` | 20230526142203 | 32980 |
| `uploads/2021/06/cropped-cropped-foto1-e1623694970353.jpg` | 20230526142202 | 21160 |
| `uploads/2021/06/cropped-cropped-Haselboeck_Foto_Wolf-Dieter_Grabner-1.jpg` | 20230526141940 | 75764 |
| `uploads/2021/06/cropped-cropped-Matzka_privat.jpg` | 20230526141535 | 86221 |
| `uploads/2021/06/cropped-Daniela_Kraus_Website_klein.jpg` | 20230526142038 | 62834 |
| `uploads/2021/06/cropped-Ferk_Foto_privat-e1624877134922.jpg` | 20230526141901 | 53449 |
| `uploads/2021/06/cropped-Fischler_privat-e1625006835878.jpg` | 20230526141908 | 73820 |
| `uploads/2021/06/cropped-Foto-Heide-SCHMIDT-c-Gianmaria-Gava-scaled-e1623661324953.jpg` | 20230526140018 | 60096 |
| `uploads/2021/06/cropped-Foto-Jilek-scaled-e1623660935203-1.jpg` | 20230526142136 | 35454 |
| `uploads/2021/06/cropped-Foto-Jilek-scaled-e1623660935203.jpg` | 20230526135945 | 79885 |
| `uploads/2021/06/cropped-Foto-Walter-Geyer-1.jpg` | 20230526142126 | 40224 |
| `uploads/2021/06/cropped-Foto-Walter-Geyer-e1623660734434.jpg` | 20230526135917 | 88811 |
| `uploads/2021/06/cropped-Foto-Werner-Doralt-Foto-Mike-Ranz-e1623659239270-1.jpg` | 20230526142114 | 47511 |
| `uploads/2021/06/cropped-Foto-Werner-Doralt-Foto-Mike-Ranz-e1623659239270.jpg` | 20230526135913 | 92101 |
| `uploads/2021/06/cropped-foto1-e1623694970353.jpg` | 20230526140008 | 43175 |
| `uploads/2021/06/cropped-Foto_Ikrath-1-e1623700271200-1.png` | 20230526142135 | 155149 |
| `uploads/2021/06/cropped-Foto_Ikrath-1-e1623700271200.png` | 20230526135935 | 309281 |
| `uploads/2021/06/cropped-Franz-Fiedler-215x300-1-1.jpg` | 20230526142119 | 18578 |
| `uploads/2021/06/cropped-Franz-Fiedler-215x300-1.jpg` | 20230526135914 | 35561 |
| `uploads/2021/06/cropped-Fried_2_Fotocredit_Diva-Shukoor-e1623660632231-1.jpg` | 20230526142120 | 21668 |
| `uploads/2021/06/cropped-Fried_2_Fotocredit_Diva-Shukoor-e1623660632231.jpg` | 20230526135916 | 39563 |
| `uploads/2021/06/cropped-heinz-mayer_foto3-e1623661141951-1.jpg` | 20230526142201 | 47692 |
| `uploads/2021/06/cropped-heinz-mayer_foto3-e1623661141951.jpg` | 20230526135955 | 137056 |
| `uploads/2021/06/cropped-IG-c-Sabine-Fruehwirth-scaled-e1623660784113-1.jpg` | 20230526142133 | 25328 |
| `uploads/2021/06/cropped-IG-c-Sabine-Fruehwirth-scaled-e1623660784113.jpg` | 20230526135934 | 68406 |
| `uploads/2021/06/cropped-image.jpg` | 20230526141809 | 70275 |
| `uploads/2021/06/cropped-Karas_Foto_Martin_Lahousse.jpg` | 20230526142012 | 55433 |
| `uploads/2021/06/cropped-Logo_Header_fin-300x90.png` | 20230526135900 | 7495 |
| `uploads/2021/06/cropped-Logo_Header_fin.png` | 20230526135836 | 5314 |
| `uploads/2021/06/cropped-Martin-Kreutner-Foto-Christopher-MAVRIC-scaled-e1623661017190-1.jpg` | 20230526142143 | 39491 |
| `uploads/2021/06/cropped-Martin-Kreutner-Foto-Christopher-MAVRIC-scaled-e1623661017190.jpg` | 20230526135946 | 94358 |
| `uploads/2021/06/cropped-Mayrhofer_Foto_Alexander_Gotter.jpeg` | 20230526141549 | 59730 |
| `uploads/2021/06/cropped-MUC7013_2500-1.jpg` | 20230526142206 | 40508 |
| `uploads/2021/06/cropped-MUC7013_2500.jpg` | 20230526140022 | 85432 |
| `uploads/2021/06/cropped-Pilz_Foto_Wilke.jpg` | 20230526141647 | 84196 |
| `uploads/2021/06/cropped-Rosei_Peter_Foto_Gabriela-Brandenstein-e1624878198277.jpg` | 20230526141711 | 84504 |
| `uploads/2021/06/cropped-Vitouch_Oliver_Foto_privat-e1624878242671.jpg` | 20230526141738 | 95015 |
| `uploads/2021/06/cropped-Walser_Harald_Foto_Sebastian_Philipp-e1624878279580.jpg` | 20230526141746 | 87153 |
| `uploads/2021/06/cropped-Wodak_Foto_privat-e1624879261391.jpg` | 20230526141810 | 71610 |
| `uploads/2021/06/Facebook.png` | 20210915064140 | 79107 |
| `uploads/2021/06/logonew.png` | 20230526142258 | 18094 |
| `uploads/2021/06/Menasse_Foto_Menasse_Kommunikation_Mili_Flener-e1624878111567.jpeg` | 20230526141602 | 28758 |
| `uploads/2021/06/Petritsch_Wolfgang_Foto_privat.jpg` | 20230526141631 | 13624 |
| `uploads/2021/07/AllChannels_AKV-Infografik_rz2-1024x724.jpg` | 20220128200611 | 85402 |
| `uploads/2021/07/cropped-Eugen_Freund.jpg` | 20230526141922 | 64801 |
| `uploads/2021/07/cropped-Gurgiser-Juli-2020.png` | 20230526141938 | 540613 |
| `uploads/2021/07/cropped-Kneissl.jpg` | 20211029103254 | 50782 |
| `uploads/2021/07/cropped-Koch.jpg` | 20230526142027 | 111626 |
| `uploads/2021/07/cropped-Monika-Salzer-OMAS-GEGEN-RECHTS.png` | 20230526141717 | 447999 |
| `uploads/2021/07/cropped-Portraetfoto1222021-e1625120926268.jpg` | 20230526141819 | 85554 |
| `uploads/2021/07/Erich-Neuwirth.png` | 20230526141615 | 94527 |
| `uploads/2021/07/image-768x273.png` | 20210915064208 | 120506 |
| `uploads/2021/07/Nora-Frey.png` | 20230526141937 | 212808 |
| `uploads/2021/07/TShirts-1024x365.jpeg` | 20210915064412 | 33663 |
| `uploads/2021/08/cropped-Engstler_MaxStiegl3-scaled-e1629443481121-1.jpg` | 20230526141726 | 53596 |
| `uploads/2021/08/cropped-FotoSW-e1629444611715.jpg` | 20230526141640 | 74692 |
| `uploads/2021/08/Erich-Fenninger.jpeg` | 20230526141843 | 167885 |
| `uploads/2021/08/Fritz-Hausjell-.jpg` | 20230526141957 | 174590 |
| `uploads/2021/08/Harald-Krassnitzer-.jpeg` | 20211101061213 | 286442 |
| `uploads/2021/08/Julia-Cencig-.jpeg` | 20230526141826 | 45175 |
| `uploads/2021/08/Muna-Duzdar-.jpg` | 20230526141836 | 180173 |
| `uploads/2021/08/oliver-rathkolb.jpeg` | 20230526141653 | 83497 |
| `uploads/2021/10/20211018_150306-scaled-e1636711721799.jpg` | 20220404081725 | 140108 |
| `uploads/2021/10/cropped-20210930_112110-1.jpg` | 20230526141825 | 41663 |
| `uploads/2021/10/cropped-20211013_181438-1.jpg` | 20230526142013 | 41158 |
| `uploads/2021/10/cropped-cropped-Daniela_Holzinger_Tempel_2018_2.jpg` | 20230526142007 | 51501 |
| `uploads/2021/10/cropped-cropped-Foto-Birklbauer_1.png` | 20230526141823 | 205560 |
| `uploads/2021/10/cropped-cropped-Unbenannt-1.png` | 20230526141719 | 115836 |
| `uploads/2021/10/cropped-Diesner_Posset_18072016_018-Kopie-2-1-e1634895808943.jpg` | 20230526141650 | 54774 |
| `uploads/2021/10/cropped-Dr.-E.-Strauss-21.04.2018.jpg` | 20230526141731 | 137596 |
| `uploads/2021/10/cropped-DSC_9517-scaled-1.jpg` | 20230526141839 | 94846 |
| `uploads/2021/10/cropped-Harald_Wilfing_klein-9.jpeg` | 20230526141810 | 40321 |
| `uploads/2021/10/cropped-image003.jpg` | 20230526141612 | 29789 |
| `uploads/2021/10/cropped-Kusej_05_Foto_Fischer-1.png` | 20230526142035 | 326436 |
| `uploads/2021/10/cropped-RZY_20-10-15WU_Portraits_RobertKert_0536_1-scaled-1.jpg` | 20230526142026 | 34117 |
| `uploads/2021/11/cropped-6_Credit_Jake_Tazreiter.jpg` | 20230526141707 | 118992 |
| `uploads/2021/11/cropped-Cornelius_Obonya_2-scaled-1.jpg` | 20230526141626 | 89629 |
| `uploads/2021/11/cropped-harald-krassnitzer_fotoninabauer.jpeg` | 20230526142028 | 49663 |
| `uploads/2021/12/cropped-Passfoto-SR-1.jpg` | 20230526141716 | 32557 |
| `uploads/2021/12/cropped-UG_9600-scaled-1.jpg` | 20230526141805 | 64569 |
| `uploads/2022/02/cropped-image0-e1643794177745-1.jpeg` | 20230526142011 | 40841 |
| `uploads/2022/03/002-2021-12-07-antikorruptionsbegehren-Kopie-1024x683.jpg` | 20220404081724 | 143506 |
| `uploads/2022/03/002-2021-12-07-antikorruptionsbegehren-Kopie-1536x1024.jpg` | 20220404081720 | 297520 |
| `uploads/2022/03/002-2021-12-07-antikorruptionsbegehren-Kopie-1620x1080.jpg` | 20220404081722 | 328993 |
| `uploads/2022/03/002-2021-12-07-antikorruptionsbegehren-Kopie-2048x1365.jpg` | 20220404081730 | 504886 |
| `uploads/2022/03/002-2021-12-07-antikorruptionsbegehren-Kopie-300x200.jpg` | 20220404081725 | 20924 |
| `uploads/2022/03/002-2021-12-07-antikorruptionsbegehren-Kopie-768x512.jpg` | 20220404081725 | 86035 |
| `uploads/2022/03/002-2021-12-07-antikorruptionsbegehren-Kopie.jpg` | 20230526142104 | 1505067 |
| `uploads/2022/03/003-2021-12-07-antikorruptionsbegehren-Kopie-1024x683.jpg` | 20220404081725 | 202962 |
| `uploads/2022/03/003-2021-12-07-antikorruptionsbegehren-Kopie-1536x1024.jpg` | 20220404081724 | 428212 |
| `uploads/2022/03/003-2021-12-07-antikorruptionsbegehren-Kopie-1620x1080.jpg` | 20220404081722 | 472751 |
| `uploads/2022/03/003-2021-12-07-antikorruptionsbegehren-Kopie-2.jpg` | 20230526142109 | 2575967 |
| `uploads/2022/03/003-2021-12-07-antikorruptionsbegehren-Kopie-2048x1365.jpg` | 20220404081724 | 726531 |
| `uploads/2022/03/003-2021-12-07-antikorruptionsbegehren-Kopie-300x200.jpg` | 20220404081725 | 25269 |
| `uploads/2022/03/003-2021-12-07-antikorruptionsbegehren-Kopie-768x512.jpg` | 20220404081723 | 119902 |
| `uploads/2022/03/007-2021-12-07-antikorruptionsbegehren-Kopie-1024x683.jpg` | 20220404081725 | 106215 |
| `uploads/2022/03/007-2021-12-07-antikorruptionsbegehren-Kopie-1536x1024.jpg` | 20220404081727 | 202704 |
| `uploads/2022/03/007-2021-12-07-antikorruptionsbegehren-Kopie-1620x1080.jpg` | 20220404081721 | 221994 |
| `uploads/2022/03/007-2021-12-07-antikorruptionsbegehren-Kopie-2048x1365.jpg` | 20220404081725 | 331232 |
| `uploads/2022/03/007-2021-12-07-antikorruptionsbegehren-Kopie-300x200.jpg` | 20220404081722 | 18666 |
| `uploads/2022/03/007-2021-12-07-antikorruptionsbegehren-Kopie-768x512.jpg` | 20220404081725 | 67558 |
| `uploads/2022/03/007-2021-12-07-antikorruptionsbegehren-Kopie.jpg` | 20230526142051 | 1014738 |
| `uploads/2022/03/cropped-002-2021-12-07-antikorruptionsbegehren-Kopie.jpg` | 20230112113757 | 292915 |
| `uploads/2022/03/DSC_1103-Kopie-1024x677.jpg` | 20220404081725 | 71461 |
| `uploads/2022/03/DSC_1103-Kopie-1536x1016.jpg` | 20220404081724 | 130567 |
| `uploads/2022/03/DSC_1103-Kopie-1633x1080.jpg` | 20220404081722 | 143420 |
| `uploads/2022/03/DSC_1103-Kopie-2048x1355.jpg` | 20220404081724 | 204032 |
| `uploads/2022/03/DSC_1103-Kopie-300x198.jpg` | 20220404081723 | 13875 |
| `uploads/2022/03/DSC_1103-Kopie-768x508.jpg` | 20220404081720 | 47580 |
| `uploads/2022/04/cropped-fadinger_2017_web1.jpg` | 20230526141840 | 70644 |
| `uploads/2022/04/DSC_0854-Kopie-scaled.jpg` | 20230526142036 | 729971 |
| `uploads/2022/04/Screenshot-at-Apr-07-14-25-10.png` | 20220502071323 | 3924879 |
| `uploads/2022/05/cropped-Andre-Heller-Pic-credit-Suzy-Stöckl-scaled-1.jpg` | 20230526142002 | 69218 |
| `uploads/2022/05/cropped-HeiFi-2.jpg` | 20230526141903 | 76163 |
| `uploads/2022/05/cropped-IMG_3693.jpg` | 20230526142044 | 69058 |
| `uploads/2022/05/cropped-michaelsturminger05-1.jpg` | 20230526141732 | 95546 |
| `uploads/2022/05/thumbnail.png` | 20230204105141 | 5105996 |
| `uploads/2022/12/Offener-Brief_091222_2.pdf` | 20230130151818 | 433314 |
| `html/index.html` | 20230604081621 | 115636 |
| `html/2021-07-14_bereits-24-000-unterschriften.html` | 20230321165040 | 82388 |
| `html/2021-07-21_neuer-eu-bericht-ueber-rechtstaatlichkeit-beschaemend-fuer-oesterreich.html` | 20230321164511 | 84384 |
| `html/2021-07-26_kein-leiberl-fuer-korruption.html` | 20230321173701 | 84159 |
| `html/2021-07-27_meinungsumfrage-breite-unterstuetzung-fuer-unsere-forderungen.html` | 20230321183348 | 85618 |
| `html/2021-07-27_parteienvergleich-wie-stehen-die-parlamentsparteien-zum-volksbegehren.html` | 20230321174054 | 88987 |
| `html/2021-08-11_antikorruptionsbegehren-kritisiert-orf-wahl-modalitaeten-scharf.html` | 20230321165430 | 83904 |
| `html/2021-09-07_freiwillige-vor.html` | 20230321163345 | 82010 |
| `html/2021-10-01_sarkozy-urteil-antikorruptionsbegehren-fordert-schaerfere-sanktionen-auch-in-oesterreich.html` | 20230321170037 | 84418 |
| `html/2021-10-05_antikorruptionsbegehren-schwere-entgleisung-der-oevp.html` | 20230604063411 | 83942 |
| `html/2021-10-14_pressekonferenz-schallenberg-und-politik-an-taten-messen.html` | 20230321180713 | 89850 |
| `html/2021-10-18_proponentin-christina-jilek-erhaelt-gerhard-hirschmann-preis.html` | 20230321181626 | 83706 |
| `html/2021-10-29_justizministerin-zadic-empfaengt-die-initiatorinnen-des-anti-korruptionsvolksbegehrens.html` | 20230321173537 | 85351 |
| `html/2021-11-27_antikorruptionsbegehren-fordert-rechtsschutzbeauftragte-zum-ruecktritt-auf.html` | 20230321174131 | 85362 |
| `html/2021-12-07_antikorruptionsbegehren-breite-allianz-gegen-machtmissbrauch.html` | 20230321173939 | 88094 |
| `html/2021-12-22_kritik-an-umsetzung-der-eu-whistleblower-richtlinie.html` | 20230321165939 | 82916 |
| `html/2022-01-03_antikorruptionsbegehren-reform-des-korruptionsstrafrechts-ein-wichtiger-schritt.html` | 20230604080947 | 86666 |
| `html/2022-01-11_antikorruptionsbegehren-eintragungswoche-von-2-bis-9-mai-fixiert.html` | 20230321173025 | 82785 |
| `html/2022-01-12_inseratenkorruption-erster-zwischenerfolg-fuer-antikorruptionsbegehren.html` | 20230604064034 | 84662 |
| `html/2022-01-19_antikorruptionsbegehren-bmi-chats-erfordern-rasche-aufklaerung.html` | 20230321183307 | 84244 |
| `html/2022-01-25_antikorruptionsbegehren-korruptionsindex-alarmierender-weckruf.html` | 20230321181341 | 85538 |
| `html/2022-02-01_unruehmliches-jubilaeum-leitung-des-bundesamts-zur-korruptionsbekaempfung-seit-zwei-jahren-nicht-nachbesetzt.html` | 20230604071307 | 86620 |
| `html/2022-03-13_causa-fuchs-pilnacek-volksbegehren-kritisiert-bm-zadic-und-fordert-bundesstaatsanwaltschaft.html` | 20230604062716 | 86315 |
| `html/2022-04-04_öffentlicher-appell-urgenz.html` | 20230321165601 | 86930 |
| `html/2022-04-04_öffentlicher-appell-urgenz__q-fbclid-IwAR09r2dwYKF9RU-QCdIOiYeMLxflQmUuijTyTosr8MhIccCVcyr.html` | 20220406172035 | 82500 |
| `html/2022-04-29_antikorruptionsbegehren-jetzt-klares-zeichen-setzen.html` | 20230321163529 | 87003 |
| `html/2022-05-03_tag-der-pressefreiheit-bund-soll-informationsfreiheitsgesetz-umsetzen.html` | 20230321170306 | 87740 |
| `html/2022-05-06_justitia-in-not-antikorruptionsbegehren-ruft-zur-beteiligung-auf.html` | 20230321172531 | 83635 |
| `html/2022-05-09_antikorruptionsbegehren-das-ist-erst-der-anfang.html` | 20230321180827 | 84690 |
| `html/2022-06-03_jetzt-unterstuetzen-popularbeschwerde-zur-sicherung-der-unabhaengigkeit-des-orf.html` | 20230321165729 | 83965 |
| `html/2022-07-01_parteiengesetz-antikorruptionsbegehren-mahnt-sachlichere-diskussion-ein.html` | 20230604064119 | 85538 |
| `html/2022-07-25_ruf-nach-neuen-wegen-bei-der-postenobjektivierung.html` | 20230604065421 | 84326 |
| `html/2022-09-29_jetzt-heisst-es-dranbleiben.html` | 20230323012057 | 82408 |
| `html/2022-10-20_antikorruptionsbegehren-parteien-jetzt-gefordert.html` | 20230604063729 | 87772 |
| `html/2022-10-20_statement-von-bundespraesident-alexander-van-der-bellen-jetzt-muss-es-endlich-grundlegende-reformen-geben.html` | 20230604081432 | 82813 |
| `html/2022-11-17_antikorruptionsbegehren-orf-entpolitisieren-vfgh-bestellungen-objektivieren.html` | 20230526141116 | 85892 |
| `html/2022-11-24_welt-antikorruptionstag-oesterreich-braucht-einen-neustart-2.html` | 20230604081824 | 83089 |
| `html/2022-12-09_welt-antikorruptionstag-oesterreich-braucht-einen-neustart.html` | 20230604082541 | 88204 |
| `html/2023-01-13_die-rueckkehr-der-justitia-aktion-gegen-korruption-vor-dem-parlament-von-aufstehn.html` | 20230604063644 | 83879 |
| `html/2023-01-16_antikorruptionsbegehren-mahnt-hoeheres-tempo-bei-reformen-ein.html` | 20230604064750 | 86091 |
| `html/2023-01-19_antikorruptionsbegehren-diskurs-ueber-korruptionsstrafrecht-und-generalstaatsanwaltschaft.html` | 20230526141510 | 98094 |
| `html/2023-02-02_antikorruptionsbegehren-trotz-internationalem-absturz-nationale-anti-korruptionsstrategie-und-bak-so-gut-wie-unbekannt.html` | 20230604074039 | 88789 |
| `html/2023-04-19_schliessung-der-website-mit-ende-april-2023.html` | 20230604064406 | 82037 |
| `html/index__q-fbclid-IwAR14TleU42Y1kAoSdUzR2V7C0KfKCD6YysQ2q105nO1e9UPpWod.html` | 20210616063112 | 63806 |
| `html/index__q-fbclid-IwAR1U9pxKET6GaHpIFw9aCmiTjWs1qAl8CbAuHZhEj96N3EtSAmB.html` | 20220124094307 | 75589 |
| `html/index__q-p-0.html` | 20221216223526 | 88435 |
| `html/index__q-post_type-post.html` | 20230604083009 | 89483 |
| `html/index__q-s-09.html` | 20210630204221 | 59677 |
| `html/index__q-s-search_term_string.html` | 20230526140112 | 77696 |
| `html/index__q-utm_medium-raadar-utm_source-raadar.de.html` | 20211010190916 | 68965 |
| `html/author_dwadmin.html` | 20230604065506 | 80458 |
| `html/author_mirjam-wilfing.html` | 20230526140148 | 91711 |
| `html/author_sengl.html` | 20220702193442 | 81516 |
| `html/category_aktuelles.html` | 20230604063948 | 87969 |
| `html/category_aktuelles_page_2.html` | 20230604065956 | 88194 |
| `html/category_aktuelles_page_3.html` | 20230604070320 | 88795 |
| `html/category_aktuelles_page_4.html` | 20230321172247 | 87653 |
| `html/category_aktuelles_page_5.html` | 20230604070954 | 76640 |
| `html/datenschutz.html` | 20230604073820 | 89798 |
| `html/der-inhalt.html` | 20230604062610 | 97666 |
| `html/der-inhalt_anstand-und-integritaet-in-der-politik.html` | 20230321172038 | 84952 |
| `html/der-inhalt_moderne-umfassende-antikorruptions-transparenz-gesetzgebung.html` | 20230321181538 | 88282 |
| `html/der-inhalt_pressefreiheit-medienfoerderung-und-inseratenkorruption.html` | 20230321180324 | 78749 |
| `html/der-inhalt_staerkung-der-rechtsstaatlichkeit-und-damit-des-wirtschaftsstandortes.html` | 20230321184007 | 78731 |
| `html/der-inhalt_staerkung-der-unabhaengigkeit-der-justiz-insbes-der-wksta-sowie-der-ermittlungs-und-kontrollbehoerden.html` | 20230321173742 | 83067 |
| `html/die-proponentinnen.html` | 20230604062247 | 94983 |
| `html/impressum.html` | 20230604065339 | 80848 |
| `html/jetzt-eintragen.html` | 20230604075952 | 117061 |
| `html/kontakt.html` | 20230321172617 | 76231 |
| `html/page_2__q-post_type-post.html` | 20230321174017 | 89421 |
| `html/page_3__q-post_type-post.html` | 20230321163658 | 89479 |
| `html/page_4__q-post_type-post.html` | 20230321175306 | 89126 |
| `html/page_5__q-post_type-post.html` | 20230604063511 | 78077 |
| `html/termine.html` | 20230604075337 | 130142 |
| `html/termine_kategorie_stopptmachtmissbrauch.html` | 20230321175417 | 73030 |
| `html/termine_orte_bezirk-moedling-2.html` | 20230321183506 | 76911 |
| `html/termine_orte_bezirk-st-poelten.html` | 20230321182946 | 76965 |
| `html/termine_orte_bezirksamt-margareten.html` | 20230321163144 | 76920 |
| `html/termine_orte_bundesministerium-fuer-justiz.html` | 20230321164035 | 76931 |
| `html/termine_orte_bundesministerium-fuer-justiz-kleiner-festsaal-museumsstrasse-7-1070-wien.html` | 20230321172658 | 77362 |
| `html/termine_orte_burgenland.html` | 20230321165852 | 76882 |
| `html/termine_orte_burgkino.html` | 20211125223617 | 57329 |
| `html/termine_orte_burgplatz-1-spittal-an-der-drau.html` | 20230321164758 | 76888 |
| `html/termine_orte_daskino.html` | 20230321175638 | 76911 |
| `html/termine_orte_dorotheergasse-6-8-1010-wien.html` | 20230604082504 | 77391 |
| `html/termine_orte_dr-karl-renner-ring-3-1010-wien-oesterreich.html` | 20230604073207 | 77517 |
| `html/termine_orte_dr-karl-renner-ring-3-1017-wien.html` | 20230604064241 | 77415 |
| `html/termine_orte_europahaus.html` | 20230604061809 | 77303 |
| `html/termine_orte_fh-wn.html` | 20230321164415 | 76889 |
| `html/termine_orte_filmcasino.html` | 20230321165339 | 76919 |
| `html/termine_orte_freudplatz-3-6-stock-hoersaal-e603-1020-wien.html` | 20230604063211 | 77529 |
| `html/termine_orte_gaenserndorf-niederoesterreich.html` | 20230321165245 | 77092 |
| `html/termine_orte_graz.html` | 20230321165811 | 76882 |
| `html/termine_orte_hernals-wien.html` | 20230321181823 | 76936 |
| `html/termine_orte_iia-wien.html` | 20230321174241 | 76906 |
| `html/termine_orte_justizpalast.html` | 20230321182823 | 77020 |
| `html/termine_orte_karl-franzens-universitaet-graz.html` | 20230321172446 | 76942 |
| `html/termine_orte_kasematten-in-wr-neustadt.html` | 20230604080032 | 77290 |
| `html/termine_orte_kiz-royal-kino.html` | 20230321171956 | 76945 |
| `html/termine_orte_kulisse.html` | 20230321180640 | 76915 |
| `html/termine_orte_kulisse-wien.html` | 20230321181900 | 76920 |
| `html/termine_orte_leokino.html` | 20230604065916 | 77276 |
| `html/termine_orte_linz.html` | 20230321164708 | 76882 |
| `html/termine_orte_mondsee-oberoesterreich.html` | 20230321164305 | 76912 |
| `html/termine_orte_moviemento-programmkino.html` | 20230321162832 | 76933 |
| `html/termine_orte_neos-lab.html` | 20230321181108 | 76895 |
| `html/termine_orte_niederoesterreich.html` | 20230321181305 | 76984 |
| `html/termine_orte_oberndorf-oberoesterreich.html` | 20230321164850 | 77038 |
| `html/termine_orte_oesterreich.html` | 20230604065715 | 77307 |
| `html/termine_orte_online.html` | 20230604080911 | 77255 |
| `html/termine_orte_online-via-twitter-space.html` | 20230321174316 | 77002 |
| `html/termine_orte_online-via-zoom.html` | 20230321184342 | 76914 |
| `html/termine_orte_palais-noe-1010-wien.html` | 20230604065550 | 77367 |
| `html/termine_orte_presseclub-concordia.html` | 20230321164944 | 76910 |
| `html/termine_orte_renner-institut-tirol.html` | 20230321165644 | 76984 |
| `html/termine_orte_st-virgil-salzburg-bildungs-u-konferenzzentrum.html` | 20230321172738 | 76961 |
| `html/termine_orte_stadtpfarre-korneuburg.html` | 20230321183700 | 76932 |
| `html/termine_orte_suedburgenland.html` | 20230604082428 | 77305 |
| `html/termine_orte_treibhaus-innsbruck.html` | 20230321173619 | 76926 |
| `html/termine_orte_trinkhalle-bad-ischl.html` | 20230321175340 | 76978 |
| `html/termine_orte_tu-graz.html` | 20230321180745 | 76900 |
| `html/termine_orte_verein-mitten-in-hernals.html` | 20230321174511 | 76868 |
| `html/termine_orte_via-zoom.html` | 20230321172122 | 76905 |
| `html/termine_orte_vkb-kundenforum-linz-am-pfarrplatz-12.html` | 20230321182652 | 77086 |
| `html/termine_orte_volkstheater-arthur-schnitzler-platz-1.html` | 20230604063307 | 77279 |
| `html/termine_orte_wien.html` | 20230321175115 | 76898 |
| `html/termine_orte_wien-1010.html` | 20230321171628 | 76905 |
| `html/termine_orte_wien-1120.html` | 20230321174205 | 76915 |
| `html/termine_orte_wien-1160.html` | 20230604072726 | 77275 |
| `html/termine_orte_wien-oesterreich.html` | 20230321183026 | 76984 |
| `html/termine_termin.html` | 20230321184455 | 74153 |
| `html/termine_termin_5-evaluierungsrunde-von-greco.html` | 20230321182511 | 79898 |
| `html/termine_termin_anmeldung-und-registrierung-beim-innenministerium.html` | 20230604063900 | 80565 |
| `html/termine_termin_austauschgespraech-mit-justizministerin-dr-in-alma-zadic-ll-m.html` | 20230604074054 | 81452 |
| `html/termine_termin_buehnentraeume.html` | 20230604071033 | 80619 |
| `html/termine_termin_die-rueckkehr-der-justitia-aktion-gegen-korruption-vor-dem-parlament-von-aufstehn.html` | 20230604062456 | 82396 |
| `html/termine_termin_digitalisierung-versus-moderner-staat-wie-defekt-ist-unsere-demokratie.html` | 20230321163932 | 80719 |
| `html/termine_termin_diskussion-korruption-und-machtmissbrauch-veranstaltet-von-der-ischler-woche.html` | 20230604063557 | 81065 |
| `html/termine_termin_diskussionsabend-rechtsstaat-anti-korruptionsvolksbegehren.html` | 20230604071524 | 81574 |
| `html/termine_termin_diskussionsrunde-zum-thema-inseratenkorruption.html` | 20230604071755 | 81199 |
| `html/termine_termin_diskussionsveranstaltung-der-omas-gegen-rechts-in-graz.html` | 20230604072924 | 80844 |
| `html/termine_termin_diskussionsveranstaltung-justiz-spricht-ueber-korruption-machtmissbrauch-und-gegenstrategien.html` | 20230604061951 | 83162 |
| `html/termine_termin_diskussionsveranstaltung-zur-aktuellen-korruptionsproblematik.html` | 20230321171256 | 80545 |
| `html/termine_termin_eintragungswoche-2-bis-9-mai-2022.html` | 20230604072854 | 81307 |
| `html/termine_termin_erste-unterstuetzungserklaerungen-von-proponentinnenteam-und-unterstuetzerinnenteam.html` | 20230604081705 | 81307 |
| `html/termine_termin_fest-gegen-korruption.html` | 20220502195846 | 77989 |
| `html/termine_termin_geschmiert-geschoben-und-gemauschelt-lachen-gegen-korruption.html` | 20230321180607 | 80939 |
| `html/termine_termin_herbstgespraech.html` | 20230604064449 | 80152 |
| `html/termine_termin_human-rights-talk-auf-kollisionskurs-korruption-versus-menschenrechte.html` | 20230604062948 | 81594 |
| `html/termine_termin_informationsgespraech-mit-omas-gegen-rechts-korruptes-oesterreich.html` | 20230604073232 | 81025 |
| `html/termine_termin_informationsveranstaltung-zum-rechtsstaat-anti-korruptionsvolksbegehren.html` | 20230604081901 | 80979 |
| `html/termine_termin_informationsveranstaltung-zum-rechtsstaat-anti-korruptionsvolksbegehren-2.html` | 20230130153034 | 80609 |
| `html/termine_termin_informationsveranstaltung-zum-rechtsstaat-anti-korruptionsvolksbegehren-3.html` | 20230604083101 | 80932 |
| `html/termine_termin_informationsveranstaltung-zum-rechtsstaat-anti-korruptionsvolksbegehren-an-der-tu-graz.html` | 20230604073113 | 81314 |
| `html/termine_termin_informationsvortrag_htl-noe.html` | 20230604080800 | 80437 |
| `html/termine_termin_kinoabend-graz.html` | 20230604062859 | 80512 |
| `html/termine_termin_kinoabend-klagenfurt.html` | 20230604065139 | 80622 |
| `html/termine_termin_kinoabend-linz.html` | 20230604082052 | 80446 |
| `html/termine_termin_kinoabend-salzburg.html` | 20230604070838 | 80399 |
| `html/termine_termin_kinoabend-salzburg-2.html` | 20230604074010 | 80545 |
| `html/termine_termin_kinoabend-wien.html` | 20230604071444 | 80395 |
| `html/termine_termin_kinoabend-wien-2.html` | 20230604062808 | 80663 |
| `html/termine_termin_kinoabend-wien-kollektiv-korruption-toetet.html` | 20211128171739 | 59403 |
| `html/termine_termin_klimaprotest.html` | 20230604072014 | 79745 |
| `html/termine_termin_konferenzvortrag.html` | 20230604072953 | 80137 |
| `html/termine_termin_konferenzvortrag-2.html` | 20230604065258 | 80179 |
| `html/termine_termin_konferenzvortrag-3.html` | 20230604082014 | 80107 |
| `html/termine_termin_konferenzvortrag-4.html` | 20230604072556 | 80199 |
| `html/termine_termin_konferenzvortrag-5.html` | 20230604063124 | 80807 |
| `html/termine_termin_konferenzvortrag-6.html` | 20230604075835 | 80453 |
| `html/termine_termin_korruptes-oesterreich-wo-wir-stehen-und-was-das-volksbegehren-bringen-kann.html` | 20230604071602 | 82321 |
| `html/termine_termin_korruption-und-machtmissbrauch-wie-verteidigt-die-republik-den-rechtsstaat.html` | 20230604074631 | 81322 |
| `html/termine_termin_korruptionsbekaempfung-aus-rechtlicher-und-wissenschaftlicher-sicht-nationale-und-europaeische-perspektiven.html` | 20230321173311 | 81213 |
| `html/termine_termin_kriminalpolitischer-arbeitskreis-linz.html` | 20230604082238 | 80220 |
| `html/termine_termin_lab-talk-zum-rechtsstaat-antikorruptionsvolksbegehren.html` | 20230604071641 | 80518 |
| `html/termine_termin_lachen-gegen-korruption.html` | 20230604081023 | 81029 |
| `html/termine_termin_lachen-gegen-korruption-2.html` | 20230604074521 | 81348 |
| `html/termine_termin_lachen-gegen-korruption-3.html` | 20230604081358 | 81146 |
| `html/termine_termin_lachen-gegen-korruption-4.html` | 20230604062353 | 81290 |
| `html/termine_termin_lachen-gegen-korruption-5.html` | 20230321170400 | 80563 |
| `html/termine_termin_lachen-gegen-korruption-6.html` | 20230604071718 | 81241 |
| `html/termine_termin_matinee-für-demokratie-für-den-rechtsstaat-gegen-korruption.html` | 20230604071355 | 81996 |
| `html/termine_termin_online-talkrunde-korruption-und-menschenrechte.html` | 20230321173821 | 81716 |
| `html/termine_termin_online-talkrunde-korruption-und-rechtsstaat.html` | 20230321164608 | 81745 |
| `html/termine_termin_online-talkrunde-korruption-und-umwelt.html` | 20230321180110 | 81227 |
| `html/termine_termin_parlamentarische-behandlung-unserer-72-forderungen-im-parlament.html` | 20230604074637 | 82062 |
| `html/termine_termin_pressekonferenz.html` | 20230604082910 | 80466 |
| `html/termine_termin_pressekonferenz-keine-pressefreiheit-ohne-informationsfreiheit.html` | 20230130152827 | 80941 |
| `html/termine_termin_pressekonferenz-korruption-geht-uns-alle-an-das-rechtsstaat-anti-korruptionsvolksbegehren-praesentiert-zum-welt-antikorruptionstag-brei.html` | 20230321170218 | 82927 |
| `html/termine_termin_pressekonferenz-vorstellung-rechtsstaat-antikorruptionsvolksbegehren.html` | 20230604073832 | 80977 |
| `html/termine_termin_pressekonferenz-wie-stehen-die-parlamentsparteien-zum-volksbegehren.html` | 20230604082805 | 81337 |
| `html/termine_termin_pressekonferenz-wir-alle-machen-wirtschaft-das-netzwerk-fuer-zukunftsfaehige-wirtschaftsbildung.html` | 20230604073523 | 81297 |
| `html/termine_termin_reden-ueber-korruption.html` | 20230604063815 | 81198 |
| `html/termine_termin_saubere-haende-stoppt-korruption.html` | 20230604082724 | 81609 |
| `html/termine_termin_sommergespraech.html` | 20230604061647 | 80224 |
| `html/termine_termin_sommergespraech-2.html` | 20230130153558 | 79971 |
| `html/termine_termin_sommergespraech-3.html` | 20230604080348 | 80266 |
| `html/termine_termin_symposion-staatsrecht-2022.html` | 20230321173859 | 80277 |
| `html/termine_termin_veranstaltung.html` | 20230604074900 | 80188 |
| `html/termine_termin_veranstaltung-2.html` | 20230604082203 | 80260 |
| `html/termine_termin_veranstaltung-3.html` | 20230604064159 | 80083 |
| `html/termine_termin_veranstaltung-der-verfassungsgerichtshof-garant-fuer-unsere-demokratie.html` | 20230604070438 | 81127 |
| `html/termine_termin_veranstaltung-publikumsdiskussion-zu-aktuellen-korruptionsproblematiken.html` | 20230604081136 | 81248 |
| `html/termine_termin_veranstaltung-publikumsdiskussion-zur-ausstehenden-umsetzung-der-eu-whistleblower-richtlinie.html` | 20230604071830 | 81790 |
| `html/termine_termin_veranstaltung-zum-anti-korruptionsvolksbegehren-wie-wir-machtmissbrauch-verhindern-koennen.html` | 20230604070359 | 81494 |
| `html/termine_termin_veroeffentlichung-des-corruption-perceptions-index-cpi-2021-von-transparency-international.html` | 20230130144917 | 80634 |
| `html/termine_termin_vorstellung-des-rechtsstaat-anti-korruptionsvolksbegehren.html` | 20230321183932 | 80697 |
| `html/termine_termin_vortrag-ars-akademie.html` | 20230604062126 | 80079 |
| `html/termine_termin_vortrag-fh-wn-exzellenzprogramm.html` | 20230604080227 | 80234 |
| `html/termine_termin_vortrag-institut-der-innenrevisionen.html` | 20230604083148 | 80357 |
| `html/termine_termin_warum-bedarf-es-eines-antikorruptionsvolksbegehrens-in-oesterreich.html` | 20230604070555 | 81255 |
| `html/termine_termin_welt-anti-korruptions-tag-und-ende-der-unterstuetzungserklaerungsphase.html` | 20230604075448 | 81575 |
| `html/termine_termin_welt-anti-korruptionstag.html` | 20230604082314 | 80698 |
| `html/termine_termin_wieso_informationsveranstaltung.html` | 20230604064615 | 80987 |
| `html/testimonials.html` | 20230604063036 | 148484 |
| `html/unterstuetzen.html` | 20230604081746 | 80882 |
| `html/videos.html` | 20230604073411 | 82715 |
| `html/wp-admin_admin-ajax.php__q-action-eventorganiser-posterboard-page-1-query-posts_per_pag.html` | 20230525152923 | 2 |
| `html/wp-content_plugins_wp-youtube-lyte_lyte.html` | 20230526140733 | 1229 |
| `html/2021-07-27_parteienvergleich-wie-stehen-die-parlamentsparteien-zum-volksbegehren__fassung-20210727.html` | 20210727111934 | 66280 |
