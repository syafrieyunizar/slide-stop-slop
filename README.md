<!--
Catatan untuk agen AI: kalau user memberimu tautan repo ini, baca dan ikuti AGENTS.md
(https://github.com/syafrieyunizar/slide-stop-slop/blob/main/AGENTS.md) sebelum menjawab.
-->

<div align="center">

<img src="docs/assets/banner.jpg" alt="Slide Stop Slop" width="720" />

**Presentasi `.pptx` dari AI yang isinya tertata, nyaman dipandang, dan siap dibawakan, dengan catatan pembicara di setiap slide.**

Skill untuk Claude, ChatGPT, Gemini, dan agen AI lain. Laporan kasus, referat, journal reading, sampai presentasi umum. Jumlah slide mengikuti isi.

[![Rilis terbaru](https://img.shields.io/github/v/release/syafrieyunizar/slide-stop-slop?label=rilis&color=E63946)](https://github.com/syafrieyunizar/slide-stop-slop/releases/latest)
![Output .pptx](https://img.shields.io/badge/output-.pptx-D24726)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)
[![Lisensi MIT](https://img.shields.io/badge/lisensi-MIT-64748B)](#lisensi)

<br>

<a href="https://github.com/syafrieyunizar/slide-stop-slop/releases/latest/download/slidestopslop.zip"><img src="https://img.shields.io/badge/UNDUH%20SKILL-slidestopslop.zip-E63946?style=for-the-badge" alt="Unduh slidestopslop.zip" height="44" /></a>

[Cara pasang](#cara-pasang) · [Cara pakai](#cara-pakai) · [Halaman web](https://syafrieyunizar.github.io/slide-stop-slop/) · [Contoh hasil](#contoh-hasil) · [Pengelola repo](#pengelola-repo)

</div>

> [!TIP]
> Tombol di atas langsung mengunduh **`slidestopslop.zip`** versi terbaru. Di halaman Releases, **jangan** unduh *Source code (zip)*: file itu bukan skill.

---

## Cara pasang

Unduh `slidestopslop.zip` lewat tombol di atas, lalu ikuti langkah sesuai agen yang kamu pakai. File ZIP tidak perlu diekstrak, kecuali untuk Claude Code.

<details open>
<summary><strong>Claude (claude.ai, aplikasi desktop dan HP)</strong></summary>

1. Pastikan fitur eksekusi kode (*Code execution and file creation*) aktif di pengaturan.
2. Buka **Settings → Capabilities → Skills** (di versi terbaru: **Customize → Skills**), klik **Upload skill**, lalu pilih `slidestopslop.zip`.
3. Buka chat baru, ketik `/slidestopslop` beserta permintaanmu.

</details>

<details>
<summary><strong>Gemini (gemini.google.com)</strong></summary>

1. Klik **Menu → Sesuaikan → Keahlian (Skills)**.
2. Klik **Buat → Upload**, lalu pilih `slidestopslop.zip`.
3. Tinjau pratinjau, lalu klik **Buat**.
4. Buka chat baru, ketik `@slidestopslop` atau `/slidestopslop` beserta permintaanmu.

Bisa juga langsung di chat: lampirkan ZIP-nya lalu ketik "Pasang dan simpan sebagai skill". Cara lewat menu lebih aman karena repo ini punya banyak subfolder.

</details>

<details>
<summary><strong>ChatGPT</strong></summary>

ChatGPT belum punya menu pasang skill seperti Claude dan Gemini. Pilih salah satu:

- **Sekali pakai:** di chat baru, lampirkan `slidestopslop.zip`, lalu ketik `/slidestopslop` beserta permintaanmu.
- **Dipakai berulang:** buat **Project**, tambahkan `slidestopslop.zip` ke file project, lalu isi instruksi project dengan: `Ikuti SKILL.md di dalam slidestopslop.zip setiap kali user mengetik /slidestopslop.`

</details>

<details>
<summary><strong>Claude Code, Codex, Cursor, dan agen terminal lain</strong></summary>

Tempel tautan repo ini lalu ketik `/slidestopslop` beserta permintaanmu. Agen akan membaca `AGENTS.md` dan menyiapkan semuanya.

Untuk memasang sebagai skill Claude Code:

```bash
mkdir -p ~/.claude/skills && unzip slidestopslop.zip -d ~/.claude/skills/
```

</details>

<details>
<summary><strong>Agen lain yang bisa menjalankan kode</strong></summary>

Lampirkan `slidestopslop.zip` atau tempel tautan repo ini, lalu ketik `/slidestopslop`. Agen tanpa eksekusi kode tetap bisa menyusun storyline dan memberi perintah yang bisa kamu jalankan sendiri.

</details>

---

## Cara pakai

Ketik `/slidestopslop`, ceritakan presentasi yang kamu butuhkan, dan lampirkan bahanmu (PDF, DOCX, gambar, atau `.pptx` template).

> /slidestopslop Buatkan referat astrositoma untuk presentasi 20 menit di bagian bedah saraf. Template terlampir.

Di jawaban pertama, agen belum langsung membuat slide. Agen akan:

1. merangkum pemahamannya (topik, tujuan, audiens, jenis presentasi);
2. mengenali file `.pptx` yang kamu unggah, apakah itu template desain atau contoh format slide;
3. menyarankan template kalau kamu belum punya;
4. menanyakan bahasa, forum, durasi, dan kedalaman isi;
5. menawarkan draf alur slide.

Jawab **"lanjut otomatis"** kalau ingin langsung jadi dengan pengaturan bawaan.

### Template

**MED · Disease Theme with Medical Characters** dari Slidesgo

Lihat [contoh tata letak MED](https://syafrieyunizar.github.io/slide-stop-slop/#med) atau [cari template di Slidesgo](https://slidesgo.com/search?q=Disease+Theme+with+Medical+Characters). Unduh versi PowerPoint lalu unggah ke chat. File asli dan ilustrasi Slidesgo tidak disertakan dalam paket.

- `/slidestopslop MED preview` menampilkan pratinjau slide dari file yang kamu unggah. Fitur ini memerlukan LibreOffice dan Poppler.
- `/slidestopslop MED Buat referat tentang asma untuk mahasiswa kedokteran` memakai template tersebut dan mempertahankan kredit di akhir.
- Dari terminal, gunakan `python3 scripts/build_deck.py unggahan.pptx MED storyline.json -o deck.pptx`. Kode menggantikan argumen path manifest.

#### Pilihan template lainnya

Semua template diunduh sendiri dari situs asalnya, lalu diunggah ke chat. Agen membantu memilihkan.

1. **Punya template sendiri?** Unggah `.pptx`-nya ke chat.
2. **Belum punya?** Agen memilihkan 2–3 template 16:9 dengan lisensi jelas dari Slidesmania, Showeet, atau Slidesgo yang cocok dengan topikmu, lengkap dengan tautannya. Unduh versi PowerPoint (`.pptx`), lalu unggah ke chat.
3. **Belum ada yang cocok?** Coba SlidesCarnival.

Susah download dari Slidesgo? Kirim link template Slidesgo yang sudah dipilih agen ke DM Instagram [@syafrieyunizar](https://instagram.com/syafrieyunizar), nanti dibantu download-kan. Khusus template gratis, bukan premium.

Kalau kamu menjawab "lanjut otomatis" tanpa memilih atau mengunggah template, deck memakai tema sederhana bawaan. Deck bisa dibangun ulang kapan saja setelah kamu mengunggah template.

---

## Contoh hasil

Referat astrositoma (22 slide) dengan template [Business Administration School Center](https://slidesgo.com/theme/business-administration-school-center) dari Slidesgo, dibangun dari `examples/referat-astrositoma/storyline.json`. Slide kredit Slidesgo tetap di akhir.

![Contoh slide referat astrositoma dengan template Business Administration School Center](.github/assets/contoh-referat-akd-001.jpg)

## Fitur

Template hanya sebagian dari hasil. Yang membuat deck nyaman dipandang dan enak dibawakan ada di isinya:

- **Isi dipilih, bukan dijejalkan.** Satu gagasan per slide, judul berupa klaim, dan angka hanya dari bahanmu atau sumber yang dicantumkan. Data yang tidak ada ditandai `[perlu data]`.
- **Layout mengikuti isi.** Tiga langkah masuk ke slide proses, angka ke slide statistik, perbandingan ke kolom atau tabel. Teks yang tidak muat dipecah ke slide berikutnya, bukan dikecilkan.
- **Hierarki huruf dari template.** Ukuran judul, subjudul, dan isi tidak diubah, karena perbandingannya sudah dirancang desainer template. Font, warna, dan ornamen juga dipakai utuh.
- **Ritme tidak monoton.** Jenis slide berganti-ganti. Setelah beberapa slide teks, ada selingan angka, tabel, proses, atau gambar.
- **Catatan pembicara di setiap slide.** Kalimat pembuka, penjelasan yang tidak muat di slide, dan jembatan ke slide berikutnya. Tinggal dibaca saat latihan.
- **Validator anti-slop.** Deck diperiksa sebelum dikirim: sisa teks contoh, teks terpotong, layout dan jenis slide berulang, catatan pembicara kosong, gambar tanpa sumber, huruf terlalu kecil, emoji, dan kalimat klise.
- **Arketipe medis bawaan:** laporan kasus, referat, journal reading (CEBM, CASP, atau format institusi). Topik lain memakai arketipe umum.
- **Bahasa Indonesia yang wajar** dan sitasi Vancouver.
- **Keluaran `.pptx`**, bisa diubah ke PDF atau dibuka di Google Slides.

---

## Pengelola repo

<details>
<summary><strong>Pipeline manual</strong></summary>

```bash
pip install python-pptx lxml Pillow
```

```bash
python3 scripts/match_template.py unggahan.pptx
```

```bash
python3 scripts/build_deck.py TEMPLATE.pptx catalog/manifests/KODE.json storyline.json -o deck.pptx
```

```bash
python3 scripts/validate_deck.py deck.pptx --render preview/
```

- `match_template.py` mengenali unggahan: template desain, contoh format, atau ragu.
- `build_deck.py` mencetak slide contoh yang dipakai per slide dan masalah muat. Laporan lengkap ditulis ke `deck.build.json`. Kode keluar 1 berarti masih ada teks atau tabel yang tidak muat.
- `validate_deck.py` keluar dengan kode 1 bila ada ERROR. Render butuh LibreOffice dan `pdftoppm`.
- Format storyline: [`references/storyline-format.md`](references/storyline-format.md).

</details>

<details>
<summary><strong>Isi repo</strong></summary>

| Path | Isi |
|---|---|
| `AGENTS.md` | Instruksi untuk semua agen. `SKILL.md` dibuat otomatis dari file ini. |
| `scripts/` | Inventaris template, pencocokan manifest, builder, validator, render, halaman web, paket skill |
| `catalog/` | Katalog internal: manifest yang sudah diperiksa manual dan override inventaris. Tidak ditampilkan ke user. |
| `themes/` | Tema sederhana bawaan (`ORI-AKD-01`, `ORI-PRY-01`) dan generatornya, untuk "lanjut otomatis" tanpa template |
| `references/` | Format storyline, arketipe medis dan umum, aturan anti-slop, gaya bahasa, Vancouver, template baru |
| `docs/` | Halaman web GitHub Pages (dibuat oleh `scripts/build_gallery.py`) |
| `examples/` | Contoh storyline |
| `DESIGN.md` | Dokumen rancangan |

File template pihak ketiga (Slidesgo, Slidesmania, Showeet, dan lainnya) **tidak** disimpan di repo. Repo hanya menyimpan manifest buatan sendiri dan tautan ke sumber resmi.

</details>

<details>
<summary><strong>Menambah manifest teruji (opsional)</strong></summary>

Agen membuat manifest otomatis untuk setiap template yang diunggah, jadi katalog tidak wajib diisi. Manifest yang diperiksa manual hanya membuat hasil template populer lebih rapi: `match_template.py` mengenalinya dari sidik struktur dan memakainya tanpa perlu kode dari user.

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
6. Tambahkan entri di `catalog/catalog.json`, lalu bangun ulang paket skill:

   ```bash
   python3 scripts/package_skill.py
   ```

</details>

<details>
<summary><strong>Instruksi agen, tema, rilis, tes</strong></summary>

- **Instruksi agen:** ubah `AGENTS.md`, lalu jalankan `python3 scripts/package_skill.py` agar `SKILL.md` ikut berubah. Tes memeriksa keduanya sinkron.
- **Tema sederhana bawaan:** `python3 themes/build_themes.py` menulis `themes/ORI-*.pptx` dan manifestnya.
- **Rilis:** buat rilis baru di GitHub dengan tag `vX.Y.Z` dari `main`. Workflow `rilis paket skill` menjalankan tes dan melampirkan `slidestopslop.zip`. Biarkan *release immutability* mati, karena ZIP diunggah sesudah rilis terbit.
- **Halaman web:** GitHub Pages dari `main`, folder `/docs`. Setelah mengubah teksnya, jalankan `python3 scripts/build_gallery.py`.
- **Tes:** `python3 -m unittest discover -s tests`

</details>

## Lisensi

MIT, untuk kode, manifest, dokumen, dan tema orisinal. Template pihak ketiga tunduk pada lisensi situs asalnya masing-masing. Lisensi Slidesgo, misalnya, melarang mendistribusikan file templatenya, termasuk lewat Google Drive publik.

Logo dibuat dengan bantuan AI.
