"""
TakeMeter capstone (Shape C): top-two labels with probabilities.

Same model and settings as the final "after" run in the README.
(distilbert, 8 epochs, lr 2e-5, batch 16, max length 128, original labels.csv)

Usage
  python top2.py evaluate                  # train 3 seeds, measure top-2 hit rate, write log
  python top2.py predict "some post text"  # top-2 labels for any post (needs `evaluate` first)
  python top2.py predict -f posts.txt      # one post per line

Models are cached in models/seed_<n>/ (gitignored). Every run appends to top2_log.txt.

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


