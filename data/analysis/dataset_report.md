# Analisis Dataset - Asisten Akademik UND

Dihasilkan otomatis oleh `scripts/analyze_dataset.py`.

## Ringkasan
| Item | Nilai |
|---|---|
| Total contoh | 590 |
| Train / Val / Test | 453 / 66 / 71 |
| Fakta peraturan (pasal) unik | 62 |
| Pertanyaan unik (setelah deduplikasi) | 590 dari 590 |
| Jawaban unik | 70 |
| Panjang pertanyaan | min 1, median 6, rata-rata 6.6, maks 13 kata |
| Panjang jawaban | min 12, median 30, rata-rata 29.6, maks 43 kata |

## Komposisi tipe contoh
| Tipe | Jumlah | Keterangan |
|---|---|---|
| fakta | 372 | pertanyaan asli tentang pasal |
| fakta_aug | 172 | pertanyaan asli + augmentasi gaya (sapaan/huruf kecil/tanpa tanda tanya) |
| oos | 28 | di luar domain -> menolak dengan sopan |
| unknown | 12 | domain akademik tapi tidak diatur -> arahkan ke BAAK |
| sapaan | 6 | sapaan/terima kasih |

## Per kategori
| Kategori | Jumlah |
|---|---|
| Kehadiran & Ujian | 61 |
| Penilaian & IPK | 61 |
| Beban Studi (SKS) | 51 |
| KRS & Registrasi | 48 |
| Cuti & Status | 44 |
| Etika & Sanksi | 44 |
| Masa Studi & DO | 44 |
| Skripsi & Sidang | 44 |
| Keuangan (UKT) | 36 |
| Layanan Akademik | 34 |
| Wisuda & Kelulusan | 32 |
| Di luar domain | 28 |
| Beasiswa | 25 |
| MBKM & Magang | 20 |
| Tidak diatur | 12 |
| Sapaan | 6 |

![Kategori](kategori.png)

![Panjang teks](panjang_teks.png)

![Split](split.png)

## Catatan kualitas data
- **Tidak ada kebocoran data:** `build_dataset.py` memastikan pertanyaan di test/val tidak ada di train (assert).
- **Deduplikasi:** pertanyaan dinormalisasi (huruf kecil, tanpa spasi/tanda baca angka) lalu duplikat dibuang.
- **Variasi bahasa:** setiap pasal punya 6 parafrase (formal + bahasa gaul: "min", "kak", "brp", "gimana").
- **Split per parafrase:** parafrase ke-1 -> test, ke-2 -> val, ke-3..6 -> train. Jadi test mengukur
  apakah model *paham fakta*, bukan sekadar menghafal kalimat pertanyaan.
- **Contoh negatif:** pertanyaan di luar domain & yang tidak diatur mengajarkan model untuk tidak mengarang.
- **Keterbatasan:** data sintetis (kampus fiktif), satu jawaban kanonik per pasal (gaya jawaban seragam),
  dan belum ada percakapan multi-turn.
