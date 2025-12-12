"""
Agent Module for EconAgent Simulation

This module provides advanced agent capabilities including:
- Multiple decision engines (LLM, Rule-based, Hybrid)
- Cognitive systems (Memory, Belief, Personality)
- Social interactions (Network, Communication)
- Analytics and storage
"""

__version__ = "0.1.0"

from .bridge.env_bridge import AgentBridge

__all__ = ["AgentBridge"]
