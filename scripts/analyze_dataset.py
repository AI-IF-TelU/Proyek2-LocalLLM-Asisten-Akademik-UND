"""Analisis singkat dataset -> data/analysis/ (laporan .md + grafik .png).

Jalankan:  python scripts/analyze_dataset.py
"""
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
PROC, OUT = ROOT / "data" / "processed", ROOT / "data" / "analysis"
OUT.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False})


def load(name):
    return [json.loads(l) for l in open(PROC / f"{name}.jsonl", encoding="utf-8")]


splits = {n: load(n) for n in ["train", "val", "test"]}
allrows = [r for rows in splits.values() for r in rows]
q_words = [len(r["messages"][1]["content"].split()) for r in allrows]
a_words = [len(r["messages"][2]["content"].split()) for r in allrows]
cats = Counter(r["kategori"] for r in allrows)
tipe = Counter(r["tipe"] for r in allrows)
uniq_q = len({r["messages"][1]["content"].strip().lower() for r in allrows})
uniq_a = len({r["messages"][2]["content"] for r in allrows})

# --- Grafik 1: jumlah contoh per kategori (bar horizontal, satu seri)
fig, ax = plt.subplots(figsize=(8, 5.5))
items = sorted(cats.items(), key=lambda kv: kv[1])
ax.barh([k for k, _ in items], [v for _, v in items], color=BLUE, height=0.6)
for i, (_, v) in enumerate(items):
    ax.text(v + 0.5, i, str(v), va="center", color=INK, fontsize=9)
ax.set_xlabel("Jumlah contoh (train + val + test)")
ax.set_title("Distribusi contoh per kategori", color=INK, loc="left")
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "kategori.png", dpi=150); plt.close(fig)

# --- Grafik 2: distribusi panjang pertanyaan & jawaban (2 panel, satu sumbu per panel)
fig, axes = plt.subplots(1, 2, figsize=(9, 3.5))
for ax, data, color, title in [(axes[0], q_words, BLUE, "Panjang pertanyaan (kata)"),
                                (axes[1], a_words, ORANGE, "Panjang jawaban (kata)")]:
    ax.hist(data, bins=15, color=color, edgecolor="white", linewidth=1.5)
    ax.set_title(title, color=INK, loc="left"); ax.set_ylabel("Jumlah")
    ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "panjang_teks.png", dpi=150); plt.close(fig)

# --- Grafik 3: komposisi split
fig, ax = plt.subplots(figsize=(6, 2.6))
names = ["train", "val", "test"]
vals = [len(splits[n]) for n in names]
ax.bar(names, vals, color=[BLUE, AQUA, ORANGE], width=0.55)
for i, v in enumerate(vals):
    ax.text(i, v + 5, str(v), ha="center", color=INK)
ax.set_title("Jumlah contoh per split", color=INK, loc="left")
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "split.png", dpi=150); plt.close(fig)


def stat(xs):
    xs = sorted(xs)
    return f"min {xs[0]}, median {xs[len(xs)//2]}, rata-rata {sum(xs)/len(xs):.1f}, maks {xs[-1]}"


report = f"""# Analisis Dataset - Asisten Akademik UND

Dihasilkan otomatis oleh `scripts/analyze_dataset.py`.

## Ringkasan
| Item | Nilai |
|---|---|
| Total contoh | {len(allrows)} |
| Train / Val / Test | {len(splits['train'])} / {len(splits['val'])} / {len(splits['test'])} |
| Fakta peraturan (pasal) unik | {len({r['id'] for r in allrows if r['tipe'].startswith('fakta')})} |
| Pertanyaan unik (setelah deduplikasi) | {uniq_q} dari {len(allrows)} |
| Jawaban unik | {uniq_a} |
| Panjang pertanyaan | {stat(q_words)} kata |
| Panjang jawaban | {stat(a_words)} kata |

## Komposisi tipe contoh
| Tipe | Jumlah | Keterangan |
|---|---|---|
""" + "\n".join(f"| {k} | {v} | {dict(fakta='pertanyaan asli tentang pasal', fakta_aug='pertanyaan asli + augmentasi gaya (sapaan/huruf kecil/tanpa tanda tanya)', oos='di luar domain -> menolak dengan sopan', unknown='domain akademik tapi tidak diatur -> arahkan ke BAAK', sapaan='sapaan/terima kasih').get(k, '')} |" for k, v in tipe.most_common()) + """

## Per kategori
| Kategori | Jumlah |
|---|---|
""" + "\n".join(f"| {k} | {v} |" for k, v in cats.most_common()) + """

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
"""
(OUT / "dataset_report.md").write_text(report, encoding="utf-8")
print(report[:1200])
