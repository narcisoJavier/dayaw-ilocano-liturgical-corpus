# Appendices

## Appendix A: Sample DAYAW Corpus Manifest Entries (Pages 3–37)

To illustrate the relational structure of `Corpus_Manifest_Final.xlsx` without reproducing protected full-length translations, Table A1 presents 13 representative manifest entries spanning all four worship services, all three speaker roles (`Pastor`, `Gimong`, `Amin`), all seven included discourse categories (`chant`, `prayer`, `exhortation`, `creed`, `hymn`, `preface`, `benediction`), and all three excluded structural categories (`header`, `rubric`, `pointer`).

During final v1.0 dataset reconciliation across the six annotator workbooks (`M0`–`M5`), the researchers removed 6 overlapping boundary rows on pages 17–19, backfilled 102 missing `item_id` values across blocks `M2`, `M4`, and `M5`, re-tagged the 11 Eucharistic preface entries on pages 20–21 from `prayer` to `preface`, standardized the post-sermon Pauline peace greeting (*"Ti talna ti Dios..."*) under `exhortation` so `benediction` is reserved for closing service blessings, corrected the page 19 hymn reference from `rubric` to `pointer`, and populated `w/ communion`, `tokens`, and `token_count` across all 239 manifest rows.

**Table A1: Representative Excerpt of the DAYAW v1.0 Relational Manifest (Incipits Only)**

| `item_id` | Pages | Section | `text_type` | `variant` | `speaker` | `included` | `w/ comm.` | `token_count` | `incipit` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `MASS_HDR_M0_01` | 3–3 | MASS | `header` | `-` | `-` | N | N | 0 | Urnos ti Panagdaydayaw (No Awan Comulgar) |
| `MASS_PTR_M0_01` | 3–3 | MASS | `pointer` | `-` | `-` | N | N | 0 | Cantaen ti Himno, Numero ___ |
| `MASS_RUB_M0_01` | 3–3 | MASS | `rubric` | `-` | `-` | N | N | 0 | Tumacder ti gimong. |
| `MASS_EXHORT_M0_01` | 3–3 | MASS | `exhortation` | `-` | Pastor | Y | N | 11 | Iti nagan ti Ama ken ti Anac ken ti Espiritu Santo. |
| `MASS_CHANT_M0_02` | 3–3 | MASS | `chant` | `-` | Gimong | Y | N | 6 | A namarsua 'ti langit ken daga. |
| `MASS_PRAYER_M0_01` | 3–3 | MASS | `prayer` | `-` | Pastor | Y | N | 48 | Mannacabalin-amin a Dios a Namarsua ken… |
| `MASS_CRED_M0_01` | 7–7 | MASS | `creed` | `-` | Amin | Y | N | 104 | Mamatiac iti Dios Ama a Mannacabalin-amin,… |
| `MASS_BENED_M0_01` | 11–11 | MASS | `benediction` | `-` | Pastor | Y | N | 26 | Ti Apo bendicionannaca ken salimetmetannaca. Ti… |
| `MASS_PREFACE_M2_01` | 20–20 | MASS | `preface` | `-` | Pastor | Y | Y | 28 | Kinapudnona a maicari, maiparbeng, ken nasayaat… |
| `MASS_PREFACE_M2_02` | 20–20 | MASS | `preface` | Adviento | Pastor | Y | Y | 40 | A ti dalanna insagana ni Juan Bautista a nangipaca… |
| `MORNING_HYMN_M4_01` | 28–28 | MORNING | `hymn` | `-` | Gimong | Y | N | 103 | 1. Umaycayo cantaantayo ni Jehova; Idir-itayo iti… |
| `EVENING_HYMN_M5_01` | 35–35 | EVENING | `hymn` | `-` | Amin | Y | N | 42 | Apo palubosamon a sitatalna daytoy adipenmo… |
| `EVENING_BENED_M5_01` | 37–37 | EVENING | `benediction` | `-` | Pastor | Y | N | 20 | Ti parabur ni Apo Jesu-Cristo ken ti ayat ti Dios… |

## Appendix B: Orthographic Transition Evidence (`c`/`k` Doublets and Hybrid Forms)

Tables B1 and B2 document the empirical word-level evidence underlying the transitional spelling analysis in Section IV-A.3. All 8 coexisting surface spelling doublets (differing in `c`/`k` or internal hyphenation) and all 17 intra-word hybrid word forms (82 tokens containing both modern `k` before `e`/`i` and historical `c` elsewhere within the same printed word) are listed below.

**Table B1: All 8 Coexisting Surface Spelling Doublet Sets in DAYAW v1.0**

| Normalized Form | Observed Printed Variants (Exact Counts) | Total Occurrences | Variation Type |
| :--- | :--- | :--- | :--- |
| `kenka` | `kenca` (52), `kenka` (3), `ken-ca` (2) | 57 | `c`/`k` + hyphenation |
| `ita` | `ita` (22), `i-ta` (1) | 23 | Hyphenation |
| `kaasyannakami` | `caasyannacami` (8), `caasyannakami` (2) | 10 | `c`/`k` |
| `itannawagna` | `itan-nawagna` (1), `itannawagna` (1) | 2 | Hyphenation |
| `liwliwa` | `liw-liwa` (1), `liwliwa` (1) | 2 | Hyphenation |
| `nacristianoan` | `na-cristianoan` (1), `nacristianoan` (1) | 2 | Affix hyphenation |
| `nadiosan` | `na-diosan` (1), `nadiosan` (1) | 2 | Affix hyphenation |
| `parangayem` | `parangayem` (1), `parang-ayem` (1) | 2 | Glottal hyphenation |

**Table B2: Complete List of All 17 Intra-Word Hybrid (`k` + `c`) Forms (82 Tokens Total)**

| Printed Hybrid Form | Count | Modernized `k` Form | Printed Hybrid Form | Count | Modernized `k` Form |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kenca` | 52 | `kenka` | `kinadakesco` | 1 | `kinadakesko` |
| `kencuana` | 7 | `kenkuana` | `kinapacumbaba` | 1 | `kinapakumbaba` |
| `pakicacaasimi` | 4 | `pakikakaasimi` | `kinatan-oc` | 1 | `kinatan-ok` |
| `caasyannakami` | 2 | `kaasyannakami` | `makicaduada` | 1 | `makikaduada` |
| `ken-ca` | 2 | `ken-ka` | `makicuyog` | 1 | `makikuyog` |
| `kinunac` | 2 | `kinunak` | `makiranudcami` | 1 | `makiranudkami` |
| `pannakicadcadua` | 2 | `pannakikadkadua` | `makirupaccami` | 1 | `makirupakkami` |
| `patibkerennac` | 2 | `patibkerennak` | `pannakicadcaduami` | 1 | `pannakikadkaduami` |
| `kinacappia` | 1 | `kinakappia` | — | — | — |

## Appendix C: Clitic Inventory, Longest Affixed Words, and Top-25 Token Frequencies

Tables C1, C2, and C3 provide the complete inventories behind the tokenization policy (Section III-B.6), morphological breakdown (Section IV-A.4), and token frequency distribution (Figure 4).

**Table C1: Complete Inventory of All 19 Apostrophe Clitic and Contraction Forms (52 Tokens)**

| Clitic / Contracted Form | Count | Apostrophe Position | Clitic / Contracted Form | Count | Apostrophe Position |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `'ti` | 19 | Leading (proclitic) | `'diay` | 2 | Leading (proclitic) |
| `corderot'` | 5 | Trailing (enclitic) | `ingganat'` | 1 | Trailing (enclitic) |
| `sicat'` | 4 | Trailing (enclitic) | `itangadyot'` | 1 | Trailing (enclitic) |
| `cadacam'` | 2 | Trailing (vowel loss) | `napno't` | 1 | Internal (fusion) |
| `talna't` | 2 | Internal (fusion) | `dinacam'` | 1 | Trailing (vowel loss) |
| `gaput'` | 2 | Trailing (enclitic) | `'cuam` | 1 | Leading (proclitic) |
| `gloriat'` | 2 | Trailing (enclitic) | `cappia'` | 1 | Trailing (elision) |
| `'sublim` | 2 | Leading (elision) | `rot'` | 1 | Trailing (enclitic) |
| `rag-ot'` | 2 | Trailing (enclitic) | `ng'aldaw` | 1 | Internal (fusion) |
| `isut'` | 2 | Trailing (enclitic) | **Total** | **52** | **24 lead / 24 trail / 4 int.** |

**Table C2: Top 15 Longest Multi-Affix Words in DAYAW v1.0 (16–19 Characters)**

| Rank | Word Form | Length (Chars) | Count | Sample `item_id` |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `pannacaiparangarang` | 19 | 3 | `MASS_PRAYER_M2_01` |
| 2 | `pannacaisalacantayo` | 19 | 2 | `MASS_CRED_M1_01` |
| 3 | `binang-arannacami` | 17 | 1 | `MASS_PRAYER_M3_02` |
| 4 | `kinamanangngaasim` | 17 | 1 | `MASS_PRAYER_M2_01` |
| 5 | `mannacabalin-amin` | 17 | 11 | `MASS_PRAYER_M0_01` |
| 6 | `pannakicadcaduami` | 17 | 1 | `MASS_PRAYER_M0_03` |
| 7 | `taginayonennacayo` | 17 | 2 | `MASS_EXHORT_M3_01` |
| 8 | `agparintumengtay` | 16 | 1 | `MORNING_HYMN_M4_01` |
| 9 | `idaydayawnacanto` | 16 | 2 | `MORNING_CHANT_M3_02` |
| 10 | `mangisalacantayo` | 16 | 2 | `MASS_EXHORT_M3_01` |
| 11 | `mangliwengliweng` | 16 | 1 | `MORNING_HYMN_M4_01` |
| 12 | `padpadayawandaca` | 16 | 1 | `MASS_PREFACE_M2_11` |
| 13 | `pagbalinennacami` | 16 | 1 | `MASS_PREFACE_M2_07` |
| 14 | `panangbalbaliwmo` | 16 | 1 | `MASS_PRAYER_M2_01` |
| 15 | `panangisalacanmo` | 16 | 2 | `MASS_CHANT_M3_04` |

**Table C3: Top 25 Most Frequent Spoken Tokens (Out of 4,211 Total Tokens)**

| Rank | Token | Count | Share (%) | Rank | Token | Count | Share (%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `a` | 319 | 7.58% | 14 | `amen` | 42 | 1.00% |
| 2 | `ti` | 309 | 7.34% | 15 | `ta` | 42 | 1.00% |
| 3 | `ken` | 234 | 5.56% | 16 | `gapu` | 39 | 0.93% |
| 4 | `iti` | 225 | 5.34% | 17 | `ama` | 35 | 0.83% |
| 5 | `nga` | 139 | 3.30% | 18 | `met` | 35 | 0.83% |
| 6 | `ket` | 87 | 2.07% | 19 | `agnanayon` | 33 | 0.78% |
| 7 | `apo` | 82 | 1.95% | 20 | `santo` | 30 | 0.71% |
| 8 | `dios` | 74 | 1.76% | 21 | `cadacami` | 29 | 0.69% |
| 9 | `dagiti` | 66 | 1.57% | 22 | `espiritu` | 28 | 0.66% |
| 10 | `cadagiti` | 56 | 1.33% | 23 | `babaen` | 24 | 0.57% |
| 11 | `kenca` | 52 | 1.23% | 24 | `cas` | 24 | 0.57% |
| 12 | `amin` | 51 | 1.21% | 25 | `ni` | 23 | 0.55% |
| 13 | `coma` | 45 | 1.07% | — | — | — | — |

## Appendix D: Per-Class Baseline Metrics and Orthographic Normalization Ablation

Tables D1 and D2 supplement Section V (Tables 9–11 and Figures 5–6) with exact per-class scores for the best classifier (`Char-wb 3–5g TF-IDF + LinearSVC`) and the full archaic `c` vs. modern `k` ablation results.

**Table D1: Per-Class Precision, Recall, and F1 for Best Model (`Char-wb 3–5g TF-IDF + LinearSVC`)**

| Benchmark Task | Class Label | Precision | Recall | F1-Score | Support |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Test 1: Speaker** (5-Fold CV, N = 137) | `Pastor` | 0.8108 | 0.9375 | 0.8696 | 64 |
| | `Gimong` | 0.9107 | 0.8500 | 0.8793 | 60 |
| | `Amin` | 0.8571 | 0.4615 | 0.6000 | 13 |
| **Test 2A: 5-Group Discourse** (5-Fold CV, N = 137) | `chant` | 0.9318 | 0.9880 | 0.9591 | 83 |
| | `prayer` | 0.8421 | 0.8889 | 0.8649 | 18 |
| | `exhortation` | 0.8235 | 0.9333 | 0.8750 | 15 |
| | `preface` | 1.0000 | 0.7273 | 0.8421 | 11 |
| | `other_liturgical` | 1.0000 | 0.5000 | 0.6667 | 10 |
| **Test 2B: 7-Group Discourse** (LOOCV, N = 137) | `chant` | 0.9529 | 0.9759 | 0.9643 | 83 |
| | `prayer` | 0.9474 | 1.0000 | 0.9730 | 18 |
| | `exhortation` | 1.0000 | 0.9333 | 0.9655 | 15 |
| | `preface` | 1.0000 | 0.9091 | 0.9524 | 11 |
| | `benediction` | 1.0000 | 1.0000 | 1.0000 | 4 |
| | `hymn` | 0.3333 | 0.2500 | 0.2857 | 4 |
| | `creed` | 1.0000 | 1.0000 | 1.0000 | 2 |

**Table D2: Archaic `c` vs. Modern `k` Orthographic Normalization Ablation (`LinearSVC`)**

| Benchmark Task | Feature Set | Raw Acc | Norm Acc | Δ Acc | Raw Macro-F1 | Norm Macro-F1 | Δ Macro-F1 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Test 1: Speaker** (5-Fold CV) | Word TF-IDF | 0.8540 | 0.8540 | 0.0000 | 0.7827 | 0.7827 | 0.0000 |
| | Word + Char TF-IDF | 0.8540 | 0.8540 | 0.0000 | 0.7830 | 0.7830 | 0.0000 |
| | Word + Char + LogLen | 0.8248 | 0.8248 | 0.0000 | 0.7544 | 0.7544 | 0.0000 |
| **Test 2A: 5-Group Discourse** (5-Fold CV) | Word TF-IDF | 0.8832 | 0.8832 | 0.0000 | 0.7973 | 0.7973 | 0.0000 |
| | Word + Char TF-IDF | 0.8978 | 0.8978 | 0.0000 | 0.8125 | 0.8125 | 0.0000 |
| | Word + Char + LogLen | 0.8905 | 0.8978 | +0.0073 | 0.7928 | 0.8138 | +0.0210 |
| **Test 2B: 7-Group Discourse** (LOOCV) | Word TF-IDF | 0.8978 | 0.8978 | 0.0000 | 0.8389 | 0.8389 | 0.0000 |
| | Word + Char TF-IDF | 0.9489 | 0.9489 | 0.0000 | 0.8760 | 0.8760 | 0.0000 |
| | Word + Char + LogLen | 0.9489 | 0.9489 | 0.0000 | 0.8734 | 0.8734 | 0.0000 |

## Appendix E: Reproducibility, Implementation Details, and Release Artifacts

- **Public Repository:** [https://github.com/narcisoJavier/dayaw-ilocano-liturgical-corpus](https://github.com/narcisoJavier/dayaw-ilocano-liturgical-corpus) — hosts the reproducible Python pipeline (`MIT` license), incipit-only public manifest (`data/dayaw_manifest_public.csv` and `.xlsx`), annotation/tokenization guidelines, Data Statement, derived statistics, and experiment outputs (`CC BY-NC 4.0` for metadata and documentation; full hymnal translations and raw page photos are omitted under Fair Use).

All preprocessing, statistical audits, figure generation, and baseline experiments were implemented in deterministic Python (`Python 3.12.10`, `openpyxl 3.1.5`, `numpy 2.5.2`, `scipy 1.18.1`, `scikit-learn 1.9.0`, `matplotlib 3.11.1`) using a fixed random seed (`SEED = 42`).

- **Tokenization Implementation:** Standalone hymn stanza numerals are removed using `(?:^|(?<=\s))\d+\.?(?=\s|$)`, and word tokens are extracted with `'?[A-Za-z]+(?:[-'][A-Za-z]+)*'?`, verified by an automated zero-dropped-character assertion.
- **Loanword-Safe `c`-to-`k` Normalizer:** Converts native Ilocano `c` to `k` while keeping 29 Spanish/ecclesiastical loan roots intact (such as `Cristo`, `Jesu-Cristo`, `cruz`, `gracia`, `bendicion`, `doctrina`, `nacion`, `sacramento`, `apostolica`) and applying hybrid affix rules only to native endings (`bendicionannaca` → `bendicionannaka`, `macatrabajo` → `makatrabajo`).
- **Pipeline Scripts & Artifacts:**

| File / Folder | Role in Reproducible Pipeline |
| :--- | :--- |
| `scripts/ilocano_utils.py` | Shared 5-rule tokenizer, orthographic classifier, and loanword-safe `c`-to-`k` normalizer. |
| `scripts/build_dayaw_corpus.py` | Reconciles annotator sheets, applies tokenization, verifies counts, and builds local `corpus/release_v1/`. |
| `scripts/analyze_dayaw_corpus.py` | Computes Section IV-A linguistic statistics (`analysis/linguistic_stats.json`) and generates Figures 1–4. |
| `scripts/run_baseline_experiments.py` | Executes Section V benchmarks (`experiments/results.json`) and generates Figures 5–6 (`SEED = 42`). |
| `scripts/export_public_release.py` | Exports the incipit-only public manifest (`data/dayaw_manifest_public.csv`, `.xlsx`, and page metadata) for open release. |
