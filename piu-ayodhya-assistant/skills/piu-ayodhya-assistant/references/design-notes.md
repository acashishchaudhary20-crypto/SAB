# Design notes and design checks

Applies to: design notes prepared in the office, checking designs submitted by the contractor / concessionaire / design consultant / AE-IE, and technical justification for COS or rectification proposals.

## 1. Governing documents

1. The edition of each code that governs is the one named in the agreement (Schedule D, Manual of Specifications and Standards, "latest edition" clauses) – read it there first. Where the agreement says "latest", use the latest edition in force on the relevant date and name it.
2. Usual references (confirm edition and clause from the copy in hand; mark unverified if not seen):
   - Manuals: IRC:SP:84 (4-lane), IRC:SP:87 (6-lane), IRC:SP:73 (2-lane), IRC:SP:99 (expressways), MoRTH Specifications for Road and Bridge Works.
   - Pavement: IRC:37 (flexible), IRC:58 (rigid), IRC:81 / IRC:115 (overlay / evaluation), IRC:SP:59 (geosynthetics), IRC:120 (recycling).
   - Geometry and safety: IRC:73 / manual geometrics, IRC:38 (horizontal curves), IRC:SP:23 (vertical curves), IRC:SP:41 (at-grade intersections), IRC:67 (signs), IRC:35 (markings), IRC:119 (crash barriers), IRC:SP:55 (work zones), IRC:SP:88 (road safety audit), IRC:99 (traffic calming).
   - Embankment and drainage: IRC:36, IRC:75, IRC:SP:42, IRC:SP:50, IRC:SP:58 (fly ash).
   - Bridges and culverts: IRC:5, IRC:6 (loads), IRC:78 (foundations), IRC:112 (concrete), IRC:SP:13 (small bridges and culverts), IRC:SP:114 (seismic) as applicable.
   - Lighting, toll plaza, wayside amenities: as the Manual / Schedules require.

## 2. Format of a design note

1. Title, project, chainage/structure, revision and date.
2. Purpose and scope (what is designed and why; letter/MoM that asked for it).
3. Design basis: agreement provisions (Schedule B/C/D clauses), codes with editions and clause numbers, design life, design speed, loads/traffic.
4. Input data with source: traffic counts and growth rate, axle load survey/VDF, subgrade CBR (test report no.), soil data, hydrology (catchment, rainfall, HFL), levels, existing pavement condition (BBD/FWD), material properties.
5. Calculations – step by step, every formula written, units shown, code clause against each step. Long calculations go in an Excel annexure with formulas (same rules as estimates) and the note gives the results.
6. Results and comparison with the agreement / code requirement (provided vs required, OK / not OK).
7. Conclusion and recommendation.
8. Assumptions and data still to be confirmed (tests, survey, site verification).
9. References list (documents actually read).

## 3. Standard calculations (verify formula and factors against the code edition in hand)

- Design traffic for flexible pavement (IRC:37 pattern): N = 365 × [(1 + r)^n − 1] / r × A × D × F, where A = initial CVPD in the year of completion (A = P(1 + r)^x from the count year), r growth rate, n design life, D lane distribution factor, F VDF. Express in msa. Take D and default VDF from the code tables when survey data are not available, and say so.
- Pavement composition from the code's design catalogue/IITPAVE analysis for the CBR and msa; check provided thickness vs required, layer by layer.
- Overlay design from deflection/FWD data per IRC:115 or the code named in the agreement.
- Geometry: stopping sight distance for design speed, minimum radius with superelevation and friction factors from the manual, vertical curve lengths for SSD/headlight sight distance, lane/shoulder/median widths vs Schedule.
- Drainage: rational method Q = C × i × A / 360 (Q m³/s, i mm/hr, A ha) for small catchments; drain capacity by Manning's equation Q = (1/n) × A × R^(2/3) × S^(1/2); culvert vent adequacy against design discharge and HFL.
- Embankment: height, side slopes, stability check where high or on soft soil, settlement where relevant.
- Structures: check of submitted design against IRC loadings and the proof-checked drawings; office checks are limited to scope compliance, geometry, loading class, vent/HFL and quantity – structural adequacy rests with the design and proof consultants as the contract provides.
- Road safety: sign placement distances, marking patterns, crash barrier length of need, black spot treatment against the RSA recommendations.

Do the arithmetic in Python or Excel formulas, not by hand, and show the inputs so the figure can be reproduced.

## 4. Checking a design submitted by others

1. List the submission (letter no., date, drawings, calculations, revision).
2. Check item by item against the agreement requirement and the code, in a table: item, requirement (with clause), provided, finding (complies / does not comply / clarification needed).
3. Check input data sources (test reports, surveys) and whether they are current and representative.
4. Recompute key results independently.
5. Output: observations in the format of an AE/IE or PIU letter, or a note, as asked. Where the contract places design responsibility on the contractor and the review on the AE/IE, word the PIU observations accordingly ("the AE/IE may examine…").
