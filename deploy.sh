#!/bin/bash
# Production Deployment Script for AI Detection System
# Run this on your production server

set -e  # Exit on error

echo "🚀 Starting AI Detection System Deployment..."

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
PROJECT_DIR=$(pwd)
BACKEND_DIR="$PROJECT_DIR/AI_Detection_System"
FRONTEND_DIR="$PROJECT_DIR/futuristic-ui"

echo -e "${YELLOW}Step 1: Checking Prerequisites...${NC}"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Docker not found. Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    echo -e "${GREEN}✓ Docker installed${NC}"
else
    echo -e "${GREEN}✓ Docker found${NC}"
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "Docker Compose not found. Installing..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    echo -e "${GREEN}✓ Docker Compose installed${NC}"
else
    echo -e "${GREEN}✓ Docker Compose found${NC}"
fi

echo -e "${YELLOW}Step 2: Setting up environment...${NC}"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << EOF
# Backend Configuration
DEBUG=false
HOST=0.0.0.0
PORT=8000
SECRET_KEY=$(openssl rand -hex 32)

# Frontend Configuration
VITE_API_URL=http://localhost:8000

# Optional: Redis
REDIS_URL=redis://redis:6379

# Optional: Database
DATABASE_URL=postgresql://detection_user:detection_password@postgres:5432/detection_system
EOF
    echo -e "${GREEN}✓ .env file created${NC}"
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi

echo -e "${YELLOW}Step 3: Building Docker images...${NC}"
docker-compose build
echo -e "${GREEN}✓ Images built${NC}"

echo -e "${YELLOW}Step 4: Starting services...${NC}"
docker-compose up -d
echo -e "${GREEN}✓ Services started${NC}"

echo -e "${YELLOW}Step 5: Waiting for services to be ready...${NC}"
sleep 10

# Check if backend is running
if curl -f http://localhost:8000/health &> /dev/null; then
    echo -e "${GREEN}✓ Backend is running${NC}"
else
    echo "⚠️ Backend might not be ready yet. Check logs with: docker-compose logs detection-app"
fi

echo -e "${YELLOW}Step 6: Deployment Summary${NC}"
echo "=================================="
echo -e "Frontend: ${GREEN}http://localhost:8080${NC}"
echo -e "Backend:  ${GREEN}http://localhost:8000${NC}"
echo -e "API Docs: ${GREEN}http://localhost:8000/docs${NC}"
echo "=================================="

echo ""
echo "🎉 Deployment complete!"
echo ""
echo "Useful commands:"
echo "  View logs:     docker-compose logs -f"
echo "  Stop services: docker-compose down"
echo "  Restart:       docker-compose restart"
echo "  Status:        docker-compose ps"
echo ""
echo "To setup SSL with Let's Encrypt, run: sudo ./setup-ssl.sh your-domain.com"
