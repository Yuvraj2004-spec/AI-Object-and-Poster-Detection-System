# 🚀 Deployment Guide - AI Object Detection System

## Table of Contents
1. [Local Production Deployment](#local-production)
2. [Docker Deployment](#docker-deployment)
3. [Cloud Deployment (AWS/Azure/GCP)](#cloud-deployment)
4. [Vercel/Netlify (Frontend)](#vercel-deployment)
5. [Railway/Render (Full Stack)](#railway-render)

---

## 🏠 Local Production Deployment

### Prerequisites
- Python 3.8+
- Node.js 16+
- 4GB RAM minimum

### Backend Setup
```bash
cd AI_Detection_System

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Download models
python scripts/download_models.py

# Set production environment
set DEBUG=False  # Windows
# export DEBUG=False  # Linux/Mac

# Run with Gunicorn (production server)
pip install gunicorn
gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Frontend Setup
```bash
cd futuristic-ui

# Install dependencies
npm install

# Build for production
npm run build

# Preview production build
npm run preview

# Or serve with nginx/apache
```

### Using PM2 (Process Manager)
```bash
# Install PM2
npm install -g pm2

# Start backend
pm2 start "gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000" --name detection-backend

# Start frontend (after build)
cd futuristic-ui/dist
pm2 serve . 8080 --name detection-frontend

# Save PM2 config
pm2 save
pm2 startup  # Enable on system boot

# Monitor
pm2 monit
```

---

## 🐳 Docker Deployment

### Option 1: Docker Compose (Recommended)

```bash
# Clone/navigate to project
cd "c:\Users\yuvra\OneDrive\Desktop\New folder (2)"

# Build and start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Option 2: Docker Manual

**Backend:**
```bash
# Build backend image
docker build -t ai-detection-backend .

# Run backend container
docker run -d \
  --name detection-backend \
  -p 8000:8000 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/outputs:/app/outputs \
  ai-detection-backend
```

**Frontend:**
```bash
cd futuristic-ui

# Create Dockerfile for frontend
cat > Dockerfile << 'EOF'
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
EOF

# Build frontend image
docker build -t ai-detection-frontend .

# Run frontend container
docker run -d \
  --name detection-frontend \
  -p 8080:80 \
  ai-detection-frontend
```

### Docker Optimization
```bash
# Multi-stage build for smaller images
# Use .dockerignore to exclude unnecessary files
# Enable BuildKit for faster builds
DOCKER_BUILDKIT=1 docker build -t ai-detection .
```

---

## ☁️ Cloud Deployment

### AWS EC2 Deployment

**1. Launch EC2 Instance:**
- Choose Ubuntu 22.04 LTS
- Instance type: t3.medium (or t3.large for GPU)
- Security Group: Allow ports 22, 80, 443, 8000, 8080

**2. Connect and Setup:**
```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone your project
git clone your-repo-url
cd your-project

# Deploy with Docker Compose
docker-compose up -d
```

**3. Setup Nginx Reverse Proxy:**
```bash
sudo apt install nginx -y

# Create nginx config
sudo nano /etc/nginx/sites-available/detection

# Add this configuration:
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# Enable site
sudo ln -s /etc/nginx/sites-available/detection /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

**4. SSL Certificate (Let's Encrypt):**
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

### AWS ECS (Container Service)

1. Create ECR repositories
2. Push Docker images
3. Create ECS cluster
4. Define task definitions
5. Create service with load balancer

### Azure App Service

```bash
# Install Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Login
az login

# Create resource group
az group create --name ai-detection-rg --location eastus

# Deploy backend
az webapp create --resource-group ai-detection-rg \
  --plan ai-detection-plan \
  --name ai-detection-backend \
  --runtime "PYTHON:3.9"

# Deploy frontend
az staticwebapp create --name ai-detection-frontend \
  --resource-group ai-detection-rg
```

### Google Cloud Platform

```bash
# Install gcloud CLI
# https://cloud.google.com/sdk/docs/install

# Initialize
gcloud init

# Deploy to Cloud Run
gcloud run deploy detection-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

---

## 🌐 Vercel/Netlify (Frontend Only)

### Vercel Deployment

```bash
# Install Vercel CLI
npm install -g vercel

# Navigate to frontend
cd futuristic-ui

# Deploy
vercel

# Production deployment
vercel --prod
```

**vercel.json:**
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "framework": "vite",
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "https://your-backend-url.com/:path*"
    }
  ]
}
```

### Netlify Deployment

```bash
# Install Netlify CLI
npm install -g netlify-cli

# Navigate to frontend
cd futuristic-ui

# Build
npm run build

# Deploy
netlify deploy --prod --dir=dist
```

**netlify.toml:**
```toml
[build]
  command = "npm run build"
  publish = "dist"

[[redirects]]
  from = "/api/*"
  to = "https://your-backend-url.com/:splat"
  status = 200
  force = true

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```

---

## 🚂 Railway/Render (Full Stack)

### Railway Deployment

1. **Connect GitHub:**
   - Go to railway.app
   - Connect your GitHub repository
   - Railway auto-detects Python and Node.js

2. **Backend Service:**
   - Add new service → Deploy from GitHub
   - Select your repo
   - Add environment variables:
     - `PORT=8000`
     - `PYTHON_VERSION=3.9`
   - Railway generates domain automatically

3. **Frontend Service:**
   - Add another service
   - Build command: `cd futuristic-ui && npm install && npm run build`
   - Start command: `cd futuristic-ui && npm run preview`
   - Update API URLs to backend Railway domain

### Render Deployment

**Backend (render.yaml):**
```yaml
services:
  - type: web
    name: detection-backend
    env: python
    buildCommand: "pip install -r requirements.txt && python scripts/download_models.py"
    startCommand: "uvicorn src.main:app --host 0.0.0.0 --port $PORT"
    envVars:
      - key: PYTHON_VERSION
        value: 3.9
```

**Frontend:**
1. Create new Static Site
2. Build command: `cd futuristic-ui && npm install && npm run build`
3. Publish directory: `futuristic-ui/dist`

---

## 🔒 Security Best Practices

### Environment Variables
Create `.env` file (never commit to git):
```env
# Backend
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://localhost:6379
API_KEY=your-api-key

# Frontend
VITE_API_URL=https://your-backend-url.com
VITE_ENV=production
```

### CORS Configuration
Update `AI_Detection_System/src/api/app.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Rate Limiting
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/detect/object")
@limiter.limit("10/minute")
async def detect_object(request: Request):
    # Your code
```

---

## 📊 Monitoring & Logging

### Setup Logging
```python
# In production
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

### Monitoring Tools
- **Frontend**: Vercel Analytics, Google Analytics
- **Backend**: Sentry, Datadog, New Relic
- **Infrastructure**: AWS CloudWatch, Azure Monitor

---

## 🚀 Quick Deployment Commands

### Option 1: Docker (Fastest)
```bash
docker-compose up -d
# Access: http://localhost:8080
```

### Option 2: Local Production
```bash
# Terminal 1 - Backend
cd AI_Detection_System
gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000

# Terminal 2 - Frontend
cd futuristic-ui
npm run build && npm run preview
```

### Option 3: Cloud (Railway)
```bash
# Push to GitHub
git add .
git commit -m "Production ready"
git push origin main

# Deploy on Railway dashboard
# Auto-deploys on push
```

---

## 🧪 Pre-Deployment Checklist

- [ ] All tests passing
- [ ] Environment variables configured
- [ ] CORS settings updated
- [ ] API endpoints tested
- [ ] Frontend build working
- [ ] Models downloaded
- [ ] Database migrations (if any)
- [ ] SSL certificate configured
- [ ] Monitoring setup
- [ ] Backup strategy in place
- [ ] Documentation updated
- [ ] Domain/DNS configured

---

## 🆘 Troubleshooting

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Docker Issues
```bash
# Clean rebuild
docker-compose down -v
docker system prune -a
docker-compose up -d --build
```

### Memory Issues
```bash
# Increase Docker memory limit
# Docker Desktop → Settings → Resources → Memory

# Or use lighter model
# Change yolov8n.pt to yolov8n.pt (already smallest)
```

---

## 📞 Support

For deployment help:
1. Check logs: `docker-compose logs -f`
2. Review this guide
3. Check GitHub issues
4. Contact: your-email@example.com

---

**Last Updated**: December 5, 2025
