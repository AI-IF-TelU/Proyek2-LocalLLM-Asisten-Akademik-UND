"""Demo Gradio (tema terang pastel): bandingkan model DASAR vs FINE-TUNED via Ollama.

Tema terang dipaksa (walau browser/Windows memakai dark mode).

Jalankan:
  ollama serve                 # jika belum berjalan
  python app/app.py            # buka http://127.0.0.1:7860
"""
import json
import os
import time
import unicodedata

import gradio as gr
import requests

HOST = os.environ.get("OLLAMA_HOST_URL", "http://127.0.0.1:11434")  # "localhost" lambat ~2 dtk di Windows (coba IPv6 dulu)
BASE_MODEL = os.environ.get("BASE_MODEL", "und-base")
FT_MODEL = os.environ.get("FT_MODEL", "und-akademik")
MAX_REPAIRS = 10  # batas penggantian token non-Latin per jawaban

# (label chip, pertanyaan)
IN_DOMAIN = [
    ("📚 Batas SKS", "IPS saya 3,2, boleh ambil berapa SKS semester depan?"),
    ("🗓️ Kehadiran UAS", "Berapa persen kehadiran minimal agar bisa ikut UAS?"),
    ("🏅 Cumlaude", "Apa syarat lulus dengan predikat cumlaude?"),
    ("💸 Telat UKT", "kak kalo telat bayar ukt kena apa?"),
    ("🚫 Joki", "Apa sanksi memakai jasa joki tugas atau ujian?"),
    ("🤖 Pakai ChatGPT", "Bolehkah menggunakan ChatGPT untuk tugas?"),
]
OUT_DOMAIN = [
    ("🍳 Nasi goreng", "Bagaimana cara membuat nasi goreng?"),
    ("⚽ Sepak bola", "Siapa juara Piala Dunia 2022?"),
]
EXAMPLES = [q for _, q in IN_DOMAIN + OUT_DOMAIN]

# ---------- Palet (terang, pastel, terinspirasi gaya "buku catatan") ----------
CREAM, INK, MUTED = "#FBF7EE", "#22223B", "#6B6F80"
BLUE, BLUE_SOFT = "#5B63D9", "#E6E8FF"
CORAL, CORAL_SOFT = "#EF6F5E", "#FFE6E1"
GREEN, GREEN_SOFT = "#2FA36B", "#DDF5E7"
PINK_SOFT, YELLOW_SOFT = "#FBE0EC", "#FFF3C9"

THEME = gr.themes.Base(
    primary_hue=gr.themes.colors.indigo,
    neutral_hue=gr.themes.colors.stone,
    font=[gr.themes.GoogleFont("Plus Jakarta Sans"), "ui-sans-serif", "system-ui", "sans-serif"],
    radius_size=gr.themes.sizes.radius_lg,
).set(
    body_background_fill=CREAM,
    body_text_color=INK,
    block_background_fill="#FFFFFF",
    block_border_color="#ECE6D8",
    block_border_width="1.5px",
    block_shadow="0 2px 0 #ECE6D8",
    block_label_background_fill=BLUE_SOFT,
    block_label_text_color=BLUE,
    input_background_fill="#FFFFFF",
    input_border_color="#E2DCCB",
    button_primary_background_fill=BLUE,
    button_primary_background_fill_hover="#4A51C4",
    button_primary_text_color="#FFFFFF",
    button_secondary_background_fill="#FFFFFF",
    button_secondary_border_color="#E2DCCB",
    button_secondary_text_color=INK,
)

CSS = f"""
body, .gradio-container {{
  background-color: {CREAM} !important;
  background-image:
    linear-gradient(rgba(34,34,59,.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(34,34,59,.045) 1px, transparent 1px) !important;
  background-size: 28px 28px !important;
}}
.gradio-container {{max-width: 1180px !important; margin: 0 auto !important; color: {INK};}}
footer {{display: none !important;}}

/* ---------- Hero ---------- */
#hero {{padding: 18px 4px 4px 4px;}}
#hero .kicker {{
  display: inline-block; background: {BLUE}; color: #fff; font-weight: 800;
  font-size: .72rem; letter-spacing: .08em; padding: 5px 10px; border-radius: 6px;
}}
#hero h1 {{
  font-size: 2.6rem; line-height: 1.1; font-weight: 800; color: {INK};
  margin: 12px 0 6px 0; letter-spacing: -.02em;
}}
#hero h1 .hl {{color: {CORAL};}}
#hero p.sub {{color: {MUTED}; font-size: 1.05rem; margin: 0 0 18px 0; max-width: 760px;}}
#hero .stats {{display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px;}}
#hero .stat {{border-radius: 16px; padding: 14px 16px;}}
#hero .stat .num {{font-size: 1.9rem; font-weight: 800; line-height: 1;}}
#hero .stat .lbl {{font-size: .85rem; color: {MUTED}; margin-top: 6px; font-weight: 600;}}
.s-blue  {{background: {BLUE_SOFT};}}  .s-blue .num  {{color: {BLUE};}}
.s-coral {{background: {CORAL_SOFT};}} .s-coral .num {{color: {CORAL};}}
.s-green {{background: {GREEN_SOFT};}} .s-green .num {{color: {GREEN};}}
.s-yellow {{background: {YELLOW_SOFT};}} .s-yellow .num {{color: #B7860B;}}
@media (max-width: 800px) {{ #hero .stats {{grid-template-columns: repeat(2, 1fr);}} }}

/* ---------- Tabs ---------- */
.tab-wrapper button, button[role="tab"] {{font-weight: 700 !important; font-size: 1rem !important;}}
button[role="tab"][aria-selected="true"] {{color: {BLUE} !important;}}

/* ---------- Ask area ---------- */
#ask textarea {{font-size: 1.08rem !important; line-height: 1.5 !important;}}
#ask-btn {{font-size: 1.05rem !important; font-weight: 800 !important; min-height: 52px;}}
.chip-label {{font-size: .78rem; font-weight: 800; letter-spacing: .06em; color: {MUTED}; margin: 6px 0 2px 2px;}}
.chip-label .dot {{display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px;}}
.chips {{gap: 8px !important; flex-wrap: wrap !important;}}
.chips button {{
  flex: 0 0 auto !important; min-width: 0 !important; width: auto !important;
  border-radius: 999px !important; font-weight: 600 !important; font-size: .9rem !important;
  padding: 6px 14px !important; box-shadow: none !important;
}}
.chips-in button  {{background: {BLUE_SOFT} !important; color: {BLUE} !important; border: 1px solid #CFD3FF !important;}}
.chips-in button:hover  {{background: #D5D9FF !important;}}
.chips-out button {{background: {PINK_SOFT} !important; color: #B2406E !important; border: 1px solid #F5C3D8 !important;}}
.chips-out button:hover {{background: #F8CFE1 !important;}}

/* ---------- Status ---------- */
#status {{min-height: 34px;}}
.pill {{
  display: inline-flex; align-items: center; gap: 6px; padding: 6px 14px; border-radius: 999px;
  font-weight: 700; font-size: .9rem; margin-right: 8px;
}}
.pill-wait {{background: {YELLOW_SOFT}; color: #8A6500;}}
.pill-base {{background: #EEEDE8; color: #555;}}
.pill-ft   {{background: {GREEN_SOFT}; color: {GREEN};}}
.spin {{width: 12px; height: 12px; border: 2px solid currentColor; border-right-color: transparent;
       border-radius: 50%; display: inline-block; animation: sp .8s linear infinite;}}
@keyframes sp {{to {{transform: rotate(360deg);}}}}

/* ---------- Answer cards ---------- */
.card {{border-radius: 20px !important; padding: 18px 20px !important; border-width: 2px !important;}}
.card > * {{flex-grow: 0 !important; margin-top: 0 !important; margin-bottom: 0 !important;}}  /* jawaban pendek tetap rata atas */
.card-before {{background: #FAFAF7 !important; border-color: #E5E2DA !important;}}
.card-after  {{background: #FFFFFF !important; border-color: {GREEN} !important; box-shadow: 0 6px 0 {GREEN_SOFT} !important;}}
.card-head {{display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;}}
.card-head .t {{font-weight: 800; font-size: 1.15rem;}}
.card-head .m {{font-size: .78rem; font-weight: 700; padding: 3px 10px; border-radius: 999px;}}
.card-before .t {{color: {MUTED};}}  .card-before .m {{background: #EEEDE8; color: #666;}}
.card-after .t  {{color: {GREEN};}}  .card-after .m  {{background: {GREEN_SOFT}; color: {GREEN};}}
.card-head .d {{font-size: .85rem; color: {MUTED}; font-weight: 500; margin-top: 2px;}}
.answer {{min-height: 230px; font-size: 1.08rem !important; line-height: 1.65 !important;}}
.answer p, .answer li {{font-size: 1.08rem !important; line-height: 1.65 !important;}}
.answer .placeholder {{color: #A6A69E; font-style: italic;}}

#footer {{text-align: center; color: {MUTED}; font-size: .85rem; margin: 18px 0 8px 0;}}
"""

HERO = f"""
<div id="hero">
  <span class="kicker">TUBES GENAI · KELOMPOK SALAMANCA</span>
  <h1>Asisten Akademik <span class="hl">UND</span></h1>
  <p class="sub">Tanya apa saja soal Peraturan Akademik Universitas Nusantara Digital, lalu lihat
  bedanya jawaban model <b>sebelum</b> dan <b>sesudah</b> fine-tuning. Semua berjalan lokal di laptop lewat Ollama.</p>
  <div class="stats">
    <div class="stat s-blue"><div class="num">1.5B</div><div class="lbl">parameter Qwen2.5-Instruct</div></div>
    <div class="stat s-coral"><div class="num">590</div><div class="lbl">pasangan tanya-jawab</div></div>
    <div class="stat s-green"><div class="num">62</div><div class="lbl">pasal peraturan</div></div>
    <div class="stat s-yellow"><div class="num">QLoRA</div><div class="lbl">4-bit · Unsloth → GGUF</div></div>
  </div>
</div>
"""

PH_BASE = '<span class="placeholder">Jawaban model dasar akan muncul di sini...</span>'
PH_FT = '<span class="placeholder">Jawaban model hasil fine-tuning akan muncul di sini...</span>'


def card_head(title, model, desc):
    return (f'<div class="card-head"><div><div class="t">{title}</div>'
            f'<div class="d">{desc}</div></div><span class="m">{model}</span></div>')


def pill_wait(text):
    return f'<span class="pill pill-wait"><span class="spin"></span>{text}</span>'


def first_foreign(text):
    """Indeks karakter non-Latin pertama (Mandarin, Jepang, Arab, dll.), atau -1 bila bersih."""
    for i, c in enumerate(text):
        if ord(c) < 0x250:
            continue
        if ("\u3000" <= c <= "\u303f" or "\uff00" <= c <= "\uffef" or c == "\ufffd"
                or (c.isalpha() and "LATIN" not in unicodedata.name(c, ""))):
            return i
    return -1


def _messages(question, prefix):
    msgs = [{"role": "user", "content": question}]
    if prefix:  # pesan assistant terakhir = jawaban parsial yang dilanjutkan model
        msgs.append({"role": "assistant", "content": prefix})
    return msgs


def next_clean_token(model, question, prefix):
    """Token berikutnya yang paling mungkin menurut model, selain token non-Latin."""
    r = requests.post(f"{HOST}/api/chat", timeout=300, json={
        "model": model, "stream": False, "logprobs": True, "top_logprobs": 20,
        "messages": _messages(question, prefix),
        "options": {"temperature": 0, "num_predict": 1},
    })
    r.raise_for_status()
    for step in r.json().get("logprobs") or []:
        for cand in step.get("top_logprobs") or []:
            token = cand["token"]
            if token.startswith("<|"):  # token akhir jawaban
                return ""
            if token and first_foreign(token) < 0:
                return token
    return ""


def stream_chat(model, question):
    """Generator: mengembalikan teks jawaban yang terus bertambah (streaming).

    Qwen2.5 kadang menyisipkan token Mandarin (mis. "paket\u5fc5\u4fee"). Begitu muncul, streaming
    dihentikan, token itu diganti kandidat Latin terbaik dari model, lalu jawaban dilanjutkan.
    """
    text = ""
    for _ in range(MAX_REPAIRS + 1):
        foreign = False
        with requests.post(f"{HOST}/api/chat", stream=True, timeout=300, json={
            "model": model, "stream": True, "messages": _messages(question, text),
        }) as r:
            r.raise_for_status()
            for line in r.iter_lines():
                if not line:
                    continue
                chunk = json.loads(line)
                piece = chunk.get("message", {}).get("content", "")
                cut = first_foreign(piece)
                if cut >= 0:
                    text += piece[:cut]
                    foreign = True
                    break
                text += piece
                yield text
                if chunk.get("done"):
                    break
        if not foreign:
            return
        token = next_clean_token(model, question, text)
        if not token:
            break
        text += token
        yield text
    yield text


def compare(question):
    if not question or not question.strip():
        yield PH_BASE, PH_FT, '<span class="pill pill-wait">✍️ Tulis pertanyaan dulu ya</span>'
        return
    base_txt, ft_txt, pills = "", "", []
    steps = [("base", BASE_MODEL, "Model dasar sedang menjawab...", "pill-base"),
             ("ft", FT_MODEL, "Model fine-tuned sedang menjawab...", "pill-ft")]
    for name, model, wait_msg, cls in steps:
        t0 = time.time()
        status = "".join(pills) + pill_wait(wait_msg)
        yield base_txt or PH_BASE, ft_txt or PH_FT, status
        try:
            for txt in stream_chat(model, question):
                if name == "base":
                    base_txt = txt
                else:
                    ft_txt = txt
                yield base_txt or PH_BASE, ft_txt or PH_FT, status
        except requests.RequestException as e:
            msg = f"⚠️ Gagal memanggil model `{model}` di {HOST}: {e}"
            base_txt, ft_txt = (msg, ft_txt) if name == "base" else (base_txt, msg)
        pills.append(f'<span class="pill {cls}">⏱️ {model} · {time.time() - t0:.1f} dtk</span>')
        yield base_txt or PH_BASE, ft_txt or PH_FT, "".join(pills)


def chat_ft(message, history):
    """Mode chatbot biasa (hanya model fine-tuned)."""
    yield from stream_chat(FT_MODEL, message)


def clear():
    return "", PH_BASE, PH_FT, ""


# Paksa tema terang walau browser memakai dark mode.
FORCE_LIGHT_JS = """
() => {
  const url = new URL(window.location);
  if (url.searchParams.get('__theme') !== 'light') {
    url.searchParams.set('__theme', 'light');
    window.location.replace(url.href);
  }
  document.body.classList.remove('dark');
}
"""

_GR_MAJOR = int(gr.__version__.split(".")[0])
# Gradio 6 memindahkan theme/css/js dari Blocks() ke launch(); dukung keduanya.
_blocks_kwargs = {"title": "Asisten Akademik UND"}
_launch_kwargs = {}
_style = dict(theme=THEME, css=CSS, js=FORCE_LIGHT_JS)
if _GR_MAJOR >= 6:
    _launch_kwargs.update(_style)
else:
    _blocks_kwargs.update(_style)

with gr.Blocks(**_blocks_kwargs) as demo:
    gr.HTML(HERO)
    with gr.Tab("⚖️ Sebelum vs Sesudah"):
        with gr.Row(equal_height=True):
            q = gr.Textbox(
                label="Pertanyaan kamu", lines=2, scale=6, elem_id="ask",
                placeholder="Contoh: IPS saya 3,2, boleh ambil berapa SKS semester depan?  (Enter untuk kirim)",
            )
            with gr.Column(scale=1, min_width=160):
                btn = gr.Button("Bandingkan →", variant="primary", elem_id="ask-btn")
                btn_clear = gr.Button("Bersihkan", variant="secondary", size="sm")

        gr.HTML(f'<div class="chip-label"><span class="dot" style="background:{BLUE}"></span>'
                'COBA PERTANYAAN SEPUTAR PERATURAN (klik = langsung ditanyakan)</div>')
        with gr.Row(elem_classes=["chips", "chips-in"]):
            chips_in = [gr.Button(lbl, size="sm") for lbl, _ in IN_DOMAIN]
        gr.HTML(f'<div class="chip-label"><span class="dot" style="background:{CORAL}"></span>'
                'DI LUAR TOPIK (model fine-tuned seharusnya menolak dengan sopan)</div>')
        with gr.Row(elem_classes=["chips", "chips-out"]):
            chips_out = [gr.Button(lbl, size="sm") for lbl, _ in OUT_DOMAIN]

        status = gr.HTML(elem_id="status")
        with gr.Row(equal_height=True):
            with gr.Column(elem_classes=["card", "card-before"]):
                gr.HTML(card_head("Sebelum fine-tuning", BASE_MODEL, "Qwen2.5-1.5B asli + system prompt"))
                out_base = gr.Markdown(PH_BASE, elem_classes="answer")
            with gr.Column(elem_classes=["card", "card-after"]):
                gr.HTML(card_head("Sesudah fine-tuning ✨", FT_MODEL, "Hasil QLoRA pada peraturan UND"))
                out_ft = gr.Markdown(PH_FT, elem_classes="answer")

        outs = [out_base, out_ft, status]
        btn.click(compare, inputs=q, outputs=outs)
        q.submit(compare, inputs=q, outputs=outs)
        btn_clear.click(clear, outputs=[q, out_base, out_ft, status])
        for b, (_, question) in zip(chips_in + chips_out, IN_DOMAIN + OUT_DOMAIN):
            b.click(lambda x=question: x, outputs=q).then(compare, inputs=q, outputs=outs)

    with gr.Tab("💬 Chat dengan Asisten"):
        gr.ChatInterface(chat_ft, examples=EXAMPLES[:4] + [OUT_DOMAIN[0][1]])

    gr.HTML('<div id="footer">Kampus fiktif &amp; data sintetis · Tugas Besar Generative AI · '
            'Kelompok Salamanca</div>')

if __name__ == "__main__":
    demo.queue().launch(**_launch_kwargs)
