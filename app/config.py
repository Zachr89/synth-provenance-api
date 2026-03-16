from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Provider API Keys
    REPLICATE_API_KEY: str = ""
    HUGGINGFACE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    
    # Database
    DATABASE_URL: str = "sqlite:///./synth_provenance.db"
    
    # Security
    SECRET_KEY: str = "change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8000"
    
    # Watermark defaults
    DEFAULT_WATERMARK_TEXT: str = "AI Generated"
    DEFAULT_WATERMARK_POSITION: str = "bottom-right"
    DEFAULT_WATERMARK_OPACITY: float = 0.7
    DEFAULT_WATERMARK_FONT_SIZE: int = 24
    
    # Rate limits
    FREE_TIER_RATE_LIMIT: int = 100
    PRO_TIER_RATE_LIMIT: int = 10000
    
    # Audit retention
    AUDIT_RETENTION_DAYS: int = 90
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    class Config:
        env_file = ".env"

settings = Settings()
