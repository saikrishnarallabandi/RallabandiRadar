# LangGraph Post Generator - Usage Guide

## Quick Start

### 1. Setup (One-time)
```bash
# Run the setup script
./setup.sh
```
To use different models:
```bash
# Pull different model
ollama pull qwen2.5:14b

# Use in generation
python3 scripts/fc_cli.py --topic "Your Topic" --theme trust
# (Edit fc_agents.py to change default model)
```ll:
- Check if Ollama is installed
- Start Ollama server if needed
- Pull the Qwen2.5 8B model
- Install Python dependencies
- Create necessary directories

### 2. Generate Posts

#### Option A: Interactive CLI (Recommended)
```bash
python scripts/post_cli.py --interactive
```

This provides a user-friendly menu to:
- Select from predefined themes
- Choose from sample topics or enter custom ones
- Track generation progress

#### Option B: Direct Command Line
```bash
# Generate specific post
python scripts/post_cli.py --topic "Robot Ethics" --theme robotics

# Use different model
python scripts/post_cli.py --topic "AI Trust" --theme trust --model qwen2.5:1.5b

# See sample topics for a theme
python scripts/post_cli.py --sample-topics robotics
```

#### Option C: Python Script
```bash
python scripts/simple_post_generator.py
```

## Available Themes and Topics

### 🤖 Robotics & AI (`robotics`)
- The Uncanny Valley in Different Cultures
- Robot Rights and Ethics Frameworks
- The Psychology of Human-Robot Relationships
- From Industrial to Personal: Robot Evolution
- Economics of Robot Labor Markets

### 🔐 Trust & Systems (`trust`)
- Trust as the New Currency in Digital Age
- Building Trust in Autonomous Systems
- Social Credit Systems Around the World
- Digital Trust Architectures
- The Trust Tax in Technology Adoption

### 📈 Technology Adoption (`adoption`)
- Why Some Technologies Die: Pattern Analysis
- The Network Effect in Emerging Tech
- Cultural Barriers to Tech Adoption
- The Early Adopter Psychology
- Infrastructure Requirements for Tech Success

### 🚀 Future Systems (`future`)
- The Infrastructure of Tomorrow
- Energy Systems and Technology Constraints
- The Metaverse Reality Check
- Climate Tech and Adaptation Strategies
- Quantum Computing Timeline Reality

### 🌏 Cultural Technology (`culture`)
- Asia's Embrace of Cute Robots
- Regional Differences in AI Acceptance
- Cultural Programming of Technology Design
- East vs West: Technology Philosophy
- Social Media Evolution Across Cultures

## Workflow Overview

The post generator follows a 6-step workflow:

1. **🔍 Research** - Gather information on the topic
2. **📝 Outline** - Create structured post outline
3. **✍️ Draft** - Generate full 800-1200 word post
4. **🎯 Headlines** - Create 10 compelling headline options
5. **🔍 Review** - Quality assessment and improvement suggestions
6. **✅ Finalize** - Save formatted post with metadata

## Output Structure

Generated posts are saved to `posts/generated/` with this format:

```
YYYYMMDD_HHMMSS_Title.md
```

Each file contains:
- Complete blog post
- Alternative headlines
- Metadata (word count, quality score, timestamps)
- Generator information

## Model Options

### Default: Qwen2.5 8B
- **Size**: ~5GB
- **Speed**: Moderate
- **Quality**: High quality output
- **RAM**: ~8GB required

### Alternative: Qwen2.5 0.5B
- **Size**: ~400MB  
- **Speed**: Very fast
- **Quality**: Good for most posts
- **RAM**: ~1GB required

### Alternative: Qwen2.5 14B
- **Size**: ~8GB
- **Speed**: Slower
- **Quality**: Highest quality
- **RAM**: ~16GB required

To use different models:
```bash
# Pull different model
ollama pull qwen3:1.8b

# Use in generation
python scripts/post_cli.py --model qwen3:1.8b --interactive
```

## Troubleshooting

### Ollama Issues
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama manually
ollama serve

# List available models
ollama list

# Pull specific model
ollama pull qwen2.5:8b
```

### Python Issues
```bash
# Install dependencies
pip install ollama requests python-dotenv

# Check Python imports
python -c "import ollama; print('✅ Ollama installed')"
```

### Permission Issues
```bash
# Make setup script executable
chmod +x setup.sh

# Create directories manually
mkdir -p posts/generated data/research
```

## Customization

### Adding New Themes
Edit `scripts/post_cli.py`:
```python
THEMES = {
    "your_theme": "Your Theme Name",
    # ... existing themes
}

SAMPLE_TOPICS = {
    "your_theme": [
        "Your Topic 1",
        "Your Topic 2",
    ],
    # ... existing topics
}
```

### Modifying Post Structure
Edit `scripts/simple_post_generator.py`:
- Adjust word count targets
- Modify outline structure
- Change writing style prompts
- Add new workflow steps

## Integration with Existing Workflow

Generated posts integrate with your existing Substack workflow:

1. **Generated Post** → `posts/generated/`
2. **Review & Edit** → Manual refinement
3. **Move to Drafts** → `posts/drafts/`
4. **Publish** → Copy to Substack editor
5. **Track Performance** → Update `data/analytics-tracking.md`

## Examples

### Generate Asia-focused Robotics Post
```bash
python scripts/post_cli.py \
  --topic "Why Japanese Robots Look Different" \
  --theme culture
```

### Generate Trust Analysis
```bash
python scripts/post_cli.py \
  --topic "Blockchain Trust vs Social Trust" \
  --theme trust \
  --model qwen3:1.8b
```

### Interactive Session
```bash
python scripts/post_cli.py -i
# Follow the prompts to select theme and topic
```

## Quality Expectations

Generated posts typically achieve:
- **Word Count**: 800-1200 words
- **Quality Score**: 6-8/10 (human review recommended)
- **Structure**: Professional blog format with subheadings
- **Research**: AI-synthesized information (fact-check recommended)
- **Headlines**: 10 optimized options provided
- **Time**: 2-5 minutes per complete post

## Next Steps

After generating a post:

1. **Review for accuracy** - Verify facts and claims
2. **Enhance with visuals** - Add charts, images, diagrams
3. **Optimize for SEO** - Adjust keywords and meta description
4. **Test headlines** - Use A/B testing for best performance
5. **Schedule publication** - Plan for optimal timing
6. **Track performance** - Monitor engagement and feedback