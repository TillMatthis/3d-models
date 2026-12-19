# EP-Ständer 70° (BC-1 / K.O. II / Sidekick) — v6 (organischere Rundungen wie beim Referenzmodell, Funktion wie v5)

![Hero Front](renders/01_hero_front.png)

| | | |
|---|---|---|
| ![Rückansicht](renders/02_rear_three_quarter.png) | ![Explosionsansicht](renders/03_exploded_assembly.png) | ![Detail Senkung](renders/04_detail_counterbore.png) |

**Ordner:** `src/` Skripte (`build_staender.py` erzeugt die Teile, `render.py` die Blender-Promo-Renders) · `export/` STEP + STL (v6) · `renders/` Produktbilder und Detailansichten.
Hinweis: Die Skripte enthalten noch absolute Pfade aus der Arbeitsumgebung (`/workspace/ep-stand/...`), die ggf. angepasst werden müssen. Prüf- und Hilfsskripte, die unten unter „Dateien“ erwähnt sind, liegen nicht im Repo.

> **Wichtig – welche Seite der Wange zeigt zum Gerät?**
> **Die flache, durchgehend plane Seite, auf der der senkrechte Sackschlitz für die Strebe offen ist, zeigt zum Gerät (nach innen).**
> Auf der **Außenseite** steht im Fußbereich die **5-mm-Stufe des Fußes** vor (Fuß 13 mm dick, Wange 8 mm). Dort liegt auch die **Senkung der Peg-Löcher** (für die Rastlippe des Pegs).
> Also: plane Seite + Strebenschlitz → Gerät. Fußstufe + Peg-Senkung → außen.
> **Links/rechts nicht vertauschen:** Die rechte Wange hat von außen gesehen den Fuß nach links hinten, die linke Wange gespiegelt. Beide Wangen so aufstellen, dass die beiden Füße nach hinten zeigen und die planen Innenseiten zueinander zeigen. (In Drucklage liegt die plane Innenseite auf dem Bett.)

## Neu in v6

- **Ausschnitt:** obere Innenecke **R10**, die beiden unteren Ecken **R20** (weicher Übergang wie beim Referenzmodell; der Ausschnitt wird dadurch etwas kleiner).
- **Freie Außenecken:** hinteres Fußende oben **R8**, hinteres oberes Knie der Schrägstrebe **R8**; hinteres Fußende unten **R4** (R8 würde in die hintere Gummitasche schneiden). Oberkante (I/O-Ebene s = 240) und Front bleiben bündig, nur Kantenrundung R1.
- **Übergang Fuß → Schrägstrebe** (konkav): **R10**.
- **Kanten, die eine Hand berührt:** **R1**, auch die Ausschnittkanten durch die Dicke (außen, innen und außen an der Fußoberseite). Bettkanten wie bisher 45°-Fase 0,8.
- **Streben** (`strebe` und `strebe_sidekick`): untere Längskanten **R1,5**; Zapfen und Passflächen unverändert.
- Alle Funktionsmaße unverändert aus v5 (Peg-Löcher Ø5,1 / 5,5 × 5,1 auf d = 6,0, Außensenkung, Innenfase, 8-mm-Wangen, Fuß 18 hoch / 13 dick mit +5 außen, Schlitz 7,8 / Boden 3,5, Gummitaschen Ø10,4 × 1,0).
- Bilder: `renders/ansichten_wange.png` (v6), `renders/vergleich_v5_v6.png`. Sicherung v5: `/workspace/ep-stand/staender_v5_backup/`, `/workspace/ep-stand/staender_v5.zip`.

Gebaut mit SolidCraft 0.56.0 (`solidcraft-cli`), v6: 15. Dezember 2026, Europe/Berlin.

## Neu in v5

- **Peg-Löcher Ø5,1** statt Ø4,9 (Langlöcher oben 5,5 × 5,1).
- **Bündige Front:** Alle 4 Peg-Löcher liegen jetzt **6,0 mm** hinter der Frontkante statt 8,0 mm, damit die Wangen bündig mit der BC-1-Front abschließen. Das Frontband bleibt 16,0 mm breit.
- **Senkung auf der Außenseite** (pz = 0, im Druck oben, keine Überhänge) für die Rastlippe des 2L-Technic-/EP-Pegs: **Ø6,6**, 1,8 mm tief; Langlöcher oben 7,0 × 6,6. Von der Innenseite bis zum Senkungsboden bleiben **6,2 mm** für den Rastsitz des Pegs.
- **Innenfase 0,5 × 45°** an allen 4 Peg-Löchern auf der Innenseite (Druckbett): gegen Elefantenfuß und für etwas Luft am Mittelbund des Pegs.
- **Material:** Standard **PLA** (gedruckt und getestet, stabil). **PETG** optional.
- `strebe` und `strebe_sidekick` unverändert aus v4 (Strebe passte mit etwas Druck gut, sitzt fest). Die Sidekick-Strebe bleibt im Paket. BC-1 ist gedruckt und getestet; die Lochlage von Sidekick und K.O. II ist aus der Recherche abgeleitet.

![Peg-Senkung](renders/detail_peg_senkung.png)

Gebaut mit SolidCraft 0.56.0 (`solidcraft-cli`), v5: 10. Dezember 2026, Europe/Berlin. Alle Maße in mm.

Das Gerät steht auf der 240-mm-Kante, 70° gegen die Horizontale, nach hinten geneigt. Die I/O-Kante oben und die Front (Tasten, Drehregler, CD) sind komplett frei. Das Gerät hängt **nur an 8 Pegs**, nichts liegt darunter. Fuß und Strebe liegen **hinter** der Gerätefront.

![Vorschau](renders/vorschau_montage.png)

## Passung: Ergebnis des Coupon-Tests

Till hat den Coupon gedruckt: Schon der **kleinste Sackschlitz (7,8 mm)** nimmt den Zapfen (8,25 mm entspannt) satt von Hand auf. Deshalb gilt final:

| | Maß |
|---|---|
| Schlitz in der Wange `GROOVE_W` | **7,8** |
| Zapfen entspannt | **8,25** (unverändert, wie das getestete Gabelstück) |
| Schlitz im Zapfen | **1,5**, gerade, Grund gerundet R 0,75 |
| Übermaß gesamt | **0,45** (je Federarm 0,225) |

Damit ist genau die getestete Paarung 7,8 / 8,25 nachgebaut. Die Konstante `FORK_INTERF` in `geometry.py` steht dafür auf 0,45 (vorher 0,25).

**Auswirkung auf die Federarme:** Die Arme sind weiterhin 3,4 mm dick ((8,25 − 1,5) / 2). Die Einfederung je Arm steigt von 0,125 auf 0,225 mm (Faktor 1,8). Überschlag mit Balkentheorie (E ≈ 2 GPa, Arm 3,4 mm dick, Eingriffshöhe ca. 13,2 mm, Federlänge 20–24 mm):
- vorher (0,25 Übermaß): ca. 4–6 N Anpresskraft je Arm, Randfaserdehnung 0,11–0,16 %
- **jetzt (0,45 Übermaß): ca. 7–11 N Anpresskraft je Arm, Randfaserdehnung 0,20–0,28 %**

Das ist immer noch weit unter der Streckgrenze von PETG (ca. 3 %), also unkritisch für Bruch. Die Einsteckkraft von oben steigt entsprechend; Till konnte den Coupon von Hand fügen. Über lange Zeit kann PETG unter Dauerlast kriechen, dann lässt die Klemmung etwas nach. In der Höhe hält ohnehin der Schlitzboden.

## Teileliste

| Menge | Teil | Bemerkung |
|---|---|---|
| 1 | Wange rechts `wange_rechts.stl` | 204,2 × 237,0 × 13, ca. 82 g |
| 1 | Wange links `wange_links.stl` | gespiegelt |
| 1 | Strebe `strebe.stl` | 14 × 194,6 × 18, ca. 39 g, für BC-1 / K.O. II (176 breit) |
| (1) | Strebe Sidekick `strebe_sidekick.stl` | nur für den Sidekick (88 breit), 14 × 106,6 × 18, ca. 20 g |
| 8 | EP-Peg (Technic 2L, 16 mm) | gehören zum Gerät bzw. EP-Peg-4er-Pack ×2 |
| 4 | Gummifuß Ø 10 × 2,5 | selbstklebend, in die runden Sacktaschen Ø 10,4 × 1,0 |
| 0 | Schrauben | keine |

Die Coupon-Teile liegen in `test/` und gehören nicht zum finalen Paket.

## Aufbau

- **Wange** (offener Dreiecksrahmen): 16 mm breites Frontband (8 mm dick), plan am Gerät, bündig mit der Gerätefront. Oben schließt das Band bündig mit der I/O-Kante ab (Ebene s = 240). Dahinter geht eine Strebe (14 mm breit) schräg nach hinten unten zum Fuß. Der Fuß (**18 mm hoch**, abgesenkt von 24) reicht 200 mm hinter die Frontebene am Boden. **Der ganze Fuß (z = 0 … 18) ist von x = −200 bis zum vorderen Fußende durchgehend 13 mm dick, ohne Stufen.** Die zusätzlichen 5 mm liegen **außen**: Die Innenseite des Fußes ist dieselbe Ebene wie die Innenseite der Wange (am Gerät, y = ±88), die Außenseite des Fußes liegt bei y = ±101. Das lokale vordere Fußpad innen ist entfernt. Im Fuß sitzt der senkrechte **Sackschlitz** (7,8 breit, Boden 3,5 mm, 10 tief von innen, Außenwand 3 mm).
- **Löcher** (**6,0 mm** hinter der Front, v5), Abstand von der I/O-Kante: **16 und 24 mm als Langloch** (5,5 × 5,1), **216 und 224 mm rund Ø 5,1**. Auf der Außenseite Senkung 1,8 tief (Ø6,6 bzw. 7,0 × 6,6), auf der Innenseite Fase 0,5 × 45°.
- **Strebe**: Körper 14 × 18 mm, oben und unten bündig mit dem Fuß (z = 0 … 18). An beiden Enden ein Zapfen mit geradem Schlitz. Der Zapfen ist unten gekürzt: Unterkante z = 3,65, also 0,15 mm über dem Schlitzboden (3,5). Der Boden ist der vertikale Anschlag.
- **Gummifüße**: 4 Stück (2 je Wange), Ø 10 × 2,5, in **runden Sacktaschen Ø 10,4 × 1,0 tief** in der Fußunterseite (z = 0 nach oben) → 1,5 mm Überstand. Nur sie berühren den Tisch. Die Taschen sitzen mittig in der 13-mm-Dicke, Seitenwände je 1,3 mm, Mitten bei x = −5 (Vorderfuß) und x = −190 (Hinterfuß).
  - **Warum außen:** Nahe dem Vorderfuß liegt das Gerät neben bzw. über dem Fuß (ab z ≈ 6, Seitenansicht-Überlappung). Ein durchgehendes Innenpad würde dort ins Gerät ragen. Außen bleibt die Innenseite plan mit der Wange, also kein Kontakt (Abstand Fuß ↔ Gerät 0,00 mm = bündige Anlage an der Geräteseite, kein Eindringen).
  - **Folge für die Streben:** Die Schultern rücken um 5 mm nach außen (BC-1/K.O. II ±87,7 statt ±82,7; Sidekick ±43,7 statt ±38,7). Die Streben sind dadurch je Seite 5 mm länger: BC-1 194,6 statt 184,6 mm, Sidekick 106,6 statt 96,6 mm. Schlitz, Zapfen (8,25 / Schlitz 1,5), Boden 3,5 und 0,15 Spiel bleiben gleich.
  - **Peg-Loch 224:** Das untere runde Peg-Loch (224 mm von der I/O-Kante) reicht von z = 21,3 bis 26,2. Weil der Fuß jetzt bei z = 18 endet, liegt es **vollständig im 8-mm-Bereich** der Wange, rundum 8 mm Wand. Abstand Fußoberseite (18,0) bis Lochunterkante (21,32): **3,32 mm**.

![Zapfen](renders/detail_gabel.png)

## Druck (Kobra S1)

- **Material:** **PLA** (Standard, getestet und stabil); PETG optional
- **Schichthöhe:** 0,2 mm
- **Wände:** 4
- **Stützen:** keine
- **Wangen:** flach, **Innenseite auf dem Bett** (die Innenseite ist jetzt durchgehend plan; außen steht das Fuß-Pad 5 mm vor, bei Außenseite unten lägen ca. 6 050 mm² der Wange 5 mm über dem Bett). Der Schlitzboden liegt dann oben und ist eine Brücke von 7,8 mm. 204 × 237 mm passt auf 250 × 250 mm.
- **Strebe:** flach, **Oberseite auf dem Bett** (sonst Überhang am Absatz des gekürzten Zapfens).
- Füllung 15–20 % Gyroid, 5 Deck-/Bodenschichten, Düse 0,4, kein Brim (nur Skirt ≤ 3 mm). Keine Lochkompensation im Slicer.
- Geschätzte Massen (68 % Materialanteil): Wange ca. 82 g je Stück, Strebe ca. 39 g, Sidekick-Strebe ca. 20 g. BC-1-Satz ca. 203 g. Druckzeit: Wange 4–5 h je Stück, Strebe 2,5–3 h (Richtwerte).

## Montage

1. **Gummifüße** in die vier runden Sacktaschen der Wangen kleben (Ø 10,4 × 1,0).
2. **Pegs in das Gerät stecken** (8 Stück, je 4 pro Seite, Raster 16 / 24 / 216 / 224 mm von der I/O-Kante).
3. **Wangen auf die Pegs schieben**, bis sie plan am Gerät anliegen. Das Langlochpaar nahe der I/O-Kante (16/24) zuletzt einfädeln.
4. **Strebe von oben** in beide Sackschlitze der Wangen drücken, bis die Zapfen kurz über den Schlitzböden stehen. Die Strebe ist dann oben und unten bündig mit dem Fuß.

Zerlegen in umgekehrter Reihenfolge; die Strebe lässt sich bei montiertem Gerät nach oben herausziehen.

## Standsicherheit (Kippen nach hinten)

Kippkante ist der hintere Gummifuß (x = −195).

| Gerät | Druck auf Höhe 120 mm | 170 mm | 220 mm |
|---|---|---|---|
| BC-1 0,70 kg | 18,8 N | 10,5 N | 7,3 N |
| K.O. II 0,62 kg | 17,0 N | 9,5 N | 6,6 N |
| Sidekick 0,30 kg | 9,7 N | 5,4 N | 3,8 N |

## Prüfungen

| Teil | Maße | Volumen | Netz |
|---|---|---|---|
| Wange v5 (L = R gespiegelt) | 204,18 × 237,00 × 13 | 94 504 mm³ | wasserdicht, 0 offene Kanten, 1 Körper |
| Strebe | 14 × 194,6 × 18 | 45 103 mm³ | wasserdicht, 1 Körper |
| Strebe Sidekick | 14 × 106,6 × 18 | 22 985 mm³ | wasserdicht, 1 Körper |

- Lochabstand im Schnitt (von der I/O-Kante, **6,00 mm hinter der Front**), v5: rechts 224,004 / 215,996 (rund), 24,000 / 16,000 (Langloch); links 224,004 / 216,004, 24,000 / 16,000.
- v5 Peg-Profile (beide Wangen, Schnitte parallel zu den Flächen): Außensenkung pz 0,05–1,75: rund Ø6,59–6,60, Langloch 6,90–6,99 × 6,60; Bohrung pz 1,85–7,5: rund Ø5,09–5,10, Langloch 5,50 × 5,10; Innenfase pz 7,75: rund Ø5,60, Langloch 6,00 × 5,60; an der Innenfläche pz 7,95: rund Ø6,00, Langloch 6,40 × 6,00 → Fase 0,45–0,5 an der Fläche.
- v5 unteres Loch 224: Unterkante der Außensenkung z = 21,16, der Bohrung z = 21,91 → **3,16 mm** über der Fußoberseite (18,0). Fuß-Pad (pz < 0) wird nicht durchbohrt.
- v5 Frontwand vor der Außensenkung: **2,7 mm** (alle 8 Löcher).
- Oberkante bündig: größtes s = 240,0000. Front bündig: min. d = −0,0001.
- Strebe und Fuß: z = 0 … 18, oben und unten bündig.
- Wangenschlitz: Wände bei x = −146,9 und −139,1 → **7,8 breit**; Boden z = 3,5.
- Zapfen: außen 8,25 breit, Schlitz ±0,75 (1,5). Unterkante zwischen z = 3,6 und 3,7 (= 3,65).
- Einsteckweg von oben frei (Überlappung 0,0000 mm² mit Wange und Gerät).
- Montage-Interferenz: nur das gewollte Zapfen-Übermaß, **53,2 mm³ je Seite**, ab z = 3,65 (kleiner als vorher, weil die Eingriffshöhe mit dem 18-mm-Fuß kürzer ist).
- Runde Gummitaschen (Schnitt 0,5 mm über der Unterseite): beide Wangen, beide Füße: rund, Ø 10,400 × 10,400, Mitte x = −5 / −190, Mitte der 13 mm; Tiefe 1,00 (Sackloch, Boden bleibt); Wand außen 1,30, innen 1,30.
- Fußdicke (z ≤ 18) an x = −198 / −190 / −150 / −121 / −100 / −60 / −20 / −5: jeweils 13,0. Außenfläche pz = −5, Innenfläche pz = 8 durchgehend (Ausnahme Strebenschlitz). Oberhalb z = 18: 8 mm.
- Streben: keine Gummiaussparung (Unterseite durchgehend z = 0), unverändert.
- Überhänge > 45°: Streben (Oberseite auf dem Bett): nur die 45°-Fasen (515,9 / 314,1 mm², genau 45°, am Bett beginnend) → keine Stützen. Wangen (Innenseite auf dem Bett): 45°-Fasen der Bettkanten plus ca. 116 mm² waagerechte Decke am äußeren Ende des Sackschlitzes (pz = −2, Brücke über die 7,8 mm Schlitzbreite, wie vorher) und ca. 16 mm² kleine Rundungsflächen → keine Stützen nötig.

## Neu in v4: Fuß/Strebe 18 mm und kleine Rundungen

- **Fußhöhe 24 → 18 mm**, Strebe mit abgesenkt (`STR_T = 18`), weiterhin oben und unten bündig. Fußdicke bleibt durchgehend 13 mm (nach außen).
- **Rundungen** (nur klein, R0,8–1,0, kein R2):
  - Außenkanten, die eine Hand berührt: Verrundung **R0,9** (Wangen-Außenkontur, Oberkante außen, hintere/untere Außenkanten über dem Fuß, Fußoberkante außen, konkave Stufe Fußoberseite → Wangenseite als kleine Hohlkehle R0,9, senkrechte Außenkanten an den Strebenschultern R0,9).
  - Vordere Außenkante der Wange oberhalb des Fußes: R1,0 über ein Schnittwerkzeug (die Kernel-Verrundung scheitert dort).
  - Fenster-Innenecken: R1,0.
  - Kanten auf dem Druckbett (Wange: Innenseite; Strebe: Oberseite): **45°-Fase 0,8** statt Rundung (kein Überhang).
  - Unterkanten (Tischseite): bleiben scharf.
  - Die beiden Profil-Ecken der Oberkante an der I/O-Ebene (s = 240) bleiben scharf, damit die Oberkante bis in die Ecken bündig bleibt.
  - Peg-Löcher, Gummitaschen, Schlitz und Zapfen: nicht verrundet (Passung). Der Schlitzeingang hat die vorhandene 1,2-mm-Einführung, die Zapfenspitze 0,5 mm Fase.
- **Zapfen-Eingriff (Höhe):** Schlitzboden 3,5, Zapfenunterkante 3,65, gerade Schlitzwand bis z = 16,8 (darüber Einführung 1,2), Zapfen-Außenfläche durchgehend 3,65 … 18 → **Eingriff ≈ 13,15 mm** (≥ 10).
- **Schlitz im Zapfen:** gerade 1,5 mm, Grund (tiefster Punkt der Rundung R0,75) 14,75 mm innerhalb der Schulter, also in der Strebe; Schlitzlänge Grund bis Spitze 24,35 mm (beide Streben). `SLIT_ROOT = 14` unverändert.

### Kompromisse bei den Rundungen

- Am Übergang vordere Fußecke / Fußoberseite bleibt an der vorderen Außenkante oberhalb des Fußes ein kurzes Stück (ca. 1 mm) scharf, und an der Stelle, wo die Hohlkehle der Fußoberseite auf die vordere Rundung trifft, sitzt eine kleine Kerbe (siehe Nahaufnahmen). Ursache: Kernel-Verrundung scheitert dort, das Schnittwerkzeug beginnt 1 mm über der Fußoberseite.
- Linke Wange und Montage: Die linke Druck-Wange ist jetzt ein Körper und volumengleich zur rechten (94 665 mm³); beide Wangen in der Montage ebenfalls (94 665 mm³).

### Biegung (Balkenmodell, PETG E = 2,0 GPa)

| | 24 mm | 18 mm |
|---|---|---|
| Fuß 13 mm, Biegung in der Höhe (vertikal) | 14 976 mm⁴ | 6 318 mm⁴ (× 0,42) |
| Fuß 13 mm, seitliche Biegung | 4 394 mm⁴ | 3 296 mm⁴ (× 0,75) |
| Fuß-Durchbiegung unter der Strebe, 20 N | 0,051 mm | 0,120 mm |
| Fuß-Biegespannung, 20 N | 0,56 MPa | 1,00 MPa |
| Strebe (eingespannt, Mittellast 20 N), Durchbiegung | 0,017 mm | 0,041 mm |
| Strebe, Biegespannung | 0,33 MPa | 0,58 MPa |

Die Spannungen liegen weit unter der Streckgrenze von PETG (ca. 50 MPa). Details in `kippkraft.txt`.

## Dateien

- Teile: `wange_rechts`, `wange_links`, `strebe`, `strebe_sidekick` — jeweils `.stl`, `.step`, `.sc`, `.json`
- Montage: `montage_vorschau.sc/.step/.json` (mit Gerätedummy und Pegs)
- Bilder: `renders/vorschau_montage.png` (Montage v4, Pegs dort noch auf d = 8), `renders/seitenansicht_70.png`, `renders/detail_gabel.png`, `renders/detail_gummifuss.png` (Schnitte durch die runden Gummitaschen), `renders/ansichten_wange.png` (beide Wangen aus 6 Richtungen, v6), `renders/vergleich_v5_v6.png` (v5 vs. v6), `renders/detail_peg_senkung.png` (v5: Querschnitt durch Peg-Loch mit Außensenkung und Innenfase)
- v5-Messung: `pegcheck_v5.txt`
- Checkliste: `checklist_v4.txt`, Rundungscheck: `rundungscheck.txt`
- Skripte: `geometry.py`, `pegcheck_v5.py`, `detail_senkung.py`, `build_staender.py`, `rounding.py` (+ `rounding_cheek_template.json`), `biegung.py`, `checklist_v4.py`, `rundungscheck.py`, `check_parts.py`, `kipp.py`, `make_images.py`, `detail_plot.py`, `overhang.py`, `mcp_inspect.py`
- `test/`: Coupon-Teile (Schlitzblock 7,8 / 8,0 / 8,2, Gabelstück) und Coupon-Vorschau
- Sicherungen vorheriger Versionen (nicht im Zip): `/workspace/ep-stand/staender_v4_backup/` (vor v5), `/workspace/ep-stand/staender_v3_backup/`, direkt vor der Umstellung auf runde Gummitaschen: `/workspace/ep-stand/staender_v3final_backup/`, vor dem durchgehenden Außen-Fuß: `/workspace/ep-stand/staender_v3pocket_backup/`, vor Fuß 18 mm und Rundungen: `/workspace/ep-stand/staender_v3_24mm_backup/`

## Offene Punkte

- Klemmkraft ist ca. 1,8-mal so hoch wie beim vorherigen 0,25-Übermaß; Dehnung bleibt gering (< 0,3 %). Kriechen von PETG kann die Klemmung langfristig verringern; in der Höhe hält der Schlitzboden.
- Spiel 0,15 mm zwischen Zapfen und Schlitzboden: die Strebe kann minimal tiefer sitzen als bündig.
- Kippen: Reserve nach hinten 3,8–18,8 N je nach Gerät und Druckpunkt.
- Lochlage von Sidekick und K.O. II ist aus der Recherche abgeleitet, nicht gemessen. BC-1 ist gedruckt und getestet.
- Die v5-Peg-Löcher Ø5,1 mit Senkung sind noch nicht gedruckt getestet; die größere Bohrung ist bewusst nicht knapp gewählt.
