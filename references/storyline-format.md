# Format storyline (`storyline.json`)

Storyline adalah isi deck tanpa urusan desain. `scripts/build_deck.py` memilih slide contoh template yang cocok untuk setiap slide, lalu mengisinya.

```json
{
  "slides": [
    {"type": "cover", "title": "...", "subtitle": "..."},
    {"type": "text", "title": "...", "body": "...", "notes": "..."}
  ]
}
```

Contoh lengkap: `examples/referat-astrositoma/storyline.json`.

## Aturan umum

- `title` adalah klaim, bukan label. Tulis "Biaya turun 18% setelah otomasi", bukan "Hasil".
- `body` berupa string atau daftar string. Baris baru memisahkan paragraf. Baris yang diawali `- ` menjadi bullet.
- `**teks**` di dalam isi dicetak tebal.
- `notes` wajib di setiap slide kecuali daftar pustaka dan penutup. Lihat bagian Catatan pembicara.
- Sitasi Vancouver ditulis dalam kurung siku, contoh `[3]`. Daftar pustaka memakai slide `references`.
- Data yang belum ada ditulis `[perlu data]`, lalu disampaikan ke user. Jangan mengarang angka.
- `source` (opsional) memaksa nomor slide contoh tertentu dari manifest. Pakai hanya saat merevisi satu slide.

## Catatan pembicara

`notes` berisi apa yang diucapkan presenter, bukan salinan teks slide. Validator memberi ERROR untuk slide tanpa catatan (kecuali `references` dan `closing`), dan PERINGATAN untuk catatan di bawah 8 kata.

Isi catatan, sesuai kebutuhan slide:

- **kalimat pembuka**: kalimat pertama yang diucapkan saat slide muncul;
- **poin utama**: penjelasan, angka pendukung, atau contoh yang tidak muat di slide;
- **jembatan**: satu kalimat yang mengantar ke slide berikutnya;
- **perkiraan waktu** pada slide daftar isi atau pembuka bagian, bila durasi bicara diketahui.

Sampul, daftar isi, dan pembuka bagian tetap diberi catatan singkat: sapaan atau arah pembicaraan. Tulis dalam kalimat lisan yang wajar, tanpa bullet panjang.

Ukuran huruf mengikuti template. Builder tidak mengecilkan huruf untuk memuatkan teks, kecuali pada daftar pustaka (minimal 10.5 pt). Kalau builder melaporkan teks tidak muat, pendekkan teks atau pecah slidenya.

## Jenis slide

| `type` | Kunci | Catatan |
|---|---|---|
| `cover` | `title`, `subtitle` | Tanpa kolom identitas. User mengisinya sendiri. |
| `toc` | `title`, `items[]` (`heading`, `body`) | Nomor diisi otomatis 01, 02, … bila `number` kosong. |
| `section` | `number`, `title`, `subtitle` | Pembuka bagian. |
| `text` | `title`, `body`, opsional `image` | Satu gagasan. Isi panjang dibagi otomatis ke dua kolom bila slidenya `text_2col`. |
| `columns` | `title`, `items[]` (`heading`, `body`, opsional `number`, `image`) | 2–6 item sejajar atau grid. |
| `stats` | `title`, `items[]` (`number`, `body`) | Angka + keterangan. Beberapa template hanya menerima angka persen. |
| `process` | `title`, `items[]` (`number`, `heading`, `body`) | Langkah berurutan. Beberapa template mengunci jumlah langkah. |
| `hierarchy` | `title`, `items[]` | Bagan bertingkat. Hanya ada di sebagian template. |
| `table` | `title`, `table`, opsional `table_font_pt` | Lihat bagian Tabel. |
| `quote` | `quote`, `author` | `author` diawali `—`. Kutipan harus bersumber. |
| `big_number` | `number`, `body`, opsional `title` | Satu angka kunci. |
| `statement` | `title` | Satu kalimat besar. |
| `image` | `title`, `image`, opsional `body` | Lihat bagian Gambar. |
| `references` | `title`, `items[]` (string) | Dipecah otomatis ke beberapa slide, judul berikutnya diberi "(lanjutan)". |
| `closing` | `title`, `subtitle`, `contact` | Selalu ditaruh paling akhir. Untuk template Slidesgo, slide ini memuat kredit template. |

Kalau template tidak punya slide contoh untuk satu jenis (mis. `hierarchy`), builder berhenti dengan pesan "tidak ada slide contoh yang cocok". Ganti jenisnya, misalnya `hierarchy` menjadi `columns` atau `process`.

Grafik native belum didukung. Sajikan data sebagai `table` atau `stats`, atau sebagai gambar grafik dengan sumbernya.

## Item

```json
{"type": "process", "title": "Lima langkah tatalaksana",
 "items": [
   {"number": "01", "body": "Deksametason (edema), OAE (kejang)"},
   {"number": "02", "body": "Reseksi maksimal yang aman [2]"}
 ]}
```

Builder memilih slide contoh dengan jumlah item yang paling pas. Item template yang tidak terpakai dibuang bersama ikonnya. Supaya slide tetap seimbang, sesuaikan jumlah item dengan isi yang memang ada, bukan dengan template.

## Tabel

```json
{"type": "table", "title": "Tiga uji klinis pengubah standar",
 "table_font_pt": 14,
 "table": {
   "columns": ["Uji klinis", "Populasi", "Hasil utama"],
   "widths": [0.25, 0.30, 0.45],
   "rows": [["Stupp 2005 [4]", "Glioblastoma baru", "Median OS 14,6 vs 12,1 bulan"]]
 }}
```

- `widths` adalah proporsi lebar kolom (opsional).
- Tinggi baris dihitung dari teks. Kalau tabel melewati kotak aman template, builder melaporkannya. Pendekkan isi sel, kurangi baris, atau pecah menjadi dua slide.
- Kata yang lebih panjang dari lebar kolom dilaporkan, karena akan terpotong di tengah. Lebarkan kolomnya atau perkecil `table_font_pt` (minimal 10.5).

## Gambar

```json
{"type": "image", "title": "Lesi hiperintens T2 di lobus frontal kiri",
 "body": "Tanpa penyangatan kontras.",
 "image": {"path": "gambar/mri-t2.jpg", "source": "Radiopaedia, kasus 12345"}}
```

- `path` relatif terhadap folder `storyline.json`.
- `source` wajib. Builder menulis "Sumber: …" di bawah gambar.
- Gambar buatan AI: tambahkan `"ai_generated": true` dan isi `source` dengan nama alatnya. Keterangannya menjadi "Ilustrasi dibuat dengan AI (…)". Aturan ini juga berlaku untuk konten medis.
- Gambar dipotong mengikuti bingkai tanpa distorsi.
- Slot gambar template yang tidak diisi dibuang. Laporan build mencatatnya sebagai `empty_image_slots`.

## Daftar pustaka

```json
{"type": "references", "title": "Daftar Pustaka",
 "items": ["Louis DN, Perry A, Wesseling P, et al. The 2021 WHO Classification ... Neuro Oncol. 2021;23(8):1231-51."]}
```

Nomor ditambahkan otomatis. Lihat `references/citation-vancouver.md`.

## Laporan build

`build_deck.py` menulis `<deck>.build.json` di samping deck: slide contoh yang dipakai, isi tiap slot, slot gambar yang dibuang, dan masalah muat. `validate_deck.py` membaca laporan ini.
