from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
import csv
import io

from app.database import get_db
from app.models import AuditLog, APIToken
from app.schemas import AuditRecord
from app.auth import get_current_token

router = APIRouter()

@router.get("/{audit_id}", response_model=AuditRecord)
async def get_audit_record(
    audit_id: str,
    db: Session = Depends(get_db),
    token: APIToken = Depends(get_current_token)
):
    """Retrieve full audit record for a generation"""
    audit_log = db.query(AuditLog).filter(
        AuditLog.audit_id == audit_id,
        AuditLog.token_id == token.id
    ).first()
    
    if not audit_log:
        raise HTTPException(status_code=404, detail="Audit record not found")
    
    return AuditRecord(
        audit_id=audit_log.audit_id,
        token_name=token.name,
        provider=audit_log.provider,
        model=audit_log.model,
        prompt=audit_log.prompt,
        status=audit_log.status,
        output_url=audit_log.output_url,
        watermark_config=audit_log.watermark_config,
        created_at=audit_log.created_at,
        completed_at=audit_log.completed_at,
        processing_time_ms=audit_log.processing_time_ms
    )

@router.get("/", response_model=List[AuditRecord])
async def list_audit_records(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    token: APIToken = Depends(get_current_token)
):
    """List audit records for the authenticated token"""
    audit_logs = db.query(AuditLog).filter(
        AuditLog.token_id == token.id
    ).order_by(AuditLog.created_at.desc()).offset(skip).limit(limit).all()
    
    return [
        AuditRecord(
            audit_id=log.audit_id,
            token_name=token.name,
            provider=log.provider,
            model=log.model,
            prompt=log.prompt,
            status=log.status,
            output_url=log.output_url,
            watermark_config=log.watermark_config,
            created_at=log.created_at,
            completed_at=log.completed_at,
            processing_time_ms=log.processing_time_ms
        )
        for log in audit_logs
    ]

@router.get("/export/csv")
async def export_audit_csv(
    db: Session = Depends(get_db),
    token: APIToken = Depends(get_current_token)
):
    """Export compliance reports as CSV"""
    audit_logs = db.query(AuditLog).filter(
        AuditLog.token_id == token.id
    ).order_by(AuditLog.created_at.desc()).all()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        "Audit ID", "Provider", "Model", "Status", "Created At", 
        "Completed At", "Processing Time (ms)", "Output URL"
    ])
    
    # Rows
    for log in audit_logs:
        writer.writerow([
            log.audit_id,
            log.provider,
            log.model,
            log.status,
            log.created_at.isoformat(),
            log.completed_at.isoformat() if log.completed_at else "",
            log.processing_time_ms or "",
            log.output_url or ""
        ])
    
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=audit_export.csv"}
    )
