# Aturan anti-slop

Slide "slop" adalah slide yang terlihat dibuat mesin: judul label, isi generik, angka karangan, bullet seragam, hiasan tambahan yang tidak ada di template. Aturan di bawah wajib diikuti. Yang ditandai **[validator]** diperiksa otomatis oleh `scripts/validate_deck.py`.

## Isi

1. **Judul berupa klaim.** "Biaya turun 18% setelah otomasi", bukan "Hasil". Judul dua kata atau kurang di slide isi diberi peringatan. **[validator]**
2. **Hanya fakta bersumber.** Angka, nama, kutipan, dan hasil studi hanya dari bahan user atau sumber yang dicantumkan. Kalau data tidak ada, tulis `[perlu data]` dan sebutkan ke user. Penanda yang tersisa dilaporkan validator. **[validator]**
3. **Satu gagasan per slide.** Isi yang tidak muat dipecah ke slide berikutnya. Ukuran huruf tidak diperkecil (kecuali daftar pustaka, minimal 10.5 pt). Teks tidak muat dilaporkan sebagai error. **[validator]**
4. **Narasi ke catatan pembicara.** Slide memuat inti. Penjelasan lisan ditulis di `notes`.
5. **Jumlah bullet mengikuti isi.** Tidak semua slide berisi tepat 3 bullet. **[validator]**
6. **Tanpa pembuka dan konektor klise.** Contoh yang dilarang: "Di era digital…", "Mari kita jelajahi…", "Selain itu,", "Penting untuk dicatat bahwa", "Tidak dapat dipungkiri", "In today's fast-paced world", "delve", "game-changer". **[validator]**
7. **Tanpa emoji.** **[validator]**
8. **Notasi bersih.** Pakai Unicode (`≥`, `±`, `×`, `I²`, `α`), bukan LaTeX mentah (`$\alpha$`, `\geq`, `^{2}`). **[validator]**
9. **Bahasa Indonesia yang luwes.** Ikuti `references/humanizer-id.md`.
10. **Tidak ada teks contoh template yang tersisa.** Contoh: "Mercury is the closest planet", "2XXX", "youremail@…", "Lorem ipsum". Validator mencocokkan hash teks contoh dari manifest dan pola umum. **[validator]**

## Visual

1. **Gaya mengikuti template.** Jangan menambah kartu, gradien, bayangan, ikon, atau shape yang bukan bagian template.
2. **Variasi layout.** Slide contoh yang sama tidak boleh muncul lebih dari 2 kali berturut-turut. Satu slide contoh dipakai untuk lebih dari 40% slide isi diberi peringatan. **[validator]**
3. **Ukuran huruf minimal 10.5 pt**, kecuali kredit template di slide terakhir. **[validator]**
4. **Tidak ada tabrakan.** Tabel tidak boleh menabrak teks lain atau keluar dari slide. Kotak teks yang bertumpuk diberi peringatan. **[validator]**
5. **Slot kosong dibuang**, bukan dibiarkan berisi placeholder. **[validator]**
6. **Jumlah item mengikuti isi.** Pilih slide yang jumlah itemnya pas. Jangan mengarang item tambahan untuk mengisi grid.

## Gambar dan atribusi

1. **Setiap gambar diberi sumber** ("Sumber: …"). Gambar buatan AI diberi label "Ilustrasi dibuat dengan AI (nama alat)", termasuk untuk konten medis. **[validator]**
2. **Kredit template hanya di slide terakhir** (slide Thanks bawaan Slidesgo). Tidak ada watermark di slide lain. **[validator]**
3. Template yang mensyaratkan atribusi harus diakhiri slide Thanks/atribusi. **[validator]**

## Proses wajib sebelum mengirim

1. `build_deck.py` tanpa masalah muat.
2. `validate_deck.py --render <folder>` tanpa ERROR.
3. Buka lembar kontak hasil render dan periksa setiap slide: teks terpotong, urutan kolom, tabel, gambar, slide kosong.
4. Baca setiap PERINGATAN. Perbaiki atau sampaikan ke user.
