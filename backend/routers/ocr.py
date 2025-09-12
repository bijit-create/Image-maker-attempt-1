"""
OCR API router for text extraction from images
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from typing import Optional
import structlog

from backend.models.translation import EducationalContext
from backend.services.ocr_service import OCRService, OCRResult
from backend.database import get_db
from backend.config import settings

logger = structlog.get_logger()
router = APIRouter()

def get_ocr_service() -> OCRService:
    """Dependency to get OCR service"""
    return OCRService()

@router.post("/extract-text", response_model=dict)
async def extract_text_from_image(
    file: UploadFile = File(...),
    source_language: str = Form("en"),
    subject: Optional[str] = Form(None),
    grade_level: Optional[int] = Form(None),
    ocr_service: OCRService = Depends(get_ocr_service)
):
    """
    Extract text from uploaded image using OCR
    
    - **file**: Image file (PNG, JPG, JPEG)
    - **source_language**: Expected source language in the image
    - **subject**: Educational subject for context-aware processing
    - **grade_level**: Grade level for educational context
    """
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="Only image files are supported")
        
        # Validate file size
        file_content = await file.read()
        if len(file_content) > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail=f"File too large. Max size: {settings.MAX_FILE_SIZE // 1024 // 1024}MB")
        
        # Create educational context if provided
        educational_context = None
        if subject and grade_level:
            educational_context = {
                "subject": subject,
                "grade_level": grade_level,
                "curriculum": "NCERT"
            }
        
        logger.info(
            "OCR extraction requested",
            filename=file.filename,
            content_type=file.content_type,
            file_size=len(file_content),
            source_language=source_language,
            context=educational_context
        )
        
        # Perform OCR extraction
        ocr_result = await ocr_service.extract_text_from_image(
            file_content,
            source_language,
            educational_context
        )
        
        # Format response
        response = {
            "success": True,
            "text_regions": [
                {
                    "text": region.text,
                    "confidence": region.confidence,
                    "bbox": region.bbox,
                    "language": region.language,
                    "is_mathematical": region.is_mathematical,
                    "font_size": region.font_size
                }
                for region in ocr_result.text_regions
            ],
            "overall_confidence": ocr_result.overall_confidence,
            "processing_time": ocr_result.processing_time,
            "quality_gates": [
                {
                    "id": gate.id,
                    "description": gate.description,
                    "required": gate.required,
                    "passed": gate.passed,
                    "score": gate.score,
                    "notes": gate.notes
                }
                for gate in ocr_result.quality_gates
            ],
            "performance_metrics": [
                {
                    "name": metric.name,
                    "target": metric.target,
                    "observed": metric.observed,
                    "status": metric.status
                }
                for metric in ocr_result.performance_metrics
            ],
            "metadata": ocr_result.metadata
        }
        
        logger.info(
            "OCR extraction completed",
            filename=file.filename,
            regions_found=len(ocr_result.text_regions),
            overall_confidence=ocr_result.overall_confidence,
            processing_time=ocr_result.processing_time
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("OCR extraction failed", filename=file.filename, error=str(e))
        raise HTTPException(status_code=500, detail=f"OCR extraction failed: {str(e)}")

@router.post("/extract-svg-text", response_model=dict)
async def extract_text_from_svg(
    svg_content: str = Form(...),
    source_language: str = Form("en"),
    ocr_service: OCRService = Depends(get_ocr_service)
):
    """
    Extract text elements from SVG content
    
    - **svg_content**: SVG content as string
    - **source_language**: Expected source language in the SVG
    """
    try:
        logger.info(
            "SVG text extraction requested",
            svg_length=len(svg_content),
            source_language=source_language
        )
        
        # Perform SVG text extraction
        ocr_result = await ocr_service.extract_text_from_svg(
            svg_content,
            source_language
        )
        
        # Format response
        response = {
            "success": True,
            "text_regions": [
                {
                    "text": region.text,
                    "confidence": region.confidence,
                    "bbox": region.bbox,
                    "language": region.language,
                    "is_mathematical": region.is_mathematical,
                    "font_size": region.font_size
                }
                for region in ocr_result.text_regions
            ],
            "overall_confidence": ocr_result.overall_confidence,
            "processing_time": ocr_result.processing_time,
            "quality_gates": [
                {
                    "id": gate.id,
                    "description": gate.description,
                    "required": gate.required,
                    "passed": gate.passed,
                    "score": gate.score,
                    "notes": gate.notes
                }
                for gate in ocr_result.quality_gates
            ],
            "performance_metrics": [
                {
                    "name": metric.name,
                    "target": metric.target,
                    "observed": metric.observed,
                    "status": metric.status
                }
                for metric in ocr_result.performance_metrics
            ],
            "metadata": ocr_result.metadata
        }
        
        logger.info(
            "SVG text extraction completed",
            regions_found=len(ocr_result.text_regions),
            processing_time=ocr_result.processing_time
        )
        
        return response
        
    except Exception as e:
        logger.error("SVG text extraction failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"SVG text extraction failed: {str(e)}")

@router.get("/supported-languages")
async def get_supported_languages():
    """Get list of supported languages for OCR"""
    return {
        "languages": [
            {"code": "en", "name": "English", "ocr_support": True},
            {"code": "hi", "name": "Hindi", "ocr_support": True},
            {"code": "ta", "name": "Tamil", "ocr_support": True},
            {"code": "te", "name": "Telugu", "ocr_support": True},
            {"code": "kn", "name": "Kannada", "ocr_support": True},
            {"code": "ml", "name": "Malayalam", "ocr_support": True},
            {"code": "bn", "name": "Bengali", "ocr_support": True},
            {"code": "gu", "name": "Gujarati", "ocr_support": True},
            {"code": "mr", "name": "Marathi", "ocr_support": True},
            {"code": "pa", "name": "Punjabi", "ocr_support": True},
            {"code": "or", "name": "Odia", "ocr_support": False},
            {"code": "as", "name": "Assamese", "ocr_support": False},
        ]
    }
