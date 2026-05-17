# RenLife AI CRM Website - FastAPI Backend

This is a FastAPI-powered version of the RenLife AI static website with a custom form that stores leads in SQLite database.

## Features

- ✅ FastAPI backend serving the website
- ✅ Custom contact form with work email validation
- ✅ SQLite database for storing leads  
- ✅ Google Ads conversion tracking on form submit
- ✅ Blocks personal email providers (Gmail, Yahoo, Hotmail, etc.)
- ✅ Same design and layout as the original static site

## Installation

1. Install Python dependencies:
```powershell
pip install -r requirements.txt
```

## Running the Application

### Development Mode:
```powershell
python main.py
```

### Production Mode with Uvicorn:
```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

The application will be available at: **http://localhost:8000**

## Database

The application automatically creates a SQLite database file `leads.db` with a `leads` table containing:
- id (auto-increment)
- name
- email (work email only)
- phone
- company
- business_type
- message
- submitted_at (timestamp)

## Form Validation

The form validates that:
- Email must be from a work domain (not Gmail, Yahoo, Hotmail, etc.)
- Name and Message fields are required
- Phone, Company, and Business Type are optional

Blocked email domains:
- gmail.com, yahoo.com, hotmail.com, outlook.com, live.com
- aol.com, icloud.com, mail.com, protonmail.com, zoho.com
- yandex.com, gmx.com, inbox.com, rediffmail.com

## API Endpoints

- `GET /` - Serves the main website
- `POST /submit-form` - Handles form submissions
- `GET /health` - Health check endpoint

## Google Ads Conversion Tracking

The form automatically triggers a Google Ads conversion event when successfully submitted. The conversion is sent to:
- Conversion ID: `AW-10790336991/s7DDCKiXuKkcEN_znZko`

## File Structure

```
static renlifeusa/
├── main.py              # FastAPI application
├── requirements.txt     # Python dependencies
├── leads.db            # SQLite database (auto-created)
├── templates/
│   └── index.html      # Main website template
└── README.md           # This file
```

## Notes

- All conversion tracking from CTA buttons has been removed
- Only the form submission triggers a Google Ads conversion
- Form data is stored locally in SQLite
- The original design and layout remain unchanged
