"""
Agent Whitebox Visualization Module

This module provides whitebox-level visualization capabilities for agent-based
economic simulations, enabling:
- Per-step observation of agent internal state changes
- Decision explanation and reasoning
- Environment impact analysis
- Skill/career growth tracking
- Data validity checks

Components:
- AgentWhiteboxRecorder: Records agent state before/after each step
- AgentExplanationEngine: Generates explanations and validates data
"""

from .recorder import AgentWhiteboxRecorder
from .explainer import AgentExplanationEngine
from .mock_data import (
    generate_mock_whitebox_step,
    generate_mock_trajectory,
    generate_mock_agents_list,
    get_mock_whitebox_data,
    get_mock_trajectory,
    get_mock_agents
)

__all__ = [
    'AgentWhiteboxRecorder',
    'AgentExplanationEngine',
    'generate_mock_whitebox_step',
    'generate_mock_trajectory',
    'generate_mock_agents_list',
    'get_mock_whitebox_data',
    'get_mock_trajectory',
    'get_mock_agents'
]
