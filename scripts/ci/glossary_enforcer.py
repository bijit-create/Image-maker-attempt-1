#!/usr/bin/env python3
"""
NCERT Glossary Enforcer
- Reads a glossary CSV (source,target[,protected]) for a target language.
- Detects which SOURCE terms appear in the ORIGINAL SVG/text.
- Requires corresponding TARGET terms to appear in the TRANSLATED SVG/text.
- Fails CI if any required protected term is missing or mismatched.

Glossary CSV expectations:
  header: source,target[,protected]
  protected: 1/true/TRUE/y/yes (defaults to protected if column missing)

Usage:
  python scripts/ci/glossary_enforcer.py \
      --glossary docs/context/glossary/ncert_glossary_en_hi.csv \
      --original ./samples/original.svg \
      --translated ./build/translated.svg \
      --json-report ./artifacts/glossary_report.json
"""
import argparse, csv, json, sys, re, pathlib
from typing import Dict, List, Tuple

TRUE_SET = {"1","true","y","yes","t"}

def _read_text(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")

def _is_svg(path: pathlib.Path) -> bool:
    return path.suffix.lower() == ".svg"

def _extract_text_from_svg(svg_text: str) -> str:
    # Very light extraction: strip tags, keep text content
    return re.sub(r"<[^>]+>", " ", svg_text)

def _load_glossary(path: pathlib.Path) -> List[Tuple[str,str,bool]]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            src = (row.get("source") or row.get("en") or row.get("src") or "").strip()
            tgt = (row.get("target") or row.get("hi") or row.get("bn") or row.get("tgt") or "").strip()
            if not src or not tgt:
                continue
            prot_col = row.get("protected")
            protected = True if prot_col is None else (prot_col.strip().lower() in TRUE_SET)
            rows.append((src, tgt, protected))
    return rows

def _terms_used_in_original(glossary: List[Tuple[str,str,bool]], original_text: str) -> List[Tuple[str,str,bool]]:
    used = []
    low = original_text.lower()
    for src, tgt, protected in glossary:
        if src.lower() in low:
            used.append((src, tgt, protected))
    return used

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glossary", type=pathlib.Path, required=True)
    ap.add_argument("--original", type=pathlib.Path, required=True)
    ap.add_argument("--translated", type=pathlib.Path, required=True)
    ap.add_argument("--json-report", type=pathlib.Path, default=None)
    args = ap.parse_args()

    if not args.glossary.exists():
        print(f"Error: Glossary file not found: {args.glossary}")
        sys.exit(1)

    if not args.original.exists():
        print(f"Error: Original file not found: {args.original}")
        sys.exit(1)

    if not args.translated.exists():
        print(f"Error: Translated file not found: {args.translated}")
        sys.exit(1)

    glossary = _load_glossary(args.glossary)

    orig_raw = _read_text(args.original)
    tran_raw = _read_text(args.translated)

    if _is_svg(args.original):
        orig_text = _extract_text_from_svg(orig_raw)
    else:
        orig_text = orig_raw

    if _is_svg(args.translated):
        tran_text = _extract_text_from_svg(tran_raw)
    else:
        tran_text = tran_raw

    used_terms = _terms_used_in_original(glossary, orig_text)

    missing: List[Dict] = []
    mismatches: List[Dict] = []

    lower_tran = tran_text.lower()

    for src, tgt, protected in used_terms:
        # Enforce presence of TARGET form in translated
        if tgt.strip() and tgt.strip().lower() not in lower_tran:
            missing.append({"source": src, "expected_target": tgt, "protected": protected})

    report = {
        "original": str(args.original),
        "translated": str(args.translated),
        "glossary": str(args.glossary),
        "checked_terms": len(used_terms),
        "missing_or_mismatched": missing,
        "status": "pass" if len(missing) == 0 else "fail"
    }

    if args.json_report:
        args.json_report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    # If any missing protected term -> fail
    if any(m["protected"] for m in missing):
        print("[Glossary] ❌ Missing protected terms.")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        sys.exit(1)

    if len(missing) > 0:
        print("[Glossary] ⚠️ Missing non-protected terms (warning).")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        # Optional: treat as soft fail (exit 0) or strict fail (exit 1). Choose strict:
        sys.exit(1)

    print("[Glossary] ✅ All required terms present.")
    sys.exit(0)

if __name__ == "__main__":
    main()
