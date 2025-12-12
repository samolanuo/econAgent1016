"""
Simple Memory System

Provides basic memory storage and retrieval for agents.
"""

from typing import Dict, Any, List
from ..core.agent_interface import IMemorySystem


class SimpleMemory(IMemorySystem):
    """
    Simple memory system with FIFO storage
    """

    def __init__(self, capacity: int = 100):
        """
        Initialize memory system

        Args:
            capacity: Maximum number of memories to store
        """
        self.capacity = capacity
        self._memories: List[Dict[str, Any]] = []

    def store(self, memory: Dict[str, Any]) -> None:
        """
        Store a memory

        Args:
            memory: Memory data to store
        """
        self._memories.append(memory)

        # Keep only recent memories (FIFO)
        if len(self._memories) > self.capacity:
            self._memories = self._memories[-self.capacity:]

    def retrieve(self, query: Dict[str, Any], limit: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve recent memories

        Args:
            query: Query parameters (not used in simple version)
            limit: Maximum number of memories to return

        Returns:
            memories: List of recent memories
        """
        return self._memories[-limit:] if self._memories else []

    def clear(self) -> None:
        """Clear all memories"""
        self._memories = []

    def get_all(self) -> List[Dict[str, Any]]:
        """Get all memories"""
        return self._memories.copy()

    def count(self) -> int:
        """Get number of stored memories"""
        return len(self._memories)
