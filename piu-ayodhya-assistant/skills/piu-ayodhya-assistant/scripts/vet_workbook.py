#!/usr/bin/env python3
"""Vet an estimate workbook before it is sent.

    python3 vet_workbook.py estimate_v1.xlsx [--no-recalc] [--tol 1]

1. Recalculates the workbook in LibreOffice headless (so cached values are fresh).
2. Reports formula errors (#REF!, #DIV/0!, #VALUE!, #NAME?, #N/A, #NUM!, #NULL!, Err:5xx).
3. Finds header rows with Qty / Rate / Amount columns and checks amount = qty x rate
   row by row; flags amounts typed as numbers instead of formulas.
4. Flags typed numbers in rows whose label says Total / Sub-total / GST / Grand.
5. Lists each sheet's apparent total for cross-checking with the abstract.
Exit code 0 = no problems found, 1 = problems found.
This does not replace the independent recomputation from raw inputs.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

from openpyxl import load_workbook

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from indian_format import inr
except ImportError:  # pragma: no cover
    def inr(v, places=2):
        return f"{v:,.{places}f}"

ERR = re.compile(r"^(#REF!|#DIV/0!|#VALUE!|#NAME\?|#N/A|#NUM!|#NULL!|Err:\d+)")
QTY = re.compile(r"^\s*(qty|quantity|quan\.?|qnty)\b", re.I)
RATE = re.compile(r"^\s*rate\b", re.I)
AMT = re.compile(r"^\s*(amount|amt\.?|cost)\b", re.I)
TOTAL = re.compile(r"\b(total|sub[- ]?total|grand|gst|g\.s\.t)\b", re.I)


def recalc(path):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        print("! LibreOffice not found: values are as last saved by Excel/openpyxl (may be empty).")
        return path
    out = tempfile.mkdtemp(prefix="vet_")
    prof = tempfile.mkdtemp(prefix="lo_prof_")
    cmd = [soffice, f"-env:UserInstallation=file://{prof}", "--headless", "--calc",
           "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", out, path]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    res = os.path.join(out, os.path.basename(path))
    if not os.path.exists(res):
        print("! LibreOffice recalculation failed; using values as saved.")
        return path
    return res


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx")
    ap.add_argument("--no-recalc", action="store_true")
    ap.add_argument("--tol", type=float, default=1.0, help="rupee tolerance for qty x rate")
    a = ap.parse_args()

    calc_path = a.xlsx if a.no_recalc else recalc(a.xlsx)
    wf = load_workbook(a.xlsx, data_only=False)
    wv = load_workbook(calc_path, data_only=True)
    problems = 0

    for ws in wf.worksheets:
        vs = wv[ws.title]
        print(f"\n== Sheet: {ws.title}")
        # 1. errors
        for row in vs.iter_rows():
            for c in row:
                if isinstance(c.value, str) and ERR.match(c.value):
                    print(f"  ERROR {c.coordinate}: {c.value}  formula: {ws[c.coordinate].value}")
                    problems += 1
        # 2. qty/rate/amount header detection
        cols = None
        for row in ws.iter_rows(max_row=min(ws.max_row, 60)):
            q = r = m = None
            for c in row:
                if isinstance(c.value, str):
                    if q is None and QTY.match(c.value):
                        q = c.column
                    elif r is None and RATE.match(c.value):
                        r = c.column
                    elif m is None and AMT.match(c.value):
                        m = c.column
            if q and r and m:
                cols = (row[0].row, q, r, m)
                break
        last_total = None
        if cols:
            hr, q, r, m = cols
            checked = 0
            for i in range(hr + 1, ws.max_row + 1):
                qv, rv, mv = (vs.cell(i, q).value, vs.cell(i, r).value, vs.cell(i, m).value)
                mf = ws.cell(i, m).value
                label = " ".join(str(ws.cell(i, j).value) for j in range(1, m)
                                 if isinstance(ws.cell(i, j).value, str))
                if num(mv) and not (isinstance(mf, str) and mf.startswith("=")):
                    print(f"  TYPED amount {ws.cell(i, m).coordinate} = {mv} (should be a formula)")
                    problems += 1
                if TOTAL.search(label) and num(mv):
                    last_total = (ws.cell(i, m).coordinate, mv, label.strip()[:50])
                    continue
                if num(qv) and num(rv) and num(mv):
                    checked += 1
                    if abs(qv * rv - mv) > a.tol:
                        print(f"  MISMATCH row {i}: qty {qv} x rate {rv} = {qv*rv:.2f} but amount {mv}")
                        problems += 1
            print(f"  qty x rate checked on {checked} rows (header row {hr})")
        # 3. typed numbers in total rows anywhere
        for row in ws.iter_rows():
            label = " ".join(c.value for c in row if isinstance(c.value, str))
            if TOTAL.search(label):
                for c in row:
                    if num(c.value):
                        print(f"  TYPED number in total row {c.coordinate} = {c.value} ({label.strip()[:40]})")
                        problems += 1
        if last_total:
            print(f"  apparent total {last_total[0]} = {inr(last_total[1], 2)}  [{last_total[2]}]")

    print("\nRESULT:", "no problems found" if problems == 0 else f"{problems} problem(s) found")
    sys.exit(0 if problems == 0 else 1)


if __name__ == "__main__":
    main()
