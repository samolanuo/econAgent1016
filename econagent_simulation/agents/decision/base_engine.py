"""
Base Decision Engine

Abstract base class for all decision engines.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from ..core.agent_interface import IDecisionEngine


class BaseDecisionEngine(IDecisionEngine, ABC):
    """
    Base class for decision engines
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize decision engine

        Args:
            config: Engine configuration
        """
        self.config = config or {}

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
            **kwargs: Additional context

        Returns:
            action: Action dictionary with keys:
                - labor: work hours (0-168)
                - consumption_rate: consumption rate (0-1)
        """
        pass

    def reset(self) -> None:
        """Reset engine state"""
        pass

    def _validate_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and clip action to valid ranges

        Args:
            action: Raw action

        Returns:
            action: Validated action
        """
        validated = {}

        # Labor: 0-168 hours
        if 'labor' in action:
            validated['labor'] = max(0, min(168, action['labor']))

        # Consumption rate: 0-1
        if 'consumption_rate' in action:
            validated['consumption_rate'] = max(0.0, min(1.0, action['consumption_rate']))

        # Income consumption rate: 0-1
        if 'income_consumption_rate' in action:
            validated['income_consumption_rate'] = max(0.0, min(1.0, action['income_consumption_rate']))

        # Wealth consumption rate: 0-0.2 (reasonable upper bound for wealth spending)
        if 'wealth_consumption_rate' in action:
            validated['wealth_consumption_rate'] = max(0.0, min(0.2, action['wealth_consumption_rate']))

        return validated
