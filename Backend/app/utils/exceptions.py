# app/utils/exceptions.py

from typing import Optional, Any

class AppException(Exception):
    """Base exception for application errors"""
    
    def __init__(
        self,
        message: str,
        code: str = "APP_ERROR",
        status_code: int = 500,
        details: Optional[Any] = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details
        super().__init__(self.message)

class PredictionError(AppException):
    """Exception for prediction-related errors"""
    
    def __init__(
        self,
        message: str = "Failed to predict sentiment",
        details: Optional[Any] = None
    ):
        super().__init__(
            message=message,
            code="PREDICTION_ERROR",
            status_code=422,
            details=details
        )

class ValidationError(AppException):
    """Exception for input validation errors"""
    
    def __init__(
        self,
        message: str = "Invalid input",
        details: Optional[Any] = None
    ):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=400,
            details=details
        )

class DatabaseError(AppException):
    """Exception for database errors"""
    
    def __init__(
        self,
        message: str = "Database operation failed",
        details: Optional[Any] = None
    ):
        super().__init__(
            message=message,
            code="DATABASE_ERROR",
            status_code=503,
            details=details
        )

class AuthenticationError(AppException):
    """Exception for authentication errors"""
    
    def __init__(
        self,
        message: str = "Authentication failed",
        code: str = "AUTHENTICATION_ERROR",
        status_code: int = 401,
        details: Optional[Any] = None
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status_code,
            details=details
        )

class AuthorizationError(AuthenticationError):
    """Exception for authorization errors"""
    
    def __init__(
        self,
        message: str = "Insufficient permissions",
        details: Optional[Any] = None
    ):
        super().__init__(
            message=message,
            code="AUTHORIZATION_ERROR",
            status_code=403,
            details=details
        )

class RateLimitError(AppException):
    """Exception for rate limiting"""
    
    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: Optional[int] = 60,
        details: Optional[Any] = None
    ):
        self.retry_after = retry_after
        super().__init__(
            message=message,
            code="RATE_LIMIT_EXCEEDED",
            status_code=429,
            details=details or f"Please wait {retry_after} seconds"
        )

class ModelNotFoundError(AppException):
    """Exception when ML model is not found"""
    
    def __init__(
        self,
        model_path: str,
        message: str = "Model not found"
    ):
        self.model_path = model_path
        super().__init__(
            message=f"{message}: {model_path}",
            code="MODEL_NOT_FOUND",
            status_code=503,
            details={"model_path": model_path}
        )

class ServiceUnavailableError(AppException):
    """Exception when external service is unavailable"""
    
    def __init__(
        self,
        service_name: str,
        message: str = "Service unavailable"
    ):
        self.service_name = service_name
        super().__init__(
            message=f"{message}: {service_name}",
            code="SERVICE_UNAVAILABLE",
            status_code=503,
            details={"service": service_name}
        )

class ResourceNotFoundError(AppException):
    """Exception for resource not found"""
    
    def __init__(
        self,
        resource_type: str,
        resource_id: Optional[Any] = None,
        message: str = "Resource not found"
    ):
        resource_info = f"{resource_type} with id {resource_id}" if resource_id else resource_type
        super().__init__(
            message=f"{message}: {resource_info}",
            code="RESOURCE_NOT_FOUND",
            status_code=404,
            details={"resource_type": resource_type, "resource_id": resource_id}
        )

class ConflictError(AppException):
    """Exception for resource conflicts"""
    
    def __init__(
        self,
        message: str = "Resource conflict",
        details: Optional[Any] = None
    ):
        super().__init__(
            message=message,
            code="CONFLICT_ERROR",
            status_code=409,
            details=details
        )