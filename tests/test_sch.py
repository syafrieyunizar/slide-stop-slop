"""Integrasi SCH dari katalog, paket skill, dan CLI."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_deck as bd
import build_gallery
import match_template
import package_skill
import validate_deck


class SchoolTemplateTest(unittest.TestCase):
    def test_preview_files_in_package(self):
        entry = bd.catalog_entry("SCH")
        files = set(package_skill.files())
        template = ROOT / entry["template_file"]
        self.assertIn(template, files)
        self.assertEqual(match_template.inspect(template)["catalog_match"]["code"], "SCH")
        html = build_gallery.render()
        self.assertEqual(len(entry["previews"]), 7)
        for n in entry["previews"]:
            image = f"assets/sch/{n}.png"
            self.assertIn(ROOT / "docs" / image, files)
            self.assertIn(f'src="{image}"', html)

    def test_code_without_upload(self):
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / "story.json"
            out = Path(tmp) / "deck.pptx"
            story.write_text(json.dumps({"slides": [
                {"type": "cover", "title": "Program literasi sekolah",
                 "notes": "Tanyakan buku yang terakhir dibaca para siswa sebelum membuka sesi diskusi kelas."},
                {"type": "closing", "title": "Diskusi", "contact": "Tim literasi"},
            ]}))
            self.assertEqual(bd.main(["sch", str(story), "-o", str(out)]), 0)
            deck = Presentation(out)
            self.assertEqual(len(deck.slides), 2)
            texts = [" ".join(sh.text for sh in slide.shapes if sh.has_text_frame) for slide in deck.slides]
            self.assertIn("Sumber: Template SCH", texts[0])
            self.assertIn("Tim literasi", texts[-1])
            self.assertIn("Slidesgo", texts[-1])
            self.assertEqual(validate_deck.main([str(out)]), 0)
            self.assertEqual(bd.main(["AKD-001", str(story), "-o", str(out)]), 2)
