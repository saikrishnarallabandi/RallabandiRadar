#!/usr/bin/env python3
"""
Content Performance Analyzer
Analyzes Substack post performance and suggests improvements
"""

import json
from datetime import datetime, timedelta
# Optional: import matplotlib.pyplot as plt  # Uncomment if you have matplotlib installed
# Optional: import seaborn as sns  # Uncomment if you have seaborn installed

class ContentAnalyzer:
    def __init__(self):
        self.data_file = "data/post_performance.json"
        self.posts = self.load_posts_data()
    
    def load_posts_data(self):
        """Load post performance data"""
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Initialize with your current posts
            return [
                {
                    "title": "Trust as the New Currency in the Age of Humanoid Robots",
                    "date": "2025-09-24",
                    "views": 0,  # To be updated with actual data
                    "subscribers": 0,
                    "comments": 0,
                    "shares": 0,
                    "theme": "Trust & Systems"
                },
                {
                    "title": "Asia has always embraced cute Robots",
                    "date": "2025-09-26", 
                    "views": 0,  # To be updated with actual data
                    "subscribers": 0,
                    "comments": 0,
                    "shares": 0,
                    "theme": "Robotics & AI"
                }
            ]
    
    def save_posts_data(self):
        """Save post performance data"""
        with open(self.data_file, 'w') as f:
            json.dump(self.posts, f, indent=2)
    
    def add_post_data(self, title, date, views, subscribers, comments, shares, theme):
        """Add new post data"""
        post = {
            "title": title,
            "date": date,
            "views": views,
            "subscribers": subscribers,
            "comments": comments,
            "shares": shares,
            "theme": theme
        }
        self.posts.append(post)
        self.save_posts_data()
    
    def update_post_data(self, title, **kwargs):
        """Update existing post data"""
        for post in self.posts:
            if post["title"] == title:
                for key, value in kwargs.items():
                    post[key] = value
        self.save_posts_data()
    
    def analyze_performance(self):
        """Analyze post performance and generate insights"""
        if len(self.posts) < 2:
            return "Not enough data for analysis"
        
        insights = {
            "total_posts": len(self.posts),
            "avg_views": sum(p["views"] for p in self.posts) / len(self.posts),
            "avg_comments": sum(p["comments"] for p in self.posts) / len(self.posts),
            "avg_shares": sum(p["shares"] for p in self.posts) / len(self.posts),
            "best_performing": max(self.posts, key=lambda p: p["views"]),
            "theme_performance": self.analyze_by_theme()
        }
        
        return insights
    
    def analyze_by_theme(self):
        """Analyze performance by content theme"""
        themes = {}
        for post in self.posts:
            theme = post["theme"]
            if theme not in themes:
                themes[theme] = {"posts": 0, "total_views": 0, "total_comments": 0}
            
            themes[theme]["posts"] += 1
            themes[theme]["total_views"] += post["views"]
            themes[theme]["total_comments"] += post["comments"]
        
        # Calculate averages
        for theme in themes:
            themes[theme]["avg_views"] = themes[theme]["total_views"] / themes[theme]["posts"]
            themes[theme]["avg_comments"] = themes[theme]["total_comments"] / themes[theme]["posts"]
        
        return themes
    
    def generate_report(self):
        """Generate performance report"""
        insights = self.analyze_performance()
        
        report = f"""# Content Performance Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overall Statistics
- Total Posts: {insights['total_posts']}
- Average Views: {insights['avg_views']:.1f}
- Average Comments: {insights['avg_comments']:.1f}
- Average Shares: {insights['avg_shares']:.1f}

## Best Performing Post
**{insights['best_performing']['title']}**
- Views: {insights['best_performing']['views']}
- Comments: {insights['best_performing']['comments']}
- Theme: {insights['best_performing']['theme']}

## Performance by Theme
"""
        
        for theme, data in insights['theme_performance'].items():
            report += f"""
### {theme}
- Posts: {data['posts']}
- Avg Views: {data['avg_views']:.1f}
- Avg Comments: {data['avg_comments']:.1f}
"""
        
        # Save report
        with open("data/performance_report.md", 'w') as f:
            f.write(report)
        
        return report
    
    def suggest_improvements(self):
        """Generate content improvement suggestions"""
        insights = self.analyze_performance()
        suggestions = []
        
        # Analyze theme performance
        best_theme = max(insights['theme_performance'].items(), 
                        key=lambda x: x[1]['avg_views'])
        
        suggestions.append(f"Focus more on '{best_theme[0]}' content - it performs {best_theme[1]['avg_views']:.1f} views on average")
        
        # Analyze engagement
        if insights['avg_comments'] < 2:
            suggestions.append("Increase engagement by asking more specific questions at the end of posts")
        
        if insights['avg_shares'] < 1:
            suggestions.append("Create more shareable content with compelling hooks and social media-friendly insights")
        
        return suggestions

def main():
    analyzer = ContentAnalyzer()
    
    # Generate report
    report = analyzer.generate_report()
    print("Performance report generated!")
    
    # Get suggestions
    suggestions = analyzer.suggest_improvements()
    print("\nImprovement Suggestions:")
    for i, suggestion in enumerate(suggestions, 1):
        print(f"{i}. {suggestion}")

if __name__ == "__main__":
    main()