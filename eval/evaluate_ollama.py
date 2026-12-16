"""Evaluasi SEBELUM vs SESUDAH di laptop via Ollama (deployment nyata, model GGUF).

Contoh:
  python eval/evaluate_ollama.py --models und-base und-akademik
Output:
  eval/results/ollama_<model>.jsonl   -> jawaban + skor per pertanyaan
  eval/results/comparison.md          -> tabel ringkasan + contoh jawaban (tempel ke laporan)
  eval/results/comparison.png         -> grafik skor per kategori
<<<<<<< HEAD
=======
Dengan --limit N, output masuk ke eval/results/quick/ supaya hasil lengkap tidak tertimpa.
>>>>>>> 258e80a14491ab94b310ef558b7fd51ed8da55c1
"""
import argparse
import json
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import keyword_score  # noqa: E402

RES = ROOT / "eval" / "results"


def ask(host, model, question, timeout=300):
    # System prompt TIDAK dikirim: sudah tertanam di Modelfile (SYSTEM).
    r = requests.post(f"{host}/api/chat", timeout=timeout, json={
        "model": model, "stream": False,
        "messages": [{"role": "user", "content": question}],
        "options": {"temperature": 0, "seed": 42, "num_predict": 256},
    })
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


<<<<<<< HEAD
def evaluate(host, model, test, limit=None):
    rows = []
    for i, ex in enumerate(test[:limit] if limit else test, 1):
=======
def evaluate(host, model, test, out):
    rows = []
    for i, ex in enumerate(test, 1):
>>>>>>> 258e80a14491ab94b310ef558b7fd51ed8da55c1
        q = ex["messages"][1]["content"]
        t0 = time.time()
        a = ask(host, model, q)
        dt = time.time() - t0
        s = keyword_score(a, ex["keywords"])
        rows.append({"id": ex["id"], "kategori": ex["kategori"], "pertanyaan": q, "jawaban": a,
                     "referensi": ex["messages"][2]["content"], "keywords": ex["keywords"],
                     "skor": s, "detik": round(dt, 2)})
        print(f"[{model}] {i:>3}/{len(test)}  skor={s:.2f}  {dt:5.1f}s  {q[:60]}")
<<<<<<< HEAD
    RES.mkdir(parents=True, exist_ok=True)
    with open(RES / f"ollama_{model.replace(':', '_')}.jsonl", "w", encoding="utf-8") as fh:
=======
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"ollama_{model.replace(':', '_')}.jsonl", "w", encoding="utf-8") as fh:
>>>>>>> 258e80a14491ab94b310ef558b7fd51ed8da55c1
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return rows


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


<<<<<<< HEAD
def report(results):
=======
def report(results, out):
>>>>>>> 258e80a14491ab94b310ef558b7fd51ed8da55c1
    names = list(results)
    lines = ["# Perbandingan Sebelum vs Sesudah Fine-Tuning (Ollama)", "",
             "| Metrik | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    lines.append("| Skor kata kunci rata-rata | " + " | ".join(f"{mean([r['skor'] for r in results[n]]):.1%}" for n in names) + " |")
    lines.append("| Jawaban benar penuh | " + " | ".join(f"{mean([r['skor'] == 1 for r in results[n]]):.1%}" for n in names) + " |")
    lines.append("| Rata-rata waktu jawab (detik) | " + " | ".join(f"{mean([r['detik'] for r in results[n]]):.2f}" for n in names) + " |")

    cats = sorted({r["kategori"] for r in results[names[0]]})
    lines += ["", "## Skor per kategori", "", "| Kategori | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    per_cat = {n: {c: mean([r["skor"] for r in results[n] if r["kategori"] == c]) for c in cats} for n in names}
    for c in cats:
        lines.append(f"| {c} | " + " | ".join(f"{per_cat[n][c]:.0%}" for n in names) + " |")

    lines += ["", "## Contoh jawaban", ""]
    for i in range(min(8, len(results[names[0]]))):
        ex = results[names[0]][i]
        lines += [f"**Q:** {ex['pertanyaan']}  ", f"*Kunci:* {', '.join(ex['keywords'])}", ""]
        for n in names:
            r = results[n][i]
            lines += [f"- **{n}** (skor {r['skor']:.2f}): {r['jawaban'].replace(chr(10), ' ')}"]
        lines.append("")
<<<<<<< HEAD
    (RES / "comparison.md").write_text("\n".join(lines), encoding="utf-8")
=======
    (out / "comparison.md").write_text("\n".join(lines), encoding="utf-8")
>>>>>>> 258e80a14491ab94b310ef558b7fd51ed8da55c1
    print("\n".join(lines[:8]))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        colors = ["#f47230", "#257de0", "#00b894", "#f2a600"]
        fig, ax = plt.subplots(figsize=(8, 5.5))
        h = 0.8 / len(names)
        for k, n in enumerate(names):
            ax.barh([i + (len(names) - 1) / 2 * h - k * h for i in range(len(cats))],
                    [per_cat[n][c] * 100 for c in cats], height=h * 0.92, color=colors[k % 4], label=n)
        ax.set_yticks(range(len(cats))); ax.set_yticklabels(cats)
        ax.set_xlabel("Skor kata kunci (%)"); ax.set_xlim(0, 105)
        ax.set_title("Skor per kategori (Ollama, data uji)", loc="left")
        ax.grid(axis="x", color="#e7e7e7"); ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False); ax.legend(frameon=False, loc="lower right")
<<<<<<< HEAD
        fig.tight_layout(); fig.savefig(RES / "comparison.png", dpi=150)
=======
        fig.tight_layout(); fig.savefig(out / "comparison.png", dpi=150)
>>>>>>> 258e80a14491ab94b310ef558b7fd51ed8da55c1
    except ImportError:
        pass


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--models", nargs="+", default=["und-base", "und-akademik"])
    p.add_argument("--host", default="http://localhost:11434")
    p.add_argument("--limit", type=int, default=None, help="uji cepat: hanya N pertanyaan pertama")
    a = p.parse_args()
<<<<<<< HEAD
=======
    if a.limit is not None and a.limit < 1:
        p.error("--limit harus minimal 1")
>>>>>>> 258e80a14491ab94b310ef558b7fd51ed8da55c1
    test = [json.loads(l) for l in open(ROOT / "data/processed/test.jsonl", encoding="utf-8")]
    try:
        requests.get(f"{a.host}/api/tags", timeout=5).raise_for_status()
    except Exception as e:
        sys.exit(f"Ollama tidak bisa dihubungi di {a.host}. Jalankan `ollama serve` dulu. ({e})")
<<<<<<< HEAD
    report({m: evaluate(a.host, m, test, a.limit) for m in a.models})
=======
    out = RES
    if a.limit is not None:
        test, out = test[:a.limit], RES / "quick"
    report({m: evaluate(a.host, m, test, out) for m in a.models}, out)
    print(f"\nHasil disimpan di {out}")
>>>>>>> 258e80a14491ab94b310ef558b7fd51ed8da55c1


if __name__ == "__main__":
    main()
