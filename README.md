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

[Hubungkan MCP](#menghubungkan-mcp-publik) · [Pasang ZIP](#cara-pasang) · [Cara pakai](#cara-pakai) · [Halaman web](https://syafrieyunizar.github.io/slide-stop-slop/) · [Contoh hasil](#contoh-hasil) · [Pengelola repo](#pengelola-repo)

</div>

> [!TIP]
> Tombol di atas langsung mengunduh **`slidestopslop.zip`** versi terbaru. Di halaman Releases, **jangan** unduh *Source code (zip)*: file itu bukan skill.

---

## Menghubungkan MCP publik

**MCP Slide Stop Slop sudah aktif.** Dengan satu koneksi, aplikasi AI kamu bisa mengambil desain PowerPoint dan panduan pembuatannya. Kamu tidak perlu mengunduh ZIP atau memasang Python untuk menghubungkan layanan ini.

1. Buka **Pengaturan** di aplikasi AI yang mendukung **MCP jarak jauh** (*remote MCP*). Cari menu **Konektor**, **Integrasi**, atau **MCP**. Nama menu bisa berbeda di tiap aplikasi.
2. Pilih **Tambah koneksi** atau **Tambah server MCP**. Jika ada pilihan antara server lokal dan jarak jauh, pilih **jarak jauh**.
3. Beri nama **Slide Stop Slop**. Salin alamat ini ke kolom **URL server**.

```text
https://magicsoap.ai.id/slidestopslop/mcp
```

4. Jika aplikasi menanyakan jenis koneksi, pilih **Streamable HTTP**. Untuk autentikasi, pilih **None** atau **Tanpa autentikasi**. Kosongkan kolom API key.
5. Simpan, lalu aktifkan **Slide Stop Slop** di percakapan baru. Ketik **“Gunakan Slide Stop Slop untuk menampilkan katalog desain.”** Jika muncul daftar desain dengan kode seperti **MED** dan **SCH**, koneksi berhasil.

**Jika belum tersambung**

- Tempel alamat lengkap sampai `/mcp` di pengaturan aplikasi. Membukanya langsung di browser bisa menghasilkan pesan kesalahan karena alamat ini khusus untuk komunikasi antarprogram.
- Jika AI tidak menemukan katalog, periksa apakah koneksi aktif di percakapan itu. Jika aplikasi tidak menyediakan koneksi MCP jarak jauh, gunakan [cara pasang skill ZIP](#cara-pasang).
- Jika katalog muncul tetapi AI tidak bisa membuat file, periksa apakah aplikasi bisa mengakses GitHub, menjalankan kode, dan membuat berkas. Kamu tetap bisa meminta kerangka presentasi atau tautan template.

[Petunjuk untuk pengembang dan pemasangan lokal](mcp/README.md)

### Dari memilih desain sampai mengunduh PowerPoint

1. Ketik **“Tampilkan katalog Slide Stop Slop beserta gambar sampulnya.”** Pilih kode desain yang kamu sukai.
2. Ketik **“Tampilkan preview MED.”** AI akan menampilkan contoh halaman desain medis. Kalau aplikasi tidak menampilkan gambar, minta tautan gambarnya.
3. Unggah materi ke aplikasi AI, lalu ketik **“Buat PPTX dari dokumen ini dengan desain MED untuk presentasi 10 menit. Sertakan catatan pembicara.”**
4. Jawab pertanyaan AI bila ada. Setelah selesai, unduh file PowerPoint dari percakapan. Kalau sudah tahu kode desainnya, kamu bisa langsung mulai dari langkah 3.

AI mengambil desain, petunjuk, dan informasi tata letak dari versi GitHub yang sama. AI membuat dan memeriksa presentasi di lingkungan kerjanya sendiri. Server MCP tidak menerima dokumenmu. Aplikasi AI yang kamu pakai tetap memproses dokumen itu. Untuk menghasilkan file, aplikasi perlu mendukung akses GitHub, eksekusi kode, dan pembuatan berkas.

### Apakah saya harus memasang font?

Untuk MED, AI mendapat daftar font Archivo dan Nunito. Panduan MCP meminta AI memeriksa font yang tersedia dan mengambil font Google yang kurang ke folder sementara. Kamu tidak perlu mencari tautan unduhan sendiri. Font bawaan sistem seperti Arial tetap bergantung pada perangkat.

AI akan mencoba menyematkan font bila aplikasi dan lisensinya mengizinkan. Kalau PowerPoint di perangkat lain menampilkan huruf berbeda, minta AI menyebutkan font yang perlu dipasang atau minta versi PDF untuk dibaca. Persiapan font otomatis bergantung pada kemampuan aplikasi AI.


## Cara pasang

Unduh `slidestopslop.zip` lewat tombol di atas, lalu ikuti langkah sesuai agen yang kamu pakai. Versi rilis bisa tertinggal dari katalog di main. Untuk membuat ZIP terkini dari repo, jalankan `python3 scripts/package_skill.py` dan ambil `dist/slidestopslop.zip`.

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

Gunakan percakapan yang mendukung unggahan ZIP dan eksekusi Python. Lampirkan paket dan bahan, lalu tulis:

> Ekstrak slidestopslop.zip, baca slidestopslop/SKILL.md, lalu ikuti petunjuknya dari folder slidestopslop. Tampilkan katalog.

Selanjutnya tulis `/slidestopslop HOS preview` atau `/slidestopslop HOS Buat presentasi dari bahan saya`. Awalan ini adalah konvensi prompt. Mengunggah ZIP tidak otomatis memasang perintah. Jika Python atau dependensi tidak tersedia, gunakan Codex atau jalankan skrip lokal. Untuk data sensitif, gunakan hanya bahan yang diizinkan dan sudah dianonimkan.

</details>

<details>
<summary><strong>Codex</strong></summary>

Di Codex Cloud, pilih repo ini sebagai workspace. Di Codex lokal, buka folder hasil clone. Minta “Baca AGENTS.md dan tampilkan katalog slide-stop-slop”. Untuk membangun deck, siapkan dependensi sesuai bagian teknis di bawah. Misalnya, tulis “Gunakan IND untuk membuat presentasi dari laporan saya”.

Untuk memasang skill di Codex lokal pada macOS/Linux, ekstrak paket ke direktori skill pengguna:

```bash
mkdir -p ~/.agents/skills
unzip slidestopslop.zip -d ~/.agents/skills/
```

Buka sesi baru, lalu pilih skill dengan `$slidestopslop` dan tulis permintaan, misalnya `$slidestopslop ARV preview`. Jika belum terdeteksi, mulai ulang Codex dan periksa keberadaan `~/.agents/skills/slidestopslop/SKILL.md`.

</details>

<details>
<summary><strong>Claude Code, Cursor, dan agen terminal lain</strong></summary>

Buka repo dan minta agen mengikuti `AGENTS.md`.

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

Ketik `/slidestopslop katalog` setelah agen membaca instruksi. Klik kode untuk melihat contoh asli di galeri.

| Kode | Desain |
|---|---|
| [SCH](https://syafrieyunizar.github.io/slide-stop-slop/#sch) | Business Administration School Center |
| [MED](https://syafrieyunizar.github.io/slide-stop-slop/#med) | Disease Theme with Medical Characters |
| [IND](https://syafrieyunizar.github.io/slide-stop-slop/#ind) | Industrial Preliminary Project |
| [ENR](https://syafrieyunizar.github.io/slide-stop-slop/#enr) | Energy Infographics |
| [HOS](https://syafrieyunizar.github.io/slide-stop-slop/#hos) | Hospital Admission and Discharge |
| [ARV](https://syafrieyunizar.github.io/slide-stop-slop/#arv) | Marketing Trends: AR and VR |
| [CHS](https://syafrieyunizar.github.io/slide-stop-slop/#chs) | Center for Health Statistics |

**SCH · Business Administration School Center** dari Slidesgo

Template pendidikan ini sudah ada di paket skill. Pilih SCH tanpa mengunggah PowerPoint.

[![Pratinjau sampul SCH](docs/assets/sch/1.png)](https://syafrieyunizar.github.io/slide-stop-slop/#sch)

- `/slidestopslop SCH preview` menampilkan tujuh contoh slide asli di chat.
- `/slidestopslop SCH Buat presentasi program literasi sekolah` memilih desain ini untuk presentasimu.
- Di terminal, jalankan `python3 scripts/build_deck.py SCH storyline.json -o deck.pptx`.


**MED · Disease Theme with Medical Characters** dari Slidesgo

Template medis ini sudah ada di paket skill. Pilih MED tanpa mengunggah PowerPoint.

[![Pratinjau sampul MED](docs/assets/med/1.png)](https://syafrieyunizar.github.io/slide-stop-slop/#med)

- `/slidestopslop MED preview` menampilkan tujuh contoh slide asli di chat.
- `/slidestopslop MED Buat referat tentang asma untuk mahasiswa kedokteran` memakai template tersebut dan mempertahankan kredit di akhir.
- Di terminal, jalankan `python3 scripts/build_deck.py MED storyline.json -o deck.pptx`.

#### Pilihan template lainnya

Template eksternal diunduh sendiri dari situs asalnya, lalu diunggah ke chat. Agen membantu memilihkan.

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
| `catalog/` | Manifest dan koreksi inventaris, termasuk semua kode publik. |
| `themes/` | Template katalog publik, tema orisinal dan generator tema orisinal |
| `references/` | Format storyline, arketipe medis dan umum, aturan anti-slop, gaya bahasa, Vancouver, template baru |
| `docs/` | Halaman web GitHub Pages (dibuat oleh `scripts/build_gallery.py`) |
| `examples/` | Contoh storyline |
| `DESIGN.md` | Dokumen rancangan |

Template katalog publik beserta pratinjaunya disertakan berdasarkan konfirmasi izin distribusi dari pengelola repo. Untuk template eksternal lain, simpan hanya manifest dan tautan resmi.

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

MIT, untuk kode, manifest, dokumen, dan tema orisinal. Template pihak ketiga tunduk pada lisensi situs asalnya masing-masing. Tanpa izin khusus, lisensi Slidesgo melarang mendistribusikan file templatenya, termasuk lewat Google Drive publik.

Logo dibuat dengan bantuan AI.
