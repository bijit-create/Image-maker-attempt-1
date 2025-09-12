"""
Context engineering API router for integration with context management system
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, List, Any, Optional
import structlog
import json
from pathlib import Path

from backend.config import settings

logger = structlog.get_logger()
router = APIRouter()

@router.get("/context-pack")
async def get_context_pack():
    """Get the current context pack for educational translation"""
    try:
        context_pack_path = settings.CONTEXT_PACK_PATH
        
        if context_pack_path.exists():
            with open(context_pack_path, 'r', encoding='utf-8') as f:
                context_pack = json.load(f)
        else:
            # Generate default context pack
            context_pack = await _generate_default_context_pack()
        
        logger.info("Context pack retrieved", size=len(str(context_pack)))
        return context_pack
        
    except Exception as e:
        logger.error("Failed to retrieve context pack", error=str(e))
        raise HTTPException(status_code=500, detail=f"Context pack retrieval failed: {str(e)}")

@router.post("/build-context-pack")
async def build_context_pack():
    """Build and save a new context pack"""
    try:
        # This would integrate with the context builder from scripts/context/
        context_pack = await _generate_default_context_pack()
        
        # Save to file
        context_pack_path = settings.CONTEXT_PACK_PATH
        context_pack_path.parent.mkdir(exist_ok=True)
        
        with open(context_pack_path, 'w', encoding='utf-8') as f:
            json.dump(context_pack, f, indent=2, ensure_ascii=False)
        
        logger.info("Context pack built and saved", path=str(context_pack_path))
        
        return {
            "success": True,
            "message": "Context pack built successfully",
            "path": str(context_pack_path),
            "size": len(str(context_pack))
        }
        
    except Exception as e:
        logger.error("Failed to build context pack", error=str(e))
        raise HTTPException(status_code=500, detail=f"Context pack build failed: {str(e)}")

@router.get("/domain-rules")
async def get_domain_rules():
    """Get educational domain rules and constraints"""
    return {
        "critical_rules": [
            "NEVER alter geometric elements during translation",
            "ALWAYS maintain NCERT glossary compliance", 
            "PRESERVE educational content accuracy 100%",
            "ENSURE proper Indic script text shaping"
        ],
        "geometry_preservation": {
            "required": True,
            "tolerance": settings.GEOMETRY_TOLERANCE,
            "elements_to_preserve": ["viewBox", "coordinates", "transforms", "paths"]
        },
        "ncert_compliance": {
            "required": True,
            "accuracy_threshold": settings.TERMINOLOGY_ACCURACY_REQUIRED,
            "protected_terms_validation": True
        },
        "indic_script_rules": {
            "font_families": {
                "hi": "Noto Sans Devanagari",
                "ta": "Noto Sans Tamil", 
                "te": "Noto Sans Telugu",
                "kn": "Noto Sans Kannada",
                "ml": "Noto Sans Malayalam",
                "bn": "Noto Sans Bengali",
                "gu": "Noto Sans Gujarati",
                "mr": "Noto Sans Devanagari",
                "pa": "Noto Sans Gurmukhi"
            },
            "shaping_engine": "HarfBuzz",
            "conjunct_handling": True
        },
        "educational_integrity": {
            "preserve_diagrams": True,
            "preserve_labels": True,
            "preserve_axes": True,
            "preserve_legends": True,
            "semantic_drift_allowed": False
        }
    }

@router.get("/language-contexts")
async def get_language_contexts():
    """Get language-specific contexts for translation"""
    return {
        "supported_languages": [
            {
                "code": "hi",
                "name": "Hindi",
                "script": "Devanagari",
                "font": "Noto Sans Devanagari",
                "shaping": "complex",
                "glossary_available": True
            },
            {
                "code": "ta", 
                "name": "Tamil",
                "script": "Tamil",
                "font": "Noto Sans Tamil",
                "shaping": "complex",
                "glossary_available": True
            },
            {
                "code": "te",
                "name": "Telugu", 
                "script": "Telugu",
                "font": "Noto Sans Telugu",
                "shaping": "complex",
                "glossary_available": False
            },
            {
                "code": "en",
                "name": "English",
                "script": "Latin", 
                "font": "Inter",
                "shaping": "simple",
                "glossary_available": True
            }
        ],
        "script_properties": {
            "devanagari": {
                "conjuncts": True,
                "matras": True,
                "reordering": True,
                "normalization": "NFC"
            },
            "tamil": {
                "conjuncts": True,
                "matras": True,
                "reordering": True,
                "normalization": "NFC"
            },
            "latin": {
                "conjuncts": False,
                "matras": False,
                "reordering": False,
                "normalization": "NFC"
            }
        }
    }

@router.get("/quality-targets")
async def get_quality_targets():
    """Get quality targets and performance metrics"""
    return {
        "processing_targets": {
            "translation_time": "< 30s avg",
            "context_assembly": "< 50ms P95", 
            "ocr_processing": "< 15s",
            "geometry_validation": "< 5s"
        },
        "quality_targets": {
            "ncert_compliance": "100%",
            "geometry_preservation": ">= 99%",
            "translation_quality": ">= 95%",
            "script_rendering": ">= 80%"
        },
        "performance_metrics": [
            {
                "name": "Token optimization",
                "target": "< 8000 tokens",
                "description": "Context assembly within token limits"
            },
            {
                "name": "Cache hit rate", 
                "target": "> 70%",
                "description": "Translation cache effectiveness"
            },
            {
                "name": "Error rate",
                "target": "< 1%", 
                "description": "System reliability"
            }
        ]
    }

@router.get("/glossary-stats")
async def get_glossary_stats():
    """Get NCERT glossary statistics"""
    try:
        from backend.utils.ncert_glossary import NCERTGlossaryManager
        
        glossary_manager = NCERTGlossaryManager()
        stats = glossary_manager.get_stats()
        
        return {
            "success": True,
            "stats": stats
        }
        
    except Exception as e:
        logger.error("Failed to get glossary stats", error=str(e))
        raise HTTPException(status_code=500, detail=f"Glossary stats retrieval failed: {str(e)}")

@router.post("/validate-context")
async def validate_context(
    task_type: str,
    context_content: str,
    target_tokens: int = 8000
):
    """Validate context for a specific task"""
    try:
        # Basic context validation
        token_count = len(context_content.split())  # Rough token estimation
        
        validation_result = {
            "valid": token_count <= target_tokens,
            "token_count": token_count,
            "target_tokens": target_tokens,
            "compression_ratio": token_count / target_tokens if target_tokens > 0 else 0,
            "task_type": task_type,
            "recommendations": []
        }
        
        if token_count > target_tokens:
            validation_result["recommendations"].append(
                f"Context exceeds token limit by {token_count - target_tokens} tokens"
            )
            validation_result["recommendations"].append(
                "Consider summarizing or removing less critical information"
            )
        else:
            validation_result["recommendations"].append(
                "Context size is within acceptable limits"
            )
        
        logger.info(
            "Context validation completed",
            task_type=task_type,
            token_count=token_count,
            valid=validation_result["valid"]
        )
        
        return validation_result
        
    except Exception as e:
        logger.error("Context validation failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Context validation failed: {str(e)}")

async def _generate_default_context_pack() -> Dict[str, Any]:
    """Generate a default context pack"""
    return {
        "meta": {
            "name": "Educational Translation Context Pack",
            "version": "1.0.0",
            "generated_at": "2024-01-01T12:00:00Z",
            "description": "Context pack for NCERT-compliant educational image translation"
        },
        "repo_map": {
            "backend": {
                "services": [
                    "translation_service.py - Core translation with NCERT compliance",
                    "ocr_service.py - Multi-script text extraction", 
                    "svg_processor.py - Geometry-preserving SVG processing"
                ],
                "models": [
                    "translation.py - Translation request/response models",
                    "quality.py - Quality gates and metrics models"
                ],
                "utils": [
                    "ncert_glossary.py - Protected terminology management"
                ]
            },
            "frontend": {
                "pages": [
                    "TranslatePage.tsx - Main translation interface",
                    "HomePage.tsx - Landing page with features"
                ],
                "components": [
                    "LanguageSelector.tsx - Multi-script language selection",
                    "QualityGatesDisplay.tsx - Quality validation results",
                    "TranslationPreview.tsx - Side-by-side preview"
                ]
            }
        },
        "domain_rules": await get_domain_rules(),
        "language_contexts": await get_language_contexts(),
        "quality_targets": await get_quality_targets(),
        "notes": "Optimized context for educational translation workflows"
    }
