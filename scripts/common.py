"""Konstanta & fungsi bersama: system prompt, normalisasi teks, dan skor evaluasi.

Dipakai oleh build_dataset.py, evaluate.py, notebook Colab, dan app Gradio
supaya SYSTEM PROMPT saat training == saat inferensi (penting!).
"""
import re

SYSTEM_PROMPT = (
    "Kamu adalah Asisten Akademik UND, chatbot resmi Biro Administrasi Akademik "
    "dan Kemahasiswaan (BAAK) Universitas Nusantara Digital. Jawab pertanyaan "
    "mahasiswa tentang Peraturan Akademik UND secara singkat, jelas, sopan, dan "
    "dalam Bahasa Indonesia. Jika pertanyaan di luar peraturan akademik UND, "
    "sampaikan dengan sopan bahwa kamu hanya melayani informasi akademik dan "
    "arahkan ke BAAK."
)

_NUM_WORDS = {
    "satu": "1", "dua": "2", "tiga": "3", "empat": "4", "lima": "5", "enam": "6",
    "tujuh": "7", "delapan": "8", "sembilan": "9", "sepuluh": "10",
    "kedua": "kedua",  # dibiarkan
}


def normalize(text: str) -> str:
    """Normalisasi agar '24 SKS' == '24sks', '3.50' == '3,50', '08:00' == '08.00'."""
    t = text.lower()
    t = re.sub(r"\b(" + "|".join(k for k in _NUM_WORDS if k != "kedua") + r")\b",
               lambda m: _NUM_WORDS[m.group(1)], t)
    t = t.replace("persen", "%").replace(",", ".").replace(":", ".")
    t = re.sub(r"\s+", "", t)
    return t


def keyword_score(answer: str, keywords: list[str]) -> float:
    """Proporsi kata kunci yang muncul di jawaban (0.0 - 1.0)."""
    if not keywords:
        return 0.0
    a = normalize(answer)
    hits = sum(1 for k in keywords if normalize(k) in a)
    return hits / len(keywords)
