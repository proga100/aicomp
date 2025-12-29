#!/bin/bash
# Quick Start Script for AI Plugin Company

echo "=================================="
echo "AI Plugin Company - Quick Setup"
echo "=================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found"

# Check if config exists
if [ ! -f "config/config.yaml" ]; then
    echo ""
    echo "⚠️  Configuration file not found!"
    echo ""
    echo "Creating config.yaml from example..."
    cp config/config.example.yaml config/config.yaml

    echo ""
    echo "📝 IMPORTANT: Please edit config/config.yaml and add your API keys:"
    echo ""
    echo "   - Anthropic API Key (for Claude): https://console.anthropic.com/"
    echo "   OR"
    echo "   - OpenAI API Key (for GPT-4): https://platform.openai.com/api-keys"
    echo ""
    echo "After adding your API key, run this script again."
    echo ""
    exit 0
fi

echo "✓ Configuration found"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies (this may take a few minutes)..."
pip install -q -r requirements.txt

echo "✓ Dependencies installed"
echo ""
echo "=================================="
echo "🚀 Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Run market research:"
echo "   python scripts/run_market_research.py"
echo ""
echo "2. View results in dashboard:"
echo "   python dashboard/app.py"
echo "   Then open: http://localhost:5000"
echo ""
echo "📖 For detailed documentation, see:"
echo "   - SETUP_GUIDE.md"
echo "   - BUSINESS_PLAN.md"
echo ""
