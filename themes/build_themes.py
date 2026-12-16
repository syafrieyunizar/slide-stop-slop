#!/usr/bin/env python3
"""Bangun tema orisinal ORI-* sebagai template .pptx, lalu manifestnya.

Tema dipakai bila user tidak mengunggah template. Palet, font, dan karakternya
mengikuti template katalog yang menjadi acuan (lihat DESIGN.md bagian 9), tetapi
semua ornamen digambar ulang di sini dari bentuk dasar. Tidak ada elemen
Slidesgo yang disalin.

Setiap tema berisi satu slide contoh per peran (sampul, daftar isi, pembuka
bagian, teks, kolom, grid, angka, proses, tabel, kutipan, angka besar,
pernyataan, gambar + teks, penutup), dengan teks contoh berbahasa Indonesia.
Teks contoh itu yang dicari validator bila lupa diganti.

Contoh:
    python3 themes/build_themes.py            # semua tema + manifest
    python3 themes/build_themes.py ORI-PRY-01 # satu tema
"""
from __future__ import annotations

import io
import json
import random
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
import inventory_template as inv  # noqa: E402

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
W, H = 10.0, 5.625

THEMES = {
    "ORI-AKD-01": {
        "name": "Orisinal Akademik Navy",
        "based_on": "AKD-001",
        "colors": {"dark": "092241", "light": "F8F8F8", "muted": "B7B7B7", "accent": "6194E6",
                   "accent2": "D6E2F8", "white": "FFFFFF"},
        "theme_colors": ["092241", "F8F8F8", "B7B7B7", "6194E6", "6194E6", "092241", "B7B7B7",
                         "D6E2F8", "3A5F9E", "F8F8F8", "6194E6", "3A5F9E"],
        "fonts": {"title": "Archivo", "body": "Manrope", "number": "Archivo"},
        "title_caps": False,
        "title_pt": 28, "title_bold": False,
    },
    "ORI-PRY-01": {
        "name": "Orisinal Industri Bertingkat",
        "based_on": "PRY-001",
        "colors": {"dark": "202A41", "light": "F5F4F3", "muted": "6E86A5", "accent": "516988",
                   "accent2": "D3E1F1", "white": "FFFFFF", "step": ["D3E1F1", "90ABCE", "6E86A5", "516988"]},
        "theme_colors": ["202A41", "FFFFFF", "516988", "F5F4F3", "516988", "90ABCE", "6E86A5",
                         "D3E1F1", "202A41", "F5F4F3", "516988", "6E86A5"],
        "fonts": {"title": "Poppins", "body": "Poppins", "number": "Poppins"},
        "title_caps": True,
        "title_pt": 24, "title_bold": True,
    },
}

S = {  # teks contoh; validator mengenali sisa teks ini lewat hash manifest
    "title": "Judul slide ditulis sebagai klaim",
    "subtitle": "Subjudul atau konteks presentasi",
    "heading": "Judul poin",
    "body": "Uraian singkat poin ini dalam satu atau dua kalimat.",
    "long": ("Paragraf isi contoh. Tulis satu gagasan utama per slide, dengan kalimat pendek "
             "dan data yang bersumber. Narasi panjang dipindah ke catatan pembicara."),
}


# ---------------------------------------------------------------- bantu

def plain(sh):
    """Buang referensi gaya tema (bayangan, garis tema) dari autoshape."""
    st = sh._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}style")
    if st is not None:
        sh._element.remove(st)
    return sh


def rgb(hex_):
    return RGBColor.from_string(hex_)


def style_runs(tf, font, pt, color, bold=False):
    for p in tf.paragraphs:
        for r in p.runs:
            r.font.name = font
            r.font.size = Pt(pt)
            r.font.bold = bold
            r.font.color.rgb = rgb(color)


def setup_frame(tf, anchor=MSO_ANCHOR.TOP, inset=(0.08, 0.04)):
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(inset[0])
    tf.margin_top = tf.margin_bottom = Inches(inset[1])


def text(slide, x, y, w, h, value, font, pt, color, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=None, fill=None):
    if fill:
        sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
        sh.line.fill.background()
        plain(sh)
    else:
        sh = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = sh.text_frame
    setup_frame(tf, anchor)
    lines = value.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        if spacing:
            p.line_spacing = spacing
    style_runs(tf, font, pt, color, bold)
    return sh


def rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE, line=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if color:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(color)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(1.25)
    else:
        sh.line.fill.background()
    return plain(sh)


def hline(slide, x1, y, x2, color, pt=1.25):
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y), Inches(x2), Inches(y))
    ln.line.color.rgb = rgb(color)
    ln.line.width = Pt(pt)
    return ln


def background(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(color)


def sample_photo(c1, c2, seed):
    """Gambar contoh untuk slot gambar: gradasi dua warna tema + derau halus."""
    from PIL import Image
    rnd = random.Random(seed)
    w, h = 480, 320
    a, b = [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in (c1, c2)]
    im = Image.new("RGB", (w, h))
    px = im.load()
    for x in range(w):
        for y in range(h):
            t = (x / w + y / h) / 2
            px[x, y] = tuple(max(0, min(255, int(a[k] + (b[k] - a[k]) * t + rnd.randint(-10, 10)))) for k in range(3))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80)
    buf.seek(0)
    return buf


def set_theme(prs, T):
    """Ganti warna dan font tema bawaan python-pptx dengan milik tema ORI."""
    part = prs.slide_masters[0].part.part_related_by(RT.THEME)
    root = etree.fromstring(part.blob)
    ns = {"a": A_NS}
    names = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4",
             "accent5", "accent6", "hlink", "folHlink"]
    scheme = root.find(".//a:clrScheme", ns)
    scheme.set("name", T["code"])
    for name, val in zip(names, T["theme_colors"]):
        el = scheme.find(f"a:{name}", ns)
        for child in list(el):
            el.remove(child)
        etree.SubElement(el, f"{{{A_NS}}}srgbClr", val=val)
    fs = root.find(".//a:fontScheme", ns)
    fs.set("name", T["code"])
    fs.find("a:majorFont/a:latin", ns).set("typeface", T["fonts"]["title"])
    fs.find("a:minorFont/a:latin", ns).set("typeface", T["fonts"]["body"])
    part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


# ---------------------------------------------------------------- tema

class Builder:
    def __init__(self, code):
        self.T = dict(THEMES[code], code=code)
        self.C = self.T["colors"]
        self.F = self.T["fonts"]
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
        set_theme(self.prs, self.T)
        self.L_TITLE = self.prs.slide_layouts[0]
        self.L_TITLE_ONLY = self.prs.slide_layouts[5]
        self.L_BLANK = self.prs.slide_layouts[6]
        self.pry = code.startswith("ORI-PRY")
        self.items = {}     # nomor slide -> struktur item untuk manifest

    def record(self, members, layout, rows, cols):
        """Catat anggota tiap item (id shape) untuk slide yang sedang dibuat."""
        self.items[len(self.prs.slides)] = {
            "layout": layout, "rows": rows, "cols": cols, "staggered": False, "ordered_by": "position",
            "items": [{"anchor": m[-1], "members": m} for m in members],
        }

    # --- unsur bersama

    def cap(self, s):
        return s.upper() if self.T["title_caps"] else s

    def new(self, layout=None, bg=None):
        s = self.prs.slides.add_slide(layout or self.L_TITLE_ONLY)
        background(s, bg or (self.C["white"] if self.pry else self.C["light"]))
        return s

    def title(self, s, value=None, x=0.6, y=0.42, w=8.4, h=0.75, color=None, pt=None, align=PP_ALIGN.LEFT):
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(x), Inches(y), Inches(w), Inches(h)
        tf = t.text_frame
        setup_frame(tf, MSO_ANCHOR.MIDDLE)
        tf.text = self.cap(value or S["title"])
        tf.paragraphs[0].alignment = align
        style_runs(tf, self.F["title"], pt or self.T["title_pt"], color or self.C["dark"], self.T["title_bold"])
        return t

    def content_decor(self, s):
        """Ornamen slide isi."""
        if self.pry:
            rect(s, 0, 0, 0.16, H, self.C["dark"])
            steps = self.C["step"]
            seg = (W - 0.16) / len(steps)
            for k, c in enumerate(steps):
                rect(s, 0.16 + k * seg, H - 0.14, seg, 0.14, c)
        else:
            rect(s, 0.6, 1.2, 0.7, 0.06, self.C["accent"])
            rect(s, W - 0.22, 0, 0.22, H, self.C["dark"])
            rect(s, W - 0.22, 0.6, 0.22, 0.9, self.C["accent"])

    def badge(self, s, x, y, value, size=0.62, pt=20, color=None):
        shape = MSO_SHAPE.RECTANGLE if not self.pry else MSO_SHAPE.OVAL
        sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(size), Inches(size))
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(color or self.C["accent"])
        sh.line.fill.background()
        plain(sh)
        tf = sh.text_frame
        setup_frame(tf, MSO_ANCHOR.MIDDLE, inset=(0.02, 0.02))
        tf.text = value
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        style_runs(tf, self.F["number"], pt, self.C["white"], True)
        return sh

    def heading(self, s, x, y, w, value=None, pt=15, align=PP_ALIGN.LEFT, color=None):
        return text(s, x, y, w, 0.42, value or S["heading"], self.F["title"], pt, color or self.C["dark"],
                    bold=True, align=align, anchor=MSO_ANCHOR.BOTTOM)

    def body(self, s, x, y, w, h, value=None, pt=12, align=PP_ALIGN.LEFT, color=None):
        return text(s, x, y, w, h, value or S["body"], self.F["body"], pt, color or self.C["dark"],
                    align=align, spacing=1.1)

    # --- slide contoh

    def cover(self):
        s = self.new(self.L_TITLE, self.C["dark"])
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.7), Inches(1.5), Inches(5.6), Inches(1.6)
        tf = t.text_frame
        setup_frame(tf, MSO_ANCHOR.BOTTOM)
        tf.text = self.cap("Judul presentasi yang menyatakan inti pesan")
        tf.paragraphs[0].alignment = PP_ALIGN.LEFT
        style_runs(tf, self.F["title"], 34 if self.pry else 36, self.C["white"], self.T["title_bold"])
        sub = s.placeholders[1]
        sub.left, sub.top, sub.width, sub.height = Inches(0.7), Inches(3.25), Inches(5.6), Inches(0.8)
        setup_frame(sub.text_frame)
        sub.text_frame.text = S["subtitle"]
        sub.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
        style_runs(sub.text_frame, self.F["body"], 15, self.C["accent2"])
        if self.pry:
            steps = self.C["step"]
            for k, c in enumerate(steps):
                hgt = 1.2 + k * 0.85
                rect(s, 6.9 + k * 0.72, H - hgt, 0.6, hgt, c)
        else:
            rect(s, 0.7, 1.25, 0.9, 0.08, self.C["accent"])
            for r_ in range(3):
                for c_ in range(3):
                    col = [self.C["accent"], self.C["muted"], None][(r_ + c_) % 3]
                    rect(s, 6.9 + c_ * 0.95, 1.1 + r_ * 0.95, 0.8, 0.8, col,
                         line=None if col else self.C["accent"])

    def toc(self, n):
        s = self.new()
        self.title(s, "Daftar isi" if not self.pry else "Daftar isi")
        self.content_decor(s)
        cols = 2 if n == 4 else 3
        rows = 2
        cw = 8.2 / cols
        members = []
        for k in range(n):
            r_, c_ = divmod(k, cols)
            x, y = 0.6 + c_ * cw, 1.55 + r_ * 1.75
            members.append([
                self.badge(s, x, y, f"{k + 1:02d}").shape_id,
                self.heading(s, x + 0.8, y - 0.1, cw - 1.0, "Nama bagian").shape_id,
                self.body(s, x + 0.8, y + 0.36, cw - 1.0, 0.8, "Isi singkat bagian ini.", pt=11).shape_id,
            ])
        self.record(members, "grid", rows, cols)

    def section(self):
        bg = self.C["light"] if self.pry else self.C["dark"]
        s = self.new(bg=bg)
        fg = self.C["dark"] if self.pry else self.C["white"]
        if self.pry:
            text(s, 0.7, 0.9, 2.5, 1.2, "01", self.F["number"], 60, self.C["step"][1], bold=True)
            steps = self.C["step"]
            for k, c in enumerate(steps):
                rect(s, 0, H - 0.5 - k * 0.32, 2.2 + k * 1.6, 0.22, c)
        else:
            self.badge(s, 0.7, 1.0, "01", size=1.15, pt=40)
            rect(s, 7.2, 0.0, 2.8, H, self.C["accent"])
            rect(s, 7.75, 0.9, 1.7, 1.7, None, line=self.C["white"])
            rect(s, 8.15, 1.3, 0.9, 0.9, self.C["dark"])
        self.title(s, "Judul bagian", x=0.7, y=2.35, w=6.2, h=0.9, color=fg, pt=self.T["title_pt"] + 8)
        self.body(s, 0.7, 3.3, 5.8, 0.8, "Penjelasan singkat isi bagian ini", pt=14,
                  color=self.C["muted"] if self.pry else self.C["accent2"])

    def text_a(self):
        s = self.new()
        self.title(s)
        self.content_decor(s)
        self.body(s, 0.6, 1.5, 7.6, 3.5, S["long"], pt=14)

    def text_b(self):
        s = self.new()
        self.title(s, "Judul berupa klaim", w=5.6)
        panel = self.C["accent2"]
        rect(s, 6.6, 0, W - 6.6, H, panel)
        if self.pry:
            rect(s, 0, 0, 0.16, H, self.C["dark"])
            for k, c in enumerate(self.C["step"]):
                rect(s, 6.6 + k * 0.85, H - 0.9 - k * 0.55, 0.7, 0.9 + k * 0.55, c)
        else:
            rect(s, 0.6, 1.2, 0.7, 0.06, self.C["accent"])
            rect(s, 7.4, 1.0, 1.6, 1.6, self.C["accent"])
            rect(s, 8.0, 1.6, 1.6, 1.6, None, line=self.C["dark"])
        self.body(s, 0.6, 1.5, 5.6, 3.5, S["long"], pt=14)

    def text_2col(self):
        s = self.new()
        self.title(s)
        self.content_decor(s)
        self.body(s, 0.6, 1.55, 4.0, 3.4, S["long"], pt=13)
        self.body(s, 5.0, 1.55, 4.0, 3.4, S["long"], pt=13)

    def image_text(self, seed):
        s = self.new()
        self.title(s, "Judul berupa klaim", w=4.6)
        self.content_decor(s)
        self.body(s, 0.6, 1.5, 4.3, 3.4, S["long"], pt=13)
        pic = s.shapes.add_picture(sample_photo(self.C["accent2"], self.C["accent"], seed),
                                   Inches(5.3), Inches(0.9), Inches(4.0), Inches(3.9))
        pic.name = "Gambar contoh"

    def columns(self, n):
        s = self.new()
        self.title(s)
        self.content_decor(s)
        gap = 0.3
        cw = (8.6 - gap * (n - 1)) / n
        members = []
        for k in range(n):
            x = 0.6 + k * (cw + gap)
            if self.pry:
                marker = rect(s, x, 1.65, cw, 0.1, self.C["step"][k % 4])
            else:
                marker = rect(s, x, 1.65, 0.45, 0.45, self.C["accent"] if k % 2 == 0 else self.C["dark"])
            members.append([marker.shape_id, self.heading(s, x, 2.2, cw).shape_id,
                            self.body(s, x, 2.7, cw, 1.6, pt=12).shape_id])
        self.record(members, "row", 1, n)

    def grid(self, rows, cols):
        s = self.new()
        self.title(s)
        self.content_decor(s)
        cw = 8.6 / cols
        rh = 3.5 / rows
        members = []
        for r_ in range(rows):
            for c_ in range(cols):
                x, y = 0.6 + c_ * cw, 1.5 + r_ * rh
                color = self.C["step"][(r_ * cols + c_) % 4] if self.pry else self.C["accent"]
                members.append([rect(s, x, y + 0.08, 0.12, rh - 0.4, color).shape_id,
                                self.heading(s, x + 0.25, y, cw - 0.45).shape_id,
                                self.body(s, x + 0.25, y + 0.45, cw - 0.45, rh - 0.6, pt=11).shape_id])
        self.record(members, "grid", rows, cols)

    def stats(self, n):
        s = self.new()
        self.title(s)
        self.content_decor(s)
        cw = 8.6 / n
        samples = ["25%", "1.200", "3,4", "48"]
        members = []
        for k in range(n):
            x = 0.6 + k * cw
            bar = self.C["step"][(k % 3) + 1] if self.pry else self.C["accent"]
            members.append([
                rect(s, x, 2.5, cw - 0.4, 0.07, bar).shape_id,
                text(s, x, 1.6, cw - 0.3, 0.9, samples[k], self.F["number"], 36,
                     self.C["dark"] if self.pry else self.C["accent"], bold=True).shape_id,
                self.body(s, x, 2.68, cw - 0.4, 1.2, "Keterangan angka ini beserta sumbernya.", pt=12).shape_id,
            ])
        self.record(members, "row", 1, n)

    def process(self, n):
        s = self.new()
        self.title(s)
        self.content_decor(s)
        cw = 8.6 / n
        y = 1.8
        hline(s, 0.6 + cw / 2, y + 0.31, 0.6 + cw * (n - 0.5), self.C["muted"], 1.5)
        members = []
        for k in range(n):
            x = 0.6 + k * cw
            members.append([
                self.badge(s, x + cw / 2 - 0.31, y, f"{k + 1:02d}",
                           color=(self.C["accent"] if k % 2 else self.C["dark"]) if self.pry else None).shape_id,
                self.heading(s, x + 0.05, y + 0.75, cw - 0.1, "Langkah", align=PP_ALIGN.CENTER).shape_id,
                self.body(s, x + 0.05, y + 1.22, cw - 0.1, 1.5, "Uraian singkat langkah ini.", pt=11,
                          align=PP_ALIGN.CENTER).shape_id,
            ])
        self.record(members, "row", 1, n)

    def table(self):
        s = self.new()
        self.title(s)
        self.content_decor(s)
        rows, cols = 4, 3
        gf = s.shapes.add_table(rows, cols, Inches(0.6), Inches(1.5), Inches(8.4), Inches(0.45 * rows))
        tbl = gf.table
        heads = ["Kolom", "Kolom", "Kolom"]
        for r_ in range(rows):
            tbl.rows[r_].height = Inches(0.45)
            for c_ in range(cols):
                cell = tbl.cell(r_, c_)
                cell.text = heads[c_] if r_ == 0 else "Isi sel"
                cell.margin_left = cell.margin_right = Inches(0.1)
                cell.margin_top = cell.margin_bottom = Inches(0.06)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.solid()
                if r_ == 0:
                    cell.fill.fore_color.rgb = rgb(self.C["dark"])
                    style_runs(cell.text_frame, self.F["title"], 14, self.C["white"], True)
                else:
                    cell.fill.fore_color.rgb = rgb(self.C["white"] if r_ % 2 else self.C["accent2"])
                    style_runs(cell.text_frame, self.F["body"], 12, self.C["dark"])
        # gaya tabel bawaan diganti isian manual di atas
        tbl_pr = gf._element.find(f".//{{{A_NS}}}tblPr")
        for child in list(tbl_pr):
            tbl_pr.remove(child)
        tbl_pr.set("firstRow", "1")
        tbl_pr.set("bandRow", "1")
        # tinggi frame = ruang aman tabel (sampai di atas ornamen bawah); baris tetap 0,45 in
        gf.height = Inches(H - 1.5 - 0.45)

    def quote(self):
        s = self.new(self.L_BLANK, bg=self.C["dark"] if not self.pry else self.C["light"])
        fg = self.C["white"] if not self.pry else self.C["dark"]
        if self.pry:
            rect(s, 0, 0, 0.16, H, self.C["dark"])
            for k, c in enumerate(self.C["step"]):
                rect(s, 0.9, 1.2 + k * 0.5, 0.12, 0.42, c)
        else:
            rect(s, 0.9, 1.2, 0.12, 2.2, self.C["accent"])
        text(s, 1.3, 1.1, 7.6, 2.2, "“Kutipan ditulis di sini, lengkap dengan sumbernya, tanpa diubah maknanya.”",
             self.F["title"], 26, fg, spacing=1.15)
        text(s, 1.3, 3.55, 6.0, 0.5, "— Nama Sumber", self.F["body"], 14,
             self.C["accent"] if not self.pry else self.C["muted"], bold=True)

    def big_number(self):
        s = self.new()
        self.title(s, "Angka kunci dan maknanya")
        self.content_decor(s)
        if self.pry:
            for k, c in enumerate(self.C["step"]):
                rect(s, 6.6 + k * 0.7, 1.6, 0.55, 3.1, c)
        else:
            rect(s, 0.6, 1.6, 5.2, 1.7, self.C["accent2"])
        text(s, 0.75, 1.7, 5.0, 1.5, "75%", self.F["number"], 80, self.C["dark"], bold=True,
             anchor=MSO_ANCHOR.MIDDLE)
        self.body(s, 0.75, 3.5, 5.0, 1.2, "Penjelasan angka ini dan sumber datanya.", pt=16)

    def statement(self):
        s = self.new(bg=self.C["accent"] if not self.pry else self.C["dark"])
        if self.pry:
            steps = self.C["step"]
            seg = W / len(steps)
            for k, c in enumerate(steps):
                rect(s, k * seg, H - 0.3, seg, 0.3, c)
        else:
            rect(s, 0.0, 0.0, 0.35, H, self.C["dark"])
            rect(s, 8.6, 3.9, 1.0, 1.0, None, line=self.C["white"])
        t = self.title(s, "Satu kalimat pernyataan utama yang ingin diingat audiens.",
                       x=0.9, y=1.4, w=8.0, h=2.6, color=self.C["white"], pt=32)
        t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        t.text_frame.paragraphs[0].line_spacing = 1.1

    def closing(self):
        s = self.new(bg=self.C["dark"])
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.7), Inches(1.4), Inches(6.0), Inches(1.2)
        tf = t.text_frame
        setup_frame(tf, MSO_ANCHOR.BOTTOM)
        tf.text = self.cap("Terima kasih")
        tf.paragraphs[0].alignment = PP_ALIGN.LEFT
        style_runs(tf, self.F["title"], 44, self.C["white"], self.T["title_bold"])
        text(s, 0.7, 2.75, 6.0, 0.6, "Sesi tanya jawab", self.F["body"], 18, self.C["accent2"])
        text(s, 0.7, 3.5, 6.0, 0.8, "nama@email.com", self.F["body"], 14, self.C["muted"]
             if self.pry else self.C["accent"])
        if self.pry:
            for k, c in enumerate(self.C["step"]):
                hgt = 1.0 + k * 0.7
                rect(s, 7.0 + k * 0.7, H - hgt, 0.58, hgt, c)
        else:
            rect(s, 7.3, 1.2, 1.9, 1.9, self.C["accent"])
            rect(s, 7.9, 1.8, 1.9, 1.9, None, line=self.C["white"])

    def build(self, path: Path):
        self.cover()                 # 1
        self.toc(4)                  # 2
        self.toc(6)                  # 3
        self.section()               # 4
        self.text_a()                # 5
        self.text_b()                # 6
        self.text_2col()             # 7
        self.image_text(1)           # 8
        self.columns(2)              # 9
        self.columns(3)              # 10
        self.columns(4)              # 11
        self.grid(2, 3)              # 12
        self.stats(3)                # 13
        self.stats(4)                # 14
        self.process(3)              # 15
        self.process(4)              # 16
        self.process(5)              # 17
        self.table()                 # 18
        self.quote()                 # 19
        self.big_number()            # 20
        self.statement()             # 21
        self.closing()               # 22
        self.prs.core_properties.title = f"{self.T['code']} {self.T['name']}"
        self.prs.core_properties.author = "slide-stop-slop"
        self.prs.save(str(path))


# Peran tiap slide sudah diketahui generator, jadi ditulis sebagai override.
ROLES = {
    1: "cover", 2: "toc", 3: "toc", 4: "section", 5: "text", 6: "text", 7: "text_2col",
    8: "image_text", 9: "columns_2", 10: "columns_3", 11: "columns_4", 12: "grid_2x3",
    13: "stats_3", 14: "stats_4", 15: "process", 16: "process", 17: "process", 18: "table",
    19: "quote", 20: "big_number", 21: "statement", 22: "closing",
}
LOCKED = {15: 3, 16: 4, 17: 5}


def overrides_for(manifest, items) -> dict:
    slides = {}
    for idx, role in ROLES.items():
        ov = {"role": role, "action": "keep_last" if role == "closing" else "use",
              "reason": "peran ditetapkan generator tema"}
        if idx in LOCKED:
            ov["min_items"] = ov["max_items"] = LOCKED[idx]
        if role in ("text", "text_2col", "image_text", "big_number", "statement", "quote", "section"):
            ov["items"] = None
        if idx in items:
            ov["items"] = items[idx]
        if role == "closing":
            src = next(x for x in manifest["slides"] if x["index"] == idx)
            extra = sorted((x for x in src["slots"] if x["kind"] == "text" and x["role"] != "title"),
                           key=lambda x: x["box_in"][1])
            ov["slots"] = {str(x["id"]): {"role": r} for x, r in zip(extra, ("subtitle", "contact"))}
        slides[str(idx)] = ov
    return {"slides": slides}


def build_theme(code: str) -> dict:
    T = THEMES[code]
    out = HERE / f"{code}.pptx"
    builder = Builder(code)
    builder.build(out)
    m = inv.build_manifest(out, {"code": code, "name": T["name"], "category": "ORI",
                                 "source": "slide-stop-slop (orisinal)", "url": None, "attribution": None})
    inv.apply_overrides(m, overrides_for(m, builder.items))
    m["based_on"] = T["based_on"]
    m["template_file"] = f"themes/{code}.pptx"
    inv.prune_dropped(m)
    inv.summarize(m)
    mp = ROOT / "catalog" / "manifests" / f"{code}.json"
    mp.write_text(inv.dump_json(m) + "\n", encoding="utf-8")
    return m


def main(argv=None) -> int:
    codes = (argv if argv is not None else sys.argv[1:]) or list(THEMES)
    for code in codes:
        if code not in THEMES:
            print(f"[ERROR] tema tidak dikenal: {code}", file=sys.stderr)
            return 2
        m = build_theme(code)
        print(f"{code}: themes/{code}.pptx, catalog/manifests/{code}.json")
        inv.print_summary(m, out=sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
