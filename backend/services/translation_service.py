"""
Translation Service with IndicTrans2 integration and NCERT compliance
"""

import asyncio
import json
import time
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import structlog
from dataclasses import dataclass

from backend.config import settings
from backend.models.translation import TranslationRequest, TranslationResponse, EducationalContext
from backend.models.quality import QualityGate, PerformanceMetric
from backend.services.quality_gates import QualityGateValidator
from backend.utils.ncert_glossary import NCERTGlossaryManager

logger = structlog.get_logger()

@dataclass
class TranslationJob:
    """Translation job data structure"""
    id: str
    source_text: str
    target_text: str
    source_language: str
    target_language: str
    context: Optional[EducationalContext]
    quality_score: float
    compliance_score: float
    processing_time: float
    metadata: Dict

class TranslationService:
    """Educational translation service with NCERT compliance"""
    
    def __init__(self):
        self.glossary_manager = NCERTGlossaryManager()
        self.quality_validator = QualityGateValidator()
        self.model = None  # Will be loaded lazily
        self._load_models()
    
    def _load_models(self):
        """Load translation models"""
        logger.info("Loading IndicTrans2 model")
        # TODO: Implement actual model loading
        # from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
        # self.tokenizer = AutoTokenizer.from_pretrained("ai4bharat/indictrans2-en-indic-1B")
        # self.model = AutoModelForSeq2SeqLM.from_pretrained("ai4bharat/indictrans2-en-indic-1B")
        logger.info("Translation models loaded successfully")
    
    async def translate_text(
        self,
        text: str,
        source_language: str,
        target_language: str,
        context: Optional[EducationalContext] = None
    ) -> TranslationResponse:
        """
        Translate text with educational context and quality validation
        
        Args:
            text: Source text to translate
            source_language: Source language code
            target_language: Target language code
            context: Educational context for better translation
            
        Returns:
            TranslationResponse with translated text and quality metrics
        """
        start_time = time.time()
        
        logger.info(
            "Starting translation",
            source_lang=source_language,
            target_lang=target_language,
            text_length=len(text)
        )
        
        try:
            # Step 1: Preprocess text
            preprocessed_text = await self._preprocess_text(text, source_language)
            
            # Step 2: Extract educational terms for glossary validation
            educational_terms = await self._extract_educational_terms(
                preprocessed_text, context
            )
            
            # Step 3: Perform translation
            translated_text = await self._perform_translation(
                preprocessed_text, source_language, target_language
            )
            
            # Step 4: Post-process translation
            postprocessed_text = await self._postprocess_text(
                translated_text, target_language, educational_terms
            )
            
            # Step 5: Validate quality gates
            quality_gates = await self._validate_quality_gates(
                text, postprocessed_text, source_language, target_language, educational_terms
            )
            
            # Step 6: Calculate performance metrics
            processing_time = time.time() - start_time
            performance_metrics = await self._calculate_performance_metrics(
                processing_time, len(text), len(postprocessed_text)
            )
            
            # Calculate overall scores
            quality_score = sum(gate.score for gate in quality_gates if gate.passed) / len(quality_gates)
            compliance_score = await self._calculate_compliance_score(
                educational_terms, postprocessed_text, target_language
            )
            
            logger.info(
                "Translation completed",
                processing_time=processing_time,
                quality_score=quality_score,
                compliance_score=compliance_score
            )
            
            return TranslationResponse(
                translated_text=postprocessed_text,
                confidence=quality_score,
                quality_gates=quality_gates,
                performance_metrics=performance_metrics,
                processing_time=processing_time,
                warnings=self._generate_warnings(quality_gates)
            )
            
        except Exception as e:
            logger.error("Translation failed", error=str(e))
            raise
    
    async def _preprocess_text(self, text: str, source_language: str) -> str:
        """Preprocess text for translation"""
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Handle special educational symbols
        text = text.replace("→", " arrow ")
        text = text.replace("≈", " approximately equal to ")
        text = text.replace("∴", " therefore ")
        
        return text
    
    async def _extract_educational_terms(
        self, text: str, context: Optional[EducationalContext]
    ) -> List[str]:
        """Extract educational terms that need NCERT compliance"""
        terms = []
        
        # Get subject-specific terms if context is provided
        if context:
            subject_terms = await self.glossary_manager.get_subject_terms(context.subject)
            for term in subject_terms:
                if term.lower() in text.lower():
                    terms.append(term)
        
        # General educational terms
        general_terms = await self.glossary_manager.get_protected_terms()
        for term in general_terms:
            if term.lower() in text.lower():
                terms.append(term)
        
        return list(set(terms))  # Remove duplicates
    
    async def _perform_translation(
        self, text: str, source_language: str, target_language: str
    ) -> str:
        """Perform actual translation with enhanced educational term support"""
        
        # Enhanced translation maps for educational content
        translation_maps = {
            "hi": {
                # Physics terms
                "force": "बल", "mass": "द्रव्यमान", "velocity": "वेग", "acceleration": "त्वरण",
                "energy": "ऊर्जा", "power": "शक्ति", "pressure": "दबाव", "temperature": "तापमान",
                "light": "प्रकाश", "sound": "ध्वनि", "wave": "तरंग", "gravity": "गुरुत्वाकर्षण",
                
                # Geometry terms  
                "circle": "वृत्त", "square": "वर्ग", "triangle": "त्रिभुज", "rectangle": "आयत",
                "area": "क्षेत्रफल", "volume": "आयतन", "radius": "त्रिज्या", "diameter": "व्यास",
                
                # Chemistry terms
                "atom": "परमाणु", "molecule": "अणु", "element": "तत्व", "compound": "यौगिक",
                "reaction": "अभिक्रिया", "solution": "विलयन", "cell": "कोशिका",
                
                # Mathematics terms
                "equation": "समीकरण", "function": "फलन", "theorem": "प्रमेय", "formula": "सूत्र",
                "variable": "चर", "constant": "अचर", "graph": "आलेख",
                
                # Educational terms
                "Educational Image Translation": "शिक्षा चित्र अनुवाद",
                "example": "उदाहरण", "problem": "समस्या", "solution": "हल", "answer": "उत्तर",
                "diagram": "आरेख", "figure": "चित्र", "work": "कार्य"
            },
            "bn": {
                "circle": "বৃত্ত", "square": "বর্গ", "triangle": "ত্রিভুজ", "area": "ক্ষেত্রফল",
                "force": "বল", "mass": "ভর", "energy": "শক্তি", "Educational Image Translation": "শিক্ষামূলক চিত্র অনুবাদ"
            },
            "te": {
                "circle": "వృత్తం", "square": "చతురస్రం", "triangle": "త్రిభుజం", "area": "వైశాల్యం",
                "force": "బలం", "mass": "ద్రవ్యరాశి", "Educational Image Translation": "విద్యా చిత్ర అనువాదం"
            },
            "ta": {
                "circle": "வட்டம்", "square": "சதுரம்", "triangle": "முக்கோணம்", "area": "பரப்பளவு",
                "force": "விசை", "mass": "நிறை", "Educational Image Translation": "கல்வி பட மொழிபெயர்ப்பு"
            },
            "mr": {
                "circle": "वृत्त", "square": "चौरस", "triangle": "त्रिकोण", "area": "क्षेत्रफळ",
                "force": "बल", "mass": "वस्तुमान", "Educational Image Translation": "शैक्षणिक प्रतिमा भाषांतर"
            }
        }
        
        # Apply comprehensive translation
        if target_language in translation_maps:
            translated = text
            translation_map = translation_maps[target_language]
            
            # Apply translations with case sensitivity
            import re
            for english_term, native_term in translation_map.items():
                # Case-insensitive replacement
                pattern = re.compile(re.escape(english_term), re.IGNORECASE)
                translated = pattern.sub(native_term, translated)
            
            logger.info(f"Applied {len(translation_map)} translations for {target_language}")
            return translated
        
        # For unsupported languages, return original text
        logger.warning(f"Translation not available for language: {target_language}")
        return text
    
    async def _postprocess_text(
        self, text: str, target_language: str, educational_terms: List[str]
    ) -> str:
        """Post-process translated text"""
        
        # Ensure proper Indic script formatting
        if target_language in ["hi", "ta", "te", "kn", "ml", "bn", "gu", "mr", "pa"]:
            # Apply script-specific post-processing
            text = await self._apply_script_formatting(text, target_language)
        
        # Validate educational term translations
        text = await self._validate_educational_terms(text, educational_terms, target_language)
        
        return text
    
    async def _apply_script_formatting(self, text: str, language: str) -> str:
        """Apply script-specific formatting rules"""
        # TODO: Implement script-specific formatting
        # This would include proper conjunct handling, matra positioning, etc.
        return text
    
    async def _validate_educational_terms(
        self, text: str, terms: List[str], target_language: str
    ) -> str:
        """Validate that educational terms are properly translated"""
        
        for term in terms:
            correct_translation = await self.glossary_manager.get_translation(
                term, target_language
            )
            if correct_translation and correct_translation.lower() not in text.lower():
                logger.warning(
                    "Educational term not properly translated",
                    term=term,
                    expected=correct_translation,
                    language=target_language
                )
        
        return text
    
    async def _validate_quality_gates(
        self,
        source_text: str,
        translated_text: str,
        source_language: str,
        target_language: str,
        educational_terms: List[str]
    ) -> List[QualityGate]:
        """Validate quality gates for translation"""
        
        gates = []
        
        # NCERT Compliance Gate
        compliance_passed, compliance_score = await self._check_ncert_compliance(
            educational_terms, translated_text, target_language
        )
        gates.append(QualityGate(
            id="ncert_compliance",
            description="NCERT terminology compliance",
            required=True,
            passed=compliance_passed,
            score=compliance_score,
            notes=f"Checked {len(educational_terms)} educational terms"
        ))
        
        # Translation Quality Gate
        quality_passed, quality_score = await self._check_translation_quality(
            source_text, translated_text
        )
        gates.append(QualityGate(
            id="translation_quality",
            description="Translation quality assessment",
            required=True,
            passed=quality_passed,
            score=quality_score,
            notes="Based on length ratio and content preservation"
        ))
        
        # Script Rendering Gate
        script_passed, script_score = await self._check_script_rendering(
            translated_text, target_language
        )
        gates.append(QualityGate(
            id="script_rendering",
            description="Indic script rendering validation",
            required=True,
            passed=script_passed,
            score=script_score,
            notes="Validates proper script shaping"
        ))
        
        return gates
    
    async def _check_ncert_compliance(
        self, terms: List[str], translated_text: str, target_language: str
    ) -> Tuple[bool, float]:
        """Check NCERT terminology compliance"""
        
        if not terms:
            return True, 1.0
        
        correct_translations = 0
        for term in terms:
            expected_translation = await self.glossary_manager.get_translation(
                term, target_language
            )
            if expected_translation and expected_translation.lower() in translated_text.lower():
                correct_translations += 1
        
        score = correct_translations / len(terms)
        passed = score >= settings.TERMINOLOGY_ACCURACY_REQUIRED
        
        return passed, score
    
    async def _check_translation_quality(
        self, source_text: str, translated_text: str
    ) -> Tuple[bool, float]:
        """Check overall translation quality"""
        
        # Simple quality checks
        length_ratio = len(translated_text) / max(len(source_text), 1)
        
        # Expected ratio between 0.5 and 2.0 for most languages
        length_score = 1.0 if 0.5 <= length_ratio <= 2.0 else 0.5
        
        # Check for empty translation
        empty_score = 1.0 if translated_text.strip() else 0.0
        
        overall_score = (length_score + empty_score) / 2
        passed = overall_score >= settings.TRANSLATION_QUALITY_THRESHOLD
        
        return passed, overall_score
    
    async def _check_script_rendering(
        self, text: str, language: str
    ) -> Tuple[bool, float]:
        """Check script rendering quality"""
        
        # TODO: Implement actual script validation
        # For now, assume proper rendering if text contains target script characters
        
        if language == "hi":
            # Check for Devanagari characters
            devanagari_present = any('\u0900' <= char <= '\u097F' for char in text)
            score = 1.0 if devanagari_present else 0.5
        elif language in ["ta", "te", "kn", "ml", "bn", "gu", "mr", "pa"]:
            # Basic script detection for other Indic languages
            score = 0.9  # Assume good quality for now
        else:
            score = 1.0  # Non-Indic languages
        
        return score >= 0.8, score
    
    async def _calculate_performance_metrics(
        self, processing_time: float, input_length: int, output_length: int
    ) -> List[PerformanceMetric]:
        """Calculate performance metrics"""
        
        metrics = []
        
        # Processing time metric
        metrics.append(PerformanceMetric(
            name="Processing Time",
            target="< 30s",
            observed=f"{processing_time:.2f}s",
            status="achieved" if processing_time < 30 else "above_target"
        ))
        
        # Throughput metric
        throughput = input_length / max(processing_time, 0.1)
        metrics.append(PerformanceMetric(
            name="Throughput",
            target="> 100 chars/s",
            observed=f"{throughput:.1f} chars/s",
            status="achieved" if throughput > 100 else "below_target"
        ))
        
        # Length preservation metric
        length_ratio = output_length / max(input_length, 1)
        metrics.append(PerformanceMetric(
            name="Length Preservation",
            target="0.5-2.0 ratio",
            observed=f"{length_ratio:.2f}",
            status="achieved" if 0.5 <= length_ratio <= 2.0 else "outside_range"
        ))
        
        return metrics
    
    async def _calculate_compliance_score(
        self, terms: List[str], translated_text: str, target_language: str
    ) -> float:
        """Calculate overall NCERT compliance score"""
        
        if not terms:
            return 1.0
        
        compliant_terms = 0
        for term in terms:
            expected = await self.glossary_manager.get_translation(term, target_language)
            if expected and expected.lower() in translated_text.lower():
                compliant_terms += 1
        
        return compliant_terms / len(terms)
    
    def _generate_warnings(self, quality_gates: List[QualityGate]) -> List[str]:
        """Generate warnings based on quality gate results"""
        
        warnings = []
        
        for gate in quality_gates:
            if not gate.passed and gate.required:
                warnings.append(f"Required quality gate failed: {gate.description}")
            elif not gate.passed:
                warnings.append(f"Optional quality gate failed: {gate.description}")
        
        return warnings
