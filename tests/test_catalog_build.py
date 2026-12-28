"""Jalankan alur CLI untuk semua desain yang tampil di katalog."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_deck as bd
import validate_deck as vd
import package_skill


def sample(code):
    slides = [{"type": "cover", "title": "Energi" if code == "ENR" else "Program kerja",
               "subtitle": "Rencana tim"}]
    count = {"IND": 3, "HOS": 3, "ARV": 2, "CHS": 2, "SCH": 3, "MED": 3, "ENR": 4}[code]
    slides.append({"type": "process" if code == "ENR" else "columns",
                   "title": "Tim menyusun rencana kerja",
                   "items": [{"heading": h, "body": "Tim meninjau hasil."}
                             for h in ["Data", "Tujuan", "Jadwal", "Evaluasi"][:count]]})
    for slide in slides:
        slide["notes"] = "Jelaskan tujuan pertemuan kepada peserta dan minta mereka menyampaikan usulan untuk rencana kerja."
    return {"slides": slides}


class CatalogBuildTest(unittest.TestCase):
    def test_public_templates(self):
        entries = json.loads((ROOT / "catalog/catalog.json").read_text())["templates"]
        files = set(package_skill.files())
        with tempfile.TemporaryDirectory() as temp:
            for entry in entries:
                if not entry.get("previews"):
                    continue
                code = entry["code"]
                with self.subTest(code=code):
                    for n in entry["previews"]:
                        self.assertIn(ROOT / "docs/assets" / code.lower() / f"{n}.png", files)
                    story = Path(temp) / "story.json"
                    story.write_text(json.dumps(sample(code)))
                    out = Path(temp) / f"{code}.pptx"
                    self.assertEqual(bd.main([code, str(story), "-o", str(out)]), 0)
                    self.assertEqual(vd.main([str(out)]), 0)
