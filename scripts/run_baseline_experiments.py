"""Phase 2 (Step 6): Baseline NLP Experiments on Frozen DAYAW Corpus v1.0.

Tasks:
  1. Speaker Attribution (Pastor / Gimong / Amin, N=137, 5-fold Stratified CV)
  2. Liturgical Discourse (text_type) Classification:
     - 2A: Grouped 5-Class (5-fold Stratified CV, N=137)
     - 2B: Full 7-Class (Leave-One-Out CV, N=137)
  3. Spoken vs. Non-Spoken Filtering (Included=Y vs Excluded=N, N=239, 5-fold CV)
     evaluated on both fair `incipit`-only and `full_segment` inputs
  4. BPE Subword Fertility & N-gram Language Model Perplexity (Diplomatic vs. Normalized k)

Outputs:
  - `experiments/results.json`
  - `experiments/summary_tables.md`
  - `experiments/figures/fig5_classification_baselines.png` (300 DPI)
  - `experiments/figures/fig6_confusion_matrices.png` (300 DPI)
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import LeaveOneOut, StratifiedKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from ilocano_utils import normalize_archaic_ilocano, normalize_text_archaic, tokenize_ilocano

SEED = 42
RELEASE_DIR = ROOT / "corpus" / "release_v1"
EXP_DIR = ROOT / "experiments"
FIGURES_DIR = EXP_DIR / "figures"


# ---------------------------------------------------------------------------
# Feature helper transformers (top-level functions for sklearn clone safety)
# ---------------------------------------------------------------------------
def extract_log_len(texts: List[str]) -> np.ndarray:
    arr = np.array([[math.log1p(len(t.split()))] for t in texts], dtype=float)
    return arr


def extract_surface_features(texts: List[str]) -> np.ndarray:
    feats = []
    for t in texts:
        alpha = [ch for ch in t if ch.isalpha()]
        upper_ratio = (sum(1 for ch in alpha if ch.isupper()) / len(alpha)) if alpha else 0.0
        has_colon = 1.0 if ":" in t else 0.0
        has_parens = 1.0 if ("(" in t or ")" in t) else 0.0
        has_underscore = 1.0 if "_" in t else 0.0
        log_words = math.log1p(len(t.split()))
        feats.append([upper_ratio, has_colon, has_parens, has_underscore, log_words])
    return np.array(feats, dtype=float)


def build_classification_suite() -> List[Tuple[str, Any]]:
    """Return the 7-model benchmark suite for Tasks 1 and 2."""
    word_vec = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, sublinear_tf=True, min_df=1)
    char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True, sublinear_tf=True, min_df=2)
    word_char = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), lowercase=True, sublinear_tf=True, min_df=1)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True, sublinear_tf=True, min_df=2)),
    ])
    word_char_len = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), lowercase=True, sublinear_tf=True, min_df=1)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True, sublinear_tf=True, min_df=2)),
        ("len", Pipeline([
            ("extract", FunctionTransformer(extract_log_len, validate=False)),
            ("scale", StandardScaler()),
        ])),
    ])

    return [
        ("Majority Baseline", DummyClassifier(strategy="most_frequent")),
        ("Word TF-IDF + MultinomialNB", Pipeline([("vec", clone(word_vec)), ("clf", MultinomialNB(alpha=0.5))])),
        ("Word TF-IDF + LogReg", Pipeline([("vec", clone(word_vec)), ("clf", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=SEED))])),
        ("Word TF-IDF + LinearSVC", Pipeline([("vec", clone(word_vec)), ("clf", LinearSVC(class_weight="balanced", random_state=SEED))])),
        ("Char-wb (3-5g) TF-IDF + LinearSVC", Pipeline([("vec", clone(char_vec)), ("clf", LinearSVC(class_weight="balanced", random_state=SEED))])),
        ("Word+Char TF-IDF + LinearSVC", Pipeline([("vec", word_char), ("clf", LinearSVC(class_weight="balanced", random_state=SEED))])),
        ("Word+Char+LogLen + LinearSVC", Pipeline([("vec", word_char_len), ("clf", LinearSVC(class_weight="balanced", random_state=SEED))])),
    ]


def evaluate_cv(
    texts: List[str],
    labels: List[str],
    cv_splitter: Any,
    label_order: List[str],
    suite: List[Tuple[str, Any]],
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Run out-of-fold CV across models and return table rows + best model details."""
    texts_arr = np.array(texts, dtype=object)
    y_arr = np.array(labels, dtype=object)
    splits = list(cv_splitter.split(texts_arr, y_arr))

    rows = []
    best_model_detail: Dict[str, Any] = {}
    best_macro = -1.0

    for name, est in suite:
        oof_preds = np.empty(len(y_arr), dtype=object)
        for tr_idx, te_idx in splits:
            m = clone(est)
            m.fit(texts_arr[tr_idx].tolist(), y_arr[tr_idx])
            oof_preds[te_idx] = m.predict(texts_arr[te_idx].tolist())

        acc = float(accuracy_score(y_arr, oof_preds))
        macro_f1 = float(f1_score(y_arr, oof_preds, labels=label_order, average="macro", zero_division=0))
        weighted_f1 = float(f1_score(y_arr, oof_preds, labels=label_order, average="weighted", zero_division=0))
        rows.append({
            "model": name,
            "accuracy": round(acc, 4),
            "macro_f1": round(macro_f1, 4),
            "weighted_f1": round(weighted_f1, 4),
        })

        if macro_f1 > best_macro:
            best_macro = macro_f1
            cm = confusion_matrix(y_arr, oof_preds, labels=label_order).tolist()
            rep = classification_report(
                y_arr, oof_preds, labels=label_order, output_dict=True, zero_division=0
            )
            best_model_detail = {
                "best_model": name,
                "accuracy": round(acc, 4),
                "macro_f1": round(macro_f1, 4),
                "weighted_f1": round(weighted_f1, 4),
                "labels": label_order,
                "confusion_matrix": cm,
                "per_class": {
                    lbl: {
                        "precision": round(float(rep[lbl]["precision"]), 4),
                        "recall": round(float(rep[lbl]["recall"]), 4),
                        "f1": round(float(rep[lbl]["f1-score"]), 4),
                        "support": int(rep[lbl]["support"]),
                    }
                    for lbl in label_order
                },
            }

    return rows, best_model_detail


def run_ablation(
    raw_texts: List[str],
    norm_texts: List[str],
    labels: List[str],
    cv_splitter: Any,
    label_order: List[str],
    model_names: List[str],
) -> List[Dict[str, Any]]:
    """Compare raw diplomatic vs. normalized modern k orthography on selected models."""
    suite_map = dict(build_classification_suite())
    results = []
    for mname in model_names:
        est = suite_map[mname]
        raw_res, _ = evaluate_cv(raw_texts, labels, cv_splitter, label_order, [(mname, est)])
        norm_res, _ = evaluate_cv(norm_texts, labels, cv_splitter, label_order, [(mname, est)])
        r_row = raw_res[0]
        n_row = norm_res[0]
        results.append({
            "model": mname,
            "raw_accuracy": r_row["accuracy"],
            "norm_accuracy": n_row["accuracy"],
            "delta_accuracy": round(n_row["accuracy"] - r_row["accuracy"], 4),
            "raw_macro_f1": r_row["macro_f1"],
            "norm_macro_f1": n_row["macro_f1"],
            "delta_macro_f1": round(n_row["macro_f1"] - r_row["macro_f1"], 4),
        })
    return results


def run_task3_filtering(manifest_rows: List[Dict[str, str]], included_map: Dict[str, str]) -> Dict[str, Any]:
    """Evaluate Included (Y) vs Excluded (N) filtering under incipit-only and full-segment inputs."""
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    labels = [r["included"] for r in manifest_rows]
    incipit_texts = [r["incipit"] for r in manifest_rows]
    full_texts = [included_map[r["item_id"]] if r["included"] == "Y" else r["incipit"] for r in manifest_rows]

    def build_task3_models() -> List[Tuple[str, Any]]:
        surface_char = FeatureUnion([
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True, sublinear_tf=True, min_df=2)),
            ("surf", Pipeline([
                ("extract", FunctionTransformer(extract_surface_features, validate=False)),
                ("scale", StandardScaler()),
            ])),
        ])
        return [
            ("Majority Baseline", DummyClassifier(strategy="most_frequent")),
            ("Word TF-IDF + LogReg", Pipeline([
                ("vec", TfidfVectorizer(ngram_range=(1, 2), lowercase=True, sublinear_tf=True)),
                ("clf", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=SEED)),
            ])),
            ("Char-wb (3-5g) TF-IDF + LinearSVC", Pipeline([
                ("vec", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True, sublinear_tf=True, min_df=2)),
                ("clf", LinearSVC(class_weight="balanced", random_state=SEED)),
            ])),
            ("Surface+Char TF-IDF + LinearSVC", Pipeline([
                ("vec", surface_char),
                ("clf", LinearSVC(class_weight="balanced", random_state=SEED)),
            ])),
        ]

    out = {}
    for cond_name, texts in [("incipit_only", incipit_texts), ("full_segment", full_texts)]:
        texts_arr = np.array(texts, dtype=object)
        y_arr = np.array(labels, dtype=object)
        splits = list(skf.split(texts_arr, y_arr))
        cond_rows = []
        for mname, est in build_task3_models():
            oof = np.empty(len(y_arr), dtype=object)
            for tr_idx, te_idx in splits:
                m = clone(est)
                m.fit(texts_arr[tr_idx].tolist(), y_arr[tr_idx])
                oof[te_idx] = m.predict(texts_arr[te_idx].tolist())
            cond_rows.append({
                "model": mname,
                "accuracy": round(float(accuracy_score(y_arr, oof)), 4),
                "macro_f1": round(float(f1_score(y_arr, oof, labels=["Y", "N"], average="macro", zero_division=0)), 4),
                "y_precision": round(float(precision_score(y_arr, oof, pos_label="Y", zero_division=0)), 4),
                "y_recall": round(float(recall_score(y_arr, oof, pos_label="Y", zero_division=0)), 4),
                "y_f1": round(float(f1_score(y_arr, oof, pos_label="Y", zero_division=0)), 4),
            })
        out[cond_name] = cond_rows
    return out


# ---------------------------------------------------------------------------
# Task 4: Pure-Python BPE Subword Fertility & N-gram Language Models
# ---------------------------------------------------------------------------
def train_bpe(train_tokens: List[str], target_vocab_size: int) -> Tuple[List[Tuple[str, str]], int]:
    """Train byte-pair encoding merges on lowercased word frequencies."""
    word_freq = Counter(t.lower() for t in train_tokens)
    # Initial word representation: tuple of characters + </w>
    vocab: Dict[Tuple[str, ...], int] = {
        tuple(list(w) + ["</w>"]): freq for w, freq in word_freq.items()
    }
    symbols = {sym for w_syms in vocab for sym in w_syms}
    merges: List[Tuple[str, str]] = []

    while len(symbols) < target_vocab_size:
        pair_counts: Counter = Counter()
        for word_syms, freq in vocab.items():
            for i in range(len(word_syms) - 1):
                pair_counts[(word_syms[i], word_syms[i + 1])] += freq
        if not pair_counts:
            break
        best_pair, best_cnt = pair_counts.most_common(1)[0]
        if best_cnt < 2:
            break

        merges.append(best_pair)
        merged_sym = best_pair[0] + best_pair[1]
        symbols.add(merged_sym)

        new_vocab: Dict[Tuple[str, ...], int] = {}
        a, b = best_pair
        for word_syms, freq in vocab.items():
            out_syms: List[str] = []
            i = 0
            n = len(word_syms)
            while i < n:
                if i < n - 1 and word_syms[i] == a and word_syms[i + 1] == b:
                    out_syms.append(merged_sym)
                    i += 2
                else:
                    out_syms.append(word_syms[i])
                    i += 1
            new_vocab[tuple(out_syms)] = freq
        vocab = new_vocab

    return merges, len(symbols)


def apply_bpe_word(word: str, merge_ranks: Dict[Tuple[str, str], int]) -> List[str]:
    """Segment a single word using learned BPE merge priority ranks."""
    syms = list(word.lower()) + ["</w>"]
    while len(syms) > 1:
        best_rank = None
        best_idx = -1
        for i in range(len(syms) - 1):
            rank = merge_ranks.get((syms[i], syms[i + 1]))
            if rank is not None and (best_rank is None or rank < best_rank):
                best_rank = rank
                best_idx = i
        if best_idx == -1:
            break
        merged = syms[best_idx] + syms[best_idx + 1]
        syms = syms[:best_idx] + [merged] + syms[best_idx + 2:]
    return syms


def evaluate_ngram_lms(
    train_items_toks: List[List[str]],
    test_items_toks: List[List[str]],
    alpha: float = 0.1,
) -> Dict[str, float]:
    """Evaluate Add-alpha Word Bigram, Word Trigram, and Char 4-gram Perplexity on a fold."""
    tr_lower = [[t.lower() for t in seq] for seq in train_items_toks]
    te_lower = [[t.lower() for t in seq] for seq in test_items_toks]

    tr_vocab = {t for seq in tr_lower for t in seq}
    # Word OOV rate on test fold
    te_all = [t for seq in te_lower for t in seq]
    oov_count = sum(1 for t in te_all if t not in tr_vocab)
    oov_rate = oov_count / len(te_all) if te_all else 0.0

    # Map rare singletons? Wait: to keep <UNK> well-defined without changing vocabulary unfairly,
    # map test-only OOVs to <UNK> and include <UNK> in V = len(tr_vocab) + 1 (smooth count=0 for <UNK> in train).
    v_word = len(tr_vocab) + 2  # +1 for </s>, +1 for <UNK>

    # Word Bigram & Trigram counts
    bi_ctx: Counter = Counter()
    bi_cnt: Counter = Counter()
    tri_ctx: Counter = Counter()
    tri_cnt: Counter = Counter()

    for seq in tr_lower:
        pad2 = ["<s>"] + seq + ["</s>"]
        for i in range(1, len(pad2)):
            bi_ctx[pad2[i - 1]] += 1
            bi_cnt[(pad2[i - 1], pad2[i])] += 1
        pad3 = ["<s>", "<s>"] + seq + ["</s>"]
        for i in range(2, len(pad3)):
            ctx = (pad3[i - 2], pad3[i - 1])
            tri_ctx[ctx] += 1
            tri_cnt[(ctx, pad3[i])] += 1

    logp_bi = 0.0
    n_bi = 0
    logp_tri = 0.0
    n_tri = 0
    for seq in te_lower:
        mapped = [t if t in tr_vocab else "<UNK>" for t in seq]
        pad2 = ["<s>"] + mapped + ["</s>"]
        for i in range(1, len(pad2)):
            c_ctx = bi_ctx[pad2[i - 1]]
            c_full = bi_cnt[(pad2[i - 1], pad2[i])]
            p = (c_full + alpha) / (c_ctx + alpha * v_word)
            logp_bi += math.log(p)
            n_bi += 1

        pad3 = ["<s>", "<s>"] + mapped + ["</s>"]
        for i in range(2, len(pad3)):
            ctx = (pad3[i - 2], pad3[i - 1])
            c_ctx = tri_ctx[ctx]
            c_full = tri_cnt[(ctx, pad3[i])]
            p = (c_full + alpha) / (c_ctx + alpha * v_word)
            logp_tri += math.log(p)
            n_tri += 1

    ppl_bi = math.exp(-logp_bi / n_bi)
    ppl_tri = math.exp(-logp_tri / n_tri)

    # Character 4-gram LM over joined item strings
    tr_strs = [" ".join(seq) for seq in tr_lower]
    te_strs = [" ".join(seq) for seq in te_lower]
    char_vocab = {ch for s in tr_strs for ch in s} | {"^", "$", "<CUNK>"}
    v_char = len(char_vocab)
    c4_ctx: Counter = Counter()
    c4_cnt: Counter = Counter()

    for s in tr_strs:
        pad = "^^^" + s + "$"
        for i in range(3, len(pad)):
            ctx = pad[i - 3:i]
            c4_ctx[ctx] += 1
            c4_cnt[(ctx, pad[i])] += 1

    logp_c4 = 0.0
    n_c4 = 0
    for s in te_strs:
        mapped_s = "".join(ch if ch in char_vocab else " " for ch in s)
        pad = "^^^" + mapped_s + "$"
        for i in range(3, len(pad)):
            ctx = pad[i - 3:i]
            p = (c4_cnt[(ctx, pad[i])] + alpha) / (c4_ctx[ctx] + alpha * v_char)
            logp_c4 += math.log(p)
            n_c4 += 1

    ppl_c4 = math.exp(-logp_c4 / n_c4)
    return {
        "oov_rate": oov_rate,
        "word_bigram_ppl": ppl_bi,
        "word_trigram_ppl": ppl_tri,
        "char_4gram_ppl": ppl_c4,
        "train_vocab_size": len(tr_vocab),
    }


def run_task4_bpe_and_lm(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Run 5-fold CV BPE fertility and LM perplexity on Raw vs. Normalized tokens."""
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    labels = [
        it["text_type"] if it["text_type"] in ("chant", "prayer", "exhortation", "preface") else "other_liturgical"
        for it in items
    ]
    raw_seqs = [it["tokens"] for it in items]
    norm_seqs = [[normalize_archaic_ilocano(t) for t in seq] for seq in raw_seqs]
    splits = list(skf.split(np.zeros(len(items)), labels))

    bpe_targets = [250, 500, 1000]
    bpe_summary = {}
    lm_summary = {}

    for mode_name, seqs in [("raw_diplomatic", raw_seqs), ("normalized_modern_k", norm_seqs)]:
        bpe_summary[mode_name] = {}
        for target_v in bpe_targets:
            fertilities = []
            cont_ratios = []
            learned_vs = []
            for tr_idx, te_idx in splits:
                tr_toks = [t for i in tr_idx for t in seqs[i]]
                te_toks = [t for i in te_idx for t in seqs[i]]
                merges, actual_v = train_bpe(tr_toks, target_v)
                ranks = {pair: r for r, pair in enumerate(merges)}
                cache: Dict[str, List[str]] = {}
                total_subwords = 0
                split_words = 0
                for w in te_toks:
                    lw = w.lower()
                    if lw not in cache:
                        cache[lw] = apply_bpe_word(lw, ranks)
                    pieces = cache[lw]
                    total_subwords += len(pieces)
                    if len(pieces) > 1:
                        split_words += 1
                fertilities.append(total_subwords / len(te_toks))
                cont_ratios.append(split_words / len(te_toks))
                learned_vs.append(actual_v)

            bpe_summary[mode_name][f"target_{target_v}"] = {
                "mean_learned_vocab": round(float(np.mean(learned_vs)), 1),
                "subword_fertility": round(float(np.mean(fertilities)), 4),
                "fertility_std": round(float(np.std(fertilities)), 4),
                "continuation_ratio": round(float(np.mean(cont_ratios)), 4),
            }

        fold_lms = []
        for tr_idx, te_idx in splits:
            tr_s = [seqs[i] for i in tr_idx]
            te_s = [seqs[i] for i in te_idx]
            fold_lms.append(evaluate_ngram_lms(tr_s, te_s, alpha=0.1))

        lm_summary[mode_name] = {
            "mean_train_vocab": round(float(np.mean([f["train_vocab_size"] for f in fold_lms])), 1),
            "oov_rate": round(float(np.mean([f["oov_rate"] for f in fold_lms])), 4),
            "word_bigram_ppl": round(float(np.mean([f["word_bigram_ppl"] for f in fold_lms])), 2),
            "word_trigram_ppl": round(float(np.mean([f["word_trigram_ppl"] for f in fold_lms])), 2),
            "char_4gram_ppl": round(float(np.mean([f["char_4gram_ppl"] for f in fold_lms])), 3),
        }

    return {"bpe": bpe_summary, "language_models": lm_summary}


def generate_experiment_figures(results: Dict[str, Any]) -> None:
    """Generate Fig 5 (Macro-F1 comparison) and Fig 6 (Confusion matrices) at 300 DPI."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })

    # ---- Fig 5: Model comparison across Tasks 1, 2A, 2B, and 3 ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.0), gridspec_kw={"width_ratios": [1.5, 1.0]})

    models = [r["model"] for r in results["task1_speaker"]["models"]]
    short_models = [
        "Majority", "Word+NB", "Word+LR", "Word+SVC",
        "Char+SVC", "Word+Char\n+SVC", "Word+Char\n+Len+SVC"
    ]
    t1_f1 = [r["macro_f1"] for r in results["task1_speaker"]["models"]]
    t2a_f1 = [r["macro_f1"] for r in results["task2a_discourse_5class"]["models"]]
    t2b_f1 = [r["macro_f1"] for r in results["task2b_discourse_7class_loocv"]["models"]]

    x = np.arange(len(models))
    w = 0.26
    b1 = ax1.bar(x - w, t1_f1, width=w, label="Task 1: Speaker (3-cls, 5-fold)", color="#1F4E78")
    b2 = ax1.bar(x, t2a_f1, width=w, label="Task 2A: Text Type (5-cls, 5-fold)", color="#3B7A57")
    b3 = ax1.bar(x + w, t2b_f1, width=w, label="Task 2B: Text Type (7-cls, LOOCV)", color="#D9822B")
    ax1.set_xticks(x)
    ax1.set_xticklabels(short_models, fontsize=8.3)
    ax1.set_ylabel("Macro-F1 Score")
    ax1.set_ylim(0, 1.08)
    ax1.set_title("(a) Speaker & Text-Type Classification Benchmarks")
    ax1.legend(frameon=False, fontsize=8.3, loc="upper left")
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.015, f"{h:.2f}",
                     ha="center", va="bottom", fontsize=6.9, rotation=90)

    # Panel b: Task 3 Included vs Excluded (incipit_only vs full_segment)
    t3_inc = results["task3_filtering"]["incipit_only"]
    t3_full = results["task3_filtering"]["full_segment"]
    t3_names = ["Majority", "Word+LR", "Char+SVC", "Surface+Char\n+SVC"]
    x3 = np.arange(len(t3_names))
    w3 = 0.34
    f_inc = [r["macro_f1"] for r in t3_inc]
    f_full = [r["macro_f1"] for r in t3_full]
    bt1 = ax2.bar(x3 - w3 / 2, f_inc, width=w3, label="Incipit-only (fair length)", color="#4B8BBE")
    bt2 = ax2.bar(x3 + w3 / 2, f_full, width=w3, label="Full-segment text", color="#7A4B8A")
    ax2.set_xticks(x3)
    ax2.set_xticklabels(t3_names, fontsize=8.5)
    ax2.set_ylabel("Macro-F1 Score")
    ax2.set_ylim(0, 1.18)
    ax2.set_title("(b) Task 3: Spoken vs. Non-Spoken Filtering (n = 239)")
    ax2.legend(frameon=False, fontsize=8.5, loc="upper left")
    for bars in (bt1, bt2):
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.015, f"{h:.2f}",
                     ha="center", va="bottom", fontsize=8.0)

    fig.tight_layout(pad=2.0)
    fig.savefig(FIGURES_DIR / "fig5_classification_baselines.png", dpi=300)
    plt.close(fig)

    # ---- Fig 6: Confusion matrices for Best Task 1 & Best Task 2A ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.8))
    for ax, block, title in [
        (ax1, results["task1_speaker"]["best_detail"],
         f"(a) Task 1 Speaker Attribution\n({results['task1_speaker']['best_detail']['best_model']}, Acc={results['task1_speaker']['best_detail']['accuracy']:.1%})"),
        (ax2, results["task2a_discourse_5class"]["best_detail"],
         f"(b) Task 2A Discourse Classification (5-Class)\n({results['task2a_discourse_5class']['best_detail']['best_model']}, Acc={results['task2a_discourse_5class']['best_detail']['accuracy']:.1%})"),
    ]:
        cm = np.array(block["confusion_matrix"], dtype=float)
        row_sums = cm.sum(axis=1, keepdims=True)
        cm_norm = np.divide(cm, row_sums, out=np.zeros_like(cm), where=row_sums != 0)
        labels = [l.replace("other_liturgical", "other_lit.") for l in block["labels"]]
        im = ax.imshow(cm_norm, cmap="Blues", vmin=0, vmax=1.0)
        ax.set_xticks(np.arange(len(labels)))
        ax.set_yticks(np.arange(len(labels)))
        ax.set_xticklabels(labels, rotation=20, ha="right")
        ax.set_yticklabels(labels)
        ax.set_xlabel("Predicted Label")
        ax.set_ylabel("True Label")
        ax.set_title(title)
        for i in range(len(labels)):
            for j in range(len(labels)):
                cnt = int(cm[i, j])
                pct = cm_norm[i, j] * 100.0
                txt_col = "white" if cm_norm[i, j] > 0.55 else "black"
                ax.text(j, i, f"{cnt}\n({pct:.0f}%)", ha="center", va="center", color=txt_col, fontsize=8.5)

    fig.tight_layout(pad=2.0)
    fig.savefig(FIGURES_DIR / "fig6_confusion_matrices.png", dpi=300)
    plt.close(fig)


def write_markdown_summary(results: Dict[str, Any]) -> None:
    lines = ["# DAYAW Baseline Experiments Summary\n"]

    def add_table(title: str, rows: List[Dict[str, Any]]) -> None:
        lines.append(f"## {title}\n")
        if not rows:
            return
        headers = list(rows[0].keys())
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
        for r in rows:
            lines.append("| " + " | ".join(str(r[h]) for h in headers) + " |")
        lines.append("")

    add_table("Task 1: Speaker Attribution (5-fold Stratified CV, N=137)", results["task1_speaker"]["models"])
    add_table("Task 1: Orthographic Normalization Ablation", results["task1_speaker"]["normalization_ablation"])
    add_table("Task 2A: Grouped 5-Class Text Type (5-fold Stratified CV, N=137)", results["task2a_discourse_5class"]["models"])
    add_table("Task 2A: Orthographic Normalization Ablation", results["task2a_discourse_5class"]["normalization_ablation"])
    add_table("Task 2B: Full 7-Class Text Type (Leave-One-Out CV, N=137)", results["task2b_discourse_7class_loocv"]["models"])
    add_table("Task 3: Spoken vs. Non-Spoken Filtering (Incipit-Only, N=239)", results["task3_filtering"]["incipit_only"])
    add_table("Task 3: Spoken vs. Non-Spoken Filtering (Full-Segment, N=239)", results["task3_filtering"]["full_segment"])

    lines.append("## Task 4: BPE Subword Fertility & N-gram Perplexity (5-fold CV)\n")
    lines.append("```json\n" + json.dumps(results["task4_bpe_and_lm"], indent=2) + "\n```\n")
    (EXP_DIR / "summary_tables.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    items = [json.loads(l) for l in (RELEASE_DIR / "dayaw_corpus.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    with open(RELEASE_DIR / "dayaw_manifest_all.csv", encoding="utf-8") as f:
        manifest_all = list(csv.DictReader(f))

    raw_texts = [it["raw_text"] for it in items]
    norm_texts = [normalize_text_archaic(it["raw_text"]) for it in items]
    included_map = {it["item_id"]: it["raw_text"] for it in items}

    skf5 = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    loocv = LeaveOneOut()

    # Task 1: Speaker Attribution
    spk_labels = [it["speaker"] for it in items]
    spk_order = ["Pastor", "Gimong", "Amin"]
    t1_rows, t1_best = evaluate_cv(raw_texts, spk_labels, skf5, spk_order, build_classification_suite())
    t1_abl = run_ablation(
        raw_texts, norm_texts, spk_labels, skf5, spk_order,
        ["Word TF-IDF + LinearSVC", "Word+Char TF-IDF + LinearSVC", "Word+Char+LogLen + LinearSVC"],
    )

    # Task 2A: Grouped 5-Class Discourse
    tt_5_labels = [
        it["text_type"] if it["text_type"] in ("chant", "prayer", "exhortation", "preface") else "other_liturgical"
        for it in items
    ]
    tt_5_order = ["chant", "prayer", "exhortation", "preface", "other_liturgical"]
    t2a_rows, t2a_best = evaluate_cv(raw_texts, tt_5_labels, skf5, tt_5_order, build_classification_suite())
    t2a_abl = run_ablation(
        raw_texts, norm_texts, tt_5_labels, skf5, tt_5_order,
        ["Word TF-IDF + LinearSVC", "Word+Char TF-IDF + LinearSVC", "Word+Char+LogLen + LinearSVC"],
    )

    # Task 2B: Full 7-Class Discourse (LOOCV)
    tt_7_labels = [it["text_type"] for it in items]
    tt_7_order = ["chant", "prayer", "exhortation", "preface", "benediction", "hymn", "creed"]
    t2b_rows, t2b_best = evaluate_cv(raw_texts, tt_7_labels, loocv, tt_7_order, build_classification_suite())
    t2b_abl = run_ablation(
        raw_texts, norm_texts, tt_7_labels, loocv, tt_7_order,
        ["Word TF-IDF + LinearSVC", "Word+Char TF-IDF + LinearSVC", "Word+Char+LogLen + LinearSVC"],
    )

    # Task 3: Spoken vs Non-Spoken Filtering
    t3_res = run_task3_filtering(manifest_all, included_map)

    # Task 4: BPE Fertility & N-gram Perplexity
    t4_res = run_task4_bpe_and_lm(items)

    results = {
        "seed": SEED,
        "task1_speaker": {
            "models": t1_rows,
            "best_detail": t1_best,
            "normalization_ablation": t1_abl,
        },
        "task2a_discourse_5class": {
            "models": t2a_rows,
            "best_detail": t2a_best,
            "normalization_ablation": t2a_abl,
        },
        "task2b_discourse_7class_loocv": {
            "models": t2b_rows,
            "best_detail": t2b_best,
            "normalization_ablation": t2b_abl,
        },
        "task3_filtering": t3_res,
        "task4_bpe_and_lm": t4_res,
    }

    (EXP_DIR / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown_summary(results)
    generate_experiment_figures(results)

    print("=== DAYAW Baseline Experiments Complete ===")
    print("Task 1 Best :", t1_best["best_model"], f"Acc={t1_best['accuracy']}, Macro-F1={t1_best['macro_f1']}")
    print("Task 2A Best:", t2a_best["best_model"], f"Acc={t2a_best['accuracy']}, Macro-F1={t2a_best['macro_f1']}")
    print("Task 2B Best:", t2b_best["best_model"], f"Acc={t2b_best['accuracy']}, Macro-F1={t2b_best['macro_f1']}")
    print("Task 3 Incipit Best :", max(t3_res["incipit_only"], key=lambda r: r["macro_f1"]))
    print("Task 3 Full Best    :", max(t3_res["full_segment"], key=lambda r: r["macro_f1"]))
    print("Task 4 BPE & LMs    :", json.dumps(t4_res, indent=2))


if __name__ == "__main__":
    main()
