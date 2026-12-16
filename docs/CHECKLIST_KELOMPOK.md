# Checklist Pengerjaan Kelompok (deadline Rabu, 16 Des 2026)

Semua kode, dataset, notebook, Modelfile, app, dan kerangka README **sudah siap**. Yang harus dilakukan kelompok:

## Anggota 1 — Data
- [ ] Baca `scripts/facts.py`; boleh tambah/ubah pasal atau parafrase (tetap 6 per pasal)
- [ ] `python scripts/build_dataset.py && python scripts/analyze_dataset.py`
- [ ] Buat repo GitHub, push, undang anggota lain sebagai collaborator
- [ ] Tulis 1–2 paragraf proses kurasi data di laporan

## Anggota 2 — Training
- [ ] Jalankan `notebooks/finetune_qwen_qlora_unsloth.ipynb` di Colab (T4) dari awal sampai akhir
- [ ] Screenshot 01–04 (lihat `docs/screenshots/README.md`)
- [ ] Unduh `und-akademik-q4_k_m.gguf` & `results.zip` dari Google Drive
- [ ] Ekstrak `results.zip` ke `eval/colab_results/`, commit log & kurva loss (JANGAN commit file .gguf)
- [ ] Isi angka waktu training, VRAM, loss di README bagian 3.4

## Anggota 3 — Deploy
- [ ] Instal Ollama, `ollama pull qwen2.5:1.5b`
- [ ] Taruh GGUF di `deploy/`, jalankan `ollama create` untuk `und-base` & `und-akademik`
- [ ] `pip install -r requirements.txt && python app/app.py`
- [ ] Screenshot 05–07, rekam demo singkat

## Anggota 4 — QA & Tutorial
- [ ] `python eval/evaluate_ollama.py --models und-base und-akademik`
- [ ] Isi tabel **Hasil** di README dari `eval/results/comparison.md`
- [ ] Uji manual 10 pertanyaan buatan sendiri (termasuk jebakan) dan catat hasilnya
- [ ] Ganti semua `<nama ...>` & `__` di README, cek semua gambar tampil di GitHub
- [ ] (Opsional) Ekspor README ke PDF untuk dikumpulkan
