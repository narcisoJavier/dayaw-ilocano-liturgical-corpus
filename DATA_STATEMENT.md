# Data Statement: DAYAW Corpus v1.0

Following Bender & Friedman's data statement framework, this document records the provenance, curation, scope, and responsible-release boundaries of **DAYAW** (*From Liturgical Text to Linguistic Data*).

## 1. Curation Rationale
Ilocano (Ilokano) is the third most spoken language in the Philippines (more than 9 million native speakers), yet publicly available, human-verified written NLP corpora remain scarce outside noisy web scrapes. DAYAW was built to provide a clean, structured, diplomatically preserved benchmark of formal liturgical Ilocano while supporting physical preservation of aging printed church books.

## 2. Source Material & Language Variety
- **Source Volume:** *Ti Himnario Luterano* (The Lutheran Hymnal), reprinted October 1994, Department of Parish Educational Services, Lutheran Literature Center (Philippines), Manila (containing mid-20th-century translations).
- **Pages Sampled:** Pages **3–37** (*Urnos ti Panagdaydayaw*, "Orders of Worship"), covering four complete services:
  1. Mass without Communion (`pp. 3–11`)
  2. Mass with Communion (`pp. 12–26`)
  3. Morning Service / Matins (`pp. 27–33`)
  4. Evening Service / Vespers (`pp. 34–37`)
- **Language & Register:** Formal, ecclesiastical Northern Luzon Ilocano exhibiting transitional Spanish-influenced orthography (`100.0%` modern `k` before `e`/`i` with zero residual `qu`, alongside `98.76%` historical `c` before `a`/`o`/`u`, consonants, and word-finally), apostrophe clitic contractions, reduplication, and stacked agglutinative affixes.

## 3. Speaker Demographic & Institutional Context
The text reflects an institutional, scripted liturgical register rather than spontaneous conversational speech:
- **Pastor (Presider / Officiant):** Clerical leader (historically male-led institutional register), contributing 64 spoken items (62.10% of tokens).
- **Gimong (Congregation):** Communal assembled responses and versicles, contributing 60 items (18.12% of tokens).
- **Amin (Unison):** Recited/chanted jointly by presider and congregation (Creeds, Lord's Prayer, Sanctus, Agnus Dei), contributing 13 items (19.78% of tokens).

Because the domain is mid-20th-century Lutheran liturgy, models trained solely on DAYAW should not be assumed to generalize directly to secular news, conversational dialogue, or social-media code-switching.

## 4. Annotation & Verification Provenance
- **Annotators:** Six undergraduate computer science / native Ilocano research team members at Saint Louis University (School of Accountancy, Management, Computing and Information Studies, AY 2026–2027), supervised by Sir Dalos Miguel.
- **Pipeline:** Mobile page photography → multimodal vision-language transcription → line-by-line human verification under a strict verbatim preservation policy → structural filtering (`Included=Y` vs. `Excluded=N`) → deterministic five-rule tokenization.
- **Known Scope Limits:** Verification was conducted via line-by-line team consensus rather than independent multi-annotator double coding (no formal Cohen's kappa or OCR CER/WER logged). Three discourse classes (`creed = 2`, `hymn = 4`, `benediction = 4`) have small sample sizes, and shared liturgical formulas appear across services.

## 5. Legal Status & Responsible Public Release Policy
- **Fair Use & Public Domain:** Core foundational liturgies (Psalms, *Amami*, *Kyrie*, Apostles' and Nicene Creeds, Aaronic Benediction) belong to the universal public domain, and computational analysis of the 1994 compilation for non-profit academic scholarship is conducted under Section 185 (Fair Use) of the Intellectual Property Code of the Philippines (Republic Act No. 8293, 1997).
- **What Is Published Publicly:** Consistent with our responsible-release policy, this public GitHub repository distributes the **incipit-only relational manifest** (`data/dayaw_manifest_public.csv` and `.xlsx`, capping spoken `Included=Y` incipits to `<= 8` words), **page-level metadata** (`data/metadata_pp03_37_public.jsonl`), **annotation and tokenization guidelines**, **derived linguistic/experiment outputs**, and **reproducible analysis/benchmark code** (`MIT` license for code; `CC BY-NC 4.0` for derived metadata/documentation).
- **What Is Withheld:** Full-page translations and raw hymnal page photographs are omitted from public redistribution to avoid acting as a substitute for the printed book. Researchers interested in collaborative academic verification may contact the authors and engage with Ilocano Lutheran church representatives regarding full-text permissions.
