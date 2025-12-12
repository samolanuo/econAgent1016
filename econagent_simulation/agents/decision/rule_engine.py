"""
Rule-based Decision Engine

Implements economic theory-based decision models.
"""

import numpy as np
from typing import Dict, Any
from .base_engine import BaseDecisionEngine


class RuleEngine(BaseDecisionEngine):
    """
    Rule-based decision engine using economic models
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize rule engine

        Args:
            config: Configuration with keys:
                - consumption_model: "CATS" or "leonief" (default: "CATS")
                - labor_model: "income_wealth_ratio" (default)
                - beta: consumption parameter (default: 0.5)
                - gamma: wealth parameter (default: 0.3)
                - h: income growth parameter (default: 0.2)
        """
        super().__init__(config)
        self.consumption_model = self.config.get("consumption_model", "CATS")
        self.labor_model = self.config.get("labor_model", "income_wealth_ratio")

        # CATS model parameters
        self.beta = self.config.get("beta", 0.5)
        self.gamma = self.config.get("gamma", 0.3)
        self.h = self.config.get("h", 0.2)

    def decide(self,
               agent_state: Dict[str, Any],
               observation: Dict[str, Any],
               **kwargs) -> Dict[str, Any]:
        """
        Generate decision using economic rules

        Args:
            agent_state: Current agent state
            observation: Environment observation
            **kwargs: Additional context

        Returns:
            action: Action dictionary
        """
        # Extract state
        wealth = agent_state.get("wealth", 0.0)
        income = agent_state.get("income", 0.0)
        skill = agent_state.get("skill", 1.0)

        # Extract observation
        price = observation.get("price", 1.0)
        unemployment_rate = observation.get("unemployment_rate", 0.05)

        # 1. Labor decision
        labor = self._decide_labor(wealth, income, skill, unemployment_rate)

        # 2. Consumption decision
        consumption_rate = self._decide_consumption(wealth, income, price)

        # Validate and return
        action = {
            "labor": labor,
            "consumption_rate": consumption_rate
        }

        return self._validate_action(action)

    def _decide_labor(self, wealth: float, income: float, skill: float,
                      unemployment_rate: float) -> float:
        """
        Decide labor supply based on income-wealth ratio with unemployment risk

        Logic:
        - Low wealth/income ratio → work more (if can find job)
        - High unemployment → higher chance of being unemployed
        - Higher skill → lower unemployment risk
        - Personality affects labor participation
        """
        if self.labor_model == "income_wealth_ratio":
            # 1. Check if agent becomes unemployed (affected by environment unemployment rate)
            # Unemployment probability increases with environment unemployment rate
            # and decreases with skill level
            unemployment_probability = unemployment_rate * (1.0 / (skill + 0.5))

            # Random unemployment event
            if np.random.random() < unemployment_probability:
                # Agent is unemployed this period
                return 0.0

            # 2. If employed, decide labor hours
            base_labor = 80.0

            # Adjust based on wealth/income ratio
            if wealth > 0 and income > 0:
                wealth_income_ratio = wealth / (income + 1e-6)
                # If wealth is low relative to income, work more
                if wealth_income_ratio < 10:
                    labor_adjustment = 1.5
                elif wealth_income_ratio < 50:
                    labor_adjustment = 1.0
                else:
                    labor_adjustment = 0.7
            else:
                labor_adjustment = 1.5  # Work more if poor

            # Adjust based on unemployment fear (work more when unemployment is high)
            unemployment_fear = 1.0 + unemployment_rate * 2

            # Calculate final labor
            labor = base_labor * labor_adjustment * unemployment_fear

            return min(168, max(0, labor))

        return 80.0  # Default

    def _decide_consumption(self, wealth: float, income: float, price: float) -> float:
        """
        Decide consumption rate

        Models:
        - CATS: Consumption as a function of income, wealth, and income growth
        - Leonief: Fixed proportion consumption
        """
        if self.consumption_model == "CATS":
            # CATS model: C = beta * Y + gamma * W + h * (Y - Y_prev)
            # Simplified: consumption_rate = beta + gamma * (W/Y)

            if income > 0:
                wealth_income_ratio = wealth / (income + 1e-6)
                consumption_rate = self.beta + self.gamma * min(wealth_income_ratio / 100, 0.5)
            else:
                # No income, consume from wealth
                if wealth > 1000:
                    consumption_rate = 0.3
                elif wealth > 100:
                    consumption_rate = 0.5
                else:
                    consumption_rate = 0.8

            return max(0.0, min(1.0, consumption_rate))

        elif self.consumption_model == "leonief":
            # Leonief: Fixed proportion
            return 0.5

        return 0.5  # Default
