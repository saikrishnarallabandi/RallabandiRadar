#!/usr/bin/env python3
"""
Test the Supervisor Agent implementation
"""

import os
import sys
import time

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(project_root, 'scripts'))

def test_supervisor_import():
    """Test supervisor agent import"""
    print("🧪 Testing supervisor agent import...")
    
    try:
        from supervisor_agent import SupervisorAgent, WorkflowStage, WorkflowDecision
        print("✅ Supervisor agent imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_fc_system_integration():
    """Test FC system integration with supervisor"""
    print("\n🧪 Testing FC system integration...")
    
    try:
        from fc_system import FCEconomicSystem
        from supervisor_agent import SupervisorAgent
        
        # Initialize FC system
        fc_system = FCEconomicSystem()
        print("✅ FC system initialized")
        
        # Initialize supervisor
        supervisor = SupervisorAgent(fc_system)
        print("✅ Supervisor agent initialized")
        
        # Check supervisor has FC balance
        if supervisor.agent_id in fc_system.agents:
            balance = fc_system.agents[supervisor.agent_id].fc_balance
            print(f"✅ Supervisor FC balance: {balance}")
            return balance > 0
        else:
            print("❌ Supervisor not registered in FC system")
            return False
            
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

def test_workflow_decision():
    """Test workflow decision making"""
    print("\n🧪 Testing workflow decision making...")
    
    try:
        from fc_system import FCEconomicSystem
        from supervisor_agent import SupervisorAgent
        from fc_agents import PostGenerationState
        
        # Initialize system
        fc_system = FCEconomicSystem()
        supervisor = SupervisorAgent(fc_system)
        
        # Create test state
        test_state = PostGenerationState(
            topic="Test Topic",
            theme="technology",
            task_id="test_decision",
            concept="This is a test concept with good quality content.",
            research_sources=[],
            outline=None,
            draft=None,
            headlines=[],
            final_post=None,
            errors=[],
            completed_steps=[],
            current_step="concept"
        )
        
        # Test quality evaluation
        quality_score = supervisor.evaluate_stage_quality(test_state, "concept")
        print(f"✅ Quality evaluation: {quality_score:.2f}")
        
        # Test workflow decision
        decision = supervisor.make_workflow_decision(test_state, "concept", quality_score)
        print(f"✅ Workflow decision: {decision.action}")
        print(f"   Reason: {decision.reason}")
        
        return quality_score > 0 and decision.action in ["proceed", "revise"]
        
    except Exception as e:
        print(f"❌ Decision test failed: {e}")
        return False

def test_mini_orchestration():
    """Test mini orchestration workflow"""
    print("\n🧪 Testing mini orchestration...")
    
    try:
        from fc_workflow import FCPostGenerationWorkflow
        
        # Initialize workflow with supervisor
        workflow = FCPostGenerationWorkflow()
        
        # Test a very simple topic
        result = workflow.generate_post(
            topic="Testing AI Systems", 
            theme="technology",
            use_supervisor=True
        )
        
        print("✅ Mini orchestration completed")
        
        # Check if supervisor analytics are included
        if "supervisor_analytics" in result:
            analytics = result["supervisor_analytics"]
            print(f"✅ Supervisor analytics found:")
            print(f"   Total iterations: {analytics.get('total_iterations', 'N/A')}")
            print(f"   Workflow complete: {analytics.get('workflow_complete', 'N/A')}")
            print(f"   Final stage: {analytics.get('final_stage', 'N/A')}")
            return True
        else:
            print("⚠️  No supervisor analytics in result")
            return False
            
    except Exception as e:
        print(f"❌ Mini orchestration failed: {e}")
        return False

def test_comparison_framework():
    """Test comparison framework with supervisor"""
    print("\n🧪 Testing comparison framework with supervisor...")
    
    try:
        from comparison_framework import ComparisonFramework
        
        # Initialize framework
        framework = ComparisonFramework()
        
        # Test single comparison with supervisor
        result = framework.run_single_comparison(
            topic="AI Ethics in Testing",
            theme="technology", 
            use_supervisor=True
        )
        
        if result:
            print("✅ Comparison with supervisor completed")
            print(f"   FC average: {result.fc_scores.get('average', 'N/A'):.2f}")
            print(f"   Baseline average: {result.baseline_scores.get('average', 'N/A'):.2f}")
            return True
        else:
            print("❌ Comparison returned no result")
            return False
            
    except Exception as e:
        print(f"❌ Comparison test failed: {e}")
        return False

def main():
    """Run all supervisor tests"""
    print("🧑‍💼 SUPERVISOR AGENT TEST SUITE")
    print("=" * 50)
    
    all_good = True
    
    # Test imports
    if not test_supervisor_import():
        all_good = False
    
    # Test FC integration
    if not test_fc_system_integration():
        all_good = False
        
    # Test workflow decision
    if not test_workflow_decision():
        all_good = False
    
    # Test mini orchestration (may take time)
    print("\n⏰ Running mini orchestration test (this may take 1-2 minutes)...")
    if not test_mini_orchestration():
        all_good = False
    
    # Test comparison framework integration
    print("\n⏰ Testing comparison framework integration (this may take 2-3 minutes)...")
    if not test_comparison_framework():
        all_good = False
    
    print("\n" + "=" * 50)
    if all_good:
        print("🎉 ALL SUPERVISOR TESTS PASSED!")
        print("\nSupervisor agent is ready for production use:")
        print("   python scripts/fc_workflow.py  # Now includes supervisor")
        print("   python scripts/comparison_framework.py  # Now supports supervisor")
        print("   python scripts/comparison_cli.py  # Can use --supervisor flag")
    else:
        print("❌ SOME SUPERVISOR TESTS FAILED")
        print("Please fix issues before using supervisor agent.")
    print("=" * 50)

if __name__ == "__main__":
    main()