"""
Agent Base Implementation

Provides the base implementation for all agents with pluggable components.
"""

from typing import Dict, Any, Optional, List
from .agent_interface import IAgent, IDecisionEngine, IMemorySystem


class AgentBase(IAgent):
    """
    Base agent implementation with pluggable decision engine and memory system
    """

    def __init__(self,
                 agent_id: str,
                 decision_engine: IDecisionEngine,
                 memory_system: Optional[IMemorySystem] = None,
                 personality: Optional[Dict[str, Any]] = None):
        """
        Initialize agent

        Args:
            agent_id: Unique agent identifier
            decision_engine: Decision engine (pluggable)
            memory_system: Memory system (optional)
            personality: Personality parameters (optional)
        """
        self._id = agent_id
        self._decision_engine = decision_engine
        self._memory_system = memory_system
        self._personality = personality or {}

        # Internal state (synced with environment)
        self._state = {
            "skill": 0.0,
            "wealth": 0.0,
            "income": 0.0,
            "consumption": 0.0,
            "labor": 0.0,
            "age": 0,
            "name": "",
            "city": "",
            "job": ""
        }

        # Decision history
        self._history: List[Dict[str, Any]] = []

    def get_id(self) -> str:
        """Get agent ID"""
        return self._id

    def decide(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make decision

        Flow:
        1. Retrieve relevant memories (if memory system enabled)
        2. Call decision engine
        3. Store decision record
        """
        # 1. Retrieve memories
        relevant_memories = []
        if self._memory_system:
            relevant_memories = self._memory_system.retrieve(
                query={"context": observation},
                limit=5
            )

        # 2. Make decision
        action = self._decision_engine.decide(
            agent_state=self._state,
            observation=observation,
            memories=relevant_memories,
            personality=self._personality
        )

        # 3. Store memory
        if self._memory_system:
            self._memory_system.store({
                "timestep": observation.get("timestep", 0),
                "observation": observation,
                "action": action,
                "state": self._state.copy()
            })

        # 4. Record history (including state after action)
        self._history.append({
            "timestep": observation.get("timestep", 0),
            "observation": observation,
            "action": action,
            "state": self._state.copy()  # Include current state
        })

        return action

    def update_state(self, state: Dict[str, Any]) -> None:
        """Update state from environment and sync to last history entry"""
        self._state.update(state)

        # 同步更新最后一条历史记录的状态
        # 这样历史记录中的state就是action执行后的结果
        if self._history:
            self._history[-1]['state'] = self._state.copy()

    def get_state(self) -> Dict[str, Any]:
        """Get current state"""
        return self._state.copy()

    def reset(self, profile: Optional[Dict[str, Any]] = None) -> None:
        """
        Reset agent

        Args:
            profile: Optional profile data (name, age, city, job, skill, wealth)
        """
        # Reset state
        if profile:
            self._state.update(profile)
        else:
            self._state = {
                "skill": 0.0,
                "wealth": 0.0,
                "income": 0.0,
                "consumption": 0.0,
                "labor": 0.0,
                "age": 0,
                "name": "",
                "city": "",
                "job": ""
            }

        # Clear history
        self._history = []

        # Clear memory
        if self._memory_system:
            self._memory_system.clear()

        # Reset decision engine
        if hasattr(self._decision_engine, 'reset'):
            self._decision_engine.reset()

    def get_history(self) -> List[Dict[str, Any]]:
        """Get decision history"""
        return self._history.copy()

    def get_personality(self) -> Dict[str, Any]:
        """Get personality parameters"""
        return self._personality.copy()

    def set_personality(self, personality: Dict[str, Any]) -> None:
        """Update personality parameters"""
        self._personality.update(personality)
