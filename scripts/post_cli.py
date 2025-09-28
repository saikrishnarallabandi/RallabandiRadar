#!/usr/bin/env python3
"""
CLI Interface for Post Generation
Easy-to-use command line interface for generating posts
"""

import argparse
import sys
import os
from pathlib import Path

# Add the scripts directory to path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from simple_post_generator import SimplePostGenerator
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please run setup.sh first or install dependencies:")
    print("pip install ollama requests python-dotenv")
    sys.exit(1)

# Predefined themes and topics
THEMES = {
    "robotics": "Robotics & AI",
    "trust": "Trust & Systems", 
    "adoption": "Technology Adoption",
    "future": "Future Systems",
    "culture": "Cultural Technology"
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
    ]
}

def list_models():
    """List available Ollama models"""
    try:
        import subprocess
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
        if result.returncode == 0:
            print("Available Ollama models:")
            print(result.stdout)
        else:
            print("❌ Could not list models. Is Ollama running?")
    except Exception as e:
        print(f"❌ Error listing models: {e}")

def interactive_mode():
    """Interactive mode for selecting topic and theme"""
    print("🎯 Interactive Post Generation")
    print("=" * 40)
    
    # Select theme
    print("\nAvailable themes:")
    for i, (key, name) in enumerate(THEMES.items(), 1):
        print(f"  {i}. {name} ({key})")
    
    while True:
        try:
            theme_choice = input("\nSelect theme (1-5): ").strip()
            theme_index = int(theme_choice) - 1
            theme_keys = list(THEMES.keys())
            
            if 0 <= theme_index < len(theme_keys):
                selected_theme_key = theme_keys[theme_index]
                selected_theme = THEMES[selected_theme_key]
                break
            else:
                print("❌ Invalid choice. Please select 1-5.")
        except (ValueError, KeyboardInterrupt):
            print("❌ Invalid input. Please enter a number.")
    
    # Select or enter topic
    print(f"\n📋 Theme selected: {selected_theme}")
    print(f"\nSample topics for {selected_theme}:")
    
    sample_topics = SAMPLE_TOPICS.get(selected_theme_key, [])
    for i, topic in enumerate(sample_topics, 1):
        print(f"  {i}. {topic}")
    
    print(f"  {len(sample_topics) + 1}. Enter custom topic")
    
    while True:
        try:
            topic_choice = input(f"\nSelect topic (1-{len(sample_topics) + 1}): ").strip()
            topic_index = int(topic_choice) - 1
            
            if 0 <= topic_index < len(sample_topics):
                selected_topic = sample_topics[topic_index]
                break
            elif topic_index == len(sample_topics):
                selected_topic = input("Enter your custom topic: ").strip()
                if selected_topic:
                    break
                else:
                    print("❌ Topic cannot be empty.")
            else:
                print(f"❌ Invalid choice. Please select 1-{len(sample_topics) + 1}.")
        except (ValueError, KeyboardInterrupt):
            print("❌ Invalid input. Please enter a number.")
    
    return selected_topic, selected_theme

def main():
    parser = argparse.ArgumentParser(
        description="Generate blog posts using Ollama and Qwen2.5",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --interactive                    # Interactive mode
  %(prog)s --topic "Robot Ethics" --theme robotics
  %(prog)s --list-models                   # Show available models
  %(prog)s --sample-topics robotics        # Show sample topics for theme
        """
    )
    
    parser.add_argument("--topic", help="Topic for the blog post")
    parser.add_argument("--theme", choices=list(THEMES.keys()), 
                       help="Theme category (robotics, trust, adoption, future, culture)")
    parser.add_argument("--model", default="qwen3:0.6b", 
                       help="Ollama model to use (default: qwen3:0.6b)")
    parser.add_argument("--interactive", "-i", action="store_true", 
                       help="Interactive mode for selecting topic and theme")
    parser.add_argument("--list-models", action="store_true", 
                       help="List available Ollama models")
    parser.add_argument("--sample-topics", choices=list(THEMES.keys()),
                       help="Show sample topics for a theme")
    parser.add_argument("--output-dir", default="posts/generated",
                       help="Output directory for generated posts")
    
    args = parser.parse_args()
    
    # Handle special commands
    if args.list_models:
        list_models()
        return
    
    if args.sample_topics:
        theme_name = THEMES[args.sample_topics]
        print(f"\nSample topics for {theme_name}:")
        for i, topic in enumerate(SAMPLE_TOPICS.get(args.sample_topics, []), 1):
            print(f"  {i}. {topic}")
        return
    
    # Determine topic and theme
    if args.interactive:
        topic, theme = interactive_mode()
    elif args.topic and args.theme:
        topic = args.topic
        theme = THEMES[args.theme]
    else:
        print("❌ Error: Must use --interactive or provide both --topic and --theme")
        print("Use --help for usage information")
        return
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    print(f"\n🚀 Starting post generation...")
    print(f"📋 Topic: {topic}")
    print(f"🎯 Theme: {theme}")
    print(f"🤖 Model: {args.model}")
    print("-" * 50)
    
    try:
        # Initialize generator
        generator = SimplePostGenerator(model_name=args.model)
        
        # Generate post
        result = generator.generate_post(topic, theme)
        
        if "error" not in result:
            print(f"\n🎉 Post generated successfully!")
            print(f"📄 File: {result['filename']}")
            print(f"📊 Word count: {result['word_count']}")
            print(f"⭐ Quality score: {result['quality_score']}/10")
            
            # Ask if user wants to view the post
            try:
                view = input("\n👀 View the generated post? (y/N): ").strip().lower()
                if view in ['y', 'yes']:
                    with open(result['filename'], 'r') as f:
                        print("\n" + "="*60)
                        print(f.read())
                        print("="*60)
            except KeyboardInterrupt:
                pass
                
        else:
            print(f"\n❌ Generation failed: {result['error']}")
            
    except KeyboardInterrupt:
        print("\n\n👋 Generation cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Ollama is running: `ollama serve`")
        print("2. Check if model is available: `ollama list`")
        print("3. Install dependencies: `pip install ollama`")

if __name__ == "__main__":
    main()