from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import AuditLog, APIToken

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    """Simple admin dashboard"""
    
    # Get stats
    total_generations = db.query(func.count(AuditLog.id)).scalar()
    completed = db.query(func.count(AuditLog.id)).filter(AuditLog.status == "completed").scalar()
    failed = db.query(func.count(AuditLog.id)).filter(AuditLog.status == "failed").scalar()
    processing = db.query(func.count(AuditLog.id)).filter(AuditLog.status == "processing").scalar()
    
    total_tokens = db.query(func.count(APIToken.id)).scalar()
    active_tokens = db.query(func.count(APIToken.id)).filter(APIToken.is_active == True).scalar()
    
    # Recent generations
    recent = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(10).all()
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Admin Dashboard - Synth Provenance</title>
        <style>
            body {{ 
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; 
                max-width: 1200px; 
                margin: 20px auto; 
                padding: 20px; 
                background: #f5f5f5;
            }}
            h1 {{ color: #333; }}
            .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 30px 0; }}
            .stat-card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .stat-value {{ font-size: 32px; font-weight: bold; color: #0066cc; }}
            .stat-label {{ color: #666; margin-top: 5px; }}
            table {{ width: 100%; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #eee; }}
            th {{ background: #f8f8f8; font-weight: 600; }}
            .status {{ display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; }}
            .status-completed {{ background: #d4edda; color: #155724; }}
            .status-failed {{ background: #f8d7da; color: #721c24; }}
            .status-processing {{ background: #fff3cd; color: #856404; }}
            .status-pending {{ background: #d1ecf1; color: #0c5460; }}
        </style>
    </head>
    <body>
        <h1>🎛️ Admin Dashboard</h1>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value">{total_generations}</div>
                <div class="stat-label">Total Generations</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{completed}</div>
                <div class="stat-label">Completed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{failed}</div>
                <div class="stat-label">Failed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{processing}</div>
                <div class="stat-label">Processing</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{active_tokens}/{total_tokens}</div>
                <div class="stat-label">Active API Tokens</div>
            </div>
        </div>

        <h2>Recent Generations</h2>
        <table>
            <thead>
                <tr>
                    <th>Audit ID</th>
                    <th>Provider</th>
                    <th>Model</th>
                    <th>Status</th>
                    <th>Created</th>
                    <th>Time (ms)</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for log in recent:
        status_class = f"status-{log.status}"
        created = log.created_at.strftime("%Y-%m-%d %H:%M")
        time_ms = log.processing_time_ms or "-"
        
        html += f"""
                <tr>
                    <td><code>{log.audit_id[:8]}...</code></td>
                    <td>{log.provider}</td>
                    <td>{log.model}</td>
                    <td><span class="status {status_class}">{log.status}</span></td>
                    <td>{created}</td>
                    <td>{time_ms}</td>
                </tr>
        """
    
    html += """
            </tbody>
        </table>
        
        <p style="margin-top: 30px; color: #666;">
            <a href="/docs">📚 API Docs</a> | 
            <a href="/">🏠 Home</a>
        </p>
    </body>
    </html>
    """
    
    return html
