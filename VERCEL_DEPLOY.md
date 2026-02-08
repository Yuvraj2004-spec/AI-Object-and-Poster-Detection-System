# Vercel Deployment Guide

## 🚀 Quick Deploy to Vercel

### Method 1: Using Vercel Dashboard (Easiest)

1. **Push to GitHub:**
   ```bash
   git add .
   git commit -m "Ready for Vercel deployment"
   git push origin main
   ```

2. **Deploy on Vercel:**
   - Go to [vercel.com](https://vercel.com)
   - Click "Add New" → "Project"
   - Import your GitHub repository
   - Vercel will auto-detect the Vite app
   - Click "Deploy"

3. **Configuration (Auto-detected):**
   - Framework: Vite
   - Root Directory: `futuristic-ui`
   - Build Command: `npm run build`
   - Output Directory: `dist`

### Method 2: Using Vercel CLI

```bash
# Install Vercel CLI
npm install -g vercel

# Navigate to frontend
cd futuristic-ui

# Login to Vercel
vercel login

# Deploy to preview
vercel

# Deploy to production
vercel --prod
```

## ⚙️ Configuration

Your project is already configured with `vercel.json` in the root directory.

## 🔧 Environment Variables

If you have a backend deployed separately, add these in Vercel Dashboard:

1. Go to your project on Vercel
2. Settings → Environment Variables
3. Add:
   - `VITE_API_URL` = Your backend URL (e.g., https://your-backend.railway.app)

## 📝 Important Notes

### Frontend Only on Vercel
- Vercel will host your frontend (React + Three.js app)
- Backend needs separate deployment (Railway, Render, or Vercel Serverless)

### Backend Options:
1. **Railway**: Deploy backend there (easiest)
2. **Render**: Free tier available
3. **Vercel Serverless**: Convert FastAPI to serverless functions

## 🎯 Complete Full-Stack Deployment

### Option A: Frontend (Vercel) + Backend (Railway)

**Step 1: Deploy Backend to Railway**
```bash
# Push to GitHub
git push origin main

# On railway.app:
1. New Project → Deploy from GitHub
2. Select your repo
3. Railway auto-detects Python
4. Set root directory: AI_Detection_System
5. Deploy
6. Copy the Railway URL
```

**Step 2: Deploy Frontend to Vercel**
```bash
cd futuristic-ui

# Update API URL if needed
# In .env or Vercel dashboard, set:
# VITE_API_URL=https://your-backend.railway.app

vercel --prod
```

### Option B: Both on Railway
```bash
# Railway can host both services
1. Deploy backend first
2. Deploy frontend separately
3. Configure environment variables
```

## ✅ Post-Deployment Checklist

- [ ] Frontend deployed successfully
- [ ] Can access Vercel URL
- [ ] 3D star field loading
- [ ] Update backend URL in code if needed
- [ ] Test image upload
- [ ] Test detection (if backend connected)
- [ ] Custom domain added (optional)
- [ ] SSL certificate active (automatic)

## 🔗 Custom Domain

1. Go to Vercel Dashboard
2. Select your project
3. Settings → Domains
4. Add your domain
5. Update DNS records as instructed

## 📊 Vercel Features You Get

✅ Automatic HTTPS/SSL  
✅ Global CDN  
✅ Auto-scaling  
✅ Preview deployments for PRs  
✅ Analytics  
✅ Edge network  
✅ Zero configuration  

## 🆘 Troubleshooting

**Build fails?**
- Check `package.json` in futuristic-ui
- Ensure all dependencies listed
- Check build logs in Vercel dashboard

**Blank page after deploy?**
- Check browser console for errors
- Verify all assets loaded
- Check Vercel function logs

**Can't connect to backend?**
- Update VITE_API_URL environment variable
- Check CORS settings in backend
- Ensure backend is deployed and running

## 🎉 You're Done!

Your frontend will be live at: `https://your-project.vercel.app`

For backend, use Railway or Render for easiest deployment!
