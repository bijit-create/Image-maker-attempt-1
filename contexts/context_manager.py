"""
Context Engineering System for Educational Image Translation
Implements intelligent context assembly and validation for Cursor AI development
"""

import json
import time
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ContextPart:
    """Represents a piece of context with priority and metadata"""
    content: str
    priority: float  # 0.0 to 1.0
    category: str
    source_file: Optional[str] = None
    last_modified: Optional[float] = None
    token_count: Optional[int] = None

@dataclass
class ValidationResult:
    """Result of context validation"""
    passed: bool
    score: float
    details: List[str]
    recommendations: List[str]
    token_count: int
    compression_ratio: float

class CursorContextAssembler:
    """
    Intelligent context assembler for Cursor AI development
    Optimizes context for token limits while maintaining educational compliance
    """

    def __init__(self, max_tokens: int = 8000):
        self.max_tokens = max_tokens
        self.priority_levels = {
            'critical': 1.0,    # Must include (educational compliance, core rules)
            'important': 0.7,   # Include if space (implementation details)
            'helpful': 0.3      # Optional (examples, documentation)
        }

        # Load configuration
        self.config = self._load_config()
        self.cache = {}
        self.cache_ttl = 3600  # 1 hour

    def _load_config(self) -> Dict[str, Any]:
        """Load context configuration"""
        config_path = Path(__file__).parent / "config" / "context_settings.json"
        if config_path.exists():
            with open(config_path, 'r') as f:
                return json.load(f)
        return self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """Default configuration if config file doesn't exist"""
        return {
            "educational_rules": [
                "NEVER alter geometric elements",
                "ALWAYS maintain NCERT compliance",
                "PRESERVE educational accuracy 100%",
                "ENSURE proper Indic script rendering"
            ],
            "technical_constraints": {
                "max_processing_time": 30,
                "geometry_preservation": 0.99,
                "translation_accuracy": 0.98
            },
            "file_paths": {
                "master_context": "contexts/master-context.md",
                "ncert_glossary": "data/ncert_glossary.json",
                "quality_gates": "backend/services/quality_gates.py"
            }
        }

    def assemble_context(self, task_type: str, files: List[str] = None) -> str:
        """
        Build optimized context for Cursor based on task type

        Args:
            task_type: Type of development task (translation, ocr, ui, etc.)
            files: Specific files to include in context

        Returns:
            Optimized context string
        """
        logger.info(f"Assembling context for task: {task_type}")

        # Check cache first
        cache_key = f"{task_type}:{','.join(sorted(files or []))}"
        if cache_key in self.cache:
            cached_context, timestamp = self.cache[cache_key]
            if time.time() - timestamp < self.cache_ttl:
                logger.info("Returning cached context")
                return cached_context

        context_parts = []

        # Always include critical context
        context_parts.append(self._get_critical_context(task_type))

        # Add domain-specific context
        if task_type in ['translation', 'ocr', 'quality', 'educational']:
            context_parts.append(self._get_educational_context())

        # Add technical context based on task type
        context_parts.append(self._get_technical_context(task_type))

        # Include specific files if provided
        if files:
            for file_path in files:
                file_context = self._get_file_context(file_path)
                if file_context:
                    context_parts.append(file_context)

        # Optimize for token limits
        optimized_context = self._optimize_for_tokens(context_parts)

        # Cache the result
        self.cache[cache_key] = (optimized_context, time.time())

        logger.info(f"Context assembled: {len(optimized_context)} chars")
        return optimized_context

    def _get_critical_context(self, task_type: str) -> ContextPart:
        """Get critical rules and constraints that must always be included"""
        critical_rules = "\n".join(f"- {rule}" for rule in self.config['educational_rules'])

        content = f"""
# CRITICAL CONTEXT - {task_type.upper()}

## Rules That Must Never Be Violated
{critical_rules}

## Task-Specific Requirements
- Current Task: {task_type}
- Processing Time Limit: {self.config['technical_constraints']['max_processing_time']}s
- Quality Threshold: {self.config['technical_constraints']['translation_accuracy']}

## Key Files to Reference
- Master Context: @{self.config['file_paths']['master_context']}
- Quality Gates: @{self.config['file_paths']['quality_gates']}
- NCERT Glossary: @{self.config['file_paths']['ncert_glossary']}
"""
        return ContextPart(
            content=content,
            priority=1.0,
            category="critical",
            token_count=self._estimate_tokens(content)
        )

    def _get_educational_context(self) -> ContextPart:
        """Get educational domain-specific context"""
        content = """
## Educational Domain Context

### NCERT Compliance Requirements
- Use only approved terminology from NCERT glossary
- Maintain subject-specific vocabulary accuracy
- Preserve educational context and examples
- Ensure grade-appropriate language complexity

### Language Support (22 Indic Languages)
- Primary: Hindi (Devanagari)
- Dravidian: Tamil, Telugu, Kannada, Malayalam
- Eastern: Bengali, Odia, Assamese
- Western: Gujarati, Marathi
- Northern: Punjabi, Urdu
- Other: Sanskrit, Sindhi, etc.

### Subject Areas
- Mathematics: Geometry, Algebra, Calculus
- Science: Physics, Chemistry, Biology
- Social Studies: History, Geography, Civics
- Languages: Literature, Grammar, Comprehension

### Quality Metrics
- Terminology Accuracy: 100%
- Educational Content Preservation: 100%
- Age-appropriate Language: Verified per grade
- Cultural Context: Maintained across translations
"""
        return ContextPart(
            content=content,
            priority=0.9,
            category="educational",
            token_count=self._estimate_tokens(content)
        )

    def _get_technical_context(self, task_type: str) -> ContextPart:
        """Get technical context based on task type"""

        technical_contexts = {
            'translation': """
## Translation Service Context
- Core Service: @backend/services/translation_service.py
- Model: IndicTrans2 fine-tuned for educational content
- Context Window: 512 tokens maximum
- Batch Processing: Supported for efficiency
- Quality Gates: BLEU > 0.95 required

Key Functions:
- translate_text_with_context()
- validate_terminology_compliance()
- preserve_educational_formatting()
""",

            'ocr': """
## OCR Service Context
- Service: @backend/services/ocr_service.py
- Multi-script Detection: Devanagari, Tamil, Telugu, etc.
- Mathematical Notation: Preserved with spatial relationships
- Output Format: Text with coordinate mapping
- Accuracy Target: > 95% for educational content

Key Functions:
- extract_text_with_coordinates()
- detect_script_type()
- preserve_mathematical_notation()
""",

            'ui': """
## UI Component Context
- Framework: React TypeScript + SVG/Canvas
- State Management: Zustand for translation state
- Real-time Updates: WebSocket integration
- Responsive Design: Mobile-first approach

Key Components:
- TranslationInterface: Main translation UI
- PreviewPanel: Side-by-side comparison
- TextEditor: Click-to-edit functionality
""",

            'quality': """
## Quality Assurance Context
- Service: @backend/services/quality_gates.py
- Validation Types: Geometry, Terminology, Script Rendering
- Automated Testing: Unit and integration tests
- Performance Monitoring: Real-time metrics tracking

Key Functions:
- validate_geometry_preservation()
- check_ncert_compliance()
- assess_translation_quality()
"""
        }

        content = technical_contexts.get(task_type, f"## General Technical Context\n- Task Type: {task_type}\n- Refer to master context for implementation details")

        return ContextPart(
            content=content,
            priority=0.7,
            category="technical",
            token_count=self._estimate_tokens(content)
        )

    def _get_file_context(self, file_path: str) -> Optional[ContextPart]:
        """Extract relevant context from a specific file"""
        try:
            file_obj = Path(file_path)
            if not file_obj.exists():
                # Try relative to project root
                project_root = Path(__file__).parent.parent
                file_obj = project_root / file_path

            if not file_obj.exists():
                logger.warning(f"File not found: {file_path}")
                return None

            with open(file_obj, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract key sections (functions, classes, comments)
            relevant_content = self._extract_relevant_sections(content, file_path)

            return ContextPart(
                content=f"## File Context: {file_path}\n{relevant_content}",
                priority=0.8,
                category="file",
                source_file=file_path,
                last_modified=file_obj.stat().st_mtime,
                token_count=self._estimate_tokens(relevant_content)
            )

        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return None

    def _extract_relevant_sections(self, content: str, file_path: str) -> str:
        """Extract the most relevant parts of a file for context"""
        lines = content.split('\n')
        relevant_lines = []

        # Extract imports, class definitions, function definitions, and comments
        for i, line in enumerate(lines):
            line = line.strip()
            if any(keyword in line.lower() for keyword in [
                'import', 'from', 'class ', 'def ', 'function', 'interface',
                'type ', 'const ', 'let ', 'var ', '#', '//', '/*', '*/'
            ]):
                # Include some context around the line
                start = max(0, i - 2)
                end = min(len(lines), i + 3)
                relevant_lines.extend(lines[start:end])
                relevant_lines.append("")

        return '\n'.join(relevant_lines[:50])  # Limit to first 50 relevant lines

    def _optimize_for_tokens(self, context_parts: List[ContextPart]) -> str:
        """Optimize context parts to fit within token limits"""
        # Sort by priority
        context_parts.sort(key=lambda x: x.priority, reverse=True)

        total_content = []
        current_tokens = 0

        for part in context_parts:
            if part.token_count and current_tokens + part.token_count > self.max_tokens:
                # Compress or skip lower priority content
                if part.priority >= 0.7:  # Critical or important
                    compressed = self._compress_context(part.content, self.max_tokens - current_tokens)
                    total_content.append(compressed)
                    current_tokens += self._estimate_tokens(compressed)
                break
            else:
                total_content.append(part.content)
                current_tokens += part.token_count or self._estimate_tokens(part.content)

        return '\n\n'.join(total_content)

    def _compress_context(self, content: str, max_tokens: int) -> str:
        """Compress context to fit token limit"""
        # Simple compression: keep critical parts, summarize others
        lines = content.split('\n')
        compressed_lines = []

        for line in lines:
            if any(critical in line for critical in [
                'CRITICAL', 'NEVER', 'ALWAYS', 'ENSURE', 'MUST',
                'REQUIRED', 'VALIDATE', 'PRESERVE', 'MAINTAIN'
            ]):
                compressed_lines.append(line)
            elif len(line.strip()) > 0 and len(' '.join(compressed_lines).split()) < max_tokens:
                compressed_lines.append(line)

        return '\n'.join(compressed_lines)

    def _estimate_tokens(self, text: str) -> int:
        """Rough token estimation (1 token ≈ 4 characters)"""
        return len(text) // 4

class ContextValidator:
    """
    Validates context quality and compliance for educational standards
    """

    def __init__(self):
        self.ncert_terms = self._load_ncert_glossary()
        self.quality_checks = [
            self._check_ncert_compliance,
            self._verify_technical_accuracy,
            self._validate_file_references,
            self._check_token_efficiency,
            self._verify_educational_requirements
        ]

    def _load_ncert_glossary(self) -> Dict[str, Any]:
        """Load NCERT terminology glossary"""
        try:
            glossary_path = Path(__file__).parent / "data" / "ncert_glossary.json"
            if glossary_path.exists():
                with open(glossary_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load NCERT glossary: {e}")
        return {}

    async def validate_context(self, context: str) -> ValidationResult:
        """Comprehensive context validation"""
        logger.info("Validating context quality and compliance")

        check_results = []
        total_score = 0

        for check_func in self.quality_checks:
            result = await check_func(context)
            check_results.append(result)
            total_score += result['score']

        average_score = total_score / len(self.quality_checks)
        token_count = self._estimate_tokens(context)
        compression_ratio = len(context) / max(token_count * 4, 1)

        # Generate recommendations
        recommendations = []
        for result in check_results:
            if result['score'] < 0.8:
                recommendations.extend(result.get('recommendations', []))

        passed = average_score >= 0.85  # 85% quality threshold

        return ValidationResult(
            passed=passed,
            score=average_score,
            details=[result['message'] for result in check_results],
            recommendations=recommendations,
            token_count=token_count,
            compression_ratio=compression_ratio
        )

    async def _check_ncert_compliance(self, context: str) -> Dict[str, Any]:
        """Verify NCERT terminology compliance"""
        score = 1.0
        recommendations = []

        # Check for required NCERT references
        required_terms = ['NCERT', 'educational', 'terminology', 'glossary']
        found_terms = sum(1 for term in required_terms if term.lower() in context.lower())

        if found_terms < len(required_terms) * 0.75:
            score = 0.7
            recommendations.append("Add explicit NCERT compliance references")

        return {
            'score': score,
            'message': f"NCERT compliance: {found_terms}/{len(required_terms)} terms found",
            'recommendations': recommendations
        }

    async def _verify_technical_accuracy(self, context: str) -> Dict[str, Any]:
        """Verify technical implementation details"""
        score = 0.9
        recommendations = []

        # Check for key technical components
        tech_indicators = ['@backend/', '@frontend/', 'services/', 'components/']
        found_indicators = sum(1 for indicator in tech_indicators if indicator in context)

        if found_indicators < len(tech_indicators) * 0.5:
            score = 0.6
            recommendations.append("Include more specific file path references")

        return {
            'score': score,
            'message': f"Technical accuracy: {found_indicators}/{len(tech_indicators)} indicators found",
            'recommendations': recommendations
        }

    async def _validate_file_references(self, context: str) -> Dict[str, Any]:
        """Validate file path references"""
        score = 0.8
        recommendations = []

        # Check for proper file reference format (@path/to/file)
        import re
        file_refs = re.findall(r'@[\w/\.-]+', context)

        if len(file_refs) < 3:
            score = 0.6
            recommendations.append("Add more specific file path references")

        return {
            'score': score,
            'message': f"File references: {len(file_refs)} references found",
            'recommendations': recommendations
        }

    async def _check_token_efficiency(self, context: str) -> Dict[str, Any]:
        """Check token utilization efficiency"""
        token_count = self._estimate_tokens(context)
        max_tokens = 8000

        if token_count > max_tokens:
            score = 0.5
            recommendations = ["Compress context to fit token limits"]
        elif token_count > max_tokens * 0.8:
            score = 0.8
            recommendations = ["Consider minor compression for efficiency"]
        else:
            score = 1.0
            recommendations = []

        efficiency = (max_tokens - token_count) / max_tokens * 100

        return {
            'score': score,
            'message': f"Token efficiency: {efficiency:.1f}% remaining",
            'recommendations': recommendations
        }

    async def _verify_educational_requirements(self, context: str) -> Dict[str, Any]:
        """Verify educational content requirements"""
        score = 0.9
        recommendations = []

        # Check for educational quality indicators
        edu_indicators = ['educational', 'geometry', 'translation', 'accuracy', 'compliance']
        found_indicators = sum(1 for indicator in edu_indicators if indicator.lower() in context.lower())

        if found_indicators < len(edu_indicators) * 0.6:
            score = 0.7
            recommendations.append("Strengthen educational content focus")

        return {
            'score': score,
            'message': f"Educational requirements: {found_indicators}/{len(edu_indicators)} indicators found",
            'recommendations': recommendations
        }

    def _estimate_tokens(self, text: str) -> int:
        """Rough token estimation"""
        return len(text) // 4

# Utility functions
async def create_optimized_context(task_type: str, files: List[str] = None) -> str:
    """Convenience function to create optimized context"""
    assembler = CursorContextAssembler()
    return assembler.assemble_context(task_type, files)

async def validate_context_quality(context: str) -> ValidationResult:
    """Convenience function to validate context"""
    validator = ContextValidator()
    return await validator.validate_context(context)

if __name__ == "__main__":
    # Example usage
    async def main():
        # Create context for translation task
        context = await create_optimized_context(
            "translation",
            ["backend/services/translation_service.py"]
        )

        print("Generated Context:")
        print("=" * 50)
        print(context)

        # Validate the context
        validation = await validate_context_quality(context)

        print("\nValidation Results:")
        print("=" * 50)
        print(f"Passed: {validation.passed}")
        print(f"Score: {validation.score:.2f}")
        print(f"Token Count: {validation.token_count}")
        print(f"Compression Ratio: {validation.compression_ratio:.2f}")

        if validation.recommendations:
            print("\nRecommendations:")
            for rec in validation.recommendations:
                print(f"- {rec}")

    asyncio.run(main())
