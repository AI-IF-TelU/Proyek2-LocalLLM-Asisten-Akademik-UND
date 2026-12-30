# 🎓 Asisten Akademik UND — Fine-Tuning Local LLM (Qwen2.5 + QLoRA + Ollama)

> Tutorial langkah-demi-langkah membuat chatbot **tanya-jawab peraturan akademik kampus** dengan cara
> *fine-tuning* model bahasa kecil (**Qwen2.5-1.5B-Instruct**) memakai **QLoRA (Unsloth)** di **Google Colab gratis**,
> lalu menjalankannya **100% lokal** di laptop dengan **Ollama** + antarmuka **Gradio**.

Tugas Besar Mata Kuliah Generative AI — Proyek 2: Local LLM.
Kelompok: Salamanca · Anggota: Muhammad Zayyad Azizan, Muhammad Hanif Peralyaradja, Nesha Rizqika Dwinity, Almer Akbar Alqifari, Calvin Nathaniel Melciades

| | |
|---|---|
| **Model dasar** | `Qwen2.5-1.5B-Instruct` (Alibaba, Apache 2.0) |
| **Metode** | QLoRA 4-bit (Unsloth + TRL `SFTTrainer`) |
| **Dataset** | 590 pasangan tanya-jawab Bahasa Indonesia (JSONL), 62 pasal peraturan |
| **Hardware training** | Google Colab, GPU T4 16 GB (gratis) |
| **Deployment** | GGUF `q4_k_m` (~1 GB) → Ollama → Gradio (berjalan di CPU laptop) |
| **Demo** | Perbandingan jawaban model **sebelum vs sesudah** fine-tuning secara berdampingan |

> ⚠️ **Catatan data:** *Universitas Nusantara Digital (UND)* adalah **kampus fiktif**. Seluruh peraturan di dataset
> ini **sintetis**, ditulis tim agar angka-angkanya spesifik dan tidak mungkin "ditebak" model dasar. Dengan begitu
> efek fine-tuning terlihat jelas. Pipeline yang sama bisa langsung dipakai untuk peraturan kampus asli
> (lihat [Mengganti dengan peraturan kampus sendiri](#-mengganti-dengan-peraturan-kampus-sendiri)).

---

## 📑 Daftar Isi
1. [Gambaran Umum & Arsitektur](#1-gambaran-umum--arsitektur)
2. [Pembagian Peran Kelompok](#2-pembagian-peran-kelompok)
3. [Prasyarat](#3-prasyarat)
4. [Langkah 1 — Siapkan Repo](#langkah-1--siapkan-repo)
5. [Langkah 2 — Dataset](#langkah-2--dataset-anggota-1)
6. [Langkah 3 — Fine-Tuning QLoRA di Colab](#langkah-3--fine-tuning-qlora-di-colab-anggota-2)
7. [Langkah 4 — Konversi GGUF & Deploy ke Ollama](#langkah-4--konversi-gguf--deploy-ke-ollama-anggota-3)
8. [Langkah 5 — Antarmuka Gradio](#langkah-5--antarmuka-gradio-anggota-3)
9. [Langkah 6 — Evaluasi Sebelum vs Sesudah](#langkah-6--evaluasi-sebelum-vs-sesudah-anggota-4)
10. [Hasil](#hasil)
11. [Troubleshooting / Error Handling](#-troubleshooting--error-handling)
12. [Keterbatasan & Pengembangan](#keterbatasan--pengembangan)
13. [Referensi](#referensi)

---

## 1. Gambaran Umum & Arsitektur

**Masalah:** mahasiswa sering bertanya hal yang sama ke BAAK (batas SKS, syarat cuti, syarat sidang, UKT...).
Model LLM umum tidak tahu aturan spesifik kampus, sehingga **mengarang angka** (halusinasi).

**Solusi:** ajari model kecil aturan kampus lewat fine-tuning, lalu jalankan secara lokal (gratis, privat, tanpa internet).

```mermaid
flowchart LR
    subgraph A1["👤 Anggota 1 — Data"]
        F[facts.py<br/>62 pasal sintetis] --> B[build_dataset.py]
        B --> J[(train / val / test<br/>JSONL)]
        B --> AN[analyze_dataset.py<br/>laporan + grafik]
    end
    subgraph A2["👤 Anggota 2 — Training (Colab T4)"]
        M[Qwen2.5-1.5B-Instruct<br/>4-bit NF4] --> Q[QLoRA<br/>r=16, α=32]
        J --> Q
        Q --> L[LoRA adapter<br/>+ kurva loss]
    end
    subgraph A3["👤 Anggota 3 — Deploy (laptop)"]
        L --> G[GGUF q4_k_m<br/>~1 GB]
        G --> O[Ollama<br/>Modelfile]
        O --> UI[Gradio UI<br/>sebelum vs sesudah]
    end
    subgraph A4["👤 Anggota 4 — QA & Tutorial"]
        J -. data uji .-> E[evaluate_ollama.py<br/>skor kata kunci]
        O --> E
        E --> R[README + laporan]
    end
```

**Alur inferensi saat demo:**

```mermaid
sequenceDiagram
    participant U as Mahasiswa
    participant G as Gradio (app.py)
    participant O as Ollama (localhost:11434)
    participant M1 as und-base (Qwen asli)
    participant M2 as und-akademik (fine-tuned)
    U->>G: "IPS saya 3,2, boleh ambil berapa SKS?"
    G->>O: POST /api/chat model=und-base
    O->>M1: prompt ChatML + SYSTEM
    M1-->>G: jawaban (sering mengarang)
    G->>O: POST /api/chat model=und-akademik
    O->>M2: prompt ChatML + SYSTEM yang sama
    M2-->>G: "maksimal 22 SKS ... (Pasal 8)"
    G-->>U: dua jawaban berdampingan
```

### Struktur repo
```
├── scripts/
│   ├── facts.py              # SUMBER DATA: 62 pasal + 6 parafrase pertanyaan per pasal
│   ├── common.py             # system prompt + fungsi skor (dipakai di mana-mana)
│   ├── build_dataset.py      # facts.py -> JSONL train/val/test + CSV + dokumen peraturan
│   ├── analyze_dataset.py    # statistik & grafik dataset
│   ├── make_modelfiles.py    # generate deploy/Modelfile*
│   └── train.py              # versi skrip dari notebook (GPU lokal)
├── notebooks/
│   └── finetune_qwen_qlora_unsloth.ipynb   # ⭐ notebook utama Colab
├── data/
│   ├── knowledge_base/peraturan_akademik_UND.md   # dokumen peraturan (sintetis)
│   ├── raw/qa_pairs.csv                            # semua Q&A, mudah dibaca
│   ├── processed/{train,val,test}.jsonl            # dataset siap latih
│   └── analysis/                                   # laporan & grafik dataset
├── deploy/
│   ├── Modelfile             # model fine-tuned (FROM ./und-akademik-q4_k_m.gguf)
│   └── Modelfile.base        # model dasar + system prompt sama (pembanding)
├── app/app.py                # Gradio: bandingkan sebelum vs sesudah + mode chat
├── eval/evaluate_ollama.py   # evaluasi otomatis via Ollama -> eval/results/
└── docs/screenshots/         # screenshot untuk laporan (lihat daftar di sana)
```

---

## 2. Pembagian Peran Kelompok

| Peran | Anggota | Tanggung jawab | File / bukti kontribusi |
|---|---|---|---|
| **Data Engineer & Prep Specialist** | `Muhammad Zayyad Azizan` | Menyusun 62 pasal peraturan & 6 parafrase pertanyaan per pasal (formal + bahasa gaul), contoh di luar domain, pembersihan & deduplikasi, split train/val/test tanpa kebocoran, analisis dataset | `scripts/facts.py`, `scripts/build_dataset.py`, `scripts/analyze_dataset.py`, `data/` |
| **ML / Fine-Tuning Engineer** | `Muhammad Hanif Peralyaradja` | Menjalankan notebook Colab, memilih & menjustifikasi hyperparameter QLoRA, memantau kurva loss, eksperimen (mis. r=8 vs 16, 2 vs 3 epoch), ekspor adapter & GGUF | `notebooks/`, `scripts/train.py`, `eval/colab_results/` (log + kurva loss) |
| **Deployment & Integration Specialist** | `Nesha Rizqika Dwinity` | Instal Ollama, menyusun Modelfile (template ChatML, system prompt, parameter), membuat model `und-base` & `und-akademik`, membangun UI Gradio | `deploy/`, `app/app.py`, screenshot Ollama & Gradio |
| **Technical Writer & QA Engineer** | `Almer Akbar Alqifari & Calvin Nathaniel Melciades` | Merancang data uji & metrik, menjalankan evaluasi sebelum/sesudah, uji manual (pertanyaan jebakan, di luar domain), menulis README/laporan, mengumpulkan screenshot | `eval/`, `README.md`, `docs/` |

**Jadwal kerja (3 hari):**

| Hari | Anggota 1 | Anggota 2 | Anggota 3 | Anggota 4 |
|---|---|---|---|---|
| H-2 | Review & tambah parafrase, `build_dataset.py`, push repo | Jalankan notebook end-to-end, simpan GGUF ke Drive | Instal Ollama, siapkan `und-base`, coba app | Rancang skenario uji, mulai kerangka laporan |
| H-1 | Analisis dataset → bagian Dataset di laporan | Eksperimen hyperparameter (opsional), tulis bagian Training | `ollama create und-akademik`, demo Gradio, screenshot | Jalankan `evaluate_ollama.py`, isi tabel hasil |
| H | Latihan presentasi | Latihan presentasi | Rekam demo (GIF/video) | Finalisasi README, cek semua link & gambar |

> Tip penilaian kontribusi: setiap anggota melakukan **commit dari akun GitHub masing-masing** untuk file perannya.
> Riwayat commit menjadi bukti pembagian kerja.

---

## 3. Prasyarat

| Kebutuhan | Keterangan |
|---|---|
| Akun Google | untuk Google Colab (GPU T4 gratis) & Google Drive (menyimpan GGUF ~1 GB) |
| Laptop | RAM ≥ 8 GB, ruang disk ≥ 5 GB. GPU **tidak wajib** untuk menjalankan model (Ollama bisa CPU) |
| Python | 3.10+ |
| Ollama | https://ollama.com/download (Windows / macOS / Linux) |
| Git | untuk clone & push repo |

---

## Langkah 1 — Siapkan Repo

```bash
git clone https://github.com/AI-IF-TelU/Proyek2-LocalLLM-Asisten-Akademik-UND.git
cd Proyek2-LocalLLM-Asisten-Akademik-UND
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

---

## Langkah 2 — Dataset (Anggota 1)

### 2.1 Desain data
Setiap pasal peraturan di `scripts/facts.py` ditulis seperti ini:

```python
dict(id="sks_ips_32", kategori="Beban Studi (SKS)",
     questions=[
         "IPS saya 3,2, boleh ambil berapa SKS semester depan?",   # -> TEST
         "Kalau IPS 3,10 maksimal SKS-nya berapa?",                # -> VALIDATION
         "Dengan IPS 3,45 saya bisa ambil 24 SKS tidak?",          # -> TRAIN
         "IPS saya antara 3 dan 3,49, jatah SKS saya berapa?",     # -> TRAIN
         "Berapa batas SKS untuk mahasiswa dengan IPS 3,25?",      # -> TRAIN
         "ips ku 3,3 kak, bisa ambil brp sks?",                    # -> TRAIN (bahasa gaul)
     ],
     answer="Untuk IPS 3,00-3,49, beban maksimum semester berikutnya adalah 22 SKS. ...",
     keywords=["22 sks"]),        # kata kunci wajib -> dipakai evaluasi otomatis
```

Keputusan desain yang penting:
- **Split per parafrase, bukan acak.** Pertanyaan di data uji *tidak pernah* dilihat saat training, tapi faktanya sama.
  Ini mengukur apakah model benar-benar *paham fakta*, bukan menghafal kalimat.
- **Augmentasi gaya** pada data train: sapaan ("Halo min, ..."), huruf kecil semua, tanpa tanda tanya.
- **Contoh negatif:** 28 pertanyaan di luar domain (resep, coding, bola...) dan 12 pertanyaan akademik yang
  *tidak diatur* (gaji dosen, password SIAKAD...) → model belajar **menolak dengan sopan dan mengarahkan ke BAAK**,
  bukan mengarang.
- **Rujukan pasal** ditambahkan otomatis di akhir setiap jawaban, sehingga jawaban bisa ditelusuri.

### 2.2 Bangun & analisis dataset
```bash
python scripts/build_dataset.py      # -> train=453 val=66 test=71 total=590
python scripts/analyze_dataset.py    # -> data/analysis/dataset_report.md + grafik
```

### 2.3 Format JSONL (format *chat/messages*)
Satu baris = satu contoh percakapan:
```json
{"messages": [
  {"role": "system", "content": "Kamu adalah Asisten Akademik UND, ..."},
  {"role": "user", "content": "Berapa persen kehadiran minimal agar bisa ikut UAS?"},
  {"role": "assistant", "content": "Mahasiswa wajib hadir minimal 75% ... (Rujukan: Peraturan Akademik UND Pasal 19)"}],
 "id": "hadir_min", "kategori": "Kehadiran & Ujian", "keywords": ["75%"], "tipe": "fakta"}
```

### 2.4 Hasil analisis
| Item | Nilai |
|---|---|
| Total contoh | 590 (train 453 / val 66 / test 71) |
| Pasal unik | 62, dalam 13 kategori |
| Pertanyaan unik setelah deduplikasi | 590 / 590 |
| Panjang pertanyaan | median 6 kata (1–13) |
| Panjang jawaban | median 30 kata (12–43) |
| Kebocoran test → train | 0 (dicek `assert` di `build_dataset.py`) |

![Distribusi kategori](data/analysis/kategori.png)
![Panjang teks](data/analysis/panjang_teks.png)

Detail lengkap: [`data/analysis/dataset_report.md`](data/analysis/dataset_report.md).

---

## Langkah 3 — Fine-Tuning QLoRA di Colab (Anggota 2)

### 3.1 Konsep singkat
- **LoRA**: bobot asli model dibekukan; kita hanya melatih matriks kecil `A` (d×r) dan `B` (r×d) yang ditambahkan
  ke layer attention & MLP. Dengan r=16 hanya **~1,2% parameter** yang dilatih (≈18 juta dari 1,5 miliar).
- **QLoRA**: bobot dasar disimpan dalam **4-bit (NF4)** sehingga 1,5B muat di GPU T4 (puncak pemakaian VRAM terukur 6,04 GB dari 16 GB).
- **Unsloth**: library yang mempercepat training ~2× dan menghemat VRAM, plus bisa langsung ekspor ke GGUF.

### 3.2 Menjalankan notebook
1. Push repo ini ke GitHub (atau siapkan `tubes-genai-llm.zip`).
2. Buka https://colab.research.google.com → **File › Upload notebook** → pilih
   `notebooks/finetune_qwen_qlora_unsloth.ipynb`.
3. **Runtime › Change runtime type › T4 GPU** → Save.
4. Di sel **3**, isi `REPO_URL` dengan URL repo GitHub Anda (atau kosongkan lalu upload ZIP).
5. Jalankan sel dari atas ke bawah (`Shift+Enter`). Ambil screenshot di sel bertanda 📸.

![nvidia-smi di Colab](docs/screenshots/01_colab_gpu.png)

### 3.3 Hyperparameter & alasannya

| Parameter | Nilai | Alasan |
|---|---|---|
| `load_in_4bit` | `True` | QLoRA: hemat VRAM, muat di T4 gratis |
| `r` (rank) | 16 | cukup untuk menyerap ~60 fakta baru; r=8 lebih hemat, r=32 rawan overfit pada data kecil |
| `lora_alpha` | 32 | skala α/r = 2, umum dipakai agar update LoRA cukup kuat |
| `target_modules` | q,k,v,o,gate,up,down | semua layer linear → injeksi pengetahuan lebih efektif daripada attention saja |
| `learning_rate` | 2e-4 | standar LoRA; cosine decay + warmup 5% |
| `epochs` | 3 | data kecil (453); dipantau dengan val loss setiap 10 step |
| batch efektif | 4 × 2 = 8 | ±57 step/epoch, ±171 step total |
| `max_seq_length` | 1024 | contoh terpanjang < 300 token |
| `train_on_responses_only` | ya | loss hanya dari jawaban asisten, bukan dari system prompt yang berulang |
| `optim` | `adamw_8bit` | hemat memori |

### 3.4 Training & kurva loss
Hasil yang diharapkan: train loss turun tajam di epoch 1 lalu melandai; val loss ikut turun lalu stabil.
Jika val loss **naik** di epoch 3 sementara train loss terus turun → overfitting, turunkan ke 2 epoch.

![Log training](docs/screenshots/03_training_log.png)
![Kurva loss](eval/colab_results/results/loss_curve.png)

> Isi setelah training: waktu training `3.9 menit`, VRAM puncak `6.04 GB`, train loss akhir `0.3623`, val loss terbaik `0.034956` pada step `170`.

### 3.5 Ekspor
Sel 16–17 menyimpan **adapter LoRA** dan **GGUF q4_k_m** lalu menyalinnya ke Google Drive
(`MyDrive/tubes-genai-llm/`). Unduh ke laptop:
- `und-akademik-q4_k_m.gguf` → letakkan di folder `deploy/`
- `results.zip` → ekstrak ke `eval/colab_results/`

> Alternatif tanpa Colab (punya GPU NVIDIA ≥ 6 GB): `pip install unsloth` lalu `python scripts/train.py`.

---

## Langkah 4 — Konversi GGUF & Deploy ke Ollama (Anggota 3)

**Mengapa GGUF?** Format file tunggal untuk `llama.cpp`/Ollama; kuantisasi `q4_k_m` mengecilkan model dari ~3 GB (fp16)
ke ~1 GB dengan penurunan kualitas yang kecil, sehingga lancar di CPU laptop.

```bash
# 1) Instal Ollama dari https://ollama.com/download, lalu pastikan servernya jalan
ollama --version

# 2) Model PEMBANDING: Qwen2.5-1.5B asli + system prompt yang sama persis
ollama pull qwen2.5:1.5b
cd deploy
ollama create und-base -f Modelfile.base

# 3) Model FINE-TUNED (file und-akademik-q4_k_m.gguf sudah ada di deploy/)
ollama create und-akademik -f Modelfile
ollama list

# 4) Coba langsung di terminal
ollama run und-akademik "IPS saya 3,2, boleh ambil berapa SKS?"
ollama run und-base     "IPS saya 3,2, boleh ambil berapa SKS?"
```

![ollama list](docs/screenshots/05a_ollama_list.png)
![Sebelum fine-tuning](docs/screenshots/05b_ollama_run_base.png)
![Sesudah fine-tuning](docs/screenshots/05c_ollama_run_finetuned.png)
![Di luar domain](docs/screenshots/05d_ollama_run_offtopic.png)

Isi penting `deploy/Modelfile`:
- `FROM ./und-akademik-q4_k_m.gguf` — file hasil Colab.
- `TEMPLATE` — format **ChatML** Qwen (`<|im_start|>role ... <|im_end|>`), **harus sama** dengan format saat training.
- `SYSTEM` — system prompt identik dengan dataset (dibuat otomatis oleh `scripts/make_modelfiles.py` dari `common.py`).
- `PARAMETER temperature 0.3` — rendah supaya jawaban faktual & konsisten; `stop "<|im_end|>"` mencegah model "nyerocos".

---

## Langkah 5 — Antarmuka Gradio (Anggota 3)

```bash
python app/app.py
# buka http://127.0.0.1:7860
```

- Tab **Bandingkan Sebelum vs Sesudah**: satu pertanyaan dikirim ke `und-base` dan `und-akademik`, jawaban tampil berdampingan
  beserta waktu respons.
- Tab **Chat**: percakapan biasa dengan model fine-tuned.
- Ganti nama model/host lewat variabel lingkungan `BASE_MODEL`, `FT_MODEL`, `OLLAMA_HOST_URL` bila perlu.

![Gradio sebelum vs sesudah](docs/screenshots/06_gradio_compare.png)
![Gradio di luar domain](docs/screenshots/07_gradio_oos.png)

---

## Langkah 6 — Evaluasi Sebelum vs Sesudah (Anggota 4)

### 6.1 Metrik
- **Data uji:** 71 pertanyaan (62 parafrase yang *tidak pernah dilatih* + 6 di luar domain + 3 tidak diatur).
- **Skor kata kunci:** proporsi kata kunci wajib (mis. `"22 sks"`, `"75%"`) yang muncul di jawaban, setelah
  normalisasi (`3.50` = `3,50`, `dua` = `2`, spasi diabaikan). Skor 1,0 = semua fakta penting benar.
- **Benar penuh:** persentase jawaban dengan skor 1,0.
- **Waktu jawab:** rata-rata detik per jawaban (kriteria "responsif").
- Ditambah **uji manual** (pertanyaan jebakan, bahasa gaul, di luar domain) yang dicatat di laporan.

### 6.2 Menjalankan

Jalankan evaluasi pada model GGUF yang benar-benar di-deploy lewat Ollama:
```bash
python eval/evaluate_ollama.py --models und-base und-akademik
# uji cepat 5 soal: tambahkan --limit 5
```
Output: `eval/results/comparison.md` (tabel + contoh jawaban) dan `eval/results/comparison.png`.

![Hasil evaluasi](docs/screenshots/08_eval_terminal.png)

---

## Hasil

### Perbandingan Sebelum vs Sesudah Fine-Tuning (Ollama)

| Metrik | und-base | und-akademik |
|---|---|---|
| Skor kata kunci rata-rata | 8.2% | 57.7% |
| Jawaban benar penuh | 5.6% | 49.3% |
| Rata-rata waktu jawab (detik) | 4.23 | 3.05 |

#### Skor per kategori
![Skor per kategori](eval/results/comparison.png)

**Contoh nyata** (dari `eval/results/comparison.md`):

| Pertanyaan | Sebelum (und-base) | Sesudah (und-akademik) |
|---|---|---|
| IPS saya 3,2, boleh ambil berapa SKS semester depan? | Tidak tahu, menyuruh menghubungi BAAK (skor 0.00) | "Untuk IPS 3,00-3,49, beban maksimum semester 5 adalah 22 SKS... (Pasal 8)" ✅ (skor 1.00) |
| Apa akibatnya jika saya tidak registrasi ulang? | Daftar dampak umum yang mengarang (skor 0.00) | "...tidak registrasi ulang 2 semester berturut... dinyatakan mengundurkan diri. (Pasal 5)" ✅ (skor 1.00) |
| Berapa SKS maksimal yang boleh saya ambil per semester? | "12 SKS per semester" (mengarang) ❌ | "maksimal 15 SKS dari daftar electives" ❌ (jawaban benar: 24 SKS, dan ada kata Mandarin nyasar) |

**Analisis singkat:** Fine-tuning menaikkan skor kata kunci dari 8,2% menjadi 57,7% dan jawaban benar penuh dari 5,6% menjadi 49,3%. Peningkatan terbesar ada di kategori MBKM & Magang (0% → 100%), Kehadiran & Ujian (29% → 93%), Keuangan UKT (0% → 75%) dan Masa Studi & DO (0% → 70%). Model dasar selalu mengarang atau hanya menyuruh menghubungi BAAK, sedangkan model fine-tuned menjawab dengan format dan rujukan pasal yang konsisten, serta menolak pertanyaan di luar domain (67%). Kategori yang masih lemah adalah Skripsi & Sidang (30%) dan Beban Studi/SKS (33%) karena banyak pasal dengan angka mirip yang tertukar (contoh: batas SKS per IPS). Kesalahan lain: halusinasi detail (mis. "drop out" pada keterlambatan KRS), dan satu kali muncul token Mandarin di jawaban. Ini wajar untuk model 1,5B yang dilatih pada ~450 contoh dengan kuantisasi q4_k_m. Model fine-tuned juga lebih cepat (3,05 s vs 4,23 s) karena jawabannya lebih singkat. Untuk perbaikan: tambah data/parafrase pada kategori lemah, naikkan epoch atau rank, atau gabungkan dengan RAG.

---

## 🛠 Troubleshooting / Error Handling

| Gejala / pesan error | Penyebab | Solusi |
|---|---|---|
| `RuntimeError: No CUDA GPUs are available` | Runtime Colab masih CPU | Runtime › Change runtime type › **T4 GPU**, lalu jalankan ulang dari sel 1 |
| `CUDA out of memory` saat training | batch terlalu besar / model 3B | Turunkan `batch_size` ke 2 dan naikkan `grad_accum` ke 4; atau pakai model 1.5B |
| Konflik versi saat `pip install` / `ImportError` di sel 6 | Colab memperbarui paket bawaan | **Runtime › Restart session**, jalankan ulang sel 2 lalu lanjut. Jangan instal ulang `torch` |
| Colab terputus di tengah training | idle / batas sesi gratis | Biarkan tab tetap terbuka; training 1.5B hanya ±4 menit. Jika putus, jalankan ulang dari sel 1 |
| Ekspor GGUF gagal (`llama.cpp` / `quantize` error) | kompilasi `llama.cpp` gagal / disk penuh | Jalankan ulang sel 16; hapus folder `outputs/gguf*`; cek ruang disk `!df -h`. Adapter LoRA sudah tersimpan, jadi tidak perlu training ulang |
| File GGUF tidak bisa diunduh lewat browser | ukuran ~1 GB | Pakai `SAVE_TO_DRIVE = True` (default), unduh dari Google Drive |
| `Error: pull model manifest` saat `ollama create` | path `FROM` salah | Jalankan `ollama create` **dari dalam folder `deploy/`** dan pastikan nama file `.gguf` sama dengan baris `FROM` |
| Jawaban model aneh, mengulang, atau muncul `<\|im_start\|>` | template chat tidak cocok | Pastikan memakai `deploy/Modelfile` dari repo (TEMPLATE ChatML + `PARAMETER stop "<\|im_end\|>"`), lalu `ollama create` ulang |
| Jawaban fine-tuned tetap mengarang | system prompt berbeda / training kurang | Jangan ubah SYSTEM di Modelfile; cek kurva loss; coba 4 epoch atau r=32 |
| `Ollama tidak bisa dihubungi` / `Connection refused` di app/eval | server Ollama belum jalan | Jalankan aplikasi Ollama atau `ollama serve`, cek `curl http://localhost:11434/api/tags` |
| `model "und-akademik" not found` | model belum dibuat | `ollama list`; ulangi Langkah 4 |
| Respons sangat lambat di laptop | CPU saja, RAM terbatas | Tutup aplikasi berat; tetap pakai `q4_k_m`; jangan memakai model 3B di laptop RAM 8 GB |
| Windows: `python` tidak dikenali | Python tidak di PATH | Instal ulang Python dengan opsi **Add to PATH**, atau gunakan `py` |
| Colab: `ValueError: mount failed` saat menyalin ke Google Drive | popup izin Drive diblokir/ditutup atau salah akun Google | Set `SAVE_TO_DRIVE = False` di sel unduh agar file terunduh langsung ke browser (izinkan unduhan ganda), atau `drive.mount("/content/drive", force_remount=True)` setelah mengizinkan popup |
| Colab: `NameError: name 'OUT' is not defined` / folder `/content/tubes-genai-llm` hilang | sesi Colab terputus sehingga variabel dan file sementara terhapus | Sambungkan ulang, pilih T4 GPU, jalankan ulang notebook dari atas, lalu langsung unduh hasil begitu training selesai |
| Windows CMD: `'irm' is not recognized` | `irm ... \| iex` adalah perintah PowerShell, bukan CMD | Pakai installer `OllamaSetup.exe` dari ollama.com/download, lalu buka Command Prompt **baru** |
| Windows: `Python was not found; run without arguments to install from the Microsoft Store` | alias Microsoft Store menimpa perintah `python` | Pakai launcher `py` (`py app/app.py`) atau nonaktifkan alias di Settings › Apps › Advanced app settings › App execution aliases |
| `ModuleNotFoundError: No module named 'gradio'` padahal sudah `pip install` | `pip` dan `py` memakai instalasi Python yang berbeda | Instal lewat interpreter yang sama: `py -m pip install -r requirements.txt`, lalu `py app/app.py` |
| Jawaban fine-tuned salah angka atau memuat karakter aneh (mis. kata Mandarin) | model 1,5B + kuantisasi q4_k_m, angka antar pasal mirip tertukar | Aplikasi Gradio otomatis menolak token non-Latin dan menggantinya dengan kandidat berikutnya; di `ollama run` langsung masih bisa muncul. Angka yang tertukar wajar pada model kecil. Mitigasi: tambah data/parafrase pada kategori lemah, naikkan epoch atau rank, turunkan `temperature` |

---

## 🔁 Mengganti dengan peraturan kampus sendiri
1. Ubah `FACTS` di `scripts/facts.py` dengan pasal asli (6 parafrase + jawaban + kata kunci per pasal).
2. Ubah nama kampus di `SYSTEM_PROMPT` (`scripts/common.py`) dan teks di `facts.py`.
3. `python scripts/build_dataset.py && python scripts/analyze_dataset.py && python scripts/make_modelfiles.py`
4. Jalankan ulang notebook dan Langkah 4–6.

---

## Keterbatasan & Pengembangan
- **Data sintetis** dengan satu jawaban kanonik per pasal → gaya jawaban seragam; belum ada percakapan multi-turn.
- Fine-tuning menanamkan fakta ke bobot → jika peraturan berubah, **harus training ulang**. Untuk peraturan yang sering
  berubah, kombinasi **RAG** (retrieval dokumen) + fine-tuning gaya bahasa lebih cocok.
- Metrik kata kunci sederhana; bisa ditambah ROUGE-L, LLM-as-a-judge, atau penilaian manual oleh 3 penilai.
- Model 1.5B kadang tertukar angka antar pasal yang mirip (mis. "2 semester" pada cuti vs skripsi).

---

## Referensi
- Unsloth — https://github.com/unslothai/unsloth (notebook resmi *Llama 3.2 Conversational* menjadi dasar sel instalasi & training)
- Hu et al., 2021. *LoRA: Low-Rank Adaptation of Large Language Models.* arXiv:2106.09685
- Dettmers et al., 2023. *QLoRA: Efficient Finetuning of Quantized LLMs.* arXiv:2305.14314
- Qwen2.5 — https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
- TRL SFTTrainer — https://huggingface.co/docs/trl
- Ollama Modelfile — https://github.com/ollama/ollama/blob/main/docs/modelfile.md
- Gradio — https://www.gradio.app/docs
