"""Shared tokenization, orthographic classification, and normalization utilities for DAYAW."""
from __future__ import annotations

import re
from typing import Tuple, List, Dict

# Regex to strip standalone hymn/canticle verse numerals (e.g., "1.", "2.", "14".."17", "1")
STANZA_NUMERAL_RE = re.compile(r"(?:^|(?<=\s))\d+\.?(?=\s|$)")

# Token extraction regex: keeps leading/trailing/internal apostrophes and internal hyphens
TOKEN_RE = re.compile(r"'?[A-Za-z]+(?:[-'][A-Za-z]+)*'?")

# Transparent inventory of Spanish/Latin/Ecclesiastical loanwords & hybrid forms in DAYAW
# Separated into:
# 1) Loans where 'c' represents /s/ (before e/i) or 'sc' -> MUST NEVER convert c->k
# 2) Unassimilated Spanish/Latin/Proper nouns where 'c' represents /k/ in ecclesiastical print
# 3) Naturalized / hybrid loanwords where 'c' is part of an Ilocano affix or naturalized loan
LOANS_C_AS_S = {
    "bendicion", "bendicionam", "bendicionannaca", "bendicionmo",
    "benbendicion", "pamendicionmo", "nabendicioanan",
    "gracia", "graciam", "graciana",
    "incienso", "nacion", "poncio", "discipulusna",
}

LOANS_C_PRESERVED_ROOTS = {
    "apostolica", "carne", "congreso", "copa", "cordero", "corderot'",
    "cristiana", "cristianos", "cristo", "cruz", "doctrina",
    "escuelami", "jesu-cristo", "na-cristianoan", "nacristianoan", "republica",
    "sacramento",
}

# Hybrid words containing both a preserved loan stem and a native Ilocano c-affix/suffix
HYBRID_NORM_OVERRIDES: Dict[str, str] = {
    "macatrabajo": "makatrabajo",
    "cantaantayo": "kantaantayo",
    # 'bendicion-' is Spanish root (/s/), '-annaca' is native Ilocano '-annaka'
    "bendicionannaca": "bendicionannaka",
}


def tokenize_ilocano(text: str) -> Tuple[List[str], int]:
    """Apply the 5 formal DAYAW tokenization rules to an included liturgical text.

    Returns (tokens, stripped_numeral_count).
    """
    numeral_matches = STANZA_NUMERAL_RE.findall(text)
    cleaned = STANZA_NUMERAL_RE.sub(" ", text)
    tokens = TOKEN_RE.findall(cleaned)

    # Verification invariant: zero alphabetic characters lost
    raw_alpha = "".join(re.findall(r"[A-Za-z]+", cleaned))
    tok_alpha = "".join(re.findall(r"[A-Za-z]+", "".join(tokens)))
    assert raw_alpha == tok_alpha, (
        f"Tokenizer dropped alphabetic chars: {len(raw_alpha)} vs {len(tok_alpha)}"
    )
    return tokens, len(numeral_matches)


def is_loan_or_c_as_s(lower_tok: str) -> bool:
    """Return True if token's 'c' belongs strictly to a Spanish/Latin loanword."""
    return lower_tok in LOANS_C_AS_S or lower_tok in LOANS_C_PRESERVED_ROOTS


def classify_token_orthography(token: str) -> str:
    """Classify a token's k/c/qu orthography pattern.

    Categories:
      - 'loan_only': Spanish/ecclesiastical loanword (c=/s/ or preserved c=/k/ stem)
      - 'both_native_c_and_k': transitional hybrid token with BOTH native 'c' and 'k' (e.g. patibkerennac)
      - 'archaic_c_qu_only': native (or hybrid affix) token using 'c'/'qu' without 'k'
      - 'modern_k_only': token using modern 'k' without native 'c'/'qu'
      - 'neutral': token containing neither 'c', 'q', nor 'k'
    """
    low = token.lower()
    if low not in HYBRID_NORM_OVERRIDES and (low in LOANS_C_AS_S or low in LOANS_C_PRESERVED_ROOTS):
        return "loan_only"

    # Strip preserved loan stems for hybrid words
    check = low
    if low == "bendicionannaca":
        check = "annaca"
    elif low == "macatrabajo":
        check = "maca"

    has_c_or_q = ("c" in check) or ("q" in check)
    has_k = "k" in check

    if has_c_or_q and has_k:
        return "both_native_c_and_k"
    if has_c_or_q:
        return "archaic_c_qu_only"
    if has_k:
        return "modern_k_only"
    return "neutral"


def _match_case(original: str, normalized_lower: str) -> str:
    """Transfer simple capitalization (ALL CAPS, Title Case, lowercase) to normalized form."""
    if not original:
        return normalized_lower
    letters_orig = [ch for ch in original if ch.isalpha()]
    if letters_orig and all(ch.isupper() for ch in letters_orig):
        return normalized_lower.upper()
    # Preserve character-by-character casing when length matches (true for c->k)
    if len(original) == len(normalized_lower):
        out = []
        for o, n in zip(original, normalized_lower):
            out.append(n.upper() if o.isupper() else n)
        return "".join(out)
    if original[0].isupper():
        return normalized_lower[0].upper() + normalized_lower[1:]
    return normalized_lower


def normalize_archaic_ilocano(token: str) -> str:
    """Normalize archaic Spanish-influenced Ilocano c/qu -> k while preserving loanwords."""
    low = token.lower()
    if low in HYBRID_NORM_OVERRIDES:
        return _match_case(token, HYBRID_NORM_OVERRIDES[low])
    if low in LOANS_C_AS_S or low in LOANS_C_PRESERVED_ROOTS:
        return token

    # General native Ilocano rule: que/qui -> ke/ki, remaining c -> k (not ch, though ch is absent)
    norm = re.sub(r"qu([ei])", r"k\1", low)
    norm = norm.replace("c", "k")
    return _match_case(token, norm)


def normalize_text_archaic(text: str) -> str:
    """Normalize archaic native Ilocano c/qu -> k across a multi-word string."""
    return TOKEN_RE.sub(lambda m: normalize_archaic_ilocano(m.group(0)), text)
