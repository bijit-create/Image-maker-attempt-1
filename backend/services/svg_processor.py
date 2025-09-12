"""
SVG Processing Service with Geometry Preservation
Handles SVG parsing, text extraction, and geometry-preserving translation
"""

import asyncio
import re
import json
import time
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass
from lxml import etree
import structlog

from backend.config import settings
from backend.models.quality import QualityGate, PerformanceMetric
from backend.services.ocr_service import TextRegion

logger = structlog.get_logger()

@dataclass
class SVGTextElement:
    """SVG text element with positioning and styling"""
    id: str
    text: str
    translated_text: Optional[str]
    x: float
    y: float
    font_family: Optional[str]
    font_size: float
    font_weight: Optional[str]
    fill: Optional[str]
    transform: Optional[str]
    element_type: str  # 'text' or 'tspan'
    parent_id: Optional[str]
    quality_score: float = 0.0

@dataclass
class SVGGeometry:
    """SVG geometric properties"""
    viewbox: Optional[Tuple[float, float, float, float]]
    width: Optional[str]
    height: Optional[str]
    elements: List[Dict[str, Any]]
    transforms: Dict[str, str]

@dataclass
class SVGProcessingResult:
    """Result of SVG processing operation"""
    success: bool
    processed_svg: Optional[str]
    text_elements: List[SVGTextElement]
    geometry: SVGGeometry
    quality_gates: List[QualityGate]
    performance_metrics: List[PerformanceMetric]
    processing_time: float
    warnings: List[str]

class SVGProcessor:
    """Enhanced SVG processor for educational content"""
    
    def __init__(self):
        self.namespace_map = {
            'svg': 'http://www.w3.org/2000/svg',
            'xlink': 'http://www.w3.org/1999/xlink'
        }
        self.geometry_tolerance = settings.GEOMETRY_TOLERANCE
    
    async def parse_svg(self, svg_content: str) -> SVGGeometry:
        """
        Parse SVG content and extract geometric properties
        
        Args:
            svg_content: SVG content as string
            
        Returns:
            SVGGeometry with structural information
        """
        try:
            # Parse SVG with lxml
            parser = etree.XMLParser(strip_cdata=False, recover=True)
            root = etree.fromstring(svg_content.encode('utf-8'), parser)
            
            # Extract viewBox
            viewbox = None
            viewbox_attr = root.get('viewBox')
            if viewbox_attr:
                try:
                    values = [float(x) for x in viewbox_attr.split()]
                    if len(values) == 4:
                        viewbox = tuple(values)
                except ValueError:
                    logger.warning("Invalid viewBox format", viewbox=viewbox_attr)
            
            # Extract dimensions
            width = root.get('width')
            height = root.get('height')
            
            # Extract geometric elements
            elements = []
            geometric_tags = ['rect', 'circle', 'ellipse', 'line', 'polyline', 'polygon', 'path']
            
            for tag in geometric_tags:
                for elem in root.xpath(f'.//{tag}', namespaces=self.namespace_map):
                    element_data = {
                        'tag': tag,
                        'id': elem.get('id'),
                        'attributes': dict(elem.attrib)
                    }
                    elements.append(element_data)
            
            # Extract transforms
            transforms = {}
            for elem in root.xpath('.//*[@transform]', namespaces=self.namespace_map):
                elem_id = elem.get('id', f'elem_{id(elem)}')
                transforms[elem_id] = elem.get('transform')
            
            return SVGGeometry(
                viewbox=viewbox,
                width=width,
                height=height,
                elements=elements,
                transforms=transforms
            )
            
        except Exception as e:
            logger.error("SVG parsing failed", error=str(e))
            raise
    
    async def extract_text_elements(self, svg_geometry: SVGGeometry, svg_content: str) -> List[SVGTextElement]:
        """
        Extract text elements from SVG while preserving positioning
        
        Args:
            svg_geometry: Parsed SVG geometry
            svg_content: Original SVG content
            
        Returns:
            List of SVGTextElement objects
        """
        try:
            parser = etree.XMLParser(strip_cdata=False, recover=True)
            root = etree.fromstring(svg_content.encode('utf-8'), parser)
            
            text_elements = []
            
            # Find all text-containing elements including textPath, title, desc
            text_selectors = [
                './/svg:text',          # Standard text elements
                './/svg:tspan',         # Text spans within text elements  
                './/svg:textPath',      # Text along paths
                './/svg:title',         # Title elements (accessibility)
                './/svg:desc'           # Description elements (accessibility)
            ]
            
            for selector in text_selectors:
                for text_elem in root.xpath(selector, namespaces=self.namespace_map):
                    element = await self._parse_text_element(text_elem)
                    if element and element.text.strip():  # Only add if has meaningful text
                        text_elements.append(element)
            
            logger.info(f"Extracted {len(text_elements)} text elements from SVG")
            return text_elements
            
        except Exception as e:
            logger.error("Text extraction failed", error=str(e))
            raise
    
    async def _parse_text_element(self, elem) -> Optional[SVGTextElement]:
        """Parse individual text element"""
        
        # Get text content
        text_content = ''.join(elem.itertext()).strip()
        if not text_content:
            return None
        
        # Get positioning
        x = float(elem.get('x', '0'))
        y = float(elem.get('y', '0'))
        
        # Get styling
        font_family = elem.get('font-family')
        font_size = self._parse_font_size(elem)
        font_weight = elem.get('font-weight')
        fill = elem.get('fill')
        transform = elem.get('transform')
        
        # Check style attribute for additional properties
        style = elem.get('style', '')
        if style:
            style_props = self._parse_style_attribute(style)
            font_family = style_props.get('font-family', font_family)
            if 'font-size' in style_props:
                font_size = self._parse_font_size_value(style_props['font-size'])
            font_weight = style_props.get('font-weight', font_weight)
            fill = style_props.get('fill', fill)
        
        # Generate ID if not present
        element_id = elem.get('id', f'text_{id(elem)}')
        
        # Determine element type and parent
        element_type = elem.tag.split('}')[-1]  # Remove namespace
        parent_id = None
        if element_type == 'tspan' and elem.getparent() is not None:
            parent_id = elem.getparent().get('id')
        
        return SVGTextElement(
            id=element_id,
            text=text_content,
            translated_text=None,
            x=x,
            y=y,
            font_family=font_family,
            font_size=font_size,
            font_weight=font_weight,
            fill=fill,
            transform=transform,
            element_type=element_type,
            parent_id=parent_id
        )
    
    def _parse_font_size(self, elem) -> float:
        """Parse font size from element attributes"""
        font_size = elem.get('font-size')
        if font_size:
            return self._parse_font_size_value(font_size)
        return 12.0  # Default
    
    def _parse_font_size_value(self, value: str) -> float:
        """Parse font size value from string"""
        try:
            # Remove units (px, pt, em, etc.)
            numeric_value = re.sub(r'[^0-9.]', '', value)
            return float(numeric_value) if numeric_value else 12.0
        except ValueError:
            return 12.0
    
    def _parse_style_attribute(self, style: str) -> Dict[str, str]:
        """Parse CSS style attribute"""
        style_props = {}
        for prop in style.split(';'):
            if ':' in prop:
                key, value = prop.split(':', 1)
                style_props[key.strip()] = value.strip()
        return style_props
    
    async def reconstruct_svg(
        self, 
        original_geometry: SVGGeometry, 
        translated_elements: List[SVGTextElement],
        original_svg: str
    ) -> str:
        """
        Reconstruct SVG with translated text while preserving geometry
        
        Args:
            original_geometry: Original SVG geometry
            translated_elements: Text elements with translations
            original_svg: Original SVG content
            
        Returns:
            Translated SVG content with preserved geometry
        """
        try:
            parser = etree.XMLParser(strip_cdata=False, recover=True)
            root = etree.fromstring(original_svg.encode('utf-8'), parser)
            
            # Create mapping of element IDs to translated text
            translation_map = {elem.id: elem.translated_text for elem in translated_elements if elem.translated_text}
            
            # Update text elements
            for text_elem in root.xpath('.//svg:text | .//svg:tspan', namespaces=self.namespace_map):
                elem_id = text_elem.get('id')
                if not elem_id:
                    # Generate consistent ID for elements without IDs
                    elem_id = f'text_{id(text_elem)}'
                
                if elem_id in translation_map and translation_map[elem_id]:
                    translated_text = translation_map[elem_id].strip()
                    if translated_text:  # Only update if translation exists and is not empty
                        text_elem.text = translated_text
                        
                        # Update font family for Indic scripts if needed
                        await self._update_font_for_script(text_elem, translated_text)
                        
                        logger.debug(f"Updated element {elem_id} with translation: {translated_text}")
                    else:
                        logger.warning(f"Empty translation for element {elem_id}")
                else:
                    logger.debug(f"No translation found for element {elem_id}")
            
            # Convert back to string
            translated_svg = etree.tostring(root, encoding='unicode', method='xml')
            
            # Validate that geometry is preserved
            geometry_preserved = await self.validate_geometry_preservation(original_svg, translated_svg)
            if not geometry_preserved:
                logger.warning("Geometry preservation validation failed")
            
            return translated_svg
            
        except Exception as e:
            logger.error("SVG reconstruction failed", error=str(e))
            raise
    
    async def _update_font_for_script(self, elem, translated_text: str):
        """Update font family for proper Indic script rendering"""
        
        # Detect script and set appropriate font
        if any('\u0900' <= char <= '\u097F' for char in translated_text):
            # Devanagari (Hindi, Marathi, Sanskrit)
            self._set_font_family(elem, 'Noto Sans Devanagari, sans-serif')
        elif any('\u0B80' <= char <= '\u0BFF' for char in translated_text):
            # Tamil
            self._set_font_family(elem, 'Noto Sans Tamil, sans-serif')
        elif any('\u0C00' <= char <= '\u0C7F' for char in translated_text):
            # Telugu
            self._set_font_family(elem, 'Noto Sans Telugu, sans-serif')
        elif any('\u0C80' <= char <= '\u0CFF' for char in translated_text):
            # Kannada
            self._set_font_family(elem, 'Noto Sans Kannada, sans-serif')
        elif any('\u0D00' <= char <= '\u0D7F' for char in translated_text):
            # Malayalam
            self._set_font_family(elem, 'Noto Sans Malayalam, sans-serif')
        elif any('\u0980' <= char <= '\u09FF' for char in translated_text):
            # Bengali
            self._set_font_family(elem, 'Noto Sans Bengali, sans-serif')
        elif any('\u0A80' <= char <= '\u0AFF' for char in translated_text):
            # Gujarati
            self._set_font_family(elem, 'Noto Sans Gujarati, sans-serif')
        elif any('\u0A00' <= char <= '\u0A7F' for char in translated_text):
            # Gurmukhi (Punjabi)
            self._set_font_family(elem, 'Noto Sans Gurmukhi, sans-serif')
    
    def _set_font_family(self, elem, font_family: str):
        """Set font family on SVG element"""
        
        # Check if element has style attribute
        style = elem.get('style', '')
        if style:
            # Update style attribute
            style_props = self._parse_style_attribute(style)
            style_props['font-family'] = font_family
            new_style = '; '.join(f'{k}: {v}' for k, v in style_props.items())
            elem.set('style', new_style)
        else:
            # Set font-family attribute directly
            elem.set('font-family', font_family)
    
    async def validate_geometry_preservation(self, original_svg: str, translated_svg: str) -> bool:
        """
        Validate that geometric elements are preserved after translation
        
        Args:
            original_svg: Original SVG content
            translated_svg: Translated SVG content
            
        Returns:
            True if geometry is preserved within tolerance
        """
        try:
            orig_geometry = await self.parse_svg(original_svg)
            trans_geometry = await self.parse_svg(translated_svg)
            
            # Check viewBox preservation
            if orig_geometry.viewbox != trans_geometry.viewbox:
                logger.warning("ViewBox changed during translation")
                return False
            
            # Check dimensions preservation
            if orig_geometry.width != trans_geometry.width or orig_geometry.height != trans_geometry.height:
                logger.warning("Dimensions changed during translation")
                return False
            
            # Check geometric elements count
            if len(orig_geometry.elements) != len(trans_geometry.elements):
                logger.warning("Number of geometric elements changed")
                return False
            
            # Check individual elements
            for orig_elem, trans_elem in zip(orig_geometry.elements, trans_geometry.elements):
                if not await self._elements_geometrically_equal(orig_elem, trans_elem):
                    logger.warning(f"Geometric element {orig_elem.get('id')} changed")
                    return False
            
            # Check transforms preservation
            if orig_geometry.transforms != trans_geometry.transforms:
                logger.warning("Transforms changed during translation")
                return False
            
            return True
            
        except Exception as e:
            logger.error("Geometry validation failed", error=str(e))
            return False
    
    async def _elements_geometrically_equal(self, elem1: Dict, elem2: Dict) -> bool:
        """Check if two geometric elements are equal within tolerance"""
        
        if elem1['tag'] != elem2['tag']:
            return False
        
        # Compare geometric attributes
        geometric_attrs = {
            'rect': ['x', 'y', 'width', 'height', 'rx', 'ry'],
            'circle': ['cx', 'cy', 'r'],
            'ellipse': ['cx', 'cy', 'rx', 'ry'],
            'line': ['x1', 'y1', 'x2', 'y2'],
            'path': ['d'],
            'polygon': ['points'],
            'polyline': ['points']
        }
        
        tag = elem1['tag']
        attrs_to_check = geometric_attrs.get(tag, [])
        
        for attr in attrs_to_check:
            val1 = elem1['attributes'].get(attr)
            val2 = elem2['attributes'].get(attr)
            
            if val1 != val2:
                # For numeric attributes, check within tolerance
                if attr in ['x', 'y', 'width', 'height', 'cx', 'cy', 'r', 'rx', 'ry', 'x1', 'y1', 'x2', 'y2']:
                    try:
                        num1 = float(val1) if val1 else 0
                        num2 = float(val2) if val2 else 0
                        if abs(num1 - num2) > self.geometry_tolerance:
                            return False
                    except (ValueError, TypeError):
                        return False
                else:
                    # For non-numeric attributes (like path data), require exact match
                    return False
        
        return True
    
    async def process_svg_translation(
        self,
        svg_content: str,
        source_language: str,
        target_language: str,
        translated_texts: Dict[str, str]
    ) -> SVGProcessingResult:
        """
        Complete SVG translation processing pipeline
        
        Args:
            svg_content: Original SVG content
            source_language: Source language code
            target_language: Target language code
            translated_texts: Mapping of element IDs to translated text
            
        Returns:
            Complete processing result with quality metrics
        """
        start_time = time.time()
        
        try:
            # Parse original SVG
            original_geometry = await self.parse_svg(svg_content)
            
            # Extract text elements
            text_elements = await self.extract_text_elements(original_geometry, svg_content)
            
            # Apply translations
            for element in text_elements:
                if element.id in translated_texts:
                    element.translated_text = translated_texts[element.id]
                    element.quality_score = 1.0  # Assume good quality for now
            
            # Reconstruct SVG
            translated_svg = await self.reconstruct_svg(
                original_geometry, text_elements, svg_content
            )
            
            # Validate geometry preservation
            geometry_preserved = await self.validate_geometry_preservation(
                svg_content, translated_svg
            )
            
            # Calculate quality gates
            quality_gates = await self._calculate_svg_quality_gates(
                text_elements, geometry_preserved, original_geometry
            )
            
            # Calculate performance metrics
            processing_time = time.time() - start_time
            performance_metrics = await self._calculate_svg_performance_metrics(
                processing_time, len(text_elements), len(original_geometry.elements)
            )
            
            # Generate warnings
            warnings = []
            if not geometry_preserved:
                warnings.append("Geometry preservation validation failed")
            
            translated_count = sum(1 for elem in text_elements if elem.translated_text)
            if translated_count < len(text_elements):
                warnings.append(f"Only {translated_count}/{len(text_elements)} text elements translated")
            
            return SVGProcessingResult(
                success=True,
                processed_svg=translated_svg,
                text_elements=text_elements,
                geometry=original_geometry,
                quality_gates=quality_gates,
                performance_metrics=performance_metrics,
                processing_time=processing_time,
                warnings=warnings
            )
            
        except Exception as e:
            logger.error("SVG processing failed", error=str(e))
            return SVGProcessingResult(
                success=False,
                processed_svg=None,
                text_elements=[],
                geometry=SVGGeometry(None, None, None, [], {}),
                quality_gates=[],
                performance_metrics=[],
                processing_time=time.time() - start_time,
                warnings=[f"Processing failed: {str(e)}"]
            )
    
    async def _calculate_svg_quality_gates(
        self, text_elements: List[SVGTextElement], geometry_preserved: bool, geometry: SVGGeometry
    ) -> List[QualityGate]:
        """Calculate quality gates for SVG processing"""
        
        gates = []
        
        # Geometry Preservation Gate
        gates.append(QualityGate(
            id="geometry_preservation",
            description="SVG geometry preservation",
            required=True,
            passed=geometry_preserved,
            score=1.0 if geometry_preserved else 0.0,
            notes="Validates viewBox, dimensions, and geometric elements"
        ))
        
        # Text Extraction Gate
        text_extracted = len(text_elements) > 0
        gates.append(QualityGate(
            id="text_extraction",
            description="Text element extraction",
            required=True,
            passed=text_extracted,
            score=1.0 if text_extracted else 0.0,
            notes=f"Extracted {len(text_elements)} text elements"
        ))
        
        # Translation Coverage Gate
        translated_count = sum(1 for elem in text_elements if elem.translated_text)
        coverage_score = translated_count / len(text_elements) if text_elements else 0.0
        coverage_passed = coverage_score >= 0.9  # 90% coverage required
        
        gates.append(QualityGate(
            id="translation_coverage",
            description="Translation coverage",
            required=True,
            passed=coverage_passed,
            score=coverage_score,
            notes=f"Translated {translated_count}/{len(text_elements)} elements"
        ))
        
        return gates
    
    async def _calculate_svg_performance_metrics(
        self, processing_time: float, text_element_count: int, geometric_element_count: int
    ) -> List[PerformanceMetric]:
        """Calculate performance metrics for SVG processing"""
        
        metrics = []
        
        # Processing time metric
        metrics.append(PerformanceMetric(
            name="SVG Processing Time",
            target="< 10s",
            observed=f"{processing_time:.2f}s",
            status="achieved" if processing_time < 10 else "above_target"
        ))
        
        # Elements per second
        total_elements = text_element_count + geometric_element_count
        if processing_time > 0:
            elements_per_sec = total_elements / processing_time
            metrics.append(PerformanceMetric(
                name="Element Processing Rate",
                target="> 10 elements/s",
                observed=f"{elements_per_sec:.1f} elements/s",
                status="achieved" if elements_per_sec > 10 else "below_target"
            ))
        
        # Complexity metric
        complexity_score = (text_element_count + geometric_element_count) / 100
        metrics.append(PerformanceMetric(
            name="SVG Complexity",
            target="< 1.0 (100 elements)",
            observed=f"{complexity_score:.2f}",
            status="achieved" if complexity_score < 1.0 else "above_target"
        ))
        
        return metrics
