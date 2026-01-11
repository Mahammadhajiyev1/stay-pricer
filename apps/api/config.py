import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://pricepilot:pricepilot@localhost:5432/pricepilot"
    
    # API
    api_secret_key: str = "change-this-to-a-random-secret-key-in-production"
    cors_origins: str = "http://localhost:3000"
    
    # JWT
    jwt_secret_key: str = "change-this-jwt-secret-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24 * 7  # 7 days
    
    # Google OAuth
    google_client_id: Optional[str] = None
    google_client_secret: Optional[str] = None
    nextauth_secret: Optional[str] = None
    nextauth_url: str = "http://localhost:3000"
    
    # Stripe
    stripe_secret_key: Optional[str] = None
    stripe_publishable_key: Optional[str] = None
    stripe_webhook_secret: Optional[str] = None
    stripe_price_id: Optional[str] = None
    
    # Rate Limiting
    free_analyses_limit: int = 1
    rate_limit_per_ip: int = 10
    
    # Optional: Email
    resend_api_key: Optional[str] = None
    email_from: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

