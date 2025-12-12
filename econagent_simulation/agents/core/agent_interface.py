"""
Agent Standard Interfaces

Defines the contracts that all agents and related systems must follow.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class IAgent(ABC):
    """Standard interface for all agents"""

    @abstractmethod
    def get_id(self) -> str:
        """Get agent unique identifier"""
        pass

    @abstractmethod
    def decide(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make decision based on observation

        Args:
            observation: Environment observation

        Returns:
            action: Action dictionary with keys like 'labor', 'consumption_rate'
        """
        pass

    @abstractmethod
    def update_state(self, state: Dict[str, Any]) -> None:
        """
        Update agent state from environment

        Args:
            state: New state from environment
        """
        pass

    @abstractmethod
    def get_state(self) -> Dict[str, Any]:
        """
        Get current agent state

        Returns:
            state: Current state dictionary
        """
        pass

    @abstractmethod
    def reset(self, profile: Optional[Dict[str, Any]] = None) -> None:
        """
        Reset agent to initial state

        Args:
            profile: Optional profile data (name, age, city, job, etc.)
        """
        pass

    def get_history(self) -> List[Dict[str, Any]]:
        """Get decision history (optional)"""
        return []


class IDecisionEngine(ABC):
    """Interface for decision engines"""

    @abstractmethod
    def decide(self,
               agent_state: Dict[str, Any],
               observation: Dict[str, Any],
               **kwargs) -> Dict[str, Any]:
        """
        Generate decision

        Args:
            agent_state: Current agent state
            observation: Environment observation
            **kwargs: Additional context (memories, personality, etc.)

        Returns:
            action: Action dictionary
        """
        pass

    def reset(self) -> None:
        """Reset engine state (optional)"""
        pass


class IMemorySystem(ABC):
    """Interface for memory systems"""

    @abstractmethod
    def store(self, memory: Dict[str, Any]) -> None:
        """
        Store a memory

        Args:
            memory: Memory data to store
        """
        pass

    @abstractmethod
    def retrieve(self, query: Dict[str, Any], limit: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant memories

        Args:
            query: Query parameters
            limit: Maximum number of memories to return

        Returns:
            memories: List of relevant memories
        """
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all memories"""
        pass


class IStorage(ABC):
    """Interface for storage systems"""

    @abstractmethod
    def save(self, data: Any, key: str) -> None:
        """Save data"""
        pass

    @abstractmethod
    def load(self, key: str) -> Any:
        """Load data"""
        pass

    @abstractmethod
    def exists(self, key: str) -> bool:
        """Check if key exists"""
        pass
