"""
Environment Bridge

The only interface between agent module and existing system.
"""

import json
from typing import Dict, Any, List, Optional
from ..core import AgentBase, AgentRegistry
from ..decision import RuleEngine, LLMEngine


class AgentBridge:
    """
    Bridge between agent module and environment

    This is the ONLY interface the existing system needs to interact with.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize agent bridge

        Args:
            config: Configuration dictionary with keys:
                - decision_engine: "rule" or "llm"
                - enable_memory: bool (default: False)
                - enable_personality: bool (default: False)
                - engine_config: dict for decision engine
        """
        self.config = config
        self.registry = AgentRegistry()
        self._agents: Dict[str, AgentBase] = {}

        # Decision engine type
        self.engine_type = config.get("decision_engine", "rule")
        self.engine_config = config.get("engine_config", {})

        # Optional features
        self.enable_memory = config.get("enable_memory", False)
        self.enable_personality = config.get("enable_personality", False)

    # ============ Lifecycle Management ============

    def create_agents(self, n_agents: int, agent_type: str = "economic") -> List[str]:
        """
        Create agents

        Args:
            n_agents: Number of agents to create
            agent_type: Agent type (default: "economic")

        Returns:
            agent_ids: List of created agent IDs
        """
        agent_ids = []

        for i in range(n_agents):
            agent_id = str(i)

            # Create decision engine
            decision_engine = self._create_decision_engine()

            # Create memory system (optional)
            memory_system = None
            if self.enable_memory:
                from ..cognitive.memory import SimpleMemory
                memory_system = SimpleMemory()

            # Create personality (optional)
            personality = None
            if self.enable_personality:
                personality = self._generate_personality()

            # Create agent
            agent = AgentBase(
                agent_id=agent_id,
                decision_engine=decision_engine,
                memory_system=memory_system,
                personality=personality
            )

            # Register
            self.registry.register(agent, metadata={
                "type": agent_type,
                "status": "active"
            })
            self._agents[agent_id] = agent
            agent_ids.append(agent_id)

        return agent_ids

    def reset_agents(self, profiles: Optional[Dict[str, Any]] = None) -> None:
        """
        Reset all agents

        Args:
            profiles: Optional agent profiles {agent_id: profile_dict}
        """
        for agent_id, agent in self._agents.items():
            profile = profiles.get(agent_id) if profiles else None
            agent.reset(profile)

    # ============ Decision Interface ============

    def get_actions(self, observations: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get actions for all agents

        Args:
            observations: Environment observations {agent_id: obs_dict}

        Returns:
            actions: Agent actions {agent_id: action_dict}
        """
        actions = {}

        for agent_id, agent in self._agents.items():
            if agent_id in observations:
                obs = observations[agent_id]
                action = agent.decide(obs)
                actions[agent_id] = action

        return actions

    # ============ State Synchronization ============

    def update_states(self, states: Dict[str, Any]) -> None:
        """
        Update agent states from environment

        Args:
            states: New states {agent_id: state_dict}
        """
        for agent_id, state in states.items():
            if agent_id in self._agents:
                self._agents[agent_id].update_state(state)

    def get_states(self) -> Dict[str, Any]:
        """
        Get all agent states

        Returns:
            states: {agent_id: state_dict}
        """
        states = {}
        for agent_id, agent in self._agents.items():
            states[agent_id] = agent.get_state()
        return states

    # ============ Data Export ============

    def export_dialogs(self, filepath: str) -> None:
        """
        Export dialog history to JSON

        Args:
            filepath: Output file path
        """
        dialogs = {}

        for agent_id, agent in self._agents.items():
            history = agent.get_history()
            state = agent.get_state()

            dialogs[agent_id] = {
                "profile": {
                    "name": state.get("name", ""),
                    "age": state.get("age", 0),
                    "city": state.get("city", ""),
                    "job": state.get("job", "")
                },
                "history": history
            }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(dialogs, f, ensure_ascii=False, indent=2)

    def export_trajectories(self, filepath: str) -> None:
        """
        Export agent trajectories

        Args:
            filepath: Output file path
        """
        import pickle

        trajectories = {}
        for agent_id, agent in self._agents.items():
            trajectories[agent_id] = {
                "state": agent.get_state(),
                "history": agent.get_history(),
                "personality": agent.get_personality() if hasattr(agent, 'get_personality') else {}
            }

        with open(filepath, 'wb') as f:
            pickle.dump(trajectories, f)

    def get_analytics(self) -> Dict[str, Any]:
        """
        Get analytics data

        Returns:
            analytics: Dictionary with analytics
        """
        analytics = {
            "total_agents": self.registry.count(),
            "agent_types": {},
            "average_wealth": 0.0,
            "average_income": 0.0
        }

        # Collect statistics
        total_wealth = 0.0
        total_income = 0.0

        for agent in self._agents.values():
            state = agent.get_state()
            total_wealth += state.get("wealth", 0.0)
            total_income += state.get("income", 0.0)

        n = len(self._agents)
        if n > 0:
            analytics["average_wealth"] = total_wealth / n
            analytics["average_income"] = total_income / n

        return analytics

    # ============ Helper Methods ============

    def _create_decision_engine(self):
        """Create decision engine based on config"""
        if self.engine_type == "rule":
            return RuleEngine(config=self.engine_config)
        elif self.engine_type == "llm":
            return LLMEngine(config=self.engine_config)
        else:
            raise ValueError(f"Unknown engine type: {self.engine_type}")

    def _generate_personality(self) -> Dict[str, Any]:
        """Generate random personality parameters"""
        import random
        return {
            "risk_aversion": random.uniform(0.3, 0.9),
            "discount_factor": random.uniform(0.8, 0.99),
            "patience": random.uniform(0.5, 1.0)
        }

    # ============ Utility Methods ============

    def get_agent(self, agent_id: str) -> Optional[AgentBase]:
        """Get agent by ID"""
        return self._agents.get(agent_id)

    def get_agent_count(self) -> int:
        """Get total number of agents"""
        return len(self._agents)

    def get_agent_ids(self) -> List[str]:
        """Get all agent IDs"""
        return list(self._agents.keys())
