# Coolify Deployment Guide

## Quick Deploy to Coolify

### 1. Push to Git Repository

First, push your code to GitHub, GitLab, or any Git provider:

```bash
git init
git add .
git commit -m "Initial commit - FastAPI RenLife website"
git branch -M main
git remote add origin <your-git-repo-url>
git push -u origin main
```

### 2. Create New Application in Coolify

1. Log in to your Coolify dashboard
2. Click **"+ New Resource"** → **"Application"**
3. Select your Git repository
4. Choose the branch (e.g., `main`)

### 3. Configure Build Settings

Coolify will auto-detect the Dockerfile. Configure these settings:

**Build Pack:** `Dockerfile`

Coolify will automatically assign an available port via the `PORT` environment variable.

### 4. Environment Variables

Coolify automatically sets:
- **PORT**: Dynamic port assignment (managed by Coolify)

### 5. Persistent Storage (Important!)

To persist the SQLite database across deployments:

**Volume Mount:**
- **Host Path:** `/var/lib/coolify/data/<your-app-id>/leads`
- **Container Path:** `/app/data`

Then update `main.py` to use `/app/data/leads.db` instead of `leads.db`

### 6. Deploy

Click **"Deploy"** and wait for the build to complete.

### 7. Custom Domain (Optional)

1. Go to **Domains** tab
2. Add your custom domain
3. Enable **SSL/TLS** (automatic with Let's Encrypt)

## Local Docker Testing

Test the Docker image locally before deploying:

```bash
# Build the image
docker build -t renlife-fastapi .

# Run the container (port 8000 for local testing)
docker run -d -p 8000:8000 -e PORT=8000 --name renlife renlife-fastapi

# Test
curl http://localhost:8000/health

# Stop and remove
docker stop renlife
docker rm renlife
```

## Application Monitoring

The application includes a health check endpoint at `/health` that returns:
```json
{
  "status": "healthy",
  "timestamp": "2026-05-17T12:00:00"
}
```

Coolify can monitor this endpoint for application health.

## Updating Database Path

If you want to use persistent storage, modify `main.py`:

```python
# Change this line
DATABASE_PATH = Path(__file__).parent / "leads.db"

# To this
DATABASE_PATH = Path("/app/data/leads.db")
```

This ensures the database is stored in the mounted volume.

## Troubleshooting

- **Container won't start:** Check logs in Coolify dashboard
- **502 Error:** Verify PORT environment variable is set by Coolify
- **Database issues:** Verify volume mount is set up correctly
- **Memory issues:** Increase container memory limit in Coolify settings

## Production Considerations

✅ Dynamic port assignment via Coolify
✅ Slim Docker image for faster builds
✅ Health check endpoint available at `/health`
✅ Uvicorn production server
⚠️ Consider adding rate limiting for form submissions
⚠️ Set up database backups for leads.db
