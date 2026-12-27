#!/usr/bin/env python3
"""Bangun halaman web GitHub Pages (docs/index.html).

Halaman berisi tombol unduh skill, cara pasang per agen, cara pakai, dan cara
mendapatkan template. Contoh tata letak MED dibuat sendiri dengan SVG. Tidak ada file atau gambar template pihak ketiga. Logo dan
favicon ada di docs/assets/.

Contoh:
    python3 scripts/build_gallery.py           # tulis docs/index.html
    python3 scripts/build_gallery.py --check   # gagal bila docs/index.html tidak sinkron
"""
from __future__ import annotations

import argparse
import json
from html import escape
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "index.html"
REPO_URL = "https://github.com/syafrieyunizar/slide-stop-slop"
PAGES_URL = "https://syafrieyunizar.github.io/slide-stop-slop/"
DOWNLOAD_URL = REPO_URL + "/releases/latest/download/slidestopslop.zip"
INSTAGRAM_URL = "https://instagram.com/syafrieyunizar"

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
.note{border-left:3px solid var(--red);padding:10px 14px;background:var(--card);margin-top:20px}
.note p{margin:0;color:var(--ink)}
.template-card{display:grid;grid-template-columns:1.4fr 1fr;gap:24px;background:white;border:1px solid var(--line);border-radius:16px;padding:20px;margin:18px 0 24px}
.template-card h3{font-size:23px;line-height:1.2;margin:12px 0}
.template-card svg{width:100%;display:block;border-radius:9px}
.template-card code{overflow-wrap:anywhere;line-height:1.7}
.template-card small{color:var(--muted);display:block;margin-top:10px}
.badge{display:inline-block;color:white;background:#11696e;padding:3px 10px;border-radius:6px;font-weight:700}
.choices{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}
.choices button{cursor:pointer;border:1px solid var(--line);padding:7px 12px;font:inherit;font-size:14px;border-radius:18px;background:white;color:var(--ink)}
.choices button[aria-pressed=true]{background:var(--ink);color:white}
footer{margin-top:40px;font-size:14px;color:var(--muted)}
@media (max-width:720px){
  .template-card{grid-template-columns:100%;padding:14px;gap:16px}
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
const views=document.querySelectorAll('#med .choices button');
views.forEach(button=>button.addEventListener('click',()=>{
  views.forEach(view=>{
    view.setAttribute('aria-pressed',view===button);
    document.getElementById(view.getAttribute('aria-controls')).hidden=view!==button;
  });
}));
const tabs=[...document.querySelectorAll('.tabs button')];
tabs.forEach(t=>t.addEventListener('click',()=>{
  tabs.forEach(x=>x.setAttribute('aria-selected',x===t));
  document.querySelectorAll('.panel').forEach(p=>p.hidden=p.id!==t.getAttribute('aria-controls'));
}));
"""


def install_html() -> str:
    tabs, panels = [], []
    for i, (key, label, steps) in enumerate(INSTALL):
        sel = "true" if i == 0 else "false"
        hidden = "" if i == 0 else " hidden"
        tabs.append(f'<button type="button" role="tab" aria-selected="{sel}" aria-controls="pasang-{key}">{label}</button>')
        items = "".join(f"<li>{st}</li>" for st in steps)
        panels.append(f'<div class="panel" role="tabpanel" id="pasang-{key}"{hidden}><ol>{items}</ol></div>')
    return f'<div class="tabs" role="tablist">{"".join(tabs)}</div>\n' + "\n".join(panels)


def med_html() -> str:
    catalog = json.loads((ROOT / "catalog/catalog.json").read_text(encoding="utf-8"))
    med = next(t for t in catalog["templates"] if t["code"] == "MED")
    # Ilustrasi orisinal dan teks contoh. Gambar dari PPTX tidak dimuat.
    examples = [
        ("Sampul", """
          <circle cx="600" cy="323" r="218" fill="#cbe6e7"/>
          <path fill="#f98585" d="M590 344L472 224C402 144 513 59 590 148C667 59 778 144 708 224Z"/>
          <path fill="none" stroke="white" stroke-width="11" stroke-linejoin="round" d="M455 209H538L564 169L599 256L627 209H728"/>
          <text x="60" y="179" font-size="52" font-weight="bold">Kesehatan</text>
          <text x="60" y="237" font-size="52" font-weight="bold">jantung</text>
          <text x="62" y="289" font-size="23">Edukasi pasien</text>"""),
        ("Agenda", """
          <text x="60" y="81" font-size="36" font-weight="bold">Agenda konsultasi</text>""" +
         "".join(f'<text x="{65+i//3*370}" y="{171+i%3*95}" fill="#137c80" font-size="32" font-weight="bold">0{i+1}</text>'
                 f'<text x="{127+i//3*370}" y="{170+i%3*95}" font-size="24">{title}</text>'
                 for i, title in enumerate(["Keluhan", "Riwayat", "Pemeriksaan", "Hasil", "Rencana", "Diskusi"]))),
        ("Dua kolom", """
          <text x="60" y="81" font-size="36" font-weight="bold">Persiapan konsultasi</text>
          <path stroke="#15999d" stroke-width="7" d="M65 183h55M420 183h55"/>
          <text x="65" y="237" font-size="28" font-weight="bold">Catat keluhan</text>
          <text x="65" y="285" font-size="22">Kapan keluhan muncul?</text>
          <text x="65" y="319" font-size="22">Berapa lama berlangsung?</text>
          <text x="420" y="237" font-size="28" font-weight="bold">Bawa daftar obat</text>
          <text x="420" y="285" font-size="22">Tuliskan nama obat, dosis,</text>
          <text x="420" y="319" font-size="22">dan jadwal minum.</text>"""),
    ]
    panels, buttons = [], []
    for i, (label, drawing) in enumerate(examples):
        hidden = " hidden" if i else ""
        pressed = "false" if i else "true"
        panels.append(f'<div id="med-{i}"{hidden}><svg viewBox="0 0 800 450" role="img" aria-label="Contoh {label}" fill="#191919">'
                      f'<rect width="800" height="450" fill="#efefef"/>{drawing}</svg></div>')
        buttons.append(f'<button type="button" aria-pressed="{pressed}" aria-controls="med-{i}">{label}</button>')
    return f"""<article class="template-card" id="med">
  <div>
    {"".join(panels)}
    <div class="choices" role="group" aria-label="Pilih contoh tata letak">{"".join(buttons)}</div>
    <small>Ilustrasi tata letak. Untuk melihat slide asli, lampirkan file dan ketik <code>/slidestopslop MED preview</code>.</small>
  </div>
  <div>
    <span class="badge">MED</span> &nbsp; Medis · 16:9 · Slidesgo
    <h3>{escape(med["name"])}</h3>
    <p>Cocok untuk {escape(", ".join(med["fits"]))}.</p>
    <p><a href="{escape(med["source_url"])}" rel="noopener">Cari template di Slidesgo</a></p>
    <p>Unduh versi PowerPoint, lampirkan di chat, lalu coba perintah ini.</p>
    <code>/slidestopslop MED Buat presentasi edukasi pasien tentang kesehatan jantung.</code>
    <small>File template terpisah dari paket skill. Slide kredit tetap di akhir.</small>
  </div>
</article>"""


def render() -> str:
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Slide Stop Slop: presentasi AI tanpa slop</title>
<meta name="description" content="Skill AI untuk membuat presentasi .pptx yang isinya tertata, nyaman dipandang, dan siap dibawakan, dengan catatan pembicara di setiap slide.">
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
    <p>Presentasi .pptx dari AI yang isinya tertata, nyaman dipandang, dan siap dibawakan, dengan catatan pembicara di setiap slide.</p>
    <div class="actions">
      <a class="btn primary" href="{DOWNLOAD_URL}">Unduh skill (slidestopslop.zip)</a>
      <a class="btn ghost" href="#med">Pratinjau MED</a>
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
  <li>Lampirkan template <code>.pptx</code> kalau sudah punya. Kalau belum, agen akan memilihkan template yang cocok.</li>
  <li>Jawab pertanyaan singkat dari agen, atau ketik <strong>lanjut otomatis</strong> untuk memakai pengaturan bawaan.</li>
</ol>

<h2 id="template">Template</h2>
{med_html()}
<p>Semua template diunduh sendiri dari situs asalnya, lalu diunggah ke chat. Agen membantu memilihkan.</p>
<ol>
  <li><strong>Punya template sendiri?</strong> Unggah file <code>.pptx</code>-nya.</li>
  <li><strong>Belum punya?</strong> Agen memilihkan 2&ndash;3 template 16:9 dengan lisensi jelas dari <a href="https://slidesmania.com/" rel="noopener">Slidesmania</a>, <a href="https://www.showeet.com/" rel="noopener">Showeet</a>, atau <a href="https://slidesgo.com/" rel="noopener">Slidesgo</a>, lengkap dengan tautannya. Unduh versi PowerPoint (.pptx), lalu unggah ke chat.</li>
  <li><strong>Belum ada yang cocok?</strong> Coba <a href="https://www.slidescarnival.com/" rel="noopener">SlidesCarnival</a>.</li>
</ol>
<div class="note">
  <p>Susah download dari Slidesgo? Kirim link template Slidesgo yang sudah dipilih agen ke DM Instagram <a href="{INSTAGRAM_URL}" rel="noopener">@syafrieyunizar</a>, nanti dibantu download-kan. Khusus template gratis, bukan premium.</p>
</div>

<footer>
  <p>Halaman ini tidak menyimpan file atau gambar template pihak ketiga. Template pihak ketiga diunduh langsung dari situs asalnya dan tunduk pada lisensinya, termasuk slide atribusi di akhir presentasi.</p>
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
    text = render()
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("docs/index.html tidak sinkron; jalankan scripts/build_gallery.py", file=sys.stderr)
            return 1
        print("galeri sinkron")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    (OUT.parent / ".nojekyll").write_text("", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} ditulis")
    return 0


if __name__ == "__main__":
    sys.exit(main())
