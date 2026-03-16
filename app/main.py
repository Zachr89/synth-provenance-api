from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.config import settings
from app.database import engine, Base
from app.routers import generate, audit, tokens, admin
from app.middleware import RateLimitMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create tables
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown: cleanup if needed

app = FastAPI(
    title="Synth Provenance API",
    description="Compliance-first proxy for AI-generated media with C2PA watermarking and audit trails",
    version="0.1.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting middleware
app.add_middleware(RateLimitMiddleware)

# Include routers
app.include_router(generate.router, prefix="/api/v1", tags=["generate"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])
app.include_router(tokens.router, prefix="/api/v1/tokens", tags=["tokens"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])

@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Synth Provenance API</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; 
                   max-width: 800px; margin: 50px auto; padding: 20px; line-height: 1.6; }
            h1 { color: #333; }
            .endpoint { background: #f5f5f5; padding: 15px; margin: 10px 0; border-radius: 5px; }
            .method { display: inline-block; padding: 2px 8px; border-radius: 3px; 
                     font-weight: bold; color: white; font-size: 12px; }
            .post { background: #49cc90; }
            .get { background: #61affe; }
            code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
            a { color: #0066cc; text-decoration: none; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <h1>🔏 Synth Provenance API</h1>
        <p>Compliance-first proxy for AI-generated media with C2PA watermarking and audit trails.</p>
        
        <h2>Quick Links</h2>
        <ul>
            <li><a href="/docs">📚 Interactive API Documentation (Swagger)</a></li>
            <li><a href="/redoc">📖 ReDoc Documentation</a></li>
            <li><a href="/admin">🎛️ Admin Dashboard</a></li>
        </ul>

        <h2>Key Endpoints</h2>
        
        <div class="endpoint">
            <span class="method post">POST</span>
            <strong>/api/v1/generate</strong><br>
            Generate media with compliance wrapper (watermarks + C2PA + audit trail)
        </div>

        <div class="endpoint">
            <span class="method get">GET</span>
            <strong>/api/v1/audit/{audit_id}</strong><br>
            Retrieve full audit record for a generation
        </div>

        <div class="endpoint">
            <span class="method get">GET</span>
            <strong>/api/v1/audit/export</strong><br>
            Export compliance reports (CSV format for legal teams)
        </div>

        <div class="endpoint">
            <span class="method post">POST</span>
            <strong>/api/v1/tokens</strong><br>
            Create API tokens (admin only)
        </div>

        <h2>Example Usage</h2>
        <pre><code>curl -X POST http://localhost:8000/api/v1/generate \\
  -H "Authorization: Bearer YOUR_TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "provider": "replicate",
    "model": "stability-ai/stable-cascade",
    "input": {"prompt": "futuristic cityscape"},
    "watermark": {
      "type": "visible",
      "text": "AI Generated",
      "position": "bottom-right"
    }
  }'</code></pre>

        <p><strong>Need a token?</strong> See <a href="/docs#/tokens/create_token_api_v1_tokens_post">token creation docs</a> or contact admin.</p>
    </body>
    </html>
    """

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "0.1.0"}
