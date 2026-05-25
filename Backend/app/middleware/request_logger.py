# app/middleware/request_logger.py

from fastapi import Request
import time
from app.core.logger import logger

async def request_logger_middleware(request: Request, call_next):
    """
    Middleware to log all incoming requests and their responses
    """
    start_time = time.time()
    
    # Log incoming request
    logger.info(
        f"Request: {request.method} {request.url.path} - "
        f"Client: {request.client.host if request.client else 'unknown'} - "
        f"User-Agent: {request.headers.get('user-agent', 'unknown')}"
    )
    
    # Process request
    response = await call_next(request)
    
    # Calculate processing time
    process_time = (time.time() - start_time) * 1000
    
    # Log response
    logger.info(
        f"Response: {request.method} {request.url.path} - "
        f"Status: {response.status_code} - "
        f"Time: {process_time:.2f}ms"
    )
    
    return response