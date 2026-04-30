#!/bin/bash
# setup.sh - Automated setup for macOS/Linux
# Run: chmod +x setup.sh && ./setup.sh

set -e

echo "================================"
echo "  Digit Recognizer Setup"
echo "================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check Python
echo "📍 Checking Python version..."
python3 --version

# Create venv
echo "📍 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}ℹ Virtual environment already exists${NC}"
fi

# Activate venv
echo "📍 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📍 Installing dependencies..."
pip install --upgrade pip > /dev/null
pip install -r requirements.txt > /dev/null
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Train model
echo "📍 Checking for trained model..."
if [ ! -f "model/model.h5" ]; then
    echo "📍 Training model (this may take 2-5 minutes)..."
    cd model
    python train.py
    cd ..
    echo -e "${GREEN}✓ Model trained${NC}"
else
    echo -e "${YELLOW}ℹ Model already exists${NC}"
fi

echo ""
echo "================================"
echo -e "${GREEN}✓ Setup complete!${NC}"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Activate environment: source venv/bin/activate"
echo "2. Run server: python -m uvicorn backend.main:app --reload"
echo "3. Open browser: http://localhost:8000/static/"
echo ""
