"""Tes untuk scripts/inventory_template.py memakai template sintetis.

Jalankan: python3 -m unittest discover -s tests
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import inventory_template as inv  # noqa: E402


def _textbox(shapes, x, y, w, h, text, size=None):
    tb = shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.text_frame.text = text
    if size:
        for r in tb.text_frame.paragraphs[0].runs:
            r.font.size = Pt(size)
    return tb


def build_fixture(path: Path) -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
    title_layout, title_only, blank = prs.slide_layouts[0], prs.slide_layouts[5], prs.slide_layouts[6]

    s1 = prs.slides.add_slide(title_layout)
    s1.shapes.title.text = "Judul Contoh Template"
    s1.placeholders[1].text = "Subjudul contoh yang agak panjang"

    # 3 kolom: angka + judul kecil + isi, dengan ikon dalam grup
    s2 = prs.slides.add_slide(title_only)
    s2.shapes.title.text = "Tiga pilar"
    for k, x in enumerate((0.8, 3.8, 6.8)):
        _textbox(s2.shapes, x, 1.4, 2.4, 0.5, f"0{k + 1}", 24)
        _textbox(s2.shapes, x, 2.0, 2.4, 0.5, "Pilar", 18)
        _textbox(s2.shapes, x, 2.6, 2.4, 1.0, "Isi contoh pilar yang cukup panjang untuk dua baris teks.", 12)
        grp = s2.shapes.add_group_shape()
        grp.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.9), Inches(3.9), Inches(0.5), Inches(0.5))

    s3 = prs.slides.add_slide(title_only)
    s3.shapes.title.text = "Instructions for use"
    _textbox(s3.shapes, 1, 1.5, 8, 2, "If you have a free account, you must credit the author.")

    s4 = prs.slides.add_slide(title_only)
    s4.shapes.title.text = "Thanks!"
    _textbox(s4.shapes, 1, 1.5, 5, 1, "Do you have any questions? email@example.com")
    _textbox(s4.shapes, 1, 4.8, 5, 0.3, "Please keep this slide for attribution", 10)

    s5 = prs.slides.add_slide(blank)
    _textbox(s5.shapes, 1, 1, 4, 1, "Sesudah penutup")
    prs.save(str(path))


class InventoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "fixture.pptx"
        build_fixture(cls.path)
        cls.m = inv.build_manifest(cls.path, {"code": "TST-001", "name": "Fixture", "category": "TST"})
        inv.prune_dropped(cls.m)
        inv.summarize(cls.m)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def slide(self, i):
        return self.m["slides"][i - 1]

    def test_header(self):
        self.assertEqual(self.m["schema"], inv.SCHEMA)
        self.assertEqual(self.m["slide_size_in"], [10.0, 5.625])
        self.assertEqual(self.m["fingerprint"]["slide_count"], 5)

    def test_roles_and_actions(self):
        self.assertEqual((self.slide(1)["role"], self.slide(1)["action"]), ("cover", "use"))
        self.assertEqual((self.slide(3)["role"], self.slide(3)["action"]), ("resource", "drop"))
        self.assertEqual((self.slide(4)["role"], self.slide(4)["action"]), ("closing", "keep_last"))
        self.assertEqual(self.slide(5)["action"], "drop", "slide sesudah penutup harus dibuang")
        self.assertEqual(self.m["summary"]["keep_last"], [4])

    def test_cover_subtitle(self):
        roles = {s["role"] for s in self.slide(1)["slots"]}
        self.assertEqual(roles, {"title", "subtitle"})

    def test_columns_items(self):
        s = self.slide(2)
        self.assertEqual(s["role"], "process")
        items = s["items"]
        self.assertEqual((items["layout"], len(items["items"]), items["ordered_by"]), ("row", 3, "number"))
        by_id = {sl["id"]: sl for sl in s["slots"]}
        for it in items["items"]:
            roles = sorted(by_id[m]["role"] for m in it["members"] if m in by_id)
            self.assertEqual(roles, ["body", "heading", "number"])
            self.assertEqual(len(it["members"]), 4, "grup ikon ikut item")

    def test_closing_slots(self):
        roles = sorted(s["role"] for s in self.slide(4)["slots"])
        self.assertEqual(roles, ["contact", "instruction", "title"])

    def test_capacity_floor_is_sample(self):
        for s in self.slide(2)["slots"]:
            if s["kind"] == "text":
                self.assertGreaterEqual(s["max_chars"], s["sample_chars"])
                self.assertEqual(s["font_pt"] in (24.0, 18.0, 12.0) or s["role"] == "title", True)

    def test_no_sample_text_in_manifest(self):
        text = inv.dump_json(self.m)
        self.assertNotIn("Isi contoh pilar", text)
        self.assertIn(inv.text_hash("Tiga pilar"), self.m["sample_text_hashes"])
        json.loads(text)

    def test_dropped_slides_pruned(self):
        self.assertEqual(self.slide(3)["slots"], [])
        self.assertGreater(self.slide(3)["slot_count"], 0)

    def test_overrides(self):
        m = inv.build_manifest(self.path, {"code": "TST-001", "name": "Fixture"})
        inv.apply_overrides(m, {"slides": {"2": {"role": "columns_3", "items": None}}})
        self.assertEqual(m["slides"][1]["role"], "columns_3")
        self.assertIsNone(m["slides"][1]["items"])
        self.assertTrue(m["slides"][1]["reviewed"])
        with self.assertRaises(SystemExit):
            inv.apply_overrides(m, {"slides": {"99": {"role": "x"}}})


class GroupTransformTest(unittest.TestCase):
    def test_child_coordinates_are_mapped(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "g.pptx"
            prs = Presentation()
            s = prs.slides.add_slide(prs.slide_layouts[6])
            grp = s.shapes.add_group_shape()
            grp.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1), Inches(1), Inches(2), Inches(1))
            # geser grup 3" ke kanan tanpa mengubah koordinat anak
            xfrm = grp._element.grpSpPr.find(f"{inv.A}xfrm")
            xfrm.find(f"{inv.A}off").set("x", str(Inches(4)))
            prs.save(str(path))
            prs = Presentation(str(path))
            boxes = {sh.shape_type: box for sh, box, *_ in inv.walk(prs.slides[0].shapes)}
            child = [b for sh, b, *_ in inv.walk(prs.slides[0].shapes) if sh.shape_type != 6][0]
            self.assertAlmostEqual(child.x, 4.0, places=2)
            self.assertAlmostEqual(child.w, 2.0, places=2)
            self.assertTrue(boxes)


if __name__ == "__main__":
    unittest.main()


class RulesTest(unittest.TestCase):
    """Aturan dari template kedua: teks kapital, angka sebagai judul, pola dekoratif."""

    @classmethod
    def setUpClass(cls):
        from io import BytesIO
        from PIL import Image

        cls.tmp = tempfile.TemporaryDirectory()
        path = Path(cls.tmp.name) / "rules.pptx"
        prs = Presentation()
        s1 = prs.slides.add_slide(prs.slide_layouts[0])
        s1.shapes.title.text = "JUDUL KAPITAL"
        s2 = prs.slides.add_slide(prs.slide_layouts[5])
        s2.shapes.title.text = "200 UNITS"
        _textbox(s2.shapes, 1, 3, 4, 0.5, "Break-even point")
        # pola titik: PNG hampir seluruhnya transparan
        dots = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        for x in range(10, 200, 30):
            for y in range(10, 200, 30):
                dots.putpixel((x, y), (40, 40, 60, 255))
        buf = BytesIO()
        dots.save(buf, "PNG")
        buf.seek(0)
        s2.shapes.add_picture(buf, Inches(5), Inches(2), Inches(2), Inches(2))
        # foto: banyak warna
        photo = Image.effect_noise((200, 200), 90).convert("RGB")
        buf = BytesIO()
        photo.save(buf, "PNG")
        buf.seek(0)
        s2.shapes.add_picture(buf, Inches(7.2), Inches(2), Inches(2), Inches(2))
        prs.save(str(path))
        cls.m = inv.build_manifest(path, {"code": "TST-002", "name": "Rules"})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_uppercase_sample_marks_case(self):
        title = self.m["slides"][0]["slots"][0]
        self.assertEqual(title.get("case"), "upper")
        self.assertTrue(title["caps"])

    def test_numeric_title_is_number(self):
        s = self.m["slides"][1]
        roles = {sl["role"] for sl in s["slots"] if sl["kind"] == "text"}
        self.assertIn("number", roles)
        self.assertNotIn("title", roles)
        self.assertIsNone(s["title_slot"])

    def test_decorative_pattern_is_not_image_slot(self):
        images = [sl for sl in self.m["slides"][1]["slots"] if sl["kind"] == "image"]
        self.assertEqual(len(images), 1, "hanya foto yang menjadi slot gambar")
