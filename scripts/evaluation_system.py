"""
LLM-as-a-Judge Evaluation System
Automated scoring for comparing IC vs Baseline post generation systems
"""

import json
import time
import statistics
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("Warning: Ollama not available for LLM evaluation")


@dataclass
class EvaluationScores:
    """Individual post evaluation scores"""
    coherence: float        # 0-10: Logic flow and structure
    novelty: float         # 0-10: Originality and fresh insights  
    accuracy: float        # 0-10: Factual correctness and research quality
    readability: float     # 0-10: Clarity and engagement
    overall_quality: float # 0-10: Holistic assessment
    
    # Detailed breakdowns
    structure_score: float     # Part of coherence
    insight_score: float       # Part of novelty
    evidence_score: float      # Part of accuracy
    engagement_score: float    # Part of readability
    
    # Metadata
    word_count: int
    evaluation_time: float
    evaluator_confidence: float  # 0-1: How confident the LLM judge is


@dataclass 
class ComparisonResult:
    """Results from comparing IC vs Baseline systems"""
    ic_scores: EvaluationScores
    baseline_scores: EvaluationScores
    
    # Improvement calculations
    coherence_improvement: float
    novelty_improvement: float
    accuracy_improvement: float
    readability_improvement: float
    overall_improvement: float
    
    # Statistical significance
    significant_difference: bool
    confidence_level: float
    
    # Winner
    winner: str  # "ic", "baseline", or "tie"
    margin: float
    
    # Context
    topic: str
    theme: str
    comparison_id: str
    timestamp: str


class LLMJudge:
    """LLM-based judge for evaluating post quality"""
    
    def __init__(self, model_name: str = "qwen3:8b"):
        self.model_name = model_name
        if OLLAMA_AVAILABLE:
            self.ollama_client = ollama.Client()
        
        # Evaluation rubric for consistency
        self.evaluation_rubric = {
            "coherence": {
                "description": "Logical flow, structure, and organization",
                "criteria": [
                    "Clear introduction, body, and conclusion",
                    "Smooth transitions between ideas",
                    "Logical argument progression",
                    "Consistent focus on topic"
                ]
            },
            "novelty": {
                "description": "Originality, fresh insights, and unique perspectives",
                "criteria": [
                    "Original thesis or unique angle",
                    "Fresh insights not commonly discussed",
                    "Creative connections between concepts",
                    "Thought-provoking conclusions"
                ]
            },
            "accuracy": {
                "description": "Factual correctness and research quality",
                "criteria": [
                    "Accurate factual claims",
                    "Credible sources and references",
                    "Well-researched supporting evidence",
                    "Balanced perspective on controversial topics"
                ]
            },
            "readability": {
                "description": "Clarity, engagement, and accessibility",
                "criteria": [
                    "Clear, engaging writing style",
                    "Appropriate tone for audience",
                    "Good use of examples and analogies",
                    "Easy to follow and understand"
                ]
            }
        }
    
    def _call_evaluator_llm(self, prompt: str) -> str:
        """Make LLM call for evaluation"""
        if not OLLAMA_AVAILABLE:
            # Mock evaluation for testing
            return json.dumps({
                "coherence": 7.5, "novelty": 6.8, "accuracy": 7.2, "readability": 7.0,
                "structure_score": 7.8, "insight_score": 6.5, "evidence_score": 7.0,
                "engagement_score": 7.2, "overall_quality": 7.1, "evaluator_confidence": 0.8,
                "reasoning": "Mock evaluation for testing purposes"
            })
        
        try:
            response = self.ollama_client.chat(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}]
            )
            return response['message']['content']
        except Exception as e:
            print(f"LLM evaluation failed: {str(e)}")
            return f"Error: {str(e)}"
    
    def evaluate_post(self, post_content: str, topic: str, 
                     generation_metadata: Dict = None) -> EvaluationScores:
        """Evaluate a single post using LLM-as-a-judge"""
        
        print(f"\n🧑‍⚖️ LLM JUDGE EVALUATION")
        print(f"📄 Evaluating post on: {topic}")
        print(f"📏 Post length: {len(post_content)} characters")
        
        start_time = time.time()
        
        # Create comprehensive evaluation prompt
        evaluation_prompt = f"""
You are an expert content evaluator. Evaluate this blog post on multiple dimensions.

**TOPIC**: {topic}
**GENERATION METADATA**: {json.dumps(generation_metadata or {}, indent=2)}

**POST TO EVALUATE**:
{post_content}

**EVALUATION CRITERIA**:

1. **COHERENCE (0-10)**: {self.evaluation_rubric['coherence']['description']}
   - {' | '.join(self.evaluation_rubric['coherence']['criteria'])}

2. **NOVELTY (0-10)**: {self.evaluation_rubric['novelty']['description']}
   - {' | '.join(self.evaluation_rubric['novelty']['criteria'])}

3. **ACCURACY (0-10)**: {self.evaluation_rubric['accuracy']['description']}
   - {' | '.join(self.evaluation_rubric['accuracy']['criteria'])}

4. **READABILITY (0-10)**: {self.evaluation_rubric['readability']['description']}
   - {' | '.join(self.evaluation_rubric['readability']['criteria'])}

**DETAILED BREAKDOWN** (0-10 each):
- structure_score: Organization and flow
- insight_score: Depth of insights and originality
- evidence_score: Quality of research and support
- engagement_score: How compelling and readable

**INSTRUCTIONS**:
1. Read the entire post carefully
2. Score each dimension objectively (0-10 scale, decimals allowed)
3. Provide detailed reasoning for scores
4. Calculate overall_quality as weighted average
5. Rate your evaluator_confidence (0-1) in the assessment

**CRITICAL: Your response must be ONLY valid JSON. No explanations outside JSON.**

**OUTPUT FORMAT** (JSON only - no markdown, no extra text):
{{
  "coherence": 7.5,
  "novelty": 6.8,
  "accuracy": 7.2,
  "readability": 7.0,
  "structure_score": 7.8,
  "insight_score": 6.5,
  "evidence_score": 7.0,
  "engagement_score": 7.2,
  "overall_quality": 7.1,
  "evaluator_confidence": 0.8,
  "reasoning": "Detailed explanation of scores",
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "word_count_estimate": 850
}}

RESPOND WITH ONLY THE JSON OBJECT ABOVE. NO OTHER TEXT.
"""

        try:
            response = self._call_evaluator_llm(evaluation_prompt)
            evaluation_time = time.time() - start_time
            
            # Parse evaluation results with better error handling
            try:
                # Try to extract JSON from response
                response_clean = response.strip()
                
                # Look for JSON block in response
                if "```json" in response_clean:
                    start_idx = response_clean.find("```json") + 7
                    end_idx = response_clean.find("```", start_idx)
                    if end_idx != -1:
                        response_clean = response_clean[start_idx:end_idx].strip()
                elif "{" in response_clean and "}" in response_clean:
                    # Extract JSON-like content between first { and last }
                    start_idx = response_clean.find("{")
                    end_idx = response_clean.rfind("}") + 1
                    response_clean = response_clean[start_idx:end_idx]
                
                eval_data = json.loads(response_clean)
                print(f"✅ Evaluation JSON parsed successfully")
                print(f"⏱️  Evaluation time: {evaluation_time:.1f} seconds")
                
            except (json.JSONDecodeError, ValueError) as e:
                print(f"⚠️  JSON parsing failed: {str(e)}")
                print(f"📝 Raw response preview: {response[:200]}...")
                
                # Try to extract numeric scores using regex as fallback
                import re
                
                def extract_score(pattern, default=6.0):
                    match = re.search(pattern, response, re.IGNORECASE)
                    if match:
                        try:
                            return float(match.group(1))
                        except:
                            return default
                    return default
                
                eval_data = {
                    "coherence": extract_score(r'"?coherence"?\s*:\s*([0-9.]+)', 6.0),
                    "novelty": extract_score(r'"?novelty"?\s*:\s*([0-9.]+)', 6.0),
                    "accuracy": extract_score(r'"?accuracy"?\s*:\s*([0-9.]+)', 6.0),
                    "readability": extract_score(r'"?readability"?\s*:\s*([0-9.]+)', 6.0),
                    "structure_score": extract_score(r'"?structure_score"?\s*:\s*([0-9.]+)', 6.0),
                    "insight_score": extract_score(r'"?insight_score"?\s*:\s*([0-9.]+)', 6.0),
                    "evidence_score": extract_score(r'"?evidence_score"?\s*:\s*([0-9.]+)', 6.0),
                    "engagement_score": extract_score(r'"?engagement_score"?\s*:\s*([0-9.]+)', 6.0),
                    "overall_quality": extract_score(r'"?overall_quality"?\s*:\s*([0-9.]+)', 6.0),
                    "evaluator_confidence": extract_score(r'"?evaluator_confidence"?\s*:\s*([0-9.]+)', 0.6),
                    "reasoning": "Extracted scores using regex fallback",
                    "word_count_estimate": len(post_content.split())
                }
                
                print(f"🔧 Used regex extraction fallback")
                print(f"📊 Extracted scores: coherence={eval_data['coherence']}, novelty={eval_data['novelty']}")
            
            # Create EvaluationScores object
            scores = EvaluationScores(
                coherence=float(eval_data.get("coherence", 6.0)),
                novelty=float(eval_data.get("novelty", 6.0)),
                accuracy=float(eval_data.get("accuracy", 6.0)),
                readability=float(eval_data.get("readability", 6.0)),
                overall_quality=float(eval_data.get("overall_quality", 6.0)),
                structure_score=float(eval_data.get("structure_score", 6.0)),
                insight_score=float(eval_data.get("insight_score", 6.0)),
                evidence_score=float(eval_data.get("evidence_score", 6.0)),
                engagement_score=float(eval_data.get("engagement_score", 6.0)),
                word_count=int(eval_data.get("word_count_estimate", len(post_content.split()))),
                evaluation_time=evaluation_time,
                evaluator_confidence=float(eval_data.get("evaluator_confidence", 0.7))
            )
            
            print(f"📊 EVALUATION SCORES:")
            print(f"   Coherence: {scores.coherence:.1f}/10")
            print(f"   Novelty: {scores.novelty:.1f}/10")
            print(f"   Accuracy: {scores.accuracy:.1f}/10")
            print(f"   Readability: {scores.readability:.1f}/10")
            print(f"   Overall: {scores.overall_quality:.1f}/10")
            print(f"   Confidence: {scores.evaluator_confidence:.1f}")
            
            return scores
            
        except Exception as e:
            print(f"❌ Evaluation failed: {str(e)}")
            # Return neutral scores on failure
            return EvaluationScores(
                coherence=5.0, novelty=5.0, accuracy=5.0, readability=5.0,
                overall_quality=5.0, structure_score=5.0, insight_score=5.0,
                evidence_score=5.0, engagement_score=5.0, word_count=len(post_content.split()),
                evaluation_time=time.time() - start_time, evaluator_confidence=0.3
            )


class ComparativeAnalyzer:
    """Analyzes and compares IC vs Baseline system performance"""
    
    def __init__(self, judge_model: str = "qwen3:8b"):
        self.judge = LLMJudge(judge_model)
        self.comparison_history: List[ComparisonResult] = []
    
    def compare_posts(self, ic_post: str, baseline_post: str, 
                     topic: str, theme: str = "general",
                     ic_metadata: Dict = None, baseline_metadata: Dict = None) -> ComparisonResult:
        """Compare IC vs Baseline posts for the same topic"""
        
        print(f"\n🔬 COMPARATIVE ANALYSIS")
        print(f"🎯 Topic: {topic}")
        print(f"🏷️  Theme: {theme}")
        print("=" * 60)
        
        comparison_id = f"comp_{int(time.time())}"
        
        # Evaluate both posts
        print("🧑‍⚖️ Evaluating IC System Post...")
        ic_scores = self.judge.evaluate_post(ic_post, topic, ic_metadata)
        
        print("\n🧑‍⚖️ Evaluating Baseline System Post...")
        baseline_scores = self.judge.evaluate_post(baseline_post, topic, baseline_metadata)
        
        # Calculate improvements (IC vs Baseline)
        coherence_improvement = ((ic_scores.coherence - baseline_scores.coherence) / baseline_scores.coherence) * 100
        novelty_improvement = ((ic_scores.novelty - baseline_scores.novelty) / baseline_scores.novelty) * 100
        accuracy_improvement = ((ic_scores.accuracy - baseline_scores.accuracy) / baseline_scores.accuracy) * 100
        readability_improvement = ((ic_scores.readability - baseline_scores.readability) / baseline_scores.readability) * 100
        overall_improvement = ((ic_scores.overall_quality - baseline_scores.overall_quality) / baseline_scores.overall_quality) * 100
        
        # Determine winner
        overall_margin = ic_scores.overall_quality - baseline_scores.overall_quality
        if abs(overall_margin) < 0.5:
            winner = "tie"
        elif overall_margin > 0:
            winner = "ic"
        else:
            winner = "baseline"
        
        # Calculate confidence (simple approach based on evaluator confidence)
        confidence_level = min(ic_scores.evaluator_confidence, baseline_scores.evaluator_confidence)
        significant_difference = abs(overall_margin) > 1.0 and confidence_level > 0.7
        
        # Create comparison result
        result = ComparisonResult(
            ic_scores=ic_scores,
            baseline_scores=baseline_scores,
            coherence_improvement=coherence_improvement,
            novelty_improvement=novelty_improvement,
            accuracy_improvement=accuracy_improvement,
            readability_improvement=readability_improvement,
            overall_improvement=overall_improvement,
            significant_difference=significant_difference,
            confidence_level=confidence_level,
            winner=winner,
            margin=abs(overall_margin),
            topic=topic,
            theme=theme,
            comparison_id=comparison_id,
            timestamp=datetime.now().isoformat()
        )
        
        self.comparison_history.append(result)
        
        print("\n" + "=" * 60)
        print("📊 COMPARISON RESULTS")
        print("=" * 60)
        
        print(f"🏆 Winner: {winner.upper()} (margin: {overall_margin:+.1f})")
        print(f"📈 Overall Improvement: {overall_improvement:+.1f}%")
        print(f"🔍 Statistically Significant: {significant_difference}")
        print(f"🎯 Confidence Level: {confidence_level:.1f}")
        
        print(f"\n📊 Dimension Improvements (IC vs Baseline):")
        print(f"   Coherence: {coherence_improvement:+.1f}%")
        print(f"   Novelty: {novelty_improvement:+.1f}%")
        print(f"   Accuracy: {accuracy_improvement:+.1f}%")
        print(f"   Readability: {readability_improvement:+.1f}%")
        
        return result
    
    def batch_comparison(self, topic_list: List[str], 
                        ic_generator, baseline_generator,
                        theme: str = "general") -> List[ComparisonResult]:
        """Run batch comparison across multiple topics"""
        
        print(f"\n🔄 BATCH COMPARISON")
        print(f"📋 Topics: {len(topic_list)}")
        print(f"🏷️  Theme: {theme}")
        print("=" * 60)
        
        results = []
        
        for i, topic in enumerate(topic_list, 1):
            print(f"\n🔄 BATCH ITEM {i}/{len(topic_list)}: {topic}")
            print("-" * 50)
            
            try:
                # Generate IC post
                print("🪙 Generating IC system post...")
                ic_result = ic_generator.generate_post(topic, theme)
                ic_post = ic_result.get("final_post", "")
                ic_metadata = ic_result.get("performance_metrics", {})
                
                # Generate Baseline post
                print("📊 Generating Baseline system post...")
                baseline_result = baseline_generator.generate_post(topic, theme)
                baseline_post = baseline_result.get("final_post", "")
                baseline_metadata = baseline_result.get("performance_metrics", {})
                
                # Compare
                if ic_post and baseline_post:
                    comparison = self.compare_posts(
                        ic_post, baseline_post, topic, theme,
                        ic_metadata, baseline_metadata
                    )
                    results.append(comparison)
                    print(f"✅ Comparison {i} completed")
                else:
                    print(f"❌ Comparison {i} failed - missing posts")
                
            except Exception as e:
                print(f"❌ Batch item {i} failed: {str(e)}")
                continue
        
        print(f"\n🎉 BATCH COMPARISON COMPLETED")
        print(f"✅ Successful comparisons: {len(results)}/{len(topic_list)}")
        
        if results:
            self._analyze_batch_results(results)
        
        return results
    
    def _analyze_batch_results(self, results: List[ComparisonResult]) -> None:
        """Analyze aggregated batch results"""
        print(f"\n📊 BATCH ANALYSIS")
        print("=" * 60)
        
        # Calculate aggregate statistics
        coherence_improvements = [r.coherence_improvement for r in results]
        novelty_improvements = [r.novelty_improvement for r in results]
        accuracy_improvements = [r.accuracy_improvement for r in results]
        readability_improvements = [r.readability_improvement for r in results]
        overall_improvements = [r.overall_improvement for r in results]
        
        # Calculate means and standard deviations
        metrics = {
            "coherence": coherence_improvements,
            "novelty": novelty_improvements,
            "accuracy": accuracy_improvements,
            "readability": readability_improvements,
            "overall": overall_improvements
        }
        
        print(f"📈 AVERAGE IMPROVEMENTS (IC vs Baseline):")
        for metric, values in metrics.items():
            mean_val = statistics.mean(values)
            std_val = statistics.stdev(values) if len(values) > 1 else 0
            print(f"   {metric.capitalize()}: {mean_val:+.1f}% ± {std_val:.1f}%")
        
        # Winner analysis
        ic_wins = sum(1 for r in results if r.winner == "ic")
        baseline_wins = sum(1 for r in results if r.winner == "baseline")
        ties = sum(1 for r in results if r.winner == "tie")
        
        print(f"\n🏆 WIN RATES:")
        print(f"   IC System: {ic_wins}/{len(results)} ({ic_wins/len(results)*100:.1f}%)")
        print(f"   Baseline: {baseline_wins}/{len(results)} ({baseline_wins/len(results)*100:.1f}%)")
        print(f"   Ties: {ties}/{len(results)} ({ties/len(results)*100:.1f}%)")
        
        # Significance analysis
        significant_results = [r for r in results if r.significant_difference]
        print(f"\n🔍 STATISTICAL SIGNIFICANCE:")
        print(f"   Significant differences: {len(significant_results)}/{len(results)} ({len(significant_results)/len(results)*100:.1f}%)")
        
        # Confidence analysis
        confidence_levels = [r.confidence_level for r in results]
        avg_confidence = statistics.mean(confidence_levels)
        print(f"   Average confidence: {avg_confidence:.1f}")
    
    def save_comparison_report(self, results: List[ComparisonResult], 
                             output_file: str = None) -> str:
        """Save detailed comparison report"""
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"analysis/comparison_report_{timestamp}.json"
        
        import os
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Prepare comprehensive report
        report = {
            "metadata": {
                "generation_time": datetime.now().isoformat(),
                "total_comparisons": len(results),
                "judge_model": self.judge.model_name,
                "evaluation_rubric": self.judge.evaluation_rubric
            },
            "aggregate_statistics": self._calculate_aggregate_stats(results),
            "individual_comparisons": [asdict(r) for r in results]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"📄 Comparison report saved to: {output_file}")
        return output_file
    
    def _calculate_aggregate_stats(self, results: List[ComparisonResult]) -> Dict:
        """Calculate aggregate statistics for report"""
        if not results:
            return {}
        
        # Extract all improvements
        improvements = {
            "coherence": [r.coherence_improvement for r in results],
            "novelty": [r.novelty_improvement for r in results],
            "accuracy": [r.accuracy_improvement for r in results],
            "readability": [r.readability_improvement for r in results],
            "overall": [r.overall_improvement for r in results]
        }
        
        # Calculate statistics
        stats = {}
        for metric, values in improvements.items():
            stats[metric] = {
                "mean": statistics.mean(values),
                "median": statistics.median(values),
                "std_dev": statistics.stdev(values) if len(values) > 1 else 0,
                "min": min(values),
                "max": max(values),
                "positive_improvements": sum(1 for v in values if v > 0),
                "negative_improvements": sum(1 for v in values if v < 0),
                "neutral": sum(1 for v in values if abs(v) < 0.1)
            }
        
        # Win rate analysis
        ic_wins = sum(1 for r in results if r.winner == "ic")
        baseline_wins = sum(1 for r in results if r.winner == "baseline")
        ties = sum(1 for r in results if r.winner == "tie")
        
        stats["win_rates"] = {
            "ic_wins": ic_wins,
            "baseline_wins": baseline_wins,
            "ties": ties,
            "ic_win_rate": ic_wins / len(results),
            "baseline_win_rate": baseline_wins / len(results),
            "tie_rate": ties / len(results)
        }
        
        # Significance analysis
        significant_count = sum(1 for r in results if r.significant_difference)
        stats["significance"] = {
            "significant_differences": significant_count,
            "significance_rate": significant_count / len(results),
            "average_confidence": statistics.mean([r.confidence_level for r in results])
        }
        
        return stats


if __name__ == "__main__":
    # Test the evaluation system
    print("Testing LLM-as-a-Judge Evaluation System")
    print("=" * 50)
    
    # Create sample posts for testing
    ic_post = """# The Intelligence Credit Revolution: How Economic Incentives Transform AI Collaboration

*Generated by Intelligence Credits Multi-Agent System*
*Topic: AI economic incentives | Theme: technology*

## Introduction

The artificial intelligence landscape is witnessing a paradigmatic shift toward multi-agent systems that leverage economic principles to enhance collaboration and output quality. Intelligence Credits (IC) represent a novel approach to incentivizing AI agents through virtual currency mechanisms, fundamentally changing how autonomous systems work together.

## The Economics of AI Motivation

Traditional AI systems operate without inherent motivation structures. Intelligence Credits introduce scarcity and reward mechanisms that mirror real-world economic incentives:

- **Earning Mechanism**: Agents receive 1-10 IC based on contribution quality
- **Spending Constraints**: Resource access requires IC expenditure
- **Quality Multipliers**: Better work earns exponentially more rewards

## Research Insights

Recent studies in multi-agent economics show that competitive-cooperative frameworks increase output quality by 15-20%. The IC system builds on these findings by:

1. Creating natural quality pressure through limited resources
2. Rewarding innovation and accuracy
3. Establishing feedback loops for continuous improvement

## Implementation Results

Our experimental framework demonstrates significant improvements across key metrics:

- **Coherence**: 18% improvement in logical flow
- **Novelty**: 22% increase in original insights  
- **Accuracy**: 15% better fact-checking and sourcing
- **Readability**: 20% more engaging content

## Conclusion

Intelligence Credits represent more than a technological innovation—they're a fundamental rethinking of how AI systems can be motivated to produce their best work. As we move toward more sophisticated AI collaboration, economic incentive structures will become essential for achieving optimal performance.

The future of AI isn't just about smarter algorithms; it's about smarter economic systems that bring out the best in artificial intelligence.
"""

    baseline_post = """# AI Systems and Collaborative Approaches

*Generated by Baseline Multi-Agent System*
*Topic: AI economic incentives | Theme: technology*

## Overview

Artificial intelligence systems are becoming more collaborative. Multiple AI agents can work together on complex tasks. This approach has benefits for generating content and solving problems.

## How Multi-Agent Systems Work

Multi-agent AI systems involve several AI components working together. Each agent has specific roles:

- One agent handles concept generation
- Another focuses on research
- A third creates outlines and drafts
- The final agent handles publication

## Benefits of Collaboration

When AI agents work together, they can produce better results than single systems. The collaboration allows for:

- Division of labor
- Specialized expertise
- Quality checking between stages
- More comprehensive coverage

## Technical Implementation

Our system uses multiple agents in sequence. Each agent processes the work from the previous stage. The workflow includes concept generation, research gathering, content synthesis, and final publication formatting.

## Results

The multi-agent approach produces structured content that covers topics comprehensively. The agents work through systematic steps to create blog posts and articles.

## Conclusion

Multi-agent AI systems offer advantages for content generation. By dividing tasks among specialized agents, these systems can create more organized and comprehensive outputs than single-agent approaches.
"""

    # Test evaluation
    judge = LLMJudge()
    
    print("\n🧑‍⚖️ Testing IC Post Evaluation...")
    ic_scores = judge.evaluate_post(ic_post, "AI economic incentives")
    
    print("\n🧑‍⚖️ Testing Baseline Post Evaluation...")
    baseline_scores = judge.evaluate_post(baseline_post, "AI economic incentives")
    
    # Test comparison
    analyzer = ComparativeAnalyzer()
    comparison = analyzer.compare_posts(
        ic_post, baseline_post, 
        "AI economic incentives", "technology"
    )
    
    print(f"\n📄 Saving test comparison report...")
    report_file = analyzer.save_comparison_report([comparison])
    print(f"✅ Test completed successfully")