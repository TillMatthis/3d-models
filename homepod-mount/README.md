# HomePod mini – Deckenhalterung · v4 (aktuell)

![Ansicht von unten](renders/v4_01_view_from_below.png)

| | |
|---|---|
| ![Schnitt](renders/v4_03_section_view_annotated.png) | ![Stoffklemmung](renders/v4_07_fabric_clamp_detail_annotated.png) |

Deckenhalterung für einen HomePod mini mit Deckenring, Haube/Reflektor, Hex-Gitter-Käfig mit Lautsprecherstoff und Bajonett-Verriegelung (25°, im Uhrzeigersinn von unten). Gedruckt auf Anycubic Kobra S1, 0,4-mm-Düse, PETG, ohne Stützen.

**Montageanleitung (Deutsch):** [`export/Montageanleitung_v4.pdf`](export/Montageanleitung_v4.pdf) · Druckeinstellungen: [`export/PRINT_NOTES.txt`](export/PRINT_NOTES.txt)

## Kenndaten v4 (aus dem Projekt-README)
- Käfig Ø117,2 mm (mit Stoff Ø119,2) × 94,6 mm, 15 Spalten × 3 Reihen, 74 Fenster
- Haube Ø135,2 / Ø119,2 mm, sichtbar 17,3 mm
- Abhängung: Käfigunterkante 119,2 mm, HomePod-Unterkante 136,3 mm
- Lochkreis der 3 Deckenanker Ø109 mm (Variante 86×86-Rahmen: Ø116 mm, Ring Ø130,4, Haube Ø142,2)
- Stoffklemmung: geschlossene Klemmringe 6 × 2,95 mm in axialen Stirnnuten; Federarme mit Rastnasen in 1,2-mm-V-Kerben

## Klemmring je Stoffdicke
| Stoff | Übermaß | Datei |
|---|---|---|
| 0,6 mm | 0,20 | `v4_04_clamp_ring_cloth0.6mm_print2x.stl` |
| **1,0 mm** (Standard) | **0,35** | `v4_04_clamp_ring_cloth1.0mm_print2x.stl` |
| 1,4 mm | 0,50 | `v4_04_clamp_ring_cloth1.4mm_print2x.stl` |

Zuerst drucken: `v4_05_test_coupon_cage_bottom_slice.stl` + die drei Testringe `v4_06_test_clamp_ring_cloth1.0_*.stl`; bei Bedarf `CLAMP_INTERF` in `src/homepod_mount_v4.py` anpassen.

## Teile (`export/`)
| Datei | Stück |
|---|---|
| `v4_01_ceiling_ring.stl` / `.step` | 1 |
| `v4_02_hood_reflector.stl` (nur Mesh, kein STEP) | 1 |
| `v4_03_cage_hex.stl` | 1 |
| `v4_04_clamp_ring_cloth{0.6,1.0,1.4}mm_print2x.stl` / `.step` | 2 |
| `variant_frame86x86/` – Ring + Haube für 86×86-Rahmen | – |
| `templates/` – Stoffschablonen (A4 gekachelt, A3, A2, SVG 1:1) | – |

Stoffzuschnitt bei 1,0-mm-Stoff: 372,3 × 118,4 mm (0,6 mm → 371,1 × 116,8; 1,4 mm → 373,6 × 120,0).

## Ordner
- `src/` – CadQuery/trimesh-Skripte (`homepod_mount_v4.py` baut auf `homepod_mount_v3_1.py` auf), Prüfung `check_v4.py`, Schablonen, Blender-Renders, Annotationen. Die Skripte erwarten die ursprüngliche Ordnerstruktur (`export_v4/`, `renders_v4/`).
- `export/` – druckfertige STL/STEP, Maß- und Prüfergebnisse (JSON), Montageanleitung
- `renders/` – v4-Renders und Detaildiagramme

Ältere Versionen (v1–v3.2), Slicer-ZIPs und Referenz-Meshes für die Renders sind bewusst nicht im Repo.
