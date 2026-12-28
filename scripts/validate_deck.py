#!/usr/bin/env python3
"""Validator anti-slop untuk deck .pptx hasil build_deck.py (atau hasil revisi).

Deck wajib lulus (tanpa ERROR) sebelum dikirim ke user. PERINGATAN boleh
tersisa, tetapi harus dibaca dan, bila relevan, disampaikan ke user.

Pemeriksaan:
  sisa-contoh     teks contoh template yang belum diganti (hash manifest + pola umum)
  slot-kosong     placeholder kosong; penanda [perlu data] yang belum diisi
  muat            teks atau tabel yang tidak muat (laporan build + perkiraan ulang)
  tabrakan        tabel atau teks menabrak shape teks lain, atau keluar dari slide
  keragaman       slide contoh yang sama lebih dari 2 kali berturut-turut, atau terlalu dominan
  ritme           jenis slide yang sama lebih dari 2 kali berturut-turut, atau lebih dari
                  3 slide teks berturut-turut tanpa visual, angka, atau tabel
  catatan         slide tanpa catatan pembicara (wajib kecuali daftar pustaka dan penutup)
  gambar-sumber   foto/ilustrasi tanpa keterangan sumber
  atribusi        slide Thanks/atribusi template harus terakhir dan tidak muncul di slide lain
  ukuran-huruf    huruf di bawah batas minimum (default 10.5 pt)
  gaya            emoji, pembuka klise, LaTeX mentah, judul berupa label, pola 3 bullet
  font            font yang mungkin belum terpasang di komputer user (info)

Contoh:
    python3 scripts/validate_deck.py deck.pptx
    python3 scripts/validate_deck.py deck.pptx --manifest catalog/manifests/AKD-001.json --render preview/
    python3 scripts/validate_deck.py deck.pptx --json

Laporan build dicari otomatis di <deck>.build.json. Manifest dicari dari kode
template di laporan build (catalog/manifests/<KODE>.json) bila --manifest tidak diberikan.

Kode keluar: 0 lulus, 1 ada ERROR, 2 input tidak valid.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_deck as bd  # noqa: E402
import inventory_template as inv  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
A = inv.A

MIN_FONT_PT = 10.5
MAX_CONSECUTIVE = 2
MAX_SOURCE_SHARE = 0.4

# Teks contoh yang sering muncul di template gratis (Slidesgo, Canva, dll).
SAMPLE_PATTERNS = [
    r"lorem ipsum", r"\b2xxx\b", r"\b20xx\b", r"youremail@", r"your ?company",
    r"\+?00 ?000 ?000", r"mercury is (the|a)\b", r"venus (has|is)\b", r"jupiter is\b",
    r"saturn is\b", r"mars is\b", r"neptune is\b", r"despite being red", r"someone famous",
    r"you can (describe|replace|enter|speak|talk|use this)", r"insert your", r"add (a|the|your) (title|text)",
    r"click to (add|edit)", r"write (a|your) (title|text|subtitle) here", r"\bpresentation template\b",
    r"\bthis template\b", r"\bsubtitle here\b", r"\bplaceholder\b",
]
CREDIT_PATTERN = r"slidesgo|freepik|flaticon|storyset|created by|keep this slide"
CLOSING_WORDS = r"terima kasih|thank|tanya jawab|question|diskusi|kontak|contact"
CLICHE_PATTERNS = [
    r"\bdi era (digital|modern|globalisasi|serba)\b", r"\bmari kita\b", r"^selain itu,", r"\bpenting untuk dicatat\b",
    r"\bperlu diingat bahwa\b", r"\bdalam dunia yang\b", r"\btidak dapat dipungkiri\b",
    r"\bseiring (dengan )?perkembangan (zaman|teknologi)\b", r"\bin today'?s (fast-paced|digital|modern)\b",
    r"\blet'?s (dive|explore)\b", r"\bdelve\b", r"\bit is important to note\b", r"\bunlock(ing)? the (power|potential)\b",
    r"\bgame[- ]changer\b",
]
EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF☀-⛿⭐⭕✅❌✨➡❗❓‼⁉]"
)
LATEX_RE = re.compile(r"\$[^$\n]{1,80}\$|\\(frac|alpha|beta|gamma|geq|leq|pm|times|sqrt|chi|mu|sigma)\b|\^\{|_\{")
MISSING_RE = re.compile(r"\[perlu data[^\]]*\]", re.I)
CAPTION_RE = re.compile(r"^\s*(sumber|source|ilustrasi dibuat dengan ai|gambar|foto|image|credit)\b", re.I | re.M)
LABEL_TYPES = {"text", "columns", "stats", "process", "hierarchy", "table", "image"}
NOTES_EXEMPT_TYPES = {"references", "closing"}
NOTES_MIN_WORDS = 8
TEXT_LIKE_TYPES = {"text", "quote", "statement"}
MAX_SAME_TYPE = 2
MAX_TEXT_RUN = 3
REFERENCES_TITLE_RE = re.compile(r"^\s*(daftar pustaka|referensi|references|bibliography)\b", re.I)


class ValidateError(Exception):
    pass


class Findings:
    def __init__(self):
        self.items = []

    def add(self, level, check, slide, message, shape=None):
        self.items.append({"level": level, "check": check, "slide": slide, "shape": shape, "message": message})

    def error(self, *a, **k):
        self.add("error", *a, **k)

    def warn(self, *a, **k):
        self.add("warning", *a, **k)

    def info(self, *a, **k):
        self.add("info", *a, **k)

    def count(self, level):
        return sum(1 for f in self.items if f["level"] == level)


# ---------------------------------------------------------------- bantu

def shape_paras(sh):
    """[(teks, bullet?)] per paragraf, bullet hanya yang eksplisit di pPr."""
    out = []
    for p in sh.text_frame.paragraphs:
        text = "".join(r.text for r in p.runs) or p.text
        ppr = p._p.find(f"{A}pPr")
        bullet = ppr is not None and (ppr.find(f"{A}buChar") is not None or ppr.find(f"{A}buAutoNum") is not None)
        out.append((text, bullet))
    return out


def run_sizes(sh, default_pt):
    """Ukuran efektif tiap run yang berisi teks (pt)."""
    sizes = []
    for p in sh._element.iter(f"{A}p"):
        for r in p.iter(f"{A}r"):
            t = r.find(f"{A}t")
            if t is None or not (t.text or "").strip():
                continue
            rpr = r.find(f"{A}rPr")
            if rpr is not None and rpr.get("sz"):
                sizes.append(int(rpr.get("sz")) / 100)
            else:
                sizes.append(default_pt)
    return sizes


def overlap_area(a, b):
    w = min(a.x + a.w, b.x + b.w) - max(a.x, b.x)
    h = min(a.y + a.h, b.y + b.h) - max(a.y, b.y)
    return w * h if w > 0 and h > 0 else 0.0


def is_table(sh):
    return getattr(sh, "has_table", False) and sh.has_table


def slide_signature(slide):
    """Layout + posisi shape top-level. Slide dari slide contoh yang sama berbagi
    posisi shape walaupun sebagian item dibuang."""
    boxes = frozenset(
        (sh.name, round(inv.emu_in(sh.left), 1), round(inv.emu_in(sh.top), 1))
        for sh in slide.shapes if sh.name != "slidestopslop-caption" and sh.left is not None)
    return slide.slide_layout.name, boxes


def same_source(a, b) -> bool:
    if a[0] != b[0] or min(len(a[1]), len(b[1])) < 3:
        return False
    return len(a[1] & b[1]) / min(len(a[1]), len(b[1])) >= 0.8


def _read_json(path: Path, what: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValidateError(f"{what} tidak bisa dibaca ({path}): {e}") from e


def load_inputs(deck: Path, manifest_path: Path | None, report_path: Path | None):
    if not deck.exists():
        raise ValidateError(f"deck tidak ditemukan: {deck}")
    report = None
    rp = report_path or deck.with_suffix(".build.json")
    if rp.exists():
        report = _read_json(rp, "laporan build")
    elif report_path:
        raise ValidateError(f"laporan build tidak ditemukan: {report_path}")
    manifest = None
    if manifest_path:
        manifest = _read_json(manifest_path, "manifest")
    elif report and report.get("template"):
        guess = ROOT / "catalog" / "manifests" / f"{report['template']}.json"
        if guess.exists():
            manifest = _read_json(guess, "manifest")
    return report, manifest


# ---------------------------------------------------------------- validasi

def check_rhythm(types, F):
    """Peringatan bila jenis slide monoton. `types[k]` adalah jenis slide k+1."""
    run = 1
    for k in range(1, len(types)):
        run = run + 1 if types[k] == types[k - 1] and types[k] != "references" else 1
        if run == MAX_SAME_TYPE + 1:
            F.warn("ritme", k + 1, f"jenis slide \"{types[k]}\" dipakai {run} kali berturut-turut; "
                                   "selingi dengan jenis lain")
    run = 0
    for k, t in enumerate(types):
        run = run + 1 if t in TEXT_LIKE_TYPES else 0
        if run == MAX_TEXT_RUN + 1:
            F.warn("ritme", k + 1, f"{run} slide teks berturut-turut; selingi dengan visual, angka, atau tabel")


def validate(deck: Path, manifest=None, report=None, min_font_pt=MIN_FONT_PT) -> Findings:
    prs = Presentation(str(deck))
    F = Findings()
    W, H = inv.emu_in(prs.slide_width), inv.emu_in(prs.slide_height)
    _, theme_fonts = inv.read_theme(prs)
    slides = list(prs.slides)
    n_slides = len(slides)
    rep_slides = {s["n"]: s for s in (report or {}).get("slides", [])}
    if report and len(rep_slides) != n_slides:
        F.warn("muat", None, f"laporan build punya {len(rep_slides)} slide, deck punya {n_slides}; "
                            "deck sudah diubah sesudah build, pemeriksaan memakai perkiraan ulang")
        rep_slides = {}
    sample_hashes = set((manifest or {}).get("sample_text_hashes", []))
    per_slide = (manifest or {}).get("attribution") == "credit_each_slide"
    credit_line = inv.norm_text("This template has been created by Slidesgo")
    keep_thanks = bool(manifest and manifest.get("attribution") == "keep_thanks_slide")
    keep_last_src = set(((manifest or {}).get("summary") or {}).get("keep_last") or [])
    min_font = float((manifest or {}).get("min_font_pt") or min_font_pt)

    sources = {s["index"]: s for s in (manifest or {}).get("slides", [])}
    bullet_counts = []
    titles = {}
    for n, slide in enumerate(slides, start=1):
        rs = rep_slides.get(n, {})
        is_last = n == n_slides
        texts = []          # (shape, box, text)
        tables = []
        slide_text = []
        for sh, box, top_id, path in inv.walk(slide.shapes):
            if is_table(sh):
                tables.append((sh, box))
                for cell_text in (c.text for row in sh.table.rows for c in row.cells):
                    slide_text.append(cell_text)
                continue
            if not sh.has_text_frame:
                continue
            text = sh.text_frame.text
            slide_text.append(text)
            if text.strip():
                texts.append((sh, box, text))
            elif sh.is_placeholder:
                pt = sh.placeholder_format.type
                if pt not in (PP_PLACEHOLDER.SLIDE_NUMBER, PP_PLACEHOLDER.DATE,
                              PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.HEADER):
                    F.error("slot-kosong", n, "placeholder kosong; isi atau hapus", sh.shape_id)
        all_text = "\n".join(slide_text)

        if per_slide and not any(inv.norm_text(t) == credit_line for _, _, t in texts):
            F.error("atribusi", n, "kredit infografik Slidesgo hilang")
        # --- sisa teks contoh dan atribusi
        for sh, box, text in texts:
            norm = inv.norm_text(text)
            credit = re.search(CREDIT_PATTERN, norm)
            if credit:
                if not is_last and not (per_slide and norm == credit_line):
                    F.error("atribusi", n, "kredit template hanya boleh di slide terakhir (bukan watermark)", sh.shape_id)
                continue
            words = inv.word_count(text)
            if sample_hashes and (words >= 3 or len(norm) >= 15) and inv.text_hash(text) in sample_hashes:
                F.error("sisa-contoh", n, f"teks contoh template belum diganti: \"{text.strip()[:60]}\"", sh.shape_id)
                continue
            for pat in SAMPLE_PATTERNS:
                m = re.search(pat, norm)
                if m:
                    F.error("sisa-contoh", n, f"pola teks contoh \"{m.group(0)}\" di \"{text.strip()[:60]}\"", sh.shape_id)
                    break
        if slide.has_notes_slide:
            notes = inv.norm_text(slide.notes_slide.notes_text_frame.text)
            for pat in SAMPLE_PATTERNS:
                m = re.search(pat, notes)
                if m:
                    F.error("sisa-contoh", n, f"catatan pembicara berisi teks contoh \"{m.group(0)}\"")
                    break
        for m in MISSING_RE.finditer(all_text):
            F.warn("slot-kosong", n, f"penanda {m.group(0)} belum diisi; sebutkan ke user")

        # --- ukuran huruf
        for sh, box, text in texts:
            if (is_last and re.search(CREDIT_PATTERN, inv.norm_text(text))) or (per_slide and inv.norm_text(text) == credit_line):
                continue
            style = inv.resolve_style(sh, theme_fonts)
            sizes = run_sizes(sh, style["font_pt"])
            if sizes and min(sizes) < min_font - 0.05:
                F.error("ukuran-huruf", n, f"huruf {min(sizes):g} pt < {min_font:g} pt: \"{text.strip()[:40]}\"", sh.shape_id)
        for sh, box in tables:
            small = [int(r.get("sz")) / 100 for r in sh._element.iter(f"{A}rPr") if r.get("sz")]
            if small and min(small) < min_font - 0.05:
                F.error("ukuran-huruf", n, f"huruf tabel {min(small):g} pt < {min_font:g} pt", sh.shape_id)

        # --- muat: laporan build
        for p in rs.get("problems", []):
            F.error("muat", n, p)
        filled = {str(k): "\n".join(t for t, _ in v) for k, v in (rs.get("filled") or {}).items()}

        # --- muat: perkiraan ulang untuk teks yang tidak dicek builder
        for sh, box, text in texts:
            if box is None or filled.get(str(sh.shape_id)) == text.replace("\v", "\n"):
                continue
            if re.search(CREDIT_PATTERN, inv.norm_text(text)) or sh.name == "slidestopslop-caption":
                continue
            ins, autofit = inv.body_props(sh)
            if autofit == "shrink":
                continue
            style = inv.resolve_style(sh, theme_fonts)
            sizes = run_sizes(sh, style["font_pt"])
            if sizes:
                style = dict(style, font_pt=max(sizes))
            bp = sh._element.find(f".//{A}bodyPr")
            if bp is not None and bp.get("wrap") == "none":
                # tanpa pemenggalan: tiap paragraf satu baris, yang penting tidak lewat tepi kanan
                char_w = style["font_pt"] / 72 * inv.CHAR_W_REGULAR
                widest = max(bd.visual_len(t) for t, _ in shape_paras(sh)) * char_w + ins["l"] + ins["r"]
                if box.x + widest > W + 0.05:
                    F.warn("muat", n, f"teks satu baris melewati tepi kanan slide: \"{text.strip()[:40]}\"",
                           sh.shape_id)
                continue
            if autofit == "grow":
                # kotak ikut memanjang; batasnya tepi bawah slide
                box = inv.Box(box.x, box.y, box.w, max(box.h, H - 0.1 - box.y))
            cap = inv.estimate_capacity(box, style, ins, "")
            lines = bd.estimate_lines(shape_paras(sh), cap["chars_per_line"])
            # toleransi: perkiraan kasar, jadi hanya kelebihan yang jelas dilaporkan
            if lines > cap["max_lines"] + max(1, math.ceil(cap["max_lines"] * 0.2)):
                F.warn("muat", n, f"teks mungkin meluber ({lines}/{cap['max_lines']} baris): "
                                  f"\"{text.strip()[:40]}\"; cek render", sh.shape_id)

        # --- tabrakan dan batas slide
        for sh, box in tables:
            if box is None:
                continue
            if box.y + box.h > H - 0.05:
                F.error("tabrakan", n, f"tabel melewati batas bawah slide ({box.y + box.h:.2f}/{H:.2f} in)", sh.shape_id)
            for osh, obox, otext in texts:
                if obox is None:
                    continue
                if overlap_area(box, obox) > 0.05 * max(obox.w * obox.h, 1e-6):
                    F.error("tabrakan", n, f"tabel menabrak teks \"{otext.strip()[:30]}\"", sh.shape_id)
        for i, (sh, box, text) in enumerate(texts):
            if box is None:
                continue
            if box.x < -0.05 or box.y < -0.05 or box.x + box.w > W + 0.05 or box.y + box.h > H + 0.05:
                F.warn("tabrakan", n, f"kotak teks keluar dari slide: \"{text.strip()[:30]}\"", sh.shape_id)
            for osh, obox, otext in texts[i + 1:]:
                if obox is None:
                    continue
                small = min(box.w * box.h, obox.w * obox.h)
                if small > 0 and overlap_area(box, obox) > 0.3 * small:
                    F.warn("tabrakan", n, f"dua kotak teks bertumpuk: \"{text.strip()[:25]}\" dan "
                                          f"\"{otext.strip()[:25]}\"; cek render", sh.shape_id)

        # --- gambar tanpa sumber
        for sh, box, top_id, path in inv.walk(slide.shapes):
            if sh.shape_type != MSO_SHAPE_TYPE.PICTURE or box is None:
                continue
            if box.w * box.h < 0.03 * W * H or not inv._is_photo(sh):
                continue
            if not CAPTION_RE.search(all_text):
                F.error("gambar-sumber", n, "foto/ilustrasi tanpa keterangan sumber "
                                            "(tulis 'Sumber: ...' atau 'Ilustrasi dibuat dengan AI (...)')", sh.shape_id)

        # --- gaya
        for sh, box, text in texts:
            if EMOJI_RE.search(text):
                F.error("gaya", n, f"emoji di \"{text.strip()[:40]}\"", sh.shape_id)
            if LATEX_RE.search(text):
                F.error("gaya", n, f"LaTeX mentah di \"{text.strip()[:40]}\"; pakai Unicode (≥, ±, I²)", sh.shape_id)
            norm = inv.norm_text(text)
            for pat in CLICHE_PATTERNS:
                m = re.search(pat, norm, flags=re.M)
                if m:
                    F.warn("gaya", n, f"frasa klise \"{m.group(0)}\"", sh.shape_id)
        bullets = sum(1 for sh, box, text in texts for _, b in shape_paras(sh) if b)
        if bullets:
            bullet_counts.append(bullets)
        title = rs.get("title")
        if title is None and slide.shapes.title is not None and slide.shapes.title.has_text_frame:
            # MED memakai placeholder TITLE untuk angka, tanpa judul slide.
            placeholder = slide.shapes.title
            slots = sources.get(rs.get("source"), {}).get("slots", [])
            if not any(s["id"] == placeholder.shape_id and s["role"] == "number" for s in slots):
                title = placeholder.text_frame.text
        if title:
            key = re.sub(r"\s*\(lanjutan\)\s*$", "", title.strip().lower())
            titles.setdefault(key, []).append(n)
            if rs.get("type") in LABEL_TYPES and len(title.split()) <= 2:
                F.warn("gaya", n, f"judul \"{title}\" berupa label; tulis sebagai klaim")

        # --- catatan pembicara
        if rs:
            exempt = rs.get("type") in NOTES_EXEMPT_TYPES
        else:
            exempt = is_last or bool(title and REFERENCES_TITLE_RE.match(title))
        if not exempt:
            notes = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
            if not notes:
                F.error("catatan", n, "catatan pembicara kosong; tulis apa yang diucapkan di slide ini")
            elif inv.word_count(notes) < NOTES_MIN_WORDS:
                F.warn("catatan", n, "catatan pembicara terlalu singkat untuk dibacakan")

    # --- keragaman
    if rep_slides:
        seq = [(rep_slides[n]["source"], rep_slides[n]["type"]) for n in sorted(rep_slides)]
    else:
        seq = [(slide_signature(s), None) for s in slides]
    same = (lambda a, b: a == b) if rep_slides else same_source
    run = 1
    for k in range(1, len(seq)):
        run = run + 1 if same(seq[k][0], seq[k - 1][0]) else 1
        if run > MAX_CONSECUTIVE:
            F.error("keragaman", k + 1, f"slide contoh yang sama dipakai {run} kali berturut-turut")
    content = [s for s, t in seq if t not in ("section", "references", "closing", "cover", "toc")]
    if rep_slides and len(content) >= 8:
        for src in set(content):
            share = content.count(src) / len(content)
            if share > MAX_SOURCE_SHARE:
                label = f"slide contoh {src}" if rep_slides else "satu layout"
                F.warn("keragaman", None, f"{label} dipakai untuk {share:.0%} slide isi; variasikan")
    # --- ritme: jenis slide (butuh laporan build)
    if rep_slides:
        check_rhythm([rep_slides[n]["type"] for n in sorted(rep_slides)], F)

    if len(bullet_counts) >= 4 and len(set(bullet_counts)) == 1 and bullet_counts[0] == 3:
        F.warn("gaya", None, "semua slide berbullet berisi tepat 3 bullet; sesuaikan jumlah dengan isi")
    for key, ns in titles.items():
        if len(ns) > 1 and key not in ("daftar pustaka", "references"):
            F.warn("gaya", ns[1], f"judul sama dengan slide {ns[0]}: \"{key}\"")

    # --- atribusi
    if keep_thanks and n_slides:
        last_ok = False
        if rep_slides:
            last_ok = rep_slides[n_slides]["source"] in keep_last_src
        if not last_ok:
            # kredit Slidesgo sering ditaruh di layout slide Thanks, bukan di slidenya
            last = slides[-1]
            last_text = "\n".join(sh.text_frame.text
                                  for shapes in (last.shapes, last.slide_layout.shapes)
                                  for sh, *_ in inv.walk(shapes) if sh.has_text_frame)
            last_ok = bool(re.search(CREDIT_PATTERN, inv.norm_text(last_text)))
        if not last_ok:
            closing_layouts = {s["layout"] for s in manifest.get("slides", []) if s["index"] in keep_last_src}
            last_ok = (slides[-1].slide_layout.name in closing_layouts
                       and bool(re.search(CLOSING_WORDS, inv.norm_text(last_text))))
        if not last_ok:
            F.error("atribusi", n_slides, "template mensyaratkan slide Thanks/atribusi sebagai slide terakhir")

    # --- font
    if manifest:
        fallbacks = (manifest.get("theme") or {}).get("font_fallbacks") or {}
        if fallbacks:
            F.info("font", None, "font non-sistem: " + ", ".join(sorted(fallbacks)) +
                   ". Sarankan user memasangnya dari Google Fonts; tanpa itu PowerPoint memakai pengganti.")
    if not manifest:
        F.info("sisa-contoh", None, "manifest tidak ditemukan; cek teks contoh hanya memakai pola umum")
    return F


# ---------------------------------------------------------------- CLI

def print_findings(F: Findings, out=sys.stdout):
    tag = {"error": "ERROR", "warning": "PERINGATAN", "info": "INFO"}
    order = {"error": 0, "warning": 1, "info": 2}
    for f in sorted(F.items, key=lambda f: (order[f["level"]], f["slide"] or 0)):
        where = f"slide {f['slide']}" if f["slide"] else "deck"
        if f["shape"]:
            where += f" (shape {f['shape']})"
        print(f"[{tag[f['level']]}] {f['check']} | {where}: {f['message']}", file=out)
    status = "LULUS" if not F.count("error") else "GAGAL"
    print(f"{status}: {F.count('error')} error, {F.count('warning')} peringatan", file=out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck", type=Path)
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--report", type=Path, help="laporan build (default: <deck>.build.json)")
    ap.add_argument("--min-font", type=float, default=MIN_FONT_PT)
    ap.add_argument("--render", type=Path, metavar="DIR", help="render PNG + lembar kontak ke DIR")
    ap.add_argument("--json", action="store_true", help="keluaran JSON")
    args = ap.parse_args(argv)
    try:
        report, manifest = load_inputs(args.deck, args.manifest, args.report)
        F = validate(args.deck, manifest, report, args.min_font)
    except ValidateError as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2
    rendered = None
    if args.render:
        import render_preview
        try:
            rendered = render_preview.render(args.deck, args.render)
        except render_preview.RenderError as e:
            F.warn("render", None, f"render gagal: {e}")
    if args.json:
        out = {"passed": not F.count("error"), "findings": F.items}
        if rendered:
            out["render"] = {k: [str(p) for p in v] if isinstance(v, list) else str(v) for k, v in rendered.items()}
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print_findings(F)
        if rendered:
            for s in rendered["sheets"]:
                print(f"lembar kontak: {s}")
    return 1 if F.count("error") else 0


if __name__ == "__main__":
    sys.exit(main())
