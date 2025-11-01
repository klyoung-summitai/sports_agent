"""
Infrastructure: JWT Authentication Handler
Handles JWT token creation and verification.
"""
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

import jwt
from jwt.exceptions import InvalidTokenError


class JWTHandler:
    """
    JWT token handler for authentication.
    Provides token creation, verification, and decoding.
    """
    
    def __init__(self, secret_key: str, algorithm: str = "HS256"):
        """Initialize JWT handler with secret key and algorithm."""
        self._secret_key = secret_key
        self._algorithm = algorithm
    
    def create_access_token(
        self,
        user_id: UUID,
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        """
        Create a JWT access token for a user.
        
        Args:
            user_id: User's unique identifier
            expires_delta: Token expiration time (default: 60 minutes)
        
        Returns:
            Encoded JWT token string
        """
        if expires_delta is None:
            expires_delta = timedelta(minutes=60)
        
        expire = datetime.utcnow() + expires_delta
        
        payload = {
            "sub": str(user_id),
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "access",
        }
        
        token = jwt.encode(payload, self._secret_key, algorithm=self._algorithm)
        return token
    
    def verify_token(self, token: str) -> Optional[dict]:
        """
        Verify and decode a JWT token.
        
        Args:
            token: JWT token string
        
        Returns:
            Decoded payload if valid, None if invalid
        """
        try:
            payload = jwt.decode(
                token,
                self._secret_key,
                algorithms=[self._algorithm],
            )
            return payload
        
        except InvalidTokenError:
            return None
    
    def get_user_id_from_token(self, token: str) -> Optional[UUID]:
        """
        Extract user ID from a JWT token.
        
        Args:
            token: JWT token string
        
        Returns:
            User ID if valid, None if invalid
        """
        payload = self.verify_token(token)
        if not payload:
            return None
        
        try:
            user_id = UUID(payload.get("sub"))
            return user_id
        except (ValueError, TypeError):
            return None
    
    def is_token_expired(self, token: str) -> bool:
        """
        Check if a token is expired.
        
        Args:
            token: JWT token string
        
        Returns:
            True if expired, False if valid
        """
        payload = self.verify_token(token)
        if not payload:
            return True
        
        exp = payload.get("exp")
        if not exp:
            return True
        
        return datetime.utcnow() > datetime.fromtimestamp(exp)
