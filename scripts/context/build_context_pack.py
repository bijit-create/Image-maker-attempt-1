#!/usr/bin/env python3
"""
Builds a compact JSON context pack for Cursor:
- Repo map (key files + exports)
- Domain rules & constraints (summarized)
- NCERT glossary heads (protected terms)
- Language contexts (fonts, shaping, etc.)
- Quality gates & perf targets

Outputs: ./context_pack.json (keep <30–60KB)
"""
import json, re, os, sys, pathlib
from typing import Dict, Any, List

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "context"
GLOSSARY = DOCS / "glossary"
OUT = ROOT / "context_pack.json"

def read_text(path: pathlib.Path, max_chars=8000) -> str:
    if not path.exists(): return ""
    t = path.read_text(encoding="utf-8", errors="ignore")
    return t[:max_chars]

def head_terms_from_csv(path: pathlib.Path, n=80) -> List[str]:
    if not path.exists(): return []
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    out = []
    for i, line in enumerate(lines[1:]):  # skip header
        parts = [p.strip() for p in line.split(",")]
        if parts:
            out.append(parts[0])
        if len(out) >= n: break
    return out

def repo_map() -> Dict[str, Any]:
    # minimal map to keep context small
    key_files = [
        "backend/services/translation_service.py",
        "backend/services/context_manager.py",
        "frontend/components/TranslationInterface.tsx",
        "shared/types/translation.ts",
    ]
    items = {}
    for rel in key_files:
        p = ROOT / rel
        items[rel] = read_text(p, max_chars=3000)
    return {"key_files": items}

def load_domain_rules() -> Dict[str, str]:
    return {
        "architecture": read_text(DOCS / "architecture.md", max_chars=4000),
        "constraints": read_text(DOCS / "constraints.md", max_chars=2000),
        "quality_gates": read_text(DOCS / "quality_gates.md", max_chars=2500),
        "domain_rules_notepad": read_text(ROOT / "cursor" / "notepads" / "01_domain_rules.md", 1500),
    }

def language_contexts() -> List[Dict[str, Any]]:
    contexts = []
    for csv in GLOSSARY.glob("ncert_glossary_*.csv"):
        lang = csv.stem.split("_")[-1]
        contexts.append({
            "lang": lang,
            "fonts": ["Noto Sans", "Noto Serif", "Noto Sans <script>"],
            "shapingEngine": "harfbuzz",
            "glossaryPath": str(csv.relative_to(ROOT)),
            "protectedTermsSample": head_terms_from_csv(csv, n=50),
        })
    return contexts

def quality_targets() -> Dict[str, Any]:
    return {
        "terminology_accuracy": "100% (protected terms)",
        "visual_fidelity": ">= 99% geometry preservation",
        "script_rendering": "Indic shaping verified (unit tests)",
        "context_assembly_p95": "< 50ms",
        "processing_speed_avg": "< 30s"
    }

def build() -> Dict[str, Any]:
    pack = {
        "meta": {
            "name": "Educational Translation Context Pack",
            "version": 1
        },
        "repo_map": repo_map(),
        "domain": load_domain_rules(),
        "language_contexts": language_contexts(),
        "quality_targets": quality_targets(),
        "notes": "Keep this pack small; Cursor will pin this alongside notepads."
    }
    return pack

if __name__ == "__main__":
    pack = build()
    OUT.write_text(json.dumps(pack, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT}")
