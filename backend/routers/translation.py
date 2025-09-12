"""
Translation API router with NCERT compliance and quality gates
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import FileResponse
from typing import List, Optional
import uuid
import asyncio
import time
import structlog

from backend.models.translation import (
    TranslationRequest, TranslationResponse,
    SVGTranslationRequest, SVGTranslationResponse,
    BatchTranslationRequest, BatchTranslationResponse,
    EducationalContext
)
from backend.services.translation_service import TranslationService
from backend.services.svg_processor import SVGProcessor
from backend.database import get_db, TranslationJob
from backend.config import settings

logger = structlog.get_logger()
router = APIRouter()

def get_translation_service() -> TranslationService:
    """Dependency to get translation service"""
    return TranslationService()

def get_svg_processor() -> SVGProcessor:
    """Dependency to get SVG processor"""
    return SVGProcessor()

@router.post("/text", response_model=TranslationResponse)
async def translate_text(
    request: TranslationRequest,
    translation_service: TranslationService = Depends(get_translation_service)
):
    """
    Translate text with educational context and NCERT compliance
    
    - **text**: Source text to translate
    - **source_language**: Source language code (e.g., 'en')
    - **target_language**: Target language code (e.g., 'hi')
    - **context**: Educational context for better translation
    - **validate_ncert**: Whether to validate NCERT compliance
    """
    try:
        logger.info(
            "Text translation requested",
            source_lang=request.source_language,
            target_lang=request.target_language,
            text_length=len(request.text)
        )
        
        # Store job in database
        job_id = str(uuid.uuid4())
        with get_db() as db:
            job = TranslationJob(
                session_id=job_id,
                source_language=request.source_language,
                target_language=request.target_language,
                status="processing"
            )
            db.add(job)
            db.commit()
        
        # Perform translation
        response = await translation_service.translate_text(
            text=request.text,
            source_language=request.source_language,
            target_language=request.target_language,
            context=request.context
        )
        
        # Update job status
        with get_db() as db:
            job = db.query(TranslationJob).filter_by(session_id=job_id).first()
            if job:
                job.status = "completed"
                job.quality_score = response.confidence
                job.processing_time = response.processing_time
                db.commit()
        
        logger.info(
            "Text translation completed",
            job_id=job_id,
            quality_score=response.confidence,
            processing_time=response.processing_time
        )
        
        return response
        
    except Exception as e:
        logger.error("Text translation failed", error=str(e))
        
        # Update job status to failed
        try:
            with get_db() as db:
                job = db.query(TranslationJob).filter_by(session_id=job_id).first()
                if job:
                    job.status = "failed"
                    job.error_message = str(e)
                    db.commit()
        except:
            pass
        
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")

@router.post("/svg", response_model=SVGTranslationResponse) 
async def translate_svg(
    request: SVGTranslationRequest,
    translation_service: TranslationService = Depends(get_translation_service),
    svg_processor: SVGProcessor = Depends(get_svg_processor)
):
    """
    Translate SVG content while preserving geometric elements
    
    - **svg_content**: SVG content to translate
    - **source_language**: Source language code
    - **target_language**: Target language code
    - **preserve_geometry**: Must preserve geometric elements (enforced)
    - **context**: Educational context for better translation
    """
    try:
        logger.info(
            "SVG translation requested",
            source_lang=request.source_language,
            target_lang=request.target_language,
            svg_length=len(request.svg_content)
        )
        
        # Enforce geometry preservation
        if not request.preserve_geometry:
            raise HTTPException(
                status_code=400,
                detail="Geometry preservation is required for educational content"
            )
        
        job_id = str(uuid.uuid4())
        
        # Process SVG and extract text
        svg_data = await svg_processor.parse_svg(request.svg_content)
        text_elements = await svg_processor.extract_text_elements(svg_data)
        
        # Translate text elements
        translated_elements = []
        for element in text_elements:
            translation_response = await translation_service.translate_text(
                text=element.text,
                source_language=request.source_language,
                target_language=request.target_language,
                context=request.context
            )
            
            element.translated_text = translation_response.translated_text
            translated_elements.append(element)
        
        # Reconstruct SVG with translated text
        translated_svg = await svg_processor.reconstruct_svg(
            svg_data, translated_elements
        )
        
        # Validate geometry preservation
        geometry_preserved = await svg_processor.validate_geometry_preservation(
            request.svg_content, translated_svg
        )
        
        if not geometry_preserved:
            raise HTTPException(
                status_code=500,
                detail="Geometry preservation failed - translation aborted"
            )
        
        # Calculate overall quality metrics
        overall_confidence = sum(
            elem.quality_score for elem in translated_elements
        ) / len(translated_elements) if translated_elements else 1.0
        
        response = SVGTranslationResponse(
            translated_text="",  # Not applicable for SVG
            translated_svg=translated_svg,
            confidence=overall_confidence,
            geometry_preserved=geometry_preserved,
            element_mapping={elem.id: elem.translated_text for elem in translated_elements},
            quality_gates=[],  # TODO: Aggregate from individual translations
            performance_metrics=[],  # TODO: Aggregate metrics
            processing_time=0.0,  # TODO: Calculate total time
            warnings=[]
        )
        
        logger.info(
            "SVG translation completed",
            job_id=job_id,
            geometry_preserved=geometry_preserved,
            elements_translated=len(translated_elements)
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("SVG translation failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"SVG translation failed: {str(e)}")

@router.post("/batch", response_model=BatchTranslationResponse)
async def translate_batch(
    request: BatchTranslationRequest,
    translation_service: TranslationService = Depends(get_translation_service)
):
    """
    Translate multiple texts in batch with educational context
    
    - **texts**: List of texts to translate
    - **source_language**: Source language code
    - **target_language**: Target language code  
    - **context**: Educational context applied to all translations
    """
    try:
        logger.info(
            "Batch translation requested",
            source_lang=request.source_language,
            target_lang=request.target_language,
            batch_size=len(request.texts)
        )
        
        if len(request.texts) > settings.MAX_CONCURRENT_REQUESTS:
            raise HTTPException(
                status_code=400,
                detail=f"Batch size exceeds maximum of {settings.MAX_CONCURRENT_REQUESTS}"
            )
        
        # Create translation tasks
        tasks = []
        for text in request.texts:
            task = translation_service.translate_text(
                text=text,
                source_language=request.source_language,
                target_language=request.target_language,
                context=request.context
            )
            tasks.append(task)
        
        # Execute batch translation
        start_time = time.time()
        translation_results = await asyncio.gather(*tasks, return_exceptions=True)
        total_time = time.time() - start_time
        
        # Process results
        successful_translations = []
        failed_count = 0
        
        for i, result in enumerate(translation_results):
            if isinstance(result, Exception):
                logger.error(f"Translation {i} failed", error=str(result))
                failed_count += 1
                # Create error response
                error_response = TranslationResponse(
                    translated_text="[Translation Failed]",
                    confidence=0.0,
                    quality_gates=[],
                    performance_metrics=[],
                    processing_time=0.0,
                    warnings=[f"Translation failed: {str(result)}"]
                )
                successful_translations.append(error_response)
            else:
                successful_translations.append(result)
        
        # Calculate overall quality
        overall_quality = sum(
            t.confidence for t in successful_translations
        ) / len(successful_translations) if successful_translations else 0.0
        
        response = BatchTranslationResponse(
            translations=successful_translations,
            overall_quality=overall_quality,
            total_processing_time=total_time
        )
        
        logger.info(
            "Batch translation completed",
            batch_size=len(request.texts),
            failed_count=failed_count,
            overall_quality=overall_quality,
            total_time=total_time
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Batch translation failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Batch translation failed: {str(e)}")

@router.post("/upload-svg")
async def upload_svg_file(
    file: UploadFile = File(...),
    source_language: str = Form(...),
    target_language: str = Form(...),
    subject: Optional[str] = Form(None),
    grade_level: Optional[int] = Form(None),
    translation_service: TranslationService = Depends(get_translation_service),
    svg_processor: SVGProcessor = Depends(get_svg_processor)
):
    """
    Upload and translate SVG file
    
    - **file**: SVG file to upload and translate
    - **source_language**: Source language code
    - **target_language**: Target language code
    - **subject**: Educational subject (optional)
    - **grade_level**: Grade level 1-12 (optional)
    """
    try:
        # Validate file type
        if not file.filename.endswith('.svg'):
            raise HTTPException(status_code=400, detail="Only SVG files are supported")
        
        # Read file content
        svg_content = await file.read()
        svg_text = svg_content.decode('utf-8')
        
        # Create educational context if provided
        context = None
        if subject and grade_level:
            context = EducationalContext(
                subject=subject,
                grade_level=grade_level,
                curriculum="NCERT"
            )
        
        # Create translation request
        request = SVGTranslationRequest(
            text="",  # Not used for SVG
            svg_content=svg_text,
            source_language=source_language,
            target_language=target_language,
            context=context,
            preserve_geometry=True
        )
        
        # Perform translation
        response = await translate_svg(request, translation_service, svg_processor)
        
        # Save translated file
        output_filename = f"translated_{file.filename}"
        output_path = settings.UPLOAD_DIR / output_filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(response.translated_svg)
        
        return {
            "message": "SVG translated successfully",
            "original_filename": file.filename,
            "translated_filename": output_filename,
            "download_url": f"/api/translation/download/{output_filename}",
            "quality_score": response.confidence,
            "geometry_preserved": response.geometry_preserved
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("SVG file upload failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@router.get("/download/{filename}")
async def download_translated_file(filename: str):
    """Download translated file"""
    file_path = settings.UPLOAD_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='image/svg+xml'
    )

@router.get("/jobs/{job_id}")
async def get_translation_job(job_id: str):
    """Get translation job status and results"""
    try:
        with get_db() as db:
            job = db.query(TranslationJob).filter_by(session_id=job_id).first()
            
            if not job:
                raise HTTPException(status_code=404, detail="Job not found")
            
            return {
                "job_id": job.session_id,
                "status": job.status,
                "source_language": job.source_language,
                "target_language": job.target_language,
                "quality_score": job.quality_score,
                "processing_time": job.processing_time,
                "created_at": job.created_at,
                "updated_at": job.updated_at,
                "error_message": job.error_message
            }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get job status", job_id=job_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get job status")
