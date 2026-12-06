# DAYAW v1.0 Annotation & Tokenization Guidelines

## 1. Verbatim Preservation Policy
All transcribed texts follow a strict **diplomatic (verbatim) preservation policy**:
1. **Keep Historical Orthography:** Retain printed `c`/`k` variations verbatim (e.g., `cadacami`, `caasyannacami`, `Kenca`, `Kenka`, `Kencuana`) without forcing modern `c -> k` standardization.
2. **Keep Apostrophes & Clitics:** Preserve leading (`'ti`, `'cuam`), internal (`Talna't`, `napno't`, `ng'aldaw`), and trailing (`Corderot'`, `Sicat'`, `cadacam'`) apostrophe contractions.
3. **Keep Word-Internal Hyphens:** Preserve reduplication, glottal-stop, and compound hyphens (`ay-ayatec`, `liw-liwaem`, `tan-oc`, `salun-at`, `Mannacabalin-amin`, `Jesu-Cristo`, `Ken-ca`).

## 2. Functional Discourse Taxonomy (`text_type`)

### Included Spoken Categories (`included = Y`, 137 items)
| Category | Definition | Count | Example Incipit |
| :--- | :--- | :---: | :--- |
| `chant` | Short sung response, antiphon, or acclamation (typically under ~40 words). | 83 | *A namarsua 'ti langit ken daga.* |
| `prayer` | Formal prayer addressed directly to God (confession, collect, thanksgiving, petition). | 18 | *Mannacabalin-amin a Dios a Namarsua…* |
| `exhortation` | Formal address by the presider to the congregation (invitations, absolution, institution, post-sermon greeting). | 15 | *Dacayo nga ay-ayatec iti nagan ti Apo!...* |
| `preface` | Eucharistic seasonal thanksgiving prayers and introductory/concluding formulas (pp. 20–21). | 11 | *Kinapudnona a maicari, maiparbeng, ken nasayaat…* |
| `benediction` | Closing scriptural blessing pronounced over the congregation. | 4 | *Ti Apo bendicionannaca ken salimetmetannaca…* |
| `hymn` | Strophic, multi-stanza canticles or versified psalms (*Venite*, *Te Deum*, *Nunc Dimittis*). | 4 | *1. Umaycayo cantaantayo ni Jehova…* |
| `creed` | Formal confession of Christian faith (*Creda Nicia* or *Apostles' Creed*). | 2 | *Mamatiac iti maymaysa a Dios…* |

### Excluded Structural Categories (`included = N`, 102 items)
| Category | Definition | Count | Example Incipit |
| :--- | :--- | :---: | :--- |
| `header` | Section titles and liturgical headings. | 49 | *TI INTROITA, TI KYRIE, TI SERMON* |
| `rubric` | Stage directions and liturgical performance instructions. | 47 | *Tumacder ti gimong.* |
| `pointer` | External hymn-number references. | 6 | *Cantaen ti Himno, Numero ___* |

## 3. Speaker Attribution (`speaker`)
- **`Pastor` (64 items):** Officiating presider pronouncing invocations, exhortations, prayers, Scripture introductions, and blessings.
- **`Gimong` (60 items):** Congregational sung/spoken responses, versicles, and *Amen* affirmations.
- **`Amin` (13 items):** Portions recited or chanted jointly in unison (Confession of Sin, Creeds, Lord's Prayer in Mass w/o Communion, Sanctus, Benedictus, Nunc Dimittis in Vespers).
- **`-` (102 items):** Assigned to all `Excluded (N)` structural items.

## 4. Relational Manifest Schema
- `item_id`: `[SECTION]_[TYPE]_[BLOCK]_[INDEX]` (`M0` pp. 3–11, `M1` pp. 12–16, `M2` pp. 17–22, `M3` pp. 23–27, `M4` pp. 28–32, `M5` pp. 33–37)
- `page_start` / `page_end`: Physical hymnal pages (3–37)
- `section` / `service`: `MASS` / `MORNING` / `EVENING` and explicit 4-service ID
- `text_type`, `variant` (seasonal preface tag, e.g., `Adviento`, `Pascua`, `Trinidad`), `speaker`, `incipit`
- `included` (`Y`/`N`), `w/ communion` (`Y`/`N`), `reason_excluded`, `token_count`, `notes`

## 5. Five Formal Tokenization Rules (`scripts/ilocano_utils.py`)
1. **Strip Stanza Verse Numerals:** Remove standalone verse digits (`1.`, `2.`, `14`–`17`) via `(?:^|(?<=\s))\d+\.?(?=\s|$)` (`31` markers stripped: `4,242` raw words → `4,211` tokens).
2. **Retain Original Spelling:** Apply zero normalization; variant pairs (`kenca`/`kenka`, `caasyannacami`/`caasyannakami`) stay distinct (`905` types).
3. **Retain Apostrophes Inside Tokens:** Keep proclitic, enclitic, and internal contractions attached (`52` tokens across `19` forms).
4. **Retain Word-Internal Hyphens:** Keep reduplications, glottal stops, and compounds as single tokens (`76` tokens across `39` forms).
5. **No Morphological Segmentation:** Extract surface tokens with `'?[A-Za-z]+(?:[-'][A-Za-z]+)*'?` (zero dropped alphabetic characters verified).
