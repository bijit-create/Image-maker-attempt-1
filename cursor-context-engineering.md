# Context Engineering Framework for Cursor AI Development

## 🎯 Core Context Architecture

### Project Context Hierarchy
```yaml
root_context:
  domain: Educational Image Translation
  compliance: NCERT Standards
  languages: 22 Indic Languages
  priority: 100% Geometry Fidelity
  
technical_context:
  frontend: React TypeScript + SVG/Canvas
  backend: FastAPI Python + Async
  processing: Vector-first with Raster Fallback
  ai_models: IndicTrans2 + Vision LLMs
```

## 📋 Cursor Notepad Templates

### 1. Master Project Context
```markdown
# Educational Image Translation - Master Context

## Critical Rules (Never Violate)
- NEVER alter geometric elements during translation
- ALWAYS maintain NCERT glossary compliance
- PRESERVE educational content accuracy 100%
- ENSURE proper Indic script text shaping

## Architecture Overview
Frontend: @frontend/src/
Backend: @backend/
Models: @models/
Tests: @tests/

## Key Integration Points
- Translation Pipeline: @backend/services/translation_service.py
- Context Manager: @backend/services/context_manager.py
- UI Components: @frontend/components/TranslationInterface.tsx
- Quality Gates: @backend/services/quality_gates.py

## Performance Targets
- Translation: < 30 seconds average
- Geometry Preservation: > 99%
- Terminology Accuracy: 100%
- Script Rendering: Perfect shaping
```

### 2. Feature Development Context
```markdown
# Feature: [FEATURE_NAME] Context

## User Story
As a [role], I want to [action] so that [benefit]

## Technical Implementation
Core Files:
- @[primary_file_path]
- @[secondary_file_path]

Dependencies:
- [list key dependencies]

Integration Points:
- [list integration requirements]

## Quality Requirements
□ Geometry preservation verified
□ NCERT terminology checked
□ Indic script rendering tested
□ Performance benchmarks met
□ Educational accuracy validated

## Testing Context
- Unit Tests: @tests/unit/[feature]
- Integration: @tests/integration/[feature]
- E2E: @tests/e2e/[feature]
```

### 3. Pipeline-Specific Context
```markdown
# Translation Pipeline Context

## Pipeline Stages
1. Image Input → @backend/services/image_processor.py
2. Text Extraction → @backend/services/ocr_service.py
3. Context Assembly → @backend/services/context_manager.py
4. Translation → @backend/services/translation_service.py
5. Quality Validation → @backend/services/quality_gates.py
6. Output Generation → @backend/services/output_generator.py

## Critical Functions
```python
# Core translation flow
async def translate_educational_image(
    image: Image,
    target_language: str,
    context: EducationalContext
) -> TranslationResult
```

## Performance Monitoring
- Pipeline latency: track_metric('pipeline.latency')
- Translation accuracy: track_metric('translation.accuracy')
- Geometry preservation: track_metric('geometry.preservation')
```

## 🔧 Context Management System

### Smart Context Assembly
```python
class CursorContextAssembler:
    def __init__(self):
        self.max_tokens = 8000  # Cursor's effective limit
        self.priority_levels = {
            'critical': 1.0,    # Must include
            'important': 0.7,   # Include if space
            'helpful': 0.3      # Optional context
        }
    
    def assemble_context(self, task_type: str) -> str:
        """Build optimized context for Cursor"""
        context_parts = []
        
        # Always include critical context
        context_parts.append(self._get_critical_context(task_type))
        
        # Add domain-specific context
        if task_type in ['translation', 'ocr', 'quality']:
            context_parts.append(self._get_educational_context())
        
        # Add technical context based on file type
        context_parts.append(self._get_technical_context(task_type))
        
        # Compress if needed
        return self._optimize_for_tokens(context_parts)
    
    def _get_critical_context(self, task_type: str) -> str:
        return f"""
        CRITICAL RULES:
        1. Maintain 100% geometric fidelity
        2. Use NCERT-approved terminology only
        3. Preserve educational accuracy
        4. Ensure proper Indic script rendering
        
        Task: {task_type}
        """
    
    def _optimize_for_tokens(self, parts: list) -> str:
        """Compress context to fit token limits"""
        full_context = '\n'.join(parts)
        token_count = self._count_tokens(full_context)
        
        if token_count > self.max_tokens:
            return self._compress_context(full_context)
        return full_context
```

### Context Effectiveness Tracking
```python
class ContextEffectivenessMonitor:
    def __init__(self):
        self.metrics = {
            'code_quality': [],
            'educational_compliance': [],
            'response_relevance': [],
            'development_speed': []
        }
    
    async def track_cursor_interaction(
        self,
        prompt: str,
        context: str,
        response: str,
        metadata: dict
    ):
        """Monitor how context affects Cursor's output"""
        
        quality_score = await self._assess_code_quality(response)
        compliance_score = await self._check_educational_compliance(response)
        relevance_score = await self._calculate_relevance(prompt, response)
        
        self.metrics['code_quality'].append(quality_score)
        self.metrics['educational_compliance'].append(compliance_score)
        self.metrics['response_relevance'].append(relevance_score)
        
        # Log for continuous improvement
        await self._log_interaction({
            'timestamp': datetime.now(),
            'context_size': len(context),
            'scores': {
                'quality': quality_score,
                'compliance': compliance_score,
                'relevance': relevance_score
            },
            'metadata': metadata
        })
```

## 📊 Context Templates by Task

### 1. OCR Enhancement Context
```markdown
Context for OCR text extraction:
- Primary: @backend/services/ocr_service.py
- Models: @models/ocr/
- Config: @config/ocr_settings.yaml

Requirements:
1. Support multi-script detection (Devanagari, Tamil, Telugu, etc.)
2. Handle mathematical notation preservation
3. Maintain spatial relationships for diagrams
4. Preserve formatting for educational content

Key Functions:
- extract_text_with_coordinates()
- detect_script_type()
- preserve_mathematical_notation()
```

### 2. Translation Context
```markdown
Context for translation service:
- Core: @backend/services/translation_service.py
- Models: @models/translation/indictrans2/
- Glossary: @data/ncert_glossary.json

Critical Constraints:
1. NCERT terminology mapping required
2. Context window: 512 tokens max
3. Batch processing for efficiency
4. Quality score threshold: > 0.95

Integration:
- Pre-processing: @backend/services/text_preprocessor.py
- Post-processing: @backend/services/text_postprocessor.py
- Validation: @backend/services/quality_gates.py
```

### 3. UI Component Context
```typescript
// Context for React component development
interface TranslationUIContext {
  components: {
    primary: '@frontend/components/TranslationInterface.tsx',
    preview: '@frontend/components/PreviewPanel.tsx',
    editor: '@frontend/components/TextEditor.tsx'
  },
  state_management: {
    store: '@frontend/store/translationStore.ts',
    actions: '@frontend/actions/translationActions.ts'
  },
  styling: {
    theme: '@frontend/styles/theme.ts',
    components: '@frontend/styles/components/'
  },
  requirements: [
    'Real-time preview updates',
    'Confidence score visualization',
    'Side-by-side comparison',
    'Click-to-edit functionality'
  ]
}
```

## 🚀 Development Workflow Integration

### Session Initialization Protocol
```bash
# 1. Load project context
cursor://open-notepad/master-context.md

# 2. Load feature context
cursor://open-notepad/feature-[name].md

# 3. Reference key files
@backend/services/translation_service.py
@frontend/components/TranslationInterface.tsx
@tests/integration/translation_test.py

# 4. Set development constraints
CONSTRAINTS:
- Maintain existing interfaces
- Follow NCERT compliance
- Preserve performance benchmarks
- Include comprehensive tests
```

### Context-Driven Development Flow
```mermaid
graph TD
    A[Load Master Context] --> B[Define Feature Context]
    B --> C[Reference Implementation Files]
    C --> D[Generate Code with Cursor]
    D --> E[Validate Against Quality Gates]
    E --> F{Compliance Check}
    F -->|Pass| G[Commit with Context]
    F -->|Fail| H[Refine Context & Retry]
    H --> D
```

## 📈 Performance Optimization

### Context Performance Metrics
```yaml
target_metrics:
  context_assembly_time: < 50ms
  token_utilization: > 95%
  cache_hit_rate: > 80%
  compression_ratio: 3:1
  
educational_compliance:
  terminology_accuracy: 100%
  geometry_preservation: > 99%
  script_rendering: perfect
  processing_speed: < 30s
```

### Context Caching Strategy
```python
class ContextCache:
    def __init__(self):
        self.cache = LRUCache(maxsize=100)
        self.ttl = 3600  # 1 hour
        
    def get_or_build_context(self, key: str, builder_func):
        """Efficient context retrieval with caching"""
        if key in self.cache:
            context, timestamp = self.cache[key]
            if time.time() - timestamp < self.ttl:
                return context
        
        # Build new context
        context = builder_func()
        self.cache[key] = (context, time.time())
        return context
```

## 🔍 Context Quality Assurance

### Validation Checklist
```python
class ContextValidator:
    def validate_context(self, context: str) -> ValidationResult:
        """Ensure context meets quality standards"""
        checks = [
            self._check_ncert_compliance(context),
            self._verify_technical_accuracy(context),
            self._validate_file_references(context),
            self._check_token_efficiency(context),
            self._verify_educational_requirements(context)
        ]
        
        return ValidationResult(
            passed=all(checks),
            details=[check.details for check in checks],
            recommendations=self._generate_improvements(checks)
        )
```

### Context Improvement Loop
```python
async def improve_context_iteratively(initial_context: str):
    """Continuously improve context based on usage"""
    validator = ContextValidator()
    optimizer = ContextOptimizer()
    
    current_context = initial_context
    
    for iteration in range(MAX_ITERATIONS):
        # Validate current context
        validation = validator.validate_context(current_context)
        
        if validation.score > QUALITY_THRESHOLD:
            break
            
        # Optimize based on feedback
        current_context = await optimizer.optimize(
            current_context,
            validation.recommendations
        )
        
        # Track improvements
        await track_context_evolution(iteration, current_context)
    
    return current_context
```

## 🎓 Educational Domain Integration

### NCERT Compliance Context
```python
NCERT_CONTEXT = {
    'glossary_path': '@data/ncert_glossary.json',
    'validation_rules': '@config/ncert_validation.yaml',
    'subject_mappings': {
        'mathematics': '@data/subjects/math_terms.json',
        'science': '@data/subjects/science_terms.json',
        'social_studies': '@data/subjects/social_terms.json'
    },
    'script_requirements': {
        'hindi': 'Devanagari with proper conjuncts',
        'tamil': 'Tamil with proper combining marks',
        'telugu': 'Telugu with proper vattu forms'
    }
}
```

## 🔄 Continuous Context Improvement

### Feedback Collection
```python
class ContextFeedbackCollector:
    async def collect_developer_feedback(self, session_id: str):
        """Gather feedback on context effectiveness"""
        return {
            'context_completeness': await self._rate_completeness(),
            'response_quality': await self._rate_ai_responses(),
            'development_speed': await self._measure_productivity(),
            'suggestions': await self._collect_improvements()
        }
```

### Context Evolution Tracking
```sql
-- Track context effectiveness over time
CREATE TABLE context_metrics (
    session_id UUID,
    timestamp TIMESTAMP,
    context_version VARCHAR(50),
    token_count INTEGER,
    quality_score FLOAT,
    compliance_score FLOAT,
    developer_satisfaction INTEGER,
    task_completion_time INTERVAL
);
```

## 📚 Best Practices

1. **Always Start with Domain Context**: Load educational requirements first
2. **Layer Technical Context**: Add implementation details progressively
3. **Validate Continuously**: Check compliance at every step
4. **Cache Aggressively**: Reuse context across similar tasks
5. **Monitor and Improve**: Track effectiveness metrics continuously
6. **Document Context Changes**: Version control context templates
7. **Share Context Patterns**: Maintain team-wide context library

## 🚨 Critical Reminders

- **NEVER** compromise on geometric fidelity
- **ALWAYS** validate NCERT terminology
- **ENSURE** proper Indic script rendering
- **MAINTAIN** < 30 second processing time
- **PRESERVE** educational accuracy at all costs