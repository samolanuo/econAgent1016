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
            action: Action dictionary with labor and consumption parameters
        """
        # Extract state
        wealth = agent_state.get("wealth", 0.0)
        income = agent_state.get("income", 0.0)
        skill = agent_state.get("skill", 1.0)
        consumption_preference = agent_state.get("consumption_preference", 1.0)

        # Extract observation
        price = observation.get("price", 1.0)
        unemployment_rate = observation.get("unemployment_rate", 0.05)

        # 1. Labor decision
        labor = self._decide_labor(wealth, income, skill, unemployment_rate)

        # 2. Consumption decision (improved model)
        # 传入skill以便在没有收入记录时使用预期收入
        consumption_result = self._decide_consumption(
            wealth, income, price, consumption_preference, skill
        )

        # Build action with detailed consumption info
        action = {
            "labor": labor,
            "consumption_rate": consumption_result["consumption_rate"],
            "income_consumption_rate": consumption_result["income_consumption_rate"],
            "wealth_consumption_rate": consumption_result["wealth_consumption_rate"]
        }

        return self._validate_action(action)

    def _decide_labor(self, wealth: float, income: float, skill: float,
                      unemployment_rate: float) -> float:
        """
        Decide labor supply based on income-wealth ratio with unemployment risk

        ======== 劳动时长动态调整逻辑（适用于所有Agent，未来模拟需保持一致）========

        1. 【失业概率】
           - 基于环境失业率和技能水平计算
           - 高技能降低失业风险

        2. 【劳动时长调整】
           - 基础劳动时长：80小时
           - 财富收入比 < 3：劳动调整系数 = 1.3（低财富，需要多工作）
           - 财富收入比 3-10：劳动调整系数 = 1.0（中等财富，正常工作）
           - 财富收入比 > 10：劳动调整系数 = 0.8（高财富，可以少工作）

        3. 【失业恐惧因子】
           - 高失业率环境下增加劳动意愿
           - unemployment_fear = 1.0 + unemployment_rate × 0.5

        ================================================================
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
            # 使用更合理的阈值来产生可见的劳动时长变化
            if income > 0:
                wealth_income_ratio = wealth / (income + 1e-6)
                # 财富收入比调整
                if wealth_income_ratio < 3:
                    # 低财富，需��多工作
                    labor_adjustment = 1.3
                elif wealth_income_ratio <= 10:
                    # 中等财富，正常工作
                    labor_adjustment = 1.0
                else:
                    # 高财富，可以少工作享受生活
                    labor_adjustment = 0.8
            else:
                # 无收入记录，根据财富判断
                if wealth < 1000:
                    labor_adjustment = 1.3  # 低财富，多工作
                elif wealth < 3000:
                    labor_adjustment = 1.0
                else:
                    labor_adjustment = 0.8

            # Adjust based on unemployment fear (work more when unemployment is high)
            # 降低失业恐惧因子的影响以避免劳动时长过高
            unemployment_fear = 1.0 + unemployment_rate * 0.5

            # Calculate final labor
            labor = base_labor * labor_adjustment * unemployment_fear

            # 添加小幅随机波动使数据更自然
            labor *= (1 + np.random.uniform(-0.05, 0.05))

            return min(168, max(0, labor))

        return 80.0  # Default

    def _decide_consumption(self, wealth: float, income: float, price: float,
                            consumption_preference: float = 1.0,
                            skill: float = 1.0) -> Dict[str, float]:
        """
        Decide consumption rate using improved mixed model

        ======== 混合消费模型（改进版 v2）========

        消费 = 收入基础消费 + 财富附加消费

        1. 【收入基础消费】（满足日常生活需求）
           - income_consumption = income × income_consumption_rate
           - income_consumption_rate 范围: 0.6-0.9（大部分收入用于消费）

        2. 【财富附加消费】（享受性消费，取决于财富水平）
           - wealth_consumption = wealth × wealth_consumption_rate
           - wealth_consumption_rate 范围: 0.01-0.04（小部分财富用于额外消费）

        3. 【消费偏好调节】
           - 个体消费偏好 consumption_preference 影响最终消费率
           - 范围 0.7-1.3，使不同Agent有不同消费倾向

        4. 【改进】当没有收入记录时，使用预期收入而非应急消费模式
           - 预期收入 = skill × 80（基础劳动时间）
           - 这样避免了第一个月的异常高消费

        ================================================================

        Returns:
            Dict with:
                - consumption_rate: 传统消费率（基于总财富计算）
                - income_consumption_rate: 基于收入的消费比例
                - wealth_consumption_rate: 基于财富的消费比例
        """
        if self.consumption_model == "CATS":
            # 改进的 CATS 模型 v2
            # 如果没有收入记录，使用预期收入（基于技能）
            effective_income = income if income > 0 else skill * 80

            # 1. 基于收入的消费（日常需求）
            # 收入消费率：基础 0.7，低收入时更���（0.85），高收入时更低（0.6）
            if effective_income < 50:
                income_consumption_rate = 0.85  # 低收入者消费比例高
            elif effective_income < 150:
                income_consumption_rate = 0.70  # 中等收入
            else:
                income_consumption_rate = 0.60  # 高收入者储蓄更多

            # 财富收入比影响消费决策
            wealth_income_ratio = wealth / (effective_income + 1e-6)

            # 2. 基于财富的附加消费（享受性消费）
            # 财富越多，附加消费率越高，但有上限
            if wealth_income_ratio < 2:
                # 财富较少，几乎不动用储蓄
                wealth_consumption_rate = 0.01
            elif wealth_income_ratio < 5:
                # 中等财富，适度附加消费
                wealth_consumption_rate = 0.02
            elif wealth_income_ratio < 10:
                # 较高财富，可以更多享受
                wealth_consumption_rate = 0.03
            else:
                # 高财富，但也不会过度消费
                wealth_consumption_rate = 0.04

            # 3. 应用消费偏好调节
            income_consumption_rate *= consumption_preference
            wealth_consumption_rate *= consumption_preference

            # 确保在合理范围内
            income_consumption_rate = max(0.0, min(1.0, income_consumption_rate))
            wealth_consumption_rate = max(0.0, min(0.10, wealth_consumption_rate))

            # 为了兼容旧代码，计算一个等效的传统消费率
            if wealth > 0:
                # 使用有效收入计算总消费
                total_consumption = effective_income * income_consumption_rate + wealth * wealth_consumption_rate
                equivalent_rate = total_consumption / wealth
                equivalent_rate = max(0.0, min(1.0, equivalent_rate))
            else:
                equivalent_rate = income_consumption_rate

            return {
                "consumption_rate": equivalent_rate,
                "income_consumption_rate": income_consumption_rate,
                "wealth_consumption_rate": wealth_consumption_rate
            }

        elif self.consumption_model == "leonief":
            # Leonief: Fixed proportion
            return {
                "consumption_rate": 0.5,
                "income_consumption_rate": 0.7,
                "wealth_consumption_rate": 0.02
            }

        return {
            "consumption_rate": 0.5,
            "income_consumption_rate": 0.7,
            "wealth_consumption_rate": 0.02
        }
