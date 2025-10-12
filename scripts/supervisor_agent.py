"""
Supervisor Agent for FC Multi-Agent System
Controls workflow orchestration, feedback loops, and quality decisions
"""

import json
import time
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum

from fc_system import FCEconomicSystem, FCAgent
from fc_agents import PostGenerationState, FCLangGraphAgent


class WorkflowStage(Enum):
    """Workflow stages for supervisor control"""
    CONCEPT = "concept"
    RESEARCH = "research" 
    OUTLINE = "outline"
    DRAFT = "draft"
    CRITIQUE = "critique"
    REVISION = "revision"
    PUBLICATION = "publication"
    COMPLETE = "complete"


@dataclass
class WorkflowDecision:
    """Represents a supervisor decision"""
    action: str  # "proceed", "revise", "iterate", "complete"
    target_agent: Optional[str] = None
    reason: str = ""
    quality_threshold: float = 0.7
    max_iterations: int = 3
    feedback: str = ""


class SupervisorAgent(FCLangGraphAgent):
    """Supervisor agent that orchestrates the entire workflow"""
    
    def __init__(self, fc_system: FCEconomicSystem, model_name: str = "qwen3:8b"):
        super().__init__(
            agent_id="supervisor",
            name="Workflow Supervisor", 
            agent_type="supervisor",
            model_name=model_name
        )
        
        # Store FC system reference
        self.fc_system = fc_system
        
        # Register with FC system
        self.fc_system.register_agent(self.agent_id, self.name, self.agent_type)
        
        # Workflow control parameters
        self.quality_thresholds = {
            "concept": 0.7,
            "research": 0.6,
            "outline": 0.7,
            "draft": 0.8,
            "final": 0.85
        }
        
        self.max_iterations = {
            "concept": 2,
            "research": 3,
            "outline": 2,
            "draft": 3,
            "critique": 2
        }
        
        # Track workflow state
        self.current_stage = WorkflowStage.CONCEPT
        self.iteration_counts = {stage.value: 0 for stage in WorkflowStage}
        self.workflow_history: List[Dict] = []
        self.quality_scores: Dict[str, List[float]] = {}
    
    def evaluate_stage_quality(self, state: PostGenerationState, stage: str) -> float:
        """Evaluate the quality of a completed stage"""
        
        print(f"\n🧑‍💼 SUPERVISOR QUALITY EVALUATION")
        print(f"📊 Evaluating {stage} stage quality")
        
        # Determine what to evaluate based on stage
        content_map = {
            "concept": state.get("concept", ""),
            "research": json.dumps(state.get("research_sources", []), indent=2),
            "outline": state.get("outline", ""),
            "draft": state.get("draft", ""),
            "critique": state.get("critique_feedback", "")
        }
        
        content = content_map.get(stage, "")
        if not content:
            print(f"⚠️  No content found for {stage} evaluation")
            return 0.0
        
        # Create evaluation prompt
        evaluation_prompt = f"""
You are a supervisor evaluating the quality of {stage} work for a blog post.

CONTENT TO EVALUATE:
{content[:1000]}{'...' if len(content) > 1000 else ''}

EVALUATION CRITERIA for {stage.upper()}:
- Concept: Clarity, originality, relevance, depth of insight
- Research: Source quality, relevance, comprehensiveness, credibility  
- Outline: Structure, logical flow, coverage, engagement potential
- Draft: Writing quality, coherence, evidence integration, readability
- Critique: Constructiveness, specificity, actionable feedback, thoroughness

Rate the quality from 0.0 to 1.0 where:
- 0.0-0.3: Poor, needs major revision
- 0.4-0.6: Acceptable, could use improvement  
- 0.7-0.8: Good quality, minor refinements
- 0.9-1.0: Excellent, publication ready

Respond with ONLY a decimal number between 0.0 and 1.0.
"""
        
        try:
            # Get quality assessment
            if not self._spend_for_compute(self.fc_system, f"Quality evaluation for {stage}", "supervisor_eval"):
                print(f"⚠️  Supervisor insufficient FC for {stage} evaluation")
                return 0.6  # Default acceptable score
            
            response = self._call_ollama(evaluation_prompt)
            
            # Extract numeric score
            try:
                score = float(response.strip())
                score = max(0.0, min(1.0, score))  # Clamp to valid range
            except:
                # Fallback scoring based on content length and basic heuristics
                if len(content) < 100:
                    score = 0.3
                elif len(content) < 500:
                    score = 0.6
                else:
                    score = 0.7
            
            print(f"📊 {stage.capitalize()} quality score: {score:.2f}")
            
            # Track quality scores
            if stage not in self.quality_scores:
                self.quality_scores[stage] = []
            self.quality_scores[stage].append(score)
            
            # Earn FC for quality evaluation
            transaction = self.fc_system.earn_fc(
                self.agent_id,
                "critical_evaluation", 
                f"Quality assessment of {stage}",
                score,  # Quality score as multiplier
                "supervisor_eval"
            )
            
            return score
            
        except Exception as e:
            print(f"❌ Quality evaluation failed for {stage}: {e}")
            return 0.6  # Default score on failure
    
    def make_workflow_decision(self, state: PostGenerationState, stage: str, 
                             quality_score: float) -> WorkflowDecision:
        """Make a decision about workflow progression"""
        
        print(f"\n🧑‍💼 SUPERVISOR WORKFLOW DECISION")
        print(f"📋 Stage: {stage}")
        print(f"📊 Quality Score: {quality_score:.2f}")
        print(f"🎯 Threshold: {self.quality_thresholds.get(stage, 0.7):.2f}")
        print(f"🔄 Iterations: {self.iteration_counts[stage]}/{self.max_iterations.get(stage, 2)}")
        
        threshold = self.quality_thresholds.get(stage, 0.7)
        max_iter = self.max_iterations.get(stage, 2)
        current_iter = self.iteration_counts[stage]
        
        # Decision logic
        if quality_score >= threshold:
            # Quality is good enough, proceed to next stage
            decision = WorkflowDecision(
                action="proceed",
                reason=f"Quality score {quality_score:.2f} meets threshold {threshold:.2f}",
                quality_threshold=threshold
            )
            print(f"✅ Decision: PROCEED to next stage")
            
        elif current_iter >= max_iter:
            # Hit iteration limit, proceed anyway with warning
            decision = WorkflowDecision(
                action="proceed",
                reason=f"Max iterations ({max_iter}) reached, proceeding despite low quality",
                quality_threshold=threshold
            )
            print(f"⚠️  Decision: PROCEED (max iterations reached)")
            
        else:
            # Quality too low, request revision
            decision = WorkflowDecision(
                action="revise",
                target_agent=stage,
                reason=f"Quality score {quality_score:.2f} below threshold {threshold:.2f}",
                quality_threshold=threshold,
                feedback=self._generate_improvement_feedback(state, stage, quality_score)
            )
            print(f"🔄 Decision: REVISE {stage}")
            
        # Record decision in workflow history
        self.workflow_history.append({
            "stage": stage,
            "quality_score": quality_score,
            "decision": decision.action,
            "iteration": current_iter,
            "reason": decision.reason,
            "timestamp": time.time()
        })
        
        return decision
    
    def _generate_improvement_feedback(self, state: PostGenerationState, 
                                     stage: str, quality_score: float) -> str:
        """Generate specific feedback for improvement"""
        
        feedback_prompts = {
            "concept": "The concept needs improvement. Focus on: clearer thesis, stronger unique angle, better audience targeting, more compelling hook.",
            "research": "The research needs strengthening. Add: more credible sources, recent data, diverse perspectives, stronger evidence for claims.",
            "outline": "The outline needs restructuring. Improve: logical flow, better transitions, stronger supporting points, clearer conclusion.",
            "draft": "The draft needs revision. Enhance: writing clarity, better evidence integration, stronger examples, improved readability.",
            "critique": "The critique needs more depth. Provide: specific examples, actionable suggestions, balanced perspective, constructive tone."
        }
        
        base_feedback = feedback_prompts.get(stage, "This stage needs general improvement.")
        
        # Add quality-specific guidance
        if quality_score < 0.3:
            feedback = f"{base_feedback} Current quality is very low - consider major restructuring."
        elif quality_score < 0.5:
            feedback = f"{base_feedback} Current quality is below average - significant improvements needed."
        else:
            feedback = f"{base_feedback} You're close to the threshold - focus on refinement and polish."
        
        return feedback
    
    def orchestrate_workflow(self, state: PostGenerationState) -> PostGenerationState:
        """Main orchestration method - controls the entire workflow"""
        
        print(f"\n🧑‍💼 SUPERVISOR ORCHESTRATION STARTING")
        print(f"🎯 Topic: {state.get('topic', 'Unknown')}")
        print(f"🏷️  Theme: {state.get('theme', 'Unknown')}")
        print("=" * 60)
        
        # Initialize workflow tracking
        self.current_stage = WorkflowStage.CONCEPT
        workflow_complete = False
        total_iterations = 0
        max_total_iterations = 15  # Safety limit
        
        # Import agents (avoid circular imports)
        from fc_agents import ConceptAgent, ResearchAgent, SynthesisAgent, CritiqueAgent, PublicationAgent
        
        # Initialize agents
        agents = {
            "concept": ConceptAgent(),
            "research": ResearchAgent(),
            "synthesis": SynthesisAgent(), 
            "critique": CritiqueAgent(),
            "publication": PublicationAgent()
        }
        
        # Register agents in FC system  
        for agent in agents.values():
            self.fc_system.register_agent(agent.agent_id, agent.name, agent.agent_type)
        
        # Main workflow loop
        while not workflow_complete and total_iterations < max_total_iterations:
            total_iterations += 1
            stage_name = self.current_stage.value
            
            print(f"\n🎬 WORKFLOW STAGE: {stage_name.upper()}")
            print(f"🔄 Total iterations: {total_iterations}")
            print(f"📊 Stage iteration: {self.iteration_counts[stage_name] + 1}")
            
            try:
                # Execute current stage
                if self.current_stage == WorkflowStage.CONCEPT:
                    state = agents["concept"].generate_concept(state)
                    quality_score = self.evaluate_stage_quality(state, "concept")
                    decision = self.make_workflow_decision(state, "concept", quality_score)
                    
                    if decision.action == "proceed":
                        self.current_stage = WorkflowStage.RESEARCH
                    else:
                        self.iteration_counts["concept"] += 1
                        state["supervisor_feedback"] = decision.feedback
                
                elif self.current_stage == WorkflowStage.RESEARCH:
                    state = agents["research"].gather_research(state)
                    quality_score = self.evaluate_stage_quality(state, "research")
                    decision = self.make_workflow_decision(state, "research", quality_score)
                    
                    if decision.action == "proceed":
                        self.current_stage = WorkflowStage.OUTLINE
                    else:
                        self.iteration_counts["research"] += 1
                        state["supervisor_feedback"] = decision.feedback
                
                elif self.current_stage == WorkflowStage.OUTLINE:
                    state = agents["synthesis"].create_outline(state)
                    quality_score = self.evaluate_stage_quality(state, "outline")
                    decision = self.make_workflow_decision(state, "outline", quality_score)
                    
                    if decision.action == "proceed":
                        self.current_stage = WorkflowStage.DRAFT
                    else:
                        self.iteration_counts["outline"] += 1
                        state["supervisor_feedback"] = decision.feedback
                
                elif self.current_stage == WorkflowStage.DRAFT:
                    state = agents["synthesis"].write_draft(state)
                    quality_score = self.evaluate_stage_quality(state, "draft")
                    decision = self.make_workflow_decision(state, "draft", quality_score)
                    
                    if decision.action == "proceed":
                        self.current_stage = WorkflowStage.CRITIQUE
                    else:
                        self.iteration_counts["draft"] += 1
                        state["supervisor_feedback"] = decision.feedback
                
                elif self.current_stage == WorkflowStage.CRITIQUE:
                    state = agents["critique"].critique_content(state)
                    
                    # Check if critique suggests major revisions
                    critique_feedback = state.get("critique_feedback", "")
                    if "major revision" in critique_feedback.lower() or "significant changes" in critique_feedback.lower():
                        print(f"🔄 Critique suggests major revisions - returning to draft stage")
                        self.current_stage = WorkflowStage.DRAFT
                        self.iteration_counts["critique"] += 1
                        state["supervisor_feedback"] = critique_feedback
                    else:
                        self.current_stage = WorkflowStage.PUBLICATION
                
                elif self.current_stage == WorkflowStage.PUBLICATION:
                    state = agents["publication"].generate_headlines(state)
                    state = agents["publication"].finalize_post(state)
                    
                    # Final quality check
                    final_quality = self.evaluate_stage_quality(state, "draft")  # Evaluate final post
                    
                    if final_quality >= self.quality_thresholds.get("final", 0.85):
                        print(f"✅ Final quality check passed: {final_quality:.2f}")
                        workflow_complete = True
                        self.current_stage = WorkflowStage.COMPLETE
                    else:
                        print(f"⚠️  Final quality check failed: {final_quality:.2f}, returning to draft")
                        self.current_stage = WorkflowStage.DRAFT
                        state["supervisor_feedback"] = "Final quality check failed. Please improve overall coherence, depth, and polish."
            
            except Exception as e:
                print(f"❌ Error in stage {stage_name}: {e}")
                # Try to proceed to avoid getting stuck
                if self.current_stage == WorkflowStage.CONCEPT:
                    self.current_stage = WorkflowStage.RESEARCH
                elif self.current_stage == WorkflowStage.RESEARCH:
                    self.current_stage = WorkflowStage.OUTLINE
                elif self.current_stage == WorkflowStage.OUTLINE:
                    self.current_stage = WorkflowStage.DRAFT
                elif self.current_stage == WorkflowStage.DRAFT:
                    self.current_stage = WorkflowStage.PUBLICATION
                else:
                    workflow_complete = True
        
        # Add supervisor analytics to state
        state["supervisor_analytics"] = {
            "total_iterations": total_iterations,
            "stage_iterations": self.iteration_counts.copy(),
            "quality_scores": self.quality_scores.copy(),
            "workflow_history": self.workflow_history.copy(),
            "final_stage": self.current_stage.value,
            "workflow_complete": workflow_complete
        }
        
        print(f"\n🎬 WORKFLOW ORCHESTRATION COMPLETE")
        print(f"🔄 Total iterations: {total_iterations}")
        print(f"✅ Workflow complete: {workflow_complete}")
        print(f"📊 Final stage: {self.current_stage.value}")
        
        # Earn FC for successful orchestration
        if workflow_complete:
            transaction = self.fc_system.earn_fc(
                self.agent_id,
                "final_publication",
                "Successful workflow orchestration", 
                1.0,  # Maximum quality score for completion
                state.get("task_id", "supervisor_task")
            )
        
        return state
    
    def get_supervisor_report(self) -> Dict:
        """Generate comprehensive supervisor report"""
        return {
            "workflow_stage": self.current_stage.value,
            "iteration_counts": self.iteration_counts.copy(),
            "quality_scores": self.quality_scores.copy(),
            "workflow_history": self.workflow_history.copy(),
            "quality_thresholds": self.quality_thresholds.copy(),
            "max_iterations": self.max_iterations.copy(),
            "supervisor_fc_balance": self.fc_system.agents.get(self.agent_id, {}).get("fc_balance", 0)
        }
    
    def __call__(self, state: PostGenerationState) -> PostGenerationState:
        """Make the supervisor callable"""
        return self.orchestrate_workflow(state)


if __name__ == "__main__":
    # Test supervisor agent
    from fc_system import FCEconomicSystem
    
    print("Testing Supervisor Agent")
    print("=" * 50)
    
    fc_system = FCEconomicSystem()
    supervisor = SupervisorAgent(fc_system)
    
    # Test state
    test_state = PostGenerationState(
        topic="AI Ethics in Healthcare",
        theme="technology",
        task_id="test_supervisor",
        concept=None,
        research_sources=[],
        outline=None,
        draft=None,
        headlines=[],
        final_post=None,
        errors=[],
        completed_steps=[],
        current_step="starting"
    )
    
    print("🧪 Running supervisor orchestration test...")
    result_state = supervisor.orchestrate_workflow(test_state)
    
    print("\n📊 SUPERVISOR TEST RESULTS")
    print("=" * 40)
    
    analytics = result_state.get("supervisor_analytics", {})
    print(f"Total iterations: {analytics.get('total_iterations', 0)}")
    print(f"Workflow complete: {analytics.get('workflow_complete', False)}")
    print(f"Final stage: {analytics.get('final_stage', 'unknown')}")
    
    # Show supervisor report
    report = supervisor.get_supervisor_report()
    print(f"\nSupervisor FC balance: {report['supervisor_fc_balance']}")
    print(f"Quality scores: {report['quality_scores']}")
    
    print("✅ Supervisor test completed")