from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database settings
    database_url: str = "sqlite:///./payment_mapping.db"
    
    # API settings
    api_title: str = "Payment Mapping API"
    api_description: str = "API for managing payment mappings and customer data"
    api_version: str = "1.0.0"
    debug: bool = False
    
    # Server settings
    host: str = "0.0.0.0"
    port: int = 8000
    
    # CORS settings
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Security settings
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Payment Provider API Keys (dummy values for development)
    stripe_secret_key: str = "sk_test_dummy_stripe_secret_key_123456789"
    stripe_publishable_key: str = "pk_test_dummy_stripe_publishable_key_123456789"
    razorpay_key_id: str = "rzp_test_dummy_razorpay_key_id_123456789"
    razorpay_key_secret: str = "dummy_razorpay_secret_key_123456789"
    paypal_client_id: str = "dummy_paypal_client_id_123456789"
    paypal_client_secret: str = "dummy_paypal_client_secret_123456789"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()
