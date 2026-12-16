# Template yang belum ada di katalog

Untuk template `.pptx` dari user yang tidak dikenali `match_template.py`.

## 1. Buat manifest sementara

```bash
python3 scripts/inventory_template.py template.pptx --code TMP-001 --name "Nama template" \
    --attribution keep_thanks_slide -o manifest-TMP-001.json --summary
```

- Pakai `--attribution keep_thanks_slide` bila template punya slide Thanks/kredit (Slidesgo, SlidesCarnival, dll). `match_template.py` sudah menambahkannya bila kredit terdeteksi.
- `--summary` mencetak tabel: nomor slide, aksi (`use`, `drop`, `keep_last`), peran, jumlah item, dan slot.

## 2. Periksa ringkasannya

Render template sekali agar kamu bisa mencocokkan ringkasan dengan tampilan:

```bash
python3 scripts/render_preview.py template.pptx -o template-preview/
```

Periksa:

- slide instruksi, resource, paket ikon, dan "Fonts & colors" ber-aksi `drop`;
- slide Thanks ber-aksi `keep_last`;
- peran slide masuk akal (`cover`, `toc`, `section`, `text`, `columns_3`, `process`, `table`, …);
- jumlah item pada slide kolom, proses, dan grid sesuai yang terlihat.

## 3. Koreksi dengan override (bila perlu)

Tulis `overrides-TMP-001.json`, lalu jalankan inventaris lagi dengan `--overrides`:

```json
{
  "slides": {
    "7":  {"role": "hierarchy", "items": null, "min_items": 4, "max_items": 4},
    "13": {"number_format": "percent"},
    "20": {"role": "mockup", "slots": {"940": {"role": "body"}}},
    "26": {"remove_decor": [1049, 1054]},
    "31": {"action": "drop", "reason": "slide peta dunia, tidak dipakai"}
  }
}
```

| Kunci | Kegunaan |
|---|---|
| `role` | Ganti peran slide |
| `action` | `use`, `drop`, atau `keep_last` |
| `items` | `null` untuk mematikan item, atau struktur item manual |
| `min_items`, `max_items` | Kunci jumlah item, mis. bagan dengan garis penghubung |
| `slots.<id>.role` | Ganti peran slot teks |
| `number_format` | `"percent"` bila grafik slide menyiratkan persentase |
| `remove_decor` | Id shape dekorasi yang selalu dibuang (mis. ikon media sosial contoh) |

Nomor id shape ada di manifest (`slots[].id`).

## 4. Bangun seperti biasa

```bash
python3 scripts/build_deck.py template.pptx manifest-TMP-001.json storyline.json -o deck.pptx
python3 scripts/validate_deck.py deck.pptx --manifest manifest-TMP-001.json --render preview/
```

Manifest sementara tidak perlu disimpan ke repo. Pemilik repo yang menambahkan template ke katalog (lihat README).
