# 🪙 FC Post Generator - Foundational Coins Implementation

A groundbreaking post generation system that implements **Foundational Coins (FC)** - an economic model for AI agent collaboration that rewards genuine insight and manages computational resources.

## 🎯 What is the FC System?

The FC system creates a **local economy of intelligence, trust, and discipline** where:

- **Every act of genuine insight earns FCs** (Proof of Insight)
- **Every computational action spends FCs** (Cognitive Budget)
- **Agents that create value become more capable over time**
- **Resource consumption is naturally regulated**

This transforms content generation from simple automation into an **intelligent collaboration economy**.

## 🏗️ System Architecture

### 📊 FC Economic System (`fc_system.py`)
- **FC Wallet Management**: Track agent balances and transactions
- **Transaction Validation**: Ensure sufficient funds before spending
- **Quality Assessment**: Reward based on contribution quality
- **Decay Mechanism**: Prevent hoarding with weekly decay

### 🤖 FC-Integrated Agents (`fc_agents.py`)
- **ConceptAgent**: Generates initial ideas (+8 FC for novel connections)
- **ResearchAgent**: Gathers sources (+1 FC per retrieval, +3 FC for interpretation)
- **SynthesisAgent**: Creates outlines and drafts (+5 FC for synthesis)
- **CritiqueAgent**: Reviews quality (+2 FC for critical evaluation)
- **PublicationAgent**: Finalizes posts (+10 FC for final publication)

### 🔄 Workflow Orchestration (`fc_workflow.py`)
- **LangGraph Integration**: Coordinates multi-agent collaboration
- **State Management**: Tracks progress and FC transactions
- **Quality Metrics**: Assesses contribution value at each step
- **Fallback Mode**: Works without LangGraph dependencies

### 💻 User Interface (`fc_cli.py`)
- **Interactive Mode**: Guided post generation
- **Direct Commands**: CLI for power users  
- **FC Monitoring**: Real-time system status
- **Analytics**: Agent performance and economics

## 🚀 Quick Start

### 1. Setup (One-time)
```bash
# Make setup script executable and run
chmod +x setup_fc.sh
./setup_fc.sh
```

This will:
- Install Ollama and required models
- Set up Python dependencies  
- Create necessary directories
- Test system components

### 2. Generate Your First Post

#### Interactive Mode (Recommended)
```bash
cd scripts
python3 fc_cli.py --interactive
```

#### Direct Generation
```bash
python3 fc_cli.py --topic "Trust in Autonomous Vehicles" --theme trust
```

#### Check System Status
```bash
python3 fc_cli.py --fc-status
```

## 📈 FC Economics in Action

### Earning FCs (Proof of Insight)

| Contribution Type | Base Reward | Example |
|------------------|-------------|---------|
| **Retrieval** | +1 FC | Finding relevant research papers |
| **Interpretation** | +3 FC | Summarizing complex concepts |
| **Synthesis** | +5 FC | Combining insights coherently |
| **Novel Connection** | +8 FC | Linking Venice trade to modern trust |
| **Critical Evaluation** | +2 FC | Identifying contradictions |
| **Final Publication** | +10 FC | Completing publication-ready post |

### Spending FCs (Cognitive Budget)

| Resource Type | Cost | Purpose |
|--------------|------|---------|
| **Compute Access** | -4 FC | Large language model calls |
| **Search Quota** | -1 FC | External API searches |
| **Citation Retrieval** | -2 FC | Premium database access |
| **Memory Expansion** | -5 FC | Extended context retention |
| **Synthesis Privilege** | -10 FC | High-level content creation |
| **Visualization Tools** | -2 FC | Charts and formatting |
| **Peer Evaluation** | -1 FC | Quality review requests |

### Quality Multipliers
- **High Quality** (>0.8): 1.5-2.0x FC rewards
- **Standard Quality** (0.5-0.8): 1.0x FC rewards  
- **Low Quality** (<0.5): 0.5x FC rewards

## 🔬 Example Generation Flow

```
🧠 Concept Agent: "AI trust will reshape transportation" (+8 FC novel connection)
🔍 Research Agent: Finds 5 academic papers (-1 FC search, +5 FC retrieval) 
🧩 Synthesis Agent: Creates structured outline (-10 FC privilege, +5 FC synthesis)
✍️ Synthesis Agent: Writes 1000-word draft (-4 FC compute, +5 FC synthesis)
🔍 Critique Agent: Reviews for quality (-1 FC evaluation, +2 FC critique)
📰 Publication Agent: Generates headlines (-4 FC compute, +3 FC interpretation)
✅ Publication Agent: Finalizes post (-2 FC formatting, +10 FC publication)

Result: 25 FC spent, 38 FC earned = +13 FC net intelligence creation
```

## 🎛️ Available Commands

### Interactive Mode
```bash
python3 fc_cli.py --interactive
# Guided experience with theme/topic selection
```

### Direct Generation
```bash
python3 fc_cli.py --topic "Your Topic" --theme [robotics|trust|adoption|future|culture|general]
```

### System Management
```bash
python3 fc_cli.py --fc-status              # Show FC system status
python3 fc_cli.py --sample-topics robotics # Show sample topics
python3 fc_cli.py --weekly-maintenance     # Apply FC decay
```

## 📋 Available Themes & Sample Topics

### 🤖 Robotics & AI
- The Uncanny Valley in Different Cultures
- Robot Rights and Ethics Frameworks  
- Economics of Robot Labor Markets

### 🔐 Trust & Systems
- Trust as the New Currency in Digital Age
- Building Trust in Autonomous Systems
- Social Credit Systems Around the World

### 📈 Technology Adoption
- Why Some Technologies Die: Pattern Analysis
- Cultural Barriers to Tech Adoption
- The Network Effect in Emerging Tech

### 🚀 Future Systems
- The Infrastructure of Tomorrow
- Climate Tech and Adaptation Strategies
- Quantum Computing Timeline Reality

### 🌏 Cultural Technology
- Asia's Embrace of Cute Robots
- Regional Differences in AI Acceptance
- East vs West: Technology Philosophy

## 📊 Monitoring & Analytics

### FC System Status
```bash
python3 fc_cli.py --fc-status
```
Shows:
- Total FC in circulation
- Agent balances and performance
- Recent transaction history
- System health metrics

### Generated Post Analytics
Each post includes:
- **FC Economics Summary**: Earned/spent breakdown
- **Agent Contributions**: Individual performance
- **Quality Scores**: Component-level assessment
- **Research Sources**: Retrieved information
- **Generation Metadata**: Technical details

## 🔧 System Configuration

### Model Selection
```bash
# Default: High quality (8B parameters)
python3 fc_cli.py --topic "Your Topic"

# For faster generation (requires less resources)
ollama pull qwen2.5:0.5b
# Edit fc_agents.py to change default model

# For maximum quality (requires more resources)
ollama pull qwen2.5:14b
# Edit fc_agents.py to change default model
```

### FC Parameters
Edit `fc_system.py` to adjust:
- Starting agent endowments (default: 50 FC)
- Earning rates for different contributions
- Spending costs for resources
- Weekly decay rate (default: 10%)

### Quality Assessment
Modify quality assessment functions in `fc_agents.py`:
- `_assess_concept_quality()`
- `_assess_research_quality()`  
- `_assess_outline_quality()`
- `_assess_draft_quality()`

## 🔍 Troubleshooting

### Ollama Issues
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama manually  
ollama serve

# Pull missing models
ollama pull qwen2.5:8b
```

### Agent FC Exhaustion
```bash
# Check agent balances
python3 fc_cli.py --fc-status

# Reset system (nuclear option)
rm -rf data/fc_logs/*
# Agents will restart with fresh endowments
```

### Dependency Issues
```bash
# Install core dependencies only
pip3 install ollama requests python-dotenv

# System will use fallback mode without LangGraph
```

## 🧪 Testing & Development

### Test Individual Components
```bash
cd scripts

# Test FC economic system
python3 fc_system.py

# Test agents (requires Ollama)
python3 fc_agents.py

# Test full workflow
python3 fc_workflow.py
```

### Development Mode
1. Edit agent behavior in `fc_agents.py`
2. Modify FC economics in `fc_system.py`
3. Test with: `python3 fc_cli.py --topic "Test Topic"`
4. Monitor FC flows with: `python3 fc_cli.py --fc-status`

## 🌟 Advanced Features

### Weekly Maintenance
```bash
python3 fc_cli.py --weekly-maintenance
```
- Applies 10% FC decay to prevent hoarding
- Encourages active participation
- Maintains economic balance

### Custom Quality Assessors
Implement your own quality metrics:
```python
def custom_quality_assessor(content, context):
    # Your quality assessment logic
    return quality_score  # 0.0 to 1.0
```

### FC Export/Import
```python
# Export system state
fc_system.save_to_file("fc_backup.json")

# Implement import functionality for persistence
```

## 🎨 Why This Matters

The FC system represents a **breakthrough in AI collaboration**:

1. **Measurable Intelligence**: FC circulation reflects aggregate intelligence density
2. **Natural Quality Control**: Economic incentives promote valuable contributions  
3. **Resource Management**: Computational costs are automatically regulated
4. **Scalable Cooperation**: Framework extends beyond content to any AI collaboration
5. **Transparency**: Every contribution and resource use is tracked and valued

## 📈 Future Enhancements

- **Persistent FC Storage**: Save/load system state
- **Network Effects**: Multi-instance FC economies
- **Human Integration**: FC rewards for human contributions
- **Advanced Quality**: ML-based quality assessment
- **Real-time Monitoring**: Web dashboard for FC analytics
- **Market Mechanisms**: FC trading between agents

## 🤝 Contributing

This is a prototype implementation of the FC economy concept. Contributions welcome:

1. Enhanced quality assessment algorithms
2. Additional agent types and specializations  
3. Better economic balancing mechanisms
4. Integration with external data sources
5. Performance optimizations

## 📄 License

Open source - build the future of intelligent collaboration.

---

**Start generating FC-powered posts and experience the future of AI collaboration economics!**

```bash
cd scripts && python3 fc_cli.py --interactive
```