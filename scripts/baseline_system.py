"""
Baseline Post Generation System (No Intelligence Credits)
Simple multi-agent workflow without economic incentives for comparison with IC system
"""

import json
import time
import uuid
from datetime import datetime
from typing import Dict, List, Optional, TypedDict

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("Warning: Ollama not available")


class BaselineState(TypedDict):
    """State object for baseline post generation workflow"""
    topic: str
    theme: str
    task_id: str
    
    # Content pieces
    concept: Optional[str]
    research_sources: List[Dict]
    outline: Optional[str]
    draft: Optional[str]
    headlines: List[str]
    final_post: Optional[str]
    
    # Progress tracking
    current_step: str
    completed_steps: List[str]
    errors: List[str]
    
    # Performance metrics
    generation_time: float
    api_calls_made: int
    total_tokens: int


class BaselineAgent:
    """Base class for baseline agents without IC integration"""
    
    def __init__(self, agent_id: str, name: str, agent_type: str, 
                 model_name: str = "qwen3:8b"):
        self.agent_id = agent_id
        self.name = name
        self.agent_type = agent_type
        self.model_name = model_name
        if OLLAMA_AVAILABLE:
            self.ollama_client = ollama.Client()
        
    def _call_ollama(self, prompt: str, context: str = "") -> str:
        """Make a call to Ollama - no FC restrictions"""
        if not OLLAMA_AVAILABLE:
            return f"Mock response for {self.name}: Generated content for prompt length {len(prompt)}"
        
        full_prompt = f"{context}\n\n{prompt}" if context else prompt
        
        print(f"🤖 {self.name}: Making unrestricted Ollama call")
        print(f"   Prompt length: {len(full_prompt)} characters")
        
        try:
            response = self.ollama_client.chat(
                model=self.model_name,
                messages=[{"role": "user", "content": full_prompt}]
            )
            result = response['message']['content']
            print(f"   ✅ Response received: {len(result)} characters")
            return result
        except Exception as e:
            print(f"   ❌ Ollama call failed: {str(e)}")
            return f"Error: {str(e)}"


class BaselineConceptAgent(BaselineAgent):
    """Generates concepts without FC restrictions"""
    
    def __init__(self):
        super().__init__("baseline_concept", "Baseline Concept Generator", "concept")
    
    def generate_concept(self, state: BaselineState) -> BaselineState:
        """Generate concept without IC constraints"""
        print(f"\n🧠 BASELINE CONCEPT GENERATION")
        print(f"📋 Topic: {state['topic']}")
        
        prompt = f"""
        Generate a compelling concept for a blog post about: {state['topic']}
        Theme: {state['theme']}
        
        Provide:
        1. Core thesis/argument (1-2 sentences)
        2. Why this matters now (timeliness)
        3. Unique angle or insight
        4. Target audience consideration
        
        Format as JSON with keys: thesis, timeliness, unique_angle, audience
        """
        
        try:
            response = self._call_ollama(prompt)
            state["api_calls_made"] += 1
            state["total_tokens"] += len(prompt) + len(response)
            
            # Parse response
            try:
                concept_data = json.loads(response)
                concept = json.dumps(concept_data, indent=2)
                print(f"✅ Concept parsed as JSON")
            except:
                concept = response
                print(f"⚠️  Using raw text concept")
            
            state["concept"] = concept
            state["current_step"] = "concept_generated"
            state["completed_steps"].append("concept")
            
            print(f"✅ BASELINE CONCEPT COMPLETED")
            print(f"📄 Concept preview: {concept[:150]}...")
            
        except Exception as e:
            error_msg = f"Baseline concept generation failed: {str(e)}"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
        
        return state


class BaselineResearchAgent(BaselineAgent):
    """Gathers research without FC restrictions"""
    
    def __init__(self):
        super().__init__("baseline_research", "Baseline Research Agent", "research")
    
    def gather_research(self, state: BaselineState) -> BaselineState:
        """Gather research without IC constraints"""
        print(f"\n🔍 BASELINE RESEARCH GATHERING")
        print(f"📚 Researching: {state['topic']}")
        
        prompt = f"""
        Research the topic: {state['topic']}
        Theme: {state['theme']}
        Concept: {state.get('concept', 'Not provided')}
        
        Provide 5-7 key research sources and insights:
        1. Academic papers or studies
        2. Industry reports
        3. Recent news or developments
        4. Statistical data
        5. Expert opinions or quotes
        
        For each source, provide:
        - Source type and credibility
        - Key finding/insight
        - Relevance to our topic
        - How it supports or challenges our concept
        
        Format as JSON array with objects containing: type, source, insight, relevance, credibility_score
        """
        
        try:
            response = self._call_ollama(prompt, state.get("concept", ""))
            state["api_calls_made"] += 1
            state["total_tokens"] += len(prompt) + len(response)
            
            # Parse research sources
            try:
                sources = json.loads(response)
                if not isinstance(sources, list):
                    sources = [{"type": "general", "source": "AI synthesis", 
                             "insight": response, "relevance": "high", "credibility_score": 0.7}]
                print(f"✅ Parsed {len(sources)} research sources")
            except:
                sources = [{"type": "general", "source": "AI synthesis", 
                          "insight": response, "relevance": "medium", "credibility_score": 0.6}]
                print(f"⚠️  Using fallback research format")
            
            state["research_sources"] = sources
            state["current_step"] = "research_completed"
            state["completed_steps"].append("research")
            
            print(f"✅ BASELINE RESEARCH COMPLETED")
            print(f"📊 Found {len(sources)} sources")
            
        except Exception as e:
            error_msg = f"Baseline research gathering failed: {str(e)}"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
        
        return state


class BaselineSynthesisAgent(BaselineAgent):
    """Creates outlines and drafts without FC restrictions"""
    
    def __init__(self):
        super().__init__("baseline_synthesis", "Baseline Synthesis Agent", "synthesis")
    
    def create_outline(self, state: BaselineState) -> BaselineState:
        """Create outline without IC constraints"""
        print(f"\n📝 BASELINE OUTLINE CREATION")
        print(f"🧩 Creating structure for: {state['topic']}")
        
        # Prepare context
        research_context = "\n".join([
            f"- {source.get('insight', '')} (Source: {source.get('type', 'unknown')})"
            for source in state.get("research_sources", [])
        ])
        
        prompt = f"""
        Create a detailed outline for a blog post about: {state['topic']}
        
        Concept: {state.get('concept', '')}
        
        Research findings:
        {research_context}
        
        Create a compelling outline with:
        1. Hook/Opening (attention-grabbing start)
        2. Main sections (3-5 sections)
        3. Key points for each section
        4. Supporting evidence from research
        5. Conclusion/Call to action
        
        Target length: 800-1200 words
        Format: Structured outline with clear sections and bullet points
        """
        
        try:
            outline = self._call_ollama(prompt, state.get("concept", ""))
            state["api_calls_made"] += 1
            state["total_tokens"] += len(prompt) + len(outline)
            
            state["outline"] = outline
            state["current_step"] = "outline_created"
            state["completed_steps"].append("outline")
            
            print(f"✅ BASELINE OUTLINE COMPLETED")
            print(f"📄 Outline length: {len(outline)} characters")
            
        except Exception as e:
            error_msg = f"Baseline outline creation failed: {str(e)}"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
        
        return state
    
    def write_draft(self, state: BaselineState) -> BaselineState:
        """Write draft without IC constraints"""
        print(f"\n✍️ BASELINE DRAFT WRITING")
        
        prompt = f"""
        Write a complete blog post based on this outline:
        
        {state.get('outline', '')}
        
        Research context:
        {json.dumps(state.get('research_sources', []), indent=2)}
        
        Requirements:
        - 800-1200 words
        - Engaging, conversational tone
        - Clear structure with subheadings
        - Incorporate research findings naturally
        - Strong opening hook and conclusion
        - Use specific examples and data points
        - Target audience: Technology-interested professionals
        
        Write the complete post in markdown format.
        """
        
        try:
            draft = self._call_ollama(prompt, state.get("concept", ""))
            state["api_calls_made"] += 1
            state["total_tokens"] += len(prompt) + len(draft)
            
            state["draft"] = draft
            state["current_step"] = "draft_completed"
            state["completed_steps"].append("draft")
            
            print(f"✅ BASELINE DRAFT COMPLETED")
            print(f"📄 Draft length: {len(draft)} characters")
            
        except Exception as e:
            error_msg = f"Baseline draft writing failed: {str(e)}"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
        
        return state


class BaselinePublicationAgent(BaselineAgent):
    """Finalizes content without FC restrictions"""
    
    def __init__(self):
        super().__init__("baseline_publication", "Baseline Publication Agent", "publication")
    
    def generate_headlines(self, state: BaselineState) -> BaselineState:
        """Generate headlines without IC constraints"""
        print(f"\n📰 BASELINE HEADLINE GENERATION")
        
        prompt = f"""
        Create 10 compelling headlines for this blog post:
        
        Topic: {state['topic']}
        Concept: {state.get('concept', '')}
        
        Draft preview: {state.get('draft', '')[:500]}...
        
        Create headlines that are:
        - Attention-grabbing
        - Specific and clear
        - 6-12 words long
        - SEO-friendly
        - Varied in style (question, statement, how-to, list, etc.)
        
        Return as numbered list of 10 headlines.
        """
        
        try:
            response = self._call_ollama(prompt)
            state["api_calls_made"] += 1
            state["total_tokens"] += len(prompt) + len(response)
            
            # Extract headlines
            headlines = [
                line.strip() for line in response.split('\n') 
                if line.strip() and any(c.isdigit() for c in line[:3])
            ]
            
            state["headlines"] = headlines
            state["current_step"] = "headlines_generated"
            state["completed_steps"].append("headlines")
            
            print(f"✅ BASELINE HEADLINES COMPLETED")
            print(f"📰 Generated {len(headlines)} headlines")
            
        except Exception as e:
            error_msg = f"Baseline headlines generation failed: {str(e)}"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
        
        return state
    
    def finalize_post(self, state: BaselineState) -> BaselineState:
        """Create final post without IC constraints"""
        print(f"\n📄 BASELINE POST FINALIZATION")
        
        # Select best headline (first for simplicity)
        best_headline = state.get("headlines", ["Untitled Post"])[0]
        
        # Create final post
        final_post = f"""# {best_headline}

*Generated by Baseline Multi-Agent System (No Intelligence Credits)*
*Topic: {state['topic']} | Theme: {state['theme']}*
*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*

---

{state.get('draft', '')}

---

## Alternative Headlines:
{chr(10).join(f"- {h}" for h in state.get('headlines', []))}

## Generation Metrics:
- API calls made: {state['api_calls_made']}
- Total tokens processed: {state['total_tokens']}
- Generation time: {state['generation_time']:.1f} seconds
- Completed steps: {len(state['completed_steps'])}
"""
        
        state["final_post"] = final_post
        state["current_step"] = "publication_ready"
        state["completed_steps"].append("publication")
        
        print(f"✅ BASELINE POST FINALIZATION COMPLETED")
        
        return state


class BaselinePostGenerator:
    """Orchestrates baseline post generation without IC system"""
    
    def __init__(self, model_name: str = "qwen3:8b"):
        self.model_name = model_name
        self.agents = {
            'concept': BaselineConceptAgent(),
            'research': BaselineResearchAgent(),
            'synthesis': BaselineSynthesisAgent(),
            'publication': BaselinePublicationAgent()
        }
    
    def generate_post(self, topic: str, theme: str = "general") -> Dict:
        """Generate post using baseline approach"""
        task_id = str(uuid.uuid4())
        
        print(f"\n🔄 BASELINE POST GENERATION STARTED")
        print(f"🎯 Topic: {topic}")
        print(f"🏷️  Theme: {theme}")
        print(f"🤖 Model: {self.model_name}")
        print(f"💡 Approach: No Intelligence Credits (Baseline)")
        
        # Initialize state
        state = BaselineState(
            topic=topic,
            theme=theme,
            task_id=task_id,
            concept=None,
            research_sources=[],
            outline=None,
            draft=None,
            headlines=[],
            final_post=None,
            current_step="starting",
            completed_steps=[],
            errors=[],
            generation_time=0.0,
            api_calls_made=0,
            total_tokens=0
        )
        
        # Execute workflow
        start_time = time.time()
        
        steps = [
            ("generate_concept", self.agents['concept'].generate_concept),
            ("gather_research", self.agents['research'].gather_research),
            ("create_outline", self.agents['synthesis'].create_outline),
            ("write_draft", self.agents['synthesis'].write_draft),
            ("generate_headlines", self.agents['publication'].generate_headlines),
            ("finalize_post", self.agents['publication'].finalize_post)
        ]
        
        print(f"\n🔄 EXECUTING {len(steps)} BASELINE STEPS")
        print("=" * 60)
        
        for i, (step_name, step_function) in enumerate(steps, 1):
            print(f"\n⏳ BASELINE STEP {i}/{len(steps)}: {step_name.replace('_', ' ').title()}")
            try:
                state = step_function(state)
                if state.get("errors"):
                    print(f"⚠️  Step completed with errors: {state['errors'][-1]}")
                    break
                else:
                    print(f"✅ Baseline step {i} completed")
            except Exception as e:
                error_msg = f"Baseline {step_name} failed: {str(e)}"
                print(f"❌ Baseline step {i} failed: {str(e)}")
                state["errors"].append(error_msg)
                break
        
        end_time = time.time()
        state["generation_time"] = end_time - start_time
        
        print("\n" + "=" * 60)
        if len(state.get("completed_steps", [])) == len(steps):
            print("🎉 BASELINE GENERATION COMPLETED!")
        else:
            print(f"⚠️  Baseline stopped after {len(state.get('completed_steps', []))} steps")
        
        print(f"⏱️  Total time: {state['generation_time']:.1f} seconds")
        print(f"📞 API calls: {state['api_calls_made']}")
        print(f"🔤 Tokens processed: {state['total_tokens']}")
        
        # Compile results
        return self._compile_results(state)
    
    def _compile_results(self, state: BaselineState) -> Dict:
        """Compile baseline results for comparison"""
        return {
            "success": state.get("final_post") is not None,
            "final_post": state.get("final_post"),
            "headlines": state.get("headlines", []),
            "concept": state.get("concept"),
            "outline": state.get("outline"),
            "draft": state.get("draft"),
            "research_sources": state.get("research_sources", []),
            "errors": state.get("errors", []),
            "completed_steps": state.get("completed_steps", []),
            "performance_metrics": {
                "generation_time": state["generation_time"],
                "api_calls_made": state["api_calls_made"],
                "total_tokens": state["total_tokens"],
                "steps_completed": len(state.get("completed_steps", [])),
                "error_count": len(state.get("errors", []))
            },
            "metadata": {
                "task_id": state["task_id"],
                "topic": state["topic"],
                "theme": state["theme"],
                "generation_time": datetime.now().isoformat(),
                "model_used": self.model_name,
                "system_type": "baseline"
            }
        }
    
    def save_post(self, results: Dict, output_dir: str = None) -> str:
        """Save baseline post to file"""
        if output_dir is None:
            # Default to project root posts directory
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            output_dir = os.path.join(project_root, "posts", "generated")
        
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        topic_slug = "".join(c if c.isalnum() else "_" for c in results["metadata"]["topic"])[:50]
        filename = f"{timestamp}_BASELINE_{topic_slug}.md"
        filepath = os.path.join(output_dir, filename)
        
        # Create comprehensive post file
        content = f"""{results.get('final_post', 'Baseline post generation failed')}

---

## Baseline System Performance

### Performance Metrics
- **Generation Time**: {results['performance_metrics']['generation_time']:.1f} seconds
- **API Calls Made**: {results['performance_metrics']['api_calls_made']}
- **Total Tokens**: {results['performance_metrics']['total_tokens']}
- **Steps Completed**: {results['performance_metrics']['steps_completed']}/6
- **Errors**: {results['performance_metrics']['error_count']}

### Research Sources
{json.dumps(results['research_sources'], indent=2)}

### Generation Metadata
- **Task ID**: {results['metadata']['task_id']}
- **Topic**: {results['metadata']['topic']}
- **Theme**: {results['metadata']['theme']}
- **Generated**: {results['metadata']['generation_time']}
- **Model**: {results['metadata']['model_used']}
- **System**: {results['metadata']['system_type']}
- **Completed Steps**: {', '.join(results['completed_steps'])}

### Errors (if any)
{chr(10).join(f"- {error}" for error in results['errors']) if results['errors'] else "None"}
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath


if __name__ == "__main__":
    # Test baseline system
    print("Testing Baseline Post Generation System")
    print("=" * 50)
    
    generator = BaselinePostGenerator()
    
    # Generate a test post
    results = generator.generate_post(
        topic="The Future of AI Without Economic Incentives",
        theme="general"
    )
    
    print("\n" + "=" * 50)
    print("BASELINE RESULTS")
    print("=" * 50)
    
    print(f"Success: {results['success']}")
    print(f"Steps Completed: {', '.join(results['completed_steps'])}")
    print(f"Errors: {len(results['errors'])}")
    
    if results['errors']:
        print("Errors encountered:")
        for error in results['errors']:
            print(f"  - {error}")
    
    metrics = results['performance_metrics']
    print(f"\nPerformance Metrics:")
    print(f"  Generation Time: {metrics['generation_time']:.1f} seconds")
    print(f"  API Calls: {metrics['api_calls_made']}")
    print(f"  Tokens Processed: {metrics['total_tokens']}")
    print(f"  Steps Completed: {metrics['steps_completed']}/6")
    
    if results['success'] and results['final_post']:
        # Save the post
        filepath = generator.save_post(results)
        print(f"\nBaseline post saved to: {filepath}")
        
        # Show preview
        print(f"\nPost preview:")
        print(results['final_post'][:500] + "..." if len(results['final_post']) > 500 else results['final_post'])