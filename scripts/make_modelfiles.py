"""Buat deploy/Modelfile (model fine-tuned) & deploy/Modelfile.base (model dasar pembanding).

SYSTEM prompt diambil dari scripts/common.py sehingga identik dengan saat training.
Jalankan:  python scripts/make_modelfiles.py
"""
from pathlib import Path
from common import SYSTEM_PROMPT

DEPLOY = Path(__file__).resolve().parent.parent / "deploy"

# Template ChatML Qwen2.5 (versi ringkas dari template resmi Ollama, tanpa tool-calling).
TEMPLATE = '''{{- if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}
{{- range $i, $_ := .Messages }}
{{- $last := eq (len (slice $.Messages $i)) 1 -}}
{{- if eq .Role "user" }}<|im_start|>user
{{ .Content }}<|im_end|>
{{ else if eq .Role "assistant" }}<|im_start|>assistant
{{ .Content }}{{ if not $last }}<|im_end|>
{{ end }}
{{- end }}
{{- if and (ne .Role "assistant") $last }}<|im_start|>assistant
{{ end }}
{{- end }}'''

PARAMS = """PARAMETER temperature 0.3
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.1
PARAMETER num_ctx 2048
PARAMETER stop "<|im_end|>"
PARAMETER stop "<|endoftext|>"
"""

finetuned = f'''# Model hasil fine-tuning (GGUF dari Colab). Letakkan file .gguf di folder yang sama.
# Buat model:  ollama create und-akademik -f Modelfile
FROM ./und-akademik-q4_k_m.gguf

TEMPLATE """{TEMPLATE}"""

SYSTEM """{SYSTEM_PROMPT}"""

{PARAMS}'''

base = f'''# Model DASAR (tanpa fine-tuning) dengan system prompt yang SAMA -> pembanding yang adil.
# Buat model:  ollama pull qwen2.5:1.5b && ollama create und-base -f Modelfile.base
FROM qwen2.5:1.5b

SYSTEM """{SYSTEM_PROMPT}"""

{PARAMS}'''

(DEPLOY / "Modelfile").write_text(finetuned, encoding="utf-8")
(DEPLOY / "Modelfile.base").write_text(base, encoding="utf-8")
print("Modelfile & Modelfile.base ditulis ke", DEPLOY)
