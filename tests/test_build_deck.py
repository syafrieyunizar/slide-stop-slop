"""Tes unit untuk aturan isi dan muat di scripts/build_deck.py.

Jalankan: python3 -m unittest discover -s tests
"""
import sys
import unittest
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_deck as bd  # noqa: E402

NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" ' \
     'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'


def xml(s):
    return etree.fromstring(s)


class WidthTest(unittest.TestCase):
    def test_acronym_counts_wider(self):
        self.assertGreater(bd.visual_len("WHO CNS5"), len("WHO CNS5"))
        self.assertEqual(bd.visual_len("who cns5"), len("who cns5"))

    def test_initials_and_title_case_not_weighted(self):
        self.assertEqual(bd.visual_len("Louis DN, Perry A"), len("Louis DN, Perry A"))
        self.assertEqual(bd.visual_len("Terima kasih"), len("Terima kasih"))

    def test_estimate_lines_bullet_indent(self):
        paras = bd.paragraphs_of("- " + "x" * 20)
        self.assertEqual(bd.estimate_lines(paras, 20), 2)
        self.assertEqual(bd.estimate_lines([("x" * 20, False)], 20), 1)


class SetTextTest(unittest.TestCase):
    def test_template_hyperlink_not_copied(self):
        body = xml(f'''<p:txBody xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" {NS}>
          <a:bodyPr/><a:p><a:pPr><a:buChar char="&#9679;"/></a:pPr>
          <a:r><a:rPr lang="en" u="sng"><a:solidFill><a:schemeClr val="hlink"/></a:solidFill>
          <a:hlinkClick r:id="rId3"/></a:rPr><a:t>Resource link</a:t></a:r></a:p></p:txBody>''')
        bd.set_text(body, bd.paragraphs_of("- Poin satu\n- Poin dua"))
        rprs = body.findall(f".//{bd.A}rPr")
        self.assertEqual(len(rprs), 2)
        for rpr in rprs:
            self.assertIsNone(rpr.find(f"{bd.A}hlinkClick"))
            self.assertIsNone(rpr.get("u"))
            self.assertIsNone(rpr.find(f"{bd.A}solidFill"))

    def test_plain_underline_kept(self):
        body = xml(f'''<p:txBody xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" {NS}>
          <a:bodyPr/><a:p><a:r><a:rPr u="sng"/><a:t>x</a:t></a:r></a:p></p:txBody>''')
        bd.set_text(body, [("Teks", False)])
        self.assertEqual(body.find(f".//{bd.A}rPr").get("u"), "sng")


class TableTest(unittest.TestCase):
    def _tr(self, mar):
        return xml(f'''<a:tr {NS}><a:tc><a:txBody><a:bodyPr/><a:p><a:pPr><a:lnSpc><a:spcPct val="115000"/></a:lnSpc></a:pPr>
          <a:r><a:rPr sz="2000"/><a:t>x</a:t></a:r></a:p></a:txBody>
          <a:tcPr marT="{mar}" marB="{mar}" marL="91425" marR="91425"/></a:tc></a:tr>''')

    def test_row_height_uses_cell_margins(self):
        small = bd.row_height(self._tr(0), ["teks"], [2.0])
        big = bd.row_height(self._tr(91425), ["teks"], [2.0])
        self.assertAlmostEqual(big - small, 0.2, places=2)

    def test_long_word_reported(self):
        broken = []
        bd.row_height(self._tr(91425), ["Xantoastrositoma"], [0.8], broken=broken)
        self.assertEqual(broken, ["Xantoastrositoma"])


if __name__ == "__main__":
    unittest.main()
