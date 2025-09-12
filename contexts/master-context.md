# Educational Image Translation - Master Context

## Critical Rules (Never Violate)
- **NEVER** alter geometric elements during translation
- **ALWAYS** maintain NCERT glossary compliance
- **PRESERVE** educational content accuracy 100%
- **ENSURE** proper Indic script text shaping
- **MAINTAIN** processing time < 30 seconds
- **VALIDATE** all translations against quality gates

## Architecture Overview
```
Frontend: @frontend/src/
├── components/TranslationInterface.tsx
├── components/PreviewPanel.tsx
├── components/TextEditor.tsx
├── store/translationStore.ts
└── styles/theme.ts

Backend: @backend/
├── services/translation_service.py
├── services/ocr_service.py
├── services/context_manager.py
├── services/quality_gates.py
└── services/image_processor.py

Models: @models/
├── ocr/
├── translation/indictrans2/
└── quality/

Tests: @tests/
├── unit/
├── integration/
└── e2e/
```

## Key Integration Points
- **Translation Pipeline**: @backend/services/translation_service.py
- **Context Manager**: @backend/services/context_manager.py
- **UI Components**: @frontend/components/TranslationInterface.tsx
- **Quality Gates**: @backend/services/quality_gates.py
- **OCR Service**: @backend/services/ocr_service.py
- **Image Processor**: @backend/services/image_processor.py

## Performance Targets
- **Translation Time**: < 30 seconds average
- **Geometry Preservation**: > 99%
- **Terminology Accuracy**: 100%
- **Script Rendering**: Perfect shaping
- **Memory Usage**: < 2GB per request
- **API Response Time**: < 5 seconds

## Educational Standards Compliance
- **NCERT Curriculum**: Full alignment required
- **Language Coverage**: 22 Indic languages supported
- **Subject Areas**: Mathematics, Science, Social Studies, Languages
- **Grade Levels**: Classes 1-12 covered
- **Assessment Integration**: Compatible with CBSE evaluation systems

## Technical Constraints
- **Input Formats**: PDF, PNG, JPG, SVG
- **Output Formats**: Translated image with overlaid text
- **Vector Processing**: Primary processing method
- **Fallback Strategy**: Raster processing when vector fails
- **Batch Processing**: Support for multiple pages/documents
- **Real-time Updates**: WebSocket integration for progress tracking

## Quality Assurance Gates
1. **Input Validation**: Format and content verification
2. **OCR Accuracy**: > 95% text extraction accuracy
3. **Translation Quality**: > 98% BLEU score target
4. **Geometry Preservation**: Pixel-perfect element positioning
5. **Script Rendering**: Native font rendering validation
6. **Educational Compliance**: NCERT terminology verification

## Development Guidelines
- **Code Style**: PEP 8 (Python), ESLint (TypeScript)
- **Testing**: 100% coverage requirement
- **Documentation**: Inline docs + API documentation
- **Version Control**: Semantic versioning
- **CI/CD**: Automated testing and deployment
- **Security**: Input sanitization and rate limiting

## Emergency Procedures
- **Data Loss**: Automatic backup every 5 minutes
- **Service Failure**: Graceful degradation with error recovery
- **Performance Degradation**: Automatic scaling and optimization
- **Security Incident**: Immediate isolation and forensic analysis

---

*This master context must be loaded before any development work. All changes must maintain backward compatibility and educational compliance.*
