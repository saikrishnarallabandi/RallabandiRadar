#!/usr/bin/env python3
"""
Headline Optimizer
Generates and tests different headlines for better engagement
"""

import re
from typing import List, Dict

class HeadlineOptimizer:
    def __init__(self):
        self.power_words = [
            # Emotional words
            "amazing", "incredible", "shocking", "surprising", "devastating",
            "revolutionary", "game-changing", "breakthrough", "unprecedented",
            
            # Urgency words  
            "urgent", "critical", "immediate", "breaking", "now", "today",
            "finally", "at last", "rapidly", "quickly",
            
            # Value words
            "essential", "vital", "crucial", "important", "valuable", "proven",
            "guaranteed", "effective", "powerful", "ultimate",
            
            # Curiosity words
            "secret", "hidden", "unknown", "revealed", "exposed", "behind-the-scenes",
            "insider", "exclusive", "confidential", "leaked"
        ]
        
        self.headline_templates = [
            "The {adjective} Truth About {topic}",
            "Why {topic} Will Change Everything",
            "The {number} {topic} Trends You Can't Ignore", 
            "{topic}: What Nobody Tells You",
            "Inside {topic}: A {descriptor} Analysis",
            "The Future of {topic} is {adjective}",
            "How {topic} is Reshaping {industry}",
            "{topic}: The {descriptor} Reality"
        ]
    
    def analyze_headline(self, headline: str) -> Dict:
        """Analyze a headline for key characteristics"""
        analysis = {
            "length": len(headline),
            "word_count": len(headline.split()),
            "has_numbers": bool(re.search(r'\d+', headline)),
            "has_power_words": any(word.lower() in headline.lower() for word in self.power_words),
            "power_words_found": [word for word in self.power_words if word.lower() in headline.lower()],
            "has_colon": ":" in headline,
            "has_question": "?" in headline,
            "emotional_score": self.calculate_emotional_score(headline)
        }
        
        # Optimal ranges based on research
        analysis["length_optimal"] = 50 <= analysis["length"] <= 60
        analysis["word_count_optimal"] = 6 <= analysis["word_count"] <= 13
        
        return analysis
    
    def calculate_emotional_score(self, headline: str) -> int:
        """Calculate emotional impact score (0-10)"""
        score = 0
        
        # Power words (+2 each, max 6)
        power_word_count = sum(1 for word in self.power_words if word.lower() in headline.lower())
        score += min(power_word_count * 2, 6)
        
        # Numbers (+1)
        if re.search(r'\d+', headline):
            score += 1
        
        # Questions (+1)
        if "?" in headline:
            score += 1
        
        # Specificity indicators (+1 each)
        specificity_words = ["how", "why", "what", "when", "where", "which"]
        score += sum(1 for word in specificity_words if word.lower() in headline.lower())
        
        return min(score, 10)  # Cap at 10
    
    def generate_variations(self, original_headline: str, topic: str) -> List[str]:
        """Generate headline variations"""
        variations = []
        
        # Template-based variations
        adjectives = ["surprising", "shocking", "hidden", "revolutionary", "critical"]
        descriptors = ["deep-dive", "comprehensive", "insider", "critical", "analytical"]
        numbers = ["3", "5", "7", "10"]
        
        for template in self.headline_templates[:5]:  # Use first 5 templates
            try:
                if "{adjective}" in template and "{topic}" in template:
                    for adj in adjectives[:2]:
                        variations.append(template.format(adjective=adj, topic=topic))
                elif "{number}" in template and "{topic}" in template:
                    for num in numbers[:2]:
                        variations.append(template.format(number=num, topic=topic))
                elif "{descriptor}" in template and "{topic}" in template:
                    for desc in descriptors[:2]:
                        variations.append(template.format(descriptor=desc, topic=topic))
                elif "{topic}" in template:
                    variations.append(template.format(topic=topic))
            except KeyError:
                continue
        
        # Add some direct variations of the original
        variations.extend([
            f"The Truth About {topic}",
            f"Why {topic} Matters More Than You Think", 
            f"Understanding {topic}: A Complete Guide",
            f"{topic}: What the Experts Won't Tell You"
        ])
        
        return list(set(variations))  # Remove duplicates
    
    def rank_headlines(self, headlines: List[str]) -> List[Dict]:
        """Rank headlines by predicted performance"""
        ranked = []
        
        for headline in headlines:
            analysis = self.analyze_headline(headline)
            
            # Calculate score based on best practices
            score = 0
            
            # Length optimization
            if analysis["length_optimal"]:
                score += 3
            elif 40 <= analysis["length"] <= 70:
                score += 1
                
            # Word count optimization  
            if analysis["word_count_optimal"]:
                score += 3
            elif 4 <= analysis["word_count"] <= 15:
                score += 1
            
            # Engagement factors
            if analysis["has_numbers"]:
                score += 2
            if analysis["has_power_words"]:
                score += len(analysis["power_words_found"])
            if analysis["has_question"]:
                score += 1
            if analysis["has_colon"]:
                score += 1
                
            # Emotional impact
            score += analysis["emotional_score"]
            
            ranked.append({
                "headline": headline,
                "score": score,
                "analysis": analysis
            })
        
        return sorted(ranked, key=lambda x: x["score"], reverse=True)
    
    def optimize_headline(self, original: str, topic: str) -> Dict:
        """Complete headline optimization workflow"""
        print(f"Optimizing headline: '{original}'")
        print(f"Topic: {topic}")
        print("-" * 50)
        
        # Analyze original
        original_analysis = self.analyze_headline(original)
        
        # Generate variations
        variations = self.generate_variations(original, topic)
        all_headlines = [original] + variations
        
        # Rank all headlines
        ranked = self.rank_headlines(all_headlines)
        
        # Create report
        report = {
            "original": original,
            "original_score": ranked[0]["score"] if ranked[0]["headline"] == original else next(r["score"] for r in ranked if r["headline"] == original),
            "top_alternatives": ranked[:5],
            "recommendations": self.generate_recommendations(ranked[0])
        }
        
        return report
    
    def generate_recommendations(self, best_headline: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        analysis = best_headline["analysis"]
        
        if not analysis["length_optimal"]:
            if analysis["length"] < 50:
                recommendations.append("Consider making the headline longer (50-60 characters optimal)")
            else:
                recommendations.append("Consider shortening the headline (50-60 characters optimal)")
        
        if not analysis["has_numbers"]:
            recommendations.append("Add specific numbers to increase clickability")
            
        if not analysis["has_power_words"]:
            recommendations.append("Include emotional power words to increase engagement")
            
        if analysis["emotional_score"] < 5:
            recommendations.append("Increase emotional impact with stronger language")
        
        return recommendations

def main():
    optimizer = HeadlineOptimizer()
    
    # Test with your current posts
    test_headlines = [
        ("Trust as the New Currency in the Age of Humanoid Robots", "trust in robotics"),
        ("Asia has always embraced cute Robots", "Asian robotics culture")
    ]
    
    for original, topic in test_headlines:
        result = optimizer.optimize_headline(original, topic)
        
        print(f"Original: {result['original']}")
        print(f"Score: {result['original_score']}")
        print("\nTop 5 Alternatives:")
        
        for i, alt in enumerate(result["top_alternatives"], 1):
            print(f"{i}. {alt['headline']} (Score: {alt['score']})")
        
        print(f"\nRecommendations:")
        for rec in result["recommendations"]:
            print(f"- {rec}")
        
        print("=" * 80)

if __name__ == "__main__":
    main()