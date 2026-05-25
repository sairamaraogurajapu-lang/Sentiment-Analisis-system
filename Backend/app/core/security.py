# app/core/security.py

from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, OAuth2PasswordBearer
from sqlalchemy.orm import Session
import secrets
import hashlib
import hmac
import re

from app.core.config import settings
from app.database.db import get_db
from app.database.models import User
from app.core.logger import logger

# ============================================================================
# Password Hashing
# ============================================================================

# Password hashing context with bcrypt
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12  # Number of rounds for bcrypt
)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password
    
    Args:
        plain_password: Plain text password
        hashed_password: Hashed password from database
    
    Returns:
        bool: True if password matches, False otherwise
    """
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        logger.error(f"Password verification error: {str(e)}")
        return False

def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt
    
    Args:
        password: Plain text password
    
    Returns:
        str: Hashed password
    """
    return pwd_context.hash(password)

def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validate password strength
    
    Args:
        password: Password to validate
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"
    
    return True, ""

# ============================================================================
# JWT Token Management
# ============================================================================

# Secret key for JWT (should be in environment variables in production)
SECRET_KEY = getattr(settings, 'SECRET_KEY', None)
if not SECRET_KEY:
    # Generate a random secret key if not provided
    SECRET_KEY = secrets.token_urlsafe(32)
    logger.warning("Using auto-generated SECRET_KEY. Set SECRET_KEY in .env for production!")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = getattr(settings, 'ACCESS_TOKEN_EXPIRE_MINUTES', 30)
REFRESH_TOKEN_EXPIRE_DAYS = getattr(settings, 'REFRESH_TOKEN_EXPIRE_DAYS', 7)

class TokenData:
    """JWT Token data structure"""
    def __init__(self, user_id: int, username: str, email: str, scopes: list = None):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.scopes = scopes or []

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token
    
    Args:
        data: Data to encode in token (should include 'sub' with user identifier)
        expires_delta: Optional custom expiration time
    
    Returns:
        str: JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Create a refresh token with longer expiration
    
    Args:
        data: Data to encode in token
    
    Returns:
        str: Refresh token
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode and verify a JWT token
    
    Args:
        token: JWT token to decode
    
    Returns:
        Optional[Dict]: Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        logger.error(f"Token decode error: {str(e)}")
        return None

def verify_token(token: str, token_type: str = "access") -> Optional[TokenData]:
    """
    Verify a JWT token and extract user information
    
    Args:
        token: JWT token to verify
        token_type: Expected token type ('access' or 'refresh')
    
    Returns:
        Optional[TokenData]: Token data if valid, None otherwise
    """
    payload = decode_token(token)
    
    if not payload:
        return None
    
    # Check token type
    if payload.get("type") != token_type:
        logger.warning(f"Invalid token type. Expected {token_type}, got {payload.get('type')}")
        return None
    
    # Check expiration
    exp = payload.get("exp")
    if exp and datetime.utcfromtimestamp(exp) < datetime.utcnow():
        logger.warning("Token has expired")
        return None
    
    # Extract user data
    user_id = payload.get("sub")
    username = payload.get("username")
    email = payload.get("email")
    scopes = payload.get("scopes", [])
    
    if not user_id:
        return None
    
    return TokenData(
        user_id=int(user_id),
        username=username,
        email=email,
        scopes=scopes
    )

def refresh_access_token(refresh_token: str) -> Optional[str]:
    """
    Generate a new access token from a valid refresh token
    
    Args:
        refresh_token: Valid refresh token
    
    Returns:
        Optional[str]: New access token or None if invalid
    """
    token_data = verify_token(refresh_token, token_type="refresh")
    
    if not token_data:
        return None
    
    # Create new access token
    access_token = create_access_token({
        "sub": str(token_data.user_id),
        "username": token_data.username,
        "email": token_data.email,
        "scopes": token_data.scopes
    })
    
    return access_token

# ============================================================================
# Authentication Dependencies
# ============================================================================

# OAuth2 scheme for token extraction
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
    auto_error=False
)

# HTTP Bearer security scheme
security = HTTPBearer(auto_error=False)

async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Get current authenticated user from JWT token
    
    This dependency can be used in endpoints that require authentication.
    Returns None if user is not authenticated (for optional auth).
    
    Args:
        credentials: HTTP Bearer credentials
        token: OAuth2 token
        db: Database session
    
    Returns:
        Optional[User]: User object or None if not authenticated
    """
    # Extract token from either Bearer header or OAuth2
    auth_token = None
    if credentials:
        auth_token = credentials.credentials
    elif token:
        auth_token = token
    
    if not auth_token:
        return None
    
    # Verify token
    token_data = verify_token(auth_token, token_type="access")
    
    if not token_data:
        return None
    
    # Get user from database
    user = db.query(User).filter(User.id == token_data.user_id).first()
    
    if not user:
        logger.warning(f"User {token_data.user_id} not found but token was valid")
        return None
    
    return user

async def get_current_user_required(
    current_user: Optional[User] = Depends(get_current_user)
) -> User:
    """
    Get current authenticated user or raise 401 error
    
    Use this dependency for endpoints that require authentication.
    
    Args:
        current_user: User from get_current_user dependency
    
    Returns:
        User: Authenticated user
    
    Raises:
        HTTPException: 401 if user is not authenticated
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user

# ============================================================================
# Scope-based Authorization
# ============================================================================

class Scopes:
    """Application permission scopes"""
    PREDICT = "predict"
    VIEW_HISTORY = "view_history"
    VIEW_STATS = "view_stats"
    DELETE_HISTORY = "delete_history"
    MANAGE_USERS = "manage_users"
    ADMIN = "admin"

def require_scope(required_scope: str):
    """
    Dependency factory for scope-based authorization
    
    Args:
        required_scope: Required scope for the endpoint
    
    Returns:
        Callable: Dependency that checks user scopes
    """
    async def scope_dependency(current_user: User = Depends(get_current_user_required)):
        if required_scope not in current_user.scopes and Scopes.ADMIN not in current_user.scopes:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied. Required scope: {required_scope}"
            )
        return current_user
    
    return scope_dependency

# ============================================================================
# CSRF Protection
# ============================================================================

def generate_csrf_token() -> str:
    """
    Generate a CSRF token for form protection
    
    Returns:
        str: CSRF token
    """
    return secrets.token_urlsafe(32)

def verify_csrf_token(token: str, session_token: str) -> bool:
    """
    Verify CSRF token
    
    Args:
        token: Token from request
        session_token: Token stored in session
    
    Returns:
        bool: True if tokens match
    """
    return secrets.compare_digest(token, session_token)

# ============================================================================
# API Key Authentication
# ============================================================================

class APIKeyAuth:
    """API Key authentication for service-to-service communication"""
    
    def __init__(self, api_keys: list = None):
        self.api_keys = api_keys or []
    
    async def __call__(self, api_key: str = Depends(oauth2_scheme)):
        if api_key not in self.api_keys:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid API Key"
            )
        return api_key

def validate_api_key(api_key: str, stored_key: str) -> bool:
    """
    Validate API key using constant-time comparison
    
    Args:
        api_key: Provided API key
        stored_key: Stored API key hash
    
    Returns:
        bool: True if valid
    """
    return hmac.compare_digest(
        hashlib.sha256(api_key.encode()).hexdigest(),
        stored_key
    )

# ============================================================================
# Rate Limiting Helper
# ============================================================================

from collections import defaultdict
from datetime import datetime
import time

class RateLimiter:
    """Simple in-memory rate limiter"""
    
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.requests: dict = defaultdict(list)
    
    def is_allowed(self, client_id: str) -> bool:
        """
        Check if client is allowed to make request
        
        Args:
            client_id: Client identifier (IP, user ID, etc.)
        
        Returns:
            bool: True if request is allowed
        """
        now = time.time()
        minute_ago = now - 60
        
        # Clean old requests
        self.requests[client_id] = [
            req_time for req_time in self.requests[client_id]
            if req_time > minute_ago
        ]
        
        # Check limit
        if len(self.requests[client_id]) >= self.requests_per_minute:
            return False
        
        # Add current request
        self.requests[client_id].append(now)
        return True

# Global rate limiter instance
rate_limiter = RateLimiter(requests_per_minute=60)

def check_rate_limit(client_id: str) -> None:
    """
    Check rate limit and raise exception if exceeded
    
    Args:
        client_id: Client identifier
    
    Raises:
        HTTPException: 429 if rate limit exceeded
    """
    if not rate_limiter.is_allowed(client_id):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later."
        )

# ============================================================================
# Security Headers
# ============================================================================

class SecurityHeaders:
    """Security headers middleware helper"""
    
    @staticmethod
    def get_security_headers() -> dict:
        """
        Get recommended security headers for responses
        
        Returns:
            dict: Security headers
        """
        return {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            "Content-Security-Policy": "default-src 'self'",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Permissions-Policy": "geolocation=(), microphone=(), camera=()"
        }

# ============================================================================
# Input Sanitization
# ============================================================================

def sanitize_input(text: str) -> str:
    """
    Sanitize user input to prevent XSS and injection attacks
    
    Args:
        text: User input text
    
    Returns:
        str: Sanitized text
    """
    if not text:
        return ""
    
    # Remove HTML tags
    text = re.sub(r'<[^>]*>', '', text)
    
    # Remove script tags and javascript
    text = re.sub(r'(?i)javascript:', '', text)
    text = re.sub(r'(?i)onclick=', '', text)
    text = re.sub(r'(?i)onerror=', '', text)
    text = re.sub(r'(?i)onload=', '', text)
    
    # Remove potential SQL injection patterns (basic)
    text = re.sub(r'(?i)(union|select|insert|delete|update|drop|alter|create)', '', text)
    
    return text.strip()

# ============================================================================
# User Session Management
# ============================================================================

class SessionManager:
    """Manage user sessions"""
    
    def __init__(self):
        self.sessions: dict = {}  # token -> user_id
        self.user_sessions: dict = defaultdict(set)  # user_id -> set of tokens
    
    def create_session(self, user_id: int) -> str:
        """
        Create a new session for a user
        
        Args:
            user_id: User ID
        
        Returns:
            str: Session token
        """
        session_token = secrets.token_urlsafe(64)
        self.sessions[session_token] = user_id
        self.user_sessions[user_id].add(session_token)
        return session_token
    
    def validate_session(self, session_token: str) -> Optional[int]:
        """
        Validate a session token
        
        Args:
            session_token: Session token to validate
        
        Returns:
            Optional[int]: User ID if valid, None otherwise
        """
        return self.sessions.get(session_token)
    
    def invalidate_session(self, session_token: str) -> bool:
        """
        Invalidate a single session
        
        Args:
            session_token: Session token to invalidate
        
        Returns:
            bool: True if session was invalidated
        """
        user_id = self.sessions.pop(session_token, None)
        if user_id:
            self.user_sessions[user_id].discard(session_token)
            return True
        return False
    
    def invalidate_all_user_sessions(self, user_id: int) -> int:
        """
        Invalidate all sessions for a user
        
        Args:
            user_id: User ID
        
        Returns:
            int: Number of sessions invalidated
        """
        sessions = list(self.user_sessions[user_id])
        for session in sessions:
            self.sessions.pop(session, None)
        count = len(self.user_sessions[user_id])
        self.user_sessions[user_id].clear()
        return count

# Global session manager instance
session_manager = SessionManager()

# ============================================================================
# Audit Logging
# ============================================================================

class AuditLogger:
    """Log security-related events"""
    
    @staticmethod
    def log_auth_attempt(username: str, success: bool, ip_address: str, user_agent: str):
        """
        Log authentication attempts
        
        Args:
            username: Username attempting to authenticate
            success: Whether authentication succeeded
            ip_address: Client IP address
            user_agent: Client user agent
        """
        logger.info(
            f"Auth attempt - User: {username}, Success: {success}, "
            f"IP: {ip_address}, User-Agent: {user_agent}"
        )
    
    @staticmethod
    def log_token_refresh(user_id: int, ip_address: str):
        """
        Log token refresh events
        
        Args:
            user_id: User ID refreshing token
            ip_address: Client IP address
        """
        logger.info(f"Token refresh - User ID: {user_id}, IP: {ip_address}")
    
    @staticmethod
    def log_security_event(event_type: str, user_id: Optional[int], details: dict):
        """
        Log security events
        
        Args:
            event_type: Type of security event
            user_id: User ID (if applicable)
            details: Event details
        """
        logger.warning(f"Security event - {event_type}: User ID: {user_id}, Details: {details}")

# Initialize audit logger
audit_logger = AuditLogger()