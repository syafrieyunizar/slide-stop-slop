#!/usr/bin/env python3
"""Bangun galeri katalog untuk GitHub Pages (docs/index.html) dari catalog/catalog.json.

Halaman berisi tombol unduh skill, cara pasang per agen, lalu katalog: kode template,
nama, kategori, swatch warna, font, kecocokan, dan tautan ke sumber resmi. Tidak ada
screenshot atau file template pihak ketiga. Logo dan favicon ada di docs/assets/.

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
PAGES_URL = "https://syafrieyunizar.github.io/slide-stop-slop/"
DOWNLOAD_URL = REPO_URL + "/releases/latest/download/slidestopslop.zip"

# Langkah pasang per agen: (id, label, daftar langkah dalam HTML).
INSTALL = [
    ("claude", "Claude", [
        "Pastikan fitur eksekusi kode (<em>Code execution and file creation</em>) aktif di pengaturan.",
        "Buka <strong>Settings &rarr; Capabilities &rarr; Skills</strong> (versi terbaru: <strong>Customize &rarr; Skills</strong>), "
        "klik <strong>Upload skill</strong>, pilih <code>slidestopslop.zip</code>.",
        "Buka chat baru, ketik <code>/slidestopslop</code> beserta permintaanmu.",
    ]),
    ("gemini", "Gemini", [
        "Klik <strong>Menu &rarr; Sesuaikan &rarr; Keahlian (Skills)</strong>.",
        "Klik <strong>Buat &rarr; Upload</strong>, pilih <code>slidestopslop.zip</code>, tinjau pratinjau, lalu klik <strong>Buat</strong>.",
        "Buka chat baru, ketik <code>@slidestopslop</code> atau <code>/slidestopslop</code> beserta permintaanmu.",
    ]),
    ("chatgpt", "ChatGPT", [
        "Sekali pakai: di chat baru, lampirkan <code>slidestopslop.zip</code>, lalu ketik <code>/slidestopslop</code> beserta permintaanmu.",
        "Dipakai berulang: buat <strong>Project</strong>, tambahkan <code>slidestopslop.zip</code> ke file project, lalu isi instruksi project: "
        "<em>Ikuti SKILL.md di dalam slidestopslop.zip setiap kali user mengetik /slidestopslop.</em>",
    ]),
    ("lain", "Agen lain", [
        "Claude Code, Codex, Cursor, dan agen terminal lain: tempel tautan repo, lalu ketik <code>/slidestopslop</code>. "
        "Agen membaca <code>AGENTS.md</code> dan menyiapkan semuanya.",
        "Agen lain yang bisa menjalankan kode: lampirkan <code>slidestopslop.zip</code> atau tempel tautan repo, lalu ketik <code>/slidestopslop</code>.",
    ]),
]

CSS = """
:root{--ink:#14213d;--muted:#5b6475;--line:#d9dee7;--bg:#f7f8fa;--card:#fff;--accent:#2f5bd3;--red:#e63946;--night:#0b0f19}
*{box-sizing:border-box}
body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:var(--bg)}
main{max-width:1040px;margin:0 auto;padding:8px 20px 64px}
h1{font-size:28px;margin:0 0 6px}
h2{font-size:22px;margin:44px 0 12px}
p{margin:0 0 12px;color:var(--muted)}
ol{color:var(--muted);padding-left:20px;margin:0}
ol li{margin-bottom:6px}
code{font:14px ui-monospace,SFMono-Regular,Menlo,monospace;background:#eef1f6;padding:1px 5px;border-radius:4px;color:var(--ink)}
a{color:var(--accent)}
.hero{background:var(--night);color:#fff}
.hero .wrap{max-width:1040px;margin:0 auto;padding:48px 20px 52px;display:flex;align-items:center;gap:40px}
.hero img{width:220px;height:auto;flex:none}
.hero h1{font-size:44px;line-height:1.1;letter-spacing:.01em;margin:0 0 14px;font-weight:800}
.hero h1 span{color:var(--red)}
.hero p{color:#c4cad6;font-size:18px;max-width:560px;margin:0 0 24px}
.actions{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.btn{display:inline-block;font-weight:700;text-decoration:none;border-radius:10px;padding:14px 26px;font-size:18px}
.btn.primary{background:var(--red);color:#fff;box-shadow:0 6px 18px rgba(230,57,70,.35)}
.btn.primary:hover{background:#cf2f3c}
.btn.ghost{color:#fff;border:1px solid #3a4258;font-size:16px;padding:12px 20px}
.hero .hint{font-size:14px;color:#8a93a6;margin:16px 0 0}
.tabs{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 0}
.tabs button{font:inherit;font-size:15px;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:8px 16px;border-radius:8px 8px 0 0;cursor:pointer}
.tabs button[aria-selected=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.panel{background:var(--card);border:1px solid var(--line);border-radius:0 10px 10px 10px;padding:20px 24px}
.panel[hidden]{display:none}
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
.note{border-left:3px solid var(--red);padding:10px 14px;background:var(--card);margin-top:28px}
footer{margin-top:40px;font-size:14px;color:var(--muted)}
@media (max-width:720px){
  .hero .wrap{flex-direction:column;text-align:center;padding:32px 20px 40px;gap:20px}
  .hero img{width:150px}
  .hero h1{font-size:34px}
  .hero p{font-size:16px}
  .actions{justify-content:center}
  .tabs{gap:4px}
  .tabs button{font-size:14px;padding:7px 10px}
  .panel{padding:16px 18px}
}
"""

JS = """
const tabs=[...document.querySelectorAll('.tabs button')];
tabs.forEach(t=>t.addEventListener('click',()=>{
  tabs.forEach(x=>x.setAttribute('aria-selected',x===t));
  document.querySelectorAll('.panel').forEach(p=>p.hidden=p.id!==t.getAttribute('aria-controls'));
}));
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


def install_html() -> str:
    tabs, panels = [], []
    for i, (key, label, steps) in enumerate(INSTALL):
        sel = "true" if i == 0 else "false"
        hidden = "" if i == 0 else " hidden"
        tabs.append(f'<button type="button" role="tab" aria-selected="{sel}" aria-controls="pasang-{key}">{label}</button>')
        items = "".join(f"<li>{st}</li>" for st in steps)
        panels.append(f'<div class="panel" role="tabpanel" id="pasang-{key}"{hidden}><ol>{items}</ol></div>')
    return f'<div class="tabs" role="tablist">{"".join(tabs)}</div>\n' + "\n".join(panels)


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
<title>Slide Stop Slop: presentasi AI tanpa slop</title>
<meta name="description" content="Skill AI untuk membuat presentasi .pptx yang isinya sesuai permintaan, desainnya utuh mengikuti template, dan tidak terasa buatan mesin.">
<meta property="og:title" content="Slide Stop Slop">
<meta property="og:description" content="Presentasi .pptx dari AI tanpa slop. Unduh skill, pilih template, ketik /slidestopslop.">
<meta property="og:image" content="{PAGES_URL}assets/banner.jpg">
<meta property="og:url" content="{PAGES_URL}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon-32.png">
<link rel="apple-touch-icon" href="assets/favicon-180.png">
<style>{CSS}</style>
</head>
<body>
<header class="hero">
<div class="wrap">
  <img src="assets/logo.png" alt="Logo Slide Stop Slop" width="220" height="220">
  <div>
    <h1>Slide <span>Stop</span> Slop</h1>
    <p>Presentasi .pptx dari AI yang isinya sesuai permintaanmu, desainnya utuh mengikuti template, dan tidak terasa buatan mesin.</p>
    <div class="actions">
      <a class="btn primary" href="{DOWNLOAD_URL}">Unduh skill (slidestopslop.zip)</a>
      <a class="btn ghost" href="{REPO_URL}" rel="noopener">Lihat di GitHub</a>
    </div>
    <p class="hint">Gratis, MIT. Untuk Claude, Gemini, ChatGPT, dan agen AI lain.</p>
  </div>
</div>
</header>
<main>
<h2 id="pasang">Cara pasang</h2>
<p>Unduh <code>slidestopslop.zip</code> lewat tombol di atas, lalu pilih agen yang kamu pakai. File ZIP tidak perlu diekstrak.</p>
{install_html()}

<h2 id="pakai">Cara pakai</h2>
<ol>
  <li>Ketik <code>/slidestopslop</code>, ceritakan presentasi yang kamu butuhkan, dan lampirkan bahanmu (PDF, DOCX, gambar).</li>
  <li>Lampirkan template <code>.pptx</code> milikmu, atau pilih template dari katalog di bawah.</li>
  <li>Jawab pertanyaan singkat dari agen, atau ketik <strong>lanjut otomatis</strong> untuk memakai pengaturan bawaan.</li>
</ol>

<h2 id="katalog">Katalog template</h2>
<p>Template di katalog sudah siap pakai. Pilih satu, salin kodenya, buka tautan sumbernya, unduh sebagai PowerPoint (.pptx), lalu unggah ke chat bersama kodenya. Tema orisinal (<code>ORI-…</code>) tidak perlu diunduh: sebutkan saja kodenya.</p>
<p>Template dari Slidesmania, Showeet, Slidesgo, atau SlidesCarnival yang belum ada di katalog juga bisa dipakai. Agen akan memilihkan template yang cocok dengan topikmu beserta tautannya.</p>

<div class="filters" role="group" aria-label="Filter kategori">
{''.join(filters)}
</div>
<section class="grid">
{cards}
</section>

<div class="note">
  <p style="margin:0;color:var(--ink)">Tidak bisa mengunduh sendiri atau ingin template tertentu? Minta lewat <a href="{contact}" rel="noopener">{contact.replace('https://', '')}</a>.</p>
</div>

<footer>
  <p>Galeri ini tidak menyimpan file atau gambar template pihak ketiga. Template pihak ketiga diunduh langsung dari situs asalnya dan tunduk pada lisensinya, termasuk slide atribusi di akhir presentasi.</p>
  <p><a href="{REPO_URL}">Repo slide-stop-slop</a> &middot; MIT &middot; Logo dibuat dengan bantuan AI</p>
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
