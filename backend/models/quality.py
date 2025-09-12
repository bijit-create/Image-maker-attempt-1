"""
Quality assurance models and data structures
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum

class QualityGateStatus(str, Enum):
    """Quality gate status enumeration"""
    PASS = "pass"
    FAIL = "fail"
    WARNING = "warning"
    PENDING = "pending"

class PerformanceStatus(str, Enum):
    """Performance metric status"""
    ACHIEVED = "achieved"
    BELOW_TARGET = "below_target"
    ABOVE_TARGET = "above_target"
    NOT_MEASURED = "not_measured"

class QualityGate(BaseModel):
    """Quality gate validation result"""
    id: str = Field(..., description="Unique gate identifier")
    description: str = Field(..., description="Human-readable description")
    required: bool = Field(..., description="Whether this gate is required")
    passed: bool = Field(..., description="Whether the gate passed") 
    score: Optional[float] = Field(default=None, ge=0, le=1, description="Quality score (0-1)")
    notes: Optional[str] = Field(default=None, description="Additional notes")
    threshold: Optional[float] = Field(default=None, description="Passing threshold")
    observed: Optional[float] = Field(default=None, description="Observed value")

class PerformanceMetric(BaseModel):
    """Performance metric measurement"""
    name: str = Field(..., description="Metric name")
    target: str = Field(..., description="Target value or range")
    observed: Optional[str] = Field(default=None, description="Observed value")
    status: PerformanceStatus = Field(default=PerformanceStatus.NOT_MEASURED, description="Metric status")
    unit: Optional[str] = Field(default=None, description="Unit of measurement")
    category: Optional[str] = Field(default=None, description="Metric category")

class QualityReport(BaseModel):
    """Comprehensive quality assessment report"""
    overall_score: float = Field(..., ge=0, le=1, description="Overall quality score")
    passed: bool = Field(..., description="Whether all required gates passed")
    quality_gates: List[QualityGate] = Field(..., description="Quality gate results")
    performance_metrics: List[PerformanceMetric] = Field(..., description="Performance metrics")
    recommendations: List[str] = Field(default_factory=list, description="Improvement recommendations")
    warnings: List[str] = Field(default_factory=list, description="Quality warnings")
    generated_at: str = Field(..., description="Report generation timestamp")

class NCERTValidationResult(BaseModel):
    """NCERT terminology validation result"""
    term: str = Field(..., description="Original term")
    expected_translation: str = Field(..., description="Expected NCERT translation")
    found_translation: Optional[str] = Field(default=None, description="Found translation")
    is_compliant: bool = Field(..., description="Whether translation is NCERT compliant")
    confidence: float = Field(..., ge=0, le=1, description="Validation confidence")
    subject: Optional[str] = Field(default=None, description="Subject area")
    grade_level: Optional[int] = Field(default=None, description="Grade level")

class GeometryValidationResult(BaseModel):
    """SVG geometry validation result"""
    elements_checked: int = Field(..., ge=0, description="Number of elements checked")
    differences_found: int = Field(..., ge=0, description="Number of differences found")
    tolerance: float = Field(..., description="Comparison tolerance used")
    viewbox_preserved: bool = Field(..., description="Whether viewBox is preserved")
    coordinates_preserved: bool = Field(..., description="Whether coordinates are preserved")
    transforms_preserved: bool = Field(..., description="Whether transforms are preserved")
    details: List[Dict[str, Any]] = Field(default_factory=list, description="Detailed differences")

class ScriptRenderingValidation(BaseModel):
    """Indic script rendering validation"""
    language: str = Field(..., description="Target language code")
    script: str = Field(..., description="Script name")
    conjuncts_valid: bool = Field(..., description="Whether conjuncts are properly formed")
    matras_positioned: bool = Field(..., description="Whether matras are properly positioned")
    grapheme_clusters_valid: bool = Field(..., description="Whether grapheme clusters are valid")
    font_support: bool = Field(..., description="Whether required fonts are available")
    overall_quality: float = Field(..., ge=0, le=1, description="Overall rendering quality")

class QualityGateConfig(BaseModel):
    """Quality gate configuration"""
    gate_id: str = Field(..., description="Gate identifier")
    description: str = Field(..., description="Gate description")
    required: bool = Field(default=True, description="Whether gate is required")
    threshold: float = Field(..., ge=0, le=1, description="Passing threshold")
    weight: float = Field(default=1.0, ge=0, description="Gate weight for overall score")
    enabled: bool = Field(default=True, description="Whether gate is enabled")

class PerformanceTarget(BaseModel):
    """Performance target configuration"""
    metric_name: str = Field(..., description="Metric name")
    target_value: float = Field(..., description="Target numeric value")
    unit: str = Field(..., description="Unit of measurement")
    direction: str = Field(..., description="'higher_better' or 'lower_better'")
    tolerance: float = Field(default=0.05, description="Acceptable tolerance")
    category: str = Field(..., description="Performance category")
