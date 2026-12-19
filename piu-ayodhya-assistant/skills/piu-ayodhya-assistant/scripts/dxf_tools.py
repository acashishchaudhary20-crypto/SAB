#!/usr/bin/env python3
"""DXF drawing tools for PIU Ayodhya (ezdxf). Units: metres, 1 unit = 1 m.

    python3 dxf_tools.py tcs      spec.json  [-o out.dxf]   typical cross section
    python3 dxf_tools.py strip    spec.json  [-o out.dxf]   schematic plan strip / ROW plan
    python3 dxf_tools.py kml2dxf  file.kmz   [-o out.dxf] [--epsg 32644]
    python3 dxf_tools.py sections levels.csv [-o out.dxf] [--spec spec.json]
    python3 dxf_tools.py render   file.dxf   [-o out.pdf|out.png]
    python3 dxf_tools.py example  tcs|strip  (prints an example spec)

Every drawing gets the standard layers, an A3 border and the NHAI PIU Ayodhya title block
scaled to the drawing scale (model space). Check output with `render` and look at it.
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

import ezdxf
import ezdxf.bbox
from ezdxf.enums import TextEntityAlignment

LAYERS = {
    "C-ROAD-CL": (1, "CENTER"), "C-ROAD-EOP": (7, "CONTINUOUS"), "C-ROAD-SHLD": (8, "CONTINUOUS"),
    "C-ROAD-MEDN": (3, "CONTINUOUS"), "C-ROW": (6, "DASHED"), "C-ROW-PROP": (1, "DASHED"),
    "C-LAND-KHASRA": (30, "CONTINUOUS"), "C-LAND-TEXT": (30, "CONTINUOUS"), "C-STRC": (5, "CONTINUOUS"),
    "C-DRNG": (4, "CONTINUOUS"), "C-UTIL": (40, "DASHED"), "C-SIGN": (2, "CONTINUOUS"),
    "C-MARK": (7, "CONTINUOUS"), "C-PVMT": (7, "CONTINUOUS"), "C-GRND": (32, "CONTINUOUS"),
    "C-FGL": (1, "CONTINUOUS"), "C-DIMS": (3, "CONTINUOUS"), "C-TEXT": (7, "CONTINUOUS"),
    "C-CHAIN": (2, "CONTINUOUS"), "C-HATCH": (9, "CONTINUOUS"), "G-TTLB": (7, "CONTINUOUS"),
}
A3 = (420.0, 297.0)  # mm


def new_doc():
    doc = ezdxf.new("R2013", setup=True)
    doc.units = ezdxf.units.M
    for name, (color, lt) in LAYERS.items():
        if name not in doc.layers:
            doc.layers.add(name, color=color, linetype=lt if lt in doc.linetypes else "CONTINUOUS")
    return doc


def text(msp, s, x, y, h, layer="C-TEXT", align=TextEntityAlignment.LEFT, rot=0):
    t = msp.add_text(str(s), height=h, rotation=rot, dxfattribs={"layer": layer, "style": "OpenSans"})
    t.set_placement((x, y), align=align)
    return t


def title_block(msp, xmin, ymin, scale, info):
    """A3 border with title block; scale = drawing scale denominator (100 for 1:100)."""
    k = scale / 1000.0  # metres per paper mm
    W, H = A3[0] * k, A3[1] * k
    m = 10 * k
    msp.add_lwpolyline([(xmin, ymin), (xmin + W, ymin), (xmin + W, ymin + H), (xmin, ymin + H)],
                       close=True, dxfattribs={"layer": "G-TTLB"})
    msp.add_lwpolyline([(xmin + m, ymin + m), (xmin + W - m, ymin + m), (xmin + W - m, ymin + H - m),
                        (xmin + m, ymin + H - m)], close=True, dxfattribs={"layer": "G-TTLB", "lineweight": 50})
    bw, bh = 170 * k, 52 * k
    bx, by = xmin + W - m - bw, ymin + m
    msp.add_lwpolyline([(bx, by), (bx + bw, by), (bx + bw, by + bh), (bx, by + bh)], close=True,
                       dxfattribs={"layer": "G-TTLB"})
    rows = [
        ("NATIONAL HIGHWAYS AUTHORITY OF INDIA - PIU AYODHYA", 3.5),
        (info.get("project", "[Project / NH no.]"), 3.0),
        (info.get("title", "[Drawing title]"), 3.5),
        (f"Dwg No: {info.get('dwg_no', 'PIU-AYD/[proj]/[type]/[no.]')}   Scale: 1:{scale}   Units: m", 2.5),
        (f"Rev: {info.get('rev', 'R0')}   Date: {info.get('date', '[dd.mm.yyyy]')}", 2.5),
        ("Prepared: Manager (Technical)   Checked: ________   Approved: Project Director", 2.5),
        (info.get("status", "DRAFT - FOR DISCUSSION"), 3.0),
    ]
    yy = by + bh - 6 * k
    for s, h in rows:
        text(msp, s, bx + 3 * k, yy, h * k, "G-TTLB")
        yy -= 7 * k
    notes = info.get("notes", [])
    if notes:
        nx, ny = xmin + m + 4 * k, ymin + m + (6 + 5 * len(notes)) * k
        text(msp, "NOTES:", nx, ny, 2.8 * k, "C-TEXT")
        for i, n in enumerate(notes, 1):
            text(msp, f"{i}. {n}", nx, ny - 5 * k * i, 2.2 * k, "C-TEXT")
    return (xmin + m, ymin + m + bh, xmin + W - m, ymin + H - m)  # free drawing area


def dim(msp, p1, p2, base_y, k):
    d = msp.add_linear_dim(base=(p1[0], base_y), p1=p1, p2=p2, dimstyle="EZDXF",
                           override={"dimlfac": 1.0, "dimtxt": 2.2 * k, "dimasz": 1.8 * k, "dimexe": 1 * k,
                                     "dimexo": 1 * k, "dimdec": 2, "dimgap": 0.8 * k},
                           dxfattribs={"layer": "C-DIMS"})
    d.render()


# ----------------------------------------------------------------- TCS
EX_TCS = {
    "title": "TYPICAL CROSS SECTION - 4 LANE DIVIDED (EMBANKMENT)", "project": "[Project], NH-[ ]",
    "dwg_no": "PIU-AYD/[PROJ]/TCS/01", "scale": 200,
    "elements": [
        {"name": "Earthen shoulder", "width": 1.0, "fall": 3.0, "layer": "C-ROAD-SHLD"},
        {"name": "Paved shoulder", "width": 1.5, "fall": 2.5, "pave": True},
        {"name": "Carriageway", "width": 7.0, "fall": 2.5, "pave": True},
        {"name": "Kerb shyness", "width": 0.25, "fall": 2.5, "pave": True},
        {"name": "Median", "width": 1.5, "fall": 0, "raised": 0.15, "layer": "C-ROAD-MEDN"},
        {"name": "Kerb shyness", "width": 0.25, "fall": -2.5, "pave": True},
        {"name": "Carriageway", "width": 7.0, "fall": -2.5, "pave": True},
        {"name": "Paved shoulder", "width": 1.5, "fall": -2.5, "pave": True},
        {"name": "Earthen shoulder", "width": 1.0, "fall": -3.0, "layer": "C-ROAD-SHLD"},
    ],
    "pavement": [{"name": "BC", "t": 0.04}, {"name": "DBM", "t": 0.10},
                 {"name": "WMM", "t": 0.25}, {"name": "GSB", "t": 0.20}],
    "embankment_height": 2.0, "side_slope": 2.0, "row_left": 30.0, "row_right": 30.0,
    "notes": ["All dimensions in metres.", "Pavement crust as per approved pavement design.",
              "Fall in %: positive rises to the right."],
}


def cmd_tcs(spec, out):
    doc = new_doc(); msp = doc.modelspace()
    els = spec["elements"]; H = float(spec.get("embankment_height", 1.5)); s = float(spec.get("side_slope", 2.0))
    total = sum(e["width"] for e in els)
    k = spec.get("scale", 100) / 1000.0  # m per paper mm
    cl = spec.get("cl_at", total / 2.0)
    x0 = -cl
    # top surface
    pts = [(x0, 0.0)]; y = 0.0; x = x0; segs = []
    for e in els:
        dy = e["width"] * e.get("fall", 0) / 100.0
        rz = e.get("raised", 0)
        if rz:
            pts += [(x, y + rz)]
            segs.append((e, x, y + rz, x + e["width"], y + dy + rz))
            x += e["width"]; y += dy
            pts += [(x, y + rz), (x, y)]
        else:
            segs.append((e, x, y, x + e["width"], y + dy))
            x += e["width"]; y += dy
            pts.append((x, y))
    # shift so that CL top is at H above ground
    ycl = None
    for e, xa, ya, xb, yb in segs:
        if xa <= 0 <= xb:
            ycl = ya + (yb - ya) * (0 - xa) / (xb - xa) if xb > xa else ya
    off = H - (ycl or 0)
    pts = [(px, py + off) for px, py in pts]
    msp.add_lwpolyline(pts, dxfattribs={"layer": "C-FGL", "lineweight": 50})
    # pavement layers
    tot_t = sum(l["t"] for l in spec.get("pavement", []))
    for e, xa, ya, xb, yb in segs:
        if not e.get("pave"):
            continue
        depth = 0.0
        for l in spec.get("pavement", []):
            depth += l["t"]
            msp.add_lwpolyline([(xa, ya + off - depth), (xb, yb + off - depth)], dxfattribs={"layer": "C-PVMT"})
        msp.add_line((xa, ya + off), (xa, ya + off - tot_t), dxfattribs={"layer": "C-PVMT"})
        msp.add_line((xb, yb + off), (xb, yb + off - tot_t), dxfattribs={"layer": "C-PVMT"})
    # side slopes to ground (ground at y=0)
    lx, ly = pts[0]; rx, ry = pts[-1]
    gl, gr = lx - ly * s, rx + ry * s
    msp.add_line((lx, ly), (gl, 0), dxfattribs={"layer": "C-FGL"})
    msp.add_line((rx, ry), (gr, 0), dxfattribs={"layer": "C-FGL"})
    rl, rr = -float(spec.get("row_left", 30)), float(spec.get("row_right", 30))
    msp.add_line((min(rl, gl) - 2, 0), (max(rr, gr) + 2, 0), dxfattribs={"layer": "C-GRND"})
    for xr, lab in ((rl, "ROW"), (rr, "ROW")):
        msp.add_line((xr, -0.5), (xr, H + 2.5), dxfattribs={"layer": "C-ROW"})
        text(msp, lab, xr, H + 2.5 + 3 * k, 2.5 * k, "C-ROW", TextEntityAlignment.BOTTOM_CENTER)
    msp.add_line((0, -0.5), (0, H + 3.0), dxfattribs={"layer": "C-ROAD-CL"})
    text(msp, "CL", 0, H + 3.0 + 3 * k, 3 * k, "C-ROAD-CL", TextEntityAlignment.BOTTOM_CENTER)
    # element dimensions and labels
    for e, xa, ya, xb, yb in segs:
        dim(msp, (xa, ya + off), (xb, yb + off), H + 1.0 + 4 * k, k)
        text(msp, e["name"], (xa + xb) / 2, H + 1.0 + 10 * k, 2 * k, "C-TEXT", TextEntityAlignment.BOTTOM_CENTER, 90 if e["width"] < 2 else 0)
        if e.get("fall"):
            text(msp, f"{abs(e['fall']):g}%", (xa + xb) / 2, (ya + yb) / 2 + off + 1.5 * k, 2 * k,
                 "C-TEXT", TextEntityAlignment.BOTTOM_CENTER)
    dim(msp, (rl, 0), (rr, 0), -1.2, k)
    text(msp, f"{s:g}H:1V", (lx + gl) / 2 - 0.5, ly / 2, 2.2 * k)
    text(msp, f"{s:g}H:1V", (rx + gr) / 2 + 0.5, ry / 2, 2.2 * k)
    # pavement table
    tx, ty = rl, -1.2 - 14 * k
    text(msp, "PAVEMENT COMPOSITION", tx, ty, 3 * k)
    for i, l in enumerate(spec.get("pavement", []), 1):
        text(msp, f"{l['name']}  {l['t']*1000:.0f} mm", tx, ty - 5 * k * i, 2.5 * k)
    text(msp, f"Total crust {tot_t*1000:.0f} mm; embankment height at CL {H:g} m", tx,
         ty - 5 * k * (len(spec.get('pavement', [])) + 1), 2.5 * k)
    _frame(msp, spec, k)
    return _save(doc, out)


def _frame(msp, spec, k):
    ext = ezdxf.bbox.extents(msp)
    W, Hh = A3[0] * k, A3[1] * k
    cx, cy = (ext.extmin.x + ext.extmax.x) / 2, (ext.extmin.y + ext.extmax.y) / 2
    if ext.size.x > W * 0.92 or ext.size.y > Hh * 0.7:
        print(f"! drawing ({ext.size.x:.1f} x {ext.size.y:.1f} m) larger than A3 at 1:{spec.get('scale', 100)};"
              " choose a smaller scale (bigger denominator).")
    # centre the drawing in the free area above the title block (62 mm) and below the top margin
    ymin = min(cy - 174.5 * k, ext.extmin.y - 62 * k) if ext.size.y > 225 * k else cy - 174.5 * k
    title_block(msp, cx - W / 2, ymin, spec.get("scale", 100), spec)


def _save(doc, out):
    doc.saveas(out)
    d2 = ezdxf.readfile(out)
    auditor = d2.audit()
    print(f"saved {out}; audit errors: {len(auditor.errors)}; entities: {len(d2.modelspace())}")
    return out


# ----------------------------------------------------------------- strip
EX_STRIP = {
    "title": "PLAN STRIP SHOWING EXISTING AND PROPOSED ROW", "project": "[Project], NH-[ ]",
    "dwg_no": "PIU-AYD/[PROJ]/ROW/01", "scale": 2000, "ch_from": 12.0, "ch_to": 12.6, "tick": 100,
    "cw_left": 7.5, "cw_right": 7.5, "median": 1.5, "row_left": 15.0, "row_right": 15.0,
    "prop_row_left": 30.0, "prop_row_right": 30.0,
    "items": [{"ch": 12.25, "side": "LHS", "offset": 20, "type": "C-STRC", "label": "Box culvert 1x3x3"},
              {"ch": 12.40, "side": "RHS", "offset": 18, "type": "C-UTIL", "label": "11 kV pole"}],
    "notes": ["Chainages in km; offsets in m from CL.", "Desk drawing from schedule/KMZ; to be verified jointly."],
}


def cmd_strip(spec, out):
    doc = new_doc(); msp = doc.modelspace()
    a, b = spec["ch_from"] * 1000, spec["ch_to"] * 1000
    L = b - a
    def X(ch_km): return ch_km * 1000 - a
    msp.add_line((0, 0), (L, 0), dxfattribs={"layer": "C-ROAD-CL"})
    md = spec.get("median", 0) / 2
    for y, lay in ((md + spec.get("cw_left", 7), "C-ROAD-EOP"), (-(md + spec.get("cw_right", 7)), "C-ROAD-EOP"),
                   (md, "C-ROAD-MEDN"), (-md, "C-ROAD-MEDN"),
                   (spec.get("row_left", 15), "C-ROW"), (-spec.get("row_right", 15), "C-ROW"),
                   (spec.get("prop_row_left", 0), "C-ROW-PROP"), (-spec.get("prop_row_right", 0), "C-ROW-PROP")):
        if y:
            msp.add_line((0, y), (L, y), dxfattribs={"layer": lay})
    k = spec.get("scale", 1000) / 1000.0
    th = 2.5 * k
    tick = spec.get("tick", 100)
    c = math.ceil(a / tick) * tick
    while c <= b + 1e-6:
        x = c - a
        msp.add_line((x, -1.5 * th), (x, 1.5 * th), dxfattribs={"layer": "C-CHAIN"})
        km, m = divmod(int(round(c)), 1000)
        text(msp, f"{km}+{m:03d}", x, -spec.get("prop_row_right", 30) - 3 * th, th, "C-CHAIN",
             TextEntityAlignment.TOP_CENTER, 90)
        c += tick
    for lab, y in (("Existing ROW", spec.get("row_left", 15)), ("Proposed ROW", spec.get("prop_row_left", 0))):
        if y:
            text(msp, lab, 2 * th, y + 0.4 * th, th * 0.8, "C-TEXT")
    for it in spec.get("items", []):
        x = X(it["ch"]); y = it.get("offset", 10) * (1 if it.get("side", "LHS") == "LHS" else -1)
        msp.add_circle((x, y), th * 0.6, dxfattribs={"layer": it.get("type", "C-STRC")})
        text(msp, it.get("label", ""), x + th, y, th * 0.8, it.get("type", "C-STRC"))
    _frame(msp, spec, k)
    return _save(doc, out)


# ----------------------------------------------------------------- KML/KMZ
def _kml_root(path):
    if path.lower().endswith(".kmz"):
        with zipfile.ZipFile(path) as z:
            name = next((n for n in z.namelist() if n.lower().endswith(".kml")), None)
            if not name:
                sys.exit("no .kml inside the KMZ")
            data = z.read(name)
    else:
        with open(path, "rb") as f:
            data = f.read()
    return ET.fromstring(data)


def _coords(s):
    out = []
    for tok in s.split():
        p = tok.split(",")
        if len(p) >= 2:
            out.append((float(p[0]), float(p[1])))
    return out


def cmd_kml2dxf(path, out, epsg=32644, scale=1000):
    from pyproj import Transformer
    tr = Transformer.from_crs("EPSG:4326", f"EPSG:{epsg}", always_xy=True)
    root = _kml_root(path)
    ns = root.tag.split("}")[0] + "}" if root.tag.startswith("{") else ""
    doc = new_doc(); msp = doc.modelspace()
    rows = []

    def walk(node, folder):
        for ch in node:
            tag = ch.tag.replace(ns, "")
            if tag in ("Folder", "Document"):
                nm = ch.find(f"{ns}name")
                walk(ch, nm.text if nm is not None and nm.text else folder)
            elif tag == "Placemark":
                nm = ch.find(f"{ns}name"); name = nm.text if nm is not None and nm.text else ""
                lay = "KML-" + re.sub(r"[^A-Za-z0-9_-]+", "_", folder or "DATA")[:40]
                if lay not in doc.layers:
                    doc.layers.add(lay, color=7)
                for g in ch.iter():
                    gt = g.tag.replace(ns, "")
                    if gt in ("Point", "LineString", "LinearRing"):
                        ce = g.find(f"{ns}coordinates")
                        if ce is None or not ce.text:
                            continue
                        xy = [tr.transform(lon, lat) for lon, lat in _coords(ce.text)]
                        if gt == "Point":
                            msp.add_point(xy[0], dxfattribs={"layer": lay})
                            text(msp, name, xy[0][0] + 1, xy[0][1] + 1, 2.0 * scale / 1000, lay)
                            rows.append((folder, name, "point", 0, 0, *xy[0]))
                        else:
                            closed = gt == "LinearRing"
                            msp.add_lwpolyline(xy, close=closed, dxfattribs={"layer": lay})
                            length = sum(math.dist(xy[i], xy[i + 1]) for i in range(len(xy) - 1))
                            area = 0.0
                            if closed:
                                area = abs(sum(xy[i][0] * xy[i - 1][1] - xy[i - 1][0] * xy[i][1]
                                               for i in range(len(xy)))) / 2
                                cx = sum(p[0] for p in xy) / len(xy); cy = sum(p[1] for p in xy) / len(xy)
                                text(msp, name, cx, cy, 2.0 * scale / 1000, "C-LAND-TEXT",
                                     TextEntityAlignment.MIDDLE_CENTER)
                            rows.append((folder, name, "polygon" if closed else "line",
                                         round(length, 3), round(area, 3), *xy[0]))
    walk(root, "")
    _save(doc, out)
    csv_out = os.path.splitext(out)[0] + "_summary.csv"
    with open(csv_out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["folder", "name", "type", "length_m", "area_sqm", "area_ha", "x_first", "y_first"])
        for r in rows:
            w.writerow([r[0], r[1], r[2], r[3], r[4], round(r[4] / 10000, 4), round(r[5], 3), round(r[6], 3)])
    print(f"{len(rows)} features; summary {csv_out}; CRS EPSG:{epsg} (desk figures - verify by survey)")


# ----------------------------------------------------------------- sections
def _interp(pts, x):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 <= x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1) if x2 != x1 else y1
    return None


def section_areas(ground, design):
    xs = sorted({p[0] for p in ground + design})
    xs = [x for x in xs if max(ground[0][0], design[0][0]) <= x <= min(ground[-1][0], design[-1][0])]
    cut = fill = 0.0
    for x1, x2 in zip(xs, xs[1:]):
        d1 = _interp(design, x1) - _interp(ground, x1)
        d2 = _interp(design, x2) - _interp(ground, x2)
        w = x2 - x1
        if d1 >= 0 and d2 >= 0:
            fill += (d1 + d2) / 2 * w
        elif d1 <= 0 and d2 <= 0:
            cut += -(d1 + d2) / 2 * w
        else:
            xz = w * abs(d1) / (abs(d1) + abs(d2))
            a1, a2 = abs(d1) * xz / 2, abs(d2) * (w - xz) / 2
            if d1 > 0:
                fill += a1; cut += a2
            else:
                cut += a1; fill += a2
    return cut, fill


def cmd_sections(path, out, spec):
    data = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            ch = float(r["chainage"])
            d = data.setdefault(ch, {"g": [], "d": []})
            off = float(r["offset"])
            if r.get("ground", "").strip():
                d["g"].append((off, float(r["ground"])))
            if r.get("design", "").strip():
                d["d"].append((off, float(r["design"])))
    doc = new_doc(); msp = doc.modelspace()
    results = []; col = 0; row = 0
    ncol = int(spec.get("columns", 3)); cw = float(spec.get("cell_w", 80)); chh = float(spec.get("cell_h", 25))
    for ch in sorted(data):
        g = sorted(data[ch]["g"]); d = sorted(data[ch]["d"])
        ox, oy = col * cw, -row * chh
        datum = min(p[1] for p in g + d) - 1.0
        msp.add_lwpolyline([(ox + x, oy + y - datum) for x, y in g], dxfattribs={"layer": "C-GRND"})
        if d:
            msp.add_lwpolyline([(ox + x, oy + y - datum) for x, y in d], dxfattribs={"layer": "C-FGL"})
        cut, fill = section_areas(g, d) if d and g else (0.0, 0.0)
        km = int(ch // 1000) if ch >= 100 else int(ch); m = ch - km * 1000 if ch >= 100 else round((ch - km) * 1000)
        label = f"Ch {km}+{int(round(m)):03d}  Datum {datum:.3f}  Cut {cut:.2f} sqm  Fill {fill:.2f} sqm"
        text(msp, label, ox + g[0][0], oy - 2.0, 0.8, "C-TEXT")
        results.append((ch, cut, fill)); col += 1
        if col == ncol:
            col = 0; row += 1
    _save(doc, out)
    csv_out = os.path.splitext(out)[0] + "_earthwork.csv"
    with open(csv_out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["chainage", "cut_area_sqm", "fill_area_sqm", "dist_m", "cut_vol_cum", "fill_vol_cum"])
        tc = tf = 0.0
        for i, (ch, c, fl) in enumerate(results):
            if i == 0:
                w.writerow([ch, round(c, 3), round(fl, 3), "", "", ""]); continue
            pch, pc, pf = results[i - 1]
            dist = (ch - pch) * (1000 if ch < 100 else 1)
            cv, fv = (pc + c) / 2 * dist, (pf + fl) / 2 * dist
            tc += cv; tf += fv
            w.writerow([ch, round(c, 3), round(fl, 3), round(dist, 3), round(cv, 3), round(fv, 3)])
        w.writerow(["TOTAL", "", "", "", round(tc, 3), round(tf, 3)])
    print(f"{len(results)} sections; earthwork (average end area) {csv_out}: cut {tc:.2f} cum, fill {tf:.2f} cum")


# ----------------------------------------------------------------- render
def cmd_render(path, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import RenderContext, Frontend
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
    doc = ezdxf.readfile(path)
    fig = plt.figure(figsize=(16.54, 11.69))
    ax = fig.add_axes([0, 0, 1, 1])
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=True)
    fig.savefig(out, dpi=200 if out.lower().endswith(".png") else 300)
    print(f"rendered {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["tcs", "strip", "kml2dxf", "sections", "render", "example"])
    ap.add_argument("input")
    ap.add_argument("-o", "--out")
    ap.add_argument("--epsg", type=int, default=32644)
    ap.add_argument("--spec")
    a = ap.parse_args()
    if a.cmd == "example":
        print(json.dumps(EX_TCS if a.input == "tcs" else EX_STRIP, indent=2)); return
    base = os.path.splitext(a.input)[0]
    if a.cmd == "render":
        cmd_render(a.input, a.out or base + ".pdf"); return
    if a.cmd == "kml2dxf":
        cmd_kml2dxf(a.input, a.out or base + ".dxf", a.epsg); return
    if a.cmd == "sections":
        spec = json.load(open(a.spec)) if a.spec else {}
        cmd_sections(a.input, a.out or base + "_sections.dxf", spec); return
    spec = json.load(open(a.input))
    (cmd_tcs if a.cmd == "tcs" else cmd_strip)(spec, a.out or base + ".dxf")


if __name__ == "__main__":
    main()
