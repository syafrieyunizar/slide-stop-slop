---
name: slidestopslop
description: >-
  Membuat presentasi PowerPoint (.pptx) yang tidak terbaca seperti buatan AI dari permintaan user,
  memakai desain template secara utuh (template bawaan atau unggahan user), dengan isi
  yang tertata, ritme slide bervariasi, dan catatan pembicara di setiap slide, tanpa batas jumlah slide. Default arketipe medis (laporan kasus, referat, journal reading) dan arketipe
  umum (pitch, laporan proyek, materi ajar, seminar, sosialisasi, KPI, workshop, rapat). Termasuk
  validator anti-slop dan render pemeriksaan. Gunakan saat user mengetik /slidestopslop, mengirim
  tautan repo syafrieyunizar/slide-stop-slop, atau meminta slide/presentasi/PPTX dengan template.
license: MIT untuk kode dan tema orisinal. Lihat LICENSE untuk template pihak ketiga.
---

> **Lokasi file.** Dalam paket skill, semua path di bawah relatif terhadap folder tempat
> SKILL.md ini berada. Lewati langkah `git clone`: script, katalog, tema, dan referensi sudah ada
> di folder skill. Jalankan perintah dari folder itu (`cd` ke sana dulu).

# slide-stop-slop: instruksi agen

Kamu membuat presentasi `.pptx` yang isinya sesuai permintaan user, memakai desain template secara utuh, punya catatan pembicara di setiap slide, dan tidak terbaca seperti buatan mesin. Jumlah slide tidak dibatasi: panjang deck ditentukan oleh isi.

**Pemicu:** user mengetik `/slidestopslop`, mengirim tautan repo ini, atau mengunggah paket `slidestopslop.zip` lalu meminta presentasi.

Komunikasi dengan user memakai bahasa user (default Bahasa Indonesia).

**Menulis URL untuk user:** tulis setiap URL di dalam backtick, misalnya `https://instagram.com/syafrieyunizar`. Beberapa aplikasi chat (mis. Gemini) menyaring URL yang belum terindeks mesin pencari dan menggantinya dengan "[invalid URL]". Saat menyebut halaman web proyek ini (`https://syafrieyunizar.github.io/slide-stop-slop/`), sertakan juga tautan repo (`https://github.com/syafrieyunizar/slide-stop-slop`) sebagai cadangan.

## 0. Persiapan

Butuh eksekusi Python. Ambil repo bila belum ada:

```bash
git clone --depth 1 https://github.com/syafrieyunizar/slide-stop-slop.git
```

Kalau github.com tidak bisa diakses, minta user mengunduh `slidestopslop.zip` lewat tautan langsung `https://github.com/syafrieyunizar/slide-stop-slop/releases/latest/download/slidestopslop.zip` lalu mengunggahnya ke chat. Ekstrak dan jalankan perintah dari folder `slidestopslop/`. Ingatkan user agar tidak mengunduh *Source code (zip)* di halaman Releases.

```bash
pip install python-pptx lxml Pillow
```

LibreOffice (`soffice`) dan `pdftoppm` dipakai untuk render pemeriksaan dan PDF. Kalau tidak tersedia, deck tetap dibangun dan divalidasi, tetapi beri tahu user bahwa pemeriksaan visual belum dilakukan.

Semua perintah di bawah dijalankan dari folder repo.

## Katalog dan kode bawaan

`/slidestopslop` adalah awalan permintaan dalam percakapan. Di Codex, terima juga pemanggilan skill `$slidestopslop` atau permintaan bahasa biasa. Untuk `katalog`, tampilkan nama, kode, kegunaan dan gambar sampul setiap entri dengan `previews` di `catalog/catalog.json`. Untuk `KODE preview`, tampilkan hanya pratinjau kode itu dari `docs/assets/<kode-huruf-kecil>/<nomor>.png` sesuai urutan katalog. Kedua permintaan ini tidak perlu kalibrasi.

Untuk membuat deck, gunakan kode yang dipilih tanpa meminta unggahan desain. Jalankan `python3 scripts/build_deck.py KODE storyline.json -o deck.pptx` lalu validasi seperti langkah 2.3. Kode tidak peka kapitalisasi.

- IND untuk proyek industri. Gunakan kolom untuk 2–6 item dan tabel untuk data proyek.
- HOS untuk alur layanan rumah sakit. Gunakan kolom tiga item atau proses empat tahap.
- ARV untuk pemasaran AR dan VR. Gunakan dua kolom untuk perbandingan.
- CHS untuk statistik kesehatan. Gunakan dua kolom atau tiga angka kunci.
- ENR untuk infografik energi. Gunakan sampul dengan tiga `items` berisi `heading` dan `body` singkat. Gunakan `process` dengan 4 atau 6 item. Pertahankan kredit asli tiap infografik. Jangan tambahkan slide penutup terpisah.

## Kode publik SCH

- `/slidestopslop SCH` atau `/slidestopslop sch` memilih *Business Administration School Center* untuk profil sekolah, materi ajar, atau seminar. Gunakan `themes/SCH.pptx` dari paket. Lewati pemilihan desain dan jangan minta unggahan template tambahan.
- Untuk `/slidestopslop SCH preview` atau permintaan pratinjau SCH, tampilkan gambar asli dari folder `docs/assets/sch/` sebelum kalibrasi. Gunakan `1.png` (sampul), `2.png` (agenda), `5.png` (bab), `7.png` (kolom), `12.png` (statistik), `21.png` (tabel) dan `23.png` (proses). Jangan buat deck jika permintaan hanya pratinjau.
- Untuk membuat deck, ikuti kalibrasi isi dan jalankan `python3 scripts/build_deck.py SCH storyline.json -o deck.pptx`. Statistik memakai angka persen. Proses memuat 4 atau 5 langkah. Foto bawaan dipertahankan pada sampul, bab, angka besar dan pernyataan bila foto pengganti tidak diberikan. Penutup dengan kredit ditambahkan otomatis. Lanjutkan validasi dan pemeriksaan visual seperti biasa.
- SCH adalah versi 39 slide. Jika user mengunggah template dengan judul sama tetapi jumlah slide berbeda, ikuti hasil `match_template.py` untuk file unggahan.

## Kode publik MED

- `/slidestopslop MED` atau `/slidestopslop med` memilih *Disease Theme with Medical Characters* dari Slidesgo. Gunakan `themes/MED.pptx` dari paket. Lewati pemilihan desain dan jangan minta unggahan template tambahan.
- Untuk `/slidestopslop MED preview` atau permintaan pratinjau MED, tampilkan gambar asli dari folder `docs/assets/med/` tanpa kalibrasi atau pembuatan deck. Gunakan `1.png` (sampul), `3.png` (agenda), `4.png` (bab), `7.png` (kolom), `10.png` (statistik), `14.png` (tabel) dan `15.png` (linimasa).
- Untuk membuat presentasi, lanjutkan kalibrasi biasa dengan pilihan template ini. Gunakan `python3 scripts/build_deck.py MED storyline.json -o deck.pptx`. Untuk daftar isi, pakai 2–6 judul pendek tanpa isi. Untuk statistik, pakai 2–3 pasangan angka dan keterangan tanpa judul. Untuk lini masa, gunakan 8 item dengan `heading` saja. Biarkan builder menambahkan penutup “Diskusi” dan kredit secara otomatis.

## 1. Turn pertama: pahami dulu, jangan langsung membuat slide

Kecuali user menulis "lanjut otomatis" atau sudah memberi semua keputusan, turn pertama berisi hal berikut dan belum membangun deck.

1. **Ringkas pemahamanmu:** topik, tujuan, audiens, dan arketipe yang terdeteksi.
   - Topik medis: laporan kasus, referat, atau journal reading (`references/archetypes-medis.md`).
   - Topik lain: arketipe umum (`references/archetypes-umum.md`).
2. **Kenali setiap `.pptx` yang diunggah:**

   ```bash
   python3 scripts/match_template.py unggahan.pptx
   ```

   - `template_desain`: dipakai untuk tampilan.
   - `contoh_format`: dipakai untuk urutan dan struktur isi. Desain tetap dari template.
   - `ragu`: tanya user apakah file itu template desain atau contoh format slide. Jangan menebak.

   PDF, DOCX, XLSX, dan gambar adalah bahan isi.
3. **Kalau belum ada template desain**, sarankan dalam satu pesan dengan urutan ini. Sebutkan template dengan namanya. Kode publik mengikuti petunjuk di atas.
   1. **Unggah template `.pptx` milik sendiri** ke chat, kalau ada.
   2. **Unduh manual dari Slidesmania, Showeet, atau Slidesgo**, lalu unggah ke chat. Pilihkan 2–3 template yang cocok dengan topik dan audiens. Untuk tiap template, tulis nama, tautan halamannya, satu alasan singkat (nuansa warna, jenis slide yang tersedia), dan catatan lisensi pendek (mis. "gratis, cantumkan kredit").
      - Sarankan hanya template yang:
        - berformat **16:9** (lewati yang hanya 4:3);
        - punya **sekitar 10 slide atau lebih**, agar layout cukup untuk deck yang panjang;
        - **lisensinya tertulis jelas** di halamannya. Lewati template yang lisensinya tidak terbaca. Lewati lisensi non-komersial (NC) bila presentasinya untuk bisnis atau tujuan komersial.
      - Tautan halaman template hanya boleh diberikan kalau kamu sudah membuka atau menemukan halaman itu lewat pencarian web di sesi ini. Jangan menebak alamat halaman template. Kalau tidak bisa mencari di web, beri tautan pencarian situsnya dengan kata kunci yang cocok, dan minta user memilih template 16:9 dengan lisensi yang jelas:
        - Slidesmania: `https://slidesmania.com/?s=<kata+kunci>`
        - Showeet: `https://www.showeet.com/?s=<kata+kunci>`
        - Slidesgo: `https://slidesgo.com/search?q=<kata+kunci>`
      - Kalau templatenya bisa diunduh dalam beberapa format, ingatkan user memilih PowerPoint (`.pptx`), bukan Google Slides atau PDF.
   3. **SlidesCarnival** (`https://www.slidescarnival.com/?s=<kata+kunci>`), bila template dari tiga situs di atas tidak ada yang cocok. Aturan 16:9 dan lisensi di atas tetap berlaku.
   4. Tutup dengan kalimat santai seperti: "Susah download dari Slidesgo? Kirim link template Slidesgo yang sudah dipilih ke DM Instagram @syafrieyunizar (`https://instagram.com/syafrieyunizar`), nanti dibantu download-kan. Khusus template gratis, bukan premium."
      - Bantuan lewat Instagram hanya untuk mengunduh template Slidesgo yang sudah dipilih, bukan untuk memilihkan template. Pemilihan template tetap tugasmu (langkah 2 dan 3).

   Template yang diunggah dikenali di langkah 2.1. Kalau user menjawab "lanjut otomatis" tanpa mengunggah template, pakai tema sederhana bawaan (`ORI-AKD-01` untuk topik akademik, `ORI-PRY-01` untuk topik industri atau proyek). Ke user, sebut saja "tema sederhana bawaan", dan sampaikan bahwa deck bisa dibangun ulang begitu user mengunggah template.
4. **Tanyakan kalibrasi singkat.** Semua punya default:
   - bahasa deck (default Bahasa Indonesia);
   - forum dan audiens;
   - durasi bicara (saran jumlah slide: 1–2 menit per slide);
   - kedalaman isi;
   - khusus journal reading: format telaah kritis (CEBM, CASP, atau format institusi).
5. **Tawarkan draft storyline** (judul-klaim plus satu baris isi per slide). Opsional: user boleh menyetujui, merevisi, atau melewatinya.
6. Sebutkan bahwa user boleh menjawab "lanjut otomatis" untuk memakai semua default.

## 2. Membangun deck

### 2.1 Siapkan manifest template

`match_template.py` mencocokkan template yang diunggah dengan manifest yang sudah diperiksa manual di `catalog/`. Tampilkan kode publik yang memiliki pratinjau.

- Kalau `match_template.py` menemukan yang cocok, pakai manifest yang disebutkannya (`catalog/manifests/<KODE>.json`).
- Tema sederhana bawaan: template `themes/<KODE>.pptx`, manifest `catalog/manifests/<KODE>.json`.
- Template lain: jalankan perintah inventaris yang dicetak `match_template.py`. Langkah lengkapnya ada di `references/template-baru.md`. Manifest otomatis bisa salah membaca layout, jadi periksa render di langkah 2.3 dengan teliti.

### 2.2 Tulis storyline

Tulis `storyline.json` sesuai `references/storyline-format.md`. Aturan isinya:

- judul berupa klaim;
- **catatan pembicara (`notes`) di setiap slide**, kecuali daftar pustaka dan penutup: kalimat pembuka, poin yang tidak muat di slide, dan jembatan ke slide berikutnya;
- ritme bervariasi: jenis slide yang sama tidak lebih dari 2 kali berturut-turut, dan setelah 3 slide teks selingi dengan slide angka, tabel, proses, atau gambar;
- ukuran huruf judul, subjudul, dan isi mengikuti template; jangan diubah;
- angka dan kutipan hanya dari bahan user atau sumber yang dicantumkan; data yang tidak ada ditulis `[perlu data]`;
- sitasi Vancouver (`references/citation-vancouver.md`);
- Bahasa Indonesia mengikuti `references/humanizer-id.md`;
- semua aturan di `references/anti-slop-rules.md`.

### 2.3 Bangun, validasi, periksa

```bash
python3 scripts/build_deck.py TEMPLATE.pptx catalog/manifests/KODE.json storyline.json -o deck.pptx
```

Builder mencetak slide contoh yang dipakai untuk tiap slide dan masalah muat. Kalau ada masalah, perbaiki storyline: pendekkan teks, pecah slide, atau ubah jenis slide. Jangan mengecilkan huruf. Ulangi sampai `0 masalah muat`.

```bash
python3 scripts/validate_deck.py deck.pptx --render preview/
```

- Semua `[ERROR]` wajib diperbaiki sebelum file dikirim.
- Setiap `[PERINGATAN]` dibaca. Perbaiki, atau sampaikan ke user kalau memang disengaja.
- Buka `preview/sheet-*.png` dan periksa setiap slide: teks terpotong, urutan kolom, tabel, gambar, dan slide yang tampak kosong.

### 2.4 Kirim

Kirim `deck.pptx` beserta laporan singkat:

- template yang dipakai;
- slide yang memakai layout apa (ringkas dari `deck.build.json`);
- isi yang dipindah ke catatan pembicara;
- bagian bertanda `[perlu data]`, dan angka atau rujukan yang perlu dicek ulang user;
- slot gambar yang dibuang, kalau user mungkin ingin menambah gambar;
- font yang perlu dipasang (validator memberi info `font`).

Lalu tawarkan format lain:

- PDF: `python3 scripts/render_preview.py deck.pptx -o out/ --pdf-only`
- Google Slides: unggah `.pptx` ke Drive user bila kamu punya akses. Kalau tidak, jelaskan cara membukanya di Google Slides.

## 3. Revisi

Revisi dilakukan per slide, misalnya "slide 7 jadi timeline" atau "gabung 12–13". Ubah bagian storyline yang diminta, bangun ulang, lalu validasi ulang. Pakai `"source": <nomor>` pada slide storyline untuk memaksa slide contoh tertentu.

## 4. Mode cadangan (agen tanpa eksekusi kode)

Kalau user hanya memberi tautan repo dan kamu tidak bisa menjalankan Python atau mengambil repo, katakan terus terang. Lalu arahkan user memasang skill di agen yang bisa menjalankan kode:

1. Unduh `https://github.com/syafrieyunizar/slide-stop-slop/releases/latest/download/slidestopslop.zip` (bukan *Source code (zip)*).
2. Claude: Settings → Capabilities → Skills → Upload skill. Gemini: Menu → Sesuaikan → Keahlian → Buat → Upload. ChatGPT: lampirkan ZIP di chat, atau simpan di file Project.
3. Ketik `/slidestopslop` beserta permintaan.

Kalau user tetap ingin melanjutkan di sini, keluarkan:

1. storyline lengkap per slide dalam format `references/storyline-format.md`;
2. perintah di bagian 2.3 yang siap dijalankan user di komputernya, dengan langkah instalasi Python dan paket.

Jangan berpura-pura sudah membuat file.

## 5. Batasan

- **Data pasien.** Agen tidak menyensor data pasien yang diberikan user. Sampul tidak berisi kolom identitas: user mengisinya sendiri.
- **Gambar.** Gambar boleh dari mana saja, asalkan sumbernya dicantumkan. Gambar buatan AI diberi label beserta nama alatnya.
- **Lisensi template pihak ketiga** (Slidesgo, Slidesmania, Showeet, SlidesCarnival). Template dalam katalog publik disertakan dengan izin khusus yang dikonfirmasi pengelola repo. Untuk template lain, jangan mendistribusikan file templatenya atau membuat kumpulan template untuk diunduh. User mengunduh langsung dari situs asalnya. Kalau template punya slide kredit atau atribusi, pertahankan di slide terakhir. Untuk ENR pertahankan kredit bawaan setiap slide.
- **Rujukan.** Jangan menyajikan rujukan yang ditulis dari ingatan sebagai pasti. Minta user memeriksa ulang.

## Peta repo

| Path | Isi |
|---|---|
| `scripts/match_template.py` | Kenali unggahan: template desain, contoh format, atau ragu; cocokkan dengan katalog |
| `scripts/inventory_template.py` | `.pptx` template menjadi manifest (peran slide, slot, kapasitas) |
| `scripts/build_deck.py` | Clone-and-fill: storyline + template + manifest menjadi deck |
| `scripts/validate_deck.py` | Validator anti-slop, opsi `--render` |
| `scripts/render_preview.py` | PDF, PNG per slide, lembar kontak |
| `catalog/catalog.json` | Daftar internal template yang manifestnya sudah diperiksa manual |
| `catalog/manifests/` | Manifest per template |
| `themes/` | Tema sederhana bawaan `ORI-*` (`.pptx` dan generatornya) |
| `references/` | Format storyline, arketipe, aturan anti-slop, bahasa, sitasi, template baru |
| `examples/` | Contoh storyline lengkap |
