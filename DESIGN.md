# slide-stop-slop — Dokumen Desain (v1)

Status: v1 sudah diimplementasikan (lihat bagian 16). Uji lintas agen belum dilakukan.
Pemicu: `/slidestopslop`

## 1. Tujuan

Agen AI membuat presentasi `.pptx` yang:

- isinya sesuai permintaan user, tanpa isian generik dan tanpa data karangan;
- memakai desain template pilihan user secara utuh (ornamen, ilustrasi, layout), bukan hanya warna dan font;
- nyaman dipandang: layout dipilih sesuai isi, hierarki huruf mengikuti template, dan ritme slide bervariasi;
- siap dibawakan: setiap slide punya catatan pembicara;
- tidak dibatasi jumlah halaman, karena panjang deck ditentukan oleh isi;
- tetap bisa diedit penuh di PowerPoint atau Google Slides.

Arketipe medis (laporan kasus, referat, journal reading) menjadi default. Topik non-medis langsung memakai arketipe umum.

Repo ini berdiri sendiri. `medical-journal-slides` akan dipensiunkan setelah repo ini matang.

## 2. Ruang lingkup v1

Masuk v1:

- alur percakapan lengkap (Bagian 4);
- mesin "clone and fill" berbasis manifest template (Bagian 7);
- katalog internal manifest teruji dan halaman web GitHub Pages (Bagian 8);
- dua tema orisinal buatan kode (Bagian 9);
- validator anti-slop (Bagian 11);
- output `.pptx`, lalu tawaran konversi ke PDF atau Google Slides.

Belum masuk v1:

- preview isi milik user pada beberapa template sebelum deck dibangun;
- sensor otomatis data pasien (sengaja tidak dilakukan agen);
- kolom identitas di sampul (user mengedit manual).

## 3. Bentuk distribusi

Repo adalah sumber utama. Dari repo yang sama dihasilkan paket skill.

| File | Fungsi |
|---|---|
| `AGENTS.md` | Pintu masuk untuk semua agen: instruksi ringkas dan alur. |
| `SKILL.md` | Isi sama dengan `AGENTS.md`, ditambah frontmatter skill Claude. |
| Release `slidestopslop.zip` | Paket berisi instruksi, script, referensi, manifest, dan tema orisinal. |

Agen utama: Claude (claude.ai). Tetap harus bisa jalan di ChatGPT dan Gemini.

| Cara pakai | Syarat |
|---|---|
| Pasang ZIP sebagai skill di Claude | Paling mulus. Script sudah ada di sandbox. |
| Kirim tautan repo ke agen | Sandbox agen harus boleh mengakses github.com untuk mengambil script. |
| Unggah ZIP ke agen mana pun, lalu ketik `/slidestopslop` | Agen harus punya eksekusi kode. |

`/slidestopslop` hanya menjadi perintah resmi di Claude Code. Di chat lain, kata itu didefinisikan sebagai kata pemicu di `AGENTS.md` dan `SKILL.md`.

Mode cadangan untuk agen tanpa eksekusi kode: agen mengeluarkan storyline lengkap per slide dan script Python siap jalan, lalu menjelaskan cara menjalankannya.

## 4. Alur penggunaan

### Turn 1: user memicu

User mengetik `/slidestopslop` dan menyertakan permintaan. Lampiran bisa ada, bisa juga tidak.

### Turn 1: balasan agen (belum membuat slide)

1. Agen menyimpulkan pemahamannya: topik, tujuan, audiens, dan arketipe yang terdeteksi.
2. Agen mengklasifikasikan setiap lampiran (Bagian 5). Kalau ragu, agen bertanya mana yang template desain dan mana yang contoh format slide.
3. Kalau belum ada template desain, agen menyarankan dengan urutan ini:
   1. Unggah template `.pptx` milik sendiri ke chat.
   2. Unduh manual dari Slidesmania, Showeet, atau Slidesgo, lalu unggah ke chat. Agen memilihkan 2–3 template yang cocok dengan topik, masing-masing dengan nama, tautan, alasan singkat, dan catatan lisensi. Syaratnya: 16:9, sekitar 10 slide atau lebih, dan lisensi tertulis jelas (lisensi non-komersial dilewati untuk presentasi bisnis). Tautan halaman template hanya diberikan kalau agen sudah melihat halaman itu lewat pencarian web; kalau tidak, agen memberi tautan pencarian situsnya.
   3. SlidesCarnival, bila belum ada yang cocok. Rencana: template SlidesCarnival yang lisensinya membolehkan akan disimpan di repo dan tampil di halaman web dengan pratinjau, seperti situs template.
   4. Penutup santai: "Susah download dari Slidesgo? Kirim link template Slidesgo yang sudah dipilih ke DM Instagram @syafrieyunizar, nanti dibantu download-kan. Khusus template gratis, bukan premium." Pemilik repo hanya membantu mengunduh; pemilihan template tetap oleh agen.
   5. Kalau user menjawab "lanjut otomatis" tanpa template, agen memakai tema sederhana bawaan (Bagian 9) dan menyampaikan bahwa deck bisa dibangun ulang setelah template diunggah. Tema bawaan baru ditahan dulu sampai tampilannya tidak terasa generik.

   Entri dengan template_file dan previews memakai kode publik. Untuk semua entri katalog, `match_template.py` mengenali template yang sudah punya manifest teruji dari sidik strukturnya. Template lain dibuatkan manifest otomatis. Halaman web dan paket skill memakai render dari template bawaan yang ditandai dengan `previews` di katalog.

   Agen menulis setiap URL di dalam backtick, karena sebagian aplikasi chat (mis. Gemini) mengganti URL yang belum terindeks dengan "[invalid URL]".
4. Agen mengajukan pertanyaan kalibrasi singkat. Semua punya nilai default:
   - bahasa (default Bahasa Indonesia);
   - forum dan audiens;
   - durasi bicara;
   - kedalaman isi;
   - khusus journal reading: format telaah kritis yang diinginkan (lihat Bagian 6).
5. Agen menawarkan draft storyline (judul-klaim plus satu baris isi per slide). Tahap ini opsional: user boleh menyetujui, merevisi, atau melewatinya.
6. User boleh menjawab "lanjut otomatis" untuk memakai semua default.

### Turn 2: user menjawab

### Turn 3: agen membangun

1. Agen membangun deck dan menjalankan validator. Semua error diperbaiki sebelum file dikirim.
2. Agen mengirim `.pptx` beserta laporan singkat:
   - slide mana memakai layout apa;
   - isi apa yang dipindah ke speaker notes;
   - bagian mana yang ditandai `[perlu data]`.
3. Agen menawarkan format lain: PDF atau Google Slides.

### Revisi

Revisi dilakukan per slide (contoh: "slide 7 jadi timeline", "gabung 12–13"). Deck tidak dibangun ulang dari awal.

## 5. Jenis unggahan

| Jenis | Ciri | Dipakai untuk |
|---|---|---|
| Template desain | Teks contoh (mis. "Mercury is the closest planet…", "2XXX"), slide instruksi, paket ikon, banyak layout tanpa isi nyata | Tampilan visual |
| Contoh format slide | Isi nyata, mis. referat atau laporan kasus dari institusi, urutan bagian yang jelas | Struktur dan urutan isi |
| Bahan isi | PDF jurnal, catatan, DOCX, data XLSX/CSV, gambar | Isi slide |

Aturan:

- Template desain dan contoh format diperlakukan terpisah. Desain diambil dari template, struktur diambil dari contoh format.
- Kalau sebuah `.pptx` tidak jelas jenisnya, agen wajib bertanya sebelum membangun.
- Satu file boleh berperan ganda kalau user menyatakannya.

## 6. Arketipe

### Medis (default)

**Laporan kasus.** Default urutan:
Identitas → Anamnesis → Pemeriksaan Fisik → Pemeriksaan Penunjang → Diagnosis → Tatalaksana → Follow-up → Prognosis → Pembahasan → Daftar Pustaka.
Kalau user memberi format sendiri atau mengunggah contoh, format user yang dipakai. Agen tidak menyensor data pasien.

**Referat.** Default urutan:
Pendahuluan → Tinjauan Pustaka (per subbab) → Kesimpulan → Daftar Pustaka.
Format user atau contoh yang diunggah menggantikan default ini.

**Journal reading.** Struktur mengikuti desain studi:

- RCT / uji klinis
- meta-analisis / tinjauan sistematis
- kohort / kasus-kontrol / potong lintang
- tinjauan naratif
- pedoman klinis
- laporan kasus

Agen menanyakan format telaah yang diinginkan user (mis. CEBM: Validity–Importance–Applicability, atau CASP). Kalau user tidak menjawab, agen memilih yang sesuai desain studi.

### Umum

Dipakai langsung untuk topik non-medis. Yang ditetapkan adalah pola alur, bukan jumlah slide:

| Arketipe | Pola alur |
|---|---|
| Pitch / proposal | masalah → bukti → solusi → cara kerja → angka → permintaan |
| Laporan proyek / progres | tujuan → status → capaian → kendala → langkah berikut |
| Materi ajar / kuliah | tujuan belajar → konsep → contoh → latihan → rangkuman |
| Seminar / talk | pertanyaan pembuka → argumen → bukti → kesimpulan |
| Sosialisasi / penyuluhan | masalah sehari-hari → fakta → yang harus dilakukan → kontak |
| Laporan kinerja / KPI | ringkasan angka → tren → penyebab → tindakan |
| Workshop / pelatihan | tujuan → langkah praktik → latihan → evaluasi |
| Rapat keputusan | konteks → opsi → perbandingan → rekomendasi |

## 7. Mesin template: "clone and fill"

Template Slidesgo menaruh dekorasinya (grup shape, ilustrasi, garis) langsung di slide contoh, bukan di master. Karena itu slide contoh tidak boleh dihapus lalu dibangun ulang. Langkahnya:

1. **Kenali template.** Template dicocokkan dengan manifest katalog lewat sidik struktur: jumlah slide, nama layout, dan teks judul slide contoh. Hash file tidak dipakai, karena unduhan ulang bisa sedikit berbeda.
2. **Inventaris.** Kalau template tidak ada di katalog, script inventaris membuat manifest sementara di sandbox.
3. **Rencana isi.** Storyline disusun tanpa memikirkan desain.
4. **Pemetaan.** Setiap slide storyline dipasangkan ke slide contoh yang bentuknya paling cocok (mis. isi 4 langkah ke slide proses 01–05).
5. **Duplikasi dan isi.** Slide contoh diduplikasi dan slotnya diisi. Slot yang tidak terpakai dihapus bersama dekorasi pasangannya.
6. **Bersihkan.** Semua slide contoh asli dibuang, kecuali slide Thanks.
7. **Fallback.** Kalau tidak ada slide contoh yang cocok, slide dibangun dari layout master dengan gaya turunan tema.

Isi manifest per template:

- ukuran slide, warna tema, font (termasuk font Google yang perlu fallback);
- peran tiap slide contoh: sampul, daftar isi, pembuka bagian, 1 kolom, 2 kolom, 3–4 pilar, angka besar, kutipan, proses/timeline, tabel, grafik, gambar+teks, tim, penutup;
- slot teks per slide (placeholder maupun text box biasa) beserta perannya dan kapasitas karakternya;
- slide yang dibuang: instruksi, "Contents of this template", resource, "Fonts & colors used", paket ikon;
- slide yang wajib dipertahankan: Thanks/atribusi;
- daftar teks contoh untuk deteksi sisa;
- grafik berupa gambar tautan Google Sheets, ditandai untuk diganti grafik native.

Paket ikon template dipakai sebagai pustaka aset (ikon digandakan dari slide ikon), lalu slide ikonnya dibuang.

**Atribusi.** Slide Thanks dari template dipertahankan sebagai slide terakhir. Tidak ada watermark di slide lain.

**Pembuatan manifest katalog.** Pemilik repo mengunggah `.pptx` ke sesi pengembangan. Script membuat draf manifest, lalu dicek dengan render. Koreksi manual disimpan di `catalog/overrides/<KODE>.json` dan diterapkan setiap kali manifest dibuat ulang. Untuk template eksternal tanpa izin distribusi, yang di-commit hanya manifest dan override. File `.pptx` diabaikan lewat `.gitignore`.

**Item yang dikunci.** Bila item berbagi konektor atau garis dengan item lain (bagan, peta, proses zig-zag), override menetapkan `min_items` = `max_items`. Mesin pemetaan hanya memakai slide itu untuk isi dengan jumlah item yang sama persis.

## 8. Katalog internal dan halaman web

Format kode internal umumnya `KAT-NNN`. Kode publik `SCH` memilih template pendidikan bawaan dan `MED` memilih template medis bawaan.

| Kode | Kategori |
|---|---|
| `MED` | Medis |
| `AKD` | Akademik dan pendidikan |
| `BIS` | Bisnis dan pitch |
| `PRY` | Proyek dan industri |
| `TEK` | Teknologi |
| `SOS` | Sosialisasi dan publik |
| `KRE` | Kreatif |
| `MIN` | Minimalis |
| `ORI` | Tema orisinal buatan kode (Bagian 9) |

Isi awal:

| Kode | Nama | Sumber |
|---|---|---|
| `SCH` | Business Administration School Center (39 slide, disertakan) | Slidesgo |
| `MED` | Disease Theme with Medical Characters (40 slide, disertakan) | Slidesgo |
| `AKD-001` | Business Administration School Center | Slidesgo |
| `PRY-001` | Industrial Preliminary Project | Slidesgo |

Isi entri katalog: kode, nama, kategori, sumber, tautan resmi, swatch warna, font, arketipe yang cocok, dan manifest.

Halaman web GitHub Pages:

- logo, tombol unduh skill, cara pasang per agen, cara pakai, dan cara mendapatkan template;
- menampilkan tujuh pratinjau asli MED dari folder `docs/assets/med/`;
- menampilkan tujuh pratinjau asli SCH dari folder `docs/assets/sch/`;
- catatan: bantuan download template Slidesgo gratis lewat DM Instagram @syafrieyunizar, dengan mengirim link template yang sudah dipilih agen.

## 9. Tema orisinal buatan kode

Dipakai saat user tidak mengunggah template. Tema ini mengikuti palet, font, dan karakter dua template yang diunggah pemilik repo. Ilustrasi, ornamen, dan grafik Slidesgo tidak disalin, karena lisensi Slidesgo melarang memakai elemennya terpisah dari template. Semua bentuk digambar ulang di kode.

### `ORI-AKD-01` — karakter dari `AKD-001`

- Warna: `#092241` (navy, latar/teks utama), `#F8F8F8` (terang), `#B7B7B7` (abu), `#6194E6` (aksen biru).
- Font: Archivo (judul), Manrope (isi).
- Karakter: akademik, bersih, kontras tinggi navy–putih, aksen biru untuk angka dan penanda.

### `ORI-PRY-01` — karakter dari `PRY-001`

- Warna: `#202A41` (navy gelap), `#FFFFFF`, `#516988`, `#D3E1F1`, `#90ABCE`, `#6E86A5`, `#F5F4F3`.
- Font: Poppins Bold (judul), Poppins (isi).
- Karakter: industrial, judul huruf kapital, gradasi biru-abu bertingkat untuk data.

Kedua tema menyediakan jenis layout yang sama dengan katalog Slidesgo (Bagian 7), agar mesin pemetaan tetap sama. Ukuran 16:9 (10 × 5.625 inci).

## 10. Aturan isi anti-slop

- Judul slide berupa klaim, bukan label. Contoh: "Biaya turun 18% setelah otomasi", bukan "Hasil".
- Angka, nama, dan kutipan hanya dari bahan user atau sumber yang dicantumkan. Kalau data tidak ada, slide ditandai `[perlu data]`, tidak diisi angka karangan.
- Satu gagasan per slide. Kalau isi melebihi kapasitas slot, slide dipecah; ukuran huruf tidak diperkecil.
- Setiap slide punya speaker notes (kecuali daftar pustaka dan penutup): kalimat pembuka, poin yang tidak muat di slide, dan jembatan ke slide berikutnya.
- Dilarang: emoji, pembuka klise ("Di era digital…", "Mari kita jelajahi…"), konektor basa-basi ("Selain itu,", "Penting untuk dicatat bahwa"), semua slide berisi tepat 3 bullet.
- Bahasa Indonesia mengikuti panduan humanizer (versi umum, diturunkan dari referensi humanizer repo medis): pangkas nominalisasi bertumpuk, hindari kalkir sintaksis Inggris, hindari personifikasi abstrak.
- Notasi Unicode bersih (`≥`, `±`, `I²`), tidak ada LaTeX mentah.

**Sitasi.** Default Vancouver: nomor dalam kurung siku di slide, daftar pustaka di akhir deck.

**Gambar.** Boleh dari sumber mana saja, dengan dua syarat:

- setiap gambar diberi keterangan sumber di bawahnya;
- gambar buatan AI diberi label "Ilustrasi dibuat dengan AI" beserta nama alatnya. Aturan ini juga berlaku untuk konten medis.

## 11. Aturan visual dan validator

Aturan visual:

- Gaya mengikuti template. Agen tidak menambah kartu, gradien, bayangan, atau shape yang bukan bagian template.
- Layout yang sama tidak boleh muncul lebih dari 2 kali berturut-turut. Porsi tiap jenis layout dibatasi.
- Ritme isi: jenis slide yang sama tidak lebih dari 2 kali berturut-turut, dan setelah 3 slide teks ada selingan angka, tabel, proses, atau gambar.
- Ukuran judul, subjudul, dan isi mengikuti template. Validator tidak memaksakan skala tipografi tertentu (mis. rasio emas), karena perbandingan ukuran sudah dirancang desainer template.
- Batas aman dan ukuran dihitung dari ukuran slide tiap template, bukan angka tetap.
- Ukuran huruf minimal diambil dari manifest. Default 10.5 pt.

Validator (wajib lulus sebelum file dikirim):

1. Sisa teks contoh template (daftar dari manifest, pola `2XXX`, `youremail@`, "Mercury", "Venus", dan sejenisnya).
2. Slot kosong atau placeholder tidak terpakai.
3. Overflow teks: estimasi metrik font terhadap ukuran kotak.
4. Tabrakan antar-shape di luar dekorasi asli template.
5. Keragaman layout dan ritme jenis slide.
6. Speaker notes tidak kosong.
7. Gambar tanpa keterangan sumber.
8. Slide Thanks ada di akhir (untuk template yang mensyaratkannya).
9. Render PNG lewat LibreOffice untuk pengecekan visual oleh agen.

## 12. Panjang deck

- Tidak ada batas halaman.
- Saran jumlah slide dihitung dari durasi bicara (sekitar 1–2 menit per slide). User boleh menimpanya.
- Deck lebih dari sekitar 15 slide otomatis diberi daftar isi dan slide pembuka bagian.
- Deck panjang dibangun dan divalidasi per bagian.

## 13. Output

- Default `.pptx`.
- Setelah selesai, agen menawarkan PDF (render LibreOffice) atau Google Slides (unggah `.pptx` ke Drive user, kalau agen punya akses).
- Speaker notes dibuat dalam bahasa deck.

## 14. Rencana struktur repo

```text
slide-stop-slop/
├── AGENTS.md                 # pintu masuk semua agen
├── SKILL.md                  # sama, plus frontmatter skill Claude
├── DESIGN.md                 # dokumen ini
├── README.md
├── references/
│   ├── archetypes-medis.md
│   ├── archetypes-umum.md
│   ├── humanizer-id.md
│   ├── anti-slop-rules.md
│   └── citation-vancouver.md
├── catalog/
│   ├── catalog.json          # daftar kode template
│   ├── manifests/<KODE>.json # hasil inventaris + override
│   └── overrides/<KODE>.json # koreksi manual inventaris
├── themes/                   # tema orisinal (ORI-*), dibangun kode
├── scripts/
│   ├── inventory_template.py # .pptx -> draf manifest
│   ├── match_template.py     # kenali template dari sidik struktur
│   ├── build_deck.py         # clone and fill
│   ├── validate_deck.py
│   ├── render_preview.py     # .pptx -> PNG/PDF lewat LibreOffice
│   ├── build_gallery.py      # catalog.json -> docs/index.html
│   └── package_skill.py      # SKILL.md dan dist/slidestopslop.zip
├── docs/                     # halaman web GitHub Pages (build_gallery.py)
├── examples/                 # contoh storyline
└── tests/
```

## 15. Lisensi dan risiko

- Kode repo: MIT.
- Template katalog publik disertakan atas konfirmasi izin distribusi dan publikasi pratinjau dari pengelola repo. Template lain tanpa izin khusus hanya memiliki manifest dan tautan resmi.
- Tanpa izin khusus, lisensi Slidesgo (akun free maupun premium) melarang mendistribusikan template atau memasukkannya ke kumpulan file yang bisa diunduh, walaupun tidak dijual. Ini juga berlaku untuk tautan Google Drive yang dibagikan publik. User sebaiknya mengunduh template langsung dari Slidesgo.
- Font Google dalam template mungkin tidak terpasang di komputer user. Validator memberi peringatan dan manifest menyimpan font pengganti.

## 16. Langkah berikut

Selesai:

1. Script inventaris dan manifest `AKD-001`, `PRY-001`.
2. Mesin clone and fill dan validator.
3. Tema `ORI-AKD-01` dan `ORI-PRY-01`.
4. `AGENTS.md`, `SKILL.md`, referensi arketipe dan anti-slop.
5. Halaman web GitHub Pages, paket skill ZIP, workflow tes dan rilis.
6. Speaker notes wajib dan pemeriksaan ritme jenis slide di validator.

Belum:

7. Uji alur penuh di Claude, ChatGPT, dan Gemini.
8. Template SlidesCarnival di repo, tampil dengan pratinjau di halaman web.
