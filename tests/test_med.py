"""Uji kode publik MED dengan template bawaan."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_deck as bd  # noqa: E402
import build_gallery  # noqa: E402
import match_template
import package_skill  # noqa: E402
import validate_deck as vd  # noqa: E402


class MedTest(unittest.TestCase):
    def test_code_and_path(self):
        template = ROOT / "themes/ORI-AKD-01.pptx"
        by_code = bd.load_manifest(Path("ori-akd-01"), template)
        by_path = bd.load_manifest(ROOT / "catalog/manifests/ORI-AKD-01.json", template)
        self.assertEqual(by_code, by_path)
        with self.assertRaisesRegex(bd.BuildError, "tidak cocok dengan MED"):
            bd.load_manifest(Path("MED"), template)
        with self.assertRaisesRegex(bd.BuildError, "tidak dikenal"):
            bd.load_manifest(Path("NO-SUCH-CODE"), template)

    def test_med_layouts(self):
        manifest = json.loads((ROOT / "catalog/manifests/MED.json").read_text())
        self.assertEqual(manifest["summary"]["keep_last"], [20])
        self.assertEqual(manifest["attribution"], "keep_thanks_slide")
        for spec, index in [
            (dict(type="toc", title="Agenda", items=[dict(heading="Topik")] * 6), 3),
            (dict(type="stats", items=[dict(number="5", body="Loket")] * 3), 10),
            (dict(type="closing", title=manifest["closing_title"]), 20),
        ]:
            src, plan = bd.choose_source(spec, manifest, [])
            self.assertEqual(src["index"], index)
            self.assertEqual(plan["problems"], [])

    def test_number_placeholder_is_not_a_title(self):
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[0])
        slide.shapes.title.text = "2"
        slot = {"id": slide.shapes.title.shape_id, "role": "number"}
        manifest = {"slides": [{"index": 10, "slots": [slot]}]}
        report = {"slides": [{"type": "stats", "source": 10, "n": 1}]}
        with tempfile.TemporaryDirectory() as d:
            deck = Path(d) / "stats.pptx"
            prs.save(deck)
            for role in ("number", "title"):
                slot["role"] = role
                findings = vd.validate(deck, manifest, report)
                self.assertEqual("berupa label" in str(findings.items), role == "title")

    def test_med_gallery_and_package(self):
        html = build_gallery.render()
        self.assertIn('href="#med"', html)
        self.assertIn('/slidestopslop MED preview', html)
        files = package_skill.files()
        self.assertIn(ROOT / "catalog/manifests/MED.json", files)
        entry = bd.catalog_entry("MED")
        template = ROOT / entry["template_file"]
        self.assertIn(template, files)
        self.assertEqual(match_template.inspect(template)["catalog_match"]["code"], "MED")
        self.assertEqual(len(entry["previews"]), 7)
        for number in entry["previews"]:
            image = f"assets/med/{number}.png"
            self.assertIn(ROOT / "docs" / image, files)
            self.assertIn(f'src="{image}"', html)
        self.assertEqual({p.name for p in files if p.suffix == ".pptx"},
                         {"IND.pptx", "HOS.pptx", "CHS.pptx", "ARV.pptx", "ENR.pptx", "SCH.pptx", "MED.pptx", "ORI-AKD-01.pptx", "ORI-PRY-01.pptx"})

    def test_med_without_upload(self):
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / "story.json"
            out = Path(tmp) / "deck.pptx"
            story.write_text(json.dumps({"slides": [
                {"type": "cover", "title": "Orientasi klinik",
                 "notes": "Ajak tim mengenali alur pelayanan dan mendiskusikan tugas setiap petugas selama kunjungan."}
            ]}))
            self.assertEqual(bd.main(["med", str(story), "-o", str(out)]), 0)
            slides = Presentation(out).slides
            self.assertEqual(len(slides), 2)
            self.assertTrue(any("Slidesgo" in sh.text for sh in slides[-1].slide_layout.shapes
                                if sh.has_text_frame))
            self.assertEqual(vd.main([str(out)]), 0)
