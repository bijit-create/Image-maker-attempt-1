#!/usr/bin/env python3
"""
Pre-commit Hook for Context Engineering Validation
Ensures code changes maintain context engineering standards
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from typing import List, Dict, Any
import asyncio

# Add contexts directory to Python path
contexts_dir = Path(__file__).parent.parent
sys.path.insert(0, str(contexts_dir))

from workflow_integration import ContextWorkflowManager

def get_staged_files() -> List[str]:
    """Get list of staged files in git"""
    try:
        result = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            capture_output=True,
            text=True,
            check=True
        )
        files = result.stdout.strip().split('\n')
        return [f for f in files if f]  # Filter out empty strings
    except subprocess.CalledProcessError:
        print("Error: Could not get staged files")
        return []

def should_validate_file(file_path: str) -> bool:
    """Determine if a file should be validated"""
    # Skip certain file types and directories
    skip_patterns = [
        '.git/',
        'node_modules/',
        '__pycache__/',
        '*.pyc',
        '*.log',
        '*.tmp',
        'dist/',
        'build/',
        '.DS_Store'
    ]

    for pattern in skip_patterns:
        if pattern in file_path:
            return False

    # Only validate relevant file types
    valid_extensions = ['.py', '.js', '.ts', '.tsx', '.md', '.json', '.yaml', '.yml']
    return any(file_path.endswith(ext) for ext in valid_extensions)

async def validate_changes(files: List[str]) -> Dict[str, Any]:
    """Validate the staged changes"""
    print(f"Validating {len(files)} file(s)...")

    manager = ContextWorkflowManager()

    # Filter files for validation
    files_to_validate = [f for f in files if should_validate_file(f)]

    if not files_to_validate:
        print("No files to validate")
        return {"passed": True, "message": "No files required validation"}

    # Run validation
    validation_results = await manager.validate_code_changes(files_to_validate)

    return validation_results

def print_validation_results(results: Dict[str, Any]):
    """Print validation results in a readable format"""
    print("\n" + "="*50)
    print("CONTEXT ENGINEERING VALIDATION RESULTS")
    print("="*50)

    if results.get("overall_score", 0) >= 0.85:
        print("✅ VALIDATION PASSED")
    else:
        print("❌ VALIDATION FAILED")

    print(".2f")
    print(f"Files validated: {len(results.get('files_validated', []))}")

    if results.get("issues_found"):
        print(f"\n⚠️  Issues Found: {len(results['issues_found'])}")
        for issue in results["issues_found"][:5]:  # Show first 5 issues
            print(f"  - {issue}")

    if results.get("recommendations"):
        print(f"\n💡 Recommendations: {len(results['recommendations'])}")
        for rec in results["recommendations"][:5]:  # Show first 5 recommendations
            print(f"  - {rec}")

    print("\n" + "="*50)

def main():
    """Main pre-commit hook logic"""
    print("Running Context Engineering Pre-commit Validation...")

    # Get staged files
    staged_files = get_staged_files()

    if not staged_files:
        print("No staged files to validate")
        sys.exit(0)

    # Run validation
    try:
        results = asyncio.run(validate_changes(staged_files))
    except Exception as e:
        print(f"Error during validation: {e}")
        sys.exit(1)

    # Print results
    print_validation_results(results)

    # Exit with appropriate code
    if results.get("overall_score", 0) >= 0.85:
        print("Pre-commit validation passed!")
        sys.exit(0)
    else:
        print("Pre-commit validation failed. Please address the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
