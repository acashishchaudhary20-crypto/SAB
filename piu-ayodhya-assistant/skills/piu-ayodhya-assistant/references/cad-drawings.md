# CAD drawings (DXF for AutoCAD / Civil 3D, with PDF plot)

Drawings are produced as DXF (opens in AutoCAD, Civil 3D, BricsCAD, ZWCAD, QGIS) with ezdxf, plus a PDF/PNG plot for e-office and for checking. Use `scripts/dxf_tools.py` for the standard pieces; write project-specific Python on top of it for anything else.

## 1. Standards for every drawing

1. Units metres, 1 drawing unit = 1 m (state it in the title block). Chainage in km+m format (12+300).
2. Coordinates: real-world UTM WGS84 zone 44N (EPSG:32644) for Ayodhya-region alignments when built from KMZ/GPS; local chainage-offset coordinates for typical drawings. State the system in the notes.
3. Layers (create all, use consistently):
   `C-ROAD-CL` centre line, `C-ROAD-EOP` edge of carriageway, `C-ROAD-SHLD` shoulder, `C-ROAD-MEDN` median, `C-ROW` existing ROW, `C-ROW-PROP` proposed ROW / land acquisition line, `C-LAND-KHASRA` khasra/gata boundaries, `C-LAND-TEXT` khasra numbers and owners, `C-STRC` structures, `C-DRNG` drains, `C-UTIL` utilities (with sub-type in text), `C-SIGN` signs, `C-MARK` markings, `C-PVMT` pavement layers, `C-GRND` existing ground, `C-FGL` finished level, `C-DIMS` dimensions, `C-TEXT` notes, `C-CHAIN` chainage ticks and labels, `C-HATCH` hatches, `G-TTLB` title block and border.
4. Sheet: A3 landscape (420 × 297 mm) by default, A1 for plan-profile; scale chosen so text is 2.5–3.5 mm high on paper. Paper-space layout with the title block, model space at 1:1 metres.
5. Title block: National Highways Authority of India, PIU Ayodhya; project name and NH no.; drawing title; drawing no. (PIU-AYD/[project]/[type]/[no.]); scale; revision and date; Prepared – Manager (Technical); Checked; Approved – Project Director; "DRAFT – FOR DISCUSSION" until told final; source of data (KMZ, survey, agreement schedule) in the notes.
6. Notes block on every sheet: units, coordinate system, data source, codes followed, "all dimensions in metres unless noted", and the desk-figure caveat where quantities or areas are derived from KMZ/schedules.

## 2. Drawing types and how to build them

| Drawing | Inputs | Method |
|---|---|---|
| Typical Cross Section (TCS) | Schedule B / Manual (IRC:SP:84 / SP:87 / SP:73) widths, layer thicknesses from pavement design, camber, slopes, drain, ROW | `dxf_tools.py tcs spec.json` – JSON lists elements left-to-right with widths, cross-fall %, layer thicknesses; draws pavement layers, shoulders, median, side slopes, drain, ROW lines, dimensions and layer table |
| Plan strip / ROW plan / land plan | Chainage range, centre-line geometry (KMZ or coordinates), existing and proposed ROW widths each side, structures list | `dxf_tools.py strip spec.json` for straight schematic strips; for real alignment use `kml2dxf` then offset the centre line for ROW lines |
| Land acquisition plan (LA plan) | KMZ/KML or DGPS coordinates of khasra/gata polygons, 3A/3D schedule (village, gata no., area), alignment | `dxf_tools.py kml2dxf file.kmz` converts polygons/lines to UTM DXF on layers by folder name; then label gata numbers, compute area per polygon and area within proposed ROW (shapely if available), and tabulate village-wise against the 3D schedule |
| Culvert / box / minor bridge GA | Span, height, cushion, skew, wing/return walls, IRC:SP:13 / MoRTH standard drawings | Plan, elevation and section drawn with ezdxf from parameters; dimension everything; give a quantity table (concrete, steel by kg/cum norm stated, excavation) linked to the estimate |
| Signage and marking layout | Approved signage plan, IRC:67 / IRC:35, chainage list | Schematic carriageway strip with signs placed by chainage and side, marking patterns as hatches/lines, legend with sign codes and sizes |
| Junction / access layout | Existing roads, turning radii, IRC:SP:41 / access permission guidelines | Geometry by arcs and offsets; tapers, islands, markings, signs; dimensions |
| Traffic diversion / work-zone plan | IRC:SP:55 zones (advance warning, transition, buffer, work, termination), lengths for the speed | Strip with zone lengths, cones/barricades, signs |
| Utility shifting plan | Existing utility positions (survey/KMZ), proposed corridor, ROW | Existing and proposed lines on separate layers, crossing chainages, table of quantities |
| Longitudinal section / plan-profile | Chainage, existing ground level, proposed FRL, vertical curve data | Profile with exaggerated vertical scale (state it), grid, level table at chainage intervals |
| Cross-section sheets and earthwork | CSV of chainage, offset, existing level, proposed level | `dxf_tools.py sections levels.csv` draws each section and writes cut/fill areas and average-end-area volumes to CSV for the estimate |

## 3. Checking a drawing before sending (mandatory)

1. Re-open the DXF with ezdxf (`ezdxf.readfile`) and run `doc.audit()`; zero errors.
2. Render to PNG/PDF (`dxf_tools.py render file.dxf`) and look at the image: text legible, nothing outside the border, dimensions correct, layers as intended.
3. Cross-check key dimensions and areas against the inputs (widths add up to ROW; polygon areas match the schedule within tolerance and differences are listed).
4. Give the DXF and the PDF; say which data were desk-derived and need survey confirmation.

## 4. Reading drawings he sends

- DXF: read with ezdxf – list layers, texts, dimensions, block attributes, polylines with lengths/areas.
- DWG: cannot be read directly. Ask for DXF (AutoCAD: SAVEAS → DXF) or a PDF, or convert with ODA File Converter on his PC if installed.
- PDF drawings: read text and dimensions from the PDF; scale off only when the scale bar is reliable, and say the figure is scaled.
- KMZ/KML: unzip and parse with Python (`dxf_tools.py kml2dxf` also gives lengths and areas).
- For AutoCAD/Civil 3D command help use the Autodesk Product Help connector.
