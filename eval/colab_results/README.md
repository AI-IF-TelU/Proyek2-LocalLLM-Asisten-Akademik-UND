<<<<<<< HEAD
Ekstrak results.zip dari Colab ke folder ini (berisi results/loss_curve.png, training_log.csv, eval_before/after.jsonl, before_after.csv).
=======
# Hasil Fine-Tuning di Colab (Anggota 2 – ML/Fine-Tuning Engineer)

Isi folder ini adalah hasil menjalankan `notebooks/finetune_qwen_qlora_unsloth.ipynb` di Google Colab (GPU T4).
`results.zip` dari Colab diekstrak ke sini, sehingga strukturnya:

```
eval/colab_results/
├── results/
│   ├── config.json               # hyperparameter yang dipakai
│   ├── training_log.csv          # log loss per step (train + validasi)
│   ├── loss_curve.png            # kurva loss
│   ├── eval_before.jsonl         # jawaban model dasar pada data test
│   ├── eval_after.jsonl          # jawaban model hasil fine-tuning pada data test
│   ├── before_after.csv          # perbandingan sebelum vs sesudah per pertanyaan
│   └── before_after_kategori.png # skor per kategori
└── lora_adapter/                 # TIDAK di-commit (lihat .gitignore), simpan di Drive
```

## Hyperparameter

| Parameter | Nilai | Alasan |
|---|---|---|
| Model dasar | `unsloth/Qwen2.5-1.5B-Instruct-bnb-4bit` | Kecil, muat di T4 gratis, bahasa Indonesianya cukup baik |
| Kuantisasi | 4-bit NF4 (QLoRA) | Menghemat VRAM, bobot dasar dibekukan |
| LoRA rank `r` / `alpha` | 16 / 32 | Skala alpha/r = 2; cukup untuk menghafal fakta peraturan tanpa terlalu banyak parameter |
| LoRA dropout | 0.0 | Default Unsloth (lebih cepat) |
| Target modules | q, k, v, o, gate, up, down proj | Semua lapisan linear attention + MLP |
| Epoch | 3 | Loss validasi sudah mendatar di akhir epoch 3 |
| Batch size × grad accum | 4 × 2 = 8 efektif | Batas aman VRAM T4 |
| Learning rate | 2e-4, cosine, warmup 5% | Nilai standar QLoRA |
| Optimizer | `adamw_8bit`, weight decay 0.01 | Hemat memori |
| Max seq length | 1024 | Contoh data pendek (< 300 token) |
| Seed | 3407 | Supaya bisa direplikasi |

Loss hanya dihitung dari jawaban asisten (`train_on_responses_only`), bukan dari system prompt dan pertanyaan.

## Hasil training

- Data: 453 train, 66 validasi, 71 test → 57 step per epoch, total **171 step**.
- Waktu training: **±3,6 menit** (217,8 detik) di T4.
- Train loss: **2,11 → 0,008** (rata-rata seluruh training 0,362).
- Validation loss (tiap 10 step): **1,41 (step 10) → 0,47 (step 40) → 0,12 (step 80) → 0,035 (step 170)**.
  Loss validasi turun terus dan mendatar di akhir, tidak naik lagi, jadi tidak terlihat overfitting yang jelas.
  Catatan: data validasi berisi parafrase dari fakta yang sama dengan data train, jadi loss yang sangat kecil
  juga berarti model menghafal faktanya. Itu memang tujuan kasus ini, tetapi kemampuan pada pertanyaan yang
  benar-benar baru tetap perlu dicek di evaluasi Ollama (`eval/results/`).

![Kurva loss](results/loss_curve.png)

## Evaluasi sebelum vs sesudah (71 pertanyaan test, skor kata kunci)

| Metrik | Sebelum | Sesudah |
|---|---|---|
| Skor kata kunci rata-rata | 1,4% | **84,5%** |
| Jawaban benar penuh | 0 / 71 | **59 / 71** |

Model dasar tidak tahu peraturan UND, jadi mengarang angka (misal "maksimal 18 SKS", "1 SKS = 20 menit").
Setelah fine-tuning, jawaban menyebut angka dan pasal yang benar. Kategori terlemah adalah **"Tidak diatur"**
(33%): model masih kadang menjawab padahal seharusnya bilang aturannya tidak ada. Ini bisa diperbaiki dengan
menambah contoh jenis itu di dataset.

![Skor per kategori](results/before_after_kategori.png)

## Ide eksperimen lanjutan

- Bandingkan `r=8` vs `r=16`, dan 2 vs 3 epoch, lalu catat loss validasi dan skor test di tabel ini.
- Coba `Qwen2.5-3B-Instruct-bnb-4bit` jika VRAM cukup.
>>>>>>> 258e80a14491ab94b310ef558b7fd51ed8da55c1
