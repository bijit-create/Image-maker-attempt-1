"""
Error handling middleware for production-ready error responses
"""

import time
import traceback
from typing import Callable
from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import structlog

logger = structlog.get_logger()

class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Middleware for comprehensive error handling and logging"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        try:
            response = await call_next(request)
            
            # Log successful requests
            process_time = time.time() - start_time
            logger.info(
                "Request completed",
                method=request.method,
                url=str(request.url),
                status_code=response.status_code,
                process_time=process_time
            )
            
            return response
            
        except HTTPException as http_exc:
            # Handle known HTTP exceptions
            process_time = time.time() - start_time
            
            logger.warning(
                "HTTP exception occurred",
                method=request.method,
                url=str(request.url),
                status_code=http_exc.status_code,
                detail=http_exc.detail,
                process_time=process_time
            )
            
            return JSONResponse(
                status_code=http_exc.status_code,
                content={
                    "error": {
                        "type": "HTTPException",
                        "message": http_exc.detail,
                        "status_code": http_exc.status_code,
                        "timestamp": time.time(),
                        "path": str(request.url.path)
                    }
                }
            )
            
        except Exception as exc:
            # Handle unexpected exceptions
            process_time = time.time() - start_time
            
            # Log the full exception with traceback
            logger.error(
                "Unhandled exception occurred",
                method=request.method,
                url=str(request.url),
                exception=str(exc),
                traceback=traceback.format_exc(),
                process_time=process_time
            )
            
            # Return a generic error response (don't expose internal details)
            return JSONResponse(
                status_code=500,
                content={
                    "error": {
                        "type": "InternalServerError",
                        "message": "An internal server error occurred. Please try again later.",
                        "status_code": 500,
                        "timestamp": time.time(),
                        "path": str(request.url.path),
                        "request_id": getattr(request.state, 'request_id', None)
                    }
                }
            )
