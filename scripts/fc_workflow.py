"""
FC-based Post Generation Workflow using LangGraph
Implements multi-agent workflow with Intelligence Credits economy
Enhanced with Supervisor Agent for orchestration and feedback loops
"""

import json
import os
import time
from typing import Dict, List, Optional, TypedDict, Annotated
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages

from fc_system import FCEconomicSystem
from fc_agents import (
    PostGenerationState, ConceptAgent, ResearchAgent, 
    SynthesisAgent, CritiqueAgent, PublicationAgent
)
from supervisor_agent import SupervisorAgent

from typing import Dict, List, Optional, Literal
import uuid
import json
import os
from datetime import datetime

try:
    from langgraph.graph import StateGraph, END, START
    from langgraph.graph.message import add_messages
    from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
    LANGGRAPH_AVAILABLE = True
except ImportError:
    # Fallback implementation without LangGraph
    LANGGRAPH_AVAILABLE = False
    print("Warning: LangGraph not available. Using fallback implementation.")

from fc_system import FCEconomicSystem
from fc_agents import (
    PostGenerationState, ConceptAgent, ResearchAgent, 
    SynthesisAgent, CritiqueAgent, PublicationAgent
)


class FCPostGenerationWorkflow:
    """Orchestrates the FC-based post generation workflow"""
    
    def __init__(self, model_name: str = "qwen3:8b"):
        self.model_name = model_name
        self.fc_system = FCEconomicSystem()
        self.agents = self._initialize_agents()
        self.workflow = self._build_workflow() if LANGGRAPH_AVAILABLE else None
        
    def _initialize_agents(self) -> Dict:
        """Initialize all agents and register them in FC system"""
        agents = {
            'concept': ConceptAgent(),
            'research': ResearchAgent(), 
            'synthesis': SynthesisAgent(),
            'critique': CritiqueAgent(),
            'publication': PublicationAgent()
        }
        
        # Register all agents in FC system
        for agent_name, agent in agents.items():
            self.fc_system.register_agent(
                agent.agent_id, 
                agent.name, 
                agent.agent_type,
                specializations=[agent_name]
            )
        
        return agents
    
    def _build_workflow(self) -> Optional[StateGraph]:
        """Build the LangGraph workflow"""
        if not LANGGRAPH_AVAILABLE:
            return None
            
        workflow = StateGraph(PostGenerationState)
        
        # Add nodes for each agent step
        workflow.add_node("generate_concept", self.agents['concept'].generate_concept)
        workflow.add_node("gather_research", self.agents['research'].gather_research)
        workflow.add_node("create_outline", self.agents['synthesis'].create_outline)
        workflow.add_node("write_draft", self.agents['synthesis'].write_draft)
        workflow.add_node("review_content", self.agents['critique'].review_content)
        workflow.add_node("generate_headlines", self.agents['publication'].generate_headlines)
        workflow.add_node("finalize_post", self.agents['publication'].finalize_post)
        
        # Define workflow edges
        workflow.add_edge(START, "generate_concept")
        workflow.add_edge("generate_concept", "gather_research")
        workflow.add_edge("gather_research", "create_outline")
        workflow.add_edge("create_outline", "write_draft")
        workflow.add_edge("write_draft", "review_content")
        workflow.add_edge("review_content", "generate_headlines")
        workflow.add_edge("generate_headlines", "finalize_post")
        workflow.add_edge("finalize_post", END)
        
        return workflow.compile()
    
    def _fallback_workflow(self, initial_state: PostGenerationState) -> PostGenerationState:
        """Fallback sequential execution when LangGraph is not available"""
        state = initial_state.copy()
        
        steps = [
            ("generate_concept", self.agents['concept'].generate_concept),
            ("gather_research", self.agents['research'].gather_research),
            ("create_outline", self.agents['synthesis'].create_outline),
            ("write_draft", self.agents['synthesis'].write_draft),
            ("review_content", self.agents['critique'].review_content),
            ("generate_headlines", self.agents['publication'].generate_headlines),
            ("finalize_post", self.agents['publication'].finalize_post)
        ]
        
        print(f"\n🔄 STARTING FC POST GENERATION WORKFLOW")
        print(f"🎯 Topic: {state['topic']}")
        print(f"🏷️  Theme: {state['theme']}")
        print(f"📋 {len(steps)} steps to complete")
        print("=" * 60)
        
        for i, (step_name, step_function) in enumerate(steps, 1):
            print(f"\n⏳ STEP {i}/{len(steps)}: {step_name.replace('_', ' ').title()}")
            try:
                state = step_function(state)
                if state.get("errors"):
                    print(f"⚠️  Step completed with errors: {state['errors'][-1]}")
                    break
                else:
                    print(f"✅ Step {i} completed successfully")
            except Exception as e:
                error_msg = f"{step_name} failed: {str(e)}"
                print(f"❌ Step {i} failed: {str(e)}")
                state["errors"].append(error_msg)
                break
        
        print("\n" + "=" * 60)
        if len(state.get("completed_steps", [])) == len(steps):
            print("🎉 ALL STEPS COMPLETED SUCCESSFULLY!")
        else:
            print(f"⚠️  Workflow stopped after {len(state.get('completed_steps', []))} steps")
        
        return state
    
    def generate_post(self, topic: str, theme: str = "general", use_supervisor: bool = True) -> Dict:
        """Generate a complete post using the FC workflow with supervisor orchestration"""
        task_id = str(uuid.uuid4())
        
        print(f"\n🪙 FC POST GENERATION STARTED")
        print(f"🎯 Topic: {topic}")
        print(f"🏷️  Theme: {theme}")
        print(f"🆔 Task ID: {task_id}")
        print(f"🤖 Model: {self.model_name}")
        print(f"🧑‍💼 Supervisor Mode: {use_supervisor}")
        
        # Initialize state
        initial_state = PostGenerationState(
            messages=[HumanMessage(content=f"Generate post about: {topic}")],
            topic=topic,
            theme=theme,
            fc_system=self.fc_system,
            task_id=task_id,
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
        
        # Show initial FC status
        initial_stats = self.fc_system.get_system_stats()
        print(f"\n💰 INITIAL FC SYSTEM STATUS:")
        print(f"   FC in circulation: {initial_stats['fc_in_circulation']}")
        print(f"   Active agents: {initial_stats['active_agents']}")
        for agent_id, agent in self.fc_system.agents.items():
            print(f"   {agent.name}: {agent.fc_balance} FC")
        
        # Execute workflow
        start_time = datetime.now()
        
        if use_supervisor:
            # Use supervisor agent for orchestration
            print(f"\n🧑‍💼 Using Supervisor Agent orchestration...")
            try:
                supervisor = SupervisorAgent(self.fc_system)
                final_state = supervisor.orchestrate_workflow(initial_state)
            except Exception as e:
                print(f"❌ Supervisor workflow failed: {str(e)}")
                print(f"🔄 Falling back to sequential workflow...")
                final_state = self._fallback_workflow(initial_state)
        elif self.workflow and LANGGRAPH_AVAILABLE:
            print(f"\n🔗 Using LangGraph workflow...")
            try:
                final_state = self.workflow.invoke(initial_state)
            except Exception as e:
                print(f"❌ LangGraph workflow failed: {str(e)}")
                print(f"🔄 Falling back to sequential workflow...")
                final_state = self._fallback_workflow(initial_state)
        else:
            print(f"\n🔄 Using fallback sequential workflow...")
            final_state = self._fallback_workflow(initial_state)
        
        end_time = datetime.now()
        generation_time = (end_time - start_time).total_seconds()
        
        # Show final FC status
        final_stats = self.fc_system.get_system_stats()
        print(f"\n💰 FINAL FC SYSTEM STATUS:")
        print(f"   FC in circulation: {final_stats['fc_in_circulation']}")
        print(f"   Total FC earned: {final_stats['total_fc_minted'] - initial_stats['total_fc_minted']}")
        print(f"   Total FC spent: {final_stats['total_fc_burned'] - initial_stats['total_fc_burned']}")
        print(f"   Generation time: {generation_time:.1f} seconds")
        
        # Compile results
        results = self._compile_results(final_state, task_id)
        
        return results
    
    def _compile_results(self, final_state: PostGenerationState, task_id: str) -> Dict:
        """Compile final results and FC analytics"""
        
        # Get all FC transactions for this task
        task_transactions = [
            t for agent in self.fc_system.agents.values()
            for t in agent.transactions
            if t.related_task_id == task_id
        ]
        
        # Calculate FC flow
        total_earned = sum(t.amount for t in task_transactions if t.transaction_type == "earn")
        total_spent = sum(t.amount for t in task_transactions if t.transaction_type == "spend")
        net_fc_created = total_earned - total_spent
        
        # Agent contributions
        agent_contributions = {}
        for agent_id, agent in self.fc_system.agents.items():
            agent_task_transactions = [t for t in agent.transactions if t.related_task_id == task_id]
            if agent_task_transactions:
                earned = sum(t.amount for t in agent_task_transactions if t.transaction_type == "earn")
                spent = sum(t.amount for t in agent_task_transactions if t.transaction_type == "spend")
                agent_contributions[agent_id] = {
                    "name": agent.name,
                    "earned": earned,
                    "spent": spent,
                    "net": earned - spent,
                    "transactions": len(agent_task_transactions)
                }
        
        return {
            "success": final_state.get("final_post") is not None,
            "final_post": final_state.get("final_post"),
            "headlines": final_state.get("headlines", []),
            "concept": final_state.get("concept"),
            "outline": final_state.get("outline"),
            "draft": final_state.get("draft"),
            "research_sources": final_state.get("research_sources", []),
            "quality_scores": final_state.get("quality_scores", {}),
            "errors": final_state.get("errors", []),
            "completed_steps": final_state.get("completed_steps", []),
            "fc_economics": {
                "total_earned": total_earned,
                "total_spent": total_spent,
                "net_fc_created": net_fc_created,
                "agent_contributions": agent_contributions,
                "system_stats": self.fc_system.get_system_stats()
            },
            "metadata": {
                "task_id": task_id,
                "topic": final_state.get("topic"),
                "theme": final_state.get("theme"),
                "generation_time": datetime.now().isoformat(),
                "model_used": self.model_name,
                "workflow_type": "langgraph" if LANGGRAPH_AVAILABLE else "fallback"
            }
        }
    
    def save_post(self, results: Dict, output_dir: str = "posts/generated") -> str:
        """Save generated post to file"""
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        topic_slug = "".join(c if c.isalnum() else "_" for c in results["metadata"]["topic"])[:50]
        filename = f"{timestamp}_{topic_slug}.md"
        filepath = os.path.join(output_dir, filename)
        
        # Create comprehensive post file
        content = f"""{results.get('final_post', 'Post generation failed')}

---

## Generation Analytics

### FC Economics Summary
- **Total FC Earned**: {results['fc_economics']['total_earned']}
- **Total FC Spent**: {results['fc_economics']['total_spent']}
- **Net FC Created**: {results['fc_economics']['net_fc_created']}

### Agent Contributions
{self._format_agent_contributions(results['fc_economics']['agent_contributions'])}

### Quality Scores
{json.dumps(results['quality_scores'], indent=2)}

### Research Sources
{json.dumps(results['research_sources'], indent=2)}

### Generation Metadata
- **Task ID**: {results['metadata']['task_id']}
- **Topic**: {results['metadata']['topic']}
- **Theme**: {results['metadata']['theme']}
- **Generated**: {results['metadata']['generation_time']}
- **Model**: {results['metadata']['model_used']}
- **Workflow**: {results['metadata']['workflow_type']}
- **Completed Steps**: {', '.join(results['completed_steps'])}

### Errors (if any)
{chr(10).join(f"- {error}" for error in results['errors']) if results['errors'] else "None"}
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    def _format_agent_contributions(self, contributions: Dict) -> str:
        """Format agent contributions for display"""
        if not contributions:
            return "No agent contributions recorded"
        
        lines = []
        for agent_id, contrib in contributions.items():
            lines.append(f"**{contrib['name']}** (ID: {agent_id})")
            lines.append(f"  - Earned: {contrib['earned']} FC")
            lines.append(f"  - Spent: {contrib['spent']} FC")
            lines.append(f"  - Net: {contrib['net']} FC")
            lines.append(f"  - Transactions: {contrib['transactions']}")
            lines.append("")
        
        return "\n".join(lines)
    
    def get_fc_report(self) -> Dict:
        """Get comprehensive FC system report"""
        return {
            "system_stats": self.fc_system.get_system_stats(),
            "agent_stats": {
                agent_id: self.fc_system.get_agent_stats(agent_id)
                for agent_id in self.fc_system.agents.keys()
            },
            "recent_transactions": [
                {
                    "agent_id": t.agent_id,
                    "type": t.transaction_type,
                    "amount": t.amount,
                    "reason": t.reason,
                    "timestamp": t.timestamp.isoformat()
                }
                for t in self.fc_system.global_transactions[-10:]  # Last 10 transactions
            ]
        }
    
    def simulate_weekly_decay(self):
        """Apply weekly FC decay"""
        print("Applying weekly FC decay...")
        before_stats = self.fc_system.get_system_stats()
        self.fc_system.weekly_decay()
        after_stats = self.fc_system.get_system_stats()
        
        print(f"FC burned due to decay: {after_stats['total_fc_burned'] - before_stats['total_fc_burned']}")


if __name__ == "__main__":
    # Test the workflow
    print("Testing FC Post Generation Workflow")
    print("=" * 50)
    
    workflow = FCPostGenerationWorkflow()
    
    # Generate a test post
    results = workflow.generate_post(
        topic="The Future of Trust in AI Systems",
        theme="trust"
    )
    
    print("\n" + "=" * 50)
    print("GENERATION RESULTS")
    print("=" * 50)
    
    print(f"Success: {results['success']}")
    print(f"Completed Steps: {', '.join(results['completed_steps'])}")
    print(f"Errors: {len(results['errors'])}")
    
    if results['errors']:
        print("Errors encountered:")
        for error in results['errors']:
            print(f"  - {error}")
    
    print(f"\nFC Economics:")
    print(f"  Total Earned: {results['fc_economics']['total_earned']}")
    print(f"  Total Spent: {results['fc_economics']['total_spent']}")
    print(f"  Net Created: {results['fc_economics']['net_fc_created']}")
    
    print(f"\nAgent Contributions:")
    for agent_id, contrib in results['fc_economics']['agent_contributions'].items():
        print(f"  {contrib['name']}: +{contrib['earned']} -{contrib['spent']} = {contrib['net']} FC")
    
    if results['success'] and results['final_post']:
        # Save the post
        filepath = workflow.save_post(results)
        print(f"\nPost saved to: {filepath}")
        
        # Show first 500 characters of post
        print(f"\nPost preview:")
        print(results['final_post'][:500] + "..." if len(results['final_post']) > 500 else results['final_post'])
    
    # Show FC system report
    print(f"\n" + "=" * 50)
    print("FC SYSTEM REPORT")
    print("=" * 50)
    
    fc_report = workflow.get_fc_report()
    print(json.dumps(fc_report['system_stats'], indent=2))