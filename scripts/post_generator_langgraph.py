#!/usr/bin/env python3
"""
LangGraph-based Post Generator for Rallabandi Radar
Uses Ollama with Qwen2.5-0.5B for automated post creation
"""

import json
import requests
from datetime import datetime
from typing import Dict, List, Any, TypedDict

# For now, we'll implement a simplified workflow structure
# Until LangGraph is installed, we'll use a state-machine approach
try:
    from langgraph.graph import StateGraph, END
    from langgraph.prebuilt import ToolExecutor, ToolInvocation
    LANGGRAPH_AVAILABLE = True
except ImportError:
    print("LangGraph not available. Using simplified workflow.")
    LANGGRAPH_AVAILABLE = False

import ollama

class PostGenerationState(TypedDict):
    """State for the post generation workflow"""
    topic: str
    theme: str
    research_data: Dict[str, Any]
    outline: Dict[str, Any]
    draft: str
    headlines: List[str]
    final_post: Dict[str, Any]
    feedback: List[str]
    iteration_count: int
    max_iterations: int

class PostGeneratorGraph:
    def __init__(self, model_name: str = "qwen3:0.6b"):
        """Initialize the post generator with LangGraph workflow"""
        self.model_name = model_name
        self.client = ollama.Client()
        self.graph = self._create_graph()
        
        # Ensure Ollama model is available
        self._ensure_model_available()
    
    def _ensure_model_available(self):
        """Check if the model is available, pull if not"""
        try:
            models = self.client.list()
            model_names = [model['name'] for model in models['models']]
            if self.model_name not in model_names:
                print(f"Pulling {self.model_name} model...")
                self.client.pull(self.model_name)
                print("Model pulled successfully!")
        except Exception as e:
            print(f"Error checking model: {e}")
    
    def _create_graph(self) -> StateGraph:
        """Create the LangGraph workflow"""
        workflow = StateGraph(PostGenerationState)
        
        # Add nodes
        workflow.add_node("research", self.research_node)
        workflow.add_node("create_outline", self.create_outline_node)
        workflow.add_node("generate_draft", self.generate_draft_node)
        workflow.add_node("generate_headlines", self.generate_headlines_node)
        workflow.add_node("review_and_refine", self.review_and_refine_node)
        workflow.add_node("finalize_post", self.finalize_post_node)
        
        # Add edges
        workflow.add_edge("research", "create_outline")
        workflow.add_edge("create_outline", "generate_draft")
        workflow.add_edge("generate_draft", "generate_headlines")
        workflow.add_edge("generate_headlines", "review_and_refine")
        workflow.add_conditional_edges(
            "review_and_refine",
            self._should_iterate,
            {
                "iterate": "create_outline",  # Go back to improve
                "finalize": "finalize_post"
            }
        )
        workflow.add_edge("finalize_post", END)
        
        # Set entry point
        workflow.set_entry_point("research")
        
        return workflow.compile()
    
    def _call_ollama(self, prompt: str, system_prompt: str = None) -> str:
        """Helper method to call Ollama"""
        try:
            response = self.client.chat(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt or "You are a helpful AI assistant."},
                    {"role": "user", "content": prompt}
                ]
            )
            return response['message']['content']
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return "Error generating response"
    
    def research_node(self, state: PostGenerationState) -> PostGenerationState:
        """Research the topic and gather information"""
        print(f"🔍 Researching: {state['topic']}")
        
        research_prompt = f"""
        Research the topic: "{state['topic']}" for a technology blog post.
        Focus on:
        1. Current trends and developments
        2. Key companies and players
        3. Technical challenges and opportunities
        4. Cultural or regional perspectives (especially Asian markets)
        5. Trust and adoption factors
        
        Provide a structured research summary with key points, statistics, and interesting angles.
        """
        
        system_prompt = """
        You are a technology researcher specializing in robotics, AI, and tech adoption patterns.
        Provide comprehensive, factual research with specific examples and data points.
        Focus on unique insights and less obvious angles.
        """
        
        research_content = self._call_ollama(research_prompt, system_prompt)
        
        # Parse and structure the research
        state["research_data"] = {
            "content": research_content,
            "key_points": self._extract_key_points(research_content),
            "timestamp": datetime.now().isoformat()
        }
        
        return state
    
    def create_outline_node(self, state: PostGenerationState) -> PostGenerationState:
        """Create a structured outline for the post"""
        print("📝 Creating outline...")
        
        outline_prompt = f"""
        Based on this research about "{state['topic']}":
        
        {state['research_data']['content']}
        
        Create a detailed outline for a 800-1200 word blog post following this structure:
        1. Hook (compelling opening)
        2. Context (why this matters now)
        3. Core Analysis (main insights - 3-4 key points)
        4. Implications (what this means for the future)
        5. Conclusion (key takeaway and call to action)
        
        Make it engaging and include specific examples or data points for each section.
        Theme: {state['theme']}
        """
        
        system_prompt = """
        You are an expert content strategist for technology blogs.
        Create detailed outlines that tell compelling stories with clear structure.
        Focus on unique insights and practical implications.
        """
        
        outline_content = self._call_ollama(outline_prompt, system_prompt)
        
        state["outline"] = {
            "content": outline_content,
            "structure": self._parse_outline_structure(outline_content),
            "word_target": 1000
        }
        
        return state
    
    def generate_draft_node(self, state: PostGenerationState) -> PostGenerationState:
        """Generate the full draft based on outline"""
        print("✍️ Writing draft...")
        
        draft_prompt = f"""
        Write a complete blog post based on this outline:
        
        {state['outline']['content']}
        
        Research context:
        {state['research_data']['content']}
        
        Requirements:
        - 800-1200 words
        - Engaging, conversational tone
        - Include specific examples and data
        - Target audience: Tech professionals and enthusiasts
        - Theme: {state['theme']}
        - Include relevant subheadings
        - End with a thought-provoking question for readers
        
        Write the complete post now.
        """
        
        system_prompt = """
        You are an expert technology writer for Rallabandi Radar, focusing on robotics, AI, and tech adoption.
        Your writing style is analytical yet accessible, with unique insights about Asian tech markets and trust frameworks.
        Write engaging content that provides real value to readers.
        """
        
        draft = self._call_ollama(draft_prompt, system_prompt)
        state["draft"] = draft
        
        return state
    
    def generate_headlines_node(self, state: PostGenerationState) -> PostGenerationState:
        """Generate multiple headline options"""
        print("🎯 Generating headlines...")
        
        headlines_prompt = f"""
        Based on this blog post content:
        
        {state['draft'][:500]}...
        
        Generate 10 compelling headlines that:
        1. Are 50-60 characters long
        2. Include power words or emotional hooks
        3. Clearly indicate the value/insight
        4. Match the theme: {state['theme']}
        5. Appeal to tech professionals
        
        Provide variety: some with numbers, some with questions, some with bold statements.
        """
        
        system_prompt = """
        You are a headline optimization expert specializing in technology content.
        Create headlines that maximize click-through rates while accurately representing the content.
        """
        
        headlines_response = self._call_ollama(headlines_prompt, system_prompt)
        headlines = self._extract_headlines(headlines_response)
        state["headlines"] = headlines
        
        return state
    
    def review_and_refine_node(self, state: PostGenerationState) -> PostGenerationState:
        """Review the post and provide feedback for improvement"""
        print("🔍 Reviewing and refining...")
        
        review_prompt = f"""
        Review this blog post draft for quality and engagement:
        
        Title options: {state['headlines'][:3]}
        Content: {state['draft']}
        
        Evaluate:
        1. Content quality and accuracy
        2. Engagement and readability
        3. Structure and flow
        4. Unique insights provided
        5. Call to action effectiveness
        
        Provide specific feedback and suggestions for improvement.
        Rate overall quality from 1-10.
        """
        
        system_prompt = """
        You are a senior editor for technology publications.
        Provide constructive feedback focusing on content quality, reader engagement, and editorial standards.
        """
        
        feedback = self._call_ollama(review_prompt, system_prompt)
        
        # Parse feedback and determine if iteration is needed
        quality_score = self._extract_quality_score(feedback)
        state["feedback"] = state.get("feedback", []) + [feedback]
        state["iteration_count"] = state.get("iteration_count", 0) + 1
        
        # Store quality assessment for decision making
        state["quality_score"] = quality_score
        
        return state
    
    def finalize_post_node(self, state: PostGenerationState) -> PostGenerationState:
        """Finalize the post with metadata and formatting"""
        print("✅ Finalizing post...")
        
        # Select best headline
        best_headline = state["headlines"][0] if state["headlines"] else "Untitled Post"
        
        # Create final post structure
        final_post = {
            "title": best_headline,
            "content": state["draft"],
            "theme": state["theme"],
            "topic": state["topic"],
            "word_count": len(state["draft"].split()),
            "headlines_alternatives": state["headlines"][1:5],
            "research_summary": state["research_data"]["key_points"],
            "created_at": datetime.now().isoformat(),
            "iterations": state["iteration_count"],
            "quality_feedback": state["feedback"][-1] if state["feedback"] else None
        }
        
        state["final_post"] = final_post
        
        # Save to file
        self._save_post(final_post)
        
        return state
    
    def _should_iterate(self, state: PostGenerationState) -> str:
        """Decide whether to iterate or finalize"""
        max_iterations = state.get("max_iterations", 2)
        current_iteration = state.get("iteration_count", 0)
        quality_score = state.get("quality_score", 5)
        
        # Iterate if quality is low and we haven't hit max iterations
        if quality_score < 7 and current_iteration < max_iterations:
            print(f"🔄 Quality score: {quality_score}. Iterating... ({current_iteration}/{max_iterations})")
            return "iterate"
        else:
            print(f"✅ Finalizing post. Quality score: {quality_score}")
            return "finalize"
    
    def _extract_key_points(self, research_content: str) -> List[str]:
        """Extract key points from research content"""
        # Simple extraction - in production, this could be more sophisticated
        lines = research_content.split('\n')
        key_points = [line.strip() for line in lines if line.strip() and (line.startswith('•') or line.startswith('-') or line.startswith('*'))]
        return key_points[:10]  # Top 10 points
    
    def _parse_outline_structure(self, outline: str) -> Dict:
        """Parse outline into structured format"""
        return {
            "sections": outline.split('\n\n'),
            "estimated_words": len(outline.split()) * 8  # Rough estimate
        }
    
    def _extract_headlines(self, headlines_response: str) -> List[str]:
        """Extract headlines from the response"""
        lines = headlines_response.split('\n')
        headlines = []
        for line in lines:
            line = line.strip()
            if line and (line.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.')) or 
                        line.startswith('•') or line.startswith('-')):
                # Remove numbering/bullets
                headline = line.split('.', 1)[-1].strip() if '.' in line else line.replace('•', '').replace('-', '').strip()
                if headline:
                    headlines.append(headline)
        return headlines[:10]
    
    def _extract_quality_score(self, feedback: str) -> int:
        """Extract quality score from feedback"""
        # Look for patterns like "8/10", "score: 7", etc.
        import re
        patterns = [r'(\d+)/10', r'score[:\s]+(\d+)', r'quality[:\s]+(\d+)', r'(\d+)\s*out\s*of\s*10']
        
        for pattern in patterns:
            match = re.search(pattern, feedback, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        # Default score if not found
        return 6
    
    def _save_post(self, post_data: Dict):
        """Save the generated post to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"posts/generated/post_{timestamp}.md"
        
        # Create directory if it doesn't exist
        import os
        os.makedirs("posts/generated", exist_ok=True)
        
        # Format as markdown
        content = f"""# {post_data['title']}

**Theme**: {post_data['theme']}
**Topic**: {post_data['topic']}
**Word Count**: {post_data['word_count']}
**Created**: {post_data['created_at']}
**Iterations**: {post_data['iterations']}

## Alternative Headlines
{chr(10).join(f"- {headline}" for headline in post_data['headlines_alternatives'])}

## Content

{post_data['content']}

---

## Generation Metadata
- Research Summary: {len(post_data['research_summary'])} key points identified
- Quality Feedback: {post_data['quality_feedback'][:200] if post_data['quality_feedback'] else 'None'}...
"""
        
        with open(filename, 'w') as f:
            f.write(content)
        
        print(f"📄 Post saved to: {filename}")
        return filename
    
    def generate_post(self, topic: str, theme: str, max_iterations: int = 2) -> Dict:
        """Main method to generate a complete post"""
        print(f"🚀 Starting post generation for: {topic}")
        print(f"📋 Theme: {theme}")
        print("-" * 50)
        
        initial_state = PostGenerationState(
            topic=topic,
            theme=theme,
            research_data={},
            outline={},
            draft="",
            headlines=[],
            final_post={},
            feedback=[],
            iteration_count=0,
            max_iterations=max_iterations
        )
        
        # Run the workflow
        final_state = self.graph.invoke(initial_state)
        
        print("🎉 Post generation complete!")
        print(f"📊 Final Quality Score: {final_state.get('quality_score', 'N/A')}")
        print(f"🔄 Iterations: {final_state['iteration_count']}")
        
        return final_state["final_post"]

def main():
    """Example usage"""
    generator = PostGeneratorGraph()
    
    # Example post generation
    post = generator.generate_post(
        topic="The Psychology of Human-Robot Relationships",
        theme="Robotics & AI",
        max_iterations=2
    )
    
    print("\n" + "="*60)
    print("GENERATED POST SUMMARY:")
    print(f"Title: {post['title']}")
    print(f"Word Count: {post['word_count']}")
    print(f"Theme: {post['theme']}")
    print("="*60)

if __name__ == "__main__":
    main()