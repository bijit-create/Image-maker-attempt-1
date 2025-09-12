#!/usr/bin/env python3
"""
Setup Script for Context Engineering System
Initializes context engineering infrastructure in a project
"""

import os
import sys
import json
import shutil
from pathlib import Path
from typing import Dict, Any, List
import argparse

class ContextEngineeringSetup:
    """Setup class for context engineering system"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.contexts_dir = self.project_root / "contexts"
        self.template_dir = Path(__file__).parent

    def setup(self, force: bool = False) -> Dict[str, Any]:
        """Setup context engineering system"""
        print("Setting up Context Engineering System...")
        print(f"Project root: {self.project_root}")

        results = {
            "directories_created": [],
            "files_copied": [],
            "configurations_created": [],
            "hooks_installed": [],
            "errors": []
        }

        try:
            # Create directories
            directories = [
                "contexts",
                "contexts/config",
                "contexts/data",
                "contexts/sessions",
                "contexts/hooks"
            ]

            for dir_name in directories:
                dir_path = self.project_root / dir_name
                if force or not dir_path.exists():
                    dir_path.mkdir(parents=True, exist_ok=True)
                    results["directories_created"].append(str(dir_path))
                    print(f"✓ Created directory: {dir_path}")

            # Copy core files
            core_files = [
                ("master-context.md", "contexts/master-context.md"),
                ("feature-ocr-context.md", "contexts/feature-ocr-context.md"),
                ("feature-translation-context.md", "contexts/feature-translation-context.md"),
                ("feature-ui-context.md", "contexts/feature-ui-context.md"),
                ("context_manager.py", "contexts/context_manager.py"),
                ("performance_monitor.py", "contexts/performance_monitor.py"),
                ("workflow_integration.py", "contexts/workflow_integration.py"),
                ("hooks/pre_commit.py", "contexts/hooks/pre_commit.py")
            ]

            for src, dst in core_files:
                src_path = self.template_dir / src
                dst_path = self.project_root / dst

                if src_path.exists():
                    if force or not dst_path.exists():
                        shutil.copy2(src_path, dst_path)
                        results["files_copied"].append(dst)
                        print(f"✓ Copied file: {dst}")
                else:
                    results["errors"].append(f"Source file not found: {src}")

            # Create configuration files
            config_files = [
                ("config/context_settings.json", "contexts/config/context_settings.json"),
                ("config/ncert_validation.yaml", "contexts/config/ncert_validation.yaml"),
                ("data/ncert_glossary.json", "contexts/data/ncert_glossary.json")
            ]

            for src, dst in config_files:
                src_path = self.template_dir / src
                dst_path = self.project_root / dst

                if src_path.exists():
                    if force or not dst_path.exists():
                        shutil.copy2(src_path, dst_path)
                        results["configurations_created"].append(dst)
                        print(f"✓ Created configuration: {dst}")
                else:
                    results["errors"].append(f"Config file not found: {src}")

            # Setup git hooks
            self._setup_git_hooks(results)

            # Create .contextignore file
            self._create_context_ignore(results)

            # Create README
            self._create_readme(results)

            print("\n" + "="*50)
            print("CONTEXT ENGINEERING SETUP COMPLETE")
            print("="*50)
            print(f"✓ Directories created: {len(results['directories_created'])}")
            print(f"✓ Files copied: {len(results['files_copied'])}")
            print(f"✓ Configurations created: {len(results['configurations_created'])}")
            print(f"✓ Hooks installed: {len(results['hooks_installed'])}")

            if results["errors"]:
                print(f"⚠️  Errors: {len(results['errors'])}")
                for error in results["errors"]:
                    print(f"  - {error}")

            print("\nNext steps:")
            print("1. Review and customize the context files in the 'contexts/' directory")
            print("2. Update file paths in context_settings.json to match your project structure")
            print("3. Run 'python contexts/workflow_integration.py init --task-type <type>' to test")
            print("4. Consider integrating with your CI/CD pipeline")

        except Exception as e:
            results["errors"].append(f"Setup failed: {str(e)}")
            print(f"❌ Setup failed: {e}")

        return results

    def _setup_git_hooks(self, results: Dict[str, Any]):
        """Setup git hooks for context validation"""
        git_hooks_dir = self.project_root / ".git" / "hooks"
        pre_commit_hook = git_hooks_dir / "pre-commit"

        if git_hooks_dir.exists():
            # Create pre-commit hook
            hook_content = f"""#!/bin/bash
# Context Engineering Pre-commit Hook

# Run context validation
python {self.contexts_dir}/hooks/pre_commit.py

# Exit with the validation result
exit $?
"""

            try:
                with open(pre_commit_hook, 'w') as f:
                    f.write(hook_content)

                # Make executable
                os.chmod(pre_commit_hook, 0o755)

                results["hooks_installed"].append("pre-commit")
                print("✓ Installed git pre-commit hook")

            except Exception as e:
                results["errors"].append(f"Failed to install git hook: {e}")
        else:
            results["errors"].append("Git repository not found - skipping hook installation")

    def _create_context_ignore(self, results: Dict[str, Any]):
        """Create .contextignore file"""
        ignore_content = """# Context Engineering Ignore Patterns
# Files and directories to exclude from context validation

# Version control
.git/
.gitignore

# Dependencies
node_modules/
__pycache__/
*.pyc
*.pyo

# Build outputs
dist/
build/
*.egg-info/

# IDE files
.vscode/
.idea/
*.swp
*.swo

# Logs and temporary files
*.log
*.tmp
*.bak

# OS files
.DS_Store
Thumbs.db

# Test coverage
.coverage
htmlcov/

# Context engineering data
contexts/sessions/
contexts/data/performance.db
"""

        ignore_file = self.project_root / ".contextignore"
        try:
            with open(ignore_file, 'w') as f:
                f.write(ignore_content)
            print("✓ Created .contextignore file")
        except Exception as e:
            results["errors"].append(f"Failed to create .contextignore: {e}")

    def _create_readme(self, results: Dict[str, Any]):
        """Create context engineering README"""
        readme_content = f"""# Context Engineering System

This project uses Context Engineering to optimize AI-assisted development for educational image translation.

## Directory Structure

```
contexts/
├── master-context.md              # Master project context
├── feature-*-context.md          # Feature-specific contexts
├── context_manager.py            # Context assembly system
├── performance_monitor.py        # Performance tracking
├── workflow_integration.py       # Development workflow integration
├── hooks/
│   └── pre_commit.py            # Pre-commit validation hook
├── config/
│   ├── context_settings.json    # Context configuration
│   └── ncert_validation.yaml    # NCERT compliance rules
├── data/
│   └── ncert_glossary.json      # Educational terminology
└── sessions/                     # Session tracking data
```

## Quick Start

### Initialize Development Session
```bash
# Initialize context for a specific task
python contexts/workflow_integration.py init --task-type translation

# Initialize with specific files
python contexts/workflow_integration.py init --task-type ocr --files backend/services/ocr_service.py
```

### Validate Code Changes
```bash
# Validate specific files
python contexts/workflow_integration.py validate --files backend/services/translation_service.py

# Run comprehensive quality checks
python contexts/workflow_integration.py check
```

### Generate Development Guidance
```bash
# Get guidance for a task type
python contexts/workflow_integration.py guide --task-type ui
```

### View Performance Reports
```bash
# Generate weekly performance report
python contexts/workflow_integration.py report --days 7
```

## Key Principles

### Critical Rules (Never Violate)
- **NEVER** alter geometric elements during translation
- **ALWAYS** maintain NCERT glossary compliance
- **PRESERVE** educational content accuracy 100%
- **ENSURE** proper Indic script text shaping

### Quality Standards
- **Translation Accuracy**: > 98% BLEU score
- **NCERT Compliance**: 100% terminology accuracy
- **Geometry Preservation**: > 99% fidelity
- **Processing Speed**: < 30 seconds average

## Development Workflow

1. **Initialize Session**: Load appropriate context for your task
2. **Reference Files**: Use @file/path references in your prompts
3. **Validate Changes**: Run pre-commit validation
4. **Monitor Performance**: Review effectiveness metrics regularly

## Configuration

Edit `contexts/config/context_settings.json` to customize:
- Token limits and priorities
- File path mappings
- Quality thresholds
- Performance targets

## Integration

### CI/CD Pipeline
Add to your CI/CD pipeline:
```yaml
- name: Context Validation
  run: python contexts/workflow_integration.py check
```

### IDE Integration
Consider integrating with your IDE:
- Load contexts on project open
- Validate on file save
- Show performance metrics in status bar

## Troubleshooting

### Common Issues
- **Context not loading**: Check file paths in context_settings.json
- **Validation failing**: Review NCERT compliance requirements
- **Performance issues**: Check token limits and compression settings

### Getting Help
- Review the master context: `contexts/master-context.md`
- Check performance reports for insights
- Validate individual files for specific issues

## Contributing

When contributing to this project:
1. Always load appropriate context before starting work
2. Include comprehensive tests for new features
3. Update context files when adding new components
4. Run validation before committing changes
5. Monitor performance impact of your changes

---

*This context engineering system ensures consistent, high-quality AI-assisted development while maintaining educational standards and performance requirements.*
"""

        readme_file = self.project_root / "CONTEXT_ENGINEERING_README.md"
        try:
            with open(readme_file, 'w') as f:
                f.write(readme_content)
            print("✓ Created CONTEXT_ENGINEERING_README.md")
        except Exception as e:
            results["errors"].append(f"Failed to create README: {e}")

def main():
    """Command-line interface for setup"""
    parser = argparse.ArgumentParser(description="Setup Context Engineering System")
    parser.add_argument("--project-root", default=".",
                       help="Project root directory (default: current directory)")
    parser.add_argument("--force", action="store_true",
                       help="Force overwrite existing files")

    args = parser.parse_args()

    # Validate project root
    project_root = Path(args.project_root).resolve()
    if not project_root.exists():
        print(f"Error: Project root does not exist: {project_root}")
        sys.exit(1)

    if not (project_root / ".git").exists() and not args.force:
        print("Warning: No git repository found. Consider initializing git first.")
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            sys.exit(0)

    # Run setup
    setup = ContextEngineeringSetup(str(project_root))
    results = setup.setup(force=args.force)

    # Exit with appropriate code
    if results["errors"]:
        print(f"\nSetup completed with {len(results['errors'])} errors")
        sys.exit(1)
    else:
        print("\nSetup completed successfully!")
        sys.exit(0)

if __name__ == "__main__":
    main()
