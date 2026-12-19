# HomePod-mini-Deckenhalter v4 – Montageanleitung

Stand: v4 (Oktober 2026). Alle Maße in mm. Die Dateinamen beziehen sich auf `homepod-mount-v4-slicer-stl.zip` bzw. `slicer_v4/`.

![Ansicht von unten](renders_v4/v4_01_view_from_below.png)
![Schnitt](renders_v4/v4_03_section_view_annotated.png)

## 0  Was ist neu in v4 (Kurzfassung)

| | v3.2 | v4 |
|---|---|---|
| Stoffhalterung | offener Schnapp-C-Ring 1,2 × 2,0 | **geschlossener Klemmring ~3 × 6** in einer stirnseitigen Nut, Stoff zwischen Ring und Nut-Außenwand, mit 3–4 Tropfen Sekundenkleber gesichert |
| Stoffnaht | Stoffenden in einen Schlitz gesteckt | **Stumpfstoß auf einen geschlossenen 12-mm-Klebesteg** im Gitter |
| Schablone | A4, 2 Seiten | 1:1 als A4 (2 Seiten mit Passkreuzen), A3, A2, SVG + Maßliste – für 0,6 / 1,0 / 1,4 mm Stoff |
| Verriegelung Ring ↔ Haube | 1,0 mm Tasche, spielbehaftet, dreht leicht zurück | **1,75 mm Tasche** (1,55 mm Stufe) **+ 3 Federzungen mit V-Rastnase** in V-Kerben des Deckenrings: spielfrei vorgespannt, spürbarer Rastpunkt (~1,4 Nm), dreht nicht von selbst auf |
| Verriegelung Käfig ↔ Haube | flache Auflage, 0,35 mm Spiel | **1,75 mm Tasche**, 45°-Kegelauflage (zentriert sich selbst), 0,15 mm Seitenluft |
| Käfig | Ø 110,7, 3 mm Gitter | Ø 117,2 (mit Stoff Ø 119,2), 4 mm tiefes Wabengitter, 15 Spalten |
| Test | – | **Test-Coupon** (untere 10 mm des Käfigs) + 3 Testringe (lockerer / nominal / fester) |

Gleich geblieben: Zylinderform, geschlossene Haube mit Reflektorboden, Platz für Schuko + Brennenstuhl-Adapter + 90°-Adapter, 3 verdeckte Deckenschrauben auf Lochkreis Ø 109 (86er-Variante Ø 116) – **vorhandene Bohrlöcher bleiben gültig**, 15 mm Schallspalt, Touch-Fläche frei nach unten.

**Neu zu drucken sind alle Druckteile** (Ring, Haube, Käfig, Klemmringe). Die alten Teile sind nicht kompatibel (neue Rastkerben im Ring, neue Taschen in der Haube, größerer Käfig).

---

## 1  Teileliste

### Druckteile (PETG)

| Nr. | Datei | Anzahl | Bemerkung |
|---|---|---|---|
| 01 | `v4_01_ceiling_ring.stl` | 1 | Deckenring mit 3 Nocken und 3 V-Kerben |
| 02 | `v4_02_hood_reflector.stl` | 1 | Haube/Reflektor mit 3 Federzungen |
| 03 | `v4_03_cage_hex.stl` | 1 | Käfig (Wabengitter) |
| 04 | `v4_04_clamp_ring_cloth1.0mm_print2x.stl` | 2 (+1 Reserve) | Klemmring für 1,0-mm-Stoff (für 0,6 / 1,4 mm die passende Datei nehmen) |
| 05 | `v4_05_test_coupon_cage_bottom_slice.stl` | 1 | Test-Coupon (untere 10,4 mm des Käfigs) |
| 06 | `v4_06_test_clamp_ring_cloth1.0_looser/nominal/tighter_*.stl` | je 1 | Testringe, Übermaß 0,25 / 0,35 / 0,45 mm |
| – | `variant_frame86x86/v4_frame86_01/02_*.stl` | – | Ring + Haube für 86×86-Rahmen (Käfig und Klemmringe sind gleich) |

### Zukaufteile / Material

- **Bespannstoff** (Lautsprecher-/Akustikstoff, offenmaschig), ca. 400 × 140 mm, 0,6–1,4 mm dick. Stoffdicke vorher messen (Messschieber, leicht zusammendrücken).
- **3 Senkkopfschrauben 4,0–4,5 × 50** (Holz/Spanplatte, Kopf ≤ Ø 9) + 3 Dübel 6 mm (Beton/Ziegel) bzw. Hohlraumdübel (Gipskarton).
- **Sekundenkleber (CA), mittelflüssig oder Gel** – für die Klemmringe (3–4 Punkte je Ring, nur in der Nut).
- **Kleber für die Stoffnaht:** transparenter Kontakt-/Kraftkleber (z. B. Pattex Kraftkleber Transparent) **oder** flexibler Textilkleber. Kein CA auf sichtbaren Stoff – CA kann auf dunklem Stoff weiß ausblühen und macht ihn hart.
- Schuko-Steckdose in der Decke mit Rahmen 80 × 80 (bzw. 86 × 86), Brennenstuhl-USB-Adapter, 90°-USB-C-Winkeladapter, HomePod-mini-Kabel (wie v3).

### Werkzeug

- Rollschneider + Schneidematte, Stahllineal, Kreide oder Trickmarker
- **Plastikkarte** (alte Kunden-/Bankkarte), Ecke rund geschliffen – zum Einstopfen des Stoffs in die Nut
- Messschieber, Cuttermesser, Schleifpapier 240, Wäscheklammern/Clips, Malerkrepp
- Holzklotz oder Gummihammer (Ringe eindrücken), Bohrmaschine + Steinbohrer 6, Schraubendreher
- Drucker für die Schablonen (100 %-Druck)

---

## 2  Drucken (Kurzfassung – Details in `PRINT_NOTES.txt`)

Anycubic Kobra S1, Düse 0,4, PETG, **keine Stützen**. Alle Teile liegen in der Datei bereits in Druckorientierung.

- **Deckenring:** Deckenseite aufs Bett. 0,2 mm, 5 Wände, 6/6 Decken/Böden, 40 % Gyroid, 240–245 °C, Bett 80 °C.
- **Haube:** Reflektorboden aufs Bett. Wie der Ring; **5 Wände** (die 2-mm-Federzungen werden so massiv). Die Federzungen biegen in der Schichtebene – das ist die belastbare Richtung.
- **Käfig:** Sitz (unten) aufs Bett, 0,2 mm, 4 Wände, 5/5, 30 % Gyroid, Lüfter 30 %, Naht „hinten“; Klebesteg (bei +X) nach hinten drehen.
- **Klemmringe + Testringe:** flach, 0,16 mm, 3 Wände, 100 % Füllung, 240 °C. **XY-Kompensation (Loch/Kontur) = 0**, Elefantenfuß-Kompensation 0,1 mm. Ringe immer mit denselben Einstellungen drucken wie die Testringe.
- Überall: trockenes Filament (65 °C, 4–6 h), Elefantenfuß-Kompensation 0,15 mm (Ring/Haube/Käfig).

---

## 3  Test zuerst: Coupon + Testringe (ca. 1 h Druck)

Die Klemmkraft hängt von **einem** Wert ab: dem radialen Übermaß des Rings (`CLAMP_INTERF`). Drucker, Filament und Stoff streuen – deshalb zuerst den Coupon testen.

1. Coupon (05) und die drei Testringe (06) drucken.
2. Einen **Stoffstreifen 30 × 375 mm** schneiden (Fadenlauf wie später).
3. Streifen um den Coupon legen, unten über die Kante in die Nut einschlagen, mit der Plastikkarte an die **Außenwand** der Nut stopfen.
4. **Nominal-Ring** (i 0,35) ansetzen: Fase nach unten (in die Nut), rundherum mit den Daumen andrücken, zuletzt mit dem Holzklotz bündig klopfen.
5. Bewerten:
   - **Richtig:** Der Ring geht mit festem Daumendruck hinein. Am Stoff kräftig ziehen (ca. 2 kg): Er rutscht nicht. Der Ring sitzt bündig und fällt auch ohne Kleber nicht heraus.
   - **Zu locker** (Stoff lässt sich herausziehen, Ring wackelt) → Ring „tighter“ (0,45) testen.
   - **Zu fest** (Ring geht nur mit Gewalt hinein, Außenwand wölbt sich sichtbar, Stoff reißt) → Ring „looser“ (0,25) testen.
6. Den besten Wert für die echten Ringe verwenden. Die Standarddateien sind: 0,6 mm Stoff → 0,20; 1,0 mm → 0,35; 1,4 mm → 0,50. Wenn ein anderer Wert besser war, in `homepod_mount_v4.py` bei `CLAMP_INTERF` eintragen und das Skript laufen lassen (oder den Ring im Slicer radial skalieren: +0,1 mm Übermaß ≙ +0,18 % auf X/Y).

Den Coupon gleich auch zum **Üben des Ring-Ausbaus** nutzen: Ring mit der Kartenkante an der Innenwand heraushebeln (geht ohne Kleber).

---

## 4  Stoff zuschneiden

![Schablone](docs_v4/template_preview.png)

1. Stoffdicke messen und die passende Schablone wählen: `templates/v4_fabric_template_cloth1.0mm_*` (bzw. 0.6 / 1.4).
2. Drucken: **A4 (2 Seiten, Passkreuze)**, **A3 oder A2 (1 Blatt)** oder SVG für Plotter/Schneideplotter. **100 % / „Tatsächliche Größe“**, dann **Prüfmaß 100 mm** (waagrecht) und **50 mm** (senkrecht) nachmessen.
3. A4: Seite 2 an der linken Kante des grün schraffierten Felds abschneiden, auf Seite 1 legen, bis die **grünen Kreuze decken**, mit Krepp fixieren.
4. Schablone auf den Stoff legen. **Fadenlauf:** Maschenreihen bzw. Musterlinie exakt **parallel zur grünen Linie** (= rund um den Zylinder). Mit Krepp fixieren.
5. Entlang der schwarzen Außenlinie mit Rollschneider und Stahllineal schneiden. Kunstfaserstoff: Kanten ggf. kurz mit dem heißen Messer / Feuerzeug versiegeln (vorher an Rest testen).
6. Die Markierkerben (kleine Striche an den Schmalseiten) mit Kreide übertragen: **Nutkante unten / Unterkante Käfig / Oberkante Käfig / Nutkante oben**. „OBEN“ und „UNTEN“ auf der Rückseite markieren.

**Maße für den Zuschnitt mit Lineal** (Höhe von der unteren Stoffkante aus gemessen):

| Stoffdicke | Zuschnitt L × H | Nut unten | Umschlag unten | sichtbar | Umschlag oben | Nut oben | Linien bei |
|---|---|---|---|---|---|---|---|
| 0,6 | **371,1 × 116,8** | 6,6 | 2,8 | 94,0 | 3,5 | 10,0 | 6,6 / 9,4 / 103,4 / 106,9 |
| **1,0** | **372,3 × 118,4** | 6,6 | 3,6 | 94,0 | 4,3 | 10,0 | 6,6 / 10,2 / 104,2 / 108,5 |
| 1,4 | **373,6 × 120,0** | 6,6 | 4,4 | 94,0 | 5,1 | 10,0 | 6,6 / 11,0 / 105,0 / 110,1 |

Länge = Umfang auf Stoffmitte + **1 mm Stoß-Zugabe** (die Enden werden stumpf gestoßen und leicht gegeneinander gedrückt, so entsteht keine Lücke).

---

## 5  Stoff aufziehen

![Klemmung unten](renders_v4/v4_07_fabric_clamp_detail_annotated.png)

Prinzip: Der Stoff läuft außen über den Käfig, um die Kante herum in die Nut und liegt dort an der **Außenwand**. Der geschlossene Klemmring wird in die Nut gedrückt; er liegt an der **Innenwand** an und presst den Stoff gegen die Außenwand.

1. **Käfig vorbereiten:** Druckfäden in den Fenstern entfernen, Nuten mit der Karte ausfahren. Der **Klebesteg** ist der 12 mm breite geschlossene Streifen ohne Fenster.
2. **Trockenprobe:** Stoff um den Käfig legen. Die Linie „Unterkante Käfig“ liegt auf der unteren Außenkante, „Oberkante Käfig“ auf der oberen. Die Stoffenden treffen sich in der **Mitte des Klebestegs**.
3. **Erstes Ende kleben:** Kontaktkleber dünn auf eine Steghälfte (6 mm) und auf die 6-mm-Klebezone des Stoffs (orange auf der Schablone) streichen, ablüften lassen (Herstellerangabe), Stoffende **genau bis zur Stegmitte** auflegen, Linien auf die Kanten ausrichten, andrücken.
4. **Herumwickeln:** Stoff mit leichter, gleichmäßiger Spannung um den Käfig legen, Fadenlauf waagrecht halten (die grauen Spaltenstriche der Schablone helfen). Mit Clips oben und unten fixieren.
5. **Zweites Ende:** Zweite Steghälfte und Stoffende einstreichen, ablüften, Stoffende **stumpf an das erste stoßen** (die 1 mm Zugabe drückt die Kanten leicht zusammen) und andrücken. Ca. 15 min trocknen lassen.
6. **Unten einschlagen:** Käfig auf den Kopf stellen. Stoff um die untere Kante in die **untere Nut** führen und mit der Karte rundum an die Außenwand stopfen. An der Naht beginnen.
7. **Unteren Klemmring einsetzen:** Ring auf die Nut legen, Fase voraus. An einer Stelle ansetzen und **rundum** mit den Daumen eindrücken (nicht gegenüberliegend springen), zum Schluss mit dem Holzklotz bündig zur Unterseite klopfen. Der Stoff darf nicht vor dem Ring herausgeschoben werden – notfalls mit der Karte nachstopfen.
8. **Oben genauso:** Stoff über die 45°-Oberkante in die **obere Nut** führen, an die Außenwand stopfen, oberen Klemmring bis zum **Nutgrund** eindrücken.
9. **Sichern:** Je Ring **3–4 kleine Tropfen CA** in die Fuge zwischen Ring und **Innenwand** setzen (Kanüle/Zahnstocher) – **nicht** auf den sichtbaren Stoff. Nicht mehr – sonst bekommt man den Ring nicht wieder heraus.
10. Abstehende Fäden abschneiden. Stoff mit der Hand glattstreichen.

---

## 6  Deckenmontage (Deckenring)

1. **Strom aus** (Sicherung). Steckdose in der Decke prüfen, Rahmen 80 × 80 (bzw. 86 × 86 → Variante).
2. Die **Bohrschablone** `templates/v3_1_drilling_template_A4.pdf` (86er: `..._frame86.pdf`) mit 100 % drucken, Prüfmaß messen, über den Steckdosenrahmen legen und die 3 Löcher (Lochkreis Ø 109 bzw. Ø 116) ankörnen. **Wer v3.x schon montiert hat: die Löcher passen unverändert.**
3. Bohren (6 mm), Dübel setzen.
4. Brennenstuhl-Adapter in die Steckdose, 90°-USB-C-Winkel und HomePod-Kabel anstecken (wie v3).
5. Deckenring mit der Deckenseite an die Decke, über den Rahmen. **Die Lage der V-Kerben ist egal** (3-fach symmetrisch). Schrauben 4,0–4,5 × 50 festziehen, bis die Senkköpfe bündig sind. PETG nicht überdrehen.

---

## 7  Aufhängen

### 7.1  Käfig an die Haube

![Käfig-Verriegelung](renders_v4/v4_11_unrolled_cage_hood_J_slot.png)
![Käfig-Verriegelung Schnitt](renders_v4/v4_06_lock_cage_hood_section_annotated.png)

1. HomePod-Kabel durch das Loch im Haubenboden führen (von innen nach oben).
2. HomePod mit der Touch-Fläche nach unten in den Käfig legen (Sitz Ø 86).
3. Haube umgedreht halten (oder auflegen). Käfig so drehen, dass die **3 Nocken innen am Käfig** unter den **3 Einführöffnungen** im Haubenzapfen stehen (Öffnungen unten am Zapfen sichtbar).
4. Käfig **1,75 mm hochschieben** bis Anschlag, **25° im Uhrzeigersinn (von unten gesehen)** drehen bis Anschlag, **loslassen**: Der Käfig fällt **1,75 mm** in die Rasttaschen und sitzt spielfrei auf den 45°-Kegelflächen.
5. Prüfen: Käfig lässt sich ohne Anheben nicht zurückdrehen.

### 7.2  Haube an den Deckenring

![Ring-Haube-Verriegelung](renders_v4/v4_10_unrolled_ring_hood_J_slot.png)
![Federzunge](renders_v4/v4_12_spring_detent_plan.png)
![Draufsicht-Schnitt](renders_v4/v4_04_lock_ring_hood_plan_cutaway_annotated.png)
![J-Tasche](renders_v4/v4_05_lock_ring_hood_J_pocket_section_annotated.png)

1. Kabelüberlänge in die Haube legen, USB-C in den Winkeladapter stecken.
2. Haube so halten, dass die **Einführöffnungen** oben am Haubenrand unter den **3 Nocken des Deckenrings** stehen.
3. Haube **gerade hochschieben bis Anschlag** (Restspalt zur Decke ~0,35 mm). Die drei Federzungen innen in der Haube gleiten dabei über die Fase am Ring.
4. Haube **25° im Uhrzeigersinn (von unten gesehen)** drehen. Man spürt die Federzungen auf dem Ring reiben; am Ende **rastet** jede Nase hörbar in ihre V-Kerbe.
5. **Loslassen:** Die Haube fällt **1,75 mm** in die Taschen. Jetzt ist sie doppelt gesichert:
   - Sie müsste erst **1,55 mm angehoben** werden, bevor sie sich drehen kann, **und**
   - die drei Federzungen halten sie mit **~0,8 N Vorspannung je Zunge spielfrei** und verlangen **~1,4 Nm** (≈ 20 N am Haubenrand), um aus der Kerbe zu drehen.
6. Prüfen: Haube rundherum leicht schütteln – sie darf nicht klappern.

---

## 8  Abnehmen

1. Haube mit beiden Händen fassen, **ca. 2 mm nach oben drücken** und gedrückt halten.
2. **25° gegen den Uhrzeigersinn (von unten)** drehen. Am Anfang deutlicher Widerstand (Rastnasen verlassen die Kerben), danach leichtgängig.
3. Haube nach unten abziehen, USB-C abstecken.
4. Käfig von der Haube: Käfig 2 mm in die Haube drücken, 25° gegen den Uhrzeigersinn (von unten) drehen, abziehen.
5. **Stoff tauschen:** Klemmring mit der Kartenkante an der Innenwand aufhebeln (CA-Punkte brechen), Stoff abziehen, Klebereste am Steg mit dem Cutter abschaben.

---

## 9  Fehlerbehebung

| Problem | Ursache / Abhilfe |
|---|---|
| Klemmring geht nicht hinein | Übermaß zu groß für Stoff/Drucker → lockeren Ring (−0,1) drucken; Stoff dicker als gedacht → nächste Ringdatei. Elefantenfuß am Ring entgraten. |
| Stoff rutscht heraus | Ring „tighter“ (+0,1) bzw. Stoff hat in der Nut nicht an der Außenwand gelegen → nachstopfen. |
| Falte an der Naht | Enden nicht mittig auf dem Steg / Zugabe zu groß → 0,5 mm nachschneiden. |
| Haube lässt sich nicht hochschieben | Nocken nicht in den Einführöffnungen; Federzunge hakt an Ringunterkante → Fase am Ring mit Schleifpapier glätten. |
| Haube dreht zu schwer | Rastnasen-Spitze (V) mit 240er Papier 0,2 mm abziehen; trockenes PETG verwenden. |
| Haube klappert | Federzunge beim Druck verschweißt (Schlitz 0,7 mm nicht frei) → Schlitz mit Cutter/0,5-mm-Blech freischneiden. |
| Käfig schief | Käfig nicht ganz in die Tasche gefallen → anheben, nachdrehen, loslassen. |

---

## 10  Technische Daten (80×80, Stoff 1,0 mm)

- Deckenring Ø 123,4 (Ø 128,6 über Nocken), 8 mm hoch, Lochkreis Ø 109, 3 V-Kerben 1,2 tief.
- Haube Ø 135,2 oben / Ø 119,2 unten, sichtbare Höhe 17,3, Abstand zur Decke 2,1 (montiert ~2,3).
- Käfig Ø 117,2 × 94,6, mit Stoff Ø 119,2; Wabengitter 15 Spalten × 3 Reihen, Stege 3,5 mm, 4 mm tief; offene Fläche 65 % (Gitterzone).
- Nuten 3,7 breit, 6,5 tief; Klemmring 6 hoch, ID 106,8, OD 112,7 (1,0 mm Stoff).
- Verriegelungen: Drehweg 25°, Taschentiefe 1,75 mm, Stufe 1,55 mm.
- Federzungen: 3 × (2,0 × 6,8 × 21 mm), Rastnase 90°, Vorspannung 0,3 mm, Auslenkung beim Drehen 1,5 mm, Biegespannung ~19 MPa (PETG ~50 MPa).
- Abhängung: Unterkante Käfig 119,2 unter Decke (mit Stoff), HomePod-Unterseite 136,3 unter Decke; 15 mm Schallspalt.
- 86×86-Variante: Ring Ø 130,4, Haube Ø 142,2, Lochkreis Ø 116, Gesamtabhängung 139,8.
