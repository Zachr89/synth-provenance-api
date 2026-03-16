from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, Literal
from datetime import datetime

# Generation schemas
class WatermarkConfig(BaseModel):
    type: Literal["visible", "invisible", "none"] = "visible"
    text: Optional[str] = "AI Generated"
    position: Optional[Literal["top-left", "top-right", "bottom-left", "bottom-right", "center"]] = "bottom-right"
    opacity: Optional[float] = Field(0.7, ge=0.0, le=1.0)
    font_size: Optional[int] = Field(24, ge=8, le=72)
    payload: Optional[str] = None  # For invisible watermarks

class GenerateRequest(BaseModel):
    provider: Literal["replicate", "huggingface", "openai", "local"]
    model: str
    input: Dict[str, Any]
    watermark: Optional[WatermarkConfig] = None
    include_c2pa: bool = True
    redact_prompt: bool = False  # If true, store hash instead of full prompt

class GenerateResponse(BaseModel):
    audit_id: str
    status: str
    output_url: Optional[str] = None
    message: Optional[str] = None

# Audit schemas
class AuditRecord(BaseModel):
    audit_id: str
    token_name: str
    provider: str
    model: str
    prompt: Optional[str]
    status: str
    output_url: Optional[str]
    watermark_config: Optional[Dict[str, Any]]
    created_at: datetime
    completed_at: Optional[datetime]
    processing_time_ms: Optional[int]

    class Config:
        from_attributes = True

# Token schemas
class TokenCreate(BaseModel):
    name: str
    tier: Literal["free", "pro", "enterprise"] = "free"

class TokenResponse(BaseModel):
    token: str
    name: str
    tier: str
    rate_limit: int
    created_at: datetime

    class Config:
        from_attributes = True
