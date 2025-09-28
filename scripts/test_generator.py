#!/usr/bin/env python3
"""
Test the post generation system
"""

import os
import sys

def test_imports():
    """Test if required modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        import requests
        print("✅ requests")
    except ImportError:
        print("❌ requests - run: pip install requests")
        return False
    
    try:
        import ollama
        print("✅ ollama")
    except ImportError:
        print("❌ ollama - run: pip install ollama")
        return False
    
    return True

def test_ollama_connection():
    """Test connection to Ollama"""
    print("\n🔌 Testing Ollama connection...")
    
    try:
        import ollama
        client = ollama.Client()
        models = client.list()
        print("✅ Ollama connected")
        
        # Handle different response formats
        if 'models' in models:
            model_names = [model.get('name', model.get('model', '')) for model in models['models']]
        else:
            # Fallback for different response format
            model_names = []
            
        if 'qwen3:0.6b' in model_names:
            print("✅ qwen3:0.6b model available")
        else:
            print("⚠️  qwen3:0.6b not found. Available models:")
            for name in model_names[:5]:  # Show first 5
                if name:  # Only show non-empty names
                    print(f"   - {name}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ollama connection failed: {e}")
        print("💡 Try:")
        print("   1. Start Ollama: ollama serve")
        print("   2. Pull model: ollama pull qwen3:0.6b")
        return False

def test_simple_generation():
    """Test a simple generation"""
    print("\n📝 Testing simple generation...")
    
    try:
        # Add current directory to path
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        
        from simple_post_generator import SimplePostGenerator
        
        generator = SimplePostGenerator(model_name="qwen3:0.6b")
        print("✅ Generator initialized")
        
        # Test a simple LLM call
        response = generator._call_llm("Write a short test message about AI.", "You are a helpful assistant.")
        
        if response and len(response) > 10 and "error" not in response.lower():
            print("✅ LLM call successful")
            print(f"📝 Sample response: {response[:100]}...")
            return True
        else:
            print(f"❌ LLM call failed: {response}")
            return False
            
    except Exception as e:
        print(f"❌ Generation test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing Rallabandi Radar Post Generator")
    print("="*50)
    
    all_good = True
    
    # Test imports
    if not test_imports():
        all_good = False
    
    # Test Ollama
    if not test_ollama_connection():
        all_good = False
    
    # Test generation
    if not test_simple_generation():
        all_good = False
    
    print("\n" + "="*50)
    if all_good:
        print("🎉 All tests passed! System ready for post generation.")
        print("\nTo generate a post:")
        print("   python scripts/post_cli.py --interactive")
    else:
        print("❌ Some tests failed. Please fix issues before proceeding.")
        print("\nSetup help:")
        print("   ./setup.sh")
    print("="*50)

if __name__ == "__main__":
    main()