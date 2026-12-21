"""Tes tema orisinal: manifest sesuai generator, dan deck contoh lulus validator.

Jalankan: python3 -m unittest discover -s tests
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "themes"))

import build_deck as bd  # noqa: E402
import build_themes as bt  # noqa: E402
import validate_deck as vd  # noqa: E402

STORY = {"slides": [
    {"type": "cover", "title": "Waktu tunggu poli turun 30%", "subtitle": "Laporan mutu layanan"},
    {"type": "toc", "title": "Daftar isi", "items": [
        {"heading": "Masalah", "body": "Antrean pagi"}, {"heading": "Intervensi", "body": "Tiga perubahan"},
        {"heading": "Hasil", "body": "Data enam bulan"}, {"heading": "Lanjutan", "body": "Rencana 2027"}]},
    {"type": "section", "number": "01", "title": "Masalah", "subtitle": "Antrean menumpuk pukul 08.00–10.00"},
    {"type": "text", "title": "Pasien menunggu rata-rata 94 menit",
     "body": "Data Januari 2026 menunjukkan 62% kunjungan datang sebelum pukul 09.00.\n"
             "Loket pendaftaran hanya dua dan dokter mulai praktik pukul 08.30."},
    {"type": "process", "title": "Tiga perubahan dijalankan bertahap", "items": [
        {"number": "01", "heading": "Daring", "body": "Pendaftaran lewat aplikasi."},
        {"number": "02", "heading": "Slot", "body": "Jam datang per 30 menit."},
        {"number": "03", "heading": "Loket", "body": "Loket ketiga saat puncak."}]},
    {"type": "stats", "title": "Hasil setelah enam bulan", "items": [
        {"number": "30%", "body": "Penurunan waktu tunggu"}, {"number": "66", "body": "Menit rata-rata Juli"},
        {"number": "4,6", "body": "Skor kepuasan dari 5"}]},
    {"type": "table", "title": "Waktu tunggu per bulan", "table": {
        "columns": ["Bulan", "Menit", "Kunjungan"],
        "rows": [["Januari", "94", "3.210"], ["April", "78", "3.305"], ["Juli", "66", "3.390"]]}},
    {"type": "columns", "title": "Dua hal masih perlu dibenahi", "items": [
        {"heading": "Lansia", "body": "Sebagian belum bisa memakai aplikasi."},
        {"heading": "Farmasi", "body": "Antrean obat belum ikut turun."}]},
    {"type": "quote", "quote": "“Sekarang saya tahu jam berapa harus datang, tidak perlu subuh lagi.”",
     "author": "— Pasien poli penyakit dalam"},
    {"type": "closing", "title": "Terima kasih", "subtitle": "Diskusi", "contact": "mutu@rs-contoh.id"},
]}
for _s in STORY["slides"]:
    if _s["type"] != "closing":
        _s["notes"] = "Sampaikan poin utama slide ini dengan kalimat sendiri, lalu jembatani ke slide berikutnya."


class ThemeTest(unittest.TestCase):
    def manifest(self, code):
        return json.loads((ROOT / "catalog" / "manifests" / f"{code}.json").read_text(encoding="utf-8"))

    def test_manifest_matches_generator_roles(self):
        for code in bt.THEMES:
            m = self.manifest(code)
            roles = {s["index"]: s["role"] for s in m["slides"]}
            self.assertEqual(roles, bt.ROLES, code)
            self.assertEqual(m["summary"]["keep_last"], [22])
            for idx, n in bt.LOCKED.items():
                s = m["slides"][idx - 1]
                self.assertEqual((s["min_items"], s["max_items"], len(s["items"]["items"])), (n, n, n))

    def test_items_have_all_parts(self):
        for code in bt.THEMES:
            m = self.manifest(code)
            for s in m["slides"]:
                if not s.get("items"):
                    continue
                by_id = {x["id"]: x for x in s["slots"]}
                for it in s["items"]["items"]:
                    roles = {by_id[i]["role"] for i in it["members"] if i in by_id}
                    self.assertIn("body", roles, f"{code} slide {s['index']}")
                    self.assertTrue(roles & {"heading", "number"}, f"{code} slide {s['index']}")

    def test_sample_deck_passes_validator(self):
        with tempfile.TemporaryDirectory() as d:
            for code in bt.THEMES:
                out = Path(d) / f"{code}.pptx"
                m = self.manifest(code)
                report = bd.build(ROOT / "themes" / f"{code}.pptx", m, STORY, out, Path(d))
                problems = [p for s in report["slides"] for p in s["problems"]]
                self.assertEqual(problems, [], code)
                F = vd.validate(out, m, report)
                errors = [f for f in F.items if f["level"] == "error"]
                self.assertEqual(errors, [], code)


if __name__ == "__main__":
    unittest.main()
