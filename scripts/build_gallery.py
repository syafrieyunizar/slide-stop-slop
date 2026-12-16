#!/usr/bin/env python3
"""Bangun galeri katalog untuk GitHub Pages (docs/index.html) dari catalog/catalog.json.

Galeri menampilkan kode template, nama, kategori, swatch warna, font, kecocokan,
dan tautan ke sumber resmi. Tidak ada screenshot atau file template pihak ketiga.

Contoh:
    python3 scripts/build_gallery.py           # tulis docs/index.html
    python3 scripts/build_gallery.py --check   # gagal bila docs/index.html tidak sinkron
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "index.html"
REPO_URL = "https://github.com/syafrieyunizar/slide-stop-slop"

CSS = """
:root{--ink:#14213d;--muted:#5b6475;--line:#d9dee7;--bg:#f7f8fa;--card:#fff;--accent:#2f5bd3}
*{box-sizing:border-box}
body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:var(--bg)}
main{max-width:1040px;margin:0 auto;padding:40px 20px 64px}
h1{font-size:28px;margin:0 0 6px}
h2{font-size:18px;margin:36px 0 12px}
p{margin:0 0 12px;color:var(--muted)}
ol{color:var(--muted);padding-left:20px;margin:0}
code{font:14px ui-monospace,SFMono-Regular,Menlo,monospace;background:#eef1f6;padding:1px 5px;border-radius:4px;color:var(--ink)}
a{color:var(--accent)}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}
.filters button{font:inherit;font-size:14px;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:5px 12px;border-radius:999px;cursor:pointer}
.filters button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.card[hidden]{display:none}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;display:flex;flex-direction:column;gap:10px}
.code{display:flex;align-items:center;justify-content:space-between;gap:8px}
.code strong{font:600 20px ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.02em}
.code button{font:inherit;font-size:13px;border:1px solid var(--line);background:none;border-radius:6px;padding:3px 9px;cursor:pointer;color:var(--muted)}
.name{font-weight:600}
.meta{font-size:14px;color:var(--muted)}
.swatches{display:flex;gap:6px}
.swatches span{width:28px;height:28px;border-radius:6px;border:1px solid rgba(0,0,0,.12)}
.tags{display:flex;flex-wrap:wrap;gap:6px}
.tags span{font-size:13px;background:#eef1f6;border-radius:4px;padding:2px 8px}
.card a.src{margin-top:auto;font-size:14px;font-weight:600;text-decoration:none}
.note{border-left:3px solid var(--ink);padding:10px 14px;background:var(--card);margin-top:28px}
footer{margin-top:40px;font-size:14px;color:var(--muted)}
"""

JS = """
const buttons=[...document.querySelectorAll('.filters button')];
buttons.forEach(b=>b.addEventListener('click',()=>{
  buttons.forEach(x=>x.setAttribute('aria-pressed',x===b));
  document.querySelectorAll('.card').forEach(c=>{
    c.hidden=!(b.dataset.cat==='ALL'||c.dataset.cat===b.dataset.cat);
  });
}));
document.querySelectorAll('.code button').forEach(b=>b.addEventListener('click',async()=>{
  try{await navigator.clipboard.writeText(b.dataset.code);b.textContent='Tersalin';
      setTimeout(()=>b.textContent='Salin kode',1500);}catch(e){}
}));
"""


def card(t: dict, categories: dict) -> str:
    e = html.escape
    swatches = "".join(f'<span style="background:{e(c)}" title="{e(c)}"></span>' for c in t.get("colors", []))
    fits = "".join(f"<span>{e(f)}</span>" for f in t.get("fits", []))
    if t.get("source_url"):
        link = f'<a class="src" href="{e(t["source_url"])}" rel="noopener">Lihat di {e(t["source"])} &rarr;</a>'
    else:
        link = (f'<a class="src" href="{REPO_URL}/blob/main/{e(t["template_file"])}" rel="noopener">'
                f"Tema orisinal, sudah ada di repo &rarr;</a>")
    based = f" &middot; karakter dari {e(t['based_on'])}" if t.get("based_on") else ""
    return f"""<article class="card" data-cat="{e(t['category'])}">
  <div class="code"><strong>{e(t['code'])}</strong><button type="button" data-code="{e(t['code'])}">Salin kode</button></div>
  <div class="name">{e(t['name'])}</div>
  <div class="meta">{e(categories.get(t['category'], t['category']))}{based}</div>
  <div class="swatches">{swatches}</div>
  <div class="meta">Font: {e(', '.join(t.get('fonts', [])))}</div>
  <div class="tags">{fits}</div>
  {link}
</article>"""


def render(catalog: dict) -> str:
    e = html.escape
    cats = catalog["categories"]
    used = sorted({t["category"] for t in catalog["templates"]})
    filters = ['<button type="button" data-cat="ALL" aria-pressed="true">Semua</button>'] + [
        f'<button type="button" data-cat="{e(c)}" aria-pressed="false">{e(cats.get(c, c))}</button>' for c in used]
    cards = "\n".join(card(t, cats) for t in catalog["templates"])
    contact = e(catalog.get("contact_for_more_templates", ""))
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Katalog template slide-stop-slop</title>
<meta name="description" content="Kode template untuk slide-stop-slop: pilih kode, unduh template dari sumbernya, unggah ke chat.">
<style>{CSS}</style>
</head>
<body>
<main>
<h1>Katalog template slide-stop-slop</h1>
<p>Pilih kode template, lalu sebutkan kode itu saat meminta presentasi ke agen.</p>

<h2>Cara pakai</h2>
<ol>
  <li>Pilih template di bawah dan salin kodenya.</li>
  <li>Untuk template Slidesgo: buka tautan sumbernya, unduh sebagai PowerPoint (.pptx).</li>
  <li>Di chat agen, ketik <code>/slidestopslop</code>, unggah file .pptx itu, sebutkan kode dan isi presentasi yang diinginkan.</li>
</ol>
<p style="margin-top:12px">Tema orisinal (<code>ORI-…</code>) tidak perlu diunduh: sebutkan saja kodenya.</p>

<div class="filters" role="group" aria-label="Filter kategori">
{''.join(filters)}
</div>
<section class="grid">
{cards}
</section>

<div class="note">
  <p style="margin:0;color:var(--ink)">Template lain bisa diminta lewat <a href="{contact}" rel="noopener">{contact.replace('https://', '')}</a>.</p>
</div>

<footer>
  <p>Galeri ini tidak menyimpan file atau gambar template pihak ketiga. Template Slidesgo diunduh langsung dari Slidesgo dan tunduk pada lisensinya, termasuk slide atribusi di akhir presentasi.</p>
  <p><a href="{REPO_URL}">Repo slide-stop-slop</a> &middot; MIT</p>
</footer>
</main>
<script>{JS}</script>
</body>
</html>
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    catalog = json.loads((ROOT / "catalog" / "catalog.json").read_text(encoding="utf-8"))
    text = render(catalog)
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("docs/index.html tidak sinkron dengan katalog; jalankan scripts/build_gallery.py", file=sys.stderr)
            return 1
        print("galeri sinkron")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    (OUT.parent / ".nojekyll").write_text("", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(catalog['templates'])} template")
    return 0


if __name__ == "__main__":
    sys.exit(main())
