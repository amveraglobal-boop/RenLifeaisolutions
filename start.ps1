# Start the FastAPI server
Write-Host "Starting RenLife AI FastAPI server..." -ForegroundColor Green
Write-Host "Server will be available at: http://localhost:8000" -ForegroundColor Cyan
Write-Host ""

# Check if requirements are installed
Write-Host "Checking dependencies..." -ForegroundColor Yellow
$pipList = pip list 2>$null
if ($pipList -notmatch "fastapi") {
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
}

Write-Host ""
Write-Host "Starting server... Press Ctrl+C to stop" -ForegroundColor Green
Write-Host ""

# Start uvicorn
python main.py
