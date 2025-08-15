#!/bin/bash

echo "🚀 Setting up Voice Insights development environment..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 and try again."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📥 Installing requirements..."
pip install -r requirements.txt

# Create project structure
echo "📁 Creating project directories..."
mkdir -p src/temp

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "🔑 Creating .env file..."
    cat > .env << EOL
AWS_PROFILE=pf_playground
S3_BUCKET=interns-call-recordings
WHISPER_MODEL=large
EOL
fi

echo "✅ Setup complete! To start developing:"
echo "1. Run: source .venv/bin/activate"
echo "2. Navigate to src: cd src"
echo "3. Run the main script: python main.py"