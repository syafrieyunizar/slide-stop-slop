"""Tes untuk scripts/match_template.py.

Jalankan: python3 -m unittest discover -s tests
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import inventory_template as inv  # noqa: E402
import match_template as mt  # noqa: E402
from test_inventory import build_fixture  # noqa: E402

REFERAT = [
    ("Pendahuluan", "Stroke iskemik menyumbang 87% kasus stroke [1]. Insidensi meningkat sejak 2010 [2]."),
    ("Diagnosis", "Diagnosis ditegakkan dengan CT kepala; tekanan darah 180/100 mmHg pada 40% pasien [3]."),
    ("Tatalaksana", "Alteplase 0,9 mg/kg dalam 4,5 jam menurunkan disabilitas (p<0,05) [4]."),
    ("Daftar Pustaka", "1. Powers WJ, et al. Stroke. 2019;50:e344-418."),
]


def build_format_example(path: Path):
    prs = Presentation()
    for title, body in REFERAT:
        s = prs.slides.add_slide(prs.slide_layouts[1])
        s.shapes.title.text = title
        s.placeholders[1].text = body
    prs.save(str(path))


class MatchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = Path(cls.tmp.name)
        cls.template = d / "template.pptx"
        build_fixture(cls.template)
        cls.example = d / "contoh.pptx"
        build_format_example(cls.example)
        cls.mdir = d / "manifests"
        cls.mdir.mkdir()
        m = inv.build_manifest(cls.template, {"code": "TST-001", "name": "Fixture"})
        (cls.mdir / "TST-001.json").write_text(json.dumps(m), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_template_matches_catalog(self):
        r = mt.inspect(self.template, self.mdir)
        self.assertEqual(r["kind"], "template_desain")
        self.assertEqual(r["catalog_match"]["code"], "TST-001")
        self.assertEqual(r["catalog_match"]["confidence"], 1.0)

    def test_unknown_template_gets_inventory_command(self):
        r = mt.inspect(self.template, Path(self.tmp.name) / "kosong")
        self.assertEqual(r["kind"], "template_desain")
        self.assertIsNone(r["catalog_match"])
        self.assertIn("inventory_template.py", r["next"])
        self.assertIn("--attribution keep_thanks_slide", r["next"])

    def test_format_example(self):
        r = mt.inspect(self.example, self.mdir)
        self.assertEqual(r["kind"], "contoh_format", r["signals"])
        self.assertIsNone(r["catalog_match"])

    def test_mixed_is_unclear(self):
        path = Path(self.tmp.name) / "campur.pptx"
        prs = Presentation(str(self.example))
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.shapes.add_textbox(Inches(1), Inches(1), Inches(6), Inches(1)).text_frame.text = \
            "This presentation template was created by Slidesgo"
        prs.save(str(path))
        self.assertEqual(mt.inspect(path, self.mdir)["kind"], "ragu")


if __name__ == "__main__":
    unittest.main()
