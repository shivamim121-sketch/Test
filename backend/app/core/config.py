"""
Ojas HealthTech - Application Configuration
Production-grade settings with validation and secrets management.
"""

import os
import sys
import secrets
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

_IS_PROD = os.getenv("ENVIRONMENT", "development").lower() == "production"


class Settings(BaseSettings):
    """Application settings with environment variable validation."""
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./ojas.db")
    DATABASE_POOL_SIZE: int = int(os.getenv("DATABASE_POOL_SIZE", "10"))
    DATABASE_MAX_OVERFLOW: int = int(os.getenv("DATABASE_MAX_OVERFLOW", "20"))
    DATABASE_POOL_RECYCLE: int = int(os.getenv("DATABASE_POOL_RECYCLE", "1800"))
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    ENCRYPTION_KEY: str = os.getenv("ENCRYPTION_KEY", "")
    ENCRYPTION_SALT: str = os.getenv("ENCRYPTION_SALT", "ojas-salt-2026-fixed")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    
    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Rate Limiting
    RATE_LIMIT: str = os.getenv("RATE_LIMIT", "100/minute")
    LOGIN_RATE_LIMIT: str = os.getenv("LOGIN_RATE_LIMIT", "5/minute")
    
    # WhatsApp
    WHATSAPP_API_KEY: str = os.getenv("WHATSAPP_API_KEY", "")
    WHATSAPP_API_URL: str = os.getenv("WHATSAPP_API_URL", "https://waba.360dialog.io/v1/messages")
    WHATSAPP_ENABLED: bool = os.getenv("WHATSAPP_API_KEY", "").strip() != ""
    
    # Monitoring
    ENABLE_METRICS: bool = os.getenv("ENABLE_METRICS", "true").lower() == "true"
    METRICS_PORT: int = int(os.getenv("METRICS_PORT", "9090"))
    
    # Admin
    RESET_KEY: str = os.getenv("RESET_KEY", "")
    SUPER_ADMIN_EMAIL: str = os.getenv("SUPER_ADMIN_EMAIL", "admin@ojas.care")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Validate critical secrets in production
        if not self.SECRET_KEY:
            if _IS_PROD:
                print("FATAL: SECRET_KEY required in production", file=sys.stderr)
                sys.exit(1)
            self.SECRET_KEY = secrets.token_urlsafe(32)
            print("WARNING: Auto-generated SECRET_KEY for development", file=sys.stderr)
        
        if not self.ENCRYPTION_KEY:
            if _IS_PROD:
                print("FATAL: ENCRYPTION_KEY required in production", file=sys.stderr)
                sys.exit(1)
            self.ENCRYPTION_KEY = secrets.token_hex(32)
            print("WARNING: Auto-generated ENCRYPTION_KEY for development", file=sys.stderr)
        
        # Validate encryption key length (must be 32 bytes for AES-256)
        if len(self.ENCRYPTION_KEY.encode()) < 16:
            print("FATAL: ENCRYPTION_KEY must be at least 16 bytes", file=sys.stderr)
            sys.exit(1)
    
    @property
    def cors_origins(self) -> List[str]:
        """Parse CORS origins from FRONTEND_URL."""
        origins = [o.strip() for o in self.FRONTEND_URL.split(",") if o.strip()]
        if not _IS_PROD:
            origins.extend([
                "http://localhost:5173",
                "http://localhost:3000",
                "http://127.0.0.1:5173",
            ])
        return list(set(origins))
    
    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"
    
    @property
    def docs_enabled(self) -> bool:
        """Disable docs in production for security."""
        return not self.is_production or os.getenv("FORCE_DOCS", "").lower() == "true"


# Global settings instance
settings = Settings()
