"""
TakeMeter capstone (Shape C): top-two labels with probabilities.

Same model and settings as the final "after" run in the README.
(distilbert, 8 epochs, lr 2e-5, batch 16, max length 128, original labels.csv)

Usage
  python top2.py evaluate                  # train 3 seeds, measure top-2 hit rate, write log
  python top2.py predict "some post text"  # top-2 labels for any post (needs `evaluate` first)
  python top2.py predict -f posts.txt      # one post per line
  python top2.py predict --csv test_split.csv --limit 10   # CSV `text` column; `label` column adds in_top2 to the log

Models are cached in models/seed_<n>/ (gitignored). `evaluate` appends to top2_log.txt; `predict` appends one JSON record per post to top2_runs.jsonl.

What is FROM BEFORE vs. NEW in this file
  From takemeter.ipynb (copied, because notebook cells can't be imported):
    - the settings block (LABELS, BASE_MODEL, EPOCHS, LEARNING_RATE, BATCH_SIZE, MAX_LENGTH, SEEDS)
    - split_dataset()  (same 70/15/15 stratified split, so the test posts are the same)
    - to_ds()          (notebook's to_ids + tokenize)
    - train()          (notebook's train_model: same Trainer setup and hyperparameters)
  NEW for the capstone:
    - probabilities(), top_two(), fmt()  (softmax, keep the best two labels, print them)
    - evaluate()  (top-2 hit rate, rescued misses, per-label breakdown, miss list, log + JSON)
    - predict()   (top two labels for any text; loads a saved model)
    - log()       (appends every output line to top2_log.txt)
    - saving models to models/ (the notebook never saved its model)
    - the command-line interface at the bottom
"""
import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from datasets import Dataset
from sklearn.model_selection import train_test_split
from transformers import (
    AutoModelForSequenceClassification, AutoTokenizer,
    Trainer, TrainingArguments, set_seed,
)

# ── FROM NOTEBOOK ──
LABELS = ["tip", "complaint", "milestone", "question"]
BASE_MODEL = "distilbert-base-uncased"
EPOCHS, LEARNING_RATE, BATCH_SIZE, MAX_LENGTH = 8, 2e-5, 16, 128
SEEDS = [42, 7, 2024]
CSV = "labels.csv"

# ── NEW: capstone settings ──
PREDICT_SEED = 42
LOG = Path("top2_log.txt")
RESULTS = Path("top2_results.json")
RUNS_LOG = Path("top2_runs.jsonl")   # structured log: one JSON record per predict call
MODEL_DIR = Path("models")


def log(line=""):
    print(line)
    with LOG.open("a") as f:
        f.write(line + "\n")


# ── FROM NOTEBOOK ──
def split_dataset(df, seed, test_size=0.15, val_size=0.15):
    """Identical to the notebook's split, so test sets match earlier results."""
    def strat(frame):
        counts = frame["label"].value_counts()
        return frame["label"] if counts.min() >= 2 else None

    rest, test = train_test_split(df, test_size=test_size, random_state=seed, stratify=strat(df))
    train, val = train_test_split(
        rest, test_size=val_size / (1 - test_size), random_state=seed, stratify=strat(rest)
    )
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


# ── FROM NOTEBOOK ──
def to_ds(df, tokenizer):
    lookup = {l: i for i, l in enumerate(LABELS)}
    d = pd.DataFrame({"text": df["text"], "labels": df["label"].astype(str).str.strip().map(lookup)})
    return Dataset.from_pandas(d).map(
        lambda b: tokenizer(b["text"], truncation=True, padding="max_length", max_length=MAX_LENGTH),
        batched=True,
    )


# ── FROM NOTEBOOK ──
def train(train_df, val_df, seed):
    set_seed(seed)
    tok = AutoTokenizer.from_pretrained(BASE_MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL, num_labels=len(LABELS),
        id2label=dict(enumerate(LABELS)), label2id={l: i for i, l in enumerate(LABELS)},
    )
    args = TrainingArguments(
        output_dir="./takemeter_out", num_train_epochs=EPOCHS, learning_rate=LEARNING_RATE,
        per_device_train_batch_size=BATCH_SIZE, per_device_eval_batch_size=BATCH_SIZE,
        eval_strategy="no", save_strategy="no", seed=seed, report_to="none", disable_tqdm=True,
    )
    trainer = Trainer(model=model, args=args, train_dataset=to_ds(train_df, tok),
                      eval_dataset=to_ds(val_df, tok))
    trainer.train()
    return trainer.model, tok


# ── NEW: top-2 extension ──
def probabilities(model, tok, texts):
    """Softmax probabilities, shape (n_posts, n_labels)."""
    model.eval()
    device = next(model.parameters()).device
    out = []
    with torch.no_grad():
        for i in range(0, len(texts), 32):
            enc = tok(list(texts[i:i + 32]), truncation=True, padding=True,
                      max_length=MAX_LENGTH, return_tensors="pt").to(device)
            out.append(torch.softmax(model(**enc).logits, dim=-1).cpu().numpy())
    return np.concatenate(out)


def top_two(probs):
    """[(label, prob), (label, prob)] for one row of probabilities."""
    idx = np.argsort(probs)[::-1][:2]
    return [(LABELS[i], float(probs[i])) for i in idx]


def fmt(pairs):
    return ", ".join(f"{l} {p:.2f}" for l, p in pairs)


def evaluate():
    df = pd.read_csv(CSV)
    log(f"\n=== evaluate  {datetime.now():%Y-%m-%d %H:%M}  "
        f"({EPOCHS} epochs, lr {LEARNING_RATE}, batch {BATCH_SIZE}) ===")
    results = []
    for seed in SEEDS:
        tr, va, te = split_dataset(df, seed)
        model, tok = train(tr, va, seed)
        model.save_pretrained(MODEL_DIR / f"seed_{seed}")
        tok.save_pretrained(MODEL_DIR / f"seed_{seed}")

        probs = probabilities(model, tok, te["text"].tolist())
        gold = te["label"].map({l: i for i, l in enumerate(LABELS)}).to_numpy()
        order = np.argsort(-probs, axis=1)
        top1 = float((order[:, 0] == gold).mean())
        in_top2 = (order[:, :2] == gold[:, None]).any(axis=1)
        top2 = float(in_top2.mean())

        # Where top-1 is wrong, how often does the second label rescue it?
        wrong = order[:, 0] != gold
        rescued = int((wrong & in_top2).sum())

        log(f"\nseed {seed}: n_test={len(te)}  top-1 {top1:.3f}  top-2 {top2:.3f}  "
            f"(top-2 rescued {rescued} of {int(wrong.sum())} top-1 misses)")
        per_label = {}
        for i, l in enumerate(LABELS):
            m = gold == i
            if m.any():
                per_label[l] = {"n": int(m.sum()), "top1": float((order[m, 0] == i).mean()),
                                "top2": float(in_top2[m].mean())}
                log(f"  {l:<10} n={int(m.sum()):<3} top-1 {per_label[l]['top1']:.2f}  "
                    f"top-2 {per_label[l]['top2']:.2f}")

        log("  misses (true label -> top two):")
        for j in np.where(~in_top2)[0]:
            log(f"    [{te['label'][j]}] -> {fmt(top_two(probs[j]))} | {te['text'][j][:70]!r}")

        results.append({"seed": seed, "n_test": len(te), "top1": top1, "top2": top2,
                        "rescued": rescued, "top1_misses": int(wrong.sum()), "per_label": per_label})

    log("\nSummary (mean over seeds): "
        f"top-1 {np.mean([r['top1'] for r in results]):.3f}  "
        f"top-2 {np.mean([r['top2'] for r in results]):.3f}")
    RESULTS.write_text(json.dumps(results, indent=2))
    log(f"Wrote {RESULTS} and appended to {LOG}.")


# NEW: JSON log
def write_record(**fields):
    record = {"timestamp": datetime.now().isoformat(timespec="milliseconds"), **fields}
    with RUNS_LOG.open("a") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def predict(texts, true_labels=None):
    """Top 2 labels per post. Logs one record each: input, output, duration, status.

    If true_labels is given (from a CSV `label` column), each record also holds
    true_label and in_top2, so the log itself is evidence for the top-2 claim.
    """
    path = MODEL_DIR / f"seed_{PREDICT_SEED}"
    if not path.exists():
        msg = f"No model at {path}. Run `python top2.py evaluate` first."
        write_record(input=None, status="error", error=msg, top2=None, duration_ms=0)
        sys.exit(msg)

    t0 = time.perf_counter()
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForSequenceClassification.from_pretrained(path)
    load_ms = round((time.perf_counter() - t0) * 1000, 1)

    for n, text in enumerate(texts):
        true = true_labels[n] if true_labels else None
        start = time.perf_counter()
        try:
            if not text or not text.strip():
                raise ValueError("empty input rejected")
            pairs = top_two(probabilities(model, tok, [text])[0])
            status, error, top2 = "ok", None, [{"label": l, "prob": round(p, 4)} for l, p in pairs]
            print(f"{fmt(pairs)}  | {text[:80]!r}")
        except Exception as e:      # a failed post still leaves a record
            status, error, top2 = "error", f"{type(e).__name__}: {e}", None
            print(f"ERROR ({error})  | {str(text)[:80]!r}")
        extra = {}
        if true is not None:
            extra = {"true_label": true,
                     "in_top2": bool(top2 and true in [t["label"] for t in top2])}
        write_record(input=text, status=status, error=error, top2=top2,
                     duration_ms=round((time.perf_counter() - start) * 1000, 1),
                     model_load_ms=load_ms, model=str(path), **extra)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("evaluate")
    p = sub.add_parser("predict")
    p.add_argument("text", nargs="?")
    p.add_argument("-f", "--file", help="text file, one post per line")
    p.add_argument("--csv", help="CSV with a `text` column (and optionally `label`)")
    p.add_argument("--limit", type=int, help="only the first N rows of --csv")
    a = ap.parse_args()
    if a.cmd == "evaluate":
        evaluate()
    elif a.csv:
        # dtype=str / no NA parsing: an empty text cell stays "" so predict() rejects and logs it
        d = pd.read_csv(a.csv, dtype=str, keep_default_na=False)
        if a.limit:
            d = d.head(a.limit)
        predict(d["text"].tolist(), d["label"].tolist() if "label" in d else None)
    else:
        # splitlines keeps blank lines on purpose, so predict() rejects and logs them
        texts = Path(a.file).read_text().splitlines() if a.file else [a.text] if a.text is not None else []
        if not texts:
            sys.exit("Give a post as text, -f file, or --csv file.")
        predict(texts)
