from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from collections import defaultdict
from datetime import datetime, timedelta
import time

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.request_counts = defaultdict(list)
        
    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health checks and docs
        if request.url.path in ["/health", "/docs", "/redoc", "/openapi.json", "/"]:
            return await call_next(request)
        
        # Get token from header
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            if request.url.path.startswith("/api/"):
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Missing or invalid Authorization header"}
                )
            return await call_next(request)
        
        token = auth_header.replace("Bearer ", "")
        
        # Simple in-memory rate limiting (use Redis in production)
        now = datetime.now()
        minute_ago = now - timedelta(minutes=1)
        
        # Clean old requests
        self.request_counts[token] = [
            req_time for req_time in self.request_counts[token]
            if req_time > minute_ago
        ]
        
        # Check rate limit (default to 100/min for unknown tokens)
        if len(self.request_counts[token]) >= 100:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please upgrade your tier or wait."}
            )
        
        # Record this request
        self.request_counts[token].append(now)
        
        return await call_next(request)
