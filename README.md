# slide-stop-slop

Pembuat presentasi `.pptx` oleh agen AI yang isinya sesuai permintaan user, desainnya mengikuti template pilihan user, dan bebas "AI slop". Rancangan lengkap ada di [`DESIGN.md`](DESIGN.md).

Status: pengembangan. Yang sudah ada: script inventaris template, manifest `AKD-001` dan `PRY-001`, builder deck (`scripts/build_deck.py`), dan contoh referat astrositoma (`examples/referat-astrositoma/`).

Membangun deck dari storyline:

```bash
python3 scripts/build_deck.py template.pptx catalog/manifests/AKD-001.json storyline.json -o deck.pptx
```

Builder mencetak sumber slide yang dipilih untuk tiap slide dan masalah muat teks. Laporan lengkap ditulis ke `deck.pptx.build.json`. Kode keluar 1 berarti masih ada teks atau tabel yang tidak muat, jadi isi storyline perlu dipendekkan.

## Katalog template

File template pihak ketiga (mis. Slidesgo) **tidak** disimpan di repo ini. Repo hanya menyimpan:

- `catalog/catalog.json`: daftar kode template, kategori, warna, font, dan kecocokan;
- `catalog/manifests/<KODE>.json`: peta template hasil inventaris (peran slide, slot, kapasitas teks, item berulang);
- `catalog/overrides/<KODE>.json`: koreksi manual atas hasil inventaris otomatis.

User mengunduh template dari sumber resmi, lalu mengunggah `.pptx`-nya ke chat. Template lain bisa diminta lewat https://instagram.com/syafrieyunizar.

## Menambah template ke katalog (pengelola repo)

1. Simpan `.pptx` di luar git (semua `*.pptx` diabaikan `.gitignore`).
2. Buat manifest:

   ```bash
   python3 scripts/inventory_template.py path/ke/template.pptx \
       --code AKD-001 --name "Nama Template" --source Slidesgo \
       --overrides catalog/overrides/AKD-001.json \
       -o catalog/manifests/AKD-001.json --summary
   ```

3. Periksa ringkasan per slide (dicetak ke stderr). Render template dan cocokkan peran slide serta pengelompokan item.
4. Tulis koreksi di `catalog/overrides/<KODE>.json`, lalu jalankan ulang langkah 2. Slide yang dikoreksi ditandai `*` di ringkasan.
5. Tambahkan entri di `catalog/catalog.json`.

Format override:

```json
{
  "meta": {"source_url": null, "attribution": "keep_thanks_slide"},
  "slides": {
    "7": {"role": "hierarchy", "items": null, "min_items": 4, "max_items": 4,
          "reason": "alasan koreksi", "slots": {"548": {"role": "heading"}}}
  }
}
```

## Tes

```bash
pip install python-pptx
python3 -m unittest discover -s tests
```

## Lisensi

Kode: MIT. Template pihak ketiga tunduk pada lisensi pembuatnya masing-masing.
