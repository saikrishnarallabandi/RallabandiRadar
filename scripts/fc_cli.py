#!/usr/bin/env python3
"""
Rallabandi Radar FC Post Generator CLI
Command-line interface for generating posts using the Foundational Coins system
"""

import argparse
import json
import os
import sys
from typing import Dict, List
from datetime import datetime

# Add the current directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from fc_workflow import FCPostGenerationWorkflow
    from fc_system import FCEconomicSystem
    WORKFLOW_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import FC workflow components: {e}")
    WORKFLOW_AVAILABLE = False


class FCPostGeneratorCLI:
    """Command-line interface for the FC post generation system"""
    
    # Predefined themes and sample topics
    THEMES = {
        "robotics": "Robotics & AI",
        "trust": "Trust & Systems", 
        "adoption": "Technology Adoption",
        "future": "Future Systems",
        "culture": "Cultural Technology",
        "general": "General Technology"
    }
    
    SAMPLE_TOPICS = {
        "robotics": [
            "The Uncanny Valley in Different Cultures",
            "Robot Rights and Ethics Frameworks",
            "The Psychology of Human-Robot Relationships",
            "From Industrial to Personal: Robot Evolution",
            "Economics of Robot Labor Markets"
        ],
        "trust": [
            "Trust as the New Currency in Digital Age",
            "Building Trust in Autonomous Systems", 
            "Social Credit Systems Around the World",
            "Digital Trust Architectures",
            "The Trust Tax in Technology Adoption"
        ],
        "adoption": [
            "Why Some Technologies Die: Pattern Analysis",
            "The Network Effect in Emerging Tech",
            "Cultural Barriers to Tech Adoption",
            "The Early Adopter Psychology",
            "Infrastructure Requirements for Tech Success"
        ],
        "future": [
            "The Infrastructure of Tomorrow",
            "Energy Systems and Technology Constraints",
            "The Metaverse Reality Check",
            "Climate Tech and Adaptation Strategies",
            "Quantum Computing Timeline Reality"
        ],
        "culture": [
            "Asia's Embrace of Cute Robots",
            "Regional Differences in AI Acceptance",
            "Cultural Programming of Technology Design",
            "East vs West: Technology Philosophy",
            "Social Media Evolution Across Cultures"
        ],
        "general": [
            "The Hidden Costs of Digital Transformation",
            "Why Startups Fail at Scale",
            "The Future of Remote Work Technology",
            "Cybersecurity in the Age of IoT",
            "The Economics of Open Source Software"
        ]
    }
    
    def __init__(self):
        self.workflow = None
        if WORKFLOW_AVAILABLE:
            try:
                self.workflow = FCPostGenerationWorkflow()
                print("✅ FC Post Generation System initialized successfully")
            except Exception as e:
                print(f"❌ Failed to initialize FC workflow: {e}")
        else:
            print("❌ FC workflow components not available")
    
    def interactive_mode(self):
        """Run in interactive mode with guided prompts"""
        print("\n🪙 Welcome to Rallabandi Radar FC Post Generator")
        print("=" * 60)
        
        if not self.workflow:
            print("❌ System not available. Please check dependencies.")
            return
        
        # Show current FC system status
        self.show_fc_status()
        
        # Theme selection
        print("\n📁 Available Themes:")
        for key, name in self.THEMES.items():
            print(f"  {key}: {name}")
        
        while True:
            theme = input("\nSelect theme (or 'quit' to exit): ").strip().lower()
            if theme == 'quit':
                return
            if theme in self.THEMES:
                break
            print(f"❌ Invalid theme. Choose from: {', '.join(self.THEMES.keys())}")
        
        # Topic selection
        print(f"\n📝 Sample topics for {self.THEMES[theme]}:")
        topics = self.SAMPLE_TOPICS.get(theme, [])
        for i, topic in enumerate(topics, 1):
            print(f"  {i}. {topic}")
        
        print("\nYou can:")
        print("  - Enter a number to select a sample topic")
        print("  - Type your own custom topic")
        print("  - Type 'back' to change theme")
        
        while True:
            topic_input = input("\nTopic choice: ").strip()
            
            if topic_input.lower() == 'back':
                return self.interactive_mode()
            
            if topic_input.lower() == 'quit':
                return
            
            # Check if it's a number selection
            try:
                topic_num = int(topic_input)
                if 1 <= topic_num <= len(topics):
                    topic = topics[topic_num - 1]
                    break
                else:
                    print(f"❌ Please enter 1-{len(topics)} or type a custom topic")
                    continue
            except ValueError:
                # It's a custom topic
                if len(topic_input) > 5:  # Reasonable topic length
                    topic = topic_input
                    break
                else:
                    print("❌ Please enter a more descriptive topic")
        
        # Confirm and generate
        print(f"\n🎯 Ready to generate:")
        print(f"   Theme: {self.THEMES[theme]}")
        print(f"   Topic: {topic}")
        
        confirm = input("\nProceed with generation? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Generation cancelled.")
            return
        
        # Generate the post
        self.generate_post(topic, theme)
    
    def generate_post(self, topic: str, theme: str = "general"):
        """Generate a post with the given topic and theme"""
        if not self.workflow:
            print("❌ Workflow not available")
            return False
        
        print(f"\n🚀 Starting post generation...")
        print(f"📋 Topic: {topic}")
        print(f"🏷️  Theme: {theme}")
        print("⏳ This may take a few minutes...")
        
        try:
            # Show initial FC status
            initial_stats = self.workflow.get_fc_report()
            print(f"\n💰 Initial FC System Status:")
            print(f"   Total FC in circulation: {initial_stats['system_stats']['fc_in_circulation']}")
            print(f"   Active agents: {initial_stats['system_stats']['active_agents']}")
            
            # Generate the post
            start_time = datetime.now()
            results = self.workflow.generate_post(topic, theme)
            end_time = datetime.now()
            
            generation_time = (end_time - start_time).total_seconds()
            
            # Display results
            self.display_results(results, generation_time)
            
            # Offer to save
            if results['success']:
                save = input("\n💾 Save post to file? (y/n): ").strip().lower()
                if save == 'y':
                    filepath = self.workflow.save_post(results)
                    print(f"✅ Post saved to: {filepath}")
            
            return results['success']
            
        except Exception as e:
            print(f"❌ Generation failed: {str(e)}")
            return False
    
    def display_results(self, results: Dict, generation_time: float):
        """Display generation results in a user-friendly format"""
        print("\n" + "=" * 60)
        print("🎉 GENERATION RESULTS")
        print("=" * 60)
        
        if results['success']:
            print("✅ Post generated successfully!")
        else:
            print("❌ Post generation failed")
        
        print(f"⏱️  Generation time: {generation_time:.1f} seconds")
        print(f"📝 Completed steps: {', '.join(results['completed_steps'])}")
        
        if results['errors']:
            print(f"⚠️  Errors encountered: {len(results['errors'])}")
            for error in results['errors'][:3]:  # Show first 3 errors
                print(f"   - {error}")
        
        # FC Economics Summary
        fc_econ = results['fc_economics']
        print(f"\n💰 FC Economics Summary:")
        print(f"   Total FC Earned: {fc_econ['total_earned']}")
        print(f"   Total FC Spent: {fc_econ['total_spent']}")
        print(f"   Net FC Created: {fc_econ['net_fc_created']}")
        
        # Agent Performance
        print(f"\n🤖 Agent Contributions:")
        for agent_id, contrib in fc_econ['agent_contributions'].items():
            net_contribution = contrib['net']
            status = "🟢" if net_contribution > 0 else "🟡" if net_contribution == 0 else "🔴"
            print(f"   {status} {contrib['name']}: +{contrib['earned']} -{contrib['spent']} = {net_contribution} FC")
        
        # Quality Scores
        if results['quality_scores']:
            print(f"\n📊 Quality Scores:")
            for component, score in results['quality_scores'].items():
                score_emoji = "🟢" if score > 0.7 else "🟡" if score > 0.4 else "🔴"
                print(f"   {score_emoji} {component}: {score:.2f}")
        
        # Content Preview
        if results['success'] and results['final_post']:
            print(f"\n📄 Post Preview (first 300 chars):")
            print("-" * 40)
            preview = results['final_post'][:300]
            print(preview + "..." if len(results['final_post']) > 300 else preview)
            print("-" * 40)
        
        # Headlines
        if results['headlines']:
            print(f"\n💡 Generated Headlines ({len(results['headlines'])}):")
            for i, headline in enumerate(results['headlines'][:5], 1):  # Show first 5
                print(f"   {i}. {headline}")
    
    def show_fc_status(self):
        """Display current FC system status"""
        if not self.workflow:
            return
        
        try:
            fc_report = self.workflow.get_fc_report()
            stats = fc_report['system_stats']
            
            print(f"\n💰 Current FC System Status:")
            print(f"   FC in circulation: {stats['fc_in_circulation']}")
            print(f"   Total FC minted: {stats['total_fc_minted']}")
            print(f"   Total FC burned: {stats['total_fc_burned']}")
            print(f"   Active agents: {stats['active_agents']}")
            print(f"   Total transactions: {stats['total_transactions']}")
            
            # Agent balances
            print(f"\n🤖 Agent FC Balances:")
            for agent_id, agent_stats in fc_report['agent_stats'].items():
                balance = agent_stats['fc_balance']
                status = "🟢" if balance > 30 else "🟡" if balance > 10 else "🔴"
                print(f"   {status} {agent_stats['name']}: {balance} FC")
        
        except Exception as e:
            print(f"❌ Could not retrieve FC status: {e}")
    
    def show_sample_topics(self, theme: str = None):
        """Show sample topics for a theme or all themes"""
        if theme and theme in self.SAMPLE_TOPICS:
            print(f"\n📝 Sample topics for {self.THEMES[theme]}:")
            for i, topic in enumerate(self.SAMPLE_TOPICS[theme], 1):
                print(f"  {i}. {topic}")
        else:
            print(f"\n📝 Sample topics by theme:")
            for theme_key, topics in self.SAMPLE_TOPICS.items():
                print(f"\n{self.THEMES[theme_key]}:")
                for topic in topics[:3]:  # Show first 3 per theme
                    print(f"  - {topic}")
                if len(topics) > 3:
                    print(f"  ... and {len(topics) - 3} more")
    
    def weekly_maintenance(self):
        """Perform weekly FC system maintenance"""
        if not self.workflow:
            print("❌ Workflow not available")
            return
        
        print("🔧 Performing weekly FC maintenance...")
        self.workflow.simulate_weekly_decay()
        print("✅ Weekly maintenance completed")
        self.show_fc_status()


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Rallabandi Radar FC Post Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fc_cli.py --interactive                    # Interactive mode
  python fc_cli.py --topic "AI Ethics" --theme trust    # Direct generation
  python fc_cli.py --sample-topics robotics             # Show sample topics
  python fc_cli.py --fc-status                          # Show FC system status
  python fc_cli.py --weekly-maintenance                 # Run weekly maintenance
        """
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    
    parser.add_argument(
        "--topic", "-t",
        type=str,
        help="Topic for post generation"
    )
    
    parser.add_argument(
        "--theme",
        type=str,
        choices=list(FCPostGeneratorCLI.THEMES.keys()),
        default="general",
        help="Theme for the post"
    )
    
    parser.add_argument(
        "--sample-topics",
        type=str,
        nargs="?",
        const="all",
        help="Show sample topics (optionally for specific theme)"
    )
    
    parser.add_argument(
        "--fc-status",
        action="store_true",
        help="Show current FC system status"
    )
    
    parser.add_argument(
        "--weekly-maintenance",
        action="store_true", 
        help="Run weekly FC maintenance (decay)"
    )
    
    args = parser.parse_args()
    
    # Initialize CLI
    cli = FCPostGeneratorCLI()
    
    # Handle different modes
    if args.interactive:
        cli.interactive_mode()
    
    elif args.topic:
        cli.generate_post(args.topic, args.theme)
    
    elif args.sample_topics:
        theme = args.sample_topics if args.sample_topics != "all" else None
        cli.show_sample_topics(theme)
    
    elif args.fc_status:
        cli.show_fc_status()
    
    elif args.weekly_maintenance:
        cli.weekly_maintenance()
    
    else:
        # Default to interactive mode
        print("No specific command provided. Starting interactive mode...")
        cli.interactive_mode()


if __name__ == "__main__":
    main()