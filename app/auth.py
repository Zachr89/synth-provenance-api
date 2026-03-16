from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import APIToken

security = HTTPBearer()

async def get_current_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> APIToken:
    """Validate API token and return the token object"""
    token_value = credentials.credentials
    
    token = db.query(APIToken).filter(
        APIToken.token == token_value,
        APIToken.is_active == True
    ).first()
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive API token"
        )
    
    return token
