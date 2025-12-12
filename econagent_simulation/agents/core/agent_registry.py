"""
Agent Registry

Manages agent registration, discovery, and lifecycle.
"""

from typing import Dict, Any, List, Optional
from .agent_interface import IAgent


class AgentRegistry:
    """
    Central registry for managing all agents
    """

    def __init__(self):
        """Initialize registry"""
        self._agents: Dict[str, IAgent] = {}
        self._metadata: Dict[str, Dict[str, Any]] = {}

    def register(self, agent: IAgent, metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Register an agent

        Args:
            agent: Agent instance
            metadata: Optional metadata (type, capabilities, status, etc.)
        """
        agent_id = agent.get_id()

        if agent_id in self._agents:
            raise ValueError(f"Agent {agent_id} already registered")

        self._agents[agent_id] = agent
        self._metadata[agent_id] = metadata or {
            "type": "economic",
            "status": "active"
        }

    def unregister(self, agent_id: str) -> None:
        """
        Unregister an agent

        Args:
            agent_id: Agent ID to unregister
        """
        if agent_id in self._agents:
            del self._agents[agent_id]
            del self._metadata[agent_id]

    def get(self, agent_id: str) -> Optional[IAgent]:
        """
        Get agent by ID

        Args:
            agent_id: Agent ID

        Returns:
            agent: Agent instance or None
        """
        return self._agents.get(agent_id)

    def get_all(self) -> Dict[str, IAgent]:
        """Get all agents"""
        return self._agents.copy()

    def get_ids(self) -> List[str]:
        """Get all agent IDs"""
        return list(self._agents.keys())

    def query(self, filters: Dict[str, Any]) -> List[IAgent]:
        """
        Query agents by metadata filters

        Args:
            filters: Filter criteria (e.g., {"type": "economic", "status": "active"})

        Returns:
            agents: List of matching agents
        """
        results = []
        for agent_id, metadata in self._metadata.items():
            match = all(metadata.get(k) == v for k, v in filters.items())
            if match:
                results.append(self._agents[agent_id])
        return results

    def count(self) -> int:
        """Get total number of agents"""
        return len(self._agents)

    def exists(self, agent_id: str) -> bool:
        """Check if agent exists"""
        return agent_id in self._agents

    def get_metadata(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get agent metadata"""
        return self._metadata.get(agent_id)

    def update_metadata(self, agent_id: str, metadata: Dict[str, Any]) -> None:
        """Update agent metadata"""
        if agent_id in self._metadata:
            self._metadata[agent_id].update(metadata)

    def clear(self) -> None:
        """Clear all agents"""
        self._agents.clear()
        self._metadata.clear()
