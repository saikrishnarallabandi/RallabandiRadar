#!/usr/bin/env python3
"""
Quick test to verify the comparison framework fix
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_ic_system():
    """Test IC system return format"""
    print("🧪 Testing IC System...")
    
    try:
        from fc_workflow import FCPostGenerationWorkflow
        
        workflow = FCPostGenerationWorkflow()
        
        # Quick test
        result = workflow.generate_post("Test topic for format check", "test")
        
        print(f"✅ IC system result keys: {list(result.keys())}")
        
        # Check expected keys
        expected_keys = ['success', 'final_post', 'fc_economics', 'metadata']
        missing_keys = [key for key in expected_keys if key not in result]
        
        if missing_keys:
            print(f"⚠️  Missing keys: {missing_keys}")
        else:
            print("✅ All expected keys present")
            
        return result
        
    except Exception as e:
        print(f"❌ IC system test failed: {e}")
        return None

def test_baseline_system():
    """Test baseline system return format"""
    print("\n🧪 Testing Baseline System...")
    
    try:
        from baseline_system import BaselinePostGenerator
        
        generator = BaselinePostGenerator()
        
        # Quick test
        result = generator.generate_post("Test topic for format check", "test")
        
        print(f"✅ Baseline system result keys: {list(result.keys())}")
        
        # Check expected keys
        expected_keys = ['success', 'final_post', 'performance_metrics', 'metadata']
        missing_keys = [key for key in expected_keys if key not in result]
        
        if missing_keys:
            print(f"⚠️  Missing keys: {missing_keys}")
        else:
            print("✅ All expected keys present")
            
        return result
        
    except Exception as e:
        print(f"❌ Baseline system test failed: {e}")
        return None

def test_comparison_integration():
    """Test the comparison framework integration"""
    print("\n🧪 Testing Comparison Integration...")
    
    try:
        from comparison_framework import ComparisonFramework
        
        framework = ComparisonFramework()
        
        # This should work now
        print("✅ Comparison framework initialized successfully")
        
        # Test if we can access the systems
        if framework.ic_generator and framework.baseline_generator and framework.analyzer:
            print("✅ All subsystems available")
            return True
        else:
            print("⚠️  Some subsystems unavailable")
            return False
            
    except Exception as e:
        print(f"❌ Comparison integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Quick Comparison Framework Test")
    print("=" * 50)
    
    # Test individual systems
    ic_result = test_ic_system()
    baseline_result = test_baseline_system()
    integration_ok = test_comparison_integration()
    
    print("\n" + "=" * 50)
    print("🎯 TEST SUMMARY")
    print("=" * 50)
    
    if ic_result:
        print("✅ IC system: PASS")
    else:
        print("❌ IC system: FAIL")
    
    if baseline_result:
        print("✅ Baseline system: PASS")
    else:
        print("❌ Baseline system: FAIL")
    
    if integration_ok:
        print("✅ Integration: PASS")
    else:
        print("❌ Integration: FAIL")
    
    if all([ic_result, baseline_result, integration_ok]):
        print("\n🎉 ALL TESTS PASSED - Ready for comparison!")
    else:
        print("\n⚠️  Some tests failed - check output above")