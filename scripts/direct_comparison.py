#!/usr/bin/env python3
"""
Direct comparison of already generated IC vs Baseline posts
"""

import os
import json
import sys
from datetime import datetime

import sys
import os
import json
from pathlib import Path

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from evaluation_system import ComparativeAnalyzer

def compare_existing_posts(ic_post_path: str, baseline_post_path: str, topic: str):
    """Compare two existing posts using LLM judge"""
    
    # Convert to absolute paths
    ic_post_path = os.path.abspath(ic_post_path)
    baseline_post_path = os.path.abspath(baseline_post_path)
    
    print(f"🔬 DIRECT POST COMPARISON")
    print(f"🎯 Topic: {topic}")
    print(f"📄 IC Post: {ic_post_path}")
    print(f"📄 Baseline Post: {baseline_post_path}")
    print("=" * 60)
    
    # Read posts
    try:
        with open(ic_post_path, 'r', encoding='utf-8') as f:
            ic_post = f.read()
        print(f"✅ IC post loaded ({len(ic_post)} characters)")
    except Exception as e:
        print(f"❌ Failed to read IC post: {e}")
        return None
    
    try:
        with open(baseline_post_path, 'r', encoding='utf-8') as f:
            baseline_post = f.read()
        print(f"✅ Baseline post loaded ({len(baseline_post)} characters)")
    except Exception as e:
        print(f"❌ Failed to read baseline post: {e}")
        return None
    
    # Initialize analyzer
    try:
        analyzer = ComparativeAnalyzer()
        print(f"✅ LLM judge initialized")
    except Exception as e:
        print(f"❌ Failed to initialize analyzer: {e}")
        return None
    
    # Create dummy metadata
    ic_metadata = {
        "system_type": "intelligence_credits",
        "source_file": ic_post_path
    }
    
    baseline_metadata = {
        "system_type": "baseline", 
        "source_file": baseline_post_path
    }
    
    # Run comparison
    print(f"\n🧑‍⚖️ Running LLM-as-a-Judge Evaluation...")
    
    try:
        result = analyzer.compare_posts(
            ic_post, baseline_post, topic, "technology",
            ic_metadata, baseline_metadata
        )
        
        print(f"\n✅ COMPARISON COMPLETED!")
        return result
        
    except Exception as e:
        print(f"❌ Comparison failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def find_latest_comparison():
    """Find the most recent comparison directory"""
    base_dir = Path("analysis/comparisons")
    
    if not base_dir.exists():
        return None, None, None
    
    # Find latest comparison directory
    comparison_dirs = [d for d in base_dir.iterdir() if d.is_dir()]
    if not comparison_dirs:
        return None, None, None
    
    latest_dir = max(comparison_dirs, key=lambda x: x.name)
    
    ic_post = latest_dir / "ic_post.md"
    baseline_post = latest_dir / "baseline_post.md"
    
    if ic_post.exists() and baseline_post.exists():
        # Extract topic from directory name
        topic = latest_dir.name.split("_", 3)[-1].replace("_", " ")
        return str(ic_post), str(baseline_post), topic
    
    return None, None, None

def main():
    """Main function"""
    print("🔬 Direct Post Comparison Tool")
    print("=" * 50)
    
    # Check for command line arguments
    if len(sys.argv) >= 4:
        ic_post_path = os.path.abspath(sys.argv[1])
        baseline_post_path = os.path.abspath(sys.argv[2])
        topic = sys.argv[3]
        
        # Verify files exist
        if not os.path.exists(ic_post_path):
            print(f"❌ IC post file not found: {ic_post_path}")
            return
        
        if not os.path.exists(baseline_post_path):
            print(f"❌ Baseline post file not found: {baseline_post_path}")
            return
            
    else:
        # Try to find latest comparison automatically
        print("🔍 Looking for latest comparison posts...")
        ic_post_path, baseline_post_path, topic = find_latest_comparison()
        
        if not ic_post_path:
            print("❌ No comparison posts found")
            print("Usage: python3 direct_comparison.py <ic_post.md> <baseline_post.md> <topic>")
            return
        
        # Convert to absolute paths
        ic_post_path = os.path.abspath(ic_post_path)
        baseline_post_path = os.path.abspath(baseline_post_path)
        
        print(f"✅ Found latest comparison: {topic}")
        print(f"   IC post: {ic_post_path}")
        print(f"   Baseline post: {baseline_post_path}")
    
    # Run comparison
    result = compare_existing_posts(ic_post_path, baseline_post_path, topic)
    
    if result:
        print(f"\n📊 FINAL COMPARISON RESULTS")
        print("=" * 50)
        print(f"🏆 Winner: {result.winner.upper()}")
        print(f"📈 Overall Improvement: {result.overall_improvement:+.1f}%")
        print(f"🔍 Statistically Significant: {result.significant_difference}")
        print(f"🎯 Confidence Level: {result.confidence_level:.2f}")
        
        print(f"\n📊 Detailed Improvements (IC vs Baseline):")
        print(f"   Coherence: {result.coherence_improvement:+.1f}%")
        print(f"   Novelty: {result.novelty_improvement:+.1f}%") 
        print(f"   Accuracy: {result.accuracy_improvement:+.1f}%")
        print(f"   Readability: {result.readability_improvement:+.1f}%")
        
        print(f"\n📈 IC System Scores:")
        print(f"   Coherence: {result.ic_scores.coherence:.1f}/10")
        print(f"   Novelty: {result.ic_scores.novelty:.1f}/10")
        print(f"   Accuracy: {result.ic_scores.accuracy:.1f}/10")
        print(f"   Readability: {result.ic_scores.readability:.1f}/10")
        print(f"   Overall: {result.ic_scores.overall_quality:.1f}/10")
        
        print(f"\n📉 Baseline System Scores:")
        print(f"   Coherence: {result.baseline_scores.coherence:.1f}/10")
        print(f"   Novelty: {result.baseline_scores.novelty:.1f}/10")
        print(f"   Accuracy: {result.baseline_scores.accuracy:.1f}/10")
        print(f"   Readability: {result.baseline_scores.readability:.1f}/10")
        print(f"   Overall: {result.baseline_scores.overall_quality:.1f}/10")
        
            # Save comparison report
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(project_root, "posts", "comparisons")
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    report_file = os.path.join(output_dir, f"direct_comparison_{timestamp}.json")

if __name__ == "__main__":
    main()