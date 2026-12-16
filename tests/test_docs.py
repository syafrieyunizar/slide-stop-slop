"""Tes integritas dokumen: SKILL.md sinkron, path yang dirujuk ada, katalog konsisten.

Jalankan: python3 -m unittest discover -s tests
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_gallery  # noqa: E402
import package_skill  # noqa: E402

DOCS = ["AGENTS.md", "README.md"] + [p.relative_to(ROOT).as_posix() for p in (ROOT / "references").glob("*.md")]


class DocsTest(unittest.TestCase):
    def test_skill_in_sync(self):
        self.assertEqual((ROOT / "SKILL.md").read_text(encoding="utf-8"), package_skill.skill_text(),
                         "jalankan scripts/package_skill.py")

    def test_gallery_in_sync(self):
        catalog = json.loads((ROOT / "catalog" / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual((ROOT / "docs" / "index.html").read_text(encoding="utf-8"),
                         build_gallery.render(catalog), "jalankan scripts/build_gallery.py")

    def test_referenced_paths_exist(self):
        pattern = re.compile(r"`((?:scripts|references|catalog|themes|examples)/[\w./-]+?)`")
        for doc in DOCS:
            for path in pattern.findall((ROOT / doc).read_text(encoding="utf-8")):
                if "<" in path or "*" in path or path.endswith("/"):
                    continue
                self.assertTrue((ROOT / path).exists(), f"{doc} merujuk {path} yang tidak ada")

    def test_catalog_entries(self):
        cat = json.loads((ROOT / "catalog" / "catalog.json").read_text(encoding="utf-8"))
        for t in cat["templates"]:
            self.assertTrue((ROOT / "catalog" / t["manifest"]).exists(), t["code"])
            self.assertIn(t["category"], cat["categories"])
            m = json.loads((ROOT / "catalog" / t["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(m["code"], t["code"])
            if t.get("template_file"):
                self.assertTrue((ROOT / t["template_file"]).exists(), t["code"])
            else:
                self.assertTrue(t["source_url"], f"{t['code']} butuh source_url")


if __name__ == "__main__":
    unittest.main()
