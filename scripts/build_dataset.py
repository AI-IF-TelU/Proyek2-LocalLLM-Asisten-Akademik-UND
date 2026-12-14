"""Bangun dataset JSONL (format chat/messages) dari scripts/facts.py.

Output:
  data/raw/qa_pairs.csv          -> semua pasangan Q&A (mudah dibaca manusia)
  data/processed/train.jsonl     -> data latih
  data/processed/val.jsonl       -> data validasi (untuk kurva val loss)
  data/processed/test.jsonl      -> data uji before/after (pertanyaan TIDAK pernah dilihat saat training)
  data/knowledge_base/peraturan_akademik_UND.md -> dokumen peraturan sintetis

Jalankan:  python scripts/build_dataset.py
"""
import csv
import json
import random
from pathlib import Path

from common import SYSTEM_PROMPT, normalize
from facts import FACTS, GREETINGS, OOS_ANSWER, OUT_OF_SCOPE, UNKNOWN_ANSWER, UNKNOWN_IN_DOMAIN

SEED = 42
ROOT = Path(__file__).resolve().parent.parent
random.seed(SEED)

# Augmentasi gaya bertanya: sapaan pembuka & variasi penulisan (meniru chat mahasiswa)
PREFIXES = ["Halo min, ", "Permisi, mau tanya. ", "Kak, ", "Selamat siang, ",
            "Maaf mengganggu, ", "Mau nanya dong, ", "Assalamualaikum, ", "Pagi kak, "]


def augment(q: str) -> str:
    style = random.choice(["prefix", "lower", "noqmark"])
    if style == "prefix":
        return random.choice(PREFIXES) + q[0].lower() + q[1:]
    if style == "lower":
        return q.lower()
    return q.rstrip("?").rstrip()


def answer_with_ref(fact_idx: int, answer: str) -> str:
    return f"{answer} (Rujukan: Peraturan Akademik UND Pasal {fact_idx + 1})"


def row(q, a, meta):
    return {"messages": [{"role": "system", "content": SYSTEM_PROMPT},
                         {"role": "user", "content": q},
                         {"role": "assistant", "content": a}], **meta}


def main():
    train, val, test = [], [], []
    for i, f in enumerate(FACTS):
        a = answer_with_ref(i, f["answer"])
        meta = {"id": f["id"], "kategori": f["kategori"], "keywords": f["keywords"]}
        qs = f["questions"]
        assert len(qs) == 6, f["id"]
        test.append(row(qs[0], a, {**meta, "tipe": "fakta"}))      # held-out
        val.append(row(qs[1], a, {**meta, "tipe": "fakta"}))       # held-out
        for q in qs[2:]:
            train.append(row(q, a, {**meta, "tipe": "fakta"}))
            train.append(row(augment(q), a, {**meta, "tipe": "fakta_aug"}))

    oos = OUT_OF_SCOPE[:]
    random.shuffle(oos)
    for j, q in enumerate(oos):
        meta = {"id": f"oos_{j}", "kategori": "Di luar domain", "keywords": ["baak"], "tipe": "oos"}
        (test if j < 6 else val if j < 9 else train).append(row(q, OOS_ANSWER, meta))
    unk = UNKNOWN_IN_DOMAIN[:]
    random.shuffle(unk)
    for j, q in enumerate(unk):
        meta = {"id": f"unk_{j}", "kategori": "Tidak diatur", "keywords": ["baak"], "tipe": "unknown"}
        (test if j < 3 else val if j < 4 else train).append(row(q, UNKNOWN_ANSWER, meta))
    for j, (q, a) in enumerate(GREETINGS):
        train.append(row(q, a, {"id": f"greet_{j}", "kategori": "Sapaan", "keywords": [], "tipe": "sapaan"}))

    # Deduplikasi (berdasarkan pertanyaan ternormalisasi) + cek kebocoran test -> train
    def dedup(rows):
        seen, out = set(), []
        for r in rows:
            k = normalize(r["messages"][1]["content"])
            if k not in seen:
                seen.add(k)
                out.append(r)
        return out
    train, val, test = dedup(train), dedup(val), dedup(test)
    train_q = {normalize(r["messages"][1]["content"]) for r in train}
    leaked = [r for r in test + val if normalize(r["messages"][1]["content"]) in train_q]
    assert not leaked, f"Kebocoran data: {leaked[:3]}"
    random.shuffle(train)

    out = ROOT / "data" / "processed"
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [("train", train), ("val", val), ("test", test)]:
        with open(out / f"{name}.jsonl", "w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    raw = ROOT / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    with open(raw / "qa_pairs.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["split", "id", "kategori", "tipe", "pertanyaan", "jawaban"])
        for name, rows in [("train", train), ("val", val), ("test", test)]:
            for r in rows:
                w.writerow([name, r["id"], r["kategori"], r["tipe"],
                            r["messages"][1]["content"], r["messages"][2]["content"]])

    # Dokumen peraturan (knowledge base) yang "dibaca" tim saat menyusun data
    kb = ROOT / "data" / "knowledge_base"
    kb.mkdir(parents=True, exist_ok=True)
    lines = ["# Peraturan Akademik Universitas Nusantara Digital (UND)", "",
             "> **DOKUMEN SINTETIS.** UND adalah kampus fiktif. Peraturan ini dibuat untuk "
             "keperluan tugas besar Generative AI dan tidak berlaku di institusi mana pun.", ""]
    cat = None
    for i, f in enumerate(FACTS):
        if f["kategori"] != cat:
            cat = f["kategori"]
            lines += [f"## {cat}", ""]
        lines += [f"**Pasal {i + 1}** ({f['id']})  ", f["answer"], ""]
    (kb / "peraturan_akademik_UND.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"train={len(train)}  val={len(val)}  test={len(test)}  total={len(train)+len(val)+len(test)}")


if __name__ == "__main__":
    main()
