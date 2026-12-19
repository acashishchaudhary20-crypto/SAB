# PIU Ayodhya Assistant (Claude plugin) – v2.0.0

Claude skill for the Manager (Technical), NHAI PIU Ayodhya. Once enabled on claude.ai it is used automatically for PIU work.

| Area | What it does | Guide |
|---|---|---|
| Letters and office notes | GoI/NHAI office style, Ref: blocks from the registers, signatories | `SKILL.md` |
| Finding anything | Chats, project memory, Dak / Inward-Outward / Circulars registers, Gmail, Outlook, Google Drive/Docs/Sheets, OneDrive/SharePoint, connected PC folders | `references/sources.md` |
| Estimates and rate analysis | MoRTH SDB rate analysis, SOR/circular rates, formula-linked Excel, GST, vetting | `references/estimates.md` |
| CAD drawings | DXF + PDF: TCS, plan strip/ROW plan, LA plan from KMZ, cross sections and earthwork, culvert GA, signage, diversion | `references/cad-drawings.md` |
| Land matters | NH Act 3A–3J, CALA awards, compensation working, arbitration replies, possession/hindrance, mutation, encroachment | `references/land-matters.md` |
| Design notes | IRC/MoRTH design notes and checks: pavement msa, geometry, drainage, structures, road safety | `references/design-notes.md` |
| Contract matters | COS, EOT, damages, IPC, DRB/arbitration, O&M, utility shifting, toll/access, audit, RTI, VIP references, MPR | `references/contract-matters.md` |

Scripts (`skills/piu-ayodhya-assistant/scripts/`, need `pip install openpyxl ezdxf matplotlib pyproj`; LibreOffice for recalculation):

```bash
python3 indian_format.py 16717769                     # 1,67,17,769 + words + say crore
python3 vet_workbook.py estimate_v1.xlsx              # formula errors, typed totals, qty x rate
python3 dxf_tools.py example tcs > tcs.json           # edit widths/layers, then:
python3 dxf_tools.py tcs tcs.json && python3 dxf_tools.py render tcs.dxf
python3 dxf_tools.py kml2dxf alignment.kmz            # UTM 44N DXF + lengths/areas CSV
python3 dxf_tools.py sections levels.csv              # sections + cut/fill (average end area)
python3 land_compensation.py gatas.csv --date3a 15.03.2025 --award 20.11.2025
```

What Claude still cannot reach: phone storage and WhatsApp (save to Drive/OneDrive or upload), PC folders not shared through the Claude desktop app's Remote Control, DWG files (send DXF/PDF), and chats inside a different claude.ai project than the one you are asking from.

Install: claude.ai → Customize → Plugins/Skills → upload `piu-ayodhya-assistant-v2.zip` (it replaces the earlier version of the same name).
