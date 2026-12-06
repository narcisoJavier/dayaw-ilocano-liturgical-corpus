"""Phase 1: Clean, reconcile, tokenize, and freeze DAYAW Corpus v1.0.

Reads `corpus/Corpus_Manifest_Updated.xlsx` (read-only), `add_renzo_pages_3_11.py`
(safe import; main() is guarded), and `corpus/pages/page_12.txt`..`page_37.txt`
(never importing `build_corpus_files.py`, which runs side-effects on import).

Produces:
  - `corpus/pages/page_03.txt` .. `corpus/pages/page_11.txt` (completing pp. 3-37)
  - `corpus/pages.zip`, `corpus/metadata.jsonl`, `corpus/ilokano_liturgy_corpus.txt` (pp. 3-37)
  - `corpus/release_v1/` complete frozen release bundle
"""
from __future__ import annotations

import copy
import csv
import json
import os
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

# Allow running from repo root or scripts/
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import add_renzo_pages_3_11  # safe: main() is guarded under __name__ == "__main__"
from ilocano_utils import tokenize_ilocano

SRC_XLSX = ROOT / "corpus" / "Corpus_Manifest_Updated.xlsx"
PAGES_DIR = ROOT / "corpus" / "pages"
CORPUS_DIR = ROOT / "corpus"
RELEASE_DIR = ROOT / "corpus" / "release_v1"

MEMBER_SHEETS = [
    ("Renzo", "M0"),
    ("Brent", "M1"),
    ("AARON", "M2"),
    ("Yanji", "M3"),
    ("KIRK", "M4"),
    ("MJ", "M5"),
]

TYPE_CODE = {
    "header": "HDR",
    "pointer": "PTR",
    "rubric": "RUB",
    "exhortation": "EXHORT",
    "chant": "CHANT",
    "prayer": "PRAYER",
    "creed": "CRED",
    "hymn": "HYMN",
    "preface": "PREFACE",
    "benediction": "BENED",
}

EXCLUDED_TYPES = {"header", "pointer", "rubric"}

# Verified 3-11 image mapping and page section titles
PAGES_3_11_META = {
    3: ("0ed037df-07ef-45a9-ba46-d115c9b14294.jpg", "Urnos ti Panagdaydayaw (No Awan Comulgar)"),
    4: ("8a5a8d8d-9ee9-4e73-97a2-3a3e30a54f2b.jpg", "Absolution / Ti Introita / Gloria Patri"),
    5: ("07775bca-e83d-4017-a74d-c56519a5aefe.jpg", "Ti Kyrie / Ti Gloria Excelsis"),
    6: ("0611daff-93d9-4f9a-9fc4-3582c9078c1d.jpg", "Ti Gloria Excelsis (Panagtuloy) / Collect"),
    7: ("page_07.png", "Surat / Gradual / Evangelio / Ti Pammati Dagiti Apostoles"),
    8: ("ca544f56-8ab4-416a-95c9-d0672889b450.jpg", "Ti Sermon / Offertory / Cararag ti Pastor"),
    9: ("2a78c4de-acf6-45b1-b56b-f25d1cdc6add.jpg", "Cararag ti Pastor (Panagtuloy)"),
    10: ("565b4f50-371b-4cfc-9e69-19d5ae516223.jpg", "Ti Cararag nga Amami / Cararag a Maipuon iti Sao"),
    11: ("ed9c3143-a5d0-40a7-98c4-1413d9b19a9b.jpg", "Cararag nga Maipaay iti Iglesia / Pammendicion"),
}

# Verified metadata for pages 12-37 (kept fixed so script is idempotent)
PAGES_12_37_META = {
    12: ("page_12.jpg", "page_12.heic", "Urnos ti Panagdaydayaw (No Adda Comulgar)"),
    13: ("page_13.jpg", "page_13.heic", "Ti Introita / Gloria Patri / Ti Kyrie"),
    14: ("page_14.jpg", "page_14.heic", "Ti Gloria Excelsis"),
    15: ("page_15.jpg", "page_15.heic", "Collect / Surat / Gradual / Evangelio"),
    16: ("page_16.jpg", "page_16.heic", "Creda Nicia / Ti Sermon"),
    17: ("page_17.jpg", "page_17.heic", "Cararag ti Pastor / Daton"),
    18: ("page_18.jpg", "page_18.heic", "Cararag ti Gimong ken ti Pagilian"),
    19: ("page_19.jpg", "page_19.heic", "Urnos ti Ceremonia ti Comulgar"),
    20: ("page_20.jpg", "page_20.heic", "Prefacio / Dagiti Paset ti Tawen"),
    21: ("page_21.jpg", "page_21.heic", "Prefacio (Panagtuloy) / Sanctus"),
    22: ("page_22.jpg", "page_22.heic", "Benedictus / Ti Cararag nga Amami / Bilin ti Comulgar"),
    23: ("page_23.jpg", "page_23.heic", "Ti Caliz / Ti Pax Domini / Ti Agnus Dei"),
    24: ("page_24.jpg", "page_24.heic", "Ti Panagiwaras / Ti Nunc Dimittis"),
    25: ("page_25.jpg", "page_25.heic", "Nunc Dimittis (Panagtuloy) / Panagyaman"),
    26: ("page_26.jpg", "page_26.heic", "Panagyaman / Ti Pammendicion"),
    27: ("page_27.jpg", "page_27.heic", "Urnos ti Panagdaydayaw Iti Agsapa"),
    28: ("page_28.jpg", "page_28.heic", "Ti Venite"),
    29: ("page_29.jpg", "page_29.heic", "Ti Salmo / Leccion / Ti Te Deum Laudamus"),
    30: ("page_30.jpg", "page_30.heic", "Ti Te Deum Laudamus (Panagtuloy)"),
    31: ("page_31.jpg", "page_31.heic", "Te Deum (Patingga) / Ti Kyrie"),
    32: ("page_32.jpg", "page_32.heic", "Ti Cararag ti Apo / Cablaaw / Parabur"),
    33: ("page_33.jpg", "page_33.heic", "Ti Benedicamus / Ti Pammendicion"),
    34: ("page_34.jpg", "page_34.heic", "Urnos ti Panagdaydayaw iti Rabii"),
    35: ("page_35.jpg", "page_35.heic", "Ti Nunc Dimittis (Rabii)"),
    36: ("page_36.jpg", "page_36.heic", "Ti Kyrie / Cararag ti Apo / Cablaaw / Cappia"),
    37: ("page_37.jpg", "page_37.heic", "Ti Benedicamus / Pammendicion"),
}

SEASONAL_PREFACE_VARIANTS = {
    "Adviento",
    "Pascua",
    "Aldaw Dagiti Tallo Nga Ari",
    "Cuaresma",
    "Panagungar",
    "Aldaw Ti Iyu-uli",
    "Aldaw Ti Pentecostes",
    "Trinidad",
    "Aldaw Dagiti Apostoles Ken Evangelistas",
}


def norm_prefix(text: str, length: int = 15) -> str:
    """Normalize leading characters for robust alignment matching."""
    t = re.sub(r"^\s*\d+\.?\s+", "", str(text).strip())
    return re.sub(r"[\W_]+", "", t.lower())[:length]


def get_service_id(section: str, page_start: int) -> str:
    if section == "MASS":
        return "SERVICE_1_MASS_NO_COMMUNION" if page_start <= 11 else "SERVICE_2_MASS_WITH_COMMUNION"
    if section == "MORNING":
        return "SERVICE_3_MORNING_MATINS"
    if section == "EVENING":
        return "SERVICE_4_EVENING_VESPERS"
    raise ValueError(f"Unknown section={section!r} page={page_start}")


def load_and_reconcile() -> Tuple[List[Dict[str, Any]], Dict[str, List[Dict[str, Any]]], Dict[str, str]]:
    """Read Corpus_Manifest_Updated.xlsx and perform full reconciliation & ID assignment."""
    wb = openpyxl.load_workbook(SRC_XLSX, data_only=True)

    # Read original Texts sheet grouped by block
    ws_texts = wb["Texts"]
    orig_texts: Dict[str, str] = {}
    texts_by_block: Dict[str, List[Tuple[str, str]]] = {b: [] for _, b in MEMBER_SHEETS}
    for r in ws_texts.iter_rows(min_row=2, values_only=True):
        if r[0] and str(r[0]).strip():
            tid = str(r[0]).strip()
            txt = str(r[1])
            orig_texts[tid] = txt
            block = tid.split("_")[-2]
            assert block in texts_by_block, f"Unexpected block {block} in {tid}"
            texts_by_block[block].append((tid, txt))

    assert len(orig_texts) == 137, f"Expected 137 original Texts rows, got {len(orig_texts)}"

    all_rows: List[Dict[str, Any]] = []
    sheet_rows: Dict[str, List[Dict[str, Any]]] = {}
    final_texts: Dict[str, str] = {}

    for sheet_name, block in MEMBER_SHEETS:
        ws = wb[sheet_name]
        raw_sheet = [
            list(r[:12])
            for r in list(ws.iter_rows(values_only=True))[1:]
            if any(v is not None and str(v).strip() != "" for v in r[:12])
        ]

        # Step 2: Drop the 6 duplicate _M2_ rows from Brent
        if sheet_name == "Brent":
            dropped = [r for r in raw_sheet if r[0] and "_M2_" in str(r[0])]
            assert len(dropped) == 6, f"Expected 6 Brent _M2_ overlap rows, got {len(dropped)}"
            raw_sheet = [r for r in raw_sheet if not (r[0] and "_M2_" in str(r[0]))]

        records: List[Dict[str, Any]] = []
        preface_fix_count = 0
        for row in raw_sheet:
            item_id = str(row[0]).strip() if row[0] else ""
            p_start = int(row[1])
            p_end = int(row[2])
            section = str(row[3]).strip().upper()
            ttype = str(row[4]).strip().lower()
            variant = str(row[5]).strip() if row[5] not in (None, "") else "-"
            speaker = str(row[6]).strip() if row[6] not in (None, "") else "-"
            incipit = str(row[7]).strip() if row[7] not in (None, "") else ""
            included = str(row[8]).strip().upper()
            reason_excl = str(row[9]).strip().lower() if row[9] not in (None, "") else "-"
            notes = str(row[11]).strip() if row[11] not in (None, "") else ""

            # Step 3: Editorial & Schema Fixes
            if sheet_name == "AARON":
                if incipit.startswith("Ti talna ti Dios a mangdaeg"):
                    assert ttype == "benediction"
                    ttype = "exhortation"
                    notes = (
                        "post-sermon blessing (Phil 4:7); standardized as exhortation "
                        "(matching p. 8 MASS_EXHORT_M0_06) to reserve benediction for closing service blessings"
                    )
                elif incipit.startswith("Cantaen ti Himno, Numero"):
                    assert ttype == "rubric"
                    ttype = "pointer"
                    reason_excl = "pointer"
                elif p_start in (20, 21) and ttype == "prayer" and (
                    incipit.startswith("Kinapudnona a maicari")
                    or variant in SEASONAL_PREFACE_VARIANTS
                    or incipit.startswith("Ngarud, makiranudcami")
                ):
                    ttype = "preface"
                    preface_fix_count += 1

            if included == "Y":
                reason_excl = "-"
                assert ttype not in EXCLUDED_TYPES
                assert speaker in ("Pastor", "Gimong", "Amin")
            else:
                assert included == "N"
                assert ttype in EXCLUDED_TYPES
                reason_excl = ttype
                speaker = "-"

            w_comm = "Y" if (section == "MASS" and p_start >= 12) else "N"
            service = get_service_id(section, p_start)

            records.append({
                "item_id": item_id,
                "page_start": p_start,
                "page_end": p_end,
                "section": section,
                "service": service,
                "text_type": ttype,
                "variant": variant,
                "speaker": speaker,
                "incipit": incipit,
                "included": included,
                "w_communion": w_comm,
                "reason_excluded": reason_excl,
                "notes": notes,
                "source_sheet": sheet_name,
                "block": block,
            })

        if sheet_name == "AARON":
            assert preface_fix_count == 11, f"Expected 11 prefaces fixed in AARON, got {preface_fix_count}"

        # Step 4: Join Texts & backfill missing item_ids
        y_records = [rec for rec in records if rec["included"] == "Y"]
        n_records = [rec for rec in records if rec["included"] == "N"]
        block_texts = texts_by_block[block]
        assert len(y_records) == len(block_texts), (
            f"{sheet_name}: Y count {len(y_records)} != Texts {block} count {len(block_texts)}"
        )

        if sheet_name in ("Renzo", "Brent", "Yanji"):
            for rec in y_records:
                assert rec["item_id"] in orig_texts, f"Missing ID {rec['item_id']} in Texts"
                raw_txt = orig_texts[rec["item_id"]]
                assert norm_prefix(rec["incipit"]) == norm_prefix(raw_txt), (
                    f"Prefix mismatch for {rec['item_id']}: {rec['incipit']!r} vs {raw_txt[:40]!r}"
                )
                rec["raw_text"] = raw_txt
                final_texts[rec["item_id"]] = raw_txt
        elif sheet_name in ("KIRK", "MJ"):
            # Pair Y rows 1-to-1 with Texts block
            for rec, (tid, raw_txt) in zip(y_records, block_texts):
                assert norm_prefix(rec["incipit"]) == norm_prefix(raw_txt), (
                    f"{sheet_name} alignment mismatch: {rec['incipit']!r} vs {raw_txt[:40]!r}"
                )
                rec["item_id"] = tid
                rec["raw_text"] = raw_txt
                final_texts[tid] = raw_txt
            # Assign N IDs sequentially
            n_counters: Counter = Counter()
            for rec in n_records:
                code = TYPE_CODE[rec["text_type"]]
                n_counters[code] += 1
                rec["item_id"] = f"{rec['section']}_{code}_{block}_{n_counters[code]:02d}"
                rec["raw_text"] = ""
        elif sheet_name == "AARON":
            # Pair Y rows 1-to-1 with M2 block, then assign MASS_PREFACE_M2_01..11 and renumber prayers
            y_counters: Counter = Counter()
            for rec, (orig_tid, raw_txt) in zip(y_records, block_texts):
                assert norm_prefix(rec["incipit"]) == norm_prefix(raw_txt), (
                    f"AARON alignment mismatch: {rec['incipit']!r} vs {raw_txt[:40]!r}"
                )
                code = TYPE_CODE[rec["text_type"]]
                y_counters[code] += 1
                new_tid = f"{rec['section']}_{code}_{block}_{y_counters[code]:02d}"
                rec["item_id"] = new_tid
                rec["raw_text"] = raw_txt
                final_texts[new_tid] = raw_txt
                # Sanity check expected preserved IDs
                if rec["text_type"] in ("exhortation", "chant") or new_tid == "MASS_PRAYER_M2_01":
                    assert new_tid == orig_tid, f"Expected {new_tid} == {orig_tid}"
            assert y_counters["PREFACE"] == 11
            assert y_counters["PRAYER"] == 3

            n_counters = Counter()
            for rec in n_records:
                code = TYPE_CODE[rec["text_type"]]
                n_counters[code] += 1
                rec["item_id"] = f"{rec['section']}_{code}_{block}_{n_counters[code]:02d}"
                rec["raw_text"] = ""
            assert any(r["item_id"] == "MASS_PTR_M2_01" for r in n_records)

        # Step 6: Tokenize Y rows
        for rec in records:
            if rec["included"] == "Y":
                toks, stripped_nums = tokenize_ilocano(rec["raw_text"])
                rec["tokens_list"] = toks
                rec["tokens_str"] = " | ".join(toks)
                rec["token_count"] = len(toks)
                rec["raw_whitespace_words"] = len(rec["raw_text"].split())
                rec["stanza_markers_stripped"] = stripped_nums
                rec["char_count"] = len(rec["raw_text"])
            else:
                rec["tokens_list"] = []
                rec["tokens_str"] = "-"
                rec["token_count"] = 0
                rec["raw_whitespace_words"] = 0
                rec["stanza_markers_stripped"] = 0
                rec["char_count"] = 0

        sheet_rows[sheet_name] = records
        all_rows.extend(records)

    # Global assertions
    assert len(all_rows) == 239, f"Expected 239 total rows, got {len(all_rows)}"
    all_ids = [r["item_id"] for r in all_rows]
    assert all(bool(i) for i in all_ids), "Blank item_id remains!"
    assert len(set(all_ids)) == 239, "Duplicate item_id detected!"

    y_all = [r for r in all_rows if r["included"] == "Y"]
    n_all = [r for r in all_rows if r["included"] == "N"]
    assert len(y_all) == 137, f"Expected 137 Y rows, got {len(y_all)}"
    assert len(n_all) == 102, f"Expected 102 N rows, got {len(n_all)}"

    pages_cov = {p for r in all_rows for p in range(r["page_start"], r["page_end"] + 1)}
    assert pages_cov == set(range(3, 38)), f"Missing pages: {set(range(3,38)) - pages_cov}"

    y_types = Counter(r["text_type"] for r in y_all)
    n_types = Counter(r["text_type"] for r in n_all)
    y_spk = Counter(r["speaker"] for r in y_all)
    assert dict(y_types) == {
        "chant": 83,
        "prayer": 18,
        "exhortation": 15,
        "preface": 11,
        "benediction": 4,
        "hymn": 4,
        "creed": 2,
    }, f"Unexpected Y types: {dict(y_types)}"
    assert dict(n_types) == {"header": 49, "rubric": 47, "pointer": 6}, f"Unexpected N types: {dict(n_types)}"
    assert dict(y_spk) == {"Pastor": 64, "Gimong": 60, "Amin": 13}, f"Unexpected speakers: {dict(y_spk)}"

    return all_rows, sheet_rows, final_texts


def build_pages_3_to_11() -> Dict[int, str]:
    """Reconstruct exact page_03.txt .. page_11.txt from verified Renzo ROWS."""
    rows = add_renzo_pages_3_11.ROWS
    page_blocks: Dict[int, List[str]] = {p: [] for p in range(3, 12)}

    def fmt_entry(ttype: str, spk: str, text: str) -> str:
        if ttype == "header":
            return text
        if ttype in ("pointer", "rubric"):
            return f"[Rubric: {text}]"
        if ttype == "chant":
            return f"{spk}: [Chant] {text}"
        return f"{spk}: {text}"

    for p_start, p_end, ttype, spk, text, _notes in rows:
        if p_start == p_end:
            if p_start == 3 and ttype == "header":
                # Keep same two-line title style as page_12.txt
                page_blocks[3].append("Urnos ti Panagdaydayaw\n(No Awan Comulgar)")
            else:
                page_blocks[p_start].append(fmt_entry(ttype, spk, text))
        else:
            # Verified physical scan page boundaries for cross-page items
            if (p_start, p_end) == (3, 4):
                marker = "Babaen iti"
                idx = text.index(marker) + len(marker)
                page_blocks[3].append(fmt_entry(ttype, spk, text[:idx].strip()))
                page_blocks[4].append(text[idx:].strip())
            elif (p_start, p_end) == (5, 6):
                marker = "Corderot' Dios Anac"
                idx = text.index(marker) + len(marker)
                page_blocks[5].append(fmt_entry(ttype, spk, text[:idx].strip()))
                page_blocks[6].append(text[idx:].strip())
            elif (p_start, p_end) == (8, 10):
                split_8_9 = "bendicionmo."
                i1 = text.index(split_8_9) + len(split_8_9)
                split_9_10 = "agraman ti"
                i2 = text.index(split_9_10) + len(split_9_10)
                page_blocks[8].append(fmt_entry(ttype, spk, text[:i1].strip()))
                page_blocks[9].append(text[i1:i2].strip())
                page_blocks[10].append(text[i2:].strip())
            elif (p_start, p_end) == (10, 11):
                split_10_11 = "a maymaysaca"
                idx = text.index(split_10_11) + len(split_10_11)
                page_blocks[10].append(fmt_entry(ttype, spk, text[:idx].strip()))
                page_blocks[11].append(text[idx:].strip())
            else:
                raise ValueError(f"Unhandled cross-page span {p_start}-{p_end}")

    return {p: "\n\n".join(blocks).strip() for p, blocks in page_blocks.items()}


def write_page_exports(pages_3_11: Dict[int, str]) -> List[Dict[str, Any]]:
    """Write page_03..page_11.txt, load page_12..page_37.txt, and rebuild zip/metadata/XML."""
    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    for p, content in pages_3_11.items():
        (PAGES_DIR / f"page_{p:02d}.txt").write_text(content, encoding="utf-8")

    # Verify all 35 page files exist and collect full text
    all_pages_meta: List[Dict[str, Any]] = []
    xml_parts = ['<doc id="urnos_ti_panagdaydayaw" lang="ilo" period="mid-20th-century">\n']

    for p in range(3, 38):
        pfile = PAGES_DIR / f"page_{p:02d}.txt"
        assert pfile.exists(), f"Missing {pfile}"
        txt = pfile.read_text(encoding="utf-8")
        if p <= 11:
            img, sec = PAGES_3_11_META[p]
            orig = img
        else:
            img, orig, sec = PAGES_12_37_META[p]
        meta = {
            "page": p,
            "image": img,
            "original_source": orig,
            "section": sec,
            "word_count": len(txt.split()),
            "char_count": len(txt),
        }
        all_pages_meta.append(meta)
        xml_parts.append(
            f'<page n="{p}" source="{orig}" section="{sec}">\n{txt.strip()}\n</page>\n'
        )
    xml_parts.append("</doc>\n")
    xml_text = "\n".join(xml_parts)

    # Rebuild corpus/pages.zip with all 35 pages
    with zipfile.ZipFile(CORPUS_DIR / "pages.zip", "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in range(3, 38):
            pfile = PAGES_DIR / f"page_{p:02d}.txt"
            zf.write(pfile, arcname=f"pages/page_{p:02d}.txt")

    # Rebuild corpus/metadata.jsonl and corpus/ilokano_liturgy_corpus.txt
    meta_lines = [json.dumps(m, ensure_ascii=False) for m in all_pages_meta]
    (CORPUS_DIR / "metadata.jsonl").write_text("\n".join(meta_lines) + "\n", encoding="utf-8")
    (CORPUS_DIR / "ilokano_liturgy_corpus.txt").write_text(xml_text, encoding="utf-8")

    # Also write frozen copies inside release_v1
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    (RELEASE_DIR / "metadata_pp03_37.jsonl").write_text("\n".join(meta_lines) + "\n", encoding="utf-8")
    (RELEASE_DIR / "dayaw_liturgy_pp03_37.txt").write_text(xml_text, encoding="utf-8")
    return all_pages_meta


def write_final_workbook(
    all_rows: List[Dict[str, Any]],
    sheet_rows: Dict[str, List[Dict[str, Any]]],
) -> None:
    """Create Corpus_Manifest_Final.xlsx with Master_Manifest, cleaned tabs, Texts, and Tokenization_Rules."""
    wb = openpyxl.Workbook()
    # Remove default sheet later
    header_fill = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    wrap_top = Alignment(vertical="top", wrap_text=True)

    master_headers = [
        "item_id", "page_start", "page_end", "section", "service", "text_type",
        "variant", "speaker", "incipit", "included", "w/ communion",
        "reason_excluded", "tokens", "token_count", "notes",
    ]
    col_widths_master = [22, 10, 10, 11, 28, 13, 24, 10, 48, 10, 13, 16, 60, 12, 42]

    def populate_manifest_sheet(ws, rows: List[Dict[str, Any]]):
        for c, (h, w) in enumerate(zip(master_headers, col_widths_master), start=1):
            cell = ws.cell(row=1, column=c, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
            ws.column_dimensions[openpyxl.utils.get_column_letter(c)].width = w
        ws.freeze_panes = "A2"

        for r_idx, rec in enumerate(rows, start=2):
            vals = [
                rec["item_id"], rec["page_start"], rec["page_end"], rec["section"],
                rec["service"], rec["text_type"], rec["variant"], rec["speaker"],
                rec["incipit"], rec["included"], rec["w_communion"],
                rec["reason_excluded"], rec["tokens_str"], rec["token_count"],
                rec["notes"] or None,
            ]
            for c, val in enumerate(vals, start=1):
                cell = ws.cell(row=r_idx, column=c, value=val)
                cell.font = body_font
                cell.alignment = wrap_top

    ws_master = wb.active
    ws_master.title = "Master_Manifest"
    populate_manifest_sheet(ws_master, all_rows)

    for sheet_name, _ in MEMBER_SHEETS:
        ws_s = wb.create_sheet(title=sheet_name)
        populate_manifest_sheet(ws_s, sheet_rows[sheet_name])

    # Texts tab (137 included items in exact book order)
    ws_t = wb.create_sheet(title="Texts")
    t_headers = ["item_id", "raw_text", "token_count", "tokens"]
    t_widths = [24, 90, 12, 70]
    for c, (h, w) in enumerate(zip(t_headers, t_widths), start=1):
        cell = ws_t.cell(row=1, column=c, value=h)
        cell.font = header_font
        cell.fill = header_fill
        ws_t.column_dimensions[openpyxl.utils.get_column_letter(c)].width = w
    ws_t.freeze_panes = "A2"

    y_rows = [r for r in all_rows if r["included"] == "Y"]
    for idx, rec in enumerate(y_rows, start=2):
        for c, val in enumerate(
            [rec["item_id"], rec["raw_text"], rec["token_count"], rec["tokens_str"]], start=1
        ):
            cell = ws_t.cell(row=idx, column=c, value=val)
            cell.font = body_font
            cell.alignment = wrap_top

    # Tokenization_Rules tab
    ws_r = wb.create_sheet(title="Tokenization_Rules")
    r_headers = ["Rule ID", "Rule Name", "Specification", "Corpus Examples"]
    r_widths = [12, 32, 62, 42]
    for c, (h, w) in enumerate(zip(r_headers, r_widths), start=1):
        cell = ws_r.cell(row=1, column=c, value=h)
        cell.font = header_font
        cell.fill = header_fill
        ws_r.column_dimensions[openpyxl.utils.get_column_letter(c)].width = w

    rules_data = [
        ("Rule 1", "Diplomatic Orthography Preservation",
         "Retain historical Spanish-influenced letters (c/qu) and printed casing untouched in surface tokens.",
         "cadacami, caasiannacami, Ken-ca, Kenca"),
        ("Rule 2", "Strip Structural Verse Numerals",
         "Strip standalone stanza numbers (e.g., 1., 2., 14..17) in canticles/hymns before word tokenization; track count separately.",
         "1. Umaycayo -> Umaycayo (stripped=1)"),
        ("Rule 3", "Preserve Internal Hyphens",
         "Keep reduplication, glottal-stop, and compound hyphens intact as single morphological word tokens.",
         "ay-ayatec, liw-liwaem, Mannacabalin-amin, Jesu-Cristo, Ken-ca"),
        ("Rule 4", "Preserve Clitic Contractions",
         "Keep leading, internal, and trailing apostrophes attached to contracted host/clitic forms.",
         "'ti, 'cuam, Talna't, Corderot', 'Sublim, gaput', dinacam'"),
        ("Rule 5", "Strip Outer Delimiting Punctuation",
         "Remove sentence/clause punctuation (. , ; : ! ?) outside tokens via regex '?[A-Za-z]+(?:[-'][A-Za-z]+)*'?.",
         "Apo, caasyannacam! -> Apo | caasyannacam"),
    ]
    for idx, row_vals in enumerate(rules_data, start=2):
        for c, val in enumerate(row_vals, start=1):
            cell = ws_r.cell(row=idx, column=c, value=val)
            cell.font = body_font
            cell.alignment = wrap_top

    wb.save(RELEASE_DIR / "Corpus_Manifest_Final.xlsx")


def write_release_files(all_rows: List[Dict[str, Any]]) -> None:
    """Write JSONL, CSVs, running text, TOKENIZATION_RULES.md, and README.md into release_v1."""
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    y_rows = [r for r in all_rows if r["included"] == "Y"]

    # 1. dayaw_corpus.jsonl (137 included items)
    jsonl_lines = []
    for rec in y_rows:
        obj = {
            "item_id": rec["item_id"],
            "page_start": rec["page_start"],
            "page_end": rec["page_end"],
            "section": rec["section"],
            "service": rec["service"],
            "text_type": rec["text_type"],
            "variant": rec["variant"],
            "speaker": rec["speaker"],
            "incipit": rec["incipit"],
            "included": rec["included"],
            "w_communion": rec["w_communion"],
            "raw_text": rec["raw_text"],
            "tokens": rec["tokens_list"],
            "token_count": rec["token_count"],
            "raw_whitespace_words": rec["raw_whitespace_words"],
            "stanza_markers_stripped": rec["stanza_markers_stripped"],
            "char_count": rec["char_count"],
            "notes": rec["notes"],
        }
        jsonl_lines.append(json.dumps(obj, ensure_ascii=False))
    (RELEASE_DIR / "dayaw_corpus.jsonl").write_text("\n".join(jsonl_lines) + "\n", encoding="utf-8")

    # 2. dayaw_manifest_all.csv (239 rows)
    all_fields = [
        "item_id", "page_start", "page_end", "section", "service", "text_type",
        "variant", "speaker", "incipit", "included", "w/ communion",
        "reason_excluded", "tokens", "token_count", "notes",
    ]
    with open(RELEASE_DIR / "dayaw_manifest_all.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(all_fields)
        for rec in all_rows:
            writer.writerow([
                rec["item_id"], rec["page_start"], rec["page_end"], rec["section"],
                rec["service"], rec["text_type"], rec["variant"], rec["speaker"],
                rec["incipit"], rec["included"], rec["w_communion"],
                rec["reason_excluded"], rec["tokens_str"], rec["token_count"],
                rec["notes"],
            ])

    # 3. dayaw_included.csv (137 rows)
    inc_fields = [
        "item_id", "page_start", "page_end", "section", "service", "text_type",
        "variant", "speaker", "w/ communion", "raw_text", "tokens",
        "token_count", "raw_whitespace_words", "stanza_markers_stripped",
    ]
    with open(RELEASE_DIR / "dayaw_included.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(inc_fields)
        for rec in y_rows:
            writer.writerow([
                rec["item_id"], rec["page_start"], rec["page_end"], rec["section"],
                rec["service"], rec["text_type"], rec["variant"], rec["speaker"],
                rec["w_communion"], rec["raw_text"], rec["tokens_str"],
                rec["token_count"], rec["raw_whitespace_words"],
                rec["stanza_markers_stripped"],
            ])

    # 4. dayaw_running_text.txt (clean continuous spoken running text grouped by service)
    service_titles = {
        "SERVICE_1_MASS_NO_COMMUNION": "=== SERVICE 1: MASS WITHOUT COMMUNION (pp. 3-11) ===",
        "SERVICE_2_MASS_WITH_COMMUNION": "=== SERVICE 2: MASS WITH COMMUNION (pp. 12-26) ===",
        "SERVICE_3_MORNING_MATINS": "=== SERVICE 3: MORNING SERVICE / MATINS (pp. 27-33) ===",
        "SERVICE_4_EVENING_VESPERS": "=== SERVICE 4: EVENING SERVICE / VESPERS (pp. 34-37) ===",
    }
    running_parts: List[str] = []
    cur_svc = None
    for rec in y_rows:
        if rec["service"] != cur_svc:
            cur_svc = rec["service"]
            running_parts.append(service_titles[cur_svc])
        tag = f"[{rec['item_id']} | {rec['speaker']} | {rec['text_type']}"
        if rec["variant"] != "-":
            tag += f" | variant={rec['variant']}"
        tag += "]"
        running_parts.append(f"{tag}\n{rec['raw_text']}")
    (RELEASE_DIR / "dayaw_running_text.txt").write_text("\n\n".join(running_parts) + "\n", encoding="utf-8")

    # 5. Stats summary for TOKENIZATION_RULES.md and README.md
    total_tokens = sum(r["token_count"] for r in y_rows)
    total_ws = sum(r["raw_whitespace_words"] for r in y_rows)
    total_stripped = sum(r["stanza_markers_stripped"] for r in y_rows)
    vocab = len({t.lower() for r in y_rows for t in r["tokens_list"]})

    tok_md = f"""# DAYAW v1.0 Tokenization Rules

1. **Diplomatic Orthography Preservation:** Historical Spanish-influenced spelling (`c`/`qu`) and printed casing are preserved verbatim in surface tokens (e.g., `cadacami`, `caasiannacami`, `Ken-ca`, `Kenca`).
2. **Strip Structural Verse Numerals:** Standalone stanza markers in versified canticles (`1.`, `2.`, `14`–`17` in *Venite*, *Te Deum*, and *Nunc Dimittis*) are removed prior to word counting (`{total_stripped}` markers stripped across the corpus).
3. **Preserve Internal Hyphens:** Reduplication, glottal-stop, and compound hyphens are kept inside single morphological tokens (`ay-ayatec`, `liw-liwaem`, `Mannacabalin-amin`, `Jesu-Cristo`, `rag-ot'`, `Ken-ca`, `i-ta`).
4. **Preserve Clitic Contractions:** Leading, internal, and trailing apostrophes remain attached to their host or reduced clitic forms (`'ti`, `'cuam`, `'diay`, `Talna't`, `Corderot'`, `'Sublim`, `dinacam'`).
5. **Strip Outer Delimiting Punctuation:** Sentence/clause punctuation (`. , ; : ! ?`) is removed via `'?[A-Za-z]+(?:[-'][A-Za-z]+)*'?`, yielding **{total_tokens:,}** linguistic tokens across **{len(y_rows)}** spoken items (**{total_ws:,}** raw whitespace words; **{vocab:,}** lowercased unique types).
"""
    (RELEASE_DIR / "TOKENIZATION_RULES.md").write_text(tok_md, encoding="utf-8")

    svc_counts = Counter(r["service"] for r in y_rows)
    svc_tokens = Counter()
    for r in y_rows:
        svc_tokens[r["service"]] += r["token_count"]

    readme_md = f"""# DAYAW Corpus v1.0 (Release Bundle)

**Source:** *Ti Himnario Luterano* (1994 reprint, Manila), Liturgical Section pp. 3–37 (`Urnos ti Panagdaydayaw`).

## Summary Statistics (Verified v1.0)
- **Total Annotated Manifest Items:** {len(all_rows)} ({len(y_rows)} Included `Y`, {len(all_rows) - len(y_rows)} Excluded `N`)
- **Total Raw Whitespace Words (`Included=Y`):** {total_ws:,}
- **Stanza Verse Numerals Stripped:** {total_stripped}
- **Total Linguistic Tokens (`Included=Y`):** {total_tokens:,}
- **Lowercased Vocabulary Size ($V$):** {vocab:,}
- **Services Covered:**
  - Service 1 — Mass without Communion (pp. 3–11): {svc_counts['SERVICE_1_MASS_NO_COMMUNION']} items, {svc_tokens['SERVICE_1_MASS_NO_COMMUNION']:,} tokens
  - Service 2 — Mass with Communion (pp. 12–26): {svc_counts['SERVICE_2_MASS_WITH_COMMUNION']} items, {svc_tokens['SERVICE_2_MASS_WITH_COMMUNION']:,} tokens
  - Service 3 — Morning Service / Matins (pp. 27–33): {svc_counts['SERVICE_3_MORNING_MATINS']} items, {svc_tokens['SERVICE_3_MORNING_MATINS']:,} tokens
  - Service 4 — Evening Service / Vespers (pp. 34–37): {svc_counts['SERVICE_4_EVENING_VESPERS']} items, {svc_tokens['SERVICE_4_EVENING_VESPERS']:,} tokens

## Files
- `Corpus_Manifest_Final.xlsx` — Master workbook (`Master_Manifest`, cleaned member tabs, `Texts`, `Tokenization_Rules`)
- `dayaw_corpus.jsonl` — 137 included items with metadata, `raw_text`, and `tokens` array
- `dayaw_manifest_all.csv` — All 239 manifest rows (included + excluded)
- `dayaw_included.csv` — 137 included items in tabular form
- `dayaw_running_text.txt` — Continuous spoken running text grouped by service
- `dayaw_liturgy_pp03_37.txt` & `metadata_pp03_37.jsonl` — Complete XML-tagged pp. 3–37 text and page metadata
- `TOKENIZATION_RULES.md` — Formal tokenization specification
"""
    (RELEASE_DIR / "README.md").write_text(readme_md, encoding="utf-8")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    all_rows, sheet_rows, final_texts = load_and_reconcile()
    pages_3_11 = build_pages_3_to_11()
    pages_meta = write_page_exports(pages_3_11)
    write_final_workbook(all_rows, sheet_rows)
    write_release_files(all_rows)

    y_rows = [r for r in all_rows if r["included"] == "Y"]
    n_rows = [r for r in all_rows if r["included"] == "N"]
    total_tokens = sum(r["token_count"] for r in y_rows)
    total_ws = sum(r["raw_whitespace_words"] for r in y_rows)
    total_stripped = sum(r["stanza_markers_stripped"] for r in y_rows)

    print("=== DAYAW Corpus v1.0 Build Verified ===")
    print(f"Total manifest rows : {len(all_rows)} (Included Y={len(y_rows)}, Excluded N={len(n_rows)})")
    print(f"Unique item_ids     : {len({r['item_id'] for r in all_rows})}")
    print(f"Texts synced        : {len(final_texts)}")
    print(f"Pages exported      : {len(pages_meta)} (pp. {pages_meta[0]['page']}..{pages_meta[-1]['page']})")
    print(f"Whitespace words    : {total_ws}")
    print(f"Stanza nums stripped: {total_stripped}")
    print(f"Linguistic tokens   : {total_tokens}")
    print(f"Y text_type counts  : {dict(Counter(r['text_type'] for r in y_rows))}")
    print(f"N text_type counts  : {dict(Counter(r['text_type'] for r in n_rows))}")
    print(f"Y speaker counts    : {dict(Counter(r['speaker'] for r in y_rows))}")
    print(f"w/ communion counts : {dict(Counter(r['w_communion'] for r in all_rows))}")
    print(f"Release folder      : {RELEASE_DIR}")


if __name__ == "__main__":
    main()
