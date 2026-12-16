# Panduan Bahasa Indonesia yang luwes untuk slide

Versi umum dari panduan humanizer di repo `medical-journal-slides`, yang mengadaptasi katalog pola dari [`adhiprib/humanizer-indonesia`](https://github.com/adhiprib/humanizer-indonesia) karya Pribadi Mumpuni Adhi (lisensi MIT). Berlaku untuk teks slide dan catatan pembicara, medis maupun non-medis.

## Pola khas tulisan mesin

| Pola | Hindari | Pakai |
|---|---|---|
| Nominalisasi bertumpuk (`pe-an`, `ke-an`) | "Pelaksanaan pemberian pelatihan menghasilkan peningkatan kinerja." | "Pelatihan meningkatkan kinerja." |
| Kalkir sintaksis Inggris ("sebuah", "di mana") | "Sebuah survei di mana 200 warga dilibatkan." | "Survei pada 200 warga." |
| Konektor basa-basi | "Lebih lanjut, penting untuk dicatat bahwa biaya turun." | "Biaya turun 18%." |
| Personifikasi abstrak | "Studi ini menyoroti pentingnya tidur." | "Tidur kurang dari 6 jam menurunkan konsentrasi." |
| Kopula ganda | "Tujuan kegiatan ini adalah merupakan…" | "Tujuan: …" |
| Frasa pembungkus kosong | "memainkan peran penting dalam hal…" | Sebut perannya langsung: "mempercepat…", "mencegah…" |
| Pembuka klise | "Di era digital seperti sekarang ini…" | Mulai dari fakta atau masalah. |
| Penutup klise | "Dengan demikian, dapat disimpulkan bahwa…" | Tulis kesimpulannya. |
| Kata penguat kosong | "sangat", "benar-benar", "secara signifikan" (tanpa uji statistik) | Ganti dengan angka atau hapus. "Bermakna" hanya untuk hasil uji statistik. |

## Gaya teks slide

- Kalimat aktif dan pendek. Satu kalimat, satu gagasan.
- Judul berupa klaim dengan subjek dan predikat.
- Bullet tidak perlu kalimat lengkap, tetapi harus paralel bentuknya.
- Angka dengan satuan dan pembanding: "turun dari 94 ke 66 menit", bukan "turun signifikan".
- Desimal memakai koma, ribuan memakai titik: `14,6`, `3.210`.
- Istilah asing yang belum ada padanannya ditulis miring di PowerPoint atau dibiarkan apa adanya, cukup satu kali dijelaskan.

## Istilah medis dan statistik

Pakai padanan baku, pertahankan singkatan internasional:

- uji klinis acak terkontrol (RCT)
- titik akhir/luaran primer dan sekunder
- kesintasan keseluruhan (OS), kesintasan bebas progresi (PFS)
- rasio bahaya (HR), rasio odds (OR), risiko relatif (RR)
- interval kepercayaan 95% (IK 95%)
- kejadian tidak diinginkan (KTD)
- *number needed to treat* (NNT)

## Simbol

- Unicode, bukan LaTeX: `≥ 3`, `I²`, `1 × 10⁹`, `α`, `±`.
- Penanda arah tidak hanya warna: `↑`, `↓`, `✓`. Ini membantu pembaca buta warna dan cetakan hitam-putih.
