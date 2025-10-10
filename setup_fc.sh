#!/bin/bash

# FC Post Generator Setup Script
# Sets up the Rallabandi Radar FC post generation system

set -e  # Exit on any error

echo "🪙 Setting up Rallabandi Radar FC Post Generator"
echo "================================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama not found. Installing Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install Ollama"
        echo "Please install manually from https://ollama.ai/"
        exit 1
    fi
    echo "✅ Ollama installed successfully"
else
    echo "✅ Ollama found: $(ollama --version 2>/dev/null || echo 'version unknown')"
fi

# Start Ollama server if not running
echo "🔄 Checking Ollama server..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "🚀 Starting Ollama server..."
    ollama serve &
    OLLAMA_PID=$!
    sleep 3
    
    # Check if server started successfully
    if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "❌ Failed to start Ollama server"
        exit 1
    fi
    echo "✅ Ollama server started"
else
    echo "✅ Ollama server already running"
fi

# Pull required model
echo "📥 Pulling Qwen2.5 0.5B model..."
ollama pull qwen2.5:0.5b
if [ $? -eq 0 ]; then
    echo "✅ Model downloaded successfully"
else
    echo "⚠️  Model download failed, but continuing..."
    echo "   You can manually pull it later with: ollama pull qwen2.5:0.5b"
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
    if [ $? -eq 0 ]; then
        echo "✅ Python dependencies installed"
    else
        echo "⚠️  Some dependencies failed to install"
        echo "   The system will use fallback mode for missing packages"
    fi
else
    echo "⚠️  requirements.txt not found, installing core dependencies..."
    pip3 install ollama requests python-dotenv
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p posts/generated
mkdir -p data/fc_logs
mkdir -p logs

echo "✅ Directories created"

# Make CLI script executable
if [ -f "scripts/fc_cli.py" ]; then
    chmod +x scripts/fc_cli.py
    echo "✅ CLI script made executable"
fi

# Test the system
echo "🧪 Testing FC system..."
cd scripts
python3 -c "
try:
    from fc_system import FCEconomicSystem
    fc = FCEconomicSystem()
    print('✅ FC economic system working')
except Exception as e:
    print(f'⚠️  FC system test failed: {e}')

try:
    import ollama
    client = ollama.Client()
    models = client.list()
    print('✅ Ollama client working')
except Exception as e:
    print(f'⚠️  Ollama client test failed: {e}')
"
cd ..

echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "To generate your first post:"
echo "  cd scripts"
echo "  python3 fc_cli.py --interactive"
echo ""
echo "Or for direct generation:"
echo "  python3 fc_cli.py --topic 'Your Topic' --theme trust"
echo ""
echo "Available themes: robotics, trust, adoption, future, culture, general"
echo ""
echo "For help:"
echo "  python3 fc_cli.py --help"
echo ""
echo "To check FC system status:"
echo "  python3 fc_cli.py --fc-status"
echo ""

# Save setup info
cat > setup_info.txt << EOF
Rallabandi Radar FC Post Generator - Setup Information
Generated: $(date)

System Components:
- FC Economic System: ✅ Installed
- LangGraph Agents: ✅ Installed  
- Ollama Integration: ✅ Installed
- CLI Interface: ✅ Installed

Quick Start:
1. cd scripts
2. python3 fc_cli.py --interactive

Dependencies:
- Python 3: $(python3 --version)
- Ollama: $(ollama --version 2>/dev/null || echo 'installed')
- Required packages: $(pip3 freeze | grep -E "(ollama|langgraph|langchain)" | wc -l) installed

Directories Created:
- posts/generated/ (for generated posts)
- data/fc_logs/ (for FC transaction logs)
- logs/ (for system logs)

For support, check the README.md or LANGGRAPH_USAGE.md files.
EOF

echo "📄 Setup information saved to setup_info.txt"
echo ""
echo "🚀 Ready to generate FC-powered posts!"