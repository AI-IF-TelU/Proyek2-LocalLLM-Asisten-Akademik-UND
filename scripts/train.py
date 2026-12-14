"""Versi skrip dari notebook (untuk GPU lokal NVIDIA >= 6 GB VRAM atau server).

Instal:   pip install unsloth   (lihat https://github.com/unslothai/unsloth untuk versi CUDA Anda)
Jalankan: python scripts/train.py --epochs 3 --model unsloth/Qwen2.5-1.5B-Instruct-bnb-4bit
Output:   outputs/lora_adapter, outputs/results/{training_log.csv,loss_curve.png}, outputs/*.gguf
Langkah evaluasi before/after ada di notebook (bagian 8-14) atau eval/evaluate_ollama.py.
"""
import argparse
import glob
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="unsloth/Qwen2.5-1.5B-Instruct-bnb-4bit")
    p.add_argument("--epochs", type=float, default=3)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--r", type=int, default=16)
    p.add_argument("--alpha", type=int, default=32)
    p.add_argument("--batch", type=int, default=4)
    p.add_argument("--accum", type=int, default=2)
    p.add_argument("--out", default="outputs")
    p.add_argument("--gguf", default="q4_k_m", help="kosongkan ('') untuk melewati ekspor GGUF")
    a = p.parse_args()

    from unsloth import FastLanguageModel
    from unsloth.chat_templates import get_chat_template, train_on_responses_only
    from datasets import load_dataset
    from transformers import DataCollatorForSeq2Seq
    from trl import SFTConfig, SFTTrainer

    os.makedirs(f"{a.out}/results", exist_ok=True)
    json.dump(vars(a), open(f"{a.out}/results/config.json", "w"), indent=2)

    model, tok = FastLanguageModel.from_pretrained(a.model, max_seq_length=1024, dtype=None, load_in_4bit=True)
    tok = get_chat_template(tok, chat_template="qwen-2.5")
    model = FastLanguageModel.get_peft_model(
        model, r=a.r, lora_alpha=a.alpha, lora_dropout=0.0, bias="none",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        use_gradient_checkpointing="unsloth", random_state=3407)

    ds = load_dataset("json", data_files={"train": "data/processed/train.jsonl", "val": "data/processed/val.jsonl"})
    fmt = lambda b: {"text": [tok.apply_chat_template(m, tokenize=False) for m in b["messages"]]}
    train_ds = ds["train"].map(fmt, batched=True, remove_columns=ds["train"].column_names)
    val_ds = ds["val"].map(fmt, batched=True, remove_columns=ds["val"].column_names)

    trainer = SFTTrainer(
        model=model, tokenizer=tok, train_dataset=train_ds, eval_dataset=val_ds,
        dataset_text_field="text", max_seq_length=1024, packing=False,
        data_collator=DataCollatorForSeq2Seq(tokenizer=tok),
        args=SFTConfig(per_device_train_batch_size=a.batch, per_device_eval_batch_size=a.batch,
                       gradient_accumulation_steps=a.accum, num_train_epochs=a.epochs,
                       learning_rate=a.lr, warmup_ratio=0.05, weight_decay=0.01,
                       lr_scheduler_type="cosine", optim="adamw_8bit", logging_steps=1,
                       eval_strategy="steps", eval_steps=10, save_strategy="no",
                       seed=3407, output_dir=a.out, report_to="none"))
    trainer = train_on_responses_only(trainer, instruction_part="<|im_start|>user\n",
                                      response_part="<|im_start|>assistant\n")
    stats = trainer.train()
    print(stats.metrics)

    import pandas as pd
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    log = pd.DataFrame(trainer.state.log_history)
    log.to_csv(f"{a.out}/results/training_log.csv", index=False)
    tr, ev = log.dropna(subset=["loss"]), log.dropna(subset=["eval_loss"])
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(tr["step"], tr["loss"], color="#257de0", lw=1.5, label="train loss")
    ax.plot(ev["step"], ev["eval_loss"], color="#f47230", lw=2, marker="o", ms=5, label="validation loss")
    ax.set_xlabel("step"); ax.set_ylabel("loss"); ax.legend(frameon=False)
    ax.grid(axis="y", color="#e7e7e7"); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{a.out}/results/loss_curve.png", dpi=150)

    model.save_pretrained(f"{a.out}/lora_adapter"); tok.save_pretrained(f"{a.out}/lora_adapter")
    if a.gguf:
        model.save_pretrained_gguf(f"{a.out}/gguf", tok, quantization_method=a.gguf)
        found = [g for g in glob.glob(f"{a.out}/**/*.gguf", recursive=True) if a.gguf in g.lower()]
        if found:
            shutil.copy(found[0], f"{a.out}/und-akademik-{a.gguf}.gguf")
            print("GGUF:", f"{a.out}/und-akademik-{a.gguf}.gguf")


if __name__ == "__main__":
    main()
