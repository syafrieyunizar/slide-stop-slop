#!/usr/bin/env python3
"""Clone-and-fill: storyline JSON + template .pptx + manifest -> deck .pptx.

Langkah:
1. Untuk setiap slide storyline, pilih slide contoh template yang perannya
   cocok dan muat isinya (manifest: peran, slot, kapasitas, item).
2. Duplikasi slide contoh itu (bentuk, gambar, dekorasi ikut), isi slotnya,
   buang item dan slot yang tidak terpakai.
3. Buang semua slide contoh asli. Slide penutup (Thanks/atribusi) selalu
   menjadi slide terakhir.
4. Tulis laporan build (<deck>.build.json) untuk validate_deck.py.

Format storyline: lihat references/storyline-format.md.

Contoh:
    python3 scripts/build_deck.py SCH storyline.json -o deck.pptx
    python3 scripts/build_deck.py template.pptx catalog/manifests/AKD-001.json \\
        storyline.json -o deck.pptx
"""
from __future__ import annotations

import argparse
import copy
import fnmatch
import json
import math
import re
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inventory_template as inv  # noqa: E402

A = inv.A
P = inv.P
R_NS = inv.NS["r"]
EMU = inv.EMU_PER_IN

TYPE_ROLES = {
    "cover": ["cover"],
    "toc": ["toc"],
    "section": ["section"],
    "text": ["text", "text_2col", "image_text"],
    "columns": ["columns_*", "grid_*", "rows_*", "team"],
    "stats": ["stats_*"],
    "process": ["process"],
    "hierarchy": ["hierarchy"],
    "table": ["table"],
    "quote": ["quote"],
    "big_number": ["big_number"],
    "statement": ["statement"],
    "image": ["image_full", "image_text", "gallery", "mockup"],
    "references": ["text", "text_2col"],
    "closing": ["closing"],
}
ITEM_TYPES = ("toc", "columns", "stats", "process", "hierarchy")
MIN_FONT_PT = 10.5
REFERENCES_FONT_PT = 10.5
BULLET_RE = re.compile(r"^\s*[-•]\s+")


class BuildError(Exception):
    pass


# ---------------------------------------------------------------- teks

def paragraphs_of(value) -> list[tuple[str, bool]]:
    """Isi -> daftar (teks, bullet?). String dipecah per baris; baris '- ' = bullet."""
    if value is None:
        return []
    lines = value if isinstance(value, list) else str(value).split("\n")
    out = []
    for line in lines:
        line = str(line)
        if BULLET_RE.match(line):
            out.append((BULLET_RE.sub("", line), True))
        else:
            out.append((line, False))
    return out


# Kalibrasi lebar karakter sudah memuat huruf kapital di awal kata. Akronim
# (tiga huruf kapital atau lebih berurutan, mis. "WHO", "IDH"; inisial
# penulis seperti "DN" tidak termasuk) lebih lebar dari
# rata-rata itu, jadi tiap hurufnya dihitung lebih.
ACRONYM_CHAR_WEIGHT = 1.2
_ACRONYM = re.compile(r"[A-Z]{3,}")


def visual_len(t: str) -> float:
    extra = sum(len(m.group()) for m in _ACRONYM.finditer(t)) * (ACRONYM_CHAR_WEIGHT - 1)
    return len(t) + extra


def plain_len(paras) -> int:
    return int(sum(visual_len(strip_marks(t)) for t, _ in paras))


def strip_marks(t: str) -> str:
    return t.replace("**", "")


def estimate_lines(paras, cpl: int) -> int:
    n = 0
    for t, bullet in paras:
        width = max(1, cpl - (3 if bullet else 0))
        n += max(1, math.ceil(int(visual_len(strip_marks(t))) / width))
    return n


def _runs_from_marked(text: str):
    """'teks **tebal** teks' -> [(teks, False), (tebal, True), ...]."""
    parts = text.split("**")
    return [(p, i % 2 == 1) for i, p in enumerate(parts) if p]


def strip_hyperlink(rpr):
    """Buang tautan contoh (link, garis bawah, warna hlink) dari format run template."""
    links = rpr.findall(f"{A}hlinkClick")
    for el in links:
        rpr.remove(el)
    if links:
        rpr.attrib.pop("u", None)
        for fill in rpr.findall(f"{A}solidFill"):
            clr = fill.find(f"{A}schemeClr")
            if clr is not None and clr.get("val") in ("hlink", "folHlink"):
                rpr.remove(fill)


def set_text(tx_body, paras, upper=False, font_pt=None):
    """Ganti isi txBody dengan paragraf baru, mempertahankan format template."""
    ps = tx_body.findall(f"{A}p")
    if not ps:
        raise BuildError("txBody tanpa paragraf")

    def has_run(p):
        return p.find(f"{A}r") is not None

    def is_bullet(p):
        ppr = p.find(f"{A}pPr")
        return ppr is not None and ppr.find(f"{A}buChar") is not None

    plain_tpl = next((p for p in ps if has_run(p) and not is_bullet(p)), None)
    if plain_tpl is None:
        plain_tpl = next((p for p in ps if has_run(p)), ps[0])
    bullet_tpl = next((p for p in ps if has_run(p) and is_bullet(p)), None)
    for p in ps:
        tx_body.remove(p)
    for text, bullet in paras or [("", False)]:
        tpl = bullet_tpl if (bullet and bullet_tpl is not None) else plain_tpl
        p = copy.deepcopy(tpl)
        run_tpl = p.find(f"{A}r")
        rpr_tpl = run_tpl.find(f"{A}rPr") if run_tpl is not None else None
        for child in list(p):
            if etree.QName(child).localname in ("r", "br", "fld"):
                p.remove(child)
        if bullet and bullet_tpl is None:
            text = "• " + text
        if not bullet and tpl is bullet_tpl:
            ppr = p.find(f"{A}pPr")
            if ppr is not None:
                for tag in ("buChar", "buAutoNum"):
                    for el in ppr.findall(f"{A}{tag}"):
                        ppr.remove(el)
        end = p.find(f"{A}endParaRPr")
        for seg, bold in _runs_from_marked(text.upper() if upper else text) or [("", False)]:
            r = etree.SubElement(p, f"{A}r")
            if rpr_tpl is not None:
                rpr = copy.deepcopy(rpr_tpl)
                strip_hyperlink(rpr)
            else:
                rpr = etree.Element(f"{A}rPr")
            if bold:
                rpr.set("b", "1")
            if font_pt:
                rpr.set("sz", str(int(font_pt * 100)))
            r.append(rpr)
            t = etree.SubElement(r, f"{A}t")
            t.text = seg
            if end is not None:
                p.remove(r)
                end.addprevious(r)
        if font_pt and end is not None:
            end.set("sz", str(int(font_pt * 100)))
        tx_body.append(p)


# ---------------------------------------------------------------- slide

def find_shape_el(slide, shape_id):
    for el in slide.shapes._spTree.iter():
        if etree.QName(el).localname == "cNvPr" and el.get("id") == str(shape_id):
            # naik ke elemen shape (sp, pic, grpSp, graphicFrame, cxnSp)
            node = el.getparent().getparent()
            return node
    return None


def remove_shape(slide, shape_id) -> bool:
    el = find_shape_el(slide, shape_id)
    if el is None:
        return False
    el.getparent().remove(el)
    return True


def duplicate_slide(prs, src):
    """Salin slide beserta gambar, hyperlink, dan latar; id shape dipertahankan."""
    new = prs.slides.add_slide(src.slide_layout)
    tree = new.shapes._spTree
    for el in list(tree):
        if etree.QName(el).localname not in ("nvGrpSpPr", "grpSpPr"):
            tree.remove(el)
    rid_map = {}
    for rid, rel in src.part.rels.items():
        if rel.reltype.endswith("/slideLayout") or rel.reltype.endswith("/notesSlide"):
            continue
        if rel.is_external:
            rid_map[rid] = new.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        else:
            rid_map[rid] = new.part.relate_to(rel.target_part, rel.reltype)
    src_tree = src.shapes._spTree
    for el in src_tree:
        if etree.QName(el).localname in ("nvGrpSpPr", "grpSpPr"):
            continue
        tree.append(copy.deepcopy(el))
    src_csld = src._element.find(f"{P}cSld")
    bg = src_csld.find(f"{P}bg")
    if bg is not None:
        new._element.find(f"{P}cSld").insert(0, copy.deepcopy(bg))
    for el in new._element.iter():
        for attr, val in list(el.attrib.items()):
            if attr.startswith(f"{{{R_NS}}}") and val in rid_map:
                el.set(attr, rid_map[val])
    return new


def delete_slide(prs, slide):
    sld_ids = prs.slides._sldIdLst
    for sld_id in list(sld_ids):
        if prs.slides.get(int(sld_id.get("id"))) is slide:
            prs.part.drop_rel(sld_id.get(f"{{{R_NS}}}id"))
            sld_ids.remove(sld_id)
            return


# ---------------------------------------------------------------- pemilihan

def role_matches(role, patterns):
    return any(fnmatch.fnmatch(role, p) for p in patterns)


def item_slots(src, item):
    by_id = {s["id"]: s for s in src["slots"]}
    return [by_id[m] for m in item["members"] if m in by_id]


def slot_capacity(slot, font_pt=None):
    if font_pt and slot.get("font_pt"):
        style = {k: slot[k] for k in ("font_pt", "font", "bold", "caps", "line_spacing")}
        style["font_pt"] = font_pt
        box = inv.Box(*slot["box_in"])
        ins = {"l": inv.DEFAULT_INSET_LR, "r": inv.DEFAULT_INSET_LR,
               "t": inv.DEFAULT_INSET_TB, "b": inv.DEFAULT_INSET_TB}
        cap = inv.estimate_capacity(box, style, ins, "")
        scale = slot["font_pt"] / font_pt
        # pertahankan kelonggaran teks contoh, diskalakan ke ukuran huruf baru
        cap["max_chars"] = max(cap["max_chars"], int(slot["max_chars"] * scale * scale))
        cap["max_lines"] = max(cap["max_lines"], int(slot["max_lines"] * scale))
        return cap
    return {k: slot.get(k) for k in ("chars_per_line", "max_lines", "max_chars")}


def fit_problems(slot, paras, font_pt=None):
    if not paras or slot.get("kind") != "text":
        return []
    cap = slot_capacity(slot, font_pt)
    n_chars = plain_len(paras)
    n_lines = estimate_lines(paras, cap["chars_per_line"] or 1)
    probs = []
    if n_chars > cap["max_chars"]:
        probs.append(f"{n_chars}/{cap['max_chars']} karakter")
    if n_lines > cap["max_lines"]:
        probs.append(f"{n_lines}/{cap['max_lines']} baris")
    return probs


def plan_slide(spec, src, manifest):
    """Rencana isi: slot -> paragraf, shape yang dibuang, masalah muat."""
    t = spec["type"]
    slots = src["slots"]
    by_id = {s["id"]: s for s in slots}
    item_member_ids = set()
    items = (src.get("items") or {}).get("items") or []
    infographic = manifest.get("attribution") == "credit_each_slide"
    if infographic and t == "cover" and not spec.get("items"):
        spec = dict(spec, items=[{"heading": h} for h in ("Topik", "Dampak", "Aksi")])
    item_mode = (t in ITEM_TYPES or (infographic and t == "cover")) and bool(items)
    if item_mode:
        for it in items:
            item_member_ids.update(it["members"])
    fill, remove, problems, penalty = {}, [], [], 0.0
    font_pt = REFERENCES_FONT_PT if t == "references" else None

    small = {}

    def put(slot, value, label):
        nonlocal penalty
        paras = paragraphs_of(value)
        fill[slot["id"]] = paras
        fp = font_pt if (font_pt and slot["role"] == "body") else None
        if fp:
            small[slot["id"]] = fp
        for p in fit_problems(slot, paras, fp):
            problems.append(f"{label}: {p}")
            penalty += 50

    # --- item
    content_items = spec.get("items") or []
    if src.get("number_format") == "percent":
        nums = [c.get("number", "") for c in content_items] + ([spec["number"]] if spec.get("number") else [])
        if not nums or not all(str(x).strip().endswith("%") for x in nums):
            return None
    if item_mode:
        n = len(content_items)
        lo = src.get("min_items") or min(2, len(items))
        hi = src.get("max_items") or len(items)
        if not (lo <= n <= hi):
            return None
        penalty += (len(items) - n) * 4
        for k, it in enumerate(items):
            if k >= n:
                remove.extend(it["members"])
                continue
            content = dict(content_items[k])
            if (t == "toc" or infographic) and "number" not in content:
                content["number"] = f"{k + 1:02d}"
            used_roles = set()
            for sl in item_slots(src, it):
                role = sl["role"]
                key = {"heading": "heading", "body": "body", "number": "number",
                       "image": "image"}.get(role)
                if key and key not in used_roles and content.get(key) not in (None, ""):
                    if key == "image":
                        fill[sl["id"]] = content["image"]
                    else:
                        put(sl, content[key], f"item {k + 1} {key}")
                    used_roles.add(key)
                elif sl["kind"] in ("text", "image"):
                    remove.append(sl["id"])
                    if key in ("heading", "body"):
                        penalty += 3
            for key in ("heading", "body", "number"):
                if content.get(key) and key not in used_roles:
                    problems.append(f"item {k + 1}: tidak ada slot untuk '{key}'")
                    penalty += 80
    elif content_items and t not in ("references",):
        return None

    # --- slot non-item
    singles = [s for s in slots if s["id"] not in item_member_ids]
    title_id = src.get("title_slot")
    wants = {
        "title": spec.get("title"),
        "subtitle": spec.get("subtitle"),
        "number": spec.get("number"),
        "quote": spec.get("quote"),
        "author": spec.get("author"),
        "contact": spec.get("contact"),
    }
    body_value = spec.get("body")
    if t == "references":
        refs = spec.get("items") or []
        body_value = [f"{spec.get('start', 1) + i}. {r}" for i, r in enumerate(refs)]
    bodies = sorted((s for s in singles if s["kind"] == "text" and s["role"] == "body"),
                    key=lambda s: (round(s["box_in"][1] / 0.5), s["box_in"][0]))
    if body_value is not None and len(bodies) >= 2:
        # isi panjang dibagi ke beberapa blok teks (mis. text_2col)
        paras = body_value if isinstance(body_value, list) else str(body_value).split("\n")
        chunks = split_even(paras, len(bodies))
        for sl, chunk in zip(bodies, chunks):
            if chunk:
                put(sl, chunk, "isi")
            else:
                remove.append(sl["id"])
                penalty += 20
        body_value = None
    for sl in singles:
        role = sl["role"]
        if sl["id"] in fill or role == "credit":
            continue
        if sl["kind"] == "text":
            if role == "title" or sl["id"] == title_id:
                value = wants["title"]
            elif role == "subtitle":
                value = wants["subtitle"] if wants["subtitle"] is not None else (
                    body_value if t in ("section",) else None)
            elif role == "body":
                value = body_value if body_value is not None else (
                    wants["subtitle"] if t == "section" else None)
                body_value = None if value is not None else body_value
            elif role == "contact":
                value = wants["contact"]
            elif role in ("quote", "author", "number"):
                value = wants[role]
                if role == "number" and value is None and t == "big_number":
                    value = None
            elif role == "heading":
                value = spec.get("heading")
            else:
                value = None
            if t == "big_number" and role == "body" and value is None:
                value = spec.get("body")
            if value not in (None, ""):
                put(sl, value, role)
            else:
                remove.append(sl["id"])
                if role in ("title",) and t not in ("big_number", "quote", "statement"):
                    penalty += 30
        elif sl["kind"] == "image":
            if spec.get("image"):
                fill[sl["id"]] = spec["image"]
            elif not sl.get("default_source"):
                remove.append(sl["id"])
                penalty += 2
        elif sl["kind"] == "table":
            if spec.get("table"):
                fill[sl["id"]] = spec["table"]
            else:
                return None
        elif sl["kind"] in ("chart", "chart_image"):
            return None if not spec.get("chart") else None
    for key in ("title", "number", "quote", "author", "contact"):
        if wants[key] and not any(fill.get(s["id"]) == paragraphs_of(wants[key]) for s in slots):
            problems.append(f"tidak ada slot untuk '{key}'")
            penalty += 60
    if body_value not in (None, ""):
        problems.append("tidak ada slot untuk 'body'")
        penalty += 80
    if spec.get("image") and not any(s["kind"] == "image" for s in slots):
        penalty += 100
    remove.extend(src.get("remove_decor") or [])
    return {"fill": fill, "remove": remove, "problems": problems, "penalty": penalty,
            "font_pt": font_pt, "small": small}


def split_even(paras, n):
    """Bagi paragraf ke n blok dengan jumlah karakter seimbang, tanpa memotong paragraf."""
    total = sum(len(str(p)) for p in paras) or 1
    chunks, cur, acc, k = [[] for _ in range(n)], 0, 0, 0
    for p in paras:
        if k < n - 1 and acc >= total * (k + 1) / n:
            k += 1
        chunks[k].append(p)
        acc += len(str(p))
    return chunks


def choose_source(spec, manifest, history):
    t = spec["type"]
    if t not in TYPE_ROLES:
        raise BuildError(f"jenis slide tidak dikenal: {t}")
    if spec.get("source"):
        src = next(s for s in manifest["slides"] if s["index"] == spec["source"])
        plan = plan_slide(spec, src, manifest)
        if plan is None:
            raise BuildError(f"slide contoh {spec['source']} tidak cocok untuk '{t}'")
        return src, plan
    best = None
    for src in manifest["slides"]:
        if src["action"] == "drop" or (src["action"] == "keep_last" and t != "closing"):
            continue
        if not role_matches(src["role"], TYPE_ROLES[t]):
            continue
        plan = plan_slide(spec, src, manifest)
        if plan is None:
            continue
        score = plan["penalty"]
        if history and history[-1] == src["index"]:
            score += 40
        if len(history) >= 2 and history[-1] == history[-2] == src["index"]:
            score += 1000
        score += history.count(src["index"]) * 6
        if best is None or score < best[0]:
            best = (score, src, plan)
    if best is None:
        raise BuildError(f"tidak ada slide contoh yang cocok untuk '{t}' ({spec.get('title', '')})")
    return best[1], best[2]


# ---------------------------------------------------------------- isi

def fill_image(slide, el, image, base_dir):
    path = Path(image["path"])
    if not path.is_absolute():
        path = base_dir / path
    _, rid = slide.part.get_or_add_image_part(str(path))
    blip = el.find(f".//{A}blip")
    if blip is None:
        raise BuildError("slot gambar tanpa blip")
    blip.set(f"{{{R_NS}}}embed", rid)
    # crop agar gambar mengisi bingkai tanpa distorsi
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    ext = el.find(f".//{A}xfrm/{A}ext")
    fw, fh = int(ext.get("cx")), int(ext.get("cy"))
    blipfill = blip.getparent()
    for old in blipfill.findall(f"{A}srcRect"):
        blipfill.remove(old)
    src_rect = etree.Element(f"{A}srcRect")
    img_ratio, frame_ratio = iw / ih, fw / fh
    if img_ratio > frame_ratio:
        cut = int((1 - frame_ratio / img_ratio) / 2 * 100000)
        src_rect.set("l", str(cut))
        src_rect.set("r", str(cut))
    else:
        cut = int((1 - img_ratio / frame_ratio) / 2 * 100000)
        src_rect.set("t", str(cut))
        src_rect.set("b", str(cut))
    blip.addnext(src_rect)


def fill_table(el, table, font_pt=None):
    tbl = el.find(f".//{A}tbl")
    grid = tbl.find(f"{A}tblGrid")
    trs = tbl.findall(f"{A}tr")
    header_tpl, body_tpl = trs[0], trs[1] if len(trs) > 1 else trs[0]
    cols = table["columns"]
    rows = table["rows"]
    n = len(cols)
    gridcols = grid.findall(f"{A}gridCol")
    total_w = sum(int(g.get("w")) for g in gridcols)
    weights = table.get("widths") or ([1.0] * n)
    if len(weights) != n:
        raise BuildError("panjang 'widths' harus sama dengan jumlah kolom")
    s = sum(weights)
    for g in gridcols:
        grid.remove(g)
    for w in weights:
        g = copy.deepcopy(gridcols[0])
        g.set("w", str(int(total_w * w / s)))
        grid.append(g)

    def shaped_row(tpl, values):
        tr = copy.deepcopy(tpl)
        tcs = tr.findall(f"{A}tc")
        for tc in tcs:
            tr.remove(tc)
        for k, v in enumerate(values):
            tc = copy.deepcopy(tcs[min(k, len(tcs) - 1)] if k == 0 or len(tcs) == 1 else tcs[-1])
            for attr in ("rowSpan", "gridSpan", "vMerge", "hMerge"):
                if attr in tc.attrib:
                    del tc.attrib[attr]
            set_text(tc.find(f"{A}txBody"), paragraphs_of(v), font_pt=font_pt)
            tr.append(tc)
        return tr

    for tr in trs:
        tbl.remove(tr)
    col_w = [total_w / EMU * w / s for w in weights]
    broken = []
    for tpl, values in [(header_tpl, cols)] + [(body_tpl, r) for r in rows]:
        if len(values) != n:
            raise BuildError("jumlah sel tiap baris harus sama dengan jumlah kolom")
        tr = shaped_row(tpl, values)
        tr.set("h", str(int(row_height(tr, values, col_w, font_pt, broken) * EMU)))
        tbl.append(tr)
    height = sum(int(tr.get("h")) for tr in tbl.findall(f"{A}tr"))
    ext = el.find(f"{P}xfrm/{A}ext")
    if ext is not None:
        ext.set("cx", str(total_w))
        ext.set("cy", str(height))
    return broken


def _cell_font_pt(tc, default=12.0):
    for rpr in tc.iter(f"{A}rPr"):
        if rpr.get("sz"):
            return int(rpr.get("sz")) / 100
    return default


def _cell_layout(tc):
    """Margin atas+bawah, kiri+kanan (in) dan faktor spasi baris sel tabel."""
    tcpr = tc.find(f"{A}tcPr")
    get = (lambda k, d: int(tcpr.get(k, d)) / EMU) if tcpr is not None else (lambda k, d: d / EMU)
    mar_v = get("marT", 45720) + get("marB", 45720)
    mar_h = get("marL", 91440) + get("marR", 91440)
    spacing = 1.0
    for pct in tc.iter(f"{A}spcPct"):
        if etree.QName(pct.getparent()).localname == "lnSpc":
            spacing = max(spacing, int(pct.get("val")) / 100000)
    return mar_v, mar_h, spacing


def row_height(tr, values, col_w, font_pt=None, broken=None) -> float:
    """Tinggi baris (in) dari jumlah baris teks terpanjang + margin sel.

    Kata yang lebih panjang dari lebar kolom akan terpotong di tengah;
    kata itu dicatat ke `broken` bila diberikan."""
    h = 0.0
    for tc, v, w in zip(tr.findall(f"{A}tc"), values, col_w):
        pt = font_pt or _cell_font_pt(tc)
        bold = any(r.get("b") == "1" for r in tc.iter(f"{A}rPr"))
        mar_v, mar_h, spacing = _cell_layout(tc)
        char_w = pt / 72 * (inv.CHAR_W_BOLD if bold else inv.CHAR_W_REGULAR)
        cpl = max(1, int((w - mar_h) / char_w))
        if broken is not None:
            broken += [word for word in strip_marks(v).split() if visual_len(word) > cpl]
        lines = estimate_lines(paragraphs_of(v), cpl)
        h = max(h, lines * pt / 72 * 1.2 * spacing + mar_v)
    return max(h, 0.28)


def table_fit(slot, table, slide_h, font_pt=None, est_height=None):
    """Perkiraan tinggi tabel setelah teks dibungkus; masalah bila melewati batas bawah."""
    x, y, w, h = slot["box_in"]
    n = len(table["columns"])
    weights = table.get("widths") or [1.0] * n
    s = sum(weights)
    pt = font_pt or 12
    char_w = pt / 72 * inv.CHAR_W_REGULAR
    line_h = pt / 72 * 1.2
    total = 0.0
    for row in [table["columns"]] + table["rows"]:
        lines = 1
        for v, wt in zip(row, weights):
            cw = max(0.2, w * wt / s - 0.2)
            cpl = max(1, int(cw / char_w))
            lines = max(lines, estimate_lines(paragraphs_of(v), cpl))
        total += max(0.32, lines * line_h + 0.12)
    if est_height is not None:
        total = est_height
    # Kotak tabel template menandai ruang yang aman dari ornamen; boleh lewat sedikit.
    limit = min(h + 0.15, slide_h - 0.3 - y)
    return [] if total <= limit else [f"tabel {total:.2f}/{limit:.2f} in tinggi"]


def apply_plan(slide, src, plan, spec, manifest, base_dir):
    by_id = {s["id"]: s for s in src["slots"]}
    for sid in plan["remove"]:
        remove_shape(slide, sid)
    for s in src["slots"]:
        if s["role"] == "instruction":
            remove_shape(slide, s["id"])
    images = [{"slot": s["id"], "source": s["default_source"], "ai_generated": False}
              for s in src["slots"] if s.get("default_source") and s["id"] not in plan["fill"]
              and s["id"] not in plan["remove"]]
    heights = []
    plan["table_heights"] = heights
    for sid, value in plan["fill"].items():
        sl = by_id[sid]
        el = find_shape_el(slide, sid)
        if el is None:
            continue
        if sl["kind"] == "text":
            tx = el.find(f"{P}txBody")
            set_text(tx, value, upper=sl.get("case") == "upper", font_pt=plan["small"].get(sid))
        elif sl["kind"] == "image":
            if not value.get("source"):
                raise BuildError(f"gambar '{value.get('path')}' wajib punya 'source'")
            fill_image(slide, el, value, base_dir)
            images.append({"slot": sid, "path": value["path"], "source": value["source"],
                           "ai_generated": bool(value.get("ai_generated"))})
        elif sl["kind"] == "table":
            broken = fill_table(el, value, font_pt=spec.get("table_font_pt"))
            plan["problems"] += [f"tabel: kata '{w}' lebih lebar dari kolomnya" for w in broken]
            heights.append(sum(int(tr.get("h")) for tr in el.iter(f"{A}tr")) / EMU)
    if spec.get("notes"):
        slide.notes_slide.notes_text_frame.text = spec["notes"]
    return images


def image_caption(slide, images, manifest, src):
    """Tulis keterangan sumber kecil di bawah setiap gambar yang diisi."""
    by_id = {s["id"]: s for s in src["slots"]}
    for im in images:
        x, y, w, h = by_id[im["slot"]]["box_in"]
        label = im["source"]
        if im["ai_generated"]:
            label = f"Ilustrasi dibuat dengan AI ({im['source']})"
        else:
            label = f"Sumber: {label}"
        top = min(y + h + 0.03, manifest["slide_size_in"][1] - 0.3)
        if "caption_position_in" in by_id[im["slot"]]:
            x, top = by_id[im["slot"]]["caption_position_in"]
        tb = slide.shapes.add_textbox(Inches(x), Inches(top), Inches(max(w, 2.0)), Inches(0.25))
        tb.text_frame.text = label
        for r in tb.text_frame.paragraphs[0].runs:
            r.font.size = Pt(MIN_FONT_PT)
        tb.name = "slidestopslop-caption"


# ---------------------------------------------------------------- utama

def expand_references(slides_spec, manifest):
    """Daftar pustaka panjang dipecah ke beberapa slide sesuai kapasitas."""
    out = []
    for spec in slides_spec:
        if spec["type"] != "references":
            out.append(spec)
            continue
        refs = list(spec.get("items") or [])
        start, part = 1, 0
        while refs:
            take = len(refs)
            while take > 0:
                trial = dict(spec, items=refs[:take], start=start)
                ok = False
                for src in manifest["slides"]:
                    if src["action"] != "use" or not role_matches(src["role"], TYPE_ROLES["references"]):
                        continue
                    plan = plan_slide(trial, src, manifest)
                    if plan and not plan["problems"]:
                        ok = True
                        break
                if ok:
                    break
                take -= 1
            if take == 0:
                raise BuildError("satu entri pustaka tidak muat di slide mana pun")
            title = spec.get("title", "Daftar Pustaka")
            out.append(dict(spec, items=refs[:take], start=start,
                            title=title if part == 0 else f"{title} (lanjutan)"))
            refs, start, part = refs[take:], start + take, part + 1
    return out


def build(template: Path, manifest: dict, story: dict, out: Path, base_dir: Path):
    prs = Presentation(str(template))
    originals = list(prs.slides)
    if len(originals) != manifest["fingerprint"]["slide_count"]:
        raise BuildError("template tidak cocok dengan manifest (jumlah slide berbeda)")
    slides_spec = expand_references(story["slides"], manifest)
    closing_src = next((s for s in manifest["slides"] if s["action"] == "keep_last"), None)
    if closing_src and not any(s["type"] == "closing" for s in slides_spec):
        title = story.get("closing_title", manifest.get("closing_title", "Terima kasih"))
        slides_spec.append({"type": "closing", "title": title})
    # penutup selalu paling akhir
    slides_spec = [s for s in slides_spec if s["type"] != "closing"] + \
                  [s for s in slides_spec if s["type"] == "closing"]

    if manifest.get("closing_credit") and slides_spec and slides_spec[-1]["type"] == "closing":
        closing = slides_spec[-1]
        lines = [closing.get("body"), closing.get("contact"), manifest["closing_credit"]]
        body = [line for part in lines if part for line in (part if isinstance(part, list) else [part])]
        slides_spec[-1] = dict(closing, body=body, contact=None)

    report = {"template": manifest["code"], "slides": [], "warnings": []}
    history = []
    for n, spec in enumerate(slides_spec, start=1):
        src, plan = choose_source(spec, manifest, history)
        history.append(src["index"])
        slide = duplicate_slide(prs, originals[src["index"] - 1])
        images = apply_plan(slide, src, plan, spec, manifest, base_dir)
        if images:
            image_caption(slide, images, manifest, src)
        problems = list(plan["problems"])
        for sid, value in plan["fill"].items():
            sl = next(s for s in src["slots"] if s["id"] == sid)
            if sl["kind"] == "table":
                est = (plan.get("table_heights") or [None])[0]
                problems += table_fit(sl, value, manifest["slide_size_in"][1], spec.get("table_font_pt"), est)
        removed_images = [sid for sid in plan["remove"]
                          if any(s["id"] == sid and s["kind"] == "image" for s in src["slots"])]
        report["slides"].append({
            "n": n, "type": spec["type"], "title": spec.get("title"), "source": src["index"],
            "source_role": src["role"], "problems": problems, "images": images,
            "empty_image_slots": removed_images,
            "filled": {str(k): v for k, v in plan["fill"].items()
                       if isinstance(v, list) and v and isinstance(v[0], tuple)},
            "font_pt": plan.get("font_pt"),
        })
    for s in originals:
        delete_slide(prs, s)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    for k, s in enumerate(report["slides"]):
        s["filled"] = {sid: [[t, b] for t, b in paras] for sid, paras in s["filled"].items()}
    return report


CATALOG = Path(__file__).resolve().parents[1] / "catalog"


def catalog_entry(code: str) -> dict:
    entries = json.loads((CATALOG / "catalog.json").read_text(encoding="utf-8"))
    for entry in entries["templates"]:
        if entry["code"] == code.upper():
            return entry
    raise BuildError(f"kode template tidak dikenal: {code}")


def load_manifest(value: Path, template: Path) -> dict:
    """Terima path seperti biasa atau kode katalog untuk template unggahan."""
    if value.is_file() or value.suffix or value.parent != Path("."):
        return json.loads(value.read_text(encoding="utf-8"))
    code = value.name.upper()
    entry = catalog_entry(code)
    manifest = json.loads((CATALOG / entry["manifest"]).read_text(encoding="utf-8"))
    prs = Presentation(str(template))
    fp = inv.fingerprint(prs, inv.emu_in(prs.slide_width), inv.emu_in(prs.slide_height))
    if fp["layout_sequence_sha256"] != manifest["fingerprint"]["layout_sequence_sha256"]:
        raise BuildError(f"template tidak cocok dengan {code}. Periksa dengan scripts/match_template.py.")
    return manifest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("template", type=Path, help="file .pptx atau kode bawaan seperti SCH")
    ap.add_argument("manifest", type=Path, nargs="?", help="path manifest JSON atau kode katalog, misalnya MED")
    ap.add_argument("storyline", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True)
    args = ap.parse_args(argv)
    story = json.loads(args.storyline.read_text(encoding="utf-8"))
    try:
        if args.manifest is None:
            entry = catalog_entry(str(args.template))
            if not entry.get("template_file"):
                raise BuildError(f'{entry["code"]} memerlukan unggahan .pptx sebagai argumen pertama')
            args.template = CATALOG.parent / entry["template_file"]
            args.manifest = CATALOG / entry["manifest"]
        manifest = load_manifest(args.manifest, args.template)
        report = build(args.template, manifest, story, args.output, args.storyline.parent)
    except BuildError as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2
    rp = args.output.with_suffix(".build.json")
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    n_prob = 0
    for s in report["slides"]:
        flag = "!" if s["problems"] else " "
        print(f"{flag}{s['n']:>3} {s['type']:<11} <- contoh {s['source']:>2} {s['source_role']:<12} "
              f"{(s['title'] or '')[:48]}", file=sys.stderr)
        for p in s["problems"]:
            print(f"       {p}", file=sys.stderr)
            n_prob += 1
        if s["empty_image_slots"]:
            print(f"       slot gambar kosong dibuang: {s['empty_image_slots']}", file=sys.stderr)
    print(f"{args.output} ({len(report['slides'])} slide, {n_prob} masalah muat)", file=sys.stderr)
    return 1 if n_prob else 0


if __name__ == "__main__":
    sys.exit(main())
