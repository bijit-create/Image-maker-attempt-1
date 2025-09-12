"""
Translation models and data structures
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class LanguageCode(str, Enum):
    """Supported language codes"""
    ENGLISH = "en"
    HINDI = "hi"
    TAMIL = "ta"
    TELUGU = "te"
    KANNADA = "kn"
    MALAYALAM = "ml"
    BENGALI = "bn"
    GUJARATI = "gu"
    MARATHI = "mr"
    PUNJABI = "pa"
    ODIA = "or"
    ASSAMESE = "as"
    URDU = "ur"
    SANSKRIT = "sa"

class EducationalContext(BaseModel):
    """Educational context for translation"""
    subject: str = Field(..., description="Subject area (math, science, etc.)")
    grade_level: int = Field(..., ge=1, le=12, description="Grade level (1-12)")
    curriculum: str = Field(default="NCERT", description="Curriculum standard")
    difficulty: str = Field(default="intermediate", description="Difficulty level")
    learning_objectives: Optional[List[str]] = Field(default=None, description="Learning objectives")

class TranslationRequest(BaseModel):
    """Request for text translation"""
    text: str = Field(..., min_length=1, description="Text to translate")
    source_language: LanguageCode = Field(..., description="Source language code")
    target_language: LanguageCode = Field(..., description="Target language code")
    context: Optional[EducationalContext] = Field(default=None, description="Educational context")
    preserve_geometry: bool = Field(default=True, description="Preserve geometric elements")
    validate_ncert: bool = Field(default=True, description="Validate NCERT compliance")

class SVGTranslationRequest(TranslationRequest):
    """Request for SVG translation"""
    svg_content: str = Field(..., description="SVG content to translate")
    preserve_geometry: bool = Field(default=True, description="Must preserve geometry")
    element_mapping: Optional[Dict[str, str]] = Field(default=None, description="Element ID mapping")

class TranslationResponse(BaseModel):
    """Response from translation service"""
    translated_text: str = Field(..., description="Translated text")
    confidence: float = Field(..., ge=0, le=1, description="Translation confidence score")
    quality_gates: List["QualityGate"] = Field(..., description="Quality gate results")
    performance_metrics: List["PerformanceMetric"] = Field(..., description="Performance metrics")
    processing_time: float = Field(..., description="Processing time in seconds")
    warnings: Optional[List[str]] = Field(default=None, description="Translation warnings")

class SVGTranslationResponse(TranslationResponse):
    """Response from SVG translation"""
    translated_svg: str = Field(..., description="Translated SVG content")
    geometry_preserved: bool = Field(..., description="Whether geometry was preserved")
    element_mapping: Dict[str, str] = Field(..., description="Element ID mapping")

class BatchTranslationRequest(BaseModel):
    """Request for batch translation"""
    texts: List[str] = Field(..., min_items=1, description="Texts to translate")
    source_language: LanguageCode = Field(..., description="Source language code")
    target_language: LanguageCode = Field(..., description="Target language code")
    context: Optional[EducationalContext] = Field(default=None, description="Educational context")

class BatchTranslationResponse(BaseModel):
    """Response from batch translation"""
    translations: List[TranslationResponse] = Field(..., description="Translation results")
    overall_quality: float = Field(..., description="Overall quality score")
    total_processing_time: float = Field(..., description="Total processing time")

# Import to resolve forward references
from backend.models.quality import QualityGate, PerformanceMetric

# Update forward references
TranslationResponse.model_rebuild()
SVGTranslationResponse.model_rebuild()
