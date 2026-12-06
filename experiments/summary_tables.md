# DAYAW Baseline Experiments Summary

## Task 1: Speaker Attribution (5-fold Stratified CV, N=137)

| model | accuracy | macro_f1 | weighted_f1 |
| --- | --- | --- | --- |
| Majority Baseline | 0.4672 | 0.2123 | 0.2975 |
| Word TF-IDF + MultinomialNB | 0.8102 | 0.6104 | 0.7812 |
| Word TF-IDF + LogReg | 0.8467 | 0.7698 | 0.8409 |
| Word TF-IDF + LinearSVC | 0.854 | 0.7827 | 0.8481 |
| Char-wb (3-5g) TF-IDF + LinearSVC | 0.854 | 0.783 | 0.8483 |
| Word+Char TF-IDF + LinearSVC | 0.854 | 0.783 | 0.8483 |
| Word+Char+LogLen + LinearSVC | 0.8248 | 0.7544 | 0.8199 |

## Task 1: Orthographic Normalization Ablation

| model | raw_accuracy | norm_accuracy | delta_accuracy | raw_macro_f1 | norm_macro_f1 | delta_macro_f1 |
| --- | --- | --- | --- | --- | --- | --- |
| Word TF-IDF + LinearSVC | 0.854 | 0.854 | 0.0 | 0.7827 | 0.7827 | 0.0 |
| Word+Char TF-IDF + LinearSVC | 0.854 | 0.854 | 0.0 | 0.783 | 0.783 | 0.0 |
| Word+Char+LogLen + LinearSVC | 0.8248 | 0.8248 | 0.0 | 0.7544 | 0.7544 | 0.0 |

## Task 2A: Grouped 5-Class Text Type (5-fold Stratified CV, N=137)

| model | accuracy | macro_f1 | weighted_f1 |
| --- | --- | --- | --- |
| Majority Baseline | 0.6058 | 0.1509 | 0.4571 |
| Word TF-IDF + MultinomialNB | 0.708 | 0.3682 | 0.6191 |
| Word TF-IDF + LogReg | 0.8613 | 0.7741 | 0.8596 |
| Word TF-IDF + LinearSVC | 0.8832 | 0.7973 | 0.8776 |
| Char-wb (3-5g) TF-IDF + LinearSVC | 0.9124 | 0.8415 | 0.9067 |
| Word+Char TF-IDF + LinearSVC | 0.8978 | 0.8125 | 0.8918 |
| Word+Char+LogLen + LinearSVC | 0.8905 | 0.7928 | 0.8858 |

## Task 2A: Orthographic Normalization Ablation

| model | raw_accuracy | norm_accuracy | delta_accuracy | raw_macro_f1 | norm_macro_f1 | delta_macro_f1 |
| --- | --- | --- | --- | --- | --- | --- |
| Word TF-IDF + LinearSVC | 0.8832 | 0.8832 | 0.0 | 0.7973 | 0.7973 | 0.0 |
| Word+Char TF-IDF + LinearSVC | 0.8978 | 0.8978 | 0.0 | 0.8125 | 0.8125 | 0.0 |
| Word+Char+LogLen + LinearSVC | 0.8905 | 0.8978 | 0.0073 | 0.7928 | 0.8138 | 0.021 |

## Task 2B: Full 7-Class Text Type (Leave-One-Out CV, N=137)

| model | accuracy | macro_f1 | weighted_f1 |
| --- | --- | --- | --- |
| Majority Baseline | 0.6058 | 0.1078 | 0.4571 |
| Word TF-IDF + MultinomialNB | 0.7226 | 0.2749 | 0.6337 |
| Word TF-IDF + LogReg | 0.8686 | 0.8073 | 0.8728 |
| Word TF-IDF + LinearSVC | 0.8978 | 0.8389 | 0.8928 |
| Char-wb (3-5g) TF-IDF + LinearSVC | 0.9489 | 0.8773 | 0.9464 |
| Word+Char TF-IDF + LinearSVC | 0.9489 | 0.876 | 0.9441 |
| Word+Char+LogLen + LinearSVC | 0.9489 | 0.8734 | 0.9444 |

## Task 3: Spoken vs. Non-Spoken Filtering (Incipit-Only, N=239)

| model | accuracy | macro_f1 | y_precision | y_recall | y_f1 |
| --- | --- | --- | --- | --- | --- |
| Majority Baseline | 0.5732 | 0.3644 | 0.5732 | 1.0 | 0.7287 |
| Word TF-IDF + LogReg | 0.9749 | 0.9744 | 0.9852 | 0.9708 | 0.9779 |
| Char-wb (3-5g) TF-IDF + LinearSVC | 0.9833 | 0.9829 | 0.9854 | 0.9854 | 0.9854 |
| Surface+Char TF-IDF + LinearSVC | 0.9958 | 0.9957 | 0.9928 | 1.0 | 0.9964 |

## Task 3: Spoken vs. Non-Spoken Filtering (Full-Segment, N=239)

| model | accuracy | macro_f1 | y_precision | y_recall | y_f1 |
| --- | --- | --- | --- | --- | --- |
| Majority Baseline | 0.5732 | 0.3644 | 0.5732 | 1.0 | 0.7287 |
| Word TF-IDF + LogReg | 0.9791 | 0.9787 | 0.9925 | 0.9708 | 0.9815 |
| Char-wb (3-5g) TF-IDF + LinearSVC | 0.9833 | 0.9829 | 0.9926 | 0.9781 | 0.9853 |
| Surface+Char TF-IDF + LinearSVC | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

## Task 4: BPE Subword Fertility & N-gram Perplexity (5-fold CV)

```json
{
  "bpe": {
    "raw_diplomatic": {
      "target_250": {
        "mean_learned_vocab": 250.0,
        "subword_fertility": 2.2559,
        "fertility_std": 0.1174,
        "continuation_ratio": 0.4235
      },
      "target_500": {
        "mean_learned_vocab": 500.0,
        "subword_fertility": 1.8221,
        "fertility_std": 0.1266,
        "continuation_ratio": 0.32
      },
      "target_1000": {
        "mean_learned_vocab": 994.6,
        "subword_fertility": 1.5405,
        "fertility_std": 0.1285,
        "continuation_ratio": 0.2253
      }
    },
    "normalized_modern_k": {
      "target_250": {
        "mean_learned_vocab": 250.0,
        "subword_fertility": 2.2839,
        "fertility_std": 0.1211,
        "continuation_ratio": 0.4233
      },
      "target_500": {
        "mean_learned_vocab": 500.0,
        "subword_fertility": 1.8336,
        "fertility_std": 0.1249,
        "continuation_ratio": 0.3212
      },
      "target_1000": {
        "mean_learned_vocab": 994.2,
        "subword_fertility": 1.5392,
        "fertility_std": 0.1261,
        "continuation_ratio": 0.2247
      }
    }
  },
  "language_models": {
    "raw_diplomatic": {
      "mean_train_vocab": 793.8,
      "oov_rate": 0.1391,
      "word_bigram_ppl": 196.69,
      "word_trigram_ppl": 270.68,
      "char_4gram_ppl": 4.091
    },
    "normalized_modern_k": {
      "mean_train_vocab": 792.0,
      "oov_rate": 0.1388,
      "word_bigram_ppl": 195.1,
      "word_trigram_ppl": 267.48,
      "char_4gram_ppl": 4.087
    }
  }
}
```
