# app/middleware/error_handler.py

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, HTTPException
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import SQLAlchemyError, IntegrityError, OperationalError
import traceback
from typing import Dict, Any, Optional, Union
from datetime import datetime
import json

from app.core.logger import logger
from app.utils.exceptions import (
    AppException,
    PredictionError,
    DatabaseError,
    ValidationError,
    RateLimitError,
    AuthenticationError,
    ModelNotFoundError,
    ServiceUnavailableError
)

# ============================================================================
# Exception Handlers
# ============================================================================

async def error_handler_middleware(request: Request, call_next):
    """
    Global error handling middleware for catching unhandled exceptions
    
    Args:
        request: FastAPI request object
        call_next: Next middleware/route handler
    
    Returns:
        Response: JSON response with error details
    """
    try:
        response = await call_next(request)
        return response
        
    except Exception as e:
        # Log the error with full traceback
        logger.error(f"Unhandled exception: {str(e)}")
        logger.error(traceback.format_exc())
        
        # Create error response
        error_response = {
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred. Please try again later.",
                "timestamp": datetime.utcnow().isoformat(),
                "path": request.url.path,
                "method": request.method
            }
        }
        
        # In development mode, include traceback
        from app.core.config import settings
        if settings.DEBUG:
            error_response["error"]["traceback"] = traceback.format_exc()
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_response
        )

# ============================================================================
# Custom Exception Handlers
# ============================================================================

async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """
    Handler for custom application exceptions
    
    Args:
        request: FastAPI request object
        exc: AppException instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    logger.warning(
        f"App exception: {exc.code} - {exc.message} - "
        f"Path: {request.url.path}"
    )
    
    error_response = {
        "success": False,
        "error": {
            "code": exc.code,
            "message": exc.message,
            "details": exc.details,
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path,
            "method": request.method
        }
    }
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )

async def prediction_error_handler(request: Request, exc: PredictionError) -> JSONResponse:
    """
    Handler for prediction-specific errors
    
    Args:
        request: FastAPI request object
        exc: PredictionError instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    logger.error(f"Prediction error: {str(exc)}")
    
    error_response = {
        "success": False,
        "error": {
            "code": "PREDICTION_ERROR",
            "message": exc.message,
            "details": exc.details or "Failed to analyze sentiment. Please check your input.",
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path
        }
    }
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response
    )

async def validation_error_handler(request: Request, exc: ValidationError) -> JSONResponse:
    """
    Handler for validation errors
    
    Args:
        request: FastAPI request object
        exc: ValidationError instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    error_response = {
        "success": False,
        "error": {
            "code": "VALIDATION_ERROR",
            "message": exc.message,
            "details": exc.details,
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path
        }
    }
    
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error_response
    )

async def database_error_handler(request: Request, exc: DatabaseError) -> JSONResponse:
    """
    Handler for database errors
    
    Args:
        request: FastAPI request object
        exc: DatabaseError instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    logger.error(f"Database error: {str(exc)}")
    logger.error(traceback.format_exc())
    
    error_response = {
        "success": False,
        "error": {
            "code": "DATABASE_ERROR",
            "message": "Database operation failed. Please try again later.",
            "details": exc.message if exc.message else "Database connection or operation error",
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path
        }
    }
    
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=error_response
    )

async def authentication_error_handler(request: Request, exc: AuthenticationError) -> JSONResponse:
    """
    Handler for authentication/authorization errors
    
    Args:
        request: FastAPI request object
        exc: AuthenticationError instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    error_response = {
        "success": False,
        "error": {
            "code": exc.code,
            "message": exc.message,
            "details": exc.details,
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path
        }
    }
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response,
        headers={"WWW-Authenticate": "Bearer"}
    )

async def rate_limit_error_handler(request: Request, exc: RateLimitError) -> JSONResponse:
    """
    Handler for rate limiting errors
    
    Args:
        request: FastAPI request object
        exc: RateLimitError instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    error_response = {
        "success": False,
        "error": {
            "code": "RATE_LIMIT_EXCEEDED",
            "message": exc.message,
            "details": exc.details or "Too many requests. Please slow down.",
            "retry_after": exc.retry_after,
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path
        }
    }
    
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content=error_response,
        headers={"Retry-After": str(exc.retry_after) if exc.retry_after else "60"}
    )

async def model_not_found_handler(request: Request, exc: ModelNotFoundError) -> JSONResponse:
    """
    Handler for model not found errors
    
    Args:
        request: FastAPI request object
        exc: ModelNotFoundError instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    logger.error(f"Model not found: {exc.model_path}")
    
    error_response = {
        "success": False,
        "error": {
            "code": "MODEL_NOT_FOUND",
            "message": exc.message,
            "details": "The sentiment analysis model is not available. Please contact support.",
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path
        }
    }
    
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=error_response
    )

async def service_unavailable_handler(request: Request, exc: ServiceUnavailableError) -> JSONResponse:
    """
    Handler for service unavailable errors
    
    Args:
        request: FastAPI request object
        exc: ServiceUnavailableError instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    error_response = {
        "success": False,
        "error": {
            "code": "SERVICE_UNAVAILABLE",
            "message": exc.message,
            "details": exc.details or "Service is temporarily unavailable.",
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path
        }
    }
    
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=error_response
    )

# ============================================================================
# FastAPI Built-in Exception Handlers
# ============================================================================

async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Handler for HTTP exceptions
    
    Args:
        request: FastAPI request object
        exc: HTTPException instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    error_response = {
        "success": False,
        "error": {
            "code": f"HTTP_{exc.status_code}",
            "message": exc.detail,
            "details": None,
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path,
            "method": request.method
        }
    }
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response,
        headers=getattr(exc, "headers", None)
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handler for request validation errors (Pydantic validation)
    
    Args:
        request: FastAPI request object
        exc: RequestValidationError instance
    
    Returns:
        JSONResponse: Formatted error response with validation details
    """
    # Extract validation errors
    validation_errors = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        message = error["msg"]
        validation_errors.append({
            "field": field,
            "message": message,
            "type": error["type"]
        })
    
    error_response = {
        "success": False,
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Request validation failed",
            "details": validation_errors,
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path,
            "method": request.method
        }
    }
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response
    )

async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """
    Handler for SQLAlchemy database errors
    
    Args:
        request: FastAPI request object
        exc: SQLAlchemyError instance
    
    Returns:
        JSONResponse: Formatted error response
    """
    logger.error(f"SQLAlchemy error: {str(exc)}")
    logger.error(traceback.format_exc())
    
    # Handle specific database errors
    if isinstance(exc, IntegrityError):
        error_code = "INTEGRITY_ERROR"
        message = "Database integrity constraint violated"
        status_code = status.HTTP_409_CONFLICT
    elif isinstance(exc, OperationalError):
        error_code = "DATABASE_CONNECTION_ERROR"
        message = "Database connection error"
        status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    else:
        error_code = "DATABASE_ERROR"
        message = "Database operation failed"
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    
    error_response = {
        "success": False,
        "error": {
            "code": error_code,
            "message": message,
            "details": str(exc) if settings.DEBUG else "Please try again later",
            "timestamp": datetime.utcnow().isoformat(),
            "path": request.url.path
        }
    }
    
    return JSONResponse(
        status_code=status_code,
        content=error_response
    )

# ============================================================================
# Error Response Builder
# ============================================================================

def build_error_response(
    code: str,
    message: str,
    status_code: int,
    details: Optional[Any] = None,
    path: Optional[str] = None,
    method: Optional[str] = None
) -> JSONResponse:
    """
    Build a consistent error response
    
    Args:
        code: Error code
        message: Error message
        status_code: HTTP status code
        details: Additional error details
        path: Request path
        method: Request method
    
    Returns:
        JSONResponse: Formatted error response
    """
    error_response = {
        "success": False,
        "error": {
            "code": code,
            "message": message,
            "details": details,
            "timestamp": datetime.utcnow().isoformat(),
            "path": path,
            "method": method
        }
    }
    
    return JSONResponse(
        status_code=status_code,
        content=error_response
    )

# ============================================================================
# Error Logging Helper
# ============================================================================

def log_error(
    error: Exception,
    request: Optional[Request] = None,
    context: Optional[Dict] = None
) -> None:
    """
    Log error with context information
    
    Args:
        error: The exception that occurred
        request: FastAPI request object (optional)
        context: Additional context dictionary (optional)
    """
    error_data = {
        "error_type": type(error).__name__,
        "error_message": str(error),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    if request:
        error_data.update({
            "path": request.url.path,
            "method": request.method,
            "client_ip": request.client.host if request.client else None,
            "user_agent": request.headers.get("user-agent")
        })
    
    if context:
        error_data["context"] = context
    
    # Log at appropriate level
    if isinstance(error, (ValidationError, AuthenticationError, RateLimitError)):
        logger.warning(f"Client error: {json.dumps(error_data, default=str)}")
    else:
        logger.error(f"Server error: {json.dumps(error_data, default=str)}")
        logger.error(traceback.format_exc())

# ============================================================================
# Error Middleware Registration
# ============================================================================

from fastapi import FastAPI
from app.core.config import settings

def register_error_handlers(app: FastAPI):
    """
    Register all error handlers with the FastAPI application
    
    Args:
        app: FastAPI application instance
    """
    # Custom app exceptions
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(PredictionError, prediction_error_handler)
    app.add_exception_handler(ValidationError, validation_error_handler)
    app.add_exception_handler(DatabaseError, database_error_handler)
    app.add_exception_handler(AuthenticationError, authentication_error_handler)
    app.add_exception_handler(RateLimitError, rate_limit_error_handler)
    app.add_exception_handler(ModelNotFoundError, model_not_found_handler)
    app.add_exception_handler(ServiceUnavailableError, service_unavailable_handler)
    
    # Built-in FastAPI exceptions
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    
    # SQLAlchemy exceptions
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    app.add_exception_handler(IntegrityError, sqlalchemy_error_handler)
    app.add_exception_handler(OperationalError, sqlalchemy_error_handler)
    
    # Global exception handler (catch-all)
    # Uncomment to use custom global handler instead of middleware
    # app.add_exception_handler(Exception, global_exception_handler)
    
    logger.info("Error handlers registered successfully")

# ============================================================================
# Helper function to format error for API response
# ============================================================================

def format_error_for_response(
    error: Union[Exception, str],
    include_traceback: bool = False
) -> Dict[str, Any]:
    """
    Format error for consistent API response
    
    Args:
        error: Exception or error message string
        include_traceback: Whether to include traceback
    
    Returns:
        Dict: Formatted error dictionary
    """
    if isinstance(error, Exception):
        error_message = str(error)
        error_type = type(error).__name__
        traceback_str = traceback.format_exc() if include_traceback else None
    else:
        error_message = error
        error_type = "ApplicationError"
        traceback_str = None
    
    response = {
        "error_type": error_type,
        "message": error_message,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    if include_traceback and traceback_str:
        response["traceback"] = traceback_str
    
    return response

# ============================================================================
# Async error handling decorator
# ============================================================================

from functools import wraps
from typing import Callable, TypeVar, Coroutine, Any

T = TypeVar('T')

def handle_errors(
    error_map: Optional[Dict[Type[Exception], int]] = None,
    default_status: int = status.HTTP_500_INTERNAL_SERVER_ERROR
):
    """
    Decorator for handling errors in route handlers
    
    Args:
        error_map: Mapping of exception types to HTTP status codes
        default_status: Default status code for unhandled exceptions
    
    Returns:
        Decorated function
    """
    if error_map is None:
        error_map = {}
    
    def decorator(func: Callable[..., Coroutine[Any, Any, T]]) -> Callable[..., Coroutine[Any, Any, Any]]:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                # Check if we have a specific status code for this exception
                status_code = error_map.get(type(e), default_status)
                
                # Log the error
                log_error(e)
                
                # Return formatted error response
                return build_error_response(
                    code=type(e).__name__.upper(),
                    message=str(e),
                    status_code=status_code
                )
        
        return wrapper
    
    return decorator

# ============================================================================
# Health check error utilities
# ============================================================================

class HealthCheckError(Exception):
    """Exception for health check failures"""
    pass

def check_database_health(db_session) -> Dict[str, Any]:
    """
    Check database health
    
    Args:
        db_session: Database session
    
    Returns:
        Dict: Health check result
    """
    try:
        # Try to execute a simple query
        from sqlalchemy import text
        db_session.execute(text("SELECT 1"))
        return {"database": {"status": "healthy", "error": None}}
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return {"database": {"status": "unhealthy", "error": str(e)}}

def check_model_health() -> Dict[str, Any]:
    """
    Check ML model health
    
    Returns:
        Dict: Health check result
    """
    try:
        from app.services.sentiment_service import SentimentService
        service = SentimentService()
        
        if service.model is None:
            return {"model": {"status": "unhealthy", "error": "Model not loaded"}}
        
        # Test prediction
        test_result = service.predict("This is a test message for health check")
        
        if test_result and test_result.get("sentiment"):
            return {"model": {"status": "healthy", "error": None}}
        else:
            return {"model": {"status": "degraded", "error": "Model returned invalid response"}}
            
    except Exception as e:
        logger.error(f"Model health check failed: {str(e)}")
        return {"model": {"status": "unhealthy", "error": str(e)}}