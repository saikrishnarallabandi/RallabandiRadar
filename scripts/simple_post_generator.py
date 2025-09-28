#!/usr/bin/env python3
"""
Simple Post Generator using Ollama and Qwen3
A workflow-based approach for automated post creation
"""

import json
import requests
import subprocess
from datetime import datetime
from typing import Dict, List, Any
import ollama
import time

class SimplePostGenerator:
    def __init__(self, model_name: str = "qwen3:0.6b"):
        """Initialize the post generator"""
        self.model_name = model_name
        self.client = ollama.Client()
        self.workflow_state = {}
        
        # Ensure Ollama is running and model is available
        self._setup_ollama()
    
    def _setup_ollama(self):
        """Setup Ollama and ensure model is available"""
        try:
            # Check if Ollama is running
            models = self.client.list()
            print("✅ Ollama is running")
            
            # Check if model exists
            if 'models' in models:
                model_names = [model.get('name', model.get('model', '')) for model in models['models']]
            else:
                model_names = []
                
            if self.model_name not in model_names:
                print(f"📥 Pulling {self.model_name} model...")
                self.client.pull(self.model_name)
                print("✅ Model pulled successfully!")
            else:
                print(f"✅ Model {self.model_name} is ready")
                
        except Exception as e:
            print(f"❌ Error setting up Ollama: {e}")
            print("Make sure Ollama is installed and running: `ollama serve`")
            raise
    
    def _call_llm(self, prompt: str, system_prompt: str = None, max_tokens: int = 2000) -> str:
        """Call the LLM with prompt"""
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat(
                model=self.model_name,
                messages=messages,
                options={
                    "num_predict": max_tokens,
                    "temperature": 0.7
                }
            )
            return response['message']['content']
        except Exception as e:
            print(f"❌ Error calling LLM: {e}")
            return f"Error generating response: {e}"
    
    def step_1_research(self, topic: str, theme: str) -> Dict:
        """Step 1: Research the topic"""
        print(f"🔍 Step 1: Researching '{topic}'...")
        
        research_prompt = f"""
Research the topic: "{topic}" for a technology blog post in the theme of "{theme}".

You MUST write at least 500 words of detailed research. Focus on these areas:
1. Current developments and recent news (write 2-3 paragraphs)
2. Key companies, products, or technologies involved (write 2-3 paragraphs)
3. Technical challenges and opportunities (write 2-3 paragraphs)
4. Market trends and adoption patterns (write 2-3 paragraphs)
5. Cultural or regional differences, especially in Asia (write 2-3 paragraphs)
6. Trust, security, or ethical considerations (write 2-3 paragraphs)
7. Future implications and predictions (write 2-3 paragraphs)

For each area, provide:
- Specific examples and case studies
- Statistics and data points where relevant
- Different perspectives or viewpoints
- Real-world applications

Write comprehensive, detailed research that will support a 1000+ word blog post. Be thorough and specific.
"""
        
        system_prompt = """You are a technology researcher specializing in robotics, AI, and emerging technologies. 
Your focus is on providing factual, well-researched information with particular attention to:
- Asian technology markets and cultural adoption patterns
- Trust and security frameworks in technology
- Real-world applications and case studies
- Data-driven insights and statistics"""
        
        research_content = self._call_llm(research_prompt, system_prompt, max_tokens=3000)
        
        research_data = {
            "topic": topic,
            "theme": theme,
            "content": research_content,
            "timestamp": datetime.now().isoformat(),
            "word_count": len(research_content.split())
        }
        
        self.workflow_state["research"] = research_data
        print(f"✅ Research complete ({research_data['word_count']} words)")
        return research_data
    
    def step_2_outline(self) -> Dict:
        """Step 2: Create detailed outline"""
        print("📝 Step 2: Creating outline...")
        
        research = self.workflow_state["research"]["content"]
        topic = self.workflow_state["research"]["topic"]
        theme = self.workflow_state["research"]["theme"]
        
        outline_prompt = f"""
Based on the research about "{topic}" (theme: {theme}):

{research}

Create a detailed outline for an 800-1200 word blog post. Structure it as:

1. **Hook** (50-100 words)
   - Compelling opening statement, question, or scenario
   - Something that grabs attention immediately

2. **Context Setting** (100-150 words)
   - Why this topic matters now
   - Current state of the field
   - What readers will learn

3. **Core Analysis** (500-700 words) - Break into 3-4 main sections:
   - Section A: [Key insight #1 with examples]
   - Section B: [Key insight #2 with data]
   - Section C: [Key insight #3 with implications]
   - Section D: [Optional - counterpoints or challenges]

4. **Future Implications** (100-150 words)
   - What this means going forward
   - Trends to watch
   - Potential developments

5. **Conclusion & Engagement** (50-100 words)
   - Key takeaway
   - Thought-provoking question for readers
   - Call to action

For each section, provide:
- The main point to make
- 2-3 supporting details or examples
- Approximate word count
- Key phrases or terms to include

Make it engaging and unique with a clear narrative flow.
"""
        
        system_prompt = """You are an expert content strategist specializing in technology blog posts.
Create detailed, actionable outlines that tell compelling stories with clear structure and flow.
Focus on unique insights, practical implications, and reader engagement."""
        
        outline_content = self._call_llm(outline_prompt, system_prompt, max_tokens=2000)
        
        outline_data = {
            "content": outline_content,
            "timestamp": datetime.now().isoformat(),
            "structure": self._parse_outline_sections(outline_content)
        }
        
        self.workflow_state["outline"] = outline_data
        print("✅ Outline created")
        return outline_data
    
    def step_3_draft(self) -> Dict:
        """Step 3: Generate the full draft"""
        print("✍️ Step 3: Writing draft...")
        
        research = self.workflow_state["research"]["content"]
        outline = self.workflow_state["outline"]["content"]
        topic = self.workflow_state["research"]["topic"]
        theme = self.workflow_state["research"]["theme"]
        
        draft_prompt = f"""
Write a complete blog post following this outline:

{outline}

Use this research for facts and details:
{research}

STRICT REQUIREMENTS:
- Topic: {topic} (Theme: {theme})
- Length: You MUST write 1000-1200 words. This is critical.
- Write in full paragraphs, not bullet points or lists
- Each main section should be 150-200 words
- Include at least 3 specific examples or case studies
- Use data and statistics from the research
- Tone: Professional but conversational, analytical yet accessible
- Style: Similar to Stratechery or Benedict Evans - data-driven insights with clear implications
- Include subheadings to break up sections (use ## for subheadings)
- End with an engaging question that encourages comments
- Target audience: Tech professionals, entrepreneurs, and technology enthusiasts

You can think through the structure first, but make sure to write the complete, full-length blog post with detailed analysis and insights. Each paragraph should be substantial with specific details and examples.

Write the complete 1000+ word blog post now:
"""
        
        system_prompt = """You are a senior technology writer for "Rallabandi Radar" - a publication focused on technology trends, robotics, AI, and future systems.

Your writing style characteristics:
- Analytical yet accessible to a broad tech audience
- Uses data and examples to support arguments
- Provides unique insights about technology adoption patterns
- Pays special attention to Asian markets and cultural factors
- Discusses trust, security, and human factors in technology
- Concludes with thought-provoking implications

You may think through your approach first, but ensure you write the complete, engaging article content that provides real insights readers can't get elsewhere."""
        
        draft_content = self._call_llm(draft_prompt, system_prompt, max_tokens=10000)
        
        draft_data = {
            "content": draft_content,
            "word_count": len(draft_content.split()),
            "timestamp": datetime.now().isoformat()
        }
        
        self.workflow_state["draft"] = draft_data
        print(f"✅ Draft complete ({draft_data['word_count']} words)")
        return draft_data
    
    def step_4_headlines(self) -> Dict:
        """Step 4: Generate headline options"""
        print("🎯 Step 4: Generating headlines...")
        
        draft = self.workflow_state["draft"]["content"]
        topic = self.workflow_state["research"]["topic"]
        
        headlines_prompt = f"""Based on this blog post about "{topic}":

{draft[:800]}...

Generate exactly 10 compelling headlines. Each headline should:
1. Be 45-65 characters long (optimal for sharing)
2. Clearly convey the main value/insight
3. Use power words or emotional hooks
4. Be specific rather than vague
5. Appeal to technology professionals

Include variety:
- 3 with numbers ("The 5 Ways...", "3 Reasons Why...")
- 2 with questions ("Why Does...", "What Happens When...")
- 3 with bold statements ("The Future of X is Y")
- 2 with curiosity gaps ("The Hidden Truth About X")

Format EXACTLY like this:
1. First headline here
2. Second headline here
3. Third headline here
4. Fourth headline here
5. Fifth headline here
6. Sixth headline here
7. Seventh headline here
8. Eighth headline here
9. Ninth headline here
10. Tenth headline here

Do not add any other text or explanations."""
        
        system_prompt = """You are a headline optimization expert for technology publications.
Create headlines that maximize engagement while accurately representing the content.
Focus on clarity, curiosity, and value proposition."""
        
        headlines_content = self._call_llm(headlines_prompt, system_prompt, max_tokens=1000)
        headlines = self._extract_headlines_list(headlines_content)
        
        headlines_data = {
            "options": headlines,
            "best_headline": headlines[0] if headlines else f"Insights on {topic}",
            "timestamp": datetime.now().isoformat()
        }
        
        self.workflow_state["headlines"] = headlines_data
        print(f"✅ Generated {len(headlines)} headline options")
        return headlines_data
    
    def step_5_review(self) -> Dict:
        """Step 5: Review and provide improvement suggestions"""
        print("🔍 Step 5: Reviewing post quality...")
        
        draft = self.workflow_state["draft"]["content"]
        headlines = self.workflow_state["headlines"]["options"]
        
        review_prompt = f"""
Review this blog post draft for publication quality:

HEADLINES: {headlines[:3]}

CONTENT:
{draft}

Evaluate on these criteria (rate 1-10 each):
1. **Content Quality**: Accuracy, depth, unique insights
2. **Engagement**: Hook, readability, flow
3. **Structure**: Organization, transitions, subheadings
4. **Value**: Practical takeaways, actionable insights
5. **SEO/Shareability**: Headlines, keywords, social appeal

Provide:
- Overall quality score (1-10)
- 3 specific strengths
- 3 specific areas for improvement
- Recommendation: PUBLISH AS-IS / MINOR EDITS / MAJOR REVISION

Be constructive but honest in your assessment.
"""
        
        system_prompt = """You are a senior editor for technology publications with experience at TechCrunch, Wired, and similar outlets.
Provide professional editorial feedback focusing on content quality, reader engagement, and publication standards."""
        
        review_content = self._call_llm(review_prompt, system_prompt, max_tokens=1500)
        
        # Extract quality score
        quality_score = self._extract_quality_score(review_content)
        
        review_data = {
            "content": review_content,
            "quality_score": quality_score,
            "timestamp": datetime.now().isoformat(),
            "recommendation": self._extract_recommendation(review_content)
        }
        
        self.workflow_state["review"] = review_data
        print(f"✅ Review complete (Quality Score: {quality_score}/10)")
        return review_data
    
    def step_6_finalize(self) -> Dict:
        """Step 6: Finalize and save the post"""
        print("✅ Step 6: Finalizing post...")
        
        # Compile final post data
        final_post = {
            "title": self.workflow_state["headlines"]["best_headline"],
            "content": self.workflow_state["draft"]["content"],
            "word_count": self.workflow_state["draft"]["word_count"],
            "topic": self.workflow_state["research"]["topic"],
            "theme": self.workflow_state["research"]["theme"],
            "alternative_headlines": self.workflow_state["headlines"]["options"][1:6],
            "quality_score": self.workflow_state["review"]["quality_score"],
            "recommendation": self.workflow_state["review"]["recommendation"],
            "created_at": datetime.now().isoformat(),
            "generator_version": "SimplePostGenerator v1.0"
        }
        
        # Save to file
        filename = self._save_final_post(final_post)
        final_post["filename"] = filename
        
        self.workflow_state["final"] = final_post
        print(f"🎉 Post saved to: {filename}")
        return final_post
    
    def _parse_outline_sections(self, outline: str) -> List[str]:
        """Parse outline into sections"""
        sections = []
        for line in outline.split('\n'):
            if line.strip() and (line.startswith('#') or line.startswith('**') or line.strip().startswith(('1.', '2.', '3.', '4.', '5.'))):
                sections.append(line.strip())
        return sections
    
    def _extract_headlines_list(self, headlines_content: str) -> List[str]:
        """Extract headlines from numbered list"""
        headlines = []
        lines = headlines_content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Try different patterns for numbered lists
            patterns = [
                r'^\d+\.\s*(.+)$',  # "1. Title"
                r'^\d+\)\s*(.+)$',  # "1) Title"  
                r'^•\s*(.+)$',      # "• Title"
                r'^-\s*(.+)$',      # "- Title"
                r'^\*\s*(.+)$',     # "* Title"
            ]
            
            for pattern in patterns:
                import re
                match = re.match(pattern, line)
                if match:
                    headline = match.group(1).strip()
                    if headline and len(headline) > 10:  # Reasonable length check
                        headlines.append(headline)
                    break
        
        # If no structured headlines found, try to extract any reasonable lines
        if not headlines:
            for line in lines:
                line = line.strip()
                if (line and len(line) > 15 and len(line) < 100 and 
                    not line.startswith(('Generate', 'Based on', 'Headlines', 'Format')) and
                    '?' not in line and ':' in line):
                    headlines.append(line)
        
        return headlines[:10]
    
    def _extract_quality_score(self, review: str) -> int:
        """Extract quality score from review"""
        import re
        patterns = [
            r'overall.*?quality.*?score.*?[:\-\s]*(\d+)',
            r'(\d+)\s*/\s*10',
            r'score[:\-\s]*(\d+)',
            r'quality[:\-\s]*(\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, review, re.IGNORECASE)
            if match:
                score = int(match.group(1))
                return min(max(score, 1), 10)  # Clamp between 1-10
        
        return 6  # Default moderate score
    
    def _extract_recommendation(self, review: str) -> str:
        """Extract recommendation from review"""
        review_lower = review.lower()
        if 'publish as-is' in review_lower or 'ready to publish' in review_lower:
            return "PUBLISH"
        elif 'minor edits' in review_lower or 'small changes' in review_lower:
            return "MINOR_EDITS"
        elif 'major revision' in review_lower or 'significant changes' in review_lower:
            return "MAJOR_REVISION"
        else:
            return "REVIEW_REQUIRED"
    
    def _save_final_post(self, post_data: Dict) -> str:
        """Save the final post to markdown file"""
        import os
        
        # Create directory with proper error handling
        output_dir = "posts/generated"
        try:
            os.makedirs(output_dir, exist_ok=True)
            print(f"📁 Created directory: {output_dir}")
        except Exception as e:
            print(f"⚠️  Could not create {output_dir}: {e}")
            output_dir = "."
        
        # Create filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_title = "".join(c for c in post_data["title"][:50] if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_')
        filename = f"{output_dir}/{timestamp}_{safe_title}.md"
        
        # Create markdown content
        markdown_content = f"""# {post_data['title']}

**Generated**: {post_data['created_at']}  
**Topic**: {post_data['topic']}  
**Theme**: {post_data['theme']}  
**Word Count**: {post_data['word_count']}  
**Quality Score**: {post_data['quality_score']}/10  
**Status**: {post_data['recommendation']}

---

{post_data['content']}

---

## Alternative Headlines
{chr(10).join(f"- {headline}" for headline in post_data['alternative_headlines'])}

## Metadata
- Generator: {post_data['generator_version']}
- Model: {self.model_name}
- Generated: {post_data['created_at']}
"""
        
        # Save file
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return filename
    
    def generate_post(self, topic: str, theme: str) -> Dict:
        """Generate a complete post through the workflow"""
        print(f"🚀 Starting post generation workflow")
        print(f"📋 Topic: {topic}")
        print(f"🎯 Theme: {theme}")
        print("=" * 60)
        
        try:
            # Run the workflow steps
            self.step_1_research(topic, theme)
            self.step_2_outline()
            self.step_3_draft()
            self.step_4_headlines()
            self.step_5_review()
            final_post = self.step_6_finalize()
            
            print("\n" + "=" * 60)
            print("🎉 POST GENERATION COMPLETE!")
            print(f"📰 Title: {final_post['title']}")
            print(f"📊 Word Count: {final_post['word_count']}")
            print(f"⭐ Quality Score: {final_post['quality_score']}/10")
            print(f"✅ Status: {final_post['recommendation']}")
            print(f"💾 File: {final_post['filename']}")
            print("=" * 60)
            
            return final_post
            
        except Exception as e:
            print(f"❌ Error in workflow: {e}")
            return {"error": str(e), "state": self.workflow_state}

def main():
    """Example usage"""
    try:
        # Initialize generator
        generator = SimplePostGenerator(model_name="qwen3:0.6b")
        
        # Generate a post
        post = generator.generate_post(
            topic="The Uncanny Valley in Different Cultures",
            theme="Robotics & AI"
        )
        
        if "error" not in post:
            print(f"\n✨ Success! Check the generated post at: {post['filename']}")
        else:
            print(f"\n❌ Generation failed: {post['error']}")
            
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Ollama is installed: https://ollama.ai/")
        print("2. Start Ollama: `ollama serve`")
        print("3. Install required packages: `pip install ollama`")

if __name__ == "__main__":
    main()