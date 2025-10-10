#!/bin/bash

# Setup script for IC vs Baseline Comparison Framework
# This script sets up the environment for comparing Intelligence Credits vs Baseline systems

echo "🔬 Setting up IC vs Baseline Comparison Framework"
echo "================================================="

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Please run this script from the project root directory"
    exit 1
fi

# Create necessary directories
echo "📁 Creating analysis directories..."
mkdir -p analysis/comparisons
mkdir -p analysis/reports
mkdir -p posts/generated/ic
mkdir -p posts/generated/baseline
echo "✅ Directories created"

# Install Python dependencies (if not already installed)
echo "🐍 Checking Python dependencies..."
if command -v pip >/dev/null 2>&1; then
    echo "📦 Installing/updating Python packages..."
    pip install -r requirements.txt
    
    # Additional packages for statistical analysis
    pip install scipy numpy matplotlib seaborn 2>/dev/null || echo "⚠️  Optional packages not installed (scipy, numpy, matplotlib, seaborn)"
else
    echo "⚠️  pip not found. Please install Python dependencies manually:"
    echo "   pip install -r requirements.txt"
fi

# Check Ollama installation and model
echo "🤖 Checking Ollama and model availability..."
if command -v ollama >/dev/null 2>&1; then
    echo "✅ Ollama found"
    
    # Check if qwen3:8b model is available
    if ollama list | grep -q "qwen3:8b"; then
        echo "✅ qwen3:8b model found"
    else
        echo "📥 Pulling qwen3:8b model..."
        ollama pull qwen3:8b
        if [ $? -eq 0 ]; then
            echo "✅ qwen3:8b model installed"
        else
            echo "❌ Failed to install qwen3:8b model"
            echo "   Please run: ollama pull qwen3:8b"
        fi
    fi
else
    echo "❌ Ollama not found. Please install Ollama first:"
    echo "   Visit: https://ollama.ai"
    echo "   Then run: ollama pull qwen3:8b"
fi

# Test the comparison framework
echo "🧪 Testing comparison framework..."
cd scripts

# Test baseline system
echo "📊 Testing Baseline System..."
python3 -c "
try:
    from baseline_system import BaselinePostGenerator
    generator = BaselinePostGenerator()
    print('✅ Baseline system: OK')
except Exception as e:
    print(f'❌ Baseline system: {e}')
"

# Test evaluation system
echo "🧑‍⚖️ Testing Evaluation System..."
python3 -c "
try:
    from evaluation_system import LLMJudge, ComparativeAnalyzer
    judge = LLMJudge()
    analyzer = ComparativeAnalyzer()
    print('✅ Evaluation system: OK')
except Exception as e:
    print(f'❌ Evaluation system: {e}')
"

# Test FC system
echo "🪙 Testing IC System..."
python3 -c "
try:
    from fc_workflow import FCPostGenerationWorkflow
    workflow = FCPostGenerationWorkflow()
    print('✅ IC system: OK')
except Exception as e:
    print(f'❌ IC system: {e}')
"

# Test comparison framework
echo "🔬 Testing Comparison Framework..."
python3 -c "
try:
    from comparison_framework import ComparisonFramework
    framework = ComparisonFramework()
    print('✅ Comparison framework: OK')
except Exception as e:
    print(f'❌ Comparison framework: {e}')
"

cd ..

# Create sample configuration file
echo "⚙️  Creating sample configuration..."
cat > config/comparison_config.json << 'EOF'
{
  "comparison_settings": {
    "model_name": "qwen3:8b",
    "output_directory": "analysis",
    "default_sample_size": 20,
    "confidence_threshold": 0.7,
    "significance_threshold": 0.05
  },
  "test_topics": {
    "technology": [
      "The future of quantum computing in cloud services",
      "Edge AI deployment strategies for IoT devices",
      "Blockchain interoperability challenges and solutions",
      "Neural architecture search automation trends",
      "6G wireless technology infrastructure requirements"
    ],
    "business": [
      "Remote-first company culture transformation strategies",
      "Circular economy business models in tech sector",
      "AI-driven supply chain optimization frameworks",
      "Subscription fatigue and alternative revenue models",
      "Corporate venture capital in emerging markets"
    ],
    "science": [
      "CRISPR-Cas applications in crop disease resistance",
      "Fusion energy commercial viability timelines",
      "Microbiome engineering for carbon sequestration",
      "Quantum sensors in medical diagnostics",
      "Synthetic biology platforms for drug discovery"
    ],
    "society": [
      "Digital identity verification in decentralized systems",
      "Algorithmic bias detection in hiring platforms",
      "Social media content moderation at scale",
      "Digital divide impacts on rural education",
      "Privacy-preserving contact tracing technologies"
    ]
  },
  "evaluation_rubric": {
    "coherence": {
      "weight": 0.25,
      "description": "Logical flow and structural organization"
    },
    "novelty": {
      "weight": 0.30,
      "description": "Originality and fresh insights"
    },
    "accuracy": {
      "weight": 0.25,
      "description": "Factual correctness and research quality"
    },
    "readability": {
      "weight": 0.20,
      "description": "Clarity and audience engagement"
    }
  }
}
EOF

mkdir -p config
echo "✅ Configuration file created: config/comparison_config.json"

# Create quick test script
cat > scripts/quick_test.py << 'EOF'
#!/usr/bin/env python3
"""
Quick test script for IC vs Baseline comparison
Run this to verify everything is working correctly
"""

import sys
import time

def test_systems():
    """Test all systems quickly"""
    print("🧪 Quick System Test")
    print("=" * 30)
    
    # Test 1: Baseline System
    try:
        from baseline_system import BaselinePostGenerator
        generator = BaselinePostGenerator()
        print("✅ Baseline system initialized")
    except Exception as e:
        print(f"❌ Baseline system failed: {e}")
        return False
    
    # Test 2: IC System
    try:
        from fc_workflow import FCPostGenerationWorkflow
        workflow = FCPostGenerationWorkflow()
        print("✅ IC system initialized")
    except Exception as e:
        print(f"❌ IC system failed: {e}")
        return False
    
    # Test 3: Evaluation System
    try:
        from evaluation_system import ComparativeAnalyzer
        analyzer = ComparativeAnalyzer()
        print("✅ Evaluation system initialized")
    except Exception as e:
        print(f"❌ Evaluation system failed: {e}")
        return False
    
    # Test 4: Comparison Framework
    try:
        from comparison_framework import ComparisonFramework
        framework = ComparisonFramework()
        print("✅ Comparison framework initialized")
    except Exception as e:
        print(f"❌ Comparison framework failed: {e}")
        return False
    
    print("\n🎉 All systems operational!")
    return True

def run_mini_comparison():
    """Run a minimal comparison test"""
    print("\n🔬 Running Mini Comparison Test")
    print("=" * 40)
    
    try:
        from comparison_framework import ComparisonFramework
        
        framework = ComparisonFramework()
        
        # Quick test topic
        test_topic = "AI Safety in Autonomous Systems"
        
        print(f"Testing topic: {test_topic}")
        
        result = framework.run_single_comparison(test_topic, "technology")
        
        if result:
            print(f"\n✅ Mini comparison successful!")
            print(f"🏆 Winner: {result.winner}")
            print(f"📈 Overall improvement: {result.overall_improvement:+.1f}%")
            return True
        else:
            print("❌ Mini comparison failed")
            return False
            
    except Exception as e:
        print(f"❌ Mini comparison error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Quick Test Suite for IC vs Baseline Comparison")
    print("=" * 60)
    
    # Test systems
    systems_ok = test_systems()
    
    if systems_ok:
        # Run mini comparison if systems are working
        comparison_ok = run_mini_comparison()
        
        if comparison_ok:
            print("\n🎉 SETUP VERIFICATION SUCCESSFUL")
            print("Ready to run full comparisons!")
        else:
            print("\n⚠️  Systems initialized but comparison test failed")
            print("Check Ollama and model availability")
    else:
        print("\n❌ SETUP VERIFICATION FAILED")
        print("Please check dependencies and run setup again")
        sys.exit(1)
EOF

chmod +x scripts/quick_test.py
echo "✅ Quick test script created: scripts/quick_test.py"

# Create usage examples
cat > COMPARISON_USAGE.md << 'EOF'
# IC vs Baseline Comparison Framework Usage

## Quick Start

1. **Run the setup script** (this file):
   ```bash
   ./setup_comparison.sh
   ```

2. **Test the installation**:
   ```bash
   cd scripts
   python3 quick_test.py
   ```

3. **Run a single comparison**:
   ```bash
   cd scripts
   python3 comparison_cli.py --single "Future of AI in Healthcare" --theme technology
   ```

## Usage Modes

### Interactive Mode
```bash
cd scripts
python3 comparison_cli.py --interactive
```

### Single Comparison
```bash
cd scripts
python3 comparison_cli.py --single "Your Topic Here" --theme technology
```

### Batch Comparison
```bash
cd scripts
python3 comparison_cli.py --batch --topics 5 --themes technology,business
```

### Comprehensive Analysis
```bash
cd scripts
python3 comparison_cli.py --comprehensive --samples 30
```

## Direct Python Usage

### Single Comparison
```python
from comparison_framework import ComparisonFramework

framework = ComparisonFramework()
result = framework.run_single_comparison(
    "The Future of Quantum Computing",
    "technology"
)

print(f"Winner: {result.winner}")
print(f"Improvement: {result.overall_improvement:+.1f}%")
```

### Batch Comparison
```python
framework = ComparisonFramework()
results = framework.run_batch_comparison(
    num_topics_per_theme=3,
    themes=["technology", "business"]
)

print(f"Completed {len(results)} comparisons")
```

### Comprehensive Analysis
```python
framework = ComparisonFramework()
analysis = framework.run_comprehensive_analysis(num_samples=25)

# Access statistical results
print(f"Overall improvement: {analysis['overall']['mean_improvement']:.1f}%")
print(f"IC win rate: {analysis['win_rate_analysis']['win_rate']*100:.1f}%")
```

## Output Files

- **Individual comparisons**: `analysis/comparisons/TIMESTAMP_TOPIC/`
  - `ic_post.md` - IC system generated post
  - `baseline_post.md` - Baseline system generated post  
  - `metadata.json` - Performance metrics and metadata

- **Comprehensive reports**: `analysis/comprehensive_analysis_TIMESTAMP.json`
  - Statistical analysis
  - All individual results
  - Methodology information
  - Validation metrics

## Metrics Explained

### Evaluation Dimensions
- **Coherence** (0-10): Logical flow and structure
- **Novelty** (0-10): Originality and fresh insights
- **Accuracy** (0-10): Factual correctness and research quality
- **Readability** (0-10): Clarity and engagement

### Statistical Measures
- **Mean Improvement**: Average percentage improvement (IC vs Baseline)
- **Effect Size**: Magnitude of difference (Cohen's d)
- **Consistency Rate**: Percentage of comparisons where IC performs better
- **Win Rate**: Percentage of comparisons won by IC system
- **Confidence Intervals**: 95% confidence bounds for win rate

## Troubleshooting

### Common Issues

1. **"Ollama not available"**
   - Install Ollama: https://ollama.ai
   - Pull model: `ollama pull qwen3:8b`

2. **"Module not found" errors**
   - Run: `pip install -r requirements.txt`
   - Check you're in the correct directory

3. **Evaluation fails**
   - Verify qwen3:8b model is available: `ollama list`
   - Check Ollama service is running

4. **Low confidence scores**
   - This is normal for subjective evaluations
   - Use larger sample sizes for more reliable results
   - Check LLM responses for quality

### Performance Tips

- Use batch comparisons for better statistics
- Larger sample sizes provide more reliable results  
- Mix topics across different themes for balanced evaluation
- Save intermediate results to avoid losing progress

## Configuration

Edit `config/comparison_config.json` to customize:
- Model name and parameters
- Output directories
- Test topics and themes
- Evaluation weights and thresholds
EOF

echo "✅ Usage guide created: COMPARISON_USAGE.md"

# Run the quick test
echo "🧪 Running verification test..."
cd scripts
python3 quick_test.py
cd ..

echo ""
echo "🎉 SETUP COMPLETE!"
echo "=================="
echo ""
echo "Next steps:"
echo "1. Test the setup: cd scripts && python3 quick_test.py"
echo "2. Run interactive mode: cd scripts && python3 comparison_cli.py"
echo "3. Read usage guide: cat COMPARISON_USAGE.md"
echo ""
echo "Happy comparing! 🔬✨"