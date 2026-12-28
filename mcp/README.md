# Slide Stop Slop MCP

**Layanan publik sudah aktif.** Di aplikasi AI yang mendukung MCP jarak jauh, tambahkan server bernama **Slide Stop Slop** dengan alamat berikut.

```text
https://magicsoap.ai.id/slidestopslop/mcp
```

Pilih **Streamable HTTP** dan **None** untuk autentikasi. Simpan, aktifkan koneksi di percakapan, lalu ketik **“Tampilkan katalog Slide Stop Slop.”** Lanjutkan dengan **“Tampilkan preview MED.”**

[Panduan langkah demi langkah dan contoh membuat PowerPoint](../README.md#menghubungkan-mcp-publik)

## Opsi lokal untuk pengembang

Bagian berikut hanya untuk menjalankan server sendiri dengan Python 3.12 dan aplikasi yang mendukung MCP lokal. Pengguna layanan publik bisa melewati langkah ini.

## Menjalankan di Windows

Buka PowerShell di folder mcp. Jalankan empat baris ini saat pertama kali memasang.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe snapshot.py
.\.venv\Scripts\python.exe server.py
```

Biarkan jendela terbuka. Pada aplikasi AI di komputer yang sama, tambahkan koneksi MCP dengan alamat `http://127.0.0.1:8787/slidestopslop/mcp` tanpa login. Aplikasi cloud yang hanya mendukung alamat publik tidak bisa memakai alamat ini. Ketik “Tampilkan katalog Slide Stop Slop”, lalu “Preview MED”. Tekan Ctrl+C di PowerShell untuk berhenti. Lain kali cukup jalankan baris terakhir.

## Cara kerja untuk pengembang

- Ambil list_catalog dan teruskan version ke get_preview, get_template, get_manifest dan get_skill. Gunakan inline=true untuk gambar langsung. Mode full memberi URL JSON. Untuk builder gunakan jalur eksplisit, misalnya `python scripts/build_deck.py themes/MED.pptx catalog/manifests/MED.json storyline.json -o deck.pptx`.
- get_template menyediakan fonts dan font_workflow. get_skill bagian main memberi font_helper. Agent meninjau lalu menyimpan helper sebagai font_agent.py dan hasil get_template sebagai template.json. Helper hanya berjalan di sisi agent.
- Jika memerlukan font, jalankan `python font_agent.py template.json`. Helper mengunduh berkas TTF dari keluarga Google Fonts yang dikenal ke folder sementara. Pada Linux dengan Fontconfig gunakan `python font_agent.py template.json python scripts/validate_deck.py deck.pptx --render preview/` agar proses render memakai folder tersebut. Pada Windows dan macOS aplikasi render perlu mendukung pemuatan font sementara. Helper tidak memasang font permanen atau menyematkan font sendiri. Agent menangani penyematan sesuai dukungan dan lisensi.
- Setiap proses server menjalankan satu tugas sinkronisasi yang memeriksa main setiap 15 menit. Permintaan pengguna berbagi cache yang sama. Cache lama tetap tersedia saat sinkronisasi gagal. Unduhan PPTX dan script perlu koneksi internet. Tautan script dibatasi pada versi awal atau isi direktori scripts yang identik. Tinjau perubahan script sebelum memperbarui daftar izin.
- Saat dijalankan langsung dengan Python, server hanya mendengarkan loopback. Batas 120 permintaan per menit berlaku bersama untuk semua pengguna. Pembersihan cache lama masih dilakukan secara manual.