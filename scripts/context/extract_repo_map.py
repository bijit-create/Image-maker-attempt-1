#!/usr/bin/env python3
"""
Extracts repository map with key files and exports automatically.
Used by build_context_pack.py to populate repo_map section.
"""
import os, re, pathlib
from typing import Dict, List, Any

ROOT = pathlib.Path(__file__).resolve().parents[1]

def extract_exports_from_py(file_path: pathlib.Path) -> List[str]:
    """Extract function/class definitions from Python files"""
    if not file_path.exists():
        return []

    content = file_path.read_text(encoding="utf-8", errors="ignore")
    exports = []

    # Match function definitions
    func_pattern = re.compile(r'^def\s+(\w+)', re.MULTILINE)
    exports.extend(func_pattern.findall(content))

    # Match class definitions
    class_pattern = re.compile(r'^class\s+(\w+)', re.MULTILINE)
    exports.extend(class_pattern.findall(content))

    # Match async function definitions
    async_pattern = re.compile(r'^async\s+def\s+(\w+)', re.MULTILINE)
    exports.extend(async_pattern.findall(content))

    return list(set(exports))  # Remove duplicates

def extract_exports_from_ts(file_path: pathlib.Path) -> List[str]:
    """Extract exports from TypeScript files"""
    if not file_path.exists():
        return []

    content = file_path.read_text(encoding="utf-8", errors="ignore")
    exports = []

    # Match export statements
    export_pattern = re.compile(r'export\s+(?:const|let|var|function|class|interface|type)\s+(\w+)', re.MULTILINE)
    exports.extend(export_pattern.findall(content))

    # Match named exports
    named_export_pattern = re.compile(r'export\s*\{\s*([^}]+)\s*\}', re.MULTILINE)
    for match in named_export_pattern.findall(content):
        exports.extend([e.strip() for e in match.split(',') if e.strip()])

    return list(set(exports))  # Remove duplicates

def analyze_repo_structure() -> Dict[str, Any]:
    """Analyze repository structure and extract key information"""
    structure = {
        "backend": {},
        "frontend": {},
        "shared": {},
        "scripts": {},
        "docs": {}
    }

    # Backend analysis
    backend_dir = ROOT / "backend"
    if backend_dir.exists():
        for py_file in backend_dir.rglob("*.py"):
            rel_path = py_file.relative_to(ROOT)
            exports = extract_exports_from_py(py_file)
            if exports:
                structure["backend"][str(rel_path)] = {
                    "exports": exports,
                    "type": "service" if "service" in str(rel_path) else "utility"
                }

    # Frontend analysis
    frontend_dir = ROOT / "frontend"
    if frontend_dir.exists():
        for ts_file in frontend_dir.rglob("*.{ts,tsx}"):
            rel_path = ts_file.relative_to(ROOT)
            exports = extract_exports_from_ts(ts_file)
            if exports:
                structure["frontend"][str(rel_path)] = {
                    "exports": exports,
                    "type": "component" if ts_file.suffix == ".tsx" else "utility"
                }

    # Shared types analysis
    shared_dir = ROOT / "shared"
    if shared_dir.exists():
        for ts_file in shared_dir.rglob("*.{ts,tsx}"):
            rel_path = ts_file.relative_to(ROOT)
            exports = extract_exports_from_ts(ts_file)
            if exports:
                structure["shared"][str(rel_path)] = {
                    "exports": exports,
                    "type": "types"
                }

    return structure

def generate_repo_summary() -> Dict[str, Any]:
    """Generate a summary of the repository structure"""
    structure = analyze_repo_structure()

    summary = {
        "total_files": sum(len(files) for files in structure.values()),
        "file_types": {},
        "key_components": []
    }

    # Count file types
    for category, files in structure.items():
        for file_path, info in files.items():
            file_type = info.get("type", "unknown")
            summary["file_types"][file_type] = summary["file_types"].get(file_type, 0) + 1

    # Identify key components
    key_patterns = [
        "translation_service",
        "context_manager",
        "TranslationInterface",
        "TranslationPreview"
    ]

    for category, files in structure.items():
        for file_path, info in files.items():
            if any(pattern in file_path for pattern in key_patterns):
                summary["key_components"].append({
                    "path": file_path,
                    "exports": info.get("exports", []),
                    "type": info.get("type", "unknown")
                })

    return summary

if __name__ == "__main__":
    structure = analyze_repo_structure()
    summary = generate_repo_summary()

    print("Repository Structure Analysis:")
    print(f"Total files analyzed: {summary['total_files']}")
    print(f"File types: {summary['file_types']}")
    print("\nKey Components:")
    for comp in summary["key_components"]:
        print(f"- {comp['path']}: {comp['exports']}")

    # Save to JSON for use by other scripts
    output_file = ROOT / "repo_structure.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            "structure": structure,
            "summary": summary,
            "generated_at": str(pathlib.Path(__file__).resolve())
        }, f, indent=2, ensure_ascii=False)

    print(f"\nSaved detailed analysis to: {output_file}")
