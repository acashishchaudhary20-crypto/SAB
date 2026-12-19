# Land matters

Covers land acquisition under the National Highways Act, 1956, CALA work, compensation and awards, arbitration, payments, possession and hindrance, mutation, Government land transfer, and encroachment under the Control of National Highways (Land and Traffic) Act, 2002.

Section numbers and procedures below are a map for finding the right provision. Before quoting any section, rule, G.O. or circular in a letter or note, read it from the bare Act / gazette / circular (Drive, Circulars Register, Bhoomi Rashi, official gazette) and quote from that text. If it has not been read, mark it unverified.

## 1. The NH Act stages (check against the bare Act)

| Stage | Provision | What to check / produce |
|---|---|---|
| Appointment of Competent Authority (CALA) | Sec 3(a) notification | CALA named for the district/stretch |
| Intention to acquire | Sec 3A | Gazette date and S.O. no., village, gata/khasra numbers, areas; brief description; publication in two local newspapers (one vernacular) |
| Entry for survey | Sec 3B | |
| Objections and hearing | Sec 3C | Objections within the period in the Act from publication; CALA hearing and orders |
| Declaration of acquisition | Sec 3D | Must follow 3A within the period in the Act or 3A lapses – compute the lapse date from the 3A gazette date; land vests in the Central Government free from encumbrances on 3D publication |
| Possession | Sec 3E | Possession after deposit of the amount; CALA notice; use of force only through the District Administration |
| Determination of amount | Sec 3G | CALA award; RFCTLARR Act 2013 First, Second and Third Schedules apply to NH Act acquisitions from 01.01.2015 under the 2015 Order – confirm from the Order and the MoRTH/NHAI circulars on it |
| Arbitration | Sec 3G(5) | Arbitrator appointed by the Central Government (in UP usually the Divisional Commissioner – confirm from the notification); time limits for the reference; challenge under the Arbitration and Conciliation Act |
| Deposit and payment | Sec 3H | Deposit with CALA; disbursement; interest provisions; apportionment disputes |
| LA Act 1894 not to apply | Sec 3J | |

Portals: Bhoomi Rashi (MoRTH LA notifications), UP Bhulekh (khatauni/khasra), the district's circle rate list, CALA's award files.

## 2. Compensation working (`scripts/land_compensation.py`)

Pattern of the RFCTLARR First Schedule as applied by CALA – every factor is an input to be taken from the award, the UP G.O. and the circle rate list, never assumed:

1. Market value of land (Sec 26 of RFCTLARR): higher of the circle rate, the average of the higher half of sale deeds in the vicinity over the preceding years as specified, or consented amount (where applicable) – the CALA states which was adopted.
2. Multiplication factor for rural land by distance from the urban area as notified by the State (UP G.O.); 1 for urban land.
3. Value of assets attached to land: buildings/structures (PWD valuation), trees (forest/horticulture valuation), wells, tube wells, crops.
4. Solatium: 100% of (market value × factor + assets) under Sec 30(1).
5. Additional amount: 12% per annum on the market value from the date of the 3A notification to the date of award or taking possession, whichever is earlier, under Sec 30(3) as applied – confirm the start date applied by the CALA.
6. R&R entitlements under the Second Schedule where applicable (displaced families, subsistence, transportation, etc.) as fixed in the award.

Output: village-wise and gata-wise table (gata no., khatedar, area acquired in ha/sqm, rate, factor, land value, assets, solatium, additional amount, total) with formulas, totals in Indian grouping, and a reconciliation against the CALA award and the amount deposited.

## 3. Typical work and how to do it

- Examining a CALA award / demand: check areas against the 3D schedule, rates against circle rate/sale deeds adopted, factor against the G.O., solatium and additional amount arithmetic, duplication of gata or owners, structures valued twice, assets on land already paid; give a deviation statement with amounts.
- Fund requisition / payment note: area, award no. and date, amount awarded, amount already deposited, balance, interest liability; note in the office-note format with the deposit sought in figures and words.
- Arbitration (3G(5)): parawise reply / written statement for NHAI: facts with notification numbers and dates, basis of the award, sale deed analysis, objections to the claimant's comparables (distance, size, nature of land, date), limitation; no case law in letters unless he asks (advocate's brief may carry it if he asks).
- Challenge of arbitral award: grounds list and timeline from the award receipt date; recommendation note for the competent authority.
- Possession and hindrance: chainage-wise statement of land available vs required (from 3D schedule and CALA possession reports), hindrance list with reason (unpaid, court stay, structure, religious structure, utility), letters to DM/CALA for possession with police assistance; for SAB link it with the hindrance and EOT record.
- Mutation and land records: list of 3D gatas where mutation in favour of NHAI/Government of India is pending in the khatauni; letter to the Tehsildar/SDM.
- Government / Gram Sabha / forest / railway land: transfer or use permission route; forest clearance stage; NOCs.
- Encroachment and access (2002 Act): notice by the Highway Administration, removal, access permission per MoRTH guidelines – check the current guideline in the Circulars Register.
- Court cases on land: chronology, current stage, next date, compliance required, draft counter affidavit paras (facts only from records).

## 4. Land plan drawings

Use `references/cad-drawings.md` (LA plan): khasra polygons from KMZ/DGPS converted to UTM, proposed ROW line, gata numbers and areas, village boundaries, chainage ticks, and a table reconciling drawn area within ROW against the 3D schedule. Areas from KMZ are desk figures – say they need revenue (lekhpal/kanungo) and survey confirmation.

## 5. Honest limits

- Ownership and area are as per revenue records and the 3D schedule; never state ownership from a map alone.
- Amounts are working figures until they match the CALA award; interest and enhancements depend on the order actually passed.
