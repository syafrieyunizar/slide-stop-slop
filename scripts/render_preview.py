#!/usr/bin/env python3
"""Render deck .pptx ke PDF dan PNG per slide lewat LibreOffice, plus lembar kontak.

Dipakai agen untuk memeriksa hasil secara visual sebelum file dikirim, dan
untuk membuat PDF bila user memintanya.

Contoh:
    python3 scripts/render_preview.py deck.pptx -o preview/
    python3 scripts/render_preview.py deck.pptx -o preview/ --pdf-only

Hasil:
    preview/<deck>.pdf
    preview/slide-01.png, slide-02.png, ...
    preview/sheet-1.png, ...  (12 slide per lembar, 3 kolom)

Butuh: soffice (LibreOffice), pdftoppm (poppler-utils), Pillow.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


class RenderError(Exception):
    pass


def _need(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        raise RenderError(f"'{tool}' tidak ditemukan. Pasang LibreOffice dan poppler-utils.")
    return path


def to_pdf(pptx: Path, out_dir: Path, timeout: int = 240) -> Path:
    soffice = _need("soffice")
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as profile:
        # profil terpisah agar tidak bentrok dengan LibreOffice lain yang sedang jalan
        cmd = [soffice, f"-env:UserInstallation=file://{profile}", "--headless",
               "--convert-to", "pdf", "--outdir", str(out_dir), str(pptx)]
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired as e:
            raise RenderError(f"LibreOffice tidak selesai dalam {timeout} detik") from e
        except subprocess.CalledProcessError as e:
            raise RenderError(f"LibreOffice gagal: {e.stderr.decode(errors='ignore')[-300:]}") from e
    pdf = out_dir / (pptx.stem + ".pdf")
    if not pdf.exists():
        raise RenderError("PDF tidak terbentuk")
    return pdf


def to_png(pdf: Path, out_dir: Path, dpi: int = 64) -> list[Path]:
    pdftoppm = _need("pdftoppm")
    for old in out_dir.glob("slide-*.png"):
        old.unlink()
    subprocess.run([pdftoppm, "-r", str(dpi), "-png", str(pdf), str(out_dir / "slide")],
                   check=True, capture_output=True)
    pngs = sorted(out_dir.glob("slide-*.png"))
    # pdftoppm memberi nomor dengan lebar bervariasi (slide-1 / slide-01); seragamkan
    width = max(2, len(str(len(pngs))))
    out = []
    for p in pngs:
        n = int(p.stem.split("-")[-1])
        target = out_dir / f"slide-{n:0{width}d}.png"
        if p != target:
            p.rename(target)
        out.append(target)
    return sorted(out)


def contact_sheets(pngs: list[Path], out_dir: Path, per_sheet: int = 12, cols: int = 3) -> list[Path]:
    from PIL import Image, ImageDraw

    sheets = []
    for k in range(0, len(pngs), per_sheet):
        part = [Image.open(p).convert("RGB") for p in pngs[k:k + per_sheet]]
        w, h = part[0].size
        rows = (len(part) + cols - 1) // cols
        sheet = Image.new("RGB", (w * cols, h * rows), "white")
        draw = ImageDraw.Draw(sheet)
        for i, im in enumerate(part):
            x, y = (i % cols) * w, (i // cols) * h
            sheet.paste(im, (x, y))
            draw.rectangle([x, y, x + w - 1, y + h - 1], outline=(200, 200, 200))
            label = str(k + i + 1)
            draw.rectangle([x, y, x + 8 + 7 * len(label), y + 14], fill=(0, 0, 0))
            draw.text((x + 4, y + 2), label, fill=(255, 255, 255))
        path = out_dir / f"sheet-{k // per_sheet + 1}.png"
        sheet.save(path)
        sheets.append(path)
    return sheets


def render(pptx: Path, out_dir: Path, dpi: int = 64, pdf_only: bool = False) -> dict:
    pdf = to_pdf(pptx, out_dir)
    if pdf_only:
        return {"pdf": pdf, "slides": [], "sheets": []}
    pngs = to_png(pdf, out_dir, dpi)
    return {"pdf": pdf, "slides": pngs, "sheets": contact_sheets(pngs, out_dir)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck", type=Path)
    ap.add_argument("-o", "--out", type=Path, default=None, help="folder hasil (default: <deck>-preview/)")
    ap.add_argument("--dpi", type=int, default=64)
    ap.add_argument("--pdf-only", action="store_true")
    args = ap.parse_args(argv)
    out = args.out or args.deck.with_name(args.deck.stem + "-preview")
    try:
        res = render(args.deck, out, args.dpi, args.pdf_only)
    except RenderError as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2
    print(f"PDF: {res['pdf']}")
    if res["slides"]:
        print(f"{len(res['slides'])} PNG di {out}")
        for s in res["sheets"]:
            print(f"lembar kontak: {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
