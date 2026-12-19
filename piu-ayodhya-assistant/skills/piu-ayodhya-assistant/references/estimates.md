# Detailed estimates, BOQs and rate analyses

Applies to: Change of Scope estimates, utility shifting estimates, maintenance / periodic renewal estimates, road safety and black spot estimates, risk and cost estimates, toll plaza / wayside works, minor works, and checking estimates submitted by AE/IE, contractor or concessionaire.

## 1. Before building

1. Find the format to follow: the PD's instruction, the earlier estimate of the same project, or the RO/HQ format. Search registers, Drive and mail for it (sources.md). If none, use the structure in Section 2.
2. Collect the inputs and read them: scope (letter, MoM or site inspection note), agreement provisions (Schedule B, C, D; the Change of Scope article; Maintenance Manual), approved drawings, chainage list / KMZ, applicable rate circulars (check the Circulars Register for the latest and whether superseded), SOR in use and its year.
3. Decide the rate basis item by item and write it down before computing (Section 3).

## 2. Workbook structure (openpyxl)

1. `Abstract` – Grand Abstract: S.No., item group / description, amount (formula linked to each detail sheet total), sub-total, GST 18%, total, "say Rs __ crore". Fits one page wide.
2. `General Abstract` / `BOQ` when the format needs it: item no., description, unit, quantity (linked), rate (linked to rate analysis or rate sheet), amount = qty × rate.
3. One detail sheet per item group (Earthwork, Sub-base and base, Bituminous, Concrete, Structures, Drainage, Road furniture, Road markings, Signage, Lighting, Utility, Miscellaneous): chainage-wise rows – from Ch., to Ch., side (LHS/RHS/both), length = (to – from) × 1000 as formula, width, depth / thickness, number, quantity formula, remarks.
4. `Rate Analysis` – one block per item (Section 4), each block's final rate referenced by the BOQ.
5. `Basic Rates` – materials, labour, machinery hire with source (SOR item no. and year, circular no. and date, quotation) and lead charges.
6. Supporting sheets: location list, overlap check (items already in contractor's scope, black spot locations, earlier estimates), quantity derivations, assumptions.

Rules: every amount, total and link is a formula; quantities derived from lengths are formulas; inputs (lengths, widths, rates) are typed once in one place and referenced elsewhere. Thin borders, bold only for headings and totals, no fills, no italics, Times New Roman or Arial 10–11. Set print area, landscape where wide, fit to one page wide, repeat header rows.

## 3. Rate basis, in order of preference

1. Rate fixed by the agreement for that purpose (for example a COS rate method stated in the agreement – quote the clause).
2. NHAI / MoRTH circular rates (budgetary rates, unit cost norms, road furniture/signage rates) for the relevant zone and year, with escalation if the circular provides it.
3. Analysis on the MoRTH Standard Data Book (edition in use – name it) with basic rates from the applicable SOR (UP PWD SOR of the year, or the zone SOR the circular directs), lead charges, overheads and contractor's profit at the percentages given in that Data Book edition.
4. Market rate from at least three quotations or published price lists, for items not covered, with the documents attached.

Write the source against every rate in the form "MoRTH SDB [edition], item [no.] – UP PWD SOR [year] basic rates" or "NHAI circular [no.] dated [date], para [x]", filled from the actual documents. Never write a source that has not been seen; mark it "[source to be confirmed]".

## 4. Rate analysis block (MoRTH SDB pattern)

For each item: item no. and description with MoRTH Specification clause; unit; output basis (for example per 100 cum, per 10 sqm, per hour of machine output).

| Head | Content |
|---|---|
| a) Machinery | machine, hours required = quantity ÷ output per hour, hire rate per hour (from Basic Rates), amount |
| b) Labour | category (mate, skilled, unskilled), number × days or hours, wage rate, amount |
| c) Material | material, quantity per unit with wastage as given in SDB, rate at site (basic + carriage/lead), amount |
| d) Overheads | % on (a+b+c) as per the SDB edition |
| e) Contractor's profit | % on (a+b+c+d) as per the SDB edition |
| Rate per unit | (a+b+c+d+e) ÷ output quantity |

Carriage: compute lead charges for materials from source to site (km × rate per tonne-km or the SOR lead table) in a separate block; show source quarry/plant and distance.

## 5. Common quantity derivations (show every step as a formula)

- Pavement layer volume = length × width × compacted thickness; bituminous tonnage = volume × compacted density (state the density used).
- Prime coat / tack coat area = length × width; quantity = area × application rate (kg/sqm from MoRTH Specifications table) – state the table.
- Road marking area = length × number of lines × line width × marking ratio (continuous 1.0, broken lines by gap pattern from IRC:35) – state the pattern.
- Road studs = length ÷ spacing + 1 per line, per side – state the spacing from the approved drawing / IRC:35.
- Signage: count from the approved signage plan; area by size and shape (IRC:67 sizes for the design speed) – show size used.
- Crash barrier / W-beam / thrie-beam: length per location from the approved list + end treatments counted separately.
- Earthwork: average end area or prismoidal from cross sections (`dxf_tools.py sections` gives areas per chainage).
- Drain: length × section area for excavation; concrete volume from the section; covers/grating count by length ÷ panel length.
- Rounding: round quantities only at the end, to the unit the SOR uses; state the rule.

## 6. GST, totals and presentation

1. Sub-total of the estimate; GST at 18% on the sub-total rounded to the rupee (or as the format requires); estimate total. When there are several estimates, compute GST and round per estimate, then sum.
2. Contingencies, agency charges, supervision charges, labour cess, etc. only when the format or the applicable circular requires them – name the circular.
3. State the total in rupees with Indian grouping and in words, and as "say Rs __ crore" (`scripts/indian_format.py`).

## 7. Checks before sending (mandatory)

1. Recalculate: `python3 scripts/vet_workbook.py estimate_v1.xlsx` (it runs LibreOffice headless, then reports formula errors, typed numbers in amount/total columns, qty × rate mismatches and sheet totals).
2. Independent recomputation: a separate script that reads only the raw inputs (lengths, widths, rates) and recomputes each quantity, amount, sheet total, abstract and GST, and compares with the workbook values to the rupee.
3. Cross-check against the scope: every location in the scope list appears once; no item already in the contractor's scope or another estimate; chainages lie within the project length.
4. Report in the reply: total, "say Rs __ crore", checks passed (or what failed), assumptions, items needing joint site verification.

## 8. Revisions

Save as `_v2`, `_v3`. In the reply give a table: item, previous qty/rate/amount, revised qty/rate/amount, difference, reason; and the previous total vs new total.

## 9. Checking an estimate submitted by AE/IE / contractor

Apply SKILL.md Section 5 item by item, and in addition: re-derive each quantity from the drawings/chainages; trace each rate to its stated source and check the SOR year and circular currency; check arithmetic (vet script on their workbook if Excel, independent recompute if PDF); check GST base and rounding; list deviations with the amount effect, and give the corrected total.
