"""
OCR Service for Educational Image Translation
Extracts text from images with educational content awareness
"""

import asyncio
import io
import re
import time
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path
from dataclasses import dataclass
import structlog
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import pytesseract
import easyocr
from lxml import etree

from backend.config import settings
from backend.models.quality import QualityGate, PerformanceMetric
# from backend.utils.image_preprocessing import ImagePreprocessor  # Will be implemented later

logger = structlog.get_logger()

@dataclass
class TextRegion:
    """Detected text region with metadata"""
    text: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # (x, y, width, height)
    language: str
    font_size: Optional[float] = None
    is_mathematical: bool = False
    educational_context: Optional[str] = None

@dataclass
class OCRResult:
    """Complete OCR processing result"""
    text_regions: List[TextRegion]
    overall_confidence: float
    processing_time: float
    quality_gates: List[QualityGate]
    performance_metrics: List[PerformanceMetric]
    metadata: Dict[str, Any]

class OCRService:
    """Enhanced OCR service for educational content"""
    
    def __init__(self):
        # self.preprocessor = ImagePreprocessor()  # Will be implemented later
        self.tesseract_reader = self._configure_tesseract()
        self.easyocr_reader = self._configure_easyocr()
        self.math_patterns = self._load_math_patterns()
    
    def _configure_tesseract(self):
        """Configure Tesseract OCR for educational content"""
        # TODO: Set Tesseract path if needed
        # pytesseract.pytesseract.tesseract_cmd = r'path/to/tesseract'
        return pytesseract
    
    def _configure_easyocr(self):
        """Configure EasyOCR for multi-script support"""
        # Support for major Indic scripts
        languages = ['en', 'hi', 'ta', 'te', 'kn', 'ml', 'bn', 'gu', 'mr', 'pa']
        try:
            reader = easyocr.Reader(languages, gpu=False)  # Set gpu=True if CUDA available
            return reader
        except Exception as e:
            logger.warning("EasyOCR initialization failed", error=str(e))
            return None
    
    def _load_math_patterns(self) -> List[str]:
        """Load mathematical notation patterns"""
        return [
            r'[+\-×÷=≠≈<>≤≥∞∑∏∫∂√∛∜]',  # Math operators
            r'[α-ωΑ-Ω]',  # Greek letters
            r'\b\d+\s*[+\-×÷]\s*\d+',  # Simple equations
            r'\b[xyz]\s*[=]\s*\d+',  # Variable equations
            r'\b\d+\s*[°]\s*',  # Degree symbol
            r'[₀₁₂₃₄₅₆₇₈₉]',  # Subscripts
            r'[⁰¹²³⁴⁵⁶⁷⁸⁹]',  # Superscripts
        ]
    
    async def extract_text_from_image(
        self,
        image_data: bytes,
        source_language: str = "en",
        educational_context: Optional[Dict[str, Any]] = None
    ) -> OCRResult:
        """
        Extract text from image with educational content awareness
        
        Args:
            image_data: Raw image bytes
            source_language: Expected source language
            educational_context: Subject, grade level, etc.
            
        Returns:
            OCRResult with extracted text regions and quality metrics
        """
        start_time = time.time()
        
        logger.info(
            "Starting OCR extraction",
            source_language=source_language,
            image_size=len(image_data),
            context=educational_context
        )
        
        try:
            # Step 1: Load and preprocess image
            image = await self._load_image(image_data)
            preprocessed_images = await self._preprocess_image(image, educational_context)
            
            # Step 2: Extract text using multiple OCR engines
            text_regions = []
            
            # Tesseract extraction
            tesseract_regions = await self._extract_with_tesseract(
                preprocessed_images, source_language
            )
            text_regions.extend(tesseract_regions)
            
            # EasyOCR extraction (for Indic scripts)
            if self.easyocr_reader and source_language in ['hi', 'ta', 'te', 'kn', 'ml', 'bn', 'gu', 'mr', 'pa']:
                easyocr_regions = await self._extract_with_easyocr(
                    preprocessed_images, source_language
                )
                text_regions.extend(easyocr_regions)
            
            # Step 3: Post-process and merge regions
            merged_regions = await self._merge_text_regions(text_regions)
            
            # Step 4: Classify mathematical content
            classified_regions = await self._classify_mathematical_content(
                merged_regions, educational_context
            )
            
            # Step 5: Validate quality gates
            quality_gates = await self._validate_ocr_quality(
                classified_regions, image, educational_context
            )
            
            # Step 6: Calculate performance metrics
            processing_time = time.time() - start_time
            performance_metrics = await self._calculate_ocr_metrics(
                processing_time, len(classified_regions), image
            )
            
            # Calculate overall confidence
            overall_confidence = sum(
                region.confidence for region in classified_regions
            ) / len(classified_regions) if classified_regions else 0.0
            
            logger.info(
                "OCR extraction completed",
                regions_found=len(classified_regions),
                overall_confidence=overall_confidence,
                processing_time=processing_time
            )
            
            return OCRResult(
                text_regions=classified_regions,
                overall_confidence=overall_confidence,
                processing_time=processing_time,
                quality_gates=quality_gates,
                performance_metrics=performance_metrics,
                metadata={
                    "source_language": source_language,
                    "educational_context": educational_context,
                    "engines_used": ["tesseract"] + (["easyocr"] if self.easyocr_reader else []),
                    "image_dimensions": image.size
                }
            )
            
        except Exception as e:
            logger.error("OCR extraction failed", error=str(e))
            raise
    
    async def extract_text_from_svg(
        self,
        svg_content: str,
        source_language: str = "en"
    ) -> OCRResult:
        """
        Extract text elements from SVG content
        
        Args:
            svg_content: SVG content as string
            source_language: Expected source language
            
        Returns:
            OCRResult with extracted text elements
        """
        start_time = time.time()
        
        logger.info("Extracting text from SVG", source_language=source_language)
        
        try:
            # Parse SVG
            root = etree.fromstring(svg_content.encode('utf-8'))
            
            # Extract text elements
            text_regions = []
            text_elements = root.xpath('.//text | .//tspan')
            
            for i, element in enumerate(text_elements):
                text_content = ''.join(element.itertext()).strip()
                if not text_content:
                    continue
                
                # Get bounding box from attributes
                x = float(element.get('x', '0'))
                y = float(element.get('y', '0'))
                
                # Estimate dimensions (SVG doesn't provide width/height directly)
                font_size = self._parse_font_size(element)
                estimated_width = len(text_content) * font_size * 0.6
                estimated_height = font_size
                
                # Check if content is mathematical
                is_mathematical = await self._is_mathematical_content(text_content)
                
                text_region = TextRegion(
                    text=text_content,
                    confidence=1.0,  # SVG text is exact
                    bbox=(int(x), int(y), int(estimated_width), int(estimated_height)),
                    language=source_language,
                    font_size=font_size,
                    is_mathematical=is_mathematical,
                    educational_context=None
                )
                
                text_regions.append(text_region)
            
            # Calculate metrics
            processing_time = time.time() - start_time
            
            # Quality gates for SVG (always pass since text is exact)
            quality_gates = [
                QualityGate(
                    id="text_extraction",
                    description="SVG text extraction",
                    required=True,
                    passed=True,
                    score=1.0,
                    notes=f"Extracted {len(text_regions)} text elements"
                )
            ]
            
            performance_metrics = [
                PerformanceMetric(
                    name="Processing Time",
                    target="< 5s",
                    observed=f"{processing_time:.2f}s",
                    status="achieved" if processing_time < 5 else "above_target"
                )
            ]
            
            logger.info(
                "SVG text extraction completed",
                regions_found=len(text_regions),
                processing_time=processing_time
            )
            
            return OCRResult(
                text_regions=text_regions,
                overall_confidence=1.0,
                processing_time=processing_time,
                quality_gates=quality_gates,
                performance_metrics=performance_metrics,
                metadata={
                    "source_language": source_language,
                    "svg_elements": len(text_elements),
                    "extraction_method": "svg_parsing"
                }
            )
            
        except Exception as e:
            logger.error("SVG text extraction failed", error=str(e))
            raise
    
    async def _load_image(self, image_data: bytes) -> Image.Image:
        """Load image from bytes"""
        return Image.open(io.BytesIO(image_data))
    
    async def _preprocess_image(
        self, image: Image.Image, context: Optional[Dict[str, Any]]
    ) -> Dict[str, np.ndarray]:
        """Preprocess image for better OCR results"""
        
        # Convert to numpy array
        img_array = np.array(image)
        
        processed_images = {}
        
        # Original image
        processed_images['original'] = img_array
        
        # Grayscale conversion
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
        processed_images['grayscale'] = gray
        
        # Enhance contrast
        enhanced = cv2.equalizeHist(gray)
        processed_images['enhanced'] = enhanced
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(enhanced)
        processed_images['denoised'] = denoised
        
        # Threshold for better text recognition
        _, threshold = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        processed_images['threshold'] = threshold
        
        # Educational content specific preprocessing
        if context and context.get('subject') == 'math':
            # Special processing for mathematical content
            # Enhance fine details for mathematical symbols
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            sharpened = cv2.filter2D(threshold, -1, kernel)
            processed_images['math_enhanced'] = sharpened
        
        return processed_images
    
    async def _extract_with_tesseract(
        self, images: Dict[str, np.ndarray], language: str
    ) -> List[TextRegion]:
        """Extract text using Tesseract OCR"""
        
        regions = []
        
        # Map language codes to Tesseract language codes
        lang_map = {
            'en': 'eng',
            'hi': 'hin',
            'ta': 'tam',
            'te': 'tel',
            'kn': 'kan',
            'ml': 'mal',
            'bn': 'ben',
            'gu': 'guj',
            'mr': 'mar',
            'pa': 'pan'
        }
        
        tesseract_lang = lang_map.get(language, 'eng')
        
        # Try different preprocessed versions
        for img_type, img_array in images.items():
            try:
                # Get detailed OCR data
                data = pytesseract.image_to_data(
                    img_array,
                    lang=tesseract_lang,
                    config='--psm 6 --oem 3',  # PSM 6: uniform block of text
                    output_type=pytesseract.Output.DICT
                )
                
                # Extract text regions
                for i in range(len(data['text'])):
                    text = data['text'][i].strip()
                    confidence = float(data['conf'][i])
                    
                    if text and confidence > settings.OCR_CONFIDENCE_THRESHOLD:
                        region = TextRegion(
                            text=text,
                            confidence=confidence / 100.0,  # Convert to 0-1 scale
                            bbox=(
                                data['left'][i],
                                data['top'][i],
                                data['width'][i],
                                data['height'][i]
                            ),
                            language=language
                        )
                        regions.append(region)
                        
            except Exception as e:
                logger.warning(f"Tesseract failed on {img_type}", error=str(e))
        
        return regions
    
    async def _extract_with_easyocr(
        self, images: Dict[str, np.ndarray], language: str
    ) -> List[TextRegion]:
        """Extract text using EasyOCR for Indic scripts"""
        
        if not self.easyocr_reader:
            return []
        
        regions = []
        
        # Use the best preprocessed image
        img_array = images.get('denoised', images['original'])
        
        try:
            # Extract text with EasyOCR
            results = self.easyocr_reader.readtext(img_array)
            
            for bbox, text, confidence in results:
                if confidence > settings.OCR_CONFIDENCE_THRESHOLD:
                    # Convert bbox format
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    
                    x, y = min(x_coords), min(y_coords)
                    width = max(x_coords) - x
                    height = max(y_coords) - y
                    
                    region = TextRegion(
                        text=text.strip(),
                        confidence=confidence,
                        bbox=(int(x), int(y), int(width), int(height)),
                        language=language
                    )
                    regions.append(region)
                    
        except Exception as e:
            logger.warning("EasyOCR extraction failed", error=str(e))
        
        return regions
    
    async def _merge_text_regions(self, regions: List[TextRegion]) -> List[TextRegion]:
        """Merge overlapping or duplicate text regions"""
        
        if not regions:
            return []
        
        # Sort by position (top to bottom, left to right)
        regions.sort(key=lambda r: (r.bbox[1], r.bbox[0]))
        
        merged = []
        current_region = regions[0]
        
        for region in regions[1:]:
            # Check if regions overlap or are very close
            if self._regions_should_merge(current_region, region):
                # Merge regions
                current_region = self._merge_two_regions(current_region, region)
            else:
                merged.append(current_region)
                current_region = region
        
        merged.append(current_region)
        return merged
    
    def _regions_should_merge(self, r1: TextRegion, r2: TextRegion) -> bool:
        """Check if two regions should be merged"""
        
        # Check text similarity
        if r1.text == r2.text:
            return True
        
        # Check spatial proximity
        x1, y1, w1, h1 = r1.bbox
        x2, y2, w2, h2 = r2.bbox
        
        # Calculate overlap
        overlap_x = max(0, min(x1 + w1, x2 + w2) - max(x1, x2))
        overlap_y = max(0, min(y1 + h1, y2 + h2) - max(y1, y2))
        
        if overlap_x > 0 and overlap_y > 0:
            overlap_area = overlap_x * overlap_y
            area1 = w1 * h1
            area2 = w2 * h2
            
            # Merge if significant overlap
            if overlap_area > 0.5 * min(area1, area2):
                return True
        
        return False
    
    def _merge_two_regions(self, r1: TextRegion, r2: TextRegion) -> TextRegion:
        """Merge two text regions"""
        
        # Use the region with higher confidence as base
        if r1.confidence >= r2.confidence:
            base, other = r1, r2
        else:
            base, other = r2, r1
        
        # Calculate merged bounding box
        x1, y1, w1, h1 = base.bbox
        x2, y2, w2, h2 = other.bbox
        
        new_x = min(x1, x2)
        new_y = min(y1, y2)
        new_w = max(x1 + w1, x2 + w2) - new_x
        new_h = max(y1 + h1, y2 + h2) - new_y
        
        return TextRegion(
            text=base.text,  # Keep text from higher confidence region
            confidence=max(base.confidence, other.confidence),
            bbox=(new_x, new_y, new_w, new_h),
            language=base.language,
            font_size=base.font_size,
            is_mathematical=base.is_mathematical or other.is_mathematical
        )
    
    async def _classify_mathematical_content(
        self, regions: List[TextRegion], context: Optional[Dict[str, Any]]
    ) -> List[TextRegion]:
        """Classify regions as mathematical content"""
        
        for region in regions:
            is_math = await self._is_mathematical_content(region.text)
            region.is_mathematical = is_math
            
            # Set educational context if provided
            if context:
                region.educational_context = context.get('subject')
        
        return regions
    
    async def _is_mathematical_content(self, text: str) -> bool:
        """Check if text contains mathematical content"""
        
        for pattern in self.math_patterns:
            if re.search(pattern, text):
                return True
        
        # Check for equation-like patterns
        if any(op in text for op in ['=', '+', '-', '×', '÷', '∑', '∫', '∂']):
            return True
        
        # Check for variable patterns
        if re.search(r'\b[a-z]\s*[=]\s*', text):
            return True
        
        return False
    
    def _parse_font_size(self, element) -> float:
        """Parse font size from SVG element"""
        
        font_size = element.get('font-size')
        if font_size:
            try:
                # Remove units (px, pt, etc.)
                size_value = re.sub(r'[^0-9.]', '', font_size)
                return float(size_value) if size_value else 12.0
            except:
                pass
        
        # Check style attribute
        style = element.get('style', '')
        font_size_match = re.search(r'font-size:\s*([0-9.]+)', style)
        if font_size_match:
            try:
                return float(font_size_match.group(1))
            except:
                pass
        
        return 12.0  # Default font size
    
    async def _validate_ocr_quality(
        self, regions: List[TextRegion], image: Image.Image, context: Optional[Dict[str, Any]]
    ) -> List[QualityGate]:
        """Validate OCR quality gates"""
        
        gates = []
        
        # Text Detection Gate
        detection_passed = len(regions) > 0
        gates.append(QualityGate(
            id="text_detection",
            description="Text regions detected",
            required=True,
            passed=detection_passed,
            score=1.0 if detection_passed else 0.0,
            notes=f"Found {len(regions)} text regions"
        ))
        
        # Confidence Gate
        if regions:
            avg_confidence = sum(r.confidence for r in regions) / len(regions)
            confidence_passed = avg_confidence >= settings.OCR_CONFIDENCE_THRESHOLD
            gates.append(QualityGate(
                id="ocr_confidence",
                description="OCR confidence threshold",
                required=True,
                passed=confidence_passed,
                score=avg_confidence,
                notes=f"Average confidence: {avg_confidence:.2f}"
            ))
        
        # Mathematical Content Gate (if context suggests math)
        if context and context.get('subject') == 'math':
            math_regions = [r for r in regions if r.is_mathematical]
            math_detected = len(math_regions) > 0
            gates.append(QualityGate(
                id="math_detection",
                description="Mathematical content detection",
                required=False,
                passed=math_detected,
                score=1.0 if math_detected else 0.5,
                notes=f"Found {len(math_regions)} mathematical regions"
            ))
        
        return gates
    
    async def _calculate_ocr_metrics(
        self, processing_time: float, region_count: int, image: Image.Image
    ) -> List[PerformanceMetric]:
        """Calculate OCR performance metrics"""
        
        metrics = []
        
        # Processing time metric
        metrics.append(PerformanceMetric(
            name="OCR Processing Time",
            target="< 15s",
            observed=f"{processing_time:.2f}s",
            status="achieved" if processing_time < 15 else "above_target"
        ))
        
        # Regions per second
        if processing_time > 0:
            regions_per_sec = region_count / processing_time
            metrics.append(PerformanceMetric(
                name="Detection Rate",
                target="> 1 region/s",
                observed=f"{regions_per_sec:.1f} regions/s",
                status="achieved" if regions_per_sec > 1 else "below_target"
            ))
        
        # Image resolution handling
        width, height = image.size
        total_pixels = width * height
        megapixels = total_pixels / 1_000_000
        
        metrics.append(PerformanceMetric(
            name="Image Resolution",
            target="< 10MP",
            observed=f"{megapixels:.1f}MP",
            status="achieved" if megapixels < 10 else "above_target"
        ))
        
        return metrics
