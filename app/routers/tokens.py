from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import secrets

from app.database import get_db
from app.models import APIToken
from app.schemas import TokenCreate, TokenResponse
from app.config import settings

router = APIRouter()

# Simple admin key check (in production, use proper auth)
ADMIN_KEY = "admin-key-change-this"

def verify_admin(admin_key: str):
    if admin_key != ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Invalid admin key")
    return True

@router.post("/", response_model=TokenResponse)
async def create_token(
    token_data: TokenCreate,
    admin_key: str,
    db: Session = Depends(get_db)
):
    """Create a new API token (admin only)"""
    verify_admin(admin_key)
    
    # Generate secure token
    token_value = f"sp_{secrets.token_urlsafe(32)}"
    
    # Determine rate limit based on tier
    rate_limits = {
        "free": settings.FREE_TIER_RATE_LIMIT,
        "pro": settings.PRO_TIER_RATE_LIMIT,
        "enterprise": 999999  # Effectively unlimited
    }
    
    api_token = APIToken(
        token=token_value,
        name=token_data.name,
        tier=token_data.tier,
        rate_limit=rate_limits[token_data.tier],
        is_active=True,
        created_at=datetime.now()
    )
    
    db.add(api_token)
    db.commit()
    db.refresh(api_token)
    
    return TokenResponse(
        token=api_token.token,
        name=api_token.name,
        tier=api_token.tier,
        rate_limit=api_token.rate_limit,
        created_at=api_token.created_at
    )

@router.get("/{token_value}", response_model=TokenResponse)
async def get_token_info(
    token_value: str,
    admin_key: str,
    db: Session = Depends(get_db)
):
    """Get token information (admin only)"""
    verify_admin(admin_key)
    
    token = db.query(APIToken).filter(APIToken.token == token_value).first()
    if not token:
        raise HTTPException(status_code=404, detail="Token not found")
    
    return TokenResponse(
        token=token.token,
        name=token.name,
        tier=token.tier,
        rate_limit=token.rate_limit,
        created_at=token.created_at
    )
