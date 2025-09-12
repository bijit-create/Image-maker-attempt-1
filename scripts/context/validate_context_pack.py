#!/usr/bin/env python3
"""
Validates context pack JSON for required fields and size constraints.
Ensures pack is ready for Cursor consumption.
"""
import json, sys, pathlib
from typing import Dict, Any, List

ROOT = pathlib.Path(__file__).resolve().parents[1]
PACK_FILE = ROOT / "context_pack.json"

REQUIRED_FIELDS = [
    "meta.name",
    "meta.version",
    "repo_map",
    "domain.architecture",
    "domain.constraints",
    "domain.quality_gates",
    "language_contexts",
    "quality_targets"
]

MAX_SIZE_KB = 60  # Keep under 60KB for Cursor performance
MAX_INDIVIDUAL_FILE_CHARS = 3000  # Max chars per file excerpt

def validate_field_exists(data: Dict[str, Any], field_path: str) -> bool:
    """Check if nested field exists in data structure"""
    keys = field_path.split('.')
    current = data

    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return False

    return True

def validate_file_sizes(pack: Dict[str, Any]) -> List[str]:
    """Validate that individual file excerpts aren't too large"""
    warnings = []

    if "repo_map" in pack and "key_files" in pack["repo_map"]:
        for file_path, content in pack["repo_map"]["key_files"].items():
            if isinstance(content, str) and len(content) > MAX_INDIVIDUAL_FILE_CHARS:
                warnings.append(
                    f"File {file_path} excerpt too large: {len(content)} chars "
                    f"(max: {MAX_INDIVIDUAL_FILE_CHARS})"
                )

    return warnings

def validate_glossary_paths(pack: Dict[str, Any]) -> List[str]:
    """Validate that glossary file paths exist"""
    errors = []

    if "language_contexts" in pack:
        for context in pack["language_contexts"]:
            if "glossaryPath" in context:
                path = ROOT / context["glossaryPath"]
                if not path.exists():
                    errors.append(f"Glossary file not found: {path}")

    return errors

def validate_size(pack: Dict[str, Any]) -> List[str]:
    """Validate total pack size"""
    errors = []

    # Calculate size
    pack_json = json.dumps(pack, ensure_ascii=False, separators=(',', ':'))
    size_kb = len(pack_json.encode('utf-8')) / 1024

    if size_kb > MAX_SIZE_KB:
        errors.append(
            f"Context pack too large: {size_kb:.1f}KB (max: {MAX_SIZE_KB}KB)"
        )

    return errors

def validate_required_fields(pack: Dict[str, Any]) -> List[str]:
    """Validate that all required fields are present"""
    missing = []

    for field in REQUIRED_FIELDS:
        if not validate_field_exists(pack, field):
            missing.append(field)

    return missing

def validate_language_contexts(pack: Dict[str, Any]) -> List[str]:
    """Validate language context structure"""
    errors = []

    if "language_contexts" in pack:
        for i, context in enumerate(pack["language_contexts"]):
            required_keys = ["lang", "fonts", "shapingEngine", "glossaryPath"]
            for key in required_keys:
                if key not in context:
                    errors.append(f"Language context {i} missing required key: {key}")

    return errors

def run_validation() -> Dict[str, Any]:
    """Run all validations on the context pack"""
    if not PACK_FILE.exists():
        return {
            "valid": False,
            "errors": [f"Context pack file not found: {PACK_FILE}"],
            "warnings": [],
            "summary": {}
        }

    try:
        with open(PACK_FILE, 'r', encoding='utf-8') as f:
            pack = json.load(f)
    except json.JSONDecodeError as e:
        return {
            "valid": False,
            "errors": [f"Invalid JSON in context pack: {e}"],
            "warnings": [],
            "summary": {}
        }

    # Run all validations
    errors = []
    warnings = []

    # Required fields
    missing_fields = validate_required_fields(pack)
    if missing_fields:
        errors.extend([f"Missing required field: {field}" for field in missing_fields])

    # File sizes
    size_warnings = validate_file_sizes(pack)
    warnings.extend(size_warnings)

    # Glossary paths
    glossary_errors = validate_glossary_paths(pack)
    errors.extend(glossary_errors)

    # Pack size
    size_errors = validate_size(pack)
    errors.extend(size_errors)

    # Language contexts
    lang_errors = validate_language_contexts(pack)
    errors.extend(lang_errors)

    # Calculate summary
    summary = {
        "total_size_kb": len(json.dumps(pack, ensure_ascii=False).encode('utf-8')) / 1024,
        "language_contexts": len(pack.get("language_contexts", [])),
        "key_files": len(pack.get("repo_map", {}).get("key_files", {})),
        "validation_checks": len(REQUIRED_FIELDS) + 4  # +4 for additional validations
    }

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "summary": summary
    }

def print_validation_report(result: Dict[str, Any]):
    """Print a formatted validation report"""
    print("Context Pack Validation Report")
    print("=" * 40)

    if result["valid"]:
        print("✅ VALIDATION PASSED")
    else:
        print("❌ VALIDATION FAILED")

    print(f"Status: {'PASS' if result['valid'] else 'FAIL'}")
    print()

    if result["errors"]:
        print("Errors:")
        for error in result["errors"]:
            print(f"  ❌ {error}")

    if result["warnings"]:
        print("\nWarnings:")
        for warning in result["warnings"]:
            print(f"  ⚠️  {warning}")

    if result["summary"]:
        print("\nSummary:")
        for key, value in result["summary"].items():
            print(f"  {key}: {value}")

if __name__ == "__main__":
    result = run_validation()
    print_validation_report(result)

    # Exit with appropriate code
    sys.exit(0 if result["valid"] else 1)
