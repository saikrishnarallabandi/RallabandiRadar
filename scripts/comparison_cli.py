"""
Comparison CLI
Command-line interface for running IC vs Baseline comparisons
"""

import argparse
import json
import sys
from pathlib import Path
from typing import List

try:
    from comparison_framework import ComparisonFramework
    FRAMEWORK_AVAILABLE = True
except ImportError:
    FRAMEWORK_AVAILABLE = False
    print("Error: Comparison framework not available")


class ComparisonCLI:
    """Command-line interface for system comparisons"""
    
    def __init__(self):
        self.framework = None
        if FRAMEWORK_AVAILABLE:
            self.framework = ComparisonFramework()
    
    def run_single_comparison(self, topic: str, theme: str = "general", 
                            use_supervisor: bool = True):
        """Run single comparison via CLI"""
        if not self.framework:
            print("❌ Framework not available")
            return None
            
        print(f"🚀 Running single comparison")
        print(f"📝 Topic: {topic}")
        print(f"🏷️  Theme: {theme}")
        print(f"🧑‍💼 Supervisor Mode: {use_supervisor}")
        print("=" * 60)
        
        result = self.framework.run_single_comparison(topic, theme, use_supervisor)
        
        if result:
            self._display_comparison_result(result)
            return result
        else:
            print("❌ Comparison failed")
            return None
            return False
        
        print(f"🔬 Running single comparison")
        print(f"🎯 Topic: {topic}")
        print(f"🏷️  Theme: {theme}")
        
        result = self.framework.run_single_comparison(topic, theme)
        
        if result:
            self._display_comparison_result(result)
            return True
        else:
            print("❌ Comparison failed")
            return False
    
    def run_batch_comparison(self, num_topics: int = 3, themes: List[str] = None):
        """Run batch comparison via CLI"""
        if not self.framework:
            print("❌ Framework not available")
            return False
        
        if themes is None:
            themes = ["technology", "business", "science", "society"]
        
        print(f"🔄 Running batch comparison")
        print(f"📊 Topics per theme: {num_topics}")
        print(f"🏷️  Themes: {', '.join(themes)}")
        
        results = self.framework.run_batch_comparison(num_topics, themes)
        
        if results:
            print(f"\n✅ Batch comparison completed: {len(results)} comparisons")
            self._display_batch_summary(results)
            return True
        else:
            print("❌ Batch comparison failed")
            return False
    
    def run_comprehensive_analysis(self, num_samples: int = 20, use_supervisor: bool = True):
        """Run comprehensive analysis via CLI"""
        if not self.framework:
            print("❌ Framework not available")
            return False
            
        print(f"📊 Running comprehensive analysis")
        print(f"🔬 Sample size: {num_samples}")
        print(f"🧑‍💼 Supervisor Mode: {use_supervisor}")
        print("=" * 60)
        
        analysis = self.framework.run_comprehensive_analysis(num_samples, use_supervisor)
        
        if analysis:
            self._display_comprehensive_analysis(analysis)
            return True
        else:
            print("❌ Analysis failed")
            return False
    
    def _display_comparison_result(self, result):
        """Display single comparison result"""
        print(f"\n🏆 COMPARISON RESULT")
        print("=" * 40)
        print(f"Winner: {result.winner.upper()}")
        print(f"Overall Improvement: {result.overall_improvement:+.1f}%")
        print(f"Margin: {result.margin:.1f}")
        print(f"Significant: {result.significant_difference}")
        
        print(f"\n📊 Dimension Improvements:")
        print(f"   Coherence: {result.coherence_improvement:+.1f}%")
        print(f"   Novelty: {result.novelty_improvement:+.1f}%")
        print(f"   Accuracy: {result.accuracy_improvement:+.1f}%")
        print(f"   Readability: {result.readability_improvement:+.1f}%")
        
        print(f"\n📈 IC Scores:")
        print(f"   Coherence: {result.ic_scores.coherence:.1f}/10")
        print(f"   Novelty: {result.ic_scores.novelty:.1f}/10")
        print(f"   Accuracy: {result.ic_scores.accuracy:.1f}/10")
        print(f"   Readability: {result.ic_scores.readability:.1f}/10")
        print(f"   Overall: {result.ic_scores.overall_quality:.1f}/10")
        
        print(f"\n📉 Baseline Scores:")
        print(f"   Coherence: {result.baseline_scores.coherence:.1f}/10")
        print(f"   Novelty: {result.baseline_scores.novelty:.1f}/10")
        print(f"   Accuracy: {result.baseline_scores.accuracy:.1f}/10")
        print(f"   Readability: {result.baseline_scores.readability:.1f}/10")
        print(f"   Overall: {result.baseline_scores.overall_quality:.1f}/10")
    
    def _display_batch_summary(self, results):
        """Display batch comparison summary"""
        print(f"\n📊 BATCH SUMMARY")
        print("=" * 30)
        
        # Win rates
        ic_wins = sum(1 for r in results if r.winner == "ic")
        baseline_wins = sum(1 for r in results if r.winner == "baseline")
        ties = sum(1 for r in results if r.winner == "tie")
        total = len(results)
        
        print(f"IC Wins: {ic_wins}/{total} ({ic_wins/total*100:.1f}%)")
        print(f"Baseline Wins: {baseline_wins}/{total} ({baseline_wins/total*100:.1f}%)")
        print(f"Ties: {ties}/{total} ({ties/total*100:.1f}%)")
        
        # Average improvements
        if results:
            import statistics
            avg_improvements = {
                "coherence": statistics.mean([r.coherence_improvement for r in results]),
                "novelty": statistics.mean([r.novelty_improvement for r in results]),
                "accuracy": statistics.mean([r.accuracy_improvement for r in results]),
                "readability": statistics.mean([r.readability_improvement for r in results]),
                "overall": statistics.mean([r.overall_improvement for r in results])
            }
            
            print(f"\nAverage Improvements (IC vs Baseline):")
            for metric, improvement in avg_improvements.items():
                print(f"   {metric.capitalize()}: {improvement:+.1f}%")
        
        # Significance
        significant_count = sum(1 for r in results if r.significant_difference)
        print(f"\nSignificant Differences: {significant_count}/{total} ({significant_count/total*100:.1f}%)")
    
    def _display_comprehensive_analysis(self, analysis):
        """Display comprehensive analysis results"""
        print(f"\n📊 COMPREHENSIVE ANALYSIS")
        print("=" * 40)
        
        # Win rate analysis
        if "win_rate_analysis" in analysis:
            win_data = analysis["win_rate_analysis"]
            print(f"🏆 WIN RATE ANALYSIS:")
            print(f"   IC Wins: {win_data['ic_wins']}/{win_data['total_comparisons']}")
            print(f"   Win Rate: {win_data['win_rate']*100:.1f}%")
            print(f"   Statistically Dominant: {win_data['statistically_dominant']}")
            
            ci = win_data.get('confidence_interval_95', (0, 1))
            print(f"   95% CI: [{ci[0]*100:.1f}%, {ci[1]*100:.1f}%]")
        
        # Metric analysis
        print(f"\n📈 METRIC IMPROVEMENTS:")
        for metric in ["coherence", "novelty", "accuracy", "readability", "overall"]:
            if metric in analysis:
                data = analysis[metric]
                print(f"   {metric.capitalize()}:")
                print(f"     Mean: {data['mean_improvement']:+.1f}%")
                print(f"     Effect Size: {data['effect_size']:.2f}")
                print(f"     Practically Significant: {data['practically_significant']}")
                print(f"     Consistency: {data['consistency_rate']*100:.1f}%")
        
        # Significance summary
        if "significance_summary" in analysis:
            sig_data = analysis["significance_summary"]
            print(f"\n🔍 SIGNIFICANCE SUMMARY:")
            print(f"   Significant Results: {sig_data['significant_differences']} ({sig_data['significance_rate']*100:.1f}%)")
            print(f"   Average Confidence: {sig_data['average_confidence']:.2f}")
            print(f"   High Confidence: {sig_data['high_confidence_results']}")
    
    def interactive_mode(self):
        """Run interactive CLI mode"""
        print("🔬 IC vs Baseline Comparison Tool")
        print("=" * 40)
        
        if not self.framework:
            print("❌ Framework not initialized. Exiting.")
            return
        
        while True:
            print("\nSelect comparison type:")
            print("1. Single topic comparison")
            print("2. Batch comparison (multiple topics)")
            print("3. Comprehensive analysis (statistical)")
            print("4. Exit")
            
            try:
                choice = input("\nEnter choice (1-4): ").strip()
                
                if choice == "1":
                    topic = input("Enter topic: ").strip()
                    if not topic:
                        print("❌ Topic required")
                        continue
                    
                    theme = input("Enter theme (or press Enter for 'general'): ").strip()
                    if not theme:
                        theme = "general"
                    
                    self.run_single_comparison(topic, theme)
                
                elif choice == "2":
                    try:
                        num_topics = int(input("Topics per theme (default 3): ").strip() or "3")
                    except ValueError:
                        num_topics = 3
                    
                    themes_input = input("Themes (comma-separated, or Enter for all): ").strip()
                    if themes_input:
                        themes = [t.strip() for t in themes_input.split(",")]
                    else:
                        themes = None
                    
                    self.run_batch_comparison(num_topics, themes)
                
                elif choice == "3":
                    try:
                        num_samples = int(input("Sample size (default 20): ").strip() or "20")
                    except ValueError:
                        num_samples = 20
                    
                    self.run_comprehensive_analysis(num_samples)
                
                elif choice == "4":
                    print("👋 Goodbye!")
                    break
                
                else:
                    print("❌ Invalid choice. Please enter 1-4.")
            
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Compare IC vs Baseline post generation systems",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python comparison_cli.py

  # Single comparison
  python comparison_cli.py --single "Future of AI" --theme technology

  # Batch comparison
  python comparison_cli.py --batch --topics 5 --themes technology,business

  # Comprehensive analysis
  python comparison_cli.py --comprehensive --samples 30
        """
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    
    parser.add_argument(
        "--single", "-s",
        type=str,
        help="Run single comparison with specified topic"
    )
    
    parser.add_argument(
        "--theme", "-t",
        type=str,
        default="general",
        help="Theme for single comparison (default: general)"
    )
    
    parser.add_argument(
        "--batch", "-b",
        action="store_true",
        help="Run batch comparison"
    )
    
    parser.add_argument(
        "--topics",
        type=int,
        default=3,
        help="Number of topics per theme for batch (default: 3)"
    )
    
    parser.add_argument(
        "--themes",
        type=str,
        help="Comma-separated themes for batch (default: all)"
    )
    
    parser.add_argument(
        "--comprehensive", "-c",
        action="store_true",
        help="Run comprehensive statistical analysis"
    )
    
    parser.add_argument(
        "--samples",
        type=int,
        default=20,
        help="Sample size for comprehensive analysis (default: 20)"
    )
    
    parser.add_argument(
        "--supervisor",
        action="store_true",
        default=True,
        help="Use supervisor agent for orchestration (default: True)"
    )
    
    parser.add_argument(
        "--no-supervisor",
        action="store_true",
        help="Disable supervisor agent (use linear workflow)"
    )
    
    args = parser.parse_args()
    
    # Determine supervisor mode
    use_supervisor = args.supervisor and not args.no_supervisor
    
    # Initialize CLI
    cli = ComparisonCLI()
    
    if not FRAMEWORK_AVAILABLE:
        print("❌ Comparison framework not available. Please check dependencies.")
        sys.exit(1)
    
    # Determine mode
    if args.interactive or (not args.single and not args.batch and not args.comprehensive):
        cli.interactive_mode()
    
    elif args.single:
        success = cli.run_single_comparison(args.single, args.theme, use_supervisor)
        sys.exit(0 if success else 1)
    
    elif args.batch:
        themes = None
        if args.themes:
            themes = [t.strip() for t in args.themes.split(",")]
        
        success = cli.run_batch_comparison(args.topics, themes)
        sys.exit(0 if success else 1)
    
    elif args.comprehensive:
        success = cli.run_comprehensive_analysis(args.samples, use_supervisor)
        sys.exit(0 if success else 1)
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()