import re
import sys
import unicodedata
from typing import List

# -------- basic normalization --------

def normalize_unicode(text: str) -> str:
    return unicodedata.normalize("NFC", text).replace("\u00a0", " ")

def normalize_line_whitespace(line: str) -> str:
    line = re.sub(r"\s+", " ", line)
    return line.strip()

# -------- image metadata removal --------

IMAGE_LINE_RE = re.compile(r"!\[.*?\]\(.*?\)")

# -------- dates & bullets --------

# e.g. 26.03.25, 26/03/2025, 26-03-25
DATE_RE = re.compile(r"\b(\d{1,2}[./-]\d{1,2}(?:[./-]\d{2,4})?)\b")

def strip_dates_from_line(line: str) -> str:
    line = DATE_RE.sub("", line)
    return normalize_line_whitespace(line)

def strip_bullet_prefix(line: str) -> str:
    # remove leading bullet-like markers
    return re.sub(r"^\s*[-•*+]+\s*", "", line)

# -------- numeric / noise token stripping --------

NOISE_WORDS = {w.lower() for w in ["Org", "No", "MVA", "VAT", "Total", "Sum", "Card"]}

def strip_numeric_and_noise_tokens(line: str) -> str:
    tokens = line.split()
    keep: List[str] = []

    for tok in tokens:
        # strip some punctuation just for analysis
        core = tok.strip(",.%:-")
        letters = sum(c.isalpha() for c in core)
        digits = sum(c.isdigit() for c in core)
        stars = core.count("*")

        # 1) card numbers / masked numbers
        if stars >= 4:
            continue

        # 2) pure punctuation/symbol tokens
        if letters == 0 and digits == 0:
            continue

        # 3) pure numbers
        if letters == 0 and digits > 0:
            continue

        # 4) mixed alnum, but mostly digits
        if digits > 0 and letters > 0:
            ratio = letters / (letters + digits)
            if ratio < 0.4:   # tweakable
                continue

        # 5) long numeric-like tokens
        if digits >= 4 and letters == 0:
            continue

        # 6) currency codes
        if core.upper() in {"NOK", "USD", "EUR", "GBP"}:
            continue

        # 7) common admin noise words (optional)
        if core.lower().rstrip(".") in NOISE_WORDS:
            continue

        keep.append(tok)

    return " ".join(keep)

# -------- keep only textual lines --------

def keep_textual_lines(lines: List[str]) -> List[str]:
    out = []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        if any(ch.isalpha() for ch in ln):
            out.append(ln)
    return out

# -------- soft titlecase for screaming tokens --------

def soft_titlecase_tokens(line: str) -> str:
    toks = line.split()
    out = []
    for tok in toks:
        if tok.isupper() and len(tok) > 3:
            out.append(tok.title())
        else:
            out.append(tok)
    return " ".join(out)

# -------- main pipeline --------

def strict_ocr_cleanup(text: str) -> str:
    text = normalize_unicode(text)

    # split & basic whitespace cleanup
    lines = [normalize_line_whitespace(ln) for ln in text.splitlines()]

    # drop pure image-metadata lines
    lines = [ln for ln in lines if not IMAGE_LINE_RE.fullmatch(ln.strip())]

    processed = []
    for ln in lines:
        ln = strip_bullet_prefix(ln)
        ln = strip_dates_from_line(ln)
        ln = strip_numeric_and_noise_tokens(ln)
        ln = normalize_line_whitespace(ln)
        if ln:
            processed.append(ln)

    lines = keep_textual_lines(processed)
    final = [soft_titlecase_tokens(ln) for ln in lines]
    return "\n".join(final)

# -------- demo --------
if __name__ == "__main__":
    raw_ocr = sys.stdin.read()
    result = strict_ocr_cleanup(raw_ocr)
    print(result)