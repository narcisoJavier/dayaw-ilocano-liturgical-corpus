"""Export responsible public-release metadata (incipits only) for DAYAW v1.0.

Matches the Fair Use / responsible-release commitment in the DAYAW paper:
  - Exports `data/dayaw_manifest_public.csv` (239 rows, NO `raw_text`, NO `tokens` list,
    and all `Included=Y` incipits capped at <= 8 words).
  - Exports `data/dayaw_manifest_public.xlsx` (`Public_Manifest` + `Tokenization_Rules`).
  - Exports `data/metadata_pp03_37_public.jsonl` (page-level word/char counts, no raw scan filenames).
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
RELEASE_DIR = ROOT / "corpus" / "release_v1"
DATA_DIR = ROOT / "data"

PUBLIC_HEADERS = [
    "item_id",
    "page_start",
    "page_end",
    "section",
    "service",
    "text_type",
    "variant",
    "speaker",
    "incipit",
    "included",
    "w/ communion",
    "reason_excluded",
    "token_count",
    "notes",
]

COL_WIDTHS = [22, 10, 10, 11, 28, 13, 24, 10, 48, 10, 13, 16, 12, 42]


def cap_incipit(text: str, included: str, max_words: int = 8) -> str:
    """Truncate spoken (Included=Y) incipits to <= max_words for responsible Fair Use release."""
    flat = " ".join(str(text or "").split())
    if included != "Y":
        return flat
    words = flat.split()
    if len(words) <= max_words:
        return flat
    return " ".join(words[:max_words]).rstrip(",;:") + "…"


def export_public_manifest() -> List[Dict[str, Any]]:
    src_csv = RELEASE_DIR / "dayaw_manifest_all.csv"
    assert src_csv.exists(), f"Missing {src_csv}; run scripts/build_dayaw_corpus.py first."

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(src_csv, encoding="utf-8") as f:
        raw_rows = list(csv.DictReader(f))

    assert len(raw_rows) == 239, f"Expected 239 manifest rows, got {len(raw_rows)}"

    pub_rows: List[Dict[str, Any]] = []
    for r in raw_rows:
        inc = r["included"].strip().upper()
        pub_inc = cap_incipit(r["incipit"], inc, max_words=8)
        if inc == "Y":
            assert len(pub_inc.split()) <= 8, f"Incipit exceeded 8 words for {r['item_id']}: {pub_inc!r}"
        pub_rows.append({
            "item_id": r["item_id"].strip(),
            "page_start": int(r["page_start"]),
            "page_end": int(r["page_end"]),
            "section": r["section"].strip(),
            "service": r["service"].strip(),
            "text_type": r["text_type"].strip(),
            "variant": r["variant"].strip() or "-",
            "speaker": r["speaker"].strip() or "-",
            "incipit": pub_inc,
            "included": inc,
            "w/ communion": r["w/ communion"].strip(),
            "reason_excluded": r["reason_excluded"].strip() or "-",
            "token_count": int(r["token_count"]),
            "notes": r["notes"].strip(),
        })

    assert all(r["item_id"] for r in pub_rows), "Blank item_id found!"
    assert "raw_text" not in PUBLIC_HEADERS and "tokens" not in PUBLIC_HEADERS

    out_csv = DATA_DIR / "dayaw_manifest_public.csv"
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=PUBLIC_HEADERS)
        writer.writeheader()
        writer.writerows(pub_rows)

    # Export styled Excel workbook
    wb = openpyxl.Workbook()
    header_fill = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    wrap_top = Alignment(vertical="top", wrap_text=True)

    ws = wb.active
    ws.title = "Public_Manifest"
    for c, (h, w) in enumerate(zip(PUBLIC_HEADERS, COL_WIDTHS), start=1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[openpyxl.utils.get_column_letter(c)].width = w
    ws.freeze_panes = "A2"

    for r_idx, row in enumerate(pub_rows, start=2):
        for c_idx, h in enumerate(PUBLIC_HEADERS, start=1):
            val = row[h] if (h != "notes" or row[h]) else None
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = body_font
            cell.alignment = wrap_top

    ws_r = wb.create_sheet(title="Tokenization_Rules")
    r_headers = ["Rule ID", "Rule Name", "Specification", "Corpus Examples"]
    r_widths = [12, 32, 62, 42]
    for c, (h, w) in enumerate(zip(r_headers, r_widths), start=1):
        cell = ws_r.cell(row=1, column=c, value=h)
        cell.font = header_font
        cell.fill = header_fill
        ws_r.column_dimensions[openpyxl.utils.get_column_letter(c)].width = w

    rules_data = [
        ("Rule 1", "Strip Stanza Verse Numerals",
         "Remove standalone hymn/canticle stanza numbers (1., 2., 14-17) prior to token counting (31 stripped).",
         "1. Umaycayo -> Umaycayo"),
        ("Rule 2", "Retain Original Diplomatic Spelling",
         "No spelling normalization is applied; variant pairs (kenca/kenka, caasyannacami/caasyannakami) stay distinct.",
         "cadacami, caasyannacami, Kenca, Kenka"),
        ("Rule 3", "Retain Apostrophes Inside Tokens",
         "Keep leading, internal, and trailing apostrophes attached to contracted host/clitic forms.",
         "'ti, 'cuam, Talna't, Corderot', cadacam', ng'aldaw"),
        ("Rule 4", "Retain Word-Internal Hyphens",
         "Keep reduplication, glottal-stop, and compound hyphens intact as single tokens.",
         "ay-ayatec, tan-oc, salun-at, Jesu-Cristo, Ken-ca"),
        ("Rule 5", "No Morphological Segmentation",
         "Treat each printed word (outer punctuation stripped) as one token without splitting affixes.",
         "pannacaiparangarang -> 1 token (4,211 total)"),
    ]
    for idx, vals in enumerate(rules_data, start=2):
        for c, v in enumerate(vals, start=1):
            cell = ws_r.cell(row=idx, column=c, value=v)
            cell.font = body_font
            cell.alignment = wrap_top

    wb.save(DATA_DIR / "dayaw_manifest_public.xlsx")
    return pub_rows


def export_public_page_metadata() -> List[Dict[str, Any]]:
    src_meta = RELEASE_DIR / "metadata_pp03_37.jsonl"
    assert src_meta.exists(), f"Missing {src_meta}"
    out_records = []
    for line in src_meta.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        out_records.append({
            "page": rec["page"],
            "section": rec["section"],
            "word_count": rec["word_count"],
            "char_count": rec["char_count"],
        })
    assert len(out_records) == 35, f"Expected 35 page records, got {len(out_records)}"
    (DATA_DIR / "metadata_pp03_37_public.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in out_records) + "\n",
        encoding="utf-8",
    )
    return out_records


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    pub_rows = export_public_manifest()
    meta_rows = export_public_page_metadata()
    y_cnt = sum(1 for r in pub_rows if r["included"] == "Y")
    n_cnt = sum(1 for r in pub_rows if r["included"] == "N")
    tok_sum = sum(r["token_count"] for r in pub_rows)
    print(f"Exported public manifest: {len(pub_rows)} rows (Y={y_cnt}, N={n_cnt}, tokens={tok_sum})")
    print(f"Exported page metadata  : {len(meta_rows)} pages (pp. {meta_rows[0]['page']}..{meta_rows[-1]['page']})")


if __name__ == "__main__":
    main()
