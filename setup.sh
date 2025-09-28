#!/bin/bash
# Setup script for LangGraph Post Generator

echo "🚀 Setting up Rallabandi Radar Post Generator..."

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama not found. Please install Ollama first:"
    echo "   Visit: https://ollama.ai/"
    echo "   Or run: curl -fsSL https://ollama.ai/install.sh | sh"
    exit 1
fi

echo "✅ Ollama found"

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "📡 Starting Ollama server..."
    ollama serve &
    sleep 3
fi

echo "✅ Ollama server is running"

# Pull the Qwen3 model
echo "📥 Pulling Qwen3 0.6B model (this may take a few minutes)..."
ollama pull qwen3:0.6b

if [ $? -eq 0 ]; then
    echo "✅ Qwen3 model ready"
else
    echo "❌ Failed to pull model. Trying alternative..."
    ollama pull qwen3:latest
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install ollama requests python-dotenv

# Create necessary directories
mkdir -p posts/generated
mkdir -p data/research

echo ""
echo "🎉 Setup complete!"
echo ""
echo "To generate a post, run:"
echo "   python scripts/simple_post_generator.py"
echo ""
echo "Or use the CLI interface:"
echo "   python scripts/post_cli.py"
echo ""
echo "Available models:"
ollama list