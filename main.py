from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
import sqlite3
from datetime import datetime
import re
from pathlib import Path

app = FastAPI(title="RenLife AI CRM")
templates = Jinja2Templates(directory="templates")

# Initialize SQLite database
DB_PATH = "leads.db"

def init_db():
    """Initialize SQLite database with leads table"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            company TEXT,
            business_type TEXT,
            message TEXT,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

def is_work_email(email: str) -> bool:
    """Validate that email is not from common free email providers"""
    email = email.lower().strip()
    
    # List of common free email providers to block
    blocked_domains = [
        'gmail.com', 'yahoo.com', 'yahoo.co.in', 'hotmail.com', 
        'outlook.com', 'live.com', 'aol.com', 'icloud.com',
        'mail.com', 'protonmail.com', 'zoho.com', 'yandex.com',
        'gmx.com', 'inbox.com', 'rediffmail.com'
    ]
    
    # Extract domain from email
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        return False
    
    domain = email.split('@')[1]
    
    # Check if domain is in blocked list
    if domain in blocked_domains:
        return False
    
    return True


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main page"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/RenLife-free-aiforms", response_class=HTMLResponse)
async def free_forms_page(request: Request):
    """Serve the free custom form builder page"""
    return templates.TemplateResponse("forms.html", {"request": request})


@app.get("/ai-for-hr", response_class=HTMLResponse)
async def ai_for_hr_page(request: Request):
    """Serve the AI HR Resume Parser product page"""
    return templates.TemplateResponse("ai-for-hr.html", {"request": request})


@app.get("/taskmanager", response_class=HTMLResponse)
async def taskmanager_page(request: Request):
    """Serve the TaskManager (Task Manager) Google Ads landing page"""
    return templates.TemplateResponse("taskmanager.html", {"request": request})


@app.post("/taskmanager/submit")
async def taskmanager_submit(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(None),
    company: str = Form(None),
    business_type: str = Form(None),
    message: str = Form(...)
):
    """Handle TaskManager 60-day free trial sign-up form submissions.

    Validates a work email, stores the lead in the shared SQLite leads table,
    and signals the frontend to fire a Google Ads conversion event.
    """
    if not is_work_email(email):
        raise HTTPException(
            status_code=400,
            detail="Please use your work email address. Gmail, Yahoo, and other free email providers are not accepted."
        )

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO leads (name, email, phone, company, business_type, message)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, email, phone, company, business_type, message))
        conn.commit()
        lead_id = cursor.lastrowid
        conn.close()

        return JSONResponse({
            "success": True,
            "message": "Thank you! We'll set up your 60-day free trial within 24 hours.",
            "lead_id": lead_id,
            "trigger_conversion": True
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving form: {str(e)}")


@app.post("/submit-form")
async def submit_form(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(None),
    company: str = Form(None),
    business_type: str = Form(None),
    message: str = Form(...)
):
    """Handle form submission"""
    
    # Validate work email
    if not is_work_email(email):
        raise HTTPException(
            status_code=400, 
            detail="Please use your work email address. Gmail, Yahoo, and other free email providers are not accepted."
        )
    
    # Store in SQLite database
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO leads (name, email, phone, company, business_type, message)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, email, phone, company, business_type, message))
        conn.commit()
        lead_id = cursor.lastrowid
        conn.close()
        
        # Trigger Google Ads conversion tracking
        return JSONResponse({
            "success": True,
            "message": "Thank you! We'll get back to you shortly.",
            "lead_id": lead_id,
            "trigger_conversion": True
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving form: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


@app.get("/leads", response_class=HTMLResponse)
async def view_leads():
    """View all leads in a table format"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, email, phone, company, business_type, message, submitted_at
            FROM leads
            ORDER BY submitted_at DESC
        """)
        
        rows = cursor.fetchall()
        leads = [dict(row) for row in rows]
        conn.close()
        
        # Create HTML table
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>RenLife AI - Leads</title>
            <style>
                * {
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }
                body {
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 40px 20px;
                    min-height: 100vh;
                }
                .container {
                    max-width: 1400px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 20px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    overflow: hidden;
                }
                .header {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px 40px;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }
                .header h1 {
                    font-size: 32px;
                    font-weight: 700;
                }
                .stats {
                    display: flex;
                    gap: 30px;
                }
                .stat {
                    text-align: center;
                }
                .stat-number {
                    font-size: 36px;
                    font-weight: 700;
                }
                .stat-label {
                    font-size: 14px;
                    opacity: 0.9;
                    margin-top: 5px;
                }
                .table-wrapper {
                    overflow-x: auto;
                    padding: 40px;
                }
                table {
                    width: 100%;
                    border-collapse: collapse;
                }
                th {
                    background: #f8f9fa;
                    padding: 15px;
                    text-align: left;
                    font-weight: 600;
                    color: #495057;
                    border-bottom: 2px solid #dee2e6;
                    position: sticky;
                    top: 0;
                }
                td {
                    padding: 15px;
                    border-bottom: 1px solid #e9ecef;
                    color: #212529;
                }
                tr:hover {
                    background: #f8f9fa;
                }
                .email {
                    color: #667eea;
                    font-weight: 500;
                }
                .date {
                    color: #6c757d;
                    font-size: 14px;
                }
                .message {
                    max-width: 300px;
                    overflow: hidden;
                    text-overflow: ellipsis;
                    white-space: nowrap;
                }
                .no-leads {
                    text-align: center;
                    padding: 60px 20px;
                    color: #6c757d;
                }
                .no-leads h2 {
                    font-size: 24px;
                    margin-bottom: 10px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚀 RenLife AI - Leads Dashboard</h1>
                    <div class="stats">
                        <div class="stat">
                            <div class="stat-number">""" + str(len(leads)) + """</div>
                            <div class="stat-label">Total Leads</div>
                        </div>
                    </div>
                </div>
                <div class="table-wrapper">
        """
        
        if leads:
            html_content += """
                    <table>
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>Name</th>
                                <th>Email</th>
                                <th>Phone</th>
                                <th>Company</th>
                                <th>Business Type</th>
                                <th>Message</th>
                                <th>Submitted</th>
                            </tr>
                        </thead>
                        <tbody>
            """
            
            for lead in leads:
                html_content += f"""
                            <tr>
                                <td>{lead['id']}</td>
                                <td><strong>{lead['name']}</strong></td>
                                <td class="email">{lead['email']}</td>
                                <td>{lead['phone'] or '-'}</td>
                                <td>{lead['company'] or '-'}</td>
                                <td>{lead['business_type'] or '-'}</td>
                                <td class="message">{lead['message']}</td>
                                <td class="date">{lead['submitted_at']}</td>
                            </tr>
                """
            
            html_content += """
                        </tbody>
                    </table>
            """
        else:
            html_content += """
                    <div class="no-leads">
                        <h2>No leads yet</h2>
                        <p>Form submissions will appear here.</p>
                    </div>
            """
        
        html_content += """
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_content
    
    except Exception as e:
        return f"<h1>Error loading leads</h1><p>{str(e)}</p>"


@app.get("/aireceptionist", response_class=HTMLResponse)
async def aireceptionist_page(request: Request):
    return templates.TemplateResponse("aireceptionist.html", {"request": request})

@app.post("/aireceptionist/submit", response_class=JSONResponse)
async def aireceptionist_submit(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(None),
    company: str = Form(None),
    business_type: str = Form(None),
    message: str = Form(...)
):
    if not is_work_email(email):
        raise HTTPException(
            status_code=400,
            detail="Please use your work email. Free providers are not accepted."
        )
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO leads (name, email, phone, company, business_type, message) VALUES (?,?,?,?,?,?)",
            (name, email, phone, company, business_type, message)
        )
        conn.commit()
        lead_id = cursor.lastrowid
        conn.close()
        return JSONResponse({
            "success": True,
            "message": "Thank you! We'll set up your 60-day free trial within 24 hours.",
            "lead_id": lead_id,
            "trigger_conversion": True
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving form: {str(e)}")

@app.get("/website-and-store", response_class=HTMLResponse)
async def website_and_store_page(request: Request):
    return templates.TemplateResponse("website-and-store.html", {"request": request})


@app.post("/website-and-store/submit", response_class=JSONResponse)
async def website_and_store_submit(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(None),
    company: str = Form(None),
    business_type: str = Form(None),
    message: str = Form(None)
):
    """Handle website & store quote requests: validate work email, store the
    lead in the shared SQLite table, and signal the frontend to fire the
    Google Ads conversion event."""
    if not is_work_email(email):
        raise HTTPException(
            status_code=400,
            detail="Please use your work email. Gmail, Yahoo, and other free email providers are not accepted."
        )
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO leads (name, email, phone, company, business_type, message) VALUES (?,?,?,?,?,?)",
            (name, email, phone, company, business_type, message)
        )
        conn.commit()
        lead_id = cursor.lastrowid
        conn.close()
        return JSONResponse({
            "success": True,
            "message": "Thank you! We'll get back to you within 2 hours with a clear plan.",
            "lead_id": lead_id,
            "trigger_conversion": True
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving form: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
