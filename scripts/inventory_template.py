#!/usr/bin/env python3
"""Inventaris template .pptx -> manifest JSON (slidestopslop.manifest/1).

Membaca satu template presentasi (mis. Slidesgo) dan menulis "peta" yang
dipakai mesin clone-and-fill:

- ukuran slide, warna dan font tema, font yang benar-benar dipakai;
- sidik struktur untuk mengenali template yang diunggah ulang;
- per slide: peran (sampul, daftar isi, kolom, proses, ...), aksi
  (use / drop / keep_last), slot teks dan gambar beserta kapasitasnya,
  serta "item" berulang (kolom/kartu) yang bisa dibuang bila isi lebih sedikit;
- hash teks contoh untuk mendeteksi sisa teks template di hasil akhir.

Teks contoh template TIDAK disalin ke manifest; yang disimpan hanya hash
dan panjangnya.

Hasil klasifikasi otomatis bisa dikoreksi lewat file override
(lihat --overrides). Override diterapkan setiap kali manifest dibuat ulang,
jadi koreksi manual tidak hilang.

Contoh:
    python3 scripts/inventory_template.py template.pptx \\
        --code AKD-001 --name "Business Administration School Center" \\
        --source Slidesgo --overrides catalog/overrides/AKD-001.json \\
        -o catalog/manifests/AKD-001.json --summary
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

SCHEMA = "slidestopslop.manifest/1"
EMU_PER_IN = 914400
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
A = "{%s}" % NS["a"]
P = "{%s}" % NS["p"]

DEFAULT_FONT_PT = 18.0
DEFAULT_INSET_LR = 91440 / EMU_PER_IN  # 0.1"
DEFAULT_INSET_TB = 45720 / EMU_PER_IN  # 0.05"

# Lebar rata-rata karakter terhadap ukuran font, untuk huruf sans-serif.
# Dikalibrasi dari render: teks isi ~0.51 em, judul besar ~0.56 em per karakter.
CHAR_W_REGULAR = 0.52
CHAR_W_BOLD = 0.56
CHAR_W_CAPS = 0.66

SYSTEM_FONTS = {
    "arial", "arial black", "calibri", "calibri light", "cambria", "candara",
    "consolas", "constantia", "corbel", "courier new", "georgia", "helvetica",
    "segoe ui", "tahoma", "times new roman", "trebuchet ms", "verdana",
}

# Pola teks slide non-konten (instruksi, resource, paket ikon) di template gratis.
DROP_PATTERNS = [
    r"contents of this template",
    r"instructions for use",
    r"fonts? (&|and) colors used",
    r"alternative resources",
    r"did you like the resources",
    r"create your story with our illustrated concepts",
    r"use our editable graphic resources",
    r"editable graphic resources",
    r"you can resize these icons",
    r"\bicons?\b.*\bicons?\b",
    r"^\s*[\w&\s]+ icons\s*$",
    r"infographic resources",
]
THANKS_PATTERNS = [r"\bthanks\b", r"thank you", r"keep this slide for attribution"]
INSTRUCTION_PATTERNS = [
    r"keep this slide for attribution",
    r"follow the link in the graph",
    r"you can delete this slide",
    r"replace the image",
]
CHART_HINT = r"follow the link in the graph"


# ---------------------------------------------------------------- utilitas

def emu_in(v) -> float:
    return round((v or 0) / EMU_PER_IN, 3)


def norm_text(t: str) -> str:
    t = t.replace("’", "'").replace("‘", "'")
    t = t.replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", t).strip().lower()


def text_hash(t: str) -> str:
    return hashlib.sha1(norm_text(t).encode("utf-8")).hexdigest()[:12]


def word_count(t: str) -> int:
    return len(re.findall(r"\w+", t))


def matches_any(text: str, patterns) -> bool:
    n = norm_text(text)
    return any(re.search(p, n, flags=re.M) for p in patterns)


# ---------------------------------------------------------------- geometri

class Box:
    __slots__ = ("x", "y", "w", "h")

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def as_list(self):
        return [round(self.x, 3), round(self.y, 3), round(self.w, 3), round(self.h, 3)]


def identity(b: Box) -> Box:
    return b


def group_transform(grp, parent_tf):
    """Fungsi pemetaan koordinat anak grup ke koordinat slide."""
    xfrm = grp._element.find(f"{P}grpSpPr/{A}xfrm")
    if xfrm is None:
        return parent_tf
    off, ext = xfrm.find(f"{A}off"), xfrm.find(f"{A}ext")
    choff, chext = xfrm.find(f"{A}chOff"), xfrm.find(f"{A}chExt")
    if off is None or ext is None or choff is None or chext is None:
        return parent_tf
    ox, oy = int(off.get("x")), int(off.get("y"))
    ex, ey = int(ext.get("cx")), int(ext.get("cy"))
    cox, coy = int(choff.get("x")), int(choff.get("y"))
    cex, cey = int(chext.get("cx")) or 1, int(chext.get("cy")) or 1
    sx, sy = ex / cex, ey / cey
    eox, eoy = ox / EMU_PER_IN, oy / EMU_PER_IN
    ecx, ecy = cox / EMU_PER_IN, coy / EMU_PER_IN

    def tf(b: Box) -> Box:
        return parent_tf(Box(eox + (b.x - ecx) * sx, eoy + (b.y - ecy) * sy, b.w * sx, b.h * sy))

    return tf


def raw_box(shape) -> Box:
    return Box(emu_in(shape.left), emu_in(shape.top), emu_in(shape.width), emu_in(shape.height))


def walk(shapes, tf=identity, top=None, path=()):
    """Menghasilkan (shape, box_absolut, id_top_level, path_id) untuk semua shape."""
    for sh in shapes:
        top_id = top if top is not None else sh.shape_id
        box = tf(raw_box(sh)) if sh.width is not None else None
        yield sh, box, top_id, path + (sh.shape_id,)
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(sh.shapes, group_transform(sh, tf), top_id, path + (sh.shape_id,))


# ---------------------------------------------------------------- tema

def read_theme(prs):
    master = prs.slide_masters[0]
    theme_part = master.part.part_related_by(RT.THEME)
    root = etree.fromstring(theme_part.blob)
    colors = {}
    scheme = root.find(f".//{A}clrScheme")
    if scheme is not None:
        for el in scheme:
            name = etree.QName(el).localname
            c = el.find(f"{A}srgbClr")
            if c is not None:
                colors[name] = "#" + c.get("val").upper()
            else:
                s = el.find(f"{A}sysClr")
                if s is not None and s.get("lastClr"):
                    colors[name] = "#" + s.get("lastClr").upper()
    fonts = {}
    for key, tag in (("major", "majorFont"), ("minor", "minorFont")):
        el = root.find(f".//{A}fontScheme/{A}{tag}/{A}latin")
        if el is not None:
            fonts[key] = el.get("typeface")
    return colors, fonts


# ---------------------------------------------------------------- gaya teks

def first_text_paragraph(sh):
    for para in sh._element.iter(f"{A}p"):
        if "".join(t.text or "" for t in para.iter(f"{A}t")).strip():
            return para
    return sh._element.find(f".//{A}p")


def para_level(para) -> int:
    ppr = para.find(f"{A}pPr") if para is not None else None
    if ppr is not None and ppr.get("lvl"):
        return int(ppr.get("lvl"))
    return 0


def lst_style_chain(sh, level):
    """Daftar elemen lvlNpPr dari shape ke master, urut dari yang paling spesifik."""
    tag = f"{A}lvl{level + 1}pPr"
    chain = []

    def add_from_shape_el(el):
        tx = el.find(f".//{P}txBody")
        if tx is None:
            tx = el.find(f".//{A}txBody")
        if tx is not None:
            ls = tx.find(f"{A}lstStyle")
            if ls is not None and ls.find(tag) is not None:
                chain.append(ls.find(tag))

    add_from_shape_el(sh._element)
    ph_type = None
    if sh.is_placeholder:
        ph_type = sh.placeholder_format.type
        base = getattr(sh, "_base_placeholder", None)
        seen = 0
        while base is not None and seen < 3:
            add_from_shape_el(base._element)
            base = getattr(base, "_base_placeholder", None)
            seen += 1
    # txStyles master
    master = sh.part.slide_layout.slide_master if hasattr(sh.part, "slide_layout") else None
    if master is not None:
        ts = master._element.find(f"{P}txStyles")
        if ts is not None:
            if ph_type in (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE):
                style = ts.find(f"{P}titleStyle")
            elif sh.is_placeholder:
                style = ts.find(f"{P}bodyStyle")
            else:
                style = ts.find(f"{P}otherStyle")
            if style is not None and style.find(tag) is not None:
                chain.append(style.find(tag))
    return chain


def resolve_style(sh, theme_fonts):
    """Ukuran font (pt), jenis huruf, tebal, kapital, dan spasi baris efektif."""
    para = first_text_paragraph(sh)
    level = para_level(para)
    run_rprs = []
    if para is not None:
        run_rprs = [r for r in para.iter(f"{A}rPr")]
        end = para.find(f"{A}endParaRPr")
        if end is not None:
            run_rprs.append(end)
    chain = lst_style_chain(sh, level)
    defrprs = [lvl.find(f"{A}defRPr") for lvl in chain]
    defrprs = [d for d in defrprs if d is not None]

    def first_attr(attr):
        for el in run_rprs + defrprs:
            if el.get(attr) is not None:
                return el.get(attr)
        return None

    def first_typeface():
        for el in run_rprs + defrprs:
            lat = el.find(f"{A}latin")
            if lat is not None and lat.get("typeface"):
                return lat.get("typeface")
        return None

    sz = first_attr("sz")
    font_pt = int(sz) / 100 if sz else DEFAULT_FONT_PT
    face = first_typeface() or ""
    if face.startswith("+mj"):
        face = theme_fonts.get("major", "")
    elif face.startswith("+mn"):
        face = theme_fonts.get("minor", "")
    bold = first_attr("b") in ("1", "true")
    caps = first_attr("cap") == "all"

    ln_pct = None
    ppr_chain = []
    if para is not None and para.find(f"{A}pPr") is not None:
        ppr_chain.append(para.find(f"{A}pPr"))
    ppr_chain += chain
    for ppr in ppr_chain:
        pct = ppr.find(f"{A}lnSpc/{A}spcPct")
        if pct is not None:
            ln_pct = int(pct.get("val")) / 100000
            break
    return {
        "font_pt": round(font_pt, 1),
        "font": face or theme_fonts.get("minor", ""),
        "bold": bold,
        "caps": caps,
        "line_spacing": round(ln_pct or 1.0, 2),
    }


def body_props(sh):
    bp = sh._element.find(f".//{A}bodyPr")
    ins = {
        "l": DEFAULT_INSET_LR, "r": DEFAULT_INSET_LR,
        "t": DEFAULT_INSET_TB, "b": DEFAULT_INSET_TB,
    }
    autofit = "none"
    if bp is not None:
        for k, attr in (("l", "lIns"), ("r", "rIns"), ("t", "tIns"), ("b", "bIns")):
            if bp.get(attr) is not None:
                ins[k] = int(bp.get(attr)) / EMU_PER_IN
        if bp.find(f"{A}normAutofit") is not None:
            autofit = "shrink"
        elif bp.find(f"{A}spAutoFit") is not None:
            autofit = "grow"
    return ins, autofit


def estimate_capacity(box: Box, style, ins, sample: str):
    pt = style["font_pt"]
    cw_factor = CHAR_W_CAPS if style["caps"] else (CHAR_W_BOLD if style["bold"] else CHAR_W_REGULAR)
    char_w = pt / 72 * cw_factor
    line_h = pt / 72 * 1.2 * style["line_spacing"]
    w_eff = max(0.05, box.w - ins["l"] - ins["r"])
    h_eff = max(0.05, box.h - ins["t"] - ins["b"])
    cpl = max(1, int(w_eff / char_w))
    lines = max(1, int(h_eff / line_h + 0.25))
    # baris tunggal tidak kehilangan ruang karena pemenggalan kata
    capacity = cpl if lines == 1 else int(cpl * lines * 0.9)
    sample_lines = 0
    for para in sample.split("\n"):
        sample_lines += max(1, math.ceil(len(para) / cpl)) if para else 1
    return {
        "chars_per_line": cpl,
        "max_lines": max(lines, sample_lines),
        "max_chars": max(capacity, len(sample)),
    }


# ---------------------------------------------------------------- slot

def is_chart_picture(sh) -> bool:
    for el in sh._element.iter(f"{A}hlinkClick"):
        rid = el.get(f"{{{NS['r']}}}id")
        if rid and rid in sh.part.rels:
            target = sh.part.rels[rid].target_ref or ""
            if "docs.google.com" in target or "spreadsheets" in target:
                return True
    return False


def slot_role_for_text(text: str, sh, is_main_title: bool, style) -> str:
    t = text.strip()
    n = norm_text(t)
    if t[:1] in "—–" and word_count(t) <= 6:
        return "author"
    if is_main_title and not re.match(r"^[$€£]?\d[\d.,]*\s*(%|[A-Za-z]{0,8})?$", t):
        return "title"
    if matches_any(t, INSTRUCTION_PATTERNS):
        return "instruction"
    if re.match(r"^[$€£]?\d[\d.,]*\s*(%|[A-Za-z/]{0,8})?$", t) and len(t) <= 16:
        return "number"
    if re.fullmatch(r"[\d.,%$€£+\-–xX/ ]{1,14}", t) or re.fullmatch(r"\d?x{2,4}", n) or "2xxx" in n:
        return "number"
    if t[:1] in "\"“”'" and word_count(t) >= 6:
        return "quote"
    if t[:1] in "—–-" and word_count(t) <= 6:
        return "author"
    if word_count(t) <= 4 and not t.endswith("."):
        return "heading"
    return "body"


def collect_slots(slide, theme_fonts, slide_w, slide_h):
    slots, decor = [], []
    has_chart_hint = any(
        sh.has_text_frame and re.search(CHART_HINT, norm_text(sh.text_frame.text))
        for sh in slide.shapes
    )
    main_title_id = None
    for sh in slide.placeholders:
        if sh.placeholder_format.idx == 0 or sh.placeholder_format.type == PP_PLACEHOLDER.CENTER_TITLE:
            main_title_id = sh.shape_id
            break

    for sh, box, top_id, path in walk(slide.shapes):
        if box is None:
            continue
        st = sh.shape_type
        ph = None
        if sh.is_placeholder:
            pf = sh.placeholder_format
            ph = {"idx": pf.idx, "type": str(pf.type).split(" ")[0] if pf.type is not None else None}
        base = {
            "id": sh.shape_id,
            "top_id": top_id,
            "path": list(path),
            "box_in": box.as_list(),
            "placeholder": ph,
        }
        if st == MSO_SHAPE_TYPE.GROUP:
            # grup dicatat sebagai satu dekorasi; isinya tetap ditelusuri walk()
            decor.append({"id": sh.shape_id, "top_id": top_id, "box_in": box.as_list(), "kind": "group"})
            continue
        if sh.has_text_frame and sh.text_frame.text.strip():
            text = sh.text_frame.text
            style = resolve_style(sh, theme_fonts)
            letters = re.sub(r"[^A-Za-z]", "", text)
            if len(letters) >= 3 and letters.isupper():
                # teks contoh diketik kapital; isi baru juga harus kapital
                style["caps"] = True
                style["case"] = "upper"
            ins, autofit = body_props(sh)
            role = slot_role_for_text(text, sh, sh.shape_id == main_title_id, style)
            slots.append({
                **base,
                "kind": "text",
                "role": role,
                **style,
                "align": _alignment(sh),
                "autofit": autofit,
                "sample_chars": len(text.strip()),
                "sample_words": word_count(text),
                "sample_paragraphs": sum(1 for p_ in sh.text_frame.paragraphs if p_.text.strip()),
                "sample_hash": text_hash(text),
                **estimate_capacity(box, style, ins, text.strip()),
            })
            continue
        if ph and ph["type"] == "PICTURE":
            slots.append({**base, "kind": "image", "role": "image", "crop": _geom(sh)})
            continue
        if st == MSO_SHAPE_TYPE.PICTURE or (ph and sh.shape_type == MSO_SHAPE_TYPE.PLACEHOLDER and _has_blip(sh)):
            area = box.w * box.h
            if is_chart_picture(sh) or (has_chart_hint and area > 4):
                slots.append({**base, "kind": "chart_image", "role": "chart", "replace_with": "native_chart"})
            elif not _is_photo(sh):
                decor.append({"id": sh.shape_id, "top_id": top_id, "box_in": box.as_list(), "kind": "picture"})
            elif area >= 0.8 and box.w < slide_w * 0.98:
                slots.append({**base, "kind": "image", "role": "image", "crop": _geom(sh)})
            elif area >= slide_w * slide_h * 0.6:
                slots.append({**base, "kind": "image", "role": "background_image", "crop": "rect"})
            else:
                decor.append({"id": sh.shape_id, "top_id": top_id, "box_in": box.as_list(), "kind": "picture"})
            continue
        if sh.has_table if hasattr(sh, "has_table") else False:
            tbl = sh.table
            # ukuran graphicFrame hasil ekspor Google sering salah; pakai ukuran kolom/baris
            tw = sum(c.width for c in tbl.columns) / EMU_PER_IN
            th = sum(r.height for r in tbl.rows) / EMU_PER_IN
            base["box_in"] = Box(box.x, box.y, max(box.w, tw), max(box.h, th)).as_list()
            slots.append({
                **base, "kind": "table", "role": "table",
                "rows": len(tbl.rows), "cols": len(tbl.columns),
                "sample_hash": text_hash(" ".join(c.text for r in tbl.rows for c in r.cells)),
            })
            continue
        if getattr(sh, "has_chart", False) and sh.has_chart:
            slots.append({**base, "kind": "chart", "role": "chart"})
            continue
        if sh.has_text_frame and sh.is_placeholder:
            # placeholder kosong (mis. teks prompt di layout)
            style = resolve_style(sh, theme_fonts)
            ins, autofit = body_props(sh)
            slots.append({
                **base, "kind": "text", "role": "empty_placeholder", **style,
                "align": _alignment(sh), "autofit": autofit,
                "sample_chars": 0, "sample_words": 0, "sample_paragraphs": 0,
                "sample_hash": None, **estimate_capacity(box, style, ins, ""),
            })
            continue
        decor.append({"id": sh.shape_id, "top_id": top_id, "box_in": box.as_list(),
                      "kind": str(st).split(" ")[0].lower() if st else "shape"})
    return slots, decor, main_title_id


def _is_photo(sh) -> bool:
    """Bedakan foto/ilustrasi dari pola dekoratif (titik, garis, ikon).
    Pola dekoratif umumnya sebagian besar transparan atau hanya punya sedikit warna."""
    try:
        from io import BytesIO
        from PIL import Image
        img = Image.open(BytesIO(sh.image.blob))
        img.thumbnail((96, 96))
        if img.mode in ("RGBA", "LA", "P"):
            rgba = img.convert("RGBA")
            alpha = rgba.getchannel("A")
            transparent = sum(1 for a in (alpha.get_flattened_data() if hasattr(alpha, "get_flattened_data") else alpha.getdata()) if a < 32) / (rgba.width * rgba.height)
            if transparent > 0.5:
                return False
        colors = img.convert("RGB").getcolors(maxcolors=4096)
        return colors is None or len(colors) > 48
    except Exception:
        return True


def _has_blip(sh) -> bool:
    return sh._element.find(f".//{A}blip") is not None


def _geom(sh) -> str:
    g = sh._element.find(f".//{A}prstGeom")
    return g.get("prst") if g is not None else "rect"


def _alignment(sh) -> str:
    para = first_text_paragraph(sh)
    if para is not None:
        ppr = para.find(f"{A}pPr")
        if ppr is not None and ppr.get("algn"):
            return ppr.get("algn")
    return "l"


# ---------------------------------------------------------------- item berulang

def _size_key(slot):
    _, _, w, h = slot["box_in"]
    return (round(w * 10), round(h * 10))


ITEM_ATTACH_IN = 0.6


def _edge_dist(a: Box, b: Box) -> float:
    dx = max(0.0, a.x - (b.x + b.w), b.x - (a.x + a.w))
    dy = max(0.0, a.y - (b.y + b.h), b.y - (a.y + a.h))
    return math.hypot(dx, dy)


def _union(a: Box, b: Box) -> Box:
    x0, y0 = min(a.x, b.x), min(a.y, b.y)
    x1, y1 = max(a.x + a.w, b.x + b.w), max(a.y + a.h, b.y + b.h)
    return Box(x0, y0, x1 - x0, y1 - y0)


def _cluster(values, tol):
    centers = []
    for v in sorted(values):
        if centers and abs(v - centers[-1][-1]) <= tol:
            centers[-1].append(v)
        else:
            centers.append([v])
    return [sum(c) / len(c) for c in centers]


def detect_items(slots, decor, main_title_id, slide_w=None, slide_h=None):
    """Cari seri slot berukuran sama (>=2) lalu kelompokkan shape di sekitarnya
    menjadi item (kolom/kartu/langkah) yang bisa dibuang satu per satu."""
    cand = [s for s in slots if s["id"] != main_title_id and s["role"] not in ("instruction",)
            and len(s["path"]) == 1]
    series = {}
    for s in cand:
        series.setdefault((s["kind"], s.get("role"), _size_key(s)), []).append(s)
    series = {k: v for k, v in series.items() if len(v) >= 2}
    if not series:
        return None

    def score(item):
        _, members = item
        body = sum(1 for m in members if m.get("role") == "body")
        chars = sum(m.get("sample_chars", 0) for m in members)
        return (len(members), body, chars)

    _, anchors = max(series.items(), key=score)
    boxes = [(a, Box(*a["box_in"])) for a in anchors]
    col_c = _cluster([b.cx for _, b in boxes], 0.35)
    row_c = _cluster([b.cy for _, b in boxes], 0.35)
    staggered = False
    if len(row_c) > 1 and len(col_c) == len(anchors):
        # zig-zag (mis. langkah 01-05 atas-bawah): satu item per kolom
        row_c, staggered = [sum(b.cy for _, b in boxes) / len(boxes)], True
    elif len(col_c) > 1 and len(row_c) == len(anchors):
        col_c, staggered = [sum(b.cx for _, b in boxes) / len(boxes)], True

    def nearest(cs, v):
        return min(range(len(cs)), key=lambda i: abs(cs[i] - v))

    grid = {}
    for a, b in boxes:
        grid[(nearest(row_c, b.cy), nearest(col_c, b.cx))] = a

    col_pitch = (col_c[-1] - col_c[0]) / (len(col_c) - 1) if len(col_c) > 1 else None
    row_pitch = (row_c[-1] - row_c[0]) / (len(row_c) - 1) if len(row_c) > 1 else None

    items = {key: {"anchor": a["id"], "members": [a["id"]]} for key, a in grid.items()}
    unions = {key: Box(*a["box_in"]) for key, a in grid.items()}
    others = [s for s in cand if s["id"] not in {a["id"] for a in anchors}]
    others += [d for d in decor if d["id"] == d["top_id"]]
    pool = []
    for o in others:
        b = Box(*o["box_in"])
        if col_pitch is None and row_pitch is None:
            continue
        if col_pitch and b.w > col_pitch * 1.3:
            continue
        if row_pitch and b.h > row_pitch * 1.3:
            continue
        if o.get("kind") in ("picture", "group", "freeform", "auto_shape") and slide_w and (
                b.x < 0.1 or b.y < 0.1 or b.x + b.w > slide_w - 0.1 or b.y + b.h > slide_h - 0.1):
            continue  # bingkai/ornamen tepi slide bukan bagian item
        pool.append((o, b))

    # Tempel shape ke item terdekat (jarak tepi ke gabungan kotak item), bertahap,
    # supaya tumpukan ikon -> judul -> isi ikut satu item. Hanya bila jelas terdekat.
    # Per putaran: semua shape yang jelas terdekat ditempel serentak, baru gabungan
    # kotak diperbarui. Dengan begitu urutan proses tidak memengaruhi hasil.
    while pool:
        picks = []
        for n, (o, b) in enumerate(pool):
            dists = sorted((_edge_dist(b, u), key) for key, u in unions.items())
            d1 = dists[0][0]
            d2 = dists[1][0] if len(dists) > 1 else float("inf")
            if d1 <= ITEM_ATTACH_IN and d2 >= d1 * 1.5 + 0.08:
                picks.append((d1, n, dists[0][1]))
        if not picks:
            break
        # hanya lapisan terdekat yang ditempel pada putaran ini
        layer = min(p_[0] for p_ in picks) + 0.05
        picks = [(n, key) for d, n, key in picks if d <= layer]
        for n, key in picks:
            o, b = pool[n]
            items[key]["members"].append(o["id"])
            unions[key] = _union(unions[key], b)
        taken = {n for n, _ in picks}
        pool = [x for n, x in enumerate(pool) if n not in taken]

    # Propagasi pola: item terlengkap jadi acuan posisi relatif terhadap anchor;
    # shape tersisa yang ukurannya sama di posisi relatif yang sama ikut item lain.
    anchor_box = {key: Box(*grid[key]["box_in"]) for key in items}
    all_boxes = {o["id"]: Box(*o["box_in"]) for o in others}
    ref_key = max(items, key=lambda k: len(items[k]["members"]))
    ref_a = anchor_box[ref_key]
    pattern = []
    for mid in items[ref_key]["members"][1:]:
        mb = all_boxes[mid]
        pattern.append((mb.x - ref_a.x, mb.y - ref_a.y, mb.w, mb.h))
    for key in items:
        if key == ref_key:
            continue
        a = anchor_box[key]
        for dx, dy, w, h in pattern:
            for n, (o, b) in enumerate(pool):
                if (abs(b.x - a.x - dx) <= 0.12 and abs(b.y - a.y - dy) <= 0.12
                        and abs(b.w - w) <= 0.12 and abs(b.h - h) <= 0.12):
                    items[key]["members"].append(o["id"])
                    pool.pop(n)
                    break

    ordered = [items[k] for k in sorted(items)]
    # urutan baca mengikuti nomor (01, 02, ...) bila tiap item punya nomor unik
    by_id = {s["id"]: s for s in slots}
    nums = []
    for it in ordered:
        n = None
        for mid in it["members"]:
            sl = by_id.get(mid)
            if sl and sl.get("role") == "number":
                m = re.search(r"\d+", sl.get("_text", ""))
                if m:
                    n = int(m.group())
                    break
        nums.append(n)
    numbered = None not in nums and len(set(nums)) == len(nums)
    if numbered:
        ordered = [it for _, it in sorted(zip(nums, ordered), key=lambda t: t[0])]
    layout = "grid" if len(row_c) > 1 and len(col_c) > 1 else ("row" if len(col_c) > 1 else "column")
    return {"layout": layout, "rows": len(row_c), "cols": len(col_c), "staggered": staggered,
            "ordered_by": "number" if numbered else "position", "items": ordered}


# ---------------------------------------------------------------- peran slide

def classify_slide(index, n_slides, slide, slots, decor, items, all_text):
    layout = slide.slide_layout.name.upper()
    text_slots = [s for s in slots if s["kind"] == "text" and s["role"] not in ("instruction",)]
    n_items = len(items["items"]) if items else 0

    if matches_any(all_text, DROP_PATTERNS):
        return "resource", "drop", "teks instruksi/resource template"
    if not text_slots and sum(1 for d in decor if d["kind"] != "group") > 15:
        return "icon_pack", "drop", "slide ikon/aset tanpa teks"
    if not text_slots and not any(s["kind"] != "text" for s in slots):
        return "resource", "drop", "slide tanpa slot"
    if matches_any(all_text, THANKS_PATTERNS):
        return "closing", "keep_last", "slide Thanks/atribusi"
    if index == 1 or layout == "TITLE":
        return "cover", "use", "slide pertama / layout TITLE"
    if "table of contents" in norm_text(all_text) or "agenda" in norm_text(all_text):
        return "toc", "use", "judul daftar isi"
    has_chart = any(s["kind"] in ("chart_image", "chart") for s in slots)
    if any(s["kind"] == "table" for s in slots):
        if has_chart:
            return "chart_table", "use", "grafik + tabel"
        return "table", "use", "berisi tabel"
    if any(s["kind"] in ("chart_image", "chart") for s in slots):
        return "chart", "use", "berisi grafik"
    if any(s["role"] == "quote" for s in slots):
        return "quote", "use", "teks berupa kutipan"
    if layout.startswith("SECTION_HEADER"):
        return "section", "use", "layout SECTION_HEADER"
    if layout.startswith("BIG_NUMBER"):
        return "big_number", "use", "layout BIG_NUMBER"
    if layout.startswith("MAIN_POINT"):
        return "statement", "use", "layout MAIN_POINT"
    if layout.startswith("SECTION_TITLE_AND_DESCRIPTION"):
        return "text", "use", "layout SECTION_TITLE_AND_DESCRIPTION"
    if layout.startswith("CAPTION_ONLY") or any(s["role"] == "background_image" for s in slots):
        return "image_full", "use", "gambar penuh + keterangan"
    images = [s for s in slots if s["kind"] == "image"]
    numbers = [s for s in text_slots if s["role"] == "number"]
    if len(images) >= 3 and not (items and len(images) == n_items):
        return "gallery", "use", f"{len(images)} gambar"
    if items and n_items >= 2:
        anchor_roles = {s["id"]: s.get("role") for s in slots}
        if len(images) >= 2 and len(images) == n_items:
            return "team", "use", f"{n_items} gambar + nama"
        if len(numbers) >= 3 and _is_sequence(numbers):
            return "process", "use", f"{len(numbers)} langkah bernomor"
        if items["layout"] == "grid":
            return f"grid_{items['rows']}x{items['cols']}", "use", f"{n_items} item dalam grid"
        if len(numbers) >= n_items and any(anchor_roles.get(i["anchor"]) == "body" for i in items["items"]):
            return f"stats_{n_items}", "use", f"{n_items} angka + keterangan"
        if len(numbers) >= n_items and anchor_roles.get(items["items"][0]["anchor"]) == "number":
            return f"stats_{n_items}", "use", f"{n_items} angka + keterangan"
        roles_in_items = {anchor_roles.get(m) for i in items["items"] for m in i["members"]} - {None}
        if n_items == 2 and roles_in_items == {"body"}:
            return "text_2col", "use", "dua blok teks"
        if items["layout"] == "column":
            return f"rows_{n_items}", "use", f"{n_items} item bertumpuk"
        return f"columns_{n_items}", "use", f"{n_items} item berulang"
    if images and text_slots:
        return "image_text", "use", "gambar + teks"
    bodies = [s for s in text_slots if s["role"] == "body"]
    if len(bodies) == 2:
        return "text_2col", "use", "dua blok teks"
    if bodies:
        return "text", "use", "blok teks"
    return "content", "use", "tidak terklasifikasi"


def _is_sequence(numbers) -> bool:
    vals = []
    for s in numbers:
        m = re.search(r"\d+", s.get("_text", ""))
        if m:
            vals.append(int(m.group()))
    return len(vals) >= 3 and sorted(vals) == list(range(min(vals), min(vals) + len(vals)))


# ---------------------------------------------------------------- manifest

def fingerprint(prs, slide_w, slide_h):
    layouts = [s.slide_layout.name for s in prs.slides]
    titles = []
    for s in prs.slides:
        t = s.shapes.title.text_frame.text if s.shapes.title is not None and s.shapes.title.has_text_frame else ""
        titles.append(text_hash(t) if t.strip() else None)
    raw = json.dumps([len(layouts), round(slide_w, 2), round(slide_h, 2), layouts], ensure_ascii=False)
    return {
        "slide_count": len(layouts),
        "layout_sequence_sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        "layouts": layouts,
        "title_hashes": titles,
    }


def build_manifest(path: Path, meta: dict) -> dict:
    prs = Presentation(str(path))
    slide_w, slide_h = emu_in(prs.slide_width), emu_in(prs.slide_height)
    colors, theme_fonts = read_theme(prs)

    slides_out, sample_hashes = [], set()
    fonts_used = Counter()
    after_closing = False
    for i, slide in enumerate(prs.slides, start=1):
        slots, decor, main_title_id = collect_slots(slide, theme_fonts, slide_w, slide_h)
        # teks sementara untuk deteksi urutan angka; tidak ditulis ke manifest
        shape_text = {sh.shape_id: sh.text_frame.text for sh, *_ in walk(slide.shapes) if sh.has_text_frame}
        for s in slots:
            s["_text"] = shape_text.get(s["id"], "")
        all_text = "\n".join(shape_text.values())
        items = detect_items(slots, decor, main_title_id, slide_w, slide_h)
        role, action, reason = classify_slide(i, len(prs.slides), slide, slots, decor, items, all_text)
        if after_closing and action != "drop":
            # template gratis menaruh semua resource sesudah slide Thanks
            role, action, reason = "resource", "drop", "sesudah slide penutup"
        if action == "keep_last":
            after_closing = True
            for s in slots:
                if s["kind"] == "text" and s["role"] == "body":
                    s["role"] = "contact"
        if role == "cover":
            for s in slots:
                if s["kind"] == "text" and s["role"] in ("body", "heading") and s["id"] != main_title_id:
                    s["role"] = "subtitle"
        for s in slots:
            s.pop("_text", None)
            if s.get("sample_hash"):
                sample_hashes.add(s["sample_hash"])
            if action != "drop" and s["kind"] == "text" and s.get("font"):
                fonts_used[s["font"]] += 1
        slides_out.append({
            "index": i,
            "layout": slide.slide_layout.name,
            "role": role,
            "action": action,
            "reason": reason,
            "reviewed": False,
            "title_slot": next((x["id"] for x in slots if x["id"] == main_title_id and x["role"] == "title"), None),
            "slots": slots,
            "items": items,
            "decor_count": len(decor),
        })

    fonts = sorted(fonts_used, key=lambda f: -fonts_used[f])
    return {
        "schema": SCHEMA,
        "code": meta.get("code"),
        "name": meta.get("name"),
        "category": meta.get("category"),
        "source": meta.get("source"),
        "source_url": meta.get("url"),
        "attribution": meta.get("attribution"),
        "slide_size_in": [slide_w, slide_h],
        "theme": {
            "colors": colors,
            "fonts": theme_fonts,
            "fonts_used": fonts,
            "font_fallbacks": {f: _fallback(f) for f in fonts if f.lower() not in SYSTEM_FONTS},
        },
        "fingerprint": fingerprint(prs, slide_w, slide_h),
        "summary": {},
        "slides": slides_out,
        "sample_text_hashes": sorted(sample_hashes),
    }


def _fallback(font: str) -> str:
    f = font.lower()
    if "black" in f or "extrabold" in f:
        return "Arial Black"
    if any(k in f for k in ("serif", "garamond", "playfair", "lora", "merriweather")) and "sans" not in f:
        return "Georgia"
    return "Arial"


def apply_overrides(manifest: dict, overrides: dict) -> None:
    """Terapkan koreksi manual. Format:
    {"slides": {"5": {"role": "...", "action": "...", "notes": "...",
                      "slots": {"<shape_id>": {"role": "..."}},
                      "items": null | {...}}},
     "meta": {"source_url": "...", ...}}
    """
    for k, v in (overrides.get("meta") or {}).items():
        manifest[k] = v
    by_index = {s["index"]: s for s in manifest["slides"]}
    for idx, ov in (overrides.get("slides") or {}).items():
        slide = by_index.get(int(idx))
        if slide is None:
            raise SystemExit(f"override: slide {idx} tidak ada di template")
        for key in ("role", "action", "notes", "max_items", "min_items", "remove_decor", "number_format"):
            if key in ov:
                slide[key] = ov[key]
        if "items" in ov:
            slide["items"] = ov["items"]
        slot_by_id = {str(s["id"]): s for s in slide["slots"]}
        for sid, sov in (ov.get("slots") or {}).items():
            if sid not in slot_by_id:
                raise SystemExit(f"override: slot {sid} tidak ada di slide {idx}")
            slot_by_id[sid].update(sov)
        slide["reviewed"] = True
        slide["reason"] = ov.get("reason", "ditinjau manual")


def prune_dropped(manifest: dict) -> None:
    """Slide yang dibuang tidak perlu detail slot; cukup identitasnya."""
    for s in manifest["slides"]:
        if s["action"] == "drop":
            s["slot_count"] = len(s["slots"])
            s["slots"], s["items"] = [], None


def summarize(manifest: dict) -> None:
    roles = Counter(s["role"] for s in manifest["slides"] if s["action"] != "drop")
    manifest["summary"] = {
        "usable_slides": sum(1 for s in manifest["slides"] if s["action"] == "use"),
        "dropped_slides": sum(1 for s in manifest["slides"] if s["action"] == "drop"),
        "keep_last": [s["index"] for s in manifest["slides"] if s["action"] == "keep_last"],
        "roles": dict(sorted(roles.items())),
    }


def print_summary(manifest: dict, out=sys.stdout) -> None:
    m = manifest
    print(f"{m['code']}  {m['name']}  ({m['slide_size_in'][0]}x{m['slide_size_in'][1]} in)", file=out)
    print(f"font: {', '.join(m['theme']['fonts_used'])}", file=out)
    print(f"warna: {m['theme']['colors']}", file=out)
    for s in m["slides"]:
        slots = Counter(sl["role"] for sl in s["slots"])
        items = s["items"]
        it = f"{len(items['items'])} item {items['layout']}" if items else "-"
        rv = "*" if s["reviewed"] else " "
        print(f"{rv}{s['index']:>3} {s['action']:<9} {s['role']:<14} {s['layout']:<26} "
              f"items={it:<14} slots={dict(slots)}", file=out)
    print(f"ringkasan: {m['summary']}", file=out)


def dump_json(obj) -> str:
    """JSON terindentasi, tetapi daftar angka/teks pendek ditulis satu baris."""
    text = json.dumps(obj, ensure_ascii=False, indent=2)

    def inline(m):
        items = [x.strip() for x in m.group(2).split(",")]
        return m.group(1) + "[" + ", ".join(items) + "]"

    return re.sub(r'(: |\n\s*)\[\s*\n((?:\s*(?:-?[\d.]+|null|"[^"\n]{0,40}"),?\s*\n)+?)\s*\]', inline, text)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("template", type=Path)
    ap.add_argument("--code", required=True, help="kode katalog, mis. AKD-001")
    ap.add_argument("--name", required=True)
    ap.add_argument("--category", default=None, help="kode kategori; default awalan kode (AKD-001 -> AKD)")
    ap.add_argument("--source", default=None, help="mis. Slidesgo")
    ap.add_argument("--url", default=None, help="tautan resmi template")
    ap.add_argument("--attribution", default=None, help="kebijakan atribusi, mis. keep_thanks_slide")
    ap.add_argument("--overrides", type=Path, default=None)
    ap.add_argument("-o", "--output", type=Path, default=None)
    ap.add_argument("--summary", action="store_true", help="cetak ringkasan per slide")
    args = ap.parse_args(argv)

    manifest = build_manifest(args.template, {
        "code": args.code, "name": args.name, "source": args.source,
        "category": args.category or args.code.split("-")[0],
        "url": args.url, "attribution": args.attribution,
    })
    if args.overrides and args.overrides.exists():
        apply_overrides(manifest, json.loads(args.overrides.read_text(encoding="utf-8")))
    prune_dropped(manifest)
    summarize(manifest)

    text = dump_json(manifest)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    if args.summary:
        print_summary(manifest, out=sys.stderr)


if __name__ == "__main__":
    main()
