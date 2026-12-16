#!/usr/bin/env python3
"""Kenali file .pptx unggahan user: template desain, contoh format, atau ragu,
dan cocokkan template dengan katalog.

Agen menjalankan ini untuk setiap .pptx yang diunggah, sebelum membangun deck.

  template_desain   teks contoh, slide instruksi/resource, kredit template. Dipakai untuk tampilan.
  contoh_format     isi nyata (referat, laporan kasus, materi). Dipakai untuk struktur dan urutan.
  ragu              sinyal campuran. Agen WAJIB bertanya ke user sebelum membangun.

Untuk template desain, script mencari manifest katalog yang cocok (sidik struktur:
jumlah slide, urutan layout, hash judul slide contoh). Bila tidak ada, script
mencetak perintah inventaris untuk membuat manifest sementara.

Contoh:
    python3 scripts/match_template.py unggahan.pptx
    python3 scripts/match_template.py a.pptx b.pptx --json
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inventory_template as inv  # noqa: E402
from validate_deck import CREDIT_PATTERN, SAMPLE_PATTERNS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_DIR = ROOT / "catalog" / "manifests"

# Penanda isi nyata pada contoh format (medis dan umum).
CONTENT_PATTERNS = [
    r"\[\d+(?:[,–-]\d+)*\]", r"daftar pustaka", r"\breferences?\b", r"\banamnesis\b", r"\bidentitas pasien\b",
    r"\bpemeriksaan (fisik|penunjang)\b", r"\bdiagnosis\b", r"\btatalaksana\b", r"\btinjauan pustaka\b",
    r"\blaporan kasus\b", r"\breferat\b", r"\bjournal reading\b", r"\bp ?[<=] ?0[.,]\d+", r"\b\d+(?:[.,]\d+)? ?(mg|ml|mmhg|kg|cm|%)\b",
    r"\b(19|20)\d{2}\b",
]


def slide_texts(prs):
    out = []
    for slide in prs.slides:
        parts = [sh.text_frame.text for sh, *_ in inv.walk(slide.shapes) if sh.has_text_frame]
        for sh in slide.shapes:
            if getattr(sh, "has_table", False) and sh.has_table:
                parts += [c.text for row in sh.table.rows for c in row.cells]
        out.append(inv.norm_text("\n".join(parts)))
    return out


def classify(prs) -> tuple[str, list[str], dict]:
    texts = slide_texts(prs)
    n = max(1, len(texts))
    sample = sum(1 for t in texts if any(re.search(p, t) for p in SAMPLE_PATTERNS))
    resource = sum(1 for t in texts if inv.matches_any(t, inv.DROP_PATTERNS + inv.INSTRUCTION_PATTERNS))
    credit = any(re.search(CREDIT_PATTERN, t) for t in texts) or any(
        re.search(CREDIT_PATTERN, inv.norm_text(sh.text_frame.text))
        for layout in prs.slide_layouts for sh in layout.shapes if sh.has_text_frame)
    content = sum(1 for t in texts if sum(1 for p in CONTENT_PATTERNS if re.search(p, t)) >= 2)
    words = sum(inv.word_count(t) for t in texts) / n

    signals = []
    t_score = 0
    if sample:
        signals.append(f"{sample} slide berisi teks contoh template")
        t_score += 2 if sample >= 2 else 1
    if resource:
        signals.append(f"{resource} slide instruksi/resource/paket ikon")
        t_score += 2
    if credit:
        signals.append("ada kredit pembuat template (Slidesgo/Freepik/dll)")
        t_score += 2
    f_score = 0
    if content:
        signals.append(f"{content} slide berisi penanda isi nyata (sitasi, istilah klinis, angka bersatuan)")
        f_score += 2 if content >= 3 else 1
    if words >= 45 and not sample:
        signals.append(f"rata-rata {words:.0f} kata per slide tanpa teks contoh")
        f_score += 1

    if t_score >= 2 and f_score == 0:
        kind = "template_desain"
    elif f_score >= 2 and t_score <= 1:
        kind = "contoh_format"
    else:
        kind = "ragu"
    stats = {"slides": len(texts), "sample_slides": sample, "resource_slides": resource,
             "credit": credit, "content_slides": content, "words_per_slide": round(words, 1)}
    return kind, signals, stats


def match_catalog(prs, manifest_dir: Path = MANIFEST_DIR):
    w, h = inv.emu_in(prs.slide_width), inv.emu_in(prs.slide_height)
    fp = inv.fingerprint(prs, w, h)
    best = None
    for path in sorted(manifest_dir.glob("*.json")):
        m = json.loads(path.read_text(encoding="utf-8"))
        mf = m.get("fingerprint") or {}
        if mf.get("layout_sequence_sha256") == fp["layout_sequence_sha256"]:
            score = 1.0
        else:
            lay = difflib.SequenceMatcher(None, mf.get("layouts", []), fp["layouts"]).ratio()
            a, b = mf.get("title_hashes", []), fp["title_hashes"]
            pairs = [(x, y) for x, y in zip(a, b) if x or y]
            titles = sum(1 for x, y in pairs if x == y) / len(pairs) if pairs else 0.0
            size_ok = [round(v, 2) for v in m.get("slide_size_in", [])] == [round(w, 2), round(h, 2)]
            score = (0.5 * lay + 0.5 * titles) * (1.0 if size_ok else 0.5)
        if best is None or score > best[0]:
            best = (score, m.get("code"), path)
    if best is None or best[0] < 0.75:
        return None
    return {"code": best[1], "confidence": round(best[0], 2),
            "manifest": str(best[2].relative_to(ROOT)) if best[2].is_relative_to(ROOT) else str(best[2])}


def inspect(path: Path, manifest_dir: Path = MANIFEST_DIR) -> dict:
    prs = Presentation(str(path))
    kind, signals, stats = classify(prs)
    match = match_catalog(prs, manifest_dir)
    if match:
        kind = "template_desain"
        signals.insert(0, f"cocok dengan katalog {match['code']} (keyakinan {match['confidence']})")
    res = {"file": str(path), "kind": kind, "signals": signals, "stats": stats, "catalog_match": match}
    if kind == "template_desain":
        if match:
            res["next"] = f"bangun dengan manifest {match['manifest']}"
        else:
            attr = " --attribution keep_thanks_slide" if stats["credit"] else ""
            res["next"] = ("template belum ada di katalog; buat manifest sementara:\n"
                           f"python3 scripts/inventory_template.py \"{path}\" --code TMP-001 "
                           f"--name \"{path.stem}\"{attr} -o manifest-TMP-001.json --summary")
    elif kind == "contoh_format":
        res["next"] = "pakai urutan dan struktur bagiannya untuk storyline; desain tetap dari template"
    else:
        res["next"] = "tanyakan ke user: file ini template desain atau contoh format slide?"
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", type=Path, nargs="+")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    results = []
    for f in args.files:
        if not f.exists():
            print(f"[ERROR] file tidak ditemukan: {f}", file=sys.stderr)
            return 2
        results.append(inspect(f))
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0
    for r in results:
        print(f"{r['file']}: {r['kind']}")
        for s in r["signals"]:
            print(f"  - {s}")
        print(f"  lanjut: {r['next']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
