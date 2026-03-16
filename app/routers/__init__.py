=== END FILE ===

=== FILE: app/routers/generate.py ===
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from datetime import datetime
import httpx
import uuid
import hashlib

from app.database import get_db
from app.models import AuditLog, APIToken
from app.schemas import GenerateRequest, GenerateResponse
from app.auth import get_current_token
from app.providers import call_provider
from app.watermark import apply_watermark
from app.c2pa import generate_c2pa_manifest

router = APIRouter()

@router.post("/generate", response_model=GenerateResponse)
async def generate_media(
    request: GenerateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    token: APIToken = Depends(get_current_token)
):
    """
    Generate media with compliance wrapper (watermark + C2PA + audit trail)
    """
    # Create audit record
    audit_id = str(uuid.uuid4())
    prompt_hash = hashlib.sha256(str(request.input.get("prompt", "")).encode()).hexdigest()
    
    audit_log = AuditLog(
        audit_id=audit_id,
        token_id=token.id,
        provider=request.provider,
        model=request.model,
        prompt=None if request.redact_prompt else request.input.get("prompt"),
        prompt_hash=prompt_hash,
        input_params=request.input,
        watermark_config=request.watermark.model_dump() if request.watermark else None,
        status="pending",
        created_at=datetime.now()
    )
    db.add(audit_log)
    db.commit()
    
    # Process in background
    background_tasks.add_task(
        process_generation,
        audit_id=audit_id,
        request=request,
        db_url=db.bind.url
    )
    
    # Update token last_used_at
    token.last_used_at = datetime.now()
    db.commit()
    
    return GenerateResponse(
        audit_id=audit_id,
        status="processing",
        message="Generation started. Check /api/v1/audit/{audit_id} for status."
    )

async def process_generation(audit_id: str, request: GenerateRequest, db_url: str):
    """Background task to process the generation"""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    
    # Create new DB session for background task
    engine = create_engine(str(db_url))
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        start_time = datetime.now()
        
        # Update status
        audit_log = db.query(AuditLog).filter(AuditLog.audit_id == audit_id).first()
        audit_log.status = "processing"
        db.commit()
        
        # Call provider
        output_url = await call_provider(request.provider, request.model, request.input)
        
        # Download and apply watermark
        if request.watermark and request.watermark.type != "none":
            output_url = await apply_watermark(output_url, request.watermark)
        
        # Generate C2PA manifest
        c2pa_manifest = None
        if request.include_c2pa:
            c2pa_manifest = generate_c2pa_manifest(
                model=request.model,
                prompt=request.input.get("prompt"),
                output_url=output_url
            )
        
        # Update audit log
        processing_time = int((datetime.now() - start_time).total_seconds() * 1000)
        audit_log.status = "completed"
        audit_log.output_url = output_url
        audit_log.c2pa_manifest = c2pa_manifest
        audit_log.completed_at = datetime.now()
        audit_log.processing_time_ms = processing_time
        db.commit()
        
    except Exception as e:
        # Log error
        audit_log = db.query(AuditLog).filter(AuditLog.audit_id == audit_id).first()
        audit_log.status = "failed"
        audit_log.error_message = str(e)
        audit_log.completed_at = datetime.now()
        db.commit()
    finally:
        db.close()
