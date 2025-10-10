#!/usr/bin/env python3
"""
Quick test of the FC system components
Tests core functionality without requiring Ollama or LangGraph
"""

import sys
import os

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

def test_fc_system():
    """Test the core FC economic system"""
    print("🧪 Testing FC Economic System...")
    
    try:
        from fc_system import FCEconomicSystem, QualityAssessor
        
        # Create FC system
        fc = FCEconomicSystem()
        print("  ✅ FC system created")
        
        # Register test agents
        concept_agent = fc.register_agent("test_concept", "Test Concept Agent", "concept")
        research_agent = fc.register_agent("test_research", "Test Research Agent", "research")
        print("  ✅ Agents registered")
        
        # Test earning FCs
        transaction = fc.earn_fc("test_concept", "novel_connection", "Test insight", 0.8)
        print(f"  ✅ FC earned: {transaction.amount} FC")
        
        # Test spending FCs
        success, spend_transaction = fc.spend_fc("test_concept", "compute_access", "Test compute")
        print(f"  ✅ FC spent: {spend_transaction.amount if success else 'Failed'} FC")
        
        # Test system stats
        stats = fc.get_system_stats()
        print(f"  ✅ System stats: {stats['active_agents']} agents, {stats['fc_in_circulation']} FC in circulation")
        
        # Test agent stats
        agent_stats = fc.get_agent_stats("test_concept")
        print(f"  ✅ Agent stats: {agent_stats['fc_balance']} FC balance")
        
        return True
        
    except Exception as e:
        print(f"  ❌ FC system test failed: {e}")
        return False

def test_agents_import():
    """Test that agent modules can be imported"""
    print("\n🤖 Testing Agent Imports...")
    
    try:
        from fc_agents import ConceptAgent, ResearchAgent, SynthesisAgent
        print("  ✅ Core agents imported")
        
        # Test agent creation (without Ollama calls)
        concept = ConceptAgent()
        print(f"  ✅ ConceptAgent created: {concept.name}")
        
        research = ResearchAgent()
        print(f"  ✅ ResearchAgent created: {research.name}")
        
        return True
        
    except ImportError as e:
        print(f"  ⚠️  Agent import failed (expected without dependencies): {e}")
        return False
    except Exception as e:
        print(f"  ❌ Agent test failed: {e}")
        return False

def test_workflow_import():
    """Test workflow orchestration import"""
    print("\n🔄 Testing Workflow Import...")
    
    try:
        from fc_workflow import FCPostGenerationWorkflow
        print("  ✅ Workflow imported successfully")
        
        # Test workflow creation (will show LangGraph status)
        workflow = FCPostGenerationWorkflow()
        print(f"  ✅ Workflow created: {len(workflow.agents)} agents registered")
        
        return True
        
    except ImportError as e:
        print(f"  ⚠️  Workflow import failed (dependencies missing): {e}")
        return False
    except Exception as e:
        print(f"  ❌ Workflow test failed: {e}")
        return False

def test_cli_import():
    """Test CLI interface import"""
    print("\n💻 Testing CLI Import...")
    
    try:
        from fc_cli import FCPostGeneratorCLI
        print("  ✅ CLI imported successfully")
        
        cli = FCPostGeneratorCLI()
        print(f"  ✅ CLI created: {len(cli.THEMES)} themes available")
        
        return True
        
    except Exception as e:
        print(f"  ❌ CLI test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🪙 FC System Component Tests")
    print("=" * 40)
    
    tests = [
        test_fc_system,
        test_agents_import,
        test_workflow_import, 
        test_cli_import
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 40)
    print("📊 Test Results:")
    
    passed = sum(results)
    total = len(results)
    
    print(f"✅ Passed: {passed}/{total} tests")
    
    if passed == total:
        print("🎉 All core components working!")
        print("\nNext steps:")
        print("1. Run: ./setup_fc.sh (to install dependencies)")
        print("2. Test: cd scripts && python3 fc_cli.py --fc-status")
        print("3. Generate: python3 fc_cli.py --interactive")
    else:
        print("⚠️  Some components need dependencies")
        print("Run ./setup_fc.sh to install requirements")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)