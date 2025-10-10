"""
Comprehensive Comparison Framework
Orchestrates IC vs Baseline testing with automated evaluation and statistical analysis
"""

import json
import time
import random
import statistics
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from pathlib import Path

# Import our systems
try:
    from fc_workflow import FCPostGenerationWorkflow
    FC_AVAILABLE = True
except ImportError:
    FC_AVAILABLE = False
    print("Warning: FC workflow not available")

try:
    from baseline_system import BaselinePostGenerator
    BASELINE_AVAILABLE = True
except ImportError:
    BASELINE_AVAILABLE = False
    print("Warning: Baseline system not available")

try:
    from evaluation_system import ComparativeAnalyzer, ComparisonResult
    EVALUATION_AVAILABLE = True
except ImportError:
    EVALUATION_AVAILABLE = False
    print("Warning: Evaluation system not available")


class ComparisonFramework:
    """Comprehensive framework for comparing IC vs Baseline systems"""
    
    def __init__(self, model_name: str = "qwen3:8b", output_dir: str = None):
        self.model_name = model_name
        if output_dir is None:
            # Default to project root analysis directory
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.output_dir = Path(os.path.join(project_root, "analysis"))
        else:
            self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize systems
        self.ic_generator = None
        self.baseline_generator = None
        self.analyzer = None
        
        self._initialize_systems()
        
        # Test topics across different categories
        self.test_topics = {
            "technology": [
                "The future of quantum computing in everyday applications",
                "How edge AI will transform mobile computing",
                "Blockchain beyond cryptocurrency: practical applications",
                "The rise of neuromorphic computing architectures",
                "5G networks and their impact on IoT ecosystems"
            ],
            "business": [
                "Remote work's long-term impact on corporate culture",
                "Subscription economy vs traditional business models",
                "The gig economy and future of employment",
                "ESG investing and its influence on startup funding",
                "Supply chain resilience in a globalized world"
            ],
            "science": [
                "CRISPR technology and personalized medicine advances",
                "Climate engineering solutions for global warming",
                "The microbiome's role in mental health research",
                "Space exploration and asteroid mining economics",
                "Synthetic biology applications in manufacturing"
            ],
            "society": [
                "Digital privacy in the age of AI surveillance", 
                "Social media's impact on democratic processes",
                "Universal basic income pilot program results",
                "Generational differences in technology adoption",
                "Urban planning for climate change adaptation"
            ]
        }
    
    def _initialize_systems(self):
        """Initialize all comparison systems"""
        global FC_AVAILABLE, BASELINE_AVAILABLE, EVALUATION_AVAILABLE
        
        print("🔧 Initializing Comparison Framework")
        
        # Initialize FC system
        if FC_AVAILABLE:
            try:
                self.ic_generator = FCPostGenerationWorkflow(model_name=self.model_name)
                print("✅ IC system initialized")
            except Exception as e:
                print(f"❌ Failed to initialize IC system: {e}")
                FC_AVAILABLE = False
        
        # Initialize Baseline system  
        if BASELINE_AVAILABLE:
            try:
                self.baseline_generator = BaselinePostGenerator(model_name=self.model_name)
                print("✅ Baseline system initialized")
            except Exception as e:
                print(f"❌ Failed to initialize Baseline system: {e}")
                BASELINE_AVAILABLE = False
        
        # Initialize Evaluation system
        if EVALUATION_AVAILABLE:
            try:
                self.analyzer = ComparativeAnalyzer(judge_model=self.model_name)
                print("✅ Evaluation system initialized")
            except Exception as e:
                print(f"❌ Failed to initialize Evaluation system: {e}")
                EVALUATION_AVAILABLE = False
        
        # Check if we can proceed
        if not all([FC_AVAILABLE, BASELINE_AVAILABLE, EVALUATION_AVAILABLE]):
            print("⚠️  Some systems unavailable - comparison may be limited")
    
    def run_single_comparison(self, topic: str, theme: str = "general") -> Optional[ComparisonResult]:
        """Run single topic comparison between IC and Baseline"""
        
        print(f"\n🔬 SINGLE COMPARISON")
        print(f"🎯 Topic: {topic}")
        print(f"🏷️  Theme: {theme}")
        print("=" * 60)
        
        if not all([self.ic_generator, self.baseline_generator, self.analyzer]):
            print("❌ Cannot run comparison - systems not initialized")
            return None
        
        try:
            # Generate IC post
            print("🪙 Generating IC System Post...")
            ic_start = time.time()
            ic_result = self.ic_generator.generate_post(topic, theme)
            ic_time = time.time() - ic_start
            
            if not ic_result.get("success"):
                print("❌ IC generation failed")
                return None
            
            ic_post = ic_result["final_post"]
            ic_metadata = {
                "generation_time": ic_time,
                "fc_economics": ic_result.get("fc_economics", {}),
                "completed_steps": len(ic_result.get("completed_steps", [])),
                "errors": len(ic_result.get("errors", [])),
                "system_type": "intelligence_credits",
                "workflow_type": ic_result.get("metadata", {}).get("workflow_type", "unknown")
            }
            
            print(f"✅ IC post generated ({ic_time:.1f}s)")
            
            # Generate Baseline post
            print("📊 Generating Baseline System Post...")
            baseline_start = time.time()
            baseline_result = self.baseline_generator.generate_post(topic, theme)
            baseline_time = time.time() - baseline_start
            
            if not baseline_result.get("success"):
                print("❌ Baseline generation failed")
                return None
            
            baseline_post = baseline_result["final_post"]
            baseline_metadata = {
                "generation_time": baseline_time,
                "performance_metrics": baseline_result.get("performance_metrics", {}),
                "completed_steps": len(baseline_result.get("completed_steps", [])),
                "errors": len(baseline_result.get("errors", [])),
                "system_type": "baseline"
            }
            
            print(f"✅ Baseline post generated ({baseline_time:.1f}s)")
            
            # Save both posts for reference
            self._save_comparison_posts(topic, theme, ic_result, baseline_result)
            
            # Compare posts
            print("🧑‍⚖️ Running LLM Evaluation...")
            comparison = self.analyzer.compare_posts(
                ic_post, baseline_post, topic, theme,
                ic_metadata, baseline_metadata
            )
            
            print(f"✅ Comparison completed")
            return comparison
            
        except Exception as e:
            print(f"❌ Single comparison failed: {str(e)}")
            return None
    
    def run_batch_comparison(self, num_topics_per_theme: int = 3, 
                           themes: List[str] = None) -> List[ComparisonResult]:
        """Run batch comparison across multiple topics and themes"""
        
        if themes is None:
            themes = list(self.test_topics.keys())
        
        print(f"\n🔄 BATCH COMPARISON")
        print(f"🏷️  Themes: {themes}")
        print(f"📊 Topics per theme: {num_topics_per_theme}")
        print(f"📈 Total comparisons: {len(themes) * num_topics_per_theme}")
        print("=" * 60)
        
        all_results = []
        batch_start_time = time.time()
        
        for theme in themes:
            print(f"\n🏷️  THEME: {theme.upper()}")
            print("-" * 40)
            
            # Select random topics for this theme
            available_topics = self.test_topics.get(theme, [])
            if len(available_topics) < num_topics_per_theme:
                print(f"⚠️  Only {len(available_topics)} topics available for {theme}")
                selected_topics = available_topics
            else:
                selected_topics = random.sample(available_topics, num_topics_per_theme)
            
            theme_results = []
            
            for i, topic in enumerate(selected_topics, 1):
                print(f"\n📋 {theme.upper()} {i}/{len(selected_topics)}: {topic[:50]}...")
                
                result = self.run_single_comparison(topic, theme)
                if result:
                    theme_results.append(result)
                    all_results.append(result)
                    print(f"✅ Comparison {i} completed")
                else:
                    print(f"❌ Comparison {i} failed")
            
            # Theme summary
            if theme_results:
                self._summarize_theme_results(theme, theme_results)
        
        batch_time = time.time() - batch_start_time
        
        print(f"\n🎉 BATCH COMPARISON COMPLETED")
        print(f"⏱️  Total time: {batch_time:.1f} seconds")
        print(f"✅ Successful comparisons: {len(all_results)}")
        
        if all_results:
            self._analyze_batch_results(all_results)
            self._save_comprehensive_report(all_results, batch_time)
        
        return all_results
    
    def run_comprehensive_analysis(self, num_samples: int = 20) -> Dict:
        """Run comprehensive analysis with statistical validation"""
        
        print(f"\n📊 COMPREHENSIVE ANALYSIS")
        print(f"🔬 Sample size: {num_samples}")
        print(f"📈 Statistical validation included")
        print("=" * 60)
        
        # Distribute samples across themes
        themes = list(self.test_topics.keys())
        samples_per_theme = max(1, num_samples // len(themes))
        
        # Run batch comparison
        results = self.run_batch_comparison(samples_per_theme, themes)
        
        if not results:
            print("❌ No successful comparisons for analysis")
            return {}
        
        # Perform statistical analysis
        analysis = self._perform_statistical_analysis(results)
        
        # Generate comprehensive report
        report = {
            "summary": analysis,
            "detailed_results": [result.__dict__ if hasattr(result, '__dict__') else result for result in results],
            "methodology": self._get_methodology_info(),
            "validation": self._validate_results(results)
        }
        
        # Save comprehensive report
        report_file = self._save_comprehensive_report(results, 0, analysis)
        print(f"📄 Comprehensive analysis saved to: {report_file}")
        
        return analysis
    
    def _summarize_theme_results(self, theme: str, results: List[ComparisonResult]):
        """Summarize results for a specific theme"""
        print(f"\n📊 {theme.upper()} THEME SUMMARY")
        print("-" * 30)
        
        if not results:
            print("No successful comparisons")
            return
        
        # Calculate averages for this theme
        avg_improvements = {
            "coherence": statistics.mean([r.coherence_improvement for r in results]),
            "novelty": statistics.mean([r.novelty_improvement for r in results]),
            "accuracy": statistics.mean([r.accuracy_improvement for r in results]),
            "readability": statistics.mean([r.readability_improvement for r in results]),
            "overall": statistics.mean([r.overall_improvement for r in results])
        }
        
        # Win rates
        ic_wins = sum(1 for r in results if r.winner == "ic")
        
        print(f"IC Win Rate: {ic_wins}/{len(results)} ({ic_wins/len(results)*100:.1f}%)")
        print(f"Average Improvements:")
        for metric, improvement in avg_improvements.items():
            print(f"  {metric.capitalize()}: {improvement:+.1f}%")
    
    def _analyze_batch_results(self, results: List[ComparisonResult]):
        """Analyze aggregated batch results"""
        print(f"\n📊 AGGREGATE ANALYSIS")
        print("=" * 40)
        
        # Overall statistics
        total_comparisons = len(results)
        ic_wins = sum(1 for r in results if r.winner == "ic")
        baseline_wins = sum(1 for r in results if r.winner == "baseline")
        ties = sum(1 for r in results if r.winner == "tie")
        
        print(f"📈 OVERALL RESULTS ({total_comparisons} comparisons):")
        print(f"   IC Wins: {ic_wins} ({ic_wins/total_comparisons*100:.1f}%)")
        print(f"   Baseline Wins: {baseline_wins} ({baseline_wins/total_comparisons*100:.1f}%)")
        print(f"   Ties: {ties} ({ties/total_comparisons*100:.1f}%)")
        
        # Average improvements
        improvements = {
            "coherence": [r.coherence_improvement for r in results],
            "novelty": [r.novelty_improvement for r in results],
            "accuracy": [r.accuracy_improvement for r in results],
            "readability": [r.readability_improvement for r in results],
            "overall": [r.overall_improvement for r in results]
        }
        
        print(f"\n📊 AVERAGE IMPROVEMENTS (IC vs Baseline):")
        for metric, values in improvements.items():
            mean_val = statistics.mean(values)
            std_val = statistics.stdev(values) if len(values) > 1 else 0
            print(f"   {metric.capitalize()}: {mean_val:+.1f}% ± {std_val:.1f}%")
        
        # Confidence analysis
        significant_count = sum(1 for r in results if r.significant_difference)
        avg_confidence = statistics.mean([r.confidence_level for r in results])
        
        print(f"\n🔍 STATISTICAL CONFIDENCE:")
        print(f"   Significant differences: {significant_count}/{total_comparisons} ({significant_count/total_comparisons*100:.1f}%)")
        print(f"   Average confidence: {avg_confidence:.2f}")
    
    def _perform_statistical_analysis(self, results: List[ComparisonResult]) -> Dict:
        """Perform comprehensive statistical analysis"""
        
        if len(results) < 3:
            return {"error": "Insufficient data for statistical analysis"}
        
        # Extract improvement data
        improvements = {
            "coherence": [r.coherence_improvement for r in results],
            "novelty": [r.novelty_improvement for r in results],
            "accuracy": [r.accuracy_improvement for r in results],
            "readability": [r.readability_improvement for r in results],
            "overall": [r.overall_improvement for r in results]
        }
        
        # Statistical analysis for each metric
        analysis = {}
        
        for metric, values in improvements.items():
            # Basic statistics
            mean_improvement = statistics.mean(values)
            median_improvement = statistics.median(values)
            std_dev = statistics.stdev(values) if len(values) > 1 else 0
            
            # Effect size (Cohen's d approximation)
            effect_size = abs(mean_improvement) / (std_dev + 0.001)  # Add small value to avoid division by zero
            
            # Practical significance (>5% improvement)
            practically_significant = abs(mean_improvement) > 5.0
            
            # Consistency (how many results show improvement)
            positive_improvements = sum(1 for v in values if v > 0)
            consistency_rate = positive_improvements / len(values)
            
            analysis[metric] = {
                "mean_improvement": mean_improvement,
                "median_improvement": median_improvement,
                "standard_deviation": std_dev,
                "effect_size": effect_size,
                "practically_significant": practically_significant,
                "consistency_rate": consistency_rate,
                "positive_improvements": positive_improvements,
                "total_samples": len(values),
                "min_improvement": min(values),
                "max_improvement": max(values)
            }
        
        # Overall win rate analysis
        ic_wins = sum(1 for r in results if r.winner == "ic")
        win_rate = ic_wins / len(results)
        
        analysis["win_rate_analysis"] = {
            "ic_wins": ic_wins,
            "total_comparisons": len(results),
            "win_rate": win_rate,
            "statistically_dominant": win_rate > 0.6,  # >60% win rate
            "confidence_interval_95": self._calculate_confidence_interval(win_rate, len(results))
        }
        
        # Significance summary
        significant_results = [r for r in results if r.significant_difference]
        analysis["significance_summary"] = {
            "significant_differences": len(significant_results),
            "significance_rate": len(significant_results) / len(results),
            "average_confidence": statistics.mean([r.confidence_level for r in results]),
            "high_confidence_results": sum(1 for r in results if r.confidence_level > 0.8)
        }
        
        return analysis
    
    def _calculate_confidence_interval(self, p: float, n: int, confidence: float = 0.95) -> Tuple[float, float]:
        """Calculate confidence interval for proportion"""
        import math
        
        # Wilson score interval (more accurate for small samples)
        z = 1.96  # 95% confidence
        denominator = 1 + z**2/n
        centre = (p + z**2/(2*n)) / denominator
        
        adjustment = z * math.sqrt((p*(1-p) + z**2/(4*n))/n) / denominator
        
        return (max(0, centre - adjustment), min(1, centre + adjustment))
    
    def _validate_results(self, results: List[ComparisonResult]) -> Dict:
        """Validate the reliability of results"""
        validation = {
            "sample_size_adequate": len(results) >= 10,
            "confidence_levels_acceptable": statistics.mean([r.confidence_level for r in results]) > 0.6,
            "results_consistent": True,  # Placeholder for consistency checks
            "no_extreme_outliers": True  # Placeholder for outlier detection
        }
        
        # Check for extreme outliers in overall improvement
        overall_improvements = [r.overall_improvement for r in results]
        if overall_improvements:
            q1 = statistics.quantiles(overall_improvements, n=4)[0]
            q3 = statistics.quantiles(overall_improvements, n=4)[2]
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            
            outliers = [v for v in overall_improvements if v < lower_bound or v > upper_bound]
            validation["no_extreme_outliers"] = len(outliers) < len(results) * 0.1  # <10% outliers
            validation["outlier_count"] = len(outliers)
        
        validation["overall_reliability"] = all([
            validation["sample_size_adequate"],
            validation["confidence_levels_acceptable"],
            validation["no_extreme_outliers"]
        ])
        
        return validation
    
    def _get_methodology_info(self) -> Dict:
        """Get information about the methodology used"""
        return {
            "ic_system": {
                "description": "Intelligence Credits multi-agent system with economic incentives",
                "agents": ["ConceptAgent", "ResearchAgent", "SynthesisAgent", "CritiqueAgent", "PublicationAgent"],
                "model": self.model_name,
                "economic_mechanism": "Virtual currency with earning/spending for quality incentives"
            },
            "baseline_system": {
                "description": "Standard multi-agent system without economic incentives",
                "agents": ["ConceptAgent", "ResearchAgent", "SynthesisAgent", "PublicationAgent"],
                "model": self.model_name,
                "mechanism": "Sequential workflow without economic constraints"
            },
            "evaluation": {
                "judge_model": self.model_name,
                "metrics": ["coherence", "novelty", "accuracy", "readability"],
                "scoring_scale": "0-10 for each metric",
                "evaluation_type": "LLM-as-a-judge with detailed rubric"
            },
            "statistical_analysis": {
                "significance_test": "Effect size and consistency analysis",
                "confidence_intervals": "95% Wilson score intervals",
                "outlier_detection": "IQR-based outlier identification"
            }
        }
    
    def _save_comparison_posts(self, topic: str, theme: str, ic_result: Dict, baseline_result: Dict):
        """Save both posts for detailed comparison"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        topic_slug = "".join(c if c.isalnum() else "_" for c in topic)[:50]
        
        # Create comparison directory
        comp_dir = self.output_dir / "comparisons" / f"{timestamp}_{topic_slug}"
        comp_dir.mkdir(parents=True, exist_ok=True)
        
        # Save IC post
        with open(comp_dir / "ic_post.md", 'w', encoding='utf-8') as f:
            f.write(ic_result.get("final_post", "IC generation failed"))
        
        # Save Baseline post
        with open(comp_dir / "baseline_post.md", 'w', encoding='utf-8') as f:
            f.write(baseline_result.get("final_post", "Baseline generation failed"))
        
        # Save metadata
        metadata = {
            "topic": topic,
            "theme": theme,
            "timestamp": timestamp,
            "ic_metadata": ic_result.get("performance_metrics", {}),
            "baseline_metadata": baseline_result.get("performance_metrics", {})
        }
        
        with open(comp_dir / "metadata.json", 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
    
    def _save_comprehensive_report(self, results: List[ComparisonResult], 
                                 execution_time: float, analysis: Dict = None) -> str:
        """Save comprehensive analysis report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"comprehensive_analysis_{timestamp}.json"
        
        # Compile comprehensive report
        report = {
            "metadata": {
                "generation_time": datetime.now().isoformat(),
                "execution_time_seconds": execution_time,
                "total_comparisons": len(results),
                "model_used": self.model_name,
                "framework_version": "1.0"
            },
            "methodology": self._get_methodology_info(),
            "statistical_analysis": analysis or {},
            "individual_results": [
                {
                    "comparison_id": r.comparison_id,
                    "topic": r.topic,
                    "theme": r.theme,
                    "winner": r.winner,
                    "improvements": {
                        "coherence": r.coherence_improvement,
                        "novelty": r.novelty_improvement,
                        "accuracy": r.accuracy_improvement,
                        "readability": r.readability_improvement,
                        "overall": r.overall_improvement
                    },
                    "scores": {
                        "ic": {
                            "coherence": r.ic_scores.coherence,
                            "novelty": r.ic_scores.novelty,
                            "accuracy": r.ic_scores.accuracy,
                            "readability": r.ic_scores.readability,
                            "overall": r.ic_scores.overall_quality
                        },
                        "baseline": {
                            "coherence": r.baseline_scores.coherence,
                            "novelty": r.baseline_scores.novelty,
                            "accuracy": r.baseline_scores.accuracy,
                            "readability": r.baseline_scores.readability,
                            "overall": r.baseline_scores.overall_quality
                        }
                    },
                    "significance": {
                        "significant_difference": r.significant_difference,
                        "confidence_level": r.confidence_level,
                        "margin": r.margin
                    }
                } for r in results
            ]
        }
        
        # Save report
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        return str(report_file)


if __name__ == "__main__":
    print("🔬 Comprehensive Comparison Framework")
    print("=" * 50)
    
    # Initialize framework
    framework = ComparisonFramework()
    
    # Run single test comparison
    print("\n🧪 Running single test comparison...")
    test_result = framework.run_single_comparison(
        "The Future of AI Economic Incentive Systems",
        "technology"
    )
    
    if test_result:
        print(f"✅ Test comparison successful")
        print(f"🏆 Winner: {test_result.winner}")
        print(f"📈 Overall improvement: {test_result.overall_improvement:+.1f}%")
    else:
        print("❌ Test comparison failed")
    
    # Optionally run small batch test
    print(f"\n🔄 Running small batch test (2 topics per theme)...")
    batch_results = framework.run_batch_comparison(num_topics_per_theme=1)
    
    if batch_results:
        print(f"✅ Batch test completed: {len(batch_results)} comparisons")
    else:
        print("❌ Batch test failed")
    
    print(f"\n🎉 Framework testing completed")