"""
FC-Integrated LangGraph Agents for Rallabandi Radar
Implements the multi-agent post generation system with Foundational Coins economics
"""

from typing import Dict, List, Optional, TypedDict, Annotated
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
import ollama
import json
import time
from datetime import datetime

from fc_system import FCEconomicSystem, QualityAssessor


class PostGenerationState(TypedDict):
    """State object for the post generation workflow"""
    messages: Annotated[List[BaseMessage], add_messages]
    topic: str
    theme: str
    fc_system: FCEconomicSystem
    task_id: str
    
    # Content pieces
    concept: Optional[str]
    research_sources: List[Dict]
    outline: Optional[str]
    draft: Optional[str]
    headlines: List[str]
    final_post: Optional[str]
    
    # Quality metrics
    quality_scores: Dict[str, float]
    fc_transactions: List[Dict]
    
    # Progress tracking
    current_step: str
    completed_steps: List[str]
    errors: List[str]


class FCLangGraphAgent:
    """Base class for FC-integrated LangGraph agents"""
    
    def __init__(self, agent_id: str, name: str, agent_type: str, 
                 model_name: str = "qwen3:8b"):
        self.agent_id = agent_id
        self.name = name
        self.agent_type = agent_type
        self.model_name = model_name
        self.ollama_client = ollama.Client()
        
    def _call_ollama(self, prompt: str, context: str = "") -> str:
        """Make a call to Ollama with FC spending tracking"""
        full_prompt = f"{context}\n\n{prompt}" if context else prompt
        
        print(f"🤖 {self.name}: Making Ollama call with {self.model_name}")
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
            raise Exception(f"Ollama call failed for {self.agent_id}: {str(e)}")
    
    def _spend_for_compute(self, fc_system: FCEconomicSystem, reason: str, task_id: str) -> bool:
        """Attempt to spend FC for compute access"""
        print(f"💰 {self.name}: Attempting to spend 4 FC for compute access")
        success, transaction = fc_system.spend_fc(
            self.agent_id, "compute_access", reason, task_id
        )
        if success:
            print(f"   ✅ Successfully spent 4 FC (Balance: {fc_system.agents[self.agent_id].fc_balance} FC)")
        else:
            print(f"   ❌ Insufficient FC balance ({fc_system.agents[self.agent_id].fc_balance} FC)")
        return success
    
    def _earn_for_contribution(self, fc_system: FCEconomicSystem, 
                              contribution_type: str, reason: str, 
                              quality_score: float, task_id: str):
        """Earn FC for valuable contribution"""
        print(f"🏆 {self.name}: Earning FC for {contribution_type}")
        print(f"   Quality score: {quality_score:.2f}")
        transaction = fc_system.earn_fc(
            self.agent_id, contribution_type, reason, quality_score, task_id
        )
        print(f"   ✅ Earned {transaction.amount} FC (Balance: {fc_system.agents[self.agent_id].fc_balance} FC)")


class ConceptAgent(FCLangGraphAgent):
    """Generates initial concept and validates ideas"""
    
    def __init__(self):
        super().__init__("concept_1", "Concept Generator", "concept")
    
    def generate_concept(self, state: PostGenerationState) -> PostGenerationState:
        """Generate initial concept for the post"""
        print(f"\n🧠 CONCEPT GENERATION STARTING")
        print(f"📋 Topic: {state['topic']}")
        print(f"🏷️  Theme: {state['theme']}")
        
        fc_system = state["fc_system"]
        task_id = state["task_id"]
        
        # Check FC balance and spend for compute
        if not self._spend_for_compute(fc_system, "Generate initial concept", task_id):
            error_msg = "Concept agent insufficient FC balance"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
            return state
        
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
            print(f"🎯 Generating concept for: {state['topic']}")
            response = self._call_ollama(prompt)
            
            # Parse response
            try:
                concept_data = json.loads(response)
                concept = json.dumps(concept_data, indent=2)
                print(f"✅ Concept parsed successfully as JSON")
            except:
                concept = response  # Fallback to raw text
                print(f"⚠️  Using raw text concept (JSON parsing failed)")
            
            state["concept"] = concept
            state["current_step"] = "concept_generated"
            state["completed_steps"].append("concept")
            
            # Assess quality and earn FC
            quality_score = self._assess_concept_quality(concept)
            print(f"📊 Concept quality assessed: {quality_score:.2f}")
            
            self._earn_for_contribution(
                fc_system, "novel_connection", 
                f"Generated concept for {state['topic']}", 
                quality_score, task_id
            )
            
            state["quality_scores"]["concept"] = quality_score
            state["messages"].append(
                AIMessage(content=f"Concept generated by {self.name}: {concept[:200]}...")
            )
            
            print(f"✅ CONCEPT GENERATION COMPLETED")
            print(f"📄 Concept preview: {concept[:150]}...")
            
        except Exception as e:
            error_msg = f"Concept generation failed: {str(e)}"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
        
        return state
    
    def _assess_concept_quality(self, concept: str) -> float:
        """Assess quality of generated concept"""
        # Simple heuristics - could be enhanced with more sophisticated analysis
        length_score = min(1.0, len(concept) / 500)  # Prefer substantial concepts
        structure_score = 1.0 if "thesis" in concept.lower() else 0.5
        novelty_score = 0.8  # Placeholder - could analyze for originality
        
        return (length_score + structure_score + novelty_score) / 3


class ResearchAgent(FCLangGraphAgent):
    """Gathers and validates research sources"""
    
    def __init__(self):
        super().__init__("research_1", "Research Specialist", "research")
    
    def gather_research(self, state: PostGenerationState) -> PostGenerationState:
        """Gather research sources and information"""
        print(f"\n🔍 RESEARCH GATHERING STARTING")
        print(f"📚 Researching: {state['topic']}")
        
        fc_system = state["fc_system"]
        task_id = state["task_id"]
        
        # Spend FC for search quota
        print(f"💰 {self.name}: Attempting to spend 1 FC for search quota")
        search_success, _ = fc_system.spend_fc(
            self.agent_id, "search_quota", "Research topic sources", task_id
        )
        if not search_success:
            error_msg = "Research agent insufficient FC for search"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
            return state
        print(f"   ✅ Search quota acquired")
        
        # Spend FC for compute
        if not self._spend_for_compute(fc_system, "Process research", task_id):
            error_msg = "Research agent insufficient FC for compute"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
            return state
        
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
            print(f"🔎 Gathering research sources...")
            response = self._call_ollama(prompt, state.get("concept", ""))
            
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
                print(f"⚠️  Using fallback research format (JSON parsing failed)")
            
            state["research_sources"] = sources
            state["current_step"] = "research_completed"
            state["completed_steps"].append("research")
            
            # Assess quality and earn FC
            quality_score = self._assess_research_quality(sources)
            print(f"📊 Research quality assessed: {quality_score:.2f}")
            
            self._earn_for_contribution(
                fc_system, "retrieval", 
                f"Gathered {len(sources)} research sources", 
                quality_score, task_id
            )
            
            state["quality_scores"]["research"] = quality_score
            state["messages"].append(
                AIMessage(content=f"Research completed by {self.name}: {len(sources)} sources gathered")
            )
            
            print(f"✅ RESEARCH GATHERING COMPLETED")
            print(f"📊 Found {len(sources)} sources with avg quality {quality_score:.2f}")
            
        except Exception as e:
            error_msg = f"Research gathering failed: {str(e)}"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
        
        return state
    
    def _assess_research_quality(self, sources: List[Dict]) -> float:
        """Assess quality of research sources"""
        if not sources:
            return 0.0
        
        # Factor in number of sources, credibility, and diversity
        source_count_score = min(1.0, len(sources) / 6)
        
        avg_credibility = sum(
            source.get("credibility_score", 0.5) for source in sources
        ) / len(sources)
        
        type_diversity = len(set(source.get("type", "unknown") for source in sources)) / 5
        
        return (source_count_score + avg_credibility + type_diversity) / 3


class SynthesisAgent(FCLangGraphAgent):
    """Synthesizes research into coherent outline and draft"""
    
    def __init__(self):
        super().__init__("synthesis_1", "Synthesis Specialist", "synthesis")
    
    def create_outline(self, state: PostGenerationState) -> PostGenerationState:
        """Create structured outline from concept and research"""
        print(f"\n📝 OUTLINE CREATION STARTING")
        print(f"🧩 Creating structure for: {state['topic']}")
        
        fc_system = state["fc_system"]
        task_id = state["task_id"]
        
        # Check synthesis privilege (higher cost)
        if not fc_system.can_afford(self.agent_id, "synthesis_privilege"):
            error_msg = "Synthesis agent cannot afford synthesis privilege"
            print(f"❌ {error_msg} (Need 10 FC, have {fc_system.agents[self.agent_id].fc_balance} FC)")
            state["errors"].append(error_msg)
            return state
        
        # Spend for synthesis privilege
        print(f"💰 {self.name}: Spending 10 FC for synthesis privilege")
        success, _ = fc_system.spend_fc(
            self.agent_id, "synthesis_privilege", "Create post outline", task_id
        )
        if not success:
            return state
        print(f"   ✅ Synthesis privilege acquired")
        
        # Also spend for compute
        if not self._spend_for_compute(fc_system, "Generate outline", task_id):
            error_msg = "Synthesis agent insufficient FC for compute"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
            return state
        
        # Prepare context
        research_context = "\n".join([
            f"- {source.get('insight', '')} (Source: {source.get('type', 'unknown')})"
            for source in state.get("research_sources", [])
        ])
        
        print(f"📚 Using {len(state.get('research_sources', []))} research sources")
        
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
            print(f"🏗️  Generating structured outline...")
            outline = self._call_ollama(prompt, state.get("concept", ""))
            
            state["outline"] = outline
            state["current_step"] = "outline_created"
            state["completed_steps"].append("outline")
            
            # Assess quality and earn FC
            quality_score = self._assess_outline_quality(outline, state.get("research_sources", []))
            print(f"📊 Outline quality assessed: {quality_score:.2f}")
            
            self._earn_for_contribution(
                fc_system, "synthesis", 
                "Created structured post outline", 
                quality_score, task_id
            )
            
            state["quality_scores"]["outline"] = quality_score
            state["messages"].append(
                AIMessage(content=f"Outline created by {self.name}")
            )
            
            print(f"✅ OUTLINE CREATION COMPLETED")
            print(f"📄 Outline length: {len(outline)} characters")
            
        except Exception as e:
            error_msg = f"Outline creation failed: {str(e)}"
            print(f"❌ {error_msg}")
            state["errors"].append(error_msg)
        
        return state
    
    def write_draft(self, state: PostGenerationState) -> PostGenerationState:
        """Write full draft from outline"""
        fc_system = state["fc_system"]
        task_id = state["task_id"]
        
        # Spend for compute (large context)
        if not self._spend_for_compute(fc_system, "Write full draft", task_id):
            state["errors"].append("Synthesis agent insufficient FC for draft compute")
            return state
        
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
            
            state["draft"] = draft
            state["current_step"] = "draft_completed"
            state["completed_steps"].append("draft")
            
            # Assess quality and earn FC
            quality_score = self._assess_draft_quality(draft)
            self._earn_for_contribution(
                fc_system, "synthesis", 
                "Wrote complete post draft", 
                quality_score, task_id
            )
            
            state["quality_scores"]["draft"] = quality_score
            state["messages"].append(
                AIMessage(content=f"Draft completed by {self.name}: {len(draft)} characters")
            )
            
        except Exception as e:
            state["errors"].append(f"Draft writing failed: {str(e)}")
        
        return state
    
    def _assess_outline_quality(self, outline: str, sources: List[Dict]) -> float:
        """Assess quality of outline"""
        if not outline:
            return 0.0
        
        length_score = min(1.0, len(outline) / 1000)
        structure_score = 1.0 if outline.count('\n') > 10 else 0.5  # Check for structure
        source_integration = 1.0 if len(sources) > 0 else 0.3
        
        return (length_score + structure_score + source_integration) / 3
    
    def _assess_draft_quality(self, draft: str) -> float:
        """Assess quality of draft"""
        if not draft:
            return 0.0
        
        word_count = len(draft.split())
        length_score = 1.0 if 800 <= word_count <= 1200 else max(0.3, min(1.0, word_count / 1000))
        structure_score = 1.0 if draft.count('#') >= 3 else 0.6  # Check for headings
        readability_score = 0.8  # Placeholder
        
        return (length_score + structure_score + readability_score) / 3


class CritiqueAgent(FCLangGraphAgent):
    """Reviews and improves content quality"""
    
    def __init__(self):
        super().__init__("critique_1", "Quality Critic", "critique")
    
    def review_content(self, state: PostGenerationState) -> PostGenerationState:
        """Review draft for quality and improvements"""
        fc_system = state["fc_system"]
        task_id = state["task_id"]
        
        # Spend for peer evaluation
        success, _ = fc_system.spend_fc(
            self.agent_id, "peer_evaluation", "Review draft quality", task_id
        )
        if not success:
            state["errors"].append("Critique agent insufficient FC for evaluation")
            return state
        
        # Spend for compute
        if not self._spend_for_compute(fc_system, "Analyze content quality", task_id):
            state["errors"].append("Critique agent insufficient FC for compute")
            return state
        
        prompt = f"""
        Review this blog post draft for quality and provide improvement suggestions:
        
        DRAFT:
        {state.get('draft', '')}
        
        ORIGINAL CONCEPT:
        {state.get('concept', '')}
        
        Evaluate:
        1. Clarity and coherence
        2. Argument strength
        3. Evidence support
        4. Engagement factor
        5. Structure and flow
        6. Factual accuracy concerns
        7. Missing elements
        
        Provide:
        - Overall quality score (0-10)
        - Top 3 strengths
        - Top 3 improvement areas
        - Specific suggestions for enhancement
        
        Format as JSON with keys: score, strengths, improvements, suggestions
        """
        
        try:
            response = self._call_ollama(prompt)
            
            # Parse review
            try:
                review = json.loads(response)
                quality_score_raw = review.get("score", 6) / 10  # Convert to 0-1 scale
            except:
                review = {"score": 6, "strengths": [], "improvements": [], "suggestions": response}
                quality_score_raw = 0.6
            
            state["quality_scores"]["critique_review"] = quality_score_raw
            state["current_step"] = "critique_completed"
            state["completed_steps"].append("critique")
            
            # Earn FC for critical evaluation
            critique_quality = self._assess_critique_quality(review)
            self._earn_for_contribution(
                fc_system, "critical_evaluation", 
                "Provided quality review and improvement suggestions", 
                critique_quality, task_id
            )
            
            state["messages"].append(
                AIMessage(content=f"Content reviewed by {self.name}: Score {review.get('score', 'N/A')}/10")
            )
            
        except Exception as e:
            state["errors"].append(f"Content review failed: {str(e)}")
        
        return state
    
    def _assess_critique_quality(self, review: Dict) -> float:
        """Assess quality of the critique itself"""
        completeness = 1.0 if all(key in review for key in ["score", "strengths", "improvements"]) else 0.5
        constructiveness = 1.0 if len(review.get("suggestions", [])) > 0 else 0.3
        accuracy = 0.8  # Placeholder - would need ground truth
        
        return (completeness + constructiveness + accuracy) / 3


class PublicationAgent(FCLangGraphAgent):
    """Finalizes content and creates publication-ready post"""
    
    def __init__(self):
        super().__init__("publication_1", "Publication Editor", "publication")
    
    def generate_headlines(self, state: PostGenerationState) -> PostGenerationState:
        """Generate multiple headline options"""
        fc_system = state["fc_system"]
        task_id = state["task_id"]
        
        if not self._spend_for_compute(fc_system, "Generate headlines", task_id):
            state["errors"].append("Publication agent insufficient FC for headlines")
            return state
        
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
            
            # Extract headlines
            headlines = [
                line.strip() for line in response.split('\n') 
                if line.strip() and any(c.isdigit() for c in line[:3])
            ]
            
            state["headlines"] = headlines
            state["current_step"] = "headlines_generated"
            state["completed_steps"].append("headlines")
            
            # Earn FC for interpretation
            quality_score = len(headlines) / 10  # Simple quality based on count
            self._earn_for_contribution(
                fc_system, "interpretation", 
                f"Generated {len(headlines)} headline options", 
                quality_score, task_id
            )
            
            state["messages"].append(
                AIMessage(content=f"Headlines generated by {self.name}: {len(headlines)} options")
            )
            
        except Exception as e:
            state["errors"].append(f"Headlines generation failed: {str(e)}")
        
        return state
    
    def finalize_post(self, state: PostGenerationState) -> PostGenerationState:
        """Create final publication-ready post"""
        fc_system = state["fc_system"]
        task_id = state["task_id"]
        
        # Spend for visualization tools (formatting)
        success, _ = fc_system.spend_fc(
            self.agent_id, "visualization_tools", "Format final post", task_id
        )
        if not success:
            state["errors"].append("Publication agent insufficient FC for formatting")
            return state
        
        # Select best headline (first for now)
        best_headline = state.get("headlines", ["Untitled Post"])[0]
        
        # Create final post with metadata
        final_post = f"""# {best_headline}

*Generated by Rallabandi Radar FC System*
*Topic: {state['topic']} | Theme: {state['theme']}*
*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*

---

{state.get('draft', '')}

---

## Alternative Headlines:
{chr(10).join(f"- {h}" for h in state.get('headlines', []))}

## Generation Metrics:
- Total FC transactions: {len(state.get('fc_transactions', []))}
- Quality scores: {state.get('quality_scores', {})}
- Participating agents: {len(state['fc_system'].agents)}
"""
        
        state["final_post"] = final_post
        state["current_step"] = "publication_ready"
        state["completed_steps"].append("publication")
        
        # Earn FC for final publication (distributed)
        self._earn_for_contribution(
            fc_system, "final_publication", 
            "Finalized publication-ready post", 
            1.0, task_id  # Full quality for completion
        )
        
        state["messages"].append(
            AIMessage(content=f"Post finalized by {self.name}: Ready for publication")
        )
        
        return state


if __name__ == "__main__":
    # Test individual agents
    from fc_system import FCEconomicSystem
    import uuid
    
    fc_system = FCEconomicSystem()
    
    # Register agents
    fc_system.register_agent("concept_1", "Concept Generator", "concept")
    fc_system.register_agent("research_1", "Research Specialist", "research")
    fc_system.register_agent("synthesis_1", "Synthesis Specialist", "synthesis")
    fc_system.register_agent("critique_1", "Quality Critic", "critique")
    fc_system.register_agent("publication_1", "Publication Editor", "publication")
    
    # Test state
    test_state = PostGenerationState(
        messages=[],
        topic="AI Trust in Autonomous Vehicles",
        theme="trust",
        fc_system=fc_system,
        task_id=str(uuid.uuid4()),
        concept=None,
        research_sources=[],
        outline=None,
        draft=None,
        headlines=[],
        final_post=None,
        quality_scores={},
        fc_transactions=[],
        current_step="starting",
        completed_steps=[],
        errors=[]
    )
    
    # Test concept agent
    concept_agent = ConceptAgent()
    test_state = concept_agent.generate_concept(test_state)
    
    print("System stats after concept:", fc_system.get_system_stats())
    print("Concept agent stats:", fc_system.get_agent_stats("concept_1"))