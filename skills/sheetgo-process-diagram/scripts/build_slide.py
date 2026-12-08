#!/usr/bin/env python3
"""Build a one-slide Sheetgo process diagram (.pptx) from a JSON spec.

Usage:
    python build_slide.py spec.json output.pptx

Spec format: see references/diagram-spec.md
"""
import json
import os
import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.join(HERE, "..", "assets", "icons")

# Slide geometry (16:9, same as the Sheetgo SOW template)
SLIDE_W, SLIDE_H = 9144000, 5143500
IN = 914400
MARGIN_X = int(0.55 * IN)
TOP = int(0.85 * IN)        # space for logo / title
BOTTOM = int(0.35 * IN)

ICON_H = int(0.52 * IN)     # main icon height
OP_H = int(0.30 * IN)       # operation icon height (filter / merge / split / join)
LABEL_W = int(1.25 * IN)
LABEL_H = int(0.34 * IN)

LINE_COLOR = RGBColor(0x3C, 0x40, 0x43)
LABEL_COLOR = RGBColor(0x3C, 0x40, 0x43)
NOTE_COLOR = RGBColor(0x5F, 0x63, 0x68)
LINE_W = Pt(0.75)
FONT = "Arial"

# Aliases so the spec can use natural names
ICON_ALIASES = {
    "sheet": "google_sheets", "sheets": "google_sheets", "gsheet": "google_sheets",
    "form": "sheetgo_form", "forms": "sheetgo_form",
    "folder": "drive_folder", "docs": "google_docs", "doc": "google_docs",
    "email": "gmail", "mail": "gmail", "webhook": "api",
    "filter": "op_filter", "merge": "op_merge", "split": "op_split", "join": "op_join",
    "left_join": "op_join", "lookup": "op_join", "drive": "google_drive",
    "db": "database", "report": "dashboard",
}


def icon_path(name):
    key = ICON_ALIASES.get(name, name)
    path = os.path.join(ICON_DIR, key + ".png")
    if not os.path.exists(path):
        available = sorted(f[:-4] for f in os.listdir(ICON_DIR) if f.endswith(".png"))
        sys.exit(f"Unknown icon '{name}'. Available: {', '.join(available)}")
    return path, key


def add_text(slide, text, left, top, width, height, size, color, bold=False,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Emu(0))
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = FONT
        r.font.color.rgb = color
    return tb


def add_arrowhead(connector):
    ln = connector.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "sm")
    tail.set("len", "sm")


def layout(nodes):
    """Assign x/y centers: columns spread horizontally, rows spread vertically."""
    cols = sorted({n["col"] for n in nodes})
    col_index = {c: i for i, c in enumerate(cols)}
    n_cols = len(cols)
    usable_w = SLIDE_W - 2 * MARGIN_X - LABEL_W
    col_x = {}
    for c in cols:
        i = col_index[c]
        frac = 0.5 if n_cols == 1 else i / (n_cols - 1)
        col_x[c] = MARGIN_X + LABEL_W // 2 + int(frac * usable_w)

    by_col = {}
    for n in nodes:
        by_col.setdefault(n["col"], []).append(n)

    # Vertical grid: each row is a slot holding an icon plus its label.
    # If every node has a "row", rows are global grid positions (fractions allowed),
    # so nodes in different columns line up. Otherwise each column is spread evenly.
    use_grid = all("row" in n for n in nodes)
    if use_grid:
        n_slots = int(max(n["row"] for n in nodes)) + 1
    else:
        n_slots = max(len(v) for v in by_col.values())
    avail = SLIDE_H - TOP - BOTTOM
    slot = avail / n_slots
    body = ICON_H + LABEL_H + int(0.06 * IN)
    pad = max(0, (slot - body) / 2)

    def center_y(r):
        return TOP + int(r * slot + pad + ICON_H / 2)

    for c, items in by_col.items():
        if use_grid:
            for n in items:
                n["_cx"], n["_cy"] = col_x[c], center_y(n["row"])
        else:
            k = len(items)
            offset = (n_slots - k) / 2
            for j, n in enumerate(items):
                n["_cx"], n["_cy"] = col_x[c], center_y(offset + j)
    if slot < body:
        print(f"WARNING: {n_slots} rows do not fit; labels may overlap. "
              "Use fewer rows or split the diagram.", file=sys.stderr)
    return n_cols, n_slots


def build(spec, out_path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = SLIDE_W, SLIDE_H
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank

    # Logo, top right (same spot as the template)
    logo, _ = icon_path("sheetgo_logo")
    slide.shapes.add_picture(logo, 8257901, 133850, width=754125)

    # Optional title / subtitle, top left
    if spec.get("title"):
        add_text(slide, spec["title"], int(0.4 * IN), int(0.2 * IN), int(7.2 * IN),
                 int(0.35 * IN), 16, LABEL_COLOR, bold=True, align=PP_ALIGN.LEFT)
    if spec.get("subtitle"):
        add_text(slide, spec["subtitle"], int(0.4 * IN), int(0.52 * IN), int(7.2 * IN),
                 int(0.3 * IN), 9, NOTE_COLOR, align=PP_ALIGN.LEFT)

    nodes = spec["nodes"]
    ids = [n["id"] for n in nodes]
    if len(ids) != len(set(ids)):
        sys.exit("Duplicate node ids in spec")
    n_cols, max_rows = layout(nodes)
    if max_rows > 6:
        print(f"WARNING: {max_rows} rows; more than 6 gets crowded. "
              "Consider grouping or splitting the diagram.", file=sys.stderr)
    if n_cols > 6:
        print(f"WARNING: {n_cols} columns; more than 6 gets crowded.", file=sys.stderr)

    pics = {}
    for n in nodes:
        path, key = icon_path(n["icon"])
        is_op = key.startswith("op_")
        h = OP_H if is_op else ICON_H
        pic = slide.shapes.add_picture(path, 0, 0, height=h)
        # cap very wide icons (e.g. API) so they don't dominate
        max_w = int(h * 1.15)
        if pic.width > max_w:
            ratio = max_w / pic.width
            pic.width, pic.height = max_w, int(pic.height * ratio)
        pic.left = n["_cx"] - pic.width // 2
        pic.top = n["_cy"] - pic.height // 2
        pic.name = f"node:{n['id']}"
        pics[n["id"]] = pic
        label = n.get("label", "")
        if label:
            size = 7 if is_op else 8
            add_text(slide, label, n["_cx"] - LABEL_W // 2,
                     n["_cy"] + max(pic.height, ICON_H if not is_op else OP_H) // 2 + int(0.06 * IN),
                     LABEL_W, LABEL_H, size, LABEL_COLOR)

    node_by_id = {n["id"]: n for n in nodes}
    for e in spec.get("edges", []):
        if e["from"] not in pics or e["to"] not in pics:
            sys.exit(f"Edge refers to unknown node: {e}")
        a, b = node_by_id[e["from"]], node_by_id[e["to"]]
        pa, pb = pics[e["from"]], pics[e["to"]]
        if b["col"] > a["col"]:
            s_idx, t_idx = 3, 1          # right side -> left side
        elif b["col"] < a["col"]:
            s_idx, t_idx = 1, 3          # backwards (loop back)
        elif b.get("row", 0) > a.get("row", 0) or b["_cy"] > a["_cy"]:
            s_idx, t_idx = 2, 0          # same column, downward
        else:
            s_idx, t_idx = 0, 2
        conn = slide.shapes.add_connector(MSO_CONNECTOR.CURVE, 0, 0, 1, 1)
        conn.begin_connect(pa, s_idx)
        conn.end_connect(pb, t_idx)
        conn.line.color.rgb = LINE_COLOR
        conn.line.width = LINE_W
        if e.get("dashed"):
            conn.line.dash_style = 4  # dash
        if spec.get("arrows", True):
            add_arrowhead(conn)

        mx = (conn.begin_x + conn.end_x) // 2
        my = (conn.begin_y + conn.end_y) // 2
        if e.get("op"):
            path, _ = icon_path(e["op"])
            d = int(OP_H * 0.85)
            bg = slide.shapes.add_shape(MSO_SHAPE.OVAL, mx - d // 2 - int(0.04 * IN),
                                        my - d // 2 - int(0.04 * IN),
                                        d + int(0.08 * IN), d + int(0.08 * IN))
            bg.fill.solid()
            bg.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            bg.line.fill.background()
            op = slide.shapes.add_picture(path, 0, 0, height=d)
            op.left, op.top = mx - op.width // 2, my - op.height // 2
        if e.get("label"):
            dy = int(OP_H * 0.62) if e.get("op") else int(0.05 * IN)
            lb = add_text(slide, e["label"], mx - int(0.48 * IN), my + dy, int(0.96 * IN),
                          int(0.3 * IN), 7, NOTE_COLOR)
            lb.fill.solid()
            lb.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Pictures above connectors so lines meet icon edges cleanly
    tree = slide.shapes._spTree
    for pic in pics.values():
        el = pic._element
        tree.remove(el)
        tree.append(el)

    if spec.get("notes"):
        slide.notes_slide.notes_text_frame.text = spec["notes"]

    prs.save(out_path)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        build(json.load(f), sys.argv[2])
