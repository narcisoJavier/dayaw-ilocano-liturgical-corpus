# DAYAW: Annotated Ilocano Liturgical Corpus (v1.0)

[![License: MIT](https://img.shields.io/badge/Code_License-MIT-blue.svg)](LICENSE)
[![Data License: CC BY-NC 4.0](https://img.shields.io/badge/Metadata_&_Docs-CC_BY--NC_4.0-lightgrey.svg)](DATA_STATEMENT.md)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](requirements.txt)

**DAYAW: From Liturgical Text to Linguistic Data — Constructing an Annotated Ilocano Religious Corpus for Liturgical NLP**

**Authors (Team 2, Saint Louis University — School of Accountancy, Management, Computing and Information Studies, AY 2026–2027):**  
Michael Justine Baladad · Aaron Miguel Cardenas · Gian Marc Domalanta · Narciso III Javier · Brent Menos · Kirk Cejay Sanchez  
*Submitted to: Sir Dalos Miguel*

---

## Overview

Ilocano (Ilokano) is the third most spoken language in the Philippines with more than **9 million** native speakers, yet it remains severely under-resourced in Natural Language Processing (NLP). **DAYAW** (*"Honor"* or *"Praise"*) is an annotated corpus of formal mid-20th-century Ilocano compiled from pages **3–37** (*Urnos ti Panagdaydayaw*, "Orders of Worship") of *Ti Himnario Luterano* (1994 reprint, Manila).

Following our **responsible-release policy** under Philippine Fair Use (RA 8293, Section 185), this public repository distributes:
- The complete **239-item relational manifest (incipits only)** in CSV and Excel formats (`data/`)
- Detailed **annotation guidelines**, **five-rule tokenization specification**, and **Data Statement**
- Full **linguistic/morphological audit outputs**, **baseline experiment outputs**, **6 publication figures**, **Appendices (A–E)**, and **reproducible Python scripts**

> **Note on Copyright & Full Text:** Full-text hymnal translations and raw page photographs are intentionally omitted from this public repository so the release never substitutes for the printed book. See [DATA_STATEMENT.md](DATA_STATEMENT.md) for full details.

---

## Corpus Summary (DAYAW v1.0)

| Metric | Value | Notes |
| :--- | :--- | :--- |
| **Total Manifest Entries** | **239** | Pages 3–37 across 4 complete Lutheran worship services |
| **Included Spoken Items (`Y`)** | **137** (57.32%) | 64 `Pastor`, 60 `Gimong` (Congregation), 13 `Amin` (Unison) |
| **Excluded Structural Items (`N`)** | **102** (42.68%) | 49 `header`, 47 `rubric`, 6 `pointer` |
| **Spoken Tokens / Raw Words** | **4,211** / 4,242 | 31 hymn stanza numerals stripped before counting |
| **Vocabulary Size ($V$) / Hapax** | **905** / 514 (56.80%) | `MATTR-50 = 0.6983`; Zipf `R² = 0.9580` |
| **Transitional `c`/`k` Rule** | **100.0%** `k` before `e`/`i` · **98.76%** `c` elsewhere | `0` residual `qu` forms; `17` mixed `k`+`c` hybrid wordforms (`82` tokens) |
| **Clitics & Long Affixed Words** | **52** apostrophe clitics · **12.56%** ≥ 10 chars | Longest words reach 19 chars (`pannacaiparangarang`, `pannacaisalacantayo`) |

<p align="center">
  <img src="analysis/figures/fig1_corpus_distribution.png" alt="Corpus distribution by text type and speaker" width="85%"/>
</p>

<p align="center">
  <img src="analysis/figures/fig3_orthography_morphology.png" alt="Transitional orthography and word length distribution" width="85%"/>
</p>

---

## Baseline NLP Results (`SEED = 42`)

All supervised models use TF-IDF features (`word 1–2g` and/or `char_wb 3–5g`) evaluated with out-of-fold cross-validation (`scripts/run_baseline_experiments.py`):

| Task | Protocol | Best Model | Accuracy | Macro-F1 |
| :--- | :--- | :--- | :---: | :---: |
| **Test 1: Speaker Attribution** (`Pastor`, `Gimong`, `Amin`) | 5-Fold Stratified CV (`n=137`) | `Char-wb (3–5g) TF-IDF + LinearSVC` | **85.40%** | **0.7830** |
| **Test 2A: 5-Group Text Type** (`chant`, `prayer`, `exhortation`, `preface`, `other`) | 5-Fold Stratified CV (`n=137`) | `Char-wb (3–5g) TF-IDF + LinearSVC` | **91.24%** | **0.8415** |
| **Test 2B: 7-Group Text Type** (all 7 classes) | Leave-One-Out CV (`n=137`) | `Char-wb (3–5g) TF-IDF + LinearSVC` | **94.89%** | **0.8773** |
| **Test 3: Spoken vs. Non-Spoken Filter** (`Incipit-Only`) | 5-Fold Stratified CV (`n=239`) | `Surface+Char TF-IDF + LinearSVC` | **99.58%** | **0.9957** |
| **Test 3: Spoken vs. Non-Spoken Filter** (`Full-Segment`) | 5-Fold Stratified CV (`n=239`) | `Surface+Char TF-IDF + LinearSVC` | **100.00%** | **1.0000** |

Normalizing native `c` → `k` leaves `Char-wb + LinearSVC` Macro-F1 unchanged (`0.0000` delta on Speaker Attribution and 7-class Text Type), confirming that verbatim diplomatic spelling does not penalize in-domain linear classifiers.

<p align="center">
  <img src="experiments/figures/fig5_classification_baselines.png" alt="Baseline classification benchmarks" width="85%"/>
</p>

---

## Repository Structure

```text
dayaw-ilocano-liturgical-corpus/
├── README.md
├── LICENSE                          # MIT License (code/scripts)
├── CITATION.cff                     # Citation metadata
├── DATA_STATEMENT.md                # Provenance, register, and Fair Use statement
├── ANNOTATION_GUIDELINES.md         # Taxonomy, speaker rules, and 5 tokenization rules
├── requirements.txt
├── data/
│   ├── dayaw_manifest_public.csv    # 239-row manifest (incipits <= 8 words; no full text)
│   ├── dayaw_manifest_public.xlsx   # Formatted workbook (Public_Manifest + Tokenization_Rules)
│   └── metadata_pp03_37_public.jsonl# Page-level word/character counts (pp. 3–37)
├── scripts/
│   ├── ilocano_utils.py             # 5-rule tokenizer, orthography classifier, c->k normalizer
│   ├── build_dayaw_corpus.py        # Local full-corpus builder & validator (requires local scans/texts)
│   ├── analyze_dayaw_corpus.py      # Linguistic/morphological stats & Figures 1–4
│   ├── run_baseline_experiments.py  # Classification & normalization baselines & Figures 5–6
│   └── export_public_release.py     # Generates incipit-only public metadata in data/
├── analysis/
│   ├── linguistic_stats.json        # Complete Section IV-A verified statistics
│   ├── tables/                      # CSV summary tables (service, speaker, text_type, clitics, etc.)
│   └── figures/                     # fig1..fig4 (300 DPI PNGs)
├── experiments/
│   ├── results.json                 # Complete Section V benchmark metrics & confusion matrices
│   ├── summary_tables.md            # Markdown summary tables
│   └── figures/                     # fig5..fig6 (300 DPI PNGs)
└── paper/
    └── DAYAW_Appendices.md          # Complete Appendices (A–E)
```

---

## Reproducing Locally

```bash
pip install -r requirements.txt

# Note: build_dayaw_corpus.py, analyze_dayaw_corpus.py, and run_baseline_experiments.py
# expect the private local `corpus/` files (withheld from public release for Fair Use).
# Public users can directly inspect `data/`, `analysis/`, `experiments/`, and `scripts/ilocano_utils.py`.
python -c "from scripts.ilocano_utils import tokenize_ilocano, normalize_text_archaic; print(tokenize_ilocano(\"1. Talna't daga, cadacami!\"))"
```

---

## Citation

If you use the DAYAW manifest, tokenization rules, or benchmark code, please cite:

```bibtex
@misc{baladad2026dayaw,
  title        = {DAYAW: From Liturgical Text to Linguistic Data -- Constructing an Annotated Ilocano Religious Corpus for Liturgical NLP},
  author       = {Baladad, Michael Justine and Cardenas, Aaron Miguel and Domalanta, Gian Marc and Javier, Narciso III and Menos, Brent and Sanchez, Kirk Cejay},
  year         = {2026},
  institution  = {Saint Louis University},
  howpublished = {\url{https://github.com/narcisoJavier/dayaw-ilocano-liturgical-corpus}}
}
```
