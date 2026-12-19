#!/usr/bin/env python3
"""Land compensation working (RFCTLARR First Schedule pattern, as applied to NH Act acquisitions).

    python3 land_compensation.py gatas.csv -o compensation_v1.xlsx [--date3a 15.03.2025]
        [--award 20.11.2025] [--possession DD.MM.YYYY] [--solatium 100] [--addl 12]

gatas.csv columns (one row per gata/owner share; blanks = 0):
    village, gata_no, khatedar, area_sqm, rate_per_sqm, factor, structures, trees, other_assets, remarks

Every factor is an INPUT to be taken from the CALA award, the UP G.O. on multiplication factor
and the circle-rate list. Defaults (solatium 100%, additional amount 12% p.a. on market value
from the 3A date to the award or possession date, whichever is earlier) follow Sec 30 of the
RFCTLARR Act 2013 as applied by the 2015 Order - confirm against the Act/award before use.

The workbook is built with formulas (land value, solatium, additional amount, totals), plain
format, and an Inputs block so a change of rate or date flows through. Totals are also printed.
"""
import argparse
import csv
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Border, Font, Side, Alignment

thin = Side(style="thin")
B = Border(left=thin, right=thin, top=thin, bottom=thin)


def d(s):
    return datetime.strptime(s, "%d.%m.%Y") if s else None


def f(x):
    try:
        return float(str(x).replace(",", "")) if str(x).strip() else 0.0
    except ValueError:
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("-o", "--out", default="compensation_v1.xlsx")
    ap.add_argument("--date3a", required=True, help="3A gazette date dd.mm.yyyy")
    ap.add_argument("--award", required=True, help="award date dd.mm.yyyy")
    ap.add_argument("--possession", help="possession date if earlier than award")
    ap.add_argument("--solatium", type=float, default=100.0)
    ap.add_argument("--addl", type=float, default=12.0, help="% per annum on market value")
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.csv, newline="", encoding="utf-8-sig")))
    wb = Workbook(); ws = wb.active; ws.title = "Compensation"
    bold = Font(bold=True)
    ws["A1"] = "LAND COMPENSATION WORKING (working figures - to be reconciled with the CALA award)"; ws["A1"].font = bold
    inputs = [("3A notification date", d(a.date3a)), ("Award date", d(a.award)),
              ("Possession date (if earlier)", d(a.possession)), ("Solatium %", a.solatium),
              ("Additional amount % p.a.", a.addl)]
    for i, (k, v) in enumerate(inputs, 3):
        ws.cell(i, 1, k); c = ws.cell(i, 2, v)
        if isinstance(v, datetime):
            c.number_format = "DD.MM.YYYY"
    ws["A8"] = "Period for additional amount (years)"
    ws["B8"] = "=IF(AND(B5<>\"\",B5<B4),B5,B4)-B3"
    ws["B8"].number_format = "0"
    ws["C8"] = "days"; ws["A9"] = "Period (years)"; ws["B9"] = "=B8/365"; ws["B9"].number_format = "0.0000"

    hdr = ["S.No", "Village", "Gata No", "Khatedar", "Area (sqm)", "Area (ha)", "Rate per sqm", "Factor",
           "Market value of land (Rs)", "Structures", "Trees", "Other assets", "Total before solatium",
           "Solatium", "Additional amount", "Total compensation", "Remarks"]
    h = 11
    for j, t in enumerate(hdr, 1):
        c = ws.cell(h, j, t); c.font = bold; c.border = B; c.alignment = Alignment(wrap_text=True, vertical="center")
    r = h
    for n, row in enumerate(rows, 1):
        r += 1
        vals = [n, row.get("village", ""), row.get("gata_no", ""), row.get("khatedar", ""),
                f(row.get("area_sqm")), f"=E{r}/10000", f(row.get("rate_per_sqm")), f(row.get("factor")) or 1,
                f"=ROUND(E{r}*G{r}*H{r},0)", f(row.get("structures")), f(row.get("trees")),
                f(row.get("other_assets")), f"=I{r}+J{r}+K{r}+L{r}", f"=ROUND(M{r}*$B$6/100,0)",
                f"=ROUND(E{r}*G{r}*$B$7/100*$B$9,0)", f"=M{r}+N{r}+O{r}", row.get("remarks", "")]
        for j, v in enumerate(vals, 1):
            c = ws.cell(r, j, v); c.border = B
            if j in (5, 7, 9, 10, 11, 12, 13, 14, 15, 16):
                c.number_format = "#,##,##0"
            if j == 6:
                c.number_format = "0.0000"
    t = r + 1
    ws.cell(t, 2, "Total").font = bold
    for col in "EFIJKLMNOP":
        c = ws[f"{col}{t}"]; c.value = f"=SUM({col}{h+1}:{col}{r})"; c.font = bold; c.border = B
        c.number_format = "0.0000" if col == "F" else "#,##,##0"
    ws.cell(t + 2, 1, "Note: Additional amount computed on market value of land (area x rate) only; "
            "factor/solatium/period as per inputs. Verify each input against the award and G.O.")
    widths = [5, 14, 9, 20, 11, 9, 11, 7, 15, 12, 11, 11, 15, 14, 14, 16, 18]
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(h, j).column_letter].width = w
    ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{h}:{h}"
    wb.save(a.out)

    # independent recompute for the console
    end = min(x for x in (d(a.award), d(a.possession)) if x)
    yrs = (end - d(a.date3a)).days / 365
    tot = 0
    for row in rows:
        mv = round(f(row.get("area_sqm")) * f(row.get("rate_per_sqm")) * (f(row.get("factor")) or 1))
        before = mv + f(row.get("structures")) + f(row.get("trees")) + f(row.get("other_assets"))
        tot += before + round(before * a.solatium / 100) + round(
            f(row.get("area_sqm")) * f(row.get("rate_per_sqm")) * a.addl / 100 * yrs)
    try:
        from indian_format import inr, say_crore
        print(f"saved {a.out}; {len(rows)} rows; total Rs {inr(tot)} ({say_crore(tot)}); period {yrs:.4f} yr")
    except ImportError:
        print(f"saved {a.out}; {len(rows)} rows; total Rs {tot:,.0f}; period {yrs:.4f} yr")


if __name__ == "__main__":
    main()
