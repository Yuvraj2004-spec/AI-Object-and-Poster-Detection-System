# 🌌 Complete Setup Guide for Objectverse AI Detection System

## 📋 Table of Contents
1. [System Requirements](#system-requirements)
2. [Backend Setup](#backend-setup)
3. [Frontend Setup](#frontend-setup)
4. [Running the System](#running-the-system)
5. [Troubleshooting](#troubleshooting)

---

## 1. System Requirements

### Minimum Requirements
- **OS**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **CPU**: Intel i5 or AMD Ryzen 5 (quad-core)
- **RAM**: 8GB minimum (16GB recommended)
- **GPU**: Not required but recommended for better performance
- **Storage**: 5GB free space
- **Internet**: Required for installation

### Software Requirements
- **Python**: 3.8, 3.9, 3.10, or 3.11
- **Node.js**: 18.0.0 or higher
- **npm**: 9.0.0 or higher
- **Modern Browser**: Chrome 100+, Edge 100+, Firefox 100+, or Safari 15+

---

## 2. Backend Setup

### Step 1: Install Python (if not installed)

#### Windows
1. Download from [python.org](https://www.python.org/downloads/)
2. Run installer
3. **✅ IMPORTANT**: Check "Add Python to PATH"
4. Verify installation:
```powershell
python --version
```

#### macOS
```bash
brew install python@3.11
```

#### Linux
```bash
sudo apt update
sudo apt install python3.11 python3-pip
```

### Step 2: Install Backend Dependencies

#### From Project Root:
```powershell
# Navigate to project root
cd "C:\Users\yuvra\OneDrive\Desktop\New folder (2)"

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Windows CMD:
.\venv\Scripts\activate.bat

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Download AI Models

```powershell
# Download YOLOv8 models
python scripts/download_models.py
```

This will download:
- `yolov8n.pt` (~6MB) - Nano model for fast detection
- Other required model files

### Step 4: Verify Backend Installation

```powershell
# Test detection system
cd AI_Detection_System
python test_backend.py
```

Expected output:
```
✅ Object detector loaded successfully!
✅ Poster detector loaded successfully!
✅ Backend tests passed!
```

---

## 3. Frontend Setup

### Step 1: Install Node.js (if not installed)

#### Windows
1. Download from [nodejs.org](https://nodejs.org/)
2. Run installer (LTS version recommended)
3. Verify installation:
```powershell
node --version
npm --version
```

#### macOS
```bash
brew install node
```

#### Linux
```bash
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs
```

### Step 2: Install Frontend Dependencies

```powershell
# Navigate to frontend folder
cd futuristic-ui

# Install dependencies (this may take 5-10 minutes)
npm install

# If you encounter errors, try:
npm install --legacy-peer-deps
```

### Step 3: Configure API Endpoint

The frontend is pre-configured to connect to `http://localhost:8000`.

If your backend runs on a different port, edit `futuristic-ui/vite.config.ts`:

```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:YOUR_PORT',  // Change this
      changeOrigin: true,
    }
  }
}
```

### Step 4: Verify Frontend Setup

```powershell
# Build test (optional)
npm run build

# Should complete without errors
```

---

## 4. Running the System

### Option A: Manual Start (Recommended for Development)

#### Terminal 1 - Backend Server:
```powershell
# From project root
cd "C:\Users\yuvra\OneDrive\Desktop\New folder (2)"

# Activate venv (if using)
.\venv\Scripts\Activate.ps1

# Start backend
python AI_Detection_System/src/main.py
```

**Expected Output:**
```
✅ Object detector loaded successfully!
✅ Poster detector loaded successfully!
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

#### Terminal 2 - Frontend Dev Server:
```powershell
# From project root
cd "C:\Users\yuvra\OneDrive\Desktop\New folder (2)\futuristic-ui"

# Start frontend
npm run dev
```

**Expected Output:**
```
VITE v5.0.0  ready in 1234 ms

➜  Local:   http://localhost:3000/
➜  Network: use --host to expose
➜  press h + enter to show help
```

#### Open Browser:
1. Navigate to `http://localhost:3000`
2. You should see the cinematic entry sequence
3. After 5 seconds, the main interface loads

### Option B: Production Build

#### Build Frontend:
```powershell
cd futuristic-ui
npm run build
npm run preview
```

#### Serve with Backend:
```powershell
# Update backend to serve static files
# (Requires configuration - see advanced setup)
```

---

## 5. Using the System

### 1. Camera Detection
1. Click **"Start Camera"** button
2. Allow camera permissions when prompted
3. Position object in view
4. Click **"ANALYZE"** button
5. View detection results in right panel

### 2. Image Upload
1. Click **"Upload Image"** button
2. Select image file (JPG, PNG, etc.)
3. System automatically analyzes
4. Results appear as holographic cards

### 3. Interpreting Results

Each detected object shows:
- **Name**: Object classification
- **Confidence**: Detection accuracy (%)
- **Color**: Dominant color with RGB values
- **Brand**: Detected brand (if applicable)
- **Material**: Inferred material composition
- **Shape**: Geometric characteristics

---

## 6. Troubleshooting

### Backend Issues

#### Error: "Module not found: ultralytics"
**Solution:**
```powershell
pip install ultralytics opencv-python-headless
```

#### Error: "Model file not found"
**Solution:**
```powershell
python scripts/download_models.py
```

#### Error: "Address already in use (port 8000)"
**Solution:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID with actual number)
taskkill /PID <PID> /F

# Or change port in src/main.py
```

### Frontend Issues

#### Error: "Cannot find module 'react'"
**Solution:**
```powershell
cd futuristic-ui
rm -rf node_modules package-lock.json
npm install
```

#### Error: "CORS policy blocked"
**Solution:**
1. Ensure backend is running
2. Check `vite.config.ts` proxy settings
3. Try clearing browser cache

#### Slow 3D Performance
**Solutions:**
- Close other GPU-intensive applications
- Use Chrome or Edge for best WebGL performance
- Reduce particle count in code
- Try on a different device

#### Camera not working
**Solutions:**
- Check browser permissions (camera access)
- Ensure HTTPS or localhost
- Try different browser
- Check if another app is using camera

### Installation Issues

#### Python PATH not set (Windows)
**Solution:**
1. Search "Environment Variables" in Windows
2. Edit System Variables
3. Add Python installation folder to PATH
4. Restart terminal

#### npm install fails
**Solution:**
```powershell
# Clear npm cache
npm cache clean --force

# Try with legacy peer deps
npm install --legacy-peer-deps

# Or use yarn instead
npm install -g yarn
yarn install
```

---

## 7. Advanced Configuration

### Custom Model Training

See `DETECTION_ACCURACY_GUIDE.md` for:
- Training custom models
- Fine-tuning detection
- Adding new object categories

### Docker Deployment

```bash
# Build and run with Docker
docker-compose up -d
```

### Environment Variables

Create `.env` file:
```env
# Backend
BACKEND_PORT=8000
MODEL_PATH=./models
LOG_LEVEL=INFO

# Frontend
VITE_API_URL=http://localhost:8000
```

---

## 8. Performance Optimization

### Backend
- Use GPU if available (CUDA-enabled PyTorch)
- Adjust `confidence_threshold` in detector settings
- Enable model caching
- Use optimized YOLO models

### Frontend
- Build for production (`npm run build`)
- Enable compression
- Reduce particle count for low-end devices
- Use browser caching

---

## 9. Getting Help

### Resources
- 📖 **README.md** - Project overview
- 📊 **DATASET_README.md** - Dataset documentation
- 🎯 **DETECTION_ACCURACY_GUIDE.md** - Accuracy tips
- 🐛 **GitHub Issues** - Report bugs

### Common Commands Reference

```powershell
# Backend
python AI_Detection_System/src/main.py              # Start server
python test_backend.py                              # Run tests
pip install -r requirements.txt                     # Install deps

# Frontend
npm run dev                                         # Dev server
npm run build                                       # Production build
npm run preview                                     # Preview build

# Both
docker-compose up                                   # Start with Docker
```

---

## ✅ Verification Checklist

Before considering setup complete:

- [ ] Python 3.8+ installed and in PATH
- [ ] Node.js 18+ installed
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] YOLO models downloaded (`yolov8n.pt` exists)
- [ ] Frontend dependencies installed (`npm install` successful)
- [ ] Backend starts without errors (port 8000)
- [ ] Frontend dev server starts (port 3000)
- [ ] Can access UI at http://localhost:3000
- [ ] Entry sequence animation plays
- [ ] Main interface loads correctly
- [ ] Camera permission works (or image upload)
- [ ] Detection produces results
- [ ] Results display with color/brand/material info

---

## 🎉 Success!

If all checks pass, your system is ready!

Next steps:
1. Test with various objects
2. Explore different detection modes
3. Check accuracy against real objects
4. Review `DETECTION_ACCURACY_GUIDE.md` for optimization tips

**Enjoy the Objectverse!** 🚀

---

**Last Updated**: November 5, 2025  
**Version**: 1.0.0
