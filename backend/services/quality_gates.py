"""
Quality gates validation service for educational translation
"""

import asyncio
from typing import List, Dict, Any, Tuple
import structlog

from backend.models.quality import QualityGate, PerformanceMetric
from backend.config import settings

logger = structlog.get_logger()

class QualityGateValidator:
    """Service for validating quality gates in educational translation"""
    
    def __init__(self):
        self.gates_config = self._load_gates_config()
    
    def _load_gates_config(self) -> Dict[str, Any]:
        """Load quality gates configuration"""
        return {
            "ncert_compliance": {
                "threshold": settings.TERMINOLOGY_ACCURACY_REQUIRED,
                "weight": 0.4,
                "required": True
            },
            "geometry_preservation": {
                "threshold": 0.99,
                "weight": 0.3,
                "required": True
            },
            "translation_quality": {
                "threshold": settings.TRANSLATION_QUALITY_THRESHOLD,
                "weight": 0.2,
                "required": True
            },
            "script_rendering": {
                "threshold": 0.8,
                "weight": 0.1,
                "required": False
            },
            "ocr_confidence": {
                "threshold": settings.OCR_CONFIDENCE_THRESHOLD,
                "weight": 0.1,
                "required": True
            }
        }
    
    async def validate_all_gates(
        self,
        translation_data: Dict[str, Any]
    ) -> Tuple[List[QualityGate], float]:
        """
        Validate all quality gates for a translation
        
        Args:
            translation_data: Dictionary containing all translation data
            
        Returns:
            Tuple of (quality_gates, overall_score)
        """
        quality_gates = []
        
        # NCERT Compliance Gate
        if "ncert_validation" in translation_data:
            ncert_gate = await self._validate_ncert_compliance(
                translation_data["ncert_validation"]
            )
            quality_gates.append(ncert_gate)
        
        # Geometry Preservation Gate
        if "geometry_validation" in translation_data:
            geometry_gate = await self._validate_geometry_preservation(
                translation_data["geometry_validation"]
            )
            quality_gates.append(geometry_gate)
        
        # Translation Quality Gate
        if "translation_metrics" in translation_data:
            quality_gate = await self._validate_translation_quality(
                translation_data["translation_metrics"]
            )
            quality_gates.append(quality_gate)
        
        # Script Rendering Gate
        if "script_validation" in translation_data:
            script_gate = await self._validate_script_rendering(
                translation_data["script_validation"]
            )
            quality_gates.append(script_gate)
        
        # OCR Confidence Gate
        if "ocr_validation" in translation_data:
            ocr_gate = await self._validate_ocr_confidence(
                translation_data["ocr_validation"]
            )
            quality_gates.append(ocr_gate)
        
        # Calculate overall score
        overall_score = self._calculate_overall_score(quality_gates)
        
        logger.info(
            "Quality gates validation completed",
            total_gates=len(quality_gates),
            passed_gates=sum(1 for gate in quality_gates if gate.passed),
            overall_score=overall_score
        )
        
        return quality_gates, overall_score
    
    async def _validate_ncert_compliance(self, validation_data: Dict) -> QualityGate:
        """Validate NCERT terminology compliance"""
        compliance_score = validation_data.get("compliance_score", 0.0)
        threshold = self.gates_config["ncert_compliance"]["threshold"]
        
        passed = compliance_score >= threshold
        
        return QualityGate(
            id="ncert_compliance",
            description="NCERT Terminology Compliance",
            required=True,
            passed=passed,
            score=compliance_score,
            threshold=threshold,
            observed=compliance_score,
            notes=f"Protected terms: {validation_data.get('protected_terms_count', 0)}, "
                  f"Correct: {validation_data.get('correct_translations', 0)}"
        )
    
    async def _validate_geometry_preservation(self, validation_data: Dict) -> QualityGate:
        """Validate geometry preservation"""
        geometry_preserved = validation_data.get("geometry_preserved", False)
        
        # Convert boolean to score
        score = 1.0 if geometry_preserved else 0.0
        threshold = self.gates_config["geometry_preservation"]["threshold"]
        
        return QualityGate(
            id="geometry_preservation",
            description="SVG Geometry Preservation",
            required=True,
            passed=geometry_preserved,
            score=score,
            threshold=threshold,
            observed=score,
            notes="ViewBox, coordinates, and transforms validation"
        )
    
    async def _validate_translation_quality(self, metrics_data: Dict) -> QualityGate:
        """Validate overall translation quality"""
        quality_score = metrics_data.get("quality_score", 0.0)
        threshold = self.gates_config["translation_quality"]["threshold"]
        
        passed = quality_score >= threshold
        
        return QualityGate(
            id="translation_quality",
            description="Translation Quality Assessment",
            required=True,
            passed=passed,
            score=quality_score,
            threshold=threshold,
            observed=quality_score,
            notes=f"Based on length ratio, content preservation, and fluency"
        )
    
    async def _validate_script_rendering(self, validation_data: Dict) -> QualityGate:
        """Validate Indic script rendering quality"""
        rendering_quality = validation_data.get("rendering_quality", 0.0)
        threshold = self.gates_config["script_rendering"]["threshold"]
        
        passed = rendering_quality >= threshold
        
        return QualityGate(
            id="script_rendering",
            description="Indic Script Rendering Quality",
            required=False,
            passed=passed,
            score=rendering_quality,
            threshold=threshold,
            observed=rendering_quality,
            notes="Conjuncts, matras, and font rendering validation"
        )
    
    async def _validate_ocr_confidence(self, validation_data: Dict) -> QualityGate:
        """Validate OCR confidence levels"""
        avg_confidence = validation_data.get("average_confidence", 0.0)
        threshold = self.gates_config["ocr_confidence"]["threshold"]
        
        passed = avg_confidence >= threshold
        
        return QualityGate(
            id="ocr_confidence",
            description="OCR Confidence Threshold",
            required=True,
            passed=passed,
            score=avg_confidence,
            threshold=threshold,
            observed=avg_confidence,
            notes=f"Text regions: {validation_data.get('regions_count', 0)}"
        )
    
    def _calculate_overall_score(self, quality_gates: List[QualityGate]) -> float:
        """Calculate weighted overall quality score"""
        if not quality_gates:
            return 0.0
        
        total_weight = 0.0
        weighted_score = 0.0
        
        for gate in quality_gates:
            weight = self.gates_config.get(gate.id, {}).get("weight", 1.0)
            total_weight += weight
            
            if gate.score is not None:
                weighted_score += gate.score * weight
            else:
                # If no score, use pass/fail as 1.0/0.0
                weighted_score += (1.0 if gate.passed else 0.0) * weight
        
        return weighted_score / total_weight if total_weight > 0 else 0.0
    
    async def get_failed_required_gates(self, quality_gates: List[QualityGate]) -> List[QualityGate]:
        """Get list of failed required gates"""
        return [gate for gate in quality_gates if gate.required and not gate.passed]
    
    async def generate_recommendations(self, quality_gates: List[QualityGate]) -> List[str]:
        """Generate improvement recommendations based on quality gates"""
        recommendations = []
        
        failed_required = await self.get_failed_required_gates(quality_gates)
        
        if not failed_required:
            recommendations.append("✅ All required quality gates passed - translation ready for use")
        else:
            recommendations.append("❌ Critical quality issues detected - review required before use")
            
            for gate in failed_required:
                if gate.id == "ncert_compliance":
                    recommendations.append("• Review NCERT terminology and ensure protected terms are correctly translated")
                elif gate.id == "geometry_preservation":
                    recommendations.append("• Check SVG processing - geometric elements may have been altered")
                elif gate.id == "translation_quality":
                    recommendations.append("• Review translation quality - content may need manual review")
                elif gate.id == "ocr_confidence":
                    recommendations.append("• Improve image quality or use higher resolution source files")
        
        # Add specific recommendations for warning-level issues
        for gate in quality_gates:
            if not gate.required and not gate.passed:
                if gate.id == "script_rendering":
                    recommendations.append("• Consider updating font configuration for better Indic script rendering")
        
        return recommendations
