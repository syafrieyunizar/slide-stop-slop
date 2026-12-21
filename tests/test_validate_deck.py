"""Tes untuk scripts/validate_deck.py: deck bersih lulus, tiap cacat tertangkap.

Jalankan: python3 -m unittest discover -s tests
"""
import json
import random
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import build_deck as bd  # noqa: E402
import inventory_template as inv  # noqa: E402
import validate_deck as vd  # noqa: E402
from test_inventory import build_fixture  # noqa: E402

SAMPLE_BODY = "Isi contoh pilar yang cukup panjang untuk dua baris teks."


NOTE = "Buka dengan masalah utama, sebut angkanya, lalu arahkan ke slide berikutnya."


def process_slide(title, words):
    return {"type": "process", "title": title, "notes": NOTE,
            "items": [{"number": f"0{k + 1}", "heading": w, "body": f"Langkah {w.lower()} dijelaskan singkat."}
                      for k, w in enumerate(words)]}


def checks(findings, level="error"):
    return sorted({f["check"] for f in findings.items if f["level"] == level})


class ValidateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = Path(cls.tmp.name)
        cls.template = d / "template.pptx"
        build_fixture(cls.template)
        m = inv.build_manifest(cls.template, {"code": "TST-001", "name": "Fixture",
                                              "attribution": "keep_thanks_slide"})
        inv.prune_dropped(m)
        inv.summarize(m)
        cls.manifest = m
        cls.story = {"slides": [
            {"type": "cover", "title": "Biaya turun 18% setelah otomasi", "subtitle": "Laporan kuartal III",
             "notes": NOTE},
            process_slide("Tiga langkah otomasi", ["Audit", "Uji", "Rilis"]),
            process_slide("Dua langkah evaluasi", ["Ukur", "Bandingkan"]),
            {"type": "closing", "title": "Terima kasih", "contact": "tim@contoh.id"},
        ]}
        cls.deck = d / "deck.pptx"
        cls.report = cls.build(cls.story, cls.deck)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @classmethod
    def build(cls, story, out):
        report = bd.build(cls.template, cls.manifest, story, out, out.parent)
        out.with_suffix(".build.json").write_text(json.dumps(report), encoding="utf-8")
        return report

    def copy_deck(self, name):
        path = Path(self.tmp.name) / name
        shutil.copy(self.deck, path)
        return path

    def run_validate(self, path, report=True):
        rep = json.loads(self.deck.with_suffix(".build.json").read_text()) if report else None
        return vd.validate(path, self.manifest, rep)

    def edit_first_body(self, path, text=None, size=None):
        prs = Presentation(str(path))
        for sh in prs.slides[1].shapes:
            if sh.has_text_frame and sh.text_frame.text.startswith("Langkah"):
                run = sh.text_frame.paragraphs[0].runs[0]
                if text is not None:
                    run.text = text
                if size is not None:
                    run.font.size = Pt(size)
                break
        prs.save(str(path))

    # ------------------------------------------------------------ lulus

    def test_clean_deck_passes(self):
        F = self.run_validate(self.deck)
        self.assertEqual(checks(F), [], F.items)

    def test_cli_exit_codes(self):
        self.assertEqual(vd.main([str(self.deck), "--manifest", str(self._manifest_file())]), 0)
        self.assertEqual(vd.main([str(Path(self.tmp.name) / "tidak-ada.pptx")]), 2)

    def _manifest_file(self):
        p = Path(self.tmp.name) / "TST-001.json"
        p.write_text(json.dumps(self.manifest), encoding="utf-8")
        return p

    # ------------------------------------------------------------ cacat

    def test_sample_text_by_hash(self):
        path = self.copy_deck("sample.pptx")
        self.edit_first_body(path, SAMPLE_BODY)
        self.assertIn("sisa-contoh", checks(self.run_validate(path)))

    def test_sample_text_by_pattern(self):
        path = self.copy_deck("pattern.pptx")
        self.edit_first_body(path, "Mercury is the closest planet to the Sun")
        self.assertIn("sisa-contoh", checks(self.run_validate(path)))

    def test_small_font(self):
        path = self.copy_deck("small.pptx")
        self.edit_first_body(path, size=8)
        self.assertIn("ukuran-huruf", checks(self.run_validate(path)))

    def test_emoji_and_latex(self):
        path = self.copy_deck("style.pptx")
        self.edit_first_body(path, "Naik $\\alpha$ persen 🚀")
        F = self.run_validate(path)
        msgs = [f["message"] for f in F.items if f["check"] == "gaya" and f["level"] == "error"]
        self.assertTrue(any("emoji" in m for m in msgs) and any("LaTeX" in m for m in msgs), msgs)

    def test_missing_data_marker_is_warning(self):
        path = self.copy_deck("missing.pptx")
        self.edit_first_body(path, "[perlu data] angka kunjungan")
        F = self.run_validate(path)
        self.assertIn("slot-kosong", checks(F, "warning"))
        self.assertNotIn("slot-kosong", checks(F))

    def test_overflow_estimate_after_edit(self):
        path = self.copy_deck("long.pptx")
        self.edit_first_body(path, "Teks revisi yang terlalu panjang untuk kotak kecil ini. " * 8)
        self.assertIn("muat", checks(self.run_validate(path), "warning"))

    def test_bad_report_is_input_error(self):
        bad = Path(self.tmp.name) / "rusak.json"
        bad.write_text("{", encoding="utf-8")
        self.assertEqual(vd.main([str(self.deck), "--report", str(bad)]), 2)

    def test_three_in_a_row(self):
        story = dict(self.story)
        story["slides"] = self.story["slides"][:3] + [
            process_slide("Tiga langkah rilis", ["Siapkan", "Kirim", "Pantau"])] + self.story["slides"][3:]
        out = Path(self.tmp.name) / "run" / "deck.pptx"
        out.parent.mkdir(exist_ok=True)
        report = self.build(story, out)
        F = vd.validate(out, self.manifest, report)
        self.assertIn("keragaman", checks(F))
        # tanpa laporan build, sidik slide tetap menangkapnya
        self.assertIn("keragaman", checks(vd.validate(out, self.manifest, None)))

    def test_missing_notes_is_error(self):
        story = {"slides": [dict(self.story["slides"][0]), process_slide("Tiga langkah otomasi", ["Audit", "Uji", "Rilis"]),
                            dict(self.story["slides"][3])]}
        del story["slides"][1]["notes"]
        out = Path(self.tmp.name) / "tanpa-catatan.pptx"
        rep = self.build(story, out)
        F = vd.validate(out, self.manifest, rep)
        errs = [f for f in F.items if f["check"] == "catatan" and f["level"] == "error"]
        self.assertEqual([f["slide"] for f in errs], [2])

    def test_short_notes_is_warning(self):
        story = {"slides": [dict(self.story["slides"][0], notes="Buka singkat."), dict(self.story["slides"][3])]}
        out = Path(self.tmp.name) / "catatan-pendek.pptx"
        rep = self.build(story, out)
        F = vd.validate(out, self.manifest, rep)
        self.assertNotIn("catatan", checks(F))
        self.assertIn("catatan", checks(F, "warning"))

    def test_rhythm_same_type_warning(self):
        rep = {"slides": [{"n": k, "source": k, "type": t} for k, t in
                          enumerate(["cover", "process", "process", "process", "closing"], 1)]}
        F = vd.Findings()
        vd.check_rhythm([x["type"] for x in rep["slides"]], F)
        msgs = F.items
        self.assertTrue(any("process" in f["message"] and f["slide"] == 4 for f in msgs), msgs)

    def test_rhythm_text_run_warning(self):
        rep = {"slides": [{"n": k, "source": k, "type": t} for k, t in
                          enumerate(["cover", "text", "quote", "text", "statement", "stats", "closing"], 1)]}
        F = vd.Findings()
        vd.check_rhythm([x["type"] for x in rep["slides"]], F)
        msgs = F.items
        self.assertEqual([f["slide"] for f in msgs], [5], msgs)

    def test_closing_must_be_last(self):
        path = self.copy_deck("noclose.pptx")
        prs = Presentation(str(path))
        bd.delete_slide(prs, prs.slides[-1])
        prs.save(str(path))
        F = self.run_validate(path, report=False)
        self.assertIn("atribusi", checks(F))

    def test_credit_outside_last_slide(self):
        path = self.copy_deck("credit.pptx")
        prs = Presentation(str(path))
        prs.slides[1].shapes.add_textbox(Inches(0.2), Inches(5.2), Inches(3), Inches(0.3)).text_frame.text = \
            "Template by Slidesgo"
        prs.save(str(path))
        self.assertIn("atribusi", checks(self.run_validate(path)))

    def test_photo_needs_source(self):
        from PIL import Image
        img = Path(self.tmp.name) / "photo.png"
        im = Image.new("RGB", (160, 120))
        rnd = random.Random(1)
        im.putdata([(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)) for _ in range(160 * 120)])
        im.save(img)
        path = self.copy_deck("photo.pptx")
        prs = Presentation(str(path))
        prs.slides[1].shapes.add_picture(str(img), Inches(6), Inches(1), Inches(3), Inches(2))
        prs.save(str(path))
        self.assertIn("gambar-sumber", checks(self.run_validate(path)))
        prs = Presentation(str(path))
        prs.slides[1].shapes.add_textbox(Inches(6), Inches(3.05), Inches(3), Inches(0.3)).text_frame.text = \
            "Sumber: dokumentasi tim"
        prs.save(str(path))
        self.assertNotIn("gambar-sumber", checks(self.run_validate(path)))


class TableCollisionTest(unittest.TestCase):
    def test_table_over_text_and_slide_edge(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "t.pptx"
            prs = Presentation()
            prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
            s = prs.slides.add_slide(prs.slide_layouts[6])
            s.shapes.add_textbox(Inches(1), Inches(4.4), Inches(4), Inches(0.5)).text_frame.text = "Catatan kaki"
            s.shapes.add_table(4, 3, Inches(1), Inches(2), Inches(8), Inches(3.9))
            prs.save(str(path))
            F = vd.validate(path)
            msgs = [f["message"] for f in F.items if f["check"] == "tabrakan" and f["level"] == "error"]
            self.assertTrue(any("batas bawah" in m for m in msgs), msgs)
            self.assertTrue(any("menabrak" in m for m in msgs), msgs)


if __name__ == "__main__":
    unittest.main()
