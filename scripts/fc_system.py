"""
Foundational Coins (FC) Economic System
Core implementation of the FC economy for Rallabandi Radar
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import json
import uuid


@dataclass
class FCTransaction:
    """Represents a single FC transaction"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    agent_id: str = ""
    transaction_type: str = ""  # "earn" or "spend"
    amount: int = 0
    reason: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    contribution_type: Optional[str] = None  # "retrieval", "synthesis", etc.
    quality_score: Optional[float] = None
    related_task_id: Optional[str] = None


@dataclass
class FCAgent:
    """Represents an agent in the FC economy"""
    agent_id: str
    name: str
    agent_type: str  # "concept", "research", "synthesis", "critique", "publication"
    fc_balance: int = 1500  # Much higher starting endowment for realistic operations
    total_earned: int = 0
    total_spent: int = 0
    transactions: List[FCTransaction] = field(default_factory=list)
    specializations: List[str] = field(default_factory=list)
    performance_score: float = 1.0


class FCEconomicSystem:
    """Manages the FC economy for all agents"""
    
    # FC Earning Rates (scaled for 1500 FC economy)
    EARNING_RATES = {
        "retrieval": 25,            # Decent reward for research
        "interpretation": 75,       # Good reward for interpretation
        "synthesis": 125,           # High reward for synthesis work
        "novel_connection": 200,    # Very high reward for innovation
        "critical_evaluation": 50,  # Moderate reward for critique
        "final_publication": 250    # Highest reward for publication
    }
    
    # FC Spending Costs (balanced for 1500 FC budgets)
    SPENDING_COSTS = {
        "compute_access": 50,       # Higher but affordable with large budget
        "search_quota": 10,         # Reasonable cost for search
        "citation_retrieval": 20,   # Moderate cost for citations
        "memory_expansion": 75,     # Higher cost for memory
        "synthesis_privilege": 150, # Significant but manageable cost
        "visualization_tools": 30,  # Moderate visualization cost
        "peer_evaluation": 15       # Small cost for peer review
    }
    
    def __init__(self):
        self.agents: Dict[str, FCAgent] = {}
        self.global_transactions: List[FCTransaction] = []
        self.total_fc_minted: int = 0
        self.total_fc_burned: int = 0
        
    def register_agent(self, agent_id: str, name: str, agent_type: str, 
                      specializations: List[str] = None) -> FCAgent:
        """Register a new agent in the FC system"""
        agent = FCAgent(
            agent_id=agent_id,
            name=name,
            agent_type=agent_type,
            specializations=specializations or []
        )
        self.agents[agent_id] = agent
        return agent
    
    def earn_fc(self, agent_id: str, contribution_type: str, reason: str, 
                quality_score: float = 1.0, task_id: str = None) -> FCTransaction:
        """Agent earns FC for contributing value"""
        if agent_id not in self.agents:
            raise ValueError(f"Agent {agent_id} not registered")
        
        base_amount = self.EARNING_RATES.get(contribution_type, 0)
        # Quality multiplier (0.5 to 2.0 based on quality score)
        quality_multiplier = max(0.5, min(2.0, quality_score))
        amount = int(base_amount * quality_multiplier)
        
        transaction = FCTransaction(
            agent_id=agent_id,
            transaction_type="earn",
            amount=amount,
            reason=reason,
            contribution_type=contribution_type,
            quality_score=quality_score,
            related_task_id=task_id
        )
        
        # Update agent balance
        agent = self.agents[agent_id]
        agent.fc_balance += amount
        agent.total_earned += amount
        agent.transactions.append(transaction)
        
        # Track globally
        self.global_transactions.append(transaction)
        self.total_fc_minted += amount
        
        return transaction
    
    def spend_fc(self, agent_id: str, spending_type: str, reason: str, 
                 task_id: str = None) -> Tuple[bool, Optional[FCTransaction]]:
        """Agent spends FC for resources/privileges"""
        if agent_id not in self.agents:
            raise ValueError(f"Agent {agent_id} not registered")
        
        base_amount = self.SPENDING_COSTS.get(spending_type, 0)
        agent = self.agents[agent_id]
        
        # Add strategic spending pressure - lower balance agents pay more
        amount = base_amount
        if agent.fc_balance < 200:  # Very low balance penalty (< 13% of starting)
            amount = int(base_amount * 2.0)  # 100% penalty
        elif agent.fc_balance < 500:  # Low balance penalty (< 33% of starting)
            amount = int(base_amount * 1.5)  # 50% penalty
        
        # Check if agent has sufficient balance
        if agent.fc_balance < amount:
            # Allow partial spending if agent is close (emergency mode)
            if agent.fc_balance >= amount * 0.6:  # If agent has 60% of cost
                amount = agent.fc_balance  # Spend everything they have
            else:
                return False, None
        
        transaction = FCTransaction(
            agent_id=agent_id,
            transaction_type="spend",
            amount=amount,
            reason=f"{reason} (cost: {amount}, base: {base_amount})",
            contribution_type=spending_type,
            related_task_id=task_id
        )
        
        # Update agent balance
        agent.fc_balance -= amount
        agent.total_spent += amount
        agent.transactions.append(transaction)
        
        # Track globally
        self.global_transactions.append(transaction)
        self.total_fc_burned += amount
        
        return True, transaction
    
    def can_afford(self, agent_id: str, spending_type: str) -> bool:
        """Check if agent can afford a specific spending type"""
        if agent_id not in self.agents:
            return False
        
        cost = self.SPENDING_COSTS.get(spending_type, 0)
        return self.agents[agent_id].fc_balance >= cost
    
    def get_agent_stats(self, agent_id: str) -> Dict:
        """Get comprehensive stats for an agent"""
        if agent_id not in self.agents:
            return {}
        
        agent = self.agents[agent_id]
        return {
            "agent_id": agent_id,
            "name": agent.name,
            "type": agent.agent_type,
            "fc_balance": agent.fc_balance,
            "total_earned": agent.total_earned,
            "total_spent": agent.total_spent,
            "net_contribution": agent.total_earned - agent.total_spent,
            "transaction_count": len(agent.transactions),
            "performance_score": agent.performance_score,
            "specializations": agent.specializations
        }
    
    def get_system_stats(self) -> Dict:
        """Get overall FC economy statistics"""
        active_agents = len(self.agents)
        total_balance = sum(agent.fc_balance for agent in self.agents.values())
        
        return {
            "total_fc_minted": self.total_fc_minted,
            "total_fc_burned": self.total_fc_burned,
            "fc_in_circulation": total_balance,
            "active_agents": active_agents,
            "total_transactions": len(self.global_transactions),
            "net_fc_created": self.total_fc_minted - self.total_fc_burned
        }
    
    def weekly_decay(self, decay_rate: float = 0.1):
        """Apply weekly FC decay to prevent hoarding"""
        for agent in self.agents.values():
            decay_amount = int(agent.fc_balance * decay_rate)
            if decay_amount > 0:
                agent.fc_balance -= decay_amount
                self.total_fc_burned += decay_amount
                
                # Record decay transaction
                transaction = FCTransaction(
                    agent_id=agent.agent_id,
                    transaction_type="spend",
                    amount=decay_amount,
                    reason="Weekly FC decay",
                    contribution_type="decay"
                )
                agent.transactions.append(transaction)
                self.global_transactions.append(transaction)
    
    def export_state(self) -> Dict:
        """Export complete FC system state for persistence"""
        return {
            "agents": {
                agent_id: {
                    "agent_id": agent.agent_id,
                    "name": agent.name,
                    "agent_type": agent.agent_type,
                    "fc_balance": agent.fc_balance,
                    "total_earned": agent.total_earned,
                    "total_spent": agent.total_spent,
                    "specializations": agent.specializations,
                    "performance_score": agent.performance_score,
                    "transactions": [
                        {
                            "id": t.id,
                            "transaction_type": t.transaction_type,
                            "amount": t.amount,
                            "reason": t.reason,
                            "timestamp": t.timestamp.isoformat(),
                            "contribution_type": t.contribution_type,
                            "quality_score": t.quality_score,
                            "related_task_id": t.related_task_id
                        }
                        for t in agent.transactions
                    ]
                }
                for agent_id, agent in self.agents.items()
            },
            "system_stats": self.get_system_stats(),
            "export_timestamp": datetime.now().isoformat()
        }
    
    def save_to_file(self, filepath: str):
        """Save FC system state to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(self.export_state(), f, indent=2)


# Quality Assessment Utilities
class QualityAssessor:
    """Assesses quality of contributions for FC calculations"""
    
    @staticmethod
    def assess_retrieval_quality(sources: List[str], relevance_score: float) -> float:
        """Assess quality of retrieved sources"""
        # Base score from relevance, bonus for multiple sources
        base_score = relevance_score
        source_bonus = min(0.3, len(sources) * 0.1)
        return min(2.0, base_score + source_bonus)
    
    @staticmethod
    def assess_synthesis_quality(coherence: float, novelty: float, depth: float) -> float:
        """Assess quality of synthesis work"""
        # Weighted combination of coherence, novelty, and depth
        return (coherence * 0.4 + novelty * 0.4 + depth * 0.2)
    
    @staticmethod
    def assess_critique_quality(accuracy: float, constructiveness: float) -> float:
        """Assess quality of critical evaluation"""
        return (accuracy * 0.6 + constructiveness * 0.4)


if __name__ == "__main__":
    # Example usage
    fc_system = FCEconomicSystem()
    
    # Register some agents
    concept_agent = fc_system.register_agent("concept_1", "Concept Generator", "concept")
    research_agent = fc_system.register_agent("research_1", "Research Specialist", "research", 
                                            ["academic_papers", "industry_reports"])
    
    # Simulate some transactions
    fc_system.earn_fc("concept_1", "novel_connection", "Connected Venice trade to modern trust", 0.9)
    success, _ = fc_system.spend_fc("research_1", "search_quota", "Search for robotics papers")
    
    print("System Stats:", fc_system.get_system_stats())
    print("Concept Agent:", fc_system.get_agent_stats("concept_1"))