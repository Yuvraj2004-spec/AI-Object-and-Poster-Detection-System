# 🚀 Quick Deployment - Choose Your Method

## ⚡ Fastest: Docker (Recommended)

### Windows
```bash
# Run as Administrator
deploy.bat
```

### Linux/Mac
```bash
chmod +x deploy.sh
sudo ./deploy.sh
```

**Access**: 
- Frontend: http://localhost:8080
- Backend: http://localhost:8000/docs

---

## 🌐 Cloud Platforms (5 minutes)

### Option 1: Railway (Easiest)
1. Go to [railway.app](https://railway.app)
2. Click "New Project" → "Deploy from GitHub"
3. Select your repository
4. Railway auto-detects and deploys both services
5. Done! Get your URLs from dashboard

### Option 2: Render
1. Push code to GitHub
2. Go to [render.com](https://render.com)
3. Click "New" → "Blueprint"
4. Connect repo (uses `render.yaml`)
5. Deploy automatically

### Option 3: Vercel (Frontend) + Render (Backend)

**Frontend (Vercel):**
```bash
cd futuristic-ui
npm install -g vercel
vercel --prod
```

**Backend (Render):**
1. Connect GitHub on render.com
2. Create "Web Service"
3. Select AI_Detection_System folder
4. Auto-deploys

---

## 🐳 Docker Commands

```bash
# Start everything
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down

# Restart
docker-compose restart

# Check status
docker-compose ps
```

---

## 💻 Local Production (No Docker)

### Backend
```bash
cd AI_Detection_System
pip install gunicorn
gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Frontend
```bash
cd futuristic-ui
npm install
npm run build
npm run preview
```

---

## 🔒 Add SSL (Linux)

```bash
# After deploying with domain
sudo ./setup-ssl.sh yourdomain.com
```

---

## 🆘 Troubleshooting

**Port already in use?**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux
sudo lsof -ti:8000 | xargs kill -9
```

**Docker not starting?**
- Ensure Docker Desktop is running
- Check if ports 8000, 8080 are free
- Try: `docker system prune -a`

**Build fails?**
- Check internet connection
- Ensure you have 4GB free space
- Update Docker to latest version

---

## 📊 Deployment Comparison

| Method | Setup Time | Cost | Difficulty | Best For |
|--------|-----------|------|------------|----------|
| Docker Local | 5 min | Free | Easy | Testing |
| Railway | 3 min | Free tier | Easiest | Production |
| Render | 5 min | Free tier | Easy | Production |
| AWS EC2 | 15 min | $5-50/mo | Medium | Scale |
| Vercel+Render | 7 min | Free tier | Easy | Split hosting |

---

## ✅ Post-Deployment Checklist

- [ ] Both servers accessible
- [ ] API docs loading (http://your-backend/docs)
- [ ] Image upload works
- [ ] Detection returning results
- [ ] Frontend connects to backend
- [ ] Check logs for errors
- [ ] Setup monitoring (optional)
- [ ] Configure SSL (for production)
- [ ] Setup backups (for data)

---

## 🎉 Done!

Your AI Detection System is deployed!

**Next steps:**
1. Test image detection
2. Monitor performance
3. Share your URLs
4. Add custom domain (optional)

**Need help?** Check `DEPLOYMENT_GUIDE.md` for detailed instructions.
