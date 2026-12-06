"""Phase 2 (Step 5): Linguistic and Morphological Analysis of DAYAW Corpus v1.0.

Reads frozen `corpus/release_v1/dayaw_corpus.jsonl` and `dayaw_manifest_all.csv`.
Outputs:
  - `analysis/linguistic_stats.json`
  - `analysis/tables/*.csv`
  - `analysis/figures/fig1..fig4.png` (300 DPI)
"""
from __future__ import annotations

import csv
import json
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats as scipy_stats

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from ilocano_utils import classify_token_orthography, normalize_archaic_ilocano

RELEASE_DIR = ROOT / "corpus" / "release_v1"
ANALYSIS_DIR = ROOT / "analysis"
TABLES_DIR = ANALYSIS_DIR / "tables"
FIGURES_DIR = ANALYSIS_DIR / "figures"

SERVICE_LABELS = {
    "SERVICE_1_MASS_NO_COMMUNION": "Service 1: Mass (No Communion)",
    "SERVICE_2_MASS_WITH_COMMUNION": "Service 2: Mass (With Communion)",
    "SERVICE_3_MORNING_MATINS": "Service 3: Morning (Matins)",
    "SERVICE_4_EVENING_VESPERS": "Service 4: Evening (Vespers)",
}


def compute_mattr(tokens_lower: List[str], window: int) -> float:
    """Compute Moving-Average Type-Token Ratio for a given window size."""
    n = len(tokens_lower)
    if n == 0:
        return 0.0
    if n <= window:
        return len(set(tokens_lower)) / n
    counts = Counter(tokens_lower[:window])
    ttrs = [len(counts) / window]
    for i in range(window, n):
        out_tok = tokens_lower[i - window]
        counts[out_tok] -= 1
        if counts[out_tok] == 0:
            del counts[out_tok]
        counts[tokens_lower[i]] += 1
        ttrs.append(len(counts) / window)
    return float(sum(ttrs) / len(ttrs))


def group_metrics(items: List[Dict[str, Any]], key: str, order: List[str] | None = None) -> List[Dict[str, Any]]:
    """Compute item, token, lexical diversity, and length statistics grouped by a field."""
    grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for it in items:
        grouped[it[key]].append(it)

    keys = order if order else sorted(grouped.keys(), key=lambda k: -sum(x["token_count"] for x in grouped[k]))
    total_tokens_all = sum(it["token_count"] for it in items)
    rows = []
    for k in keys:
        sub = grouped.get(k, [])
        toks_lower = [t.lower() for it in sub for t in it["tokens"]]
        lengths = [it["token_count"] for it in sub]
        n_tok = len(toks_lower)
        v = len(set(toks_lower))
        rows.append({
            key: k,
            "items": len(sub),
            "item_pct": round(100.0 * len(sub) / len(items), 2) if items else 0.0,
            "tokens": n_tok,
            "token_pct": round(100.0 * n_tok / total_tokens_all, 2) if total_tokens_all else 0.0,
            "vocab_v": v,
            "ttr": round(v / n_tok, 4) if n_tok else 0.0,
            "guiraud_rttr": round(v / math.sqrt(n_tok), 3) if n_tok else 0.0,
            "mean_len": round(statistics.mean(lengths), 2) if lengths else 0.0,
            "median_len": round(statistics.median(lengths), 2) if lengths else 0.0,
            "std_len": round(statistics.stdev(lengths), 2) if len(lengths) > 1 else 0.0,
            "min_len": min(lengths) if lengths else 0,
            "max_len": max(lengths) if lengths else 0,
        })
    return rows


def analyze_orthography(tokens_raw: List[str]) -> Dict[str, Any]:
    """Audit c/qu vs. modern k, phonological conditioning, and spelling doublets."""
    cat_tok_counts = Counter()
    cat_types: Dict[str, set] = defaultdict(set)
    doublet_groups: Dict[str, Counter] = defaultdict(Counter)

    # Track phonological context for native /k/ letter occurrences ('c' vs 'k')
    context_counts = {
        "k_before_front_ei": 0,
        "k_before_other_or_coda": 0,
        "c_before_front_ei_native": 0,
        "c_before_back_aou_cons_coda_native": 0,
    }
    qu_count = 0

    for tok in tokens_raw:
        low = tok.lower()
        if "q" in low:
            qu_count += 1
        cat = classify_token_orthography(tok)
        cat_tok_counts[cat] += 1
        cat_types[cat].add(low)

        norm_key = normalize_archaic_ilocano(low).replace("-", "")
        doublet_groups[norm_key][low] += 1

        if cat in ("archaic_c_qu_only", "modern_k_only", "both_native_c_and_k"):
            # Inspect every c/k position in native portion
            scan = low
            if low == "bendicionannaca":
                scan = "annaca"
            elif low == "macatrabajo":
                scan = "maca"
            for i, ch in enumerate(scan):
                nxt = scan[i + 1] if i + 1 < len(scan) else ""
                if ch == "k":
                    if nxt in ("e", "i"):
                        context_counts["k_before_front_ei"] += 1
                    else:
                        context_counts["k_before_other_or_coda"] += 1
                elif ch == "c":
                    if nxt in ("e", "i"):
                        context_counts["c_before_front_ei_native"] += 1
                    else:
                        context_counts["c_before_back_aou_cons_coda_native"] += 1

    # Extract genuine c/k or hyphen doublets sharing normalized root
    ck_doublets = []
    for root_form, form_counts in sorted(doublet_groups.items()):
        if len(form_counts) > 1:
            ck_doublets.append({
                "normalized_root": root_form,
                "variants": dict(form_counts.most_common()),
                "total_occurrences": sum(form_counts.values()),
            })
    ck_doublets.sort(key=lambda d: -d["total_occurrences"])

    # Compute overall c-to-k and front-vowel proportions
    total_native_velar_letters = sum(context_counts.values())
    front_total = context_counts["k_before_front_ei"] + context_counts["c_before_front_ei_native"]
    nonfront_total = (
        context_counts["k_before_other_or_coda"] + context_counts["c_before_back_aou_cons_coda_native"]
    )

    return {
        "qu_token_count": qu_count,
        "token_counts_by_category": dict(cat_tok_counts),
        "type_counts_by_category": {k: len(v) for k, v in cat_types.items()},
        "sample_types_by_category": {k: sorted(v)[:15] for k, v in cat_types.items()},
        "phonological_conditioning": {
            **context_counts,
            "total_native_velar_slots": total_native_velar_letters,
            "pct_k_before_ei": round(100.0 * context_counts["k_before_front_ei"] / front_total, 2) if front_total else 0.0,
            "pct_c_before_nonfront": round(
                100.0 * context_counts["c_before_back_aou_cons_coda_native"] / nonfront_total, 2
            ) if nonfront_total else 0.0,
        },
        "ck_and_hyphen_doublets": ck_doublets,
    }


def analyze_morphology_and_clitics(tokens_raw: List[str], items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze apostrophe contractions, hyphens, reduplication, word length, and affixes."""
    # 1. Apostrophe contractions by position
    clitics = Counter()
    clitic_positions = Counter()
    for tok in tokens_raw:
        if "'" in tok:
            low = tok.lower()
            clitics[low] += 1
            if low.startswith("'"):
                clitic_positions["proclitic_leading"] += 1
            elif low.endswith("'"):
                clitic_positions["enclitic_trailing"] += 1
            else:
                clitic_positions["internal_fusion"] += 1

    clitic_inventory = [
        {
            "form": form,
            "count": cnt,
            "position": "leading" if form.startswith("'") else ("trailing" if form.endswith("'") else "internal"),
        }
        for form, cnt in clitics.most_common()
    ]

    # 2. Hyphenated tokens
    hyphen_tokens = Counter(t.lower() for t in tokens_raw if "-" in t)
    hyphen_glottal_redup = []
    hyphen_compound_affix = []
    for form, cnt in hyphen_tokens.most_common():
        parts = form.split("-")
        # Heuristic + known check: compounds/proper/affix vs glottal/reduplication
        if form in ("jesu-cristo", "mannacabalin-amin", "awanan-tubeng", "awanan-tulaw",
                    "na-cristianoan", "na-diosan", "na-amaan", "na-espirituan", "ken-ca", "i-ta"):
            hyphen_compound_affix.append({"form": form, "count": cnt})
        else:
            hyphen_glottal_redup.append({"form": form, "count": cnt})

    # 3. Unhyphenated CV/CVC reduplications (e.g., basbasol, puspuso, carcararuami, pudpudno)
    redup_pattern = re.compile(r"([a-z]{2,3})\1", re.I)
    unhyphen_redup = Counter()
    for tok in tokens_raw:
        low = tok.lower()
        if "-" in low:
            continue
        # Match adjacent CVC/CV stem reduplications known in Ilocano morphology (exclude false hits like 'maicari')
        if redup_pattern.search(low) and any(
            sub in low for sub in (
                "basbas", "puspu", "carcar", "tattao", "pudpud", "dayday", "bugbug",
                "maymay", "sasant", "langlang", "buybuy", "bungbung", "taltal", "bagbag",
                "panpan", "annac", "cabcab", "banban", "sabsab", "rigrig", "daddum",
                "canay", "cancan", "cuncun", "sicsic", "silil", "didios", "agpagpag",
                "cantaan", "daldal", "padpad", "benbend", "dawdaw", "sagsag", "babal",
                "balbal", "bigbig", "lablab", "dungdung", "cacaas", "macaay",
                "nacac", "tumut", "dumt", "agtult", "aglagl", "agragr", "lumawl",
                "masaks", "nasaks", "agsags", "maicasc", "naincac", "aglapl", "panagpap",
                "sangsang", "pangpang", "liwliwa", "dungdung",
            )
        ):
            unhyphen_redup[low] += 1

    # 4. Word character-length distribution (excluding punctuation/apostrophe or raw chars? Use alpha+hyphen length)
    char_lengths = [len(re.sub(r"'", "", t)) for t in tokens_raw]
    ge_10 = sum(1 for L in char_lengths if L >= 10)
    ge_12 = sum(1 for L in char_lengths if L >= 12)
    ge_15 = sum(1 for L in char_lengths if L >= 15)

    unique_words = sorted({(t.lower(), len(re.sub(r"'", "", t))) for t in tokens_raw}, key=lambda x: (-x[1], x[0]))
    longest_words = []
    for w, L in unique_words[:15]:
        src_item = next(it["item_id"] for it in items if any(tk.lower() == w for tk in it["tokens"]))
        cnt = sum(1 for tk in tokens_raw if tk.lower() == w)
        longest_words.append({"word": w, "char_len": L, "count": cnt, "sample_item_id": src_item})

    # 5. High-frequency agglutinative prefixes & pronominal/enclitic suffixes (counts across tokens)
    affix_patterns = {
        "prefix_panag_pannaca": (r"^pan(ag|naca|naka|ang)[a-z]{3,}", set()),
        "prefix_na_ma_verbal": (r"^(na|ma|nag|mag|mang|man)[a-z]{4,}", {"nagan", "naganmo", "naganna", "naganmi", "nakem", "manen", "maria"}),
        "prefix_ag_verbal": (r"^ag[a-z]{3,}", {"agraman"}),
        "suffix_cayo_kayo_2pl": (r"(cayo|kayo|(?<!ta)yo)$", set()),
        "suffix_tayo_1pl_incl": (r"(tayo|tay')$", set()),
        "suffix_cami_kami_1pl_excl": (r"(cami|kami|cam|cam'|(?<!a)mi)$", {"ami", "amin", "arimi", "dagiti", "iti"}),
        "suffix_daca_naca_2sg_obj": (r"(daca|daka|naca|naka)$", set()),
    }
    affix_counts = {}
    for name, (pat, excl_set) in affix_patterns.items():
        rx = re.compile(pat)
        matched = [t.lower() for t in tokens_raw if rx.search(t.lower()) and t.lower() not in excl_set]
        affix_counts[name] = {
            "token_count": len(matched),
            "type_count": len(set(matched)),
            "examples": [w for w, _ in Counter(matched).most_common(6)],
        }

    return {
        "clitic_token_count": sum(clitics.values()),
        "clitic_unique_forms": len(clitics),
        "clitic_positions": dict(clitic_positions),
        "clitic_inventory": clitic_inventory,
        "hyphen_token_count": sum(hyphen_tokens.values()),
        "hyphen_unique_forms": len(hyphen_tokens),
        "hyphen_glottal_or_redup": hyphen_glottal_redup,
        "hyphen_compound_or_affix": hyphen_compound_affix,
        "unhyphenated_redup_tokens": sum(unhyphen_redup.values()),
        "unhyphenated_redup_types": len(unhyphen_redup),
        "unhyphenated_redup_top": [{"form": k, "count": v} for k, v in unhyphen_redup.most_common(20)],
        "word_length_stats": {
            "mean": round(statistics.mean(char_lengths), 2),
            "median": round(statistics.median(char_lengths), 2),
            "std": round(statistics.stdev(char_lengths), 2),
            "max": max(char_lengths),
            "pct_ge_10_chars": round(100.0 * ge_10 / len(char_lengths), 2),
            "count_ge_10_chars": ge_10,
            "pct_ge_12_chars": round(100.0 * ge_12 / len(char_lengths), 2),
            "count_ge_12_chars": ge_12,
            "count_ge_15_chars": ge_15,
            "length_histogram": dict(sorted(Counter(char_lengths).items())),
        },
        "longest_words": longest_words,
        "affix_counts": affix_counts,
    }


def analyze_cross_service_overlap(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Measure vocabulary Jaccard and shared liturgical formulas across service pairs."""
    by_svc_vocab: Dict[str, set] = defaultdict(set)
    by_svc_items: Dict[str, set] = defaultdict(set)
    for it in items:
        s = it["service"]
        for t in it["tokens"]:
            by_svc_vocab[s].add(t.lower())
        norm_item = re.sub(r"[^a-z]+", " ", it["raw_text"].lower()).strip()
        by_svc_items[s].add(norm_item)

    def pair_overlap(s1: str, s2: str) -> Dict[str, Any]:
        v1, v2 = by_svc_vocab[s1], by_svc_vocab[s2]
        i1, i2 = by_svc_items[s1], by_svc_items[s2]
        v_inter = v1 & v2
        v_union = v1 | v2
        i_inter = i1 & i2
        return {
            "vocab_1": len(v1),
            "vocab_2": len(v2),
            "shared_vocab": len(v_inter),
            "vocab_jaccard": round(len(v_inter) / len(v_union), 4) if v_union else 0.0,
            "unique_items_1": len(i1),
            "unique_items_2": len(i2),
            "exact_shared_items": len(i_inter),
        }

    return {
        "mass_no_comm_vs_with_comm": pair_overlap(
            "SERVICE_1_MASS_NO_COMMUNION", "SERVICE_2_MASS_WITH_COMMUNION"
        ),
        "morning_vs_evening": pair_overlap(
            "SERVICE_3_MORNING_MATINS", "SERVICE_4_EVENING_VESPERS"
        ),
    }


def save_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    if not rows:
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def generate_figures(stats: Dict[str, Any], items: List[Dict[str, Any]], tokens_raw: List[str]) -> None:
    """Create 4 clean 300-DPI figures for Section V."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })

    # ---- Fig 1: Corpus distribution by text_type (panel a) and speaker (panel b) ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), gridspec_kw={"width_ratios": [1.35, 1.0]})
    tt_rows = stats["by_text_type_included"]
    tt_names = [r["text_type"].capitalize() for r in tt_rows][::-1]
    tt_toks = [r["tokens"] for r in tt_rows][::-1]
    tt_items = [r["items"] for r in tt_rows][::-1]
    y_pos = np.arange(len(tt_names))
    bars1 = ax1.barh(y_pos, tt_toks, color="#2C5F8A", height=0.62)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(tt_names)
    ax1.set_xlabel("Linguistic Tokens")
    ax1.set_title("(a) Distribution by Functional Text Type (n = 137)")
    ax1.set_xlim(0, max(tt_toks) * 1.32)
    for bar, tok, n_it in zip(bars1, tt_toks, tt_items):
        pct = 100.0 * tok / stats["core"]["total_tokens"]
        ax1.text(tok + 30, bar.get_y() + bar.get_height() / 2, f"{tok:,} ({pct:.1f}%, {n_it} items)",
                 va="center", fontsize=8.8)

    spk_rows = stats["by_speaker"]
    spk_names = [r["speaker"] for r in spk_rows]
    spk_toks = [r["tokens"] for r in spk_rows]
    spk_items = [r["items"] for r in spk_rows]
    colors_spk = ["#1F4E78", "#4B8BBE", "#D9822B"]
    x_pos = np.arange(len(spk_names))
    bars2 = ax2.bar(x_pos, spk_toks, color=colors_spk, width=0.52)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(spk_names)
    ax2.set_ylabel("Linguistic Tokens")
    ax2.set_title("(b) Distribution by Liturgical Speaker")
    ax2.set_ylim(0, max(spk_toks) * 1.22)
    for bar, tok, n_it in zip(bars2, spk_toks, spk_items):
        pct = 100.0 * tok / stats["core"]["total_tokens"]
        ax2.text(bar.get_x() + bar.get_width() / 2, tok + 55, f"{tok:,}\n({pct:.1f}%, {n_it} items)",
                 ha="center", va="bottom", fontsize=8.8)

    fig.tight_layout(pad=2.0)
    fig.savefig(FIGURES_DIR / "fig1_corpus_distribution.png", dpi=300)
    plt.close(fig)

    # ---- Fig 2: Service comparison + Item length distribution by text_type ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8))
    svc_rows = stats["by_service"]
    svc_short = ["S1: Mass\n(No Comm.)", "S2: Mass\n(With Comm.)", "S3: Morning\n(Matins)", "S4: Evening\n(Vespers)"]
    svc_toks = [r["tokens"] for r in svc_rows]
    svc_items = [r["items"] for r in svc_rows]
    x_s = np.arange(len(svc_short))
    bars = ax1.bar(x_s, svc_toks, color=["#3B7A57", "#2C5F8A", "#C47D2C", "#7A4B8A"], width=0.55)
    ax1.set_xticks(x_s)
    ax1.set_xticklabels(svc_short, fontsize=9)
    ax1.set_ylabel("Linguistic Tokens")
    ax1.set_title("(a) Tokens & Items Across Liturgical Services")
    ax1.set_ylim(0, max(svc_toks) * 1.22)
    for bar, tok, n_it in zip(bars, svc_toks, svc_items):
        pct = 100.0 * tok / stats["core"]["total_tokens"]
        ax1.text(bar.get_x() + bar.get_width() / 2, tok + 35, f"{tok:,}\n({pct:.1f}%, {n_it} items)",
                 ha="center", va="bottom", fontsize=8.5)

    # Boxplot of item lengths (log scale) by text_type
    order_tt = [r["text_type"] for r in stats["by_text_type_included"]]
    len_groups = [[it["token_count"] for it in items if it["text_type"] == tt] for tt in order_tt]
    bp = ax2.boxplot(len_groups, orientation="vertical", patch_artist=True, tick_labels=[t.capitalize() for t in order_tt])
    for patch in bp["boxes"]:
        patch.set_facecolor("#A6C4DF")
        patch.set_edgecolor("#1F4E78")
    for med in bp["medians"]:
        med.set_color("#B22222")
        med.set_linewidth(1.8)
    ax2.set_yscale("log")
    ax2.set_ylabel("Tokens per Item (log scale)")
    ax2.set_title("(b) Segment Length Distribution by Text Type")
    ax2.tick_params(axis="x", rotation=22)

    fig.tight_layout(pad=2.0)
    fig.savefig(FIGURES_DIR / "fig2_service_and_length.png", dpi=300)
    plt.close(fig)

    # ---- Fig 3: Orthography c/qu vs k + Word character-length histogram ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.7))
    ortho = stats["orthography"]["token_counts_by_category"]
    cat_labels = [
        ("archaic_c_qu_only", "Archaic c only\n(native)", "#B84A39"),
        ("modern_k_only", "Modern k only\n(native)", "#2E7D32"),
        ("both_native_c_and_k", "Mixed c + k\n(hybrid token)", "#E69F00"),
        ("loan_only", "Spanish / Eccl.\nLoans", "#6C757D"),
        ("neutral", "Neutral\n(no c/q/k)", "#5B8DB8"),
    ]
    vals = [ortho.get(k, 0) for k, _, _ in cat_labels]
    labs = [lbl for _, lbl, _ in cat_labels]
    cols = [col for _, _, col in cat_labels]
    x_o = np.arange(len(vals))
    bars_o = ax1.bar(x_o, vals, color=cols, width=0.58)
    ax1.set_xticks(x_o)
    ax1.set_xticklabels(labs, fontsize=8.5)
    ax1.set_ylabel("Token Count")
    ax1.set_title("(a) Transitional Orthography Profile (N = 4,211)")
    ax1.set_ylim(0, max(vals) * 1.18)
    for bar, v in zip(bars_o, vals):
        pct = 100.0 * v / stats["core"]["total_tokens"]
        ax1.text(bar.get_x() + bar.get_width() / 2, v + 45, f"{v:,}\n({pct:.1f}%)",
                 ha="center", va="bottom", fontsize=8.3)

    char_lens = [len(re.sub(r"'", "", t)) for t in tokens_raw]
    max_l = max(char_lens)
    bins = np.arange(1, max_l + 2) - 0.5
    counts_l, edges_l, patches_l = ax2.hist(char_lens, bins=bins, edgecolor="white", linewidth=0.6)
    for patch, left in zip(patches_l, edges_l[:-1]):
        patch.set_facecolor("#B84A39" if left >= 9.5 else "#2C5F8A")
    ax2.axvline(9.5, color="#B84A39", linestyle="--", linewidth=1.2)
    pct_ge10 = stats["morphology"]["word_length_stats"]["pct_ge_10_chars"]
    ax2.text(10.1, max(counts_l) * 0.85, f"Agglutinative tail\n(>=10 chars): {pct_ge10:.1f}%",
             color="#96281B", fontsize=9, fontweight="bold")
    ax2.set_xlabel("Word Length (Characters, excl. apostrophes)")
    ax2.set_ylabel("Token Frequency")
    ax2.set_title("(b) Word Character-Length Distribution")

    fig.tight_layout(pad=2.0)
    fig.savefig(FIGURES_DIR / "fig3_orthography_morphology.png", dpi=300)
    plt.close(fig)

    # ---- Fig 4: Top-20 tokens + Zipf log-log rank-frequency curve ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.9))
    top20 = stats["top_25_tokens"][:20][::-1]
    words20 = [r["token"] for r in top20]
    freq20 = [r["count"] for r in top20]
    y20 = np.arange(len(words20))
    bars_w = ax1.barh(y20, freq20, color="#2C5F8A", height=0.68)
    ax1.set_yticks(y20)
    ax1.set_yticklabels(words20, fontsize=8.5)
    ax1.set_xlabel("Frequency")
    ax1.set_title("(a) Top 20 Most Frequent Tokens")
    ax1.set_xlim(0, max(freq20) * 1.18)
    for bar, fq in zip(bars_w, freq20):
        ax1.text(fq + 4, bar.get_y() + bar.get_height() / 2, str(fq), va="center", fontsize=8)

    # Zipf log-log curve
    zipf = stats["zipf"]
    ranks = np.array(zipf["ranks"])
    freqs = np.array(zipf["freqs"])
    ax2.loglog(ranks, freqs, "o", markersize=3.2, alpha=0.75, color="#2C5F8A", label="Observed types (V=905)")
    fit_y = np.exp(zipf["intercept"]) * (ranks ** zipf["slope"])
    ax2.loglog(ranks, fit_y, "-", color="#B84A39", linewidth=1.8,
               label=f"OLS Fit: slope={zipf['slope']:.3f}, R²={zipf['r_squared']:.3f}")
    ax2.set_xlabel("Frequency Rank (log scale)")
    ax2.set_ylabel("Token Frequency (log scale)")
    ax2.set_title("(b) Zipf Rank-Frequency Distribution")
    ax2.legend(frameon=False, fontsize=9)

    fig.tight_layout(pad=2.0)
    fig.savefig(FIGURES_DIR / "fig4_zipf_and_top_words.png", dpi=300)
    plt.close(fig)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    items = [json.loads(line) for line in (RELEASE_DIR / "dayaw_corpus.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    with open(RELEASE_DIR / "dayaw_manifest_all.csv", encoding="utf-8") as f:
        manifest_all = list(csv.DictReader(f))

    tokens_raw = [t for it in items for t in it["tokens"]]
    tokens_lower = [t.lower() for t in tokens_raw]
    tokens_norm_lower = [normalize_archaic_ilocano(t).lower() for t in tokens_raw]

    n_tokens = len(tokens_lower)
    freq_lower = Counter(tokens_lower)
    vocab_v = len(freq_lower)
    hapax = sum(1 for _, c in freq_lower.items() if c == 1)
    vocab_norm = len(set(tokens_norm_lower))
    hapax_norm = sum(1 for _, c in Counter(tokens_norm_lower).items() if c == 1)

    item_lengths = [it["token_count"] for it in items]
    excluded_rows = [r for r in manifest_all if r["included"] == "N"]
    excluded_counts = Counter(r["text_type"] for r in excluded_rows)

    # Zipf log-log fit
    sorted_freqs = [c for _, c in freq_lower.most_common()]
    ranks = np.arange(1, len(sorted_freqs) + 1, dtype=float)
    freqs_arr = np.array(sorted_freqs, dtype=float)
    reg = scipy_stats.linregress(np.log(ranks), np.log(freqs_arr))

    by_service = group_metrics(items, "service", list(SERVICE_LABELS.keys()))
    by_speaker = group_metrics(items, "speaker", ["Pastor", "Gimong", "Amin"])
    by_text_type_inc = group_metrics(
        items, "text_type", ["chant", "prayer", "exhortation", "preface", "benediction", "hymn", "creed"]
    )
    by_text_type_excl = [
        {
            "text_type": tt,
            "items": excluded_counts[tt],
            "pct_of_all_manifest": round(100.0 * excluded_counts[tt] / len(manifest_all), 2),
        }
        for tt in ["header", "rubric", "pointer"]
    ]

    ortho = analyze_orthography(tokens_raw)
    morph = analyze_morphology_and_clitics(tokens_raw, items)
    overlap = analyze_cross_service_overlap(items)

    top_25 = [
        {"rank": idx, "token": tok, "count": cnt, "pct": round(100.0 * cnt / n_tokens, 2)}
        for idx, (tok, cnt) in enumerate(freq_lower.most_common(25), start=1)
    ]

    stats_payload: Dict[str, Any] = {
        "core": {
            "total_manifest_items": len(manifest_all),
            "included_items": len(items),
            "excluded_items": len(excluded_rows),
            "excluded_pct": round(100.0 * len(excluded_rows) / len(manifest_all), 2),
            "total_whitespace_words": sum(it["raw_whitespace_words"] for it in items),
            "stanza_markers_stripped": sum(it["stanza_markers_stripped"] for it in items),
            "total_tokens": n_tokens,
            "vocab_v": vocab_v,
            "vocab_v_normalized": vocab_norm,
            "vocab_reduction_pct": round(100.0 * (vocab_v - vocab_norm) / vocab_v, 2),
            "raw_ttr": round(vocab_v / n_tokens, 4),
            "guiraud_rttr": round(vocab_v / math.sqrt(n_tokens), 3),
            "mattr_50": round(compute_mattr(tokens_lower, 50), 4),
            "mattr_100": round(compute_mattr(tokens_lower, 100), 4),
            "hapax_legomena": hapax,
            "hapax_pct_of_vocab": round(100.0 * hapax / vocab_v, 2),
            "hapax_normalized": hapax_norm,
            "item_len_mean": round(statistics.mean(item_lengths), 2),
            "item_len_median": round(statistics.median(item_lengths), 2),
            "item_len_std": round(statistics.stdev(item_lengths), 2),
            "item_len_min": min(item_lengths),
            "item_len_max": max(item_lengths),
        },
        "by_service": by_service,
        "by_speaker": by_speaker,
        "by_text_type_included": by_text_type_inc,
        "by_text_type_excluded": by_text_type_excl,
        "orthography": ortho,
        "morphology": morph,
        "cross_service_overlap": overlap,
        "top_25_tokens": top_25,
        "zipf": {
            "slope": round(float(reg.slope), 4),
            "intercept": round(float(reg.intercept), 4),
            "r_squared": round(float(reg.rvalue ** 2), 4),
            "ranks": ranks.astype(int).tolist(),
            "freqs": freqs_arr.astype(int).tolist(),
        },
    }

    # Save JSON (without giant rank/freq arrays duplicated in tables, keep ranks/freqs in zipf)
    (ANALYSIS_DIR / "linguistic_stats.json").write_text(
        json.dumps(stats_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Save CSV summary tables
    save_csv(TABLES_DIR / "service_summary.csv", by_service)
    save_csv(TABLES_DIR / "speaker_summary.csv", by_speaker)
    save_csv(TABLES_DIR / "text_type_summary.csv", by_text_type_inc)
    save_csv(TABLES_DIR / "top_25_tokens.csv", top_25)
    save_csv(TABLES_DIR / "clitic_inventory.csv", morph["clitic_inventory"])
    save_csv(TABLES_DIR / "longest_words.csv", morph["longest_words"])
    ortho_rows = [
        {
            "category": k,
            "tokens": ortho["token_counts_by_category"].get(k, 0),
            "token_pct": round(100.0 * ortho["token_counts_by_category"].get(k, 0) / n_tokens, 2),
            "types": ortho["type_counts_by_category"].get(k, 0),
        }
        for k in ("archaic_c_qu_only", "modern_k_only", "both_native_c_and_k", "loan_only", "neutral")
    ]
    save_csv(TABLES_DIR / "orthography_summary.csv", ortho_rows)

    generate_figures(stats_payload, items, tokens_raw)

    print("=== DAYAW Linguistic Analysis Complete ===")
    print("Core:", json.dumps(stats_payload["core"], indent=2))
    print("Phonological conditioning:", json.dumps(ortho["phonological_conditioning"], indent=2))
    print("Doublets found:", len(ortho["ck_and_hyphen_doublets"]), "-> top 8:", ortho["ck_and_hyphen_doublets"][:8])
    print("Clitics:", morph["clitic_token_count"], "tokens across", morph["clitic_unique_forms"], "forms")
    print("Word >=10 chars:", f"{morph['word_length_stats']['count_ge_10_chars']} ({morph['word_length_stats']['pct_ge_10_chars']}%)")


if __name__ == "__main__":
    main()
