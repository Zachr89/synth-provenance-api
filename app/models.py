from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class APIToken(Base):
    __tablename__ = "api_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    token = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    tier = Column(String, nullable=False)  # "free", "pro", "enterprise"
    rate_limit = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    last_used_at = Column(DateTime, nullable=True)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(String, unique=True, index=True, nullable=False)
    token_id = Column(Integer, ForeignKey("api_tokens.id"), index=True, nullable=False)
    
    # Request details
    provider = Column(String, nullable=False)
    model = Column(String, nullable=False)
    prompt = Column(Text, nullable=True)
    prompt_hash = Column(String, nullable=True)
    input_params = Column(JSON, nullable=True)
    
    # Output details
    output_url = Column(String, nullable=True)
    watermark_config = Column(JSON, nullable=True)
    c2pa_manifest = Column(JSON, nullable=True)
    
    # Status tracking
    status = Column(String, nullable=False)  # "pending", "processing", "completed", "failed"
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), index=True, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    processing_time_ms = Column(Integer, nullable=True)
