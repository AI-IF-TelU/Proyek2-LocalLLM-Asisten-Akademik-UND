"""Demo Gradio: bandingkan model DASAR vs FINE-TUNED berdampingan (via Ollama).

Jalankan:
  ollama serve                 # jika belum berjalan
  python app/app.py            # buka http://127.0.0.1:7860
"""
import json
import os
import time

import gradio as gr
import requests

HOST = os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434")
BASE_MODEL = os.environ.get("BASE_MODEL", "und-base")
FT_MODEL = os.environ.get("FT_MODEL", "und-akademik")

EXAMPLES = [
    "IPS saya 3,2, boleh ambil berapa SKS semester depan?",
    "Berapa persen kehadiran minimal agar bisa ikut UAS?",
    "Apa syarat lulus dengan predikat cumlaude?",
    "kak kalo telat bayar ukt kena apa?",
    "Apa sanksi memakai jasa joki tugas atau ujian?",
    "Bolehkah menggunakan ChatGPT untuk tugas?",
    "Bagaimana cara membuat nasi goreng?",
]


def stream_chat(model, question):
    """Generator: mengembalikan teks jawaban yang terus bertambah (streaming)."""
    with requests.post(f"{HOST}/api/chat", stream=True, timeout=300, json={
        "model": model, "stream": True,
        "messages": [{"role": "user", "content": question}],
    }) as r:
        r.raise_for_status()
        text = ""
        for line in r.iter_lines():
            if not line:
                continue
            chunk = json.loads(line)
            text += chunk.get("message", {}).get("content", "")
            yield text
            if chunk.get("done"):
                break


def compare(question):
    if not question.strip():
        yield "", "", ""
        return
    base_txt, ft_txt, info = "", "", ""
    for name, model in [("base", BASE_MODEL), ("ft", FT_MODEL)]:
        t0 = time.time()
        try:
            for txt in stream_chat(model, question):
                if name == "base":
                    base_txt = txt
                else:
                    ft_txt = txt
                yield base_txt, ft_txt, info
        except requests.RequestException as e:
            msg = f"⚠️ Gagal memanggil model `{model}` di {HOST}: {e}"
            base_txt, ft_txt = (msg, ft_txt) if name == "base" else (base_txt, msg)
        info += f"{model}: {time.time() - t0:.1f} detik   "
        yield base_txt, ft_txt, info


def chat_ft(message, history):
    """Mode chatbot biasa (hanya model fine-tuned)."""
    yield from stream_chat(FT_MODEL, message)


with gr.Blocks(title="Asisten Akademik UND") as demo:
    gr.Markdown(
        "# 🎓 Asisten Akademik UND\n"
        "Fine-tuning **Qwen2.5-1.5B** dengan QLoRA untuk menjawab Peraturan Akademik "
        "Universitas Nusantara Digital (kampus fiktif, data sintetis)."
    )
    with gr.Tab("Bandingkan Sebelum vs Sesudah"):
        q = gr.Textbox(label="Pertanyaan", placeholder="Tulis pertanyaan seputar peraturan akademik...", lines=2)
        btn = gr.Button("Tanyakan ke kedua model", variant="primary")
        with gr.Row():
            out_base = gr.Textbox(label=f"SEBELUM fine-tuning ({BASE_MODEL})", lines=10)
            out_ft = gr.Textbox(label=f"SESUDAH fine-tuning ({FT_MODEL})", lines=10)
        info = gr.Markdown()
        gr.Examples(EXAMPLES, inputs=q)
        btn.click(compare, inputs=q, outputs=[out_base, out_ft, info])
        q.submit(compare, inputs=q, outputs=[out_base, out_ft, info])
    with gr.Tab("Chat (model fine-tuned)"):
        gr.ChatInterface(chat_ft, examples=EXAMPLES[:4])

if __name__ == "__main__":
    demo.queue().launch()
