# Arketipe medis (default)

Tiga arketipe ini dipakai bila permintaan bertopik medis. Urutan di bawah adalah default. Kalau user memberi format sendiri atau mengunggah contoh format slide, format user yang dipakai.

Jumlah slide tidak dibatasi. Satu bagian boleh menjadi beberapa slide bila isinya memang banyak. Saran awal: 1–2 menit bicara per slide.

## Laporan kasus

Urutan default:

| Bagian | Isi | Jenis slide yang cocok |
|---|---|---|
| Identitas | Usia, jenis kelamin, pekerjaan, tanggal masuk. Agen tidak menyensor data pasien. | `table` atau `text` |
| Anamnesis | Keluhan utama, RPS (kronologis), RPD, RPK, sosial | `text`, `process` untuk lini waktu |
| Pemeriksaan fisik | Tanda vital, status generalis, status lokalis/neurologis | `table` |
| Pemeriksaan penunjang | Lab (dengan nilai rujukan), radiologi, PA | `table`, `image` dengan sumber |
| Diagnosis | Diagnosis kerja dan banding, dasar penegakan | `columns` |
| Tatalaksana | Farmakologis (dosis, rute), nonfarmakologis, tindakan | `table` atau `process` |
| Follow-up | Perkembangan per hari/kunjungan | `table` atau `process` |
| Prognosis | Ad vitam, ad functionam, ad sanationam | `columns` 3 item |
| Pembahasan | Kesesuaian kasus dengan teori, dengan sitasi | `text`, `columns` |
| Daftar pustaka | Vancouver | `references` |

Catatan:

- Nilai lab ditulis dengan satuan dan nilai rujukan. Nilai abnormal diberi penanda teks (mis. "↑", "↓"), bukan hanya warna.
- Foto klinis atau radiologi dari pasien diberi sumber "Dokumentasi pribadi" atau sesuai asalnya.

## Referat

Urutan default:

1. Pendahuluan: latar belakang, beban penyakit, tujuan.
2. Tinjauan pustaka, per subbab. Contoh: definisi → epidemiologi → etiologi/faktor risiko → patofisiologi → klasifikasi → manifestasi klinis → diagnosis → diagnosis banding → tatalaksana → komplikasi → prognosis.
3. Kesimpulan.
4. Daftar pustaka.

Subbab dipilih sesuai topik. Subbab yang tidak relevan dilewati, jangan diisi kalimat umum. Deck lebih dari sekitar 15 slide diberi `toc` dan `section` per bagian.

Contoh lengkap: `examples/referat-astrositoma/storyline.json`.

## Journal reading

Struktur mengikuti desain studi. Tanyakan ke user format telaah yang dipakai institusinya. Kalau user tidak menjawab, pakai default di tabel.

| Desain studi | Telaah default | Inti isi |
|---|---|---|
| RCT / uji klinis | CEBM (Validity–Importance–Applicability) atau CASP RCT | PICO, randomisasi, penyamaran, ITT, luaran primer dengan efek dan IK 95%, NNT/NNH, keamanan |
| Meta-analisis / tinjauan sistematis | CASP SR atau AMSTAR 2 | Pertanyaan, pencarian, seleksi (PRISMA), risiko bias, efek gabungan, heterogenitas I², GRADE |
| Kohort / kasus-kontrol / potong lintang | CASP kohort/kasus-kontrol atau STROBE | Seleksi, paparan, perancu dan penyesuaiannya, efek (RR/OR/HR) dengan IK 95% |
| Uji diagnostik | CASP diagnostik atau QUADAS-2 | Baku emas, sensitivitas, spesifisitas, nilai duga, rasio kemungkinan |
| Tinjauan naratif | SANRA | Pertanyaan, kerangka, sintesis bukti, celah |
| Pedoman klinis | AGREE II | Rekomendasi kunci dengan kelas dan tingkat bukti |
| Laporan kasus | CARE | Lini waktu, temuan, intervensi, luaran, pelajaran |

Urutan umum journal reading:

1. Sampul: judul artikel, jurnal, tahun, DOI. Penyaji diisi user sendiri.
2. Abstrak/ringkasan dalam bahasa deck.
3. Latar belakang dan pertanyaan klinis (PICO).
4. Metode.
5. Hasil, dengan angka persis dari artikel.
6. Telaah kritis sesuai format terpilih. Satu slide per domain bila isinya banyak.
7. Kesimpulan dan penerapan di tempat kerja user.
8. Daftar pustaka.

Angka, tabel, dan kutipan hanya dari artikel yang diunggah. Kalau artikel tidak tersedia, minta user mengunggahnya. Jangan merekonstruksi hasil dari ingatan.

## Istilah

Pakai istilah baku Bahasa Indonesia dan pertahankan singkatan internasional, contoh: uji klinis acak terkontrol (RCT), kesintasan keseluruhan (OS), rasio bahaya (HR), interval kepercayaan 95% (IK 95%), kejadian tidak diinginkan (KTD). Lihat `references/humanizer-id.md`.
