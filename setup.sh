#!/bin/bash

echo ""
echo "========================================"
echo "  OBJECTVERSE - Quick Setup Script"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python not found!"
    echo "Please install Python 3.8+ from https://www.python.org/downloads/"
    exit 1
fi

echo "[OK] Python found"
python3 --version

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "[ERROR] Node.js not found!"
    echo "Please install Node.js 18+ from https://nodejs.org/"
    exit 1
fi

echo "[OK] Node.js found"
node --version

echo ""
echo "========================================"
echo "  Step 1: Backend Setup"
echo "========================================"
echo ""

# Install backend dependencies
echo "Installing backend dependencies..."
pip3 install --upgrade pip
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install backend dependencies"
    exit 1
fi

echo "[OK] Backend dependencies installed"

# Download models
echo ""
echo "Downloading AI models..."
python3 scripts/download_models.py
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to download models"
    exit 1
fi

echo "[OK] Models downloaded"

echo ""
echo "========================================"
echo "  Step 2: Frontend Setup"
echo "========================================"
echo ""

# Install frontend dependencies
cd futuristic-ui
echo "Installing frontend dependencies (this may take a few minutes)..."
npm install
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install frontend dependencies"
    echo "Trying with --legacy-peer-deps..."
    npm install --legacy-peer-deps
    if [ $? -ne 0 ]; then
        echo "[ERROR] Frontend installation failed"
        cd ..
        exit 1
    fi
fi

echo "[OK] Frontend dependencies installed"
cd ..

echo ""
echo "========================================"
echo "  Setup Complete!"
echo "========================================"
echo ""
echo "To start the system:"
echo ""
echo "  1. Backend (Terminal 1):"
echo "     python3 AI_Detection_System/src/main.py"
echo ""
echo "  2. Frontend (Terminal 2):"
echo "     cd futuristic-ui"
echo "     npm run dev"
echo ""
echo "  3. Open browser:"
echo "     http://localhost:3000"
echo ""
echo "Press Enter to start the backend server now..."
read

echo ""
echo "Starting backend server..."
python3 AI_Detection_System/src/main.py
