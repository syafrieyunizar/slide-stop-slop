#!/usr/bin/env python3
"""Buat SKILL.md dari AGENTS.md dan kemas paket skill slidestopslop.zip.

AGENTS.md adalah sumber instruksi. SKILL.md = frontmatter skill Claude +
catatan lokasi + isi AGENTS.md, jadi keduanya tidak pernah berbeda isi.

Contoh:
    python3 scripts/package_skill.py            # tulis SKILL.md + dist/slidestopslop.zip
    python3 scripts/package_skill.py --check    # gagal bila SKILL.md tidak sinkron
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "slidestopslop"

FRONTMATTER = """---
name: slidestopslop
description: >-
  Membuat presentasi PowerPoint (.pptx) yang tidak terbaca seperti buatan AI dari permintaan user,
  memakai desain template secara utuh (template bawaan atau unggahan user), dengan isi
  yang tertata, ritme slide bervariasi, dan catatan pembicara di setiap slide, tanpa batas jumlah slide. Default arketipe medis (laporan kasus, referat, journal reading) dan arketipe
  umum (pitch, laporan proyek, materi ajar, seminar, sosialisasi, KPI, workshop, rapat). Termasuk
  validator anti-slop dan render pemeriksaan. Gunakan saat user mengetik /slidestopslop, mengirim
  tautan repo syafrieyunizar/slide-stop-slop, atau meminta slide/presentasi/PPTX dengan template.
license: MIT untuk kode dan tema orisinal. Lihat LICENSE untuk template pihak ketiga.
---

"""

SKILL_NOTE = """> **Lokasi file.** Dalam paket skill, semua path di bawah relatif terhadap folder tempat
> SKILL.md ini berada. Lewati langkah `git clone`: script, katalog, tema, dan referensi sudah ada
> di folder skill. Jalankan perintah dari folder itu (`cd` ke sana dulu).

"""

INCLUDE = [
    "AGENTS.md", "SKILL.md", "README.md", "LICENSE", "DESIGN.md",
    "scripts/*.py", "references/*.md", "catalog/catalog.json", "catalog/manifests/*.json",
    "catalog/overrides/*.json", "themes/build_themes.py",
    "examples/*/storyline.json",
]


def skill_text() -> str:
    body = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    return FRONTMATTER + SKILL_NOTE + body


def files() -> list[Path]:
    out = []
    for pattern in INCLUDE:
        out += sorted(p for p in ROOT.glob(pattern) if p.is_file())
    # Hanya sertakan file yang tercantum dalam katalog, termasuk pratinjau terpilih.
    catalog = json.loads((ROOT / "catalog/catalog.json").read_text(encoding="utf-8"))
    for entry in catalog["templates"]:
        if not entry.get("template_file"):
            continue
        out.append(ROOT / entry["template_file"])
        folder = ROOT / "docs/assets" / entry["code"].lower()
        out.extend(folder / f"{number}.png" for number in entry.get("previews", {}))
    return out


def build_zip(dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files():
            z.write(f, f"{NAME}/{f.relative_to(ROOT).as_posix()}")
    return dest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="hanya cek SKILL.md sinkron dengan AGENTS.md")
    ap.add_argument("-o", "--output", type=Path, default=ROOT / "dist" / f"{NAME}.zip")
    args = ap.parse_args(argv)
    skill = ROOT / "SKILL.md"
    text = skill_text()
    if args.check:
        if not skill.exists() or skill.read_text(encoding="utf-8") != text:
            print("SKILL.md tidak sinkron dengan AGENTS.md; jalankan scripts/package_skill.py", file=sys.stderr)
            return 1
        print("SKILL.md sinkron")
        return 0
    skill.write_text(text, encoding="utf-8")
    z = build_zip(args.output)
    print(f"SKILL.md ditulis; paket: {z} ({len(files())} file)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
