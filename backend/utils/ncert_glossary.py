"""
NCERT Glossary Management for Educational Translation
Handles protected terminology validation and translation lookup
"""

import csv
import json
from typing import Dict, List, Optional, Set
from pathlib import Path
import structlog

from backend.config import settings

logger = structlog.get_logger()

class NCERTGlossaryManager:
    """Manager for NCERT educational terminology"""
    
    def __init__(self):
        self.glossaries: Dict[str, Dict[str, str]] = {}
        self.protected_terms: Set[str] = set()
        self.subject_terms: Dict[str, Set[str]] = {}
        self._load_glossaries()
    
    def _load_glossaries(self):
        """Load all NCERT glossary files"""
        
        glossary_dir = settings.NCERT_GLOSSARY_DIR
        if not glossary_dir.exists():
            logger.warning("NCERT glossary directory not found", path=str(glossary_dir))
            return
        
        # Load CSV glossary files
        for csv_file in glossary_dir.glob("*.csv"):
            try:
                self._load_csv_glossary(csv_file)
                logger.info("Loaded glossary", file=csv_file.name)
            except Exception as e:
                logger.error("Failed to load glossary", file=csv_file.name, error=str(e))
    
    def _load_csv_glossary(self, csv_path: Path):
        """Load glossary from CSV file"""
        
        # Extract language pair from filename (e.g., ncert_glossary_en_hi.csv)
        filename = csv_path.stem
        parts = filename.split('_')
        if len(parts) >= 4:
            source_lang = parts[2]
            target_lang = parts[3]
            lang_pair = f"{source_lang}_{target_lang}"
        else:
            logger.warning("Invalid glossary filename format", filename=filename)
            return
        
        glossary = {}
        protected_terms = set()
        
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                source_term = row.get('source', '').strip()
                target_term = row.get('target', '').strip()
                is_protected = row.get('protected', '1').strip() == '1'
                
                if source_term and target_term:
                    glossary[source_term.lower()] = target_term
                    
                    if is_protected:
                        protected_terms.add(source_term.lower())
                        self.protected_terms.add(source_term.lower())
        
        self.glossaries[lang_pair] = glossary
        logger.info(
            "Loaded glossary terms",
            lang_pair=lang_pair,
            total_terms=len(glossary),
            protected_terms=len(protected_terms)
        )
    
    async def get_translation(self, term: str, target_language: str) -> Optional[str]:
        """
        Get NCERT-compliant translation for a term
        
        Args:
            term: Source term to translate
            target_language: Target language code
            
        Returns:
            NCERT-approved translation or None if not found
        """
        
        # Try different language pairs
        source_languages = ['en']  # Assume English source for now
        
        for source_lang in source_languages:
            lang_pair = f"{source_lang}_{target_language}"
            
            if lang_pair in self.glossaries:
                glossary = self.glossaries[lang_pair]
                translation = glossary.get(term.lower())
                
                if translation:
                    logger.debug(
                        "Found NCERT translation",
                        term=term,
                        translation=translation,
                        lang_pair=lang_pair
                    )
                    return translation
        
        logger.debug("No NCERT translation found", term=term, target_language=target_language)
        return None
    
    async def validate_terminology(
        self, source_text: str, translated_text: str, target_language: str
    ) -> Dict[str, any]:
        """
        Validate that protected terms are correctly translated
        
        Args:
            source_text: Original text
            translated_text: Translated text
            target_language: Target language code
            
        Returns:
            Validation result with compliance score and details
        """
        
        # Extract protected terms from source text
        source_terms = await self._extract_terms_from_text(source_text)
        protected_found = [term for term in source_terms if term.lower() in self.protected_terms]
        
        if not protected_found:
            return {
                'compliance_score': 1.0,
                'protected_terms_count': 0,
                'correct_translations': 0,
                'missing_translations': [],
                'incorrect_translations': [],
                'details': 'No protected terms found in source text'
            }
        
        # Check translations for each protected term
        correct_translations = 0
        missing_translations = []
        incorrect_translations = []
        
        for term in protected_found:
            expected_translation = await self.get_translation(term, target_language)
            
            if expected_translation:
                # Check if expected translation appears in translated text
                if expected_translation.lower() in translated_text.lower():
                    correct_translations += 1
                else:
                    missing_translations.append({
                        'term': term,
                        'expected': expected_translation
                    })
            else:
                # No NCERT translation available - this is a warning, not an error
                logger.warning("No NCERT translation available", term=term, language=target_language)
        
        compliance_score = correct_translations / len(protected_found) if protected_found else 1.0
        
        return {
            'compliance_score': compliance_score,
            'protected_terms_count': len(protected_found),
            'correct_translations': correct_translations,
            'missing_translations': missing_translations,
            'incorrect_translations': incorrect_translations,
            'details': f'Validated {len(protected_found)} protected terms'
        }
    
    async def _extract_terms_from_text(self, text: str) -> List[str]:
        """Extract potential educational terms from text"""
        
        # Simple word extraction - could be enhanced with NLP
        import re
        
        # Extract words (alphanumeric sequences)
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        # Filter out common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of',
            'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had',
            'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
            'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
        }
        
        terms = [word for word in words if word not in stop_words and len(word) > 2]
        return terms
    
    async def get_subject_terms(self, subject: str) -> List[str]:
        """Get terms specific to a subject area"""
        
        # Load subject-specific terms if not already loaded
        if subject not in self.subject_terms:
            await self._load_subject_terms(subject)
        
        return list(self.subject_terms.get(subject, set()))
    
    async def _load_subject_terms(self, subject: str):
        """Load terms for a specific subject"""
        
        # Subject-specific term lists (could be loaded from files)
        subject_term_lists = {
            'math': {
                'algebra', 'geometry', 'calculus', 'equation', 'function', 'variable',
                'polynomial', 'derivative', 'integral', 'matrix', 'vector', 'theorem',
                'proof', 'axiom', 'lemma', 'hypothesis', 'angle', 'triangle', 'circle',
                'radius', 'diameter', 'area', 'perimeter', 'volume', 'surface'
            },
            'physics': {
                'force', 'mass', 'acceleration', 'velocity', 'momentum', 'energy',
                'work', 'power', 'pressure', 'density', 'gravity', 'friction',
                'motion', 'wave', 'frequency', 'amplitude', 'wavelength', 'photon',
                'electron', 'proton', 'neutron', 'atom', 'molecule', 'magnetic',
                'electric', 'current', 'voltage', 'resistance', 'circuit'
            },
            'chemistry': {
                'atom', 'molecule', 'element', 'compound', 'reaction', 'bond',
                'ionic', 'covalent', 'metal', 'nonmetal', 'acid', 'base', 'salt',
                'ph', 'catalyst', 'enzyme', 'oxidation', 'reduction', 'solution',
                'solvent', 'solute', 'concentration', 'molarity', 'electron',
                'proton', 'neutron', 'isotope', 'periodic', 'table'
            },
            'biology': {
                'cell', 'organism', 'species', 'evolution', 'gene', 'chromosome',
                'dna', 'rna', 'protein', 'enzyme', 'membrane', 'nucleus',
                'mitochondria', 'photosynthesis', 'respiration', 'metabolism',
                'hormone', 'neuron', 'tissue', 'organ', 'system', 'ecosystem',
                'biodiversity', 'adaptation', 'natural selection', 'mutation'
            }
        }
        
        self.subject_terms[subject] = subject_term_lists.get(subject, set())
    
    async def get_protected_terms(self) -> List[str]:
        """Get all protected terms across all glossaries"""
        return list(self.protected_terms)
    
    async def get_available_language_pairs(self) -> List[str]:
        """Get list of available language pairs"""
        return list(self.glossaries.keys())
    
    async def add_custom_term(
        self, source_term: str, target_term: str, language_pair: str, is_protected: bool = True
    ):
        """Add a custom term to the glossary"""
        
        if language_pair not in self.glossaries:
            self.glossaries[language_pair] = {}
        
        self.glossaries[language_pair][source_term.lower()] = target_term
        
        if is_protected:
            self.protected_terms.add(source_term.lower())
        
        logger.info(
            "Added custom term",
            source_term=source_term,
            target_term=target_term,
            language_pair=language_pair,
            protected=is_protected
        )
    
    async def export_glossary(self, language_pair: str, output_path: Path):
        """Export glossary to CSV file"""
        
        if language_pair not in self.glossaries:
            raise ValueError(f"Glossary for {language_pair} not found")
        
        glossary = self.glossaries[language_pair]
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['source', 'target', 'protected'])
            
            for source_term, target_term in glossary.items():
                is_protected = 1 if source_term in self.protected_terms else 0
                writer.writerow([source_term, target_term, is_protected])
        
        logger.info("Exported glossary", language_pair=language_pair, path=str(output_path))
    
    def get_stats(self) -> Dict[str, any]:
        """Get statistics about loaded glossaries"""
        
        stats = {
            'total_language_pairs': len(self.glossaries),
            'total_protected_terms': len(self.protected_terms),
            'language_pairs': {},
            'subject_terms_loaded': list(self.subject_terms.keys())
        }
        
        for lang_pair, glossary in self.glossaries.items():
            protected_count = sum(
                1 for term in glossary.keys() if term in self.protected_terms
            )
            stats['language_pairs'][lang_pair] = {
                'total_terms': len(glossary),
                'protected_terms': protected_count
            }
        
        return stats
