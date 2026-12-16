# slide-stop-slop

Agen AI membuat presentasi `.pptx` yang isinya sesuai permintaan user, desainnya memakai template pilihan user secara utuh, dan tidak terbaca seperti "AI slop". Jumlah slide tidak dibatasi.

- Default arketipe medis: laporan kasus, referat, journal reading. Topik lain memakai arketipe umum.
- Template: unggah sendiri, unduh dari katalog (Slidesgo), atau pakai tema orisinal `ORI-*`.
- Setiap deck dibangun ulang dari slide contoh template (clone-and-fill), lalu wajib lulus validator anti-slop.

Galeri kode template: https://syafrieyunizar.github.io/slide-stop-slop/
Template lain bisa diminta lewat https://instagram.com/syafrieyunizar.

## Cara pakai

Pilih salah satu cara di bawah.

| Cara | Langkah |
|---|---|
| Skill Claude (paling mulus) | Unduh `slidestopslop.zip` dari halaman Releases, pasang sebagai skill di Claude, lalu ketik `/slidestopslop` di chat. |
| Tautan repo | Kirim tautan repo ini ke agen yang bisa menjalankan kode dan mengakses github.com, lalu ketik `/slidestopslop` beserta permintaanmu. |
| Unggah ZIP | Unggah `slidestopslop.zip` ke agen mana pun yang punya eksekusi kode (ChatGPT, Gemini, dll), lalu ketik `/slidestopslop`. |

Contoh permintaan:

> /slidestopslop Buatkan referat astrositoma untuk presentasi 20 menit di bagian bedah saraf. Pakai template AKD-001 (file terlampir).

Di turn pertama, agen merangkum pemahamannya, mengenali file yang diunggah, menyarankan template, dan menanyakan beberapa hal singkat. Jawab "lanjut otomatis" untuk memakai semua default. Instruksi lengkap untuk agen ada di [`AGENTS.md`](AGENTS.md).

Contoh hasil: `examples/referat-astrositoma/storyline.json` (referat 22 slide).

## Pipeline

```bash
pip install python-pptx lxml Pillow

# 1. kenali unggahan: template desain, contoh format, atau ragu
python3 scripts/match_template.py unggahan.pptx

# 2. bangun deck dari storyline
python3 scripts/build_deck.py TEMPLATE.pptx catalog/manifests/KODE.json storyline.json -o deck.pptx

# 3. validasi dan render untuk pemeriksaan visual
python3 scripts/validate_deck.py deck.pptx --render preview/
```

- `build_deck.py` mencetak slide contoh yang dipakai per slide dan masalah muat. Laporan lengkap ditulis ke `deck.build.json`. Kode keluar 1 berarti masih ada teks atau tabel yang tidak muat.
- `validate_deck.py` keluar dengan kode 1 bila ada ERROR. Render butuh LibreOffice dan `pdftoppm`.
- Format storyline: [`references/storyline-format.md`](references/storyline-format.md).

## Isi repo

| Path | Isi |
|---|---|
| `AGENTS.md` | Instruksi untuk semua agen. `SKILL.md` dibuat otomatis dari file ini. |
| `scripts/` | Inventaris template, pencocokan katalog, builder, validator, render, galeri, paket skill |
| `catalog/` | `catalog.json`, manifest per template, override inventaris |
| `themes/` | Tema orisinal `ORI-AKD-01`, `ORI-PRY-01` dan generatornya |
| `references/` | Format storyline, arketipe medis dan umum, aturan anti-slop, gaya bahasa, Vancouver, template baru |
| `docs/` | Galeri GitHub Pages (dibuat dari `catalog.json`) |
| `examples/` | Contoh storyline |
| `DESIGN.md` | Dokumen rancangan |

File template pihak ketiga (mis. Slidesgo) **tidak** disimpan di repo. Repo hanya menyimpan manifest buatan sendiri dan tautan ke sumber resmi.

## Pengelola repo

### Menambah template ke katalog

1. Simpan `.pptx` di luar git (semua `*.pptx` diabaikan, kecuali tema `themes/`).
2. Buat manifest:

   ```bash
   python3 scripts/inventory_template.py path/ke/template.pptx \
       --code BIS-001 --name "Nama Template" --source Slidesgo \
       --url https://slidesgo.com/theme/... --attribution keep_thanks_slide \
       --overrides catalog/overrides/BIS-001.json \
       -o catalog/manifests/BIS-001.json --summary
   ```

3. Render template (`scripts/render_preview.py`) dan cocokkan dengan ringkasan per slide: peran, aksi, dan pengelompokan item.
4. Tulis koreksi di `catalog/overrides/<KODE>.json` (format: [`references/template-baru.md`](references/template-baru.md)), lalu jalankan ulang langkah 2.
5. Uji dengan satu storyline sampai `validate_deck.py` lulus.
6. Tambahkan entri di `catalog/catalog.json`, lalu bangun ulang galeri dan paket:

   ```bash
   python3 scripts/build_gallery.py
   python3 scripts/package_skill.py
   ```

### Mengubah instruksi agen

Ubah `AGENTS.md`, lalu jalankan `python3 scripts/package_skill.py` agar `SKILL.md` ikut berubah. Tes memeriksa keduanya sinkron.

### Tema orisinal

```bash
python3 themes/build_themes.py
```

Perintah ini menulis `themes/ORI-*.pptx` dan manifestnya.

### Rilis

1. Aktifkan GitHub Pages: Settings → Pages → Deploy from a branch → `main`, folder `/docs`.
2. Buat tag versi, misalnya `v1.0.0`, lalu push tag itu. Workflow `rilis paket skill` menjalankan tes dan melampirkan `slidestopslop.zip` ke halaman Releases.

### Tes

```bash
python3 -m unittest discover -s tests
```

## Lisensi

MIT, untuk kode, manifest, dokumen, dan tema orisinal. Template pihak ketiga tunduk pada lisensi pembuatnya masing-masing. Lisensi Slidesgo melarang mendistribusikan file templatenya, termasuk lewat Google Drive publik.
