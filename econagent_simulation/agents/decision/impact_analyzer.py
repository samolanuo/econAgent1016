"""
Environment Impact Analyzer

Analyzes how macroeconomic variables (unemployment, interest rate, price, etc.)
impact individual agent decisions.

分析宏观变量 → 个体决策的因果关系
"""

from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class EnvironmentImpactAnalyzer:
    """
    分析环境因素对Agent决策的影响

    核心功能:
    1. 量化宏观变量对决策参数的影响
    2. 识别主导因素
    3. 生成影响路径说明
    """

    # 影响权重（可根据经济学理论调整）
    IMPACT_WEIGHTS = {
        'unemployment_rate': 0.35,
        'price': 0.25,
        'interest_rate': 0.20,
        'tax_rate': 0.20,
    }

    def __init__(self):
        """Initialize EnvironmentImpactAnalyzer"""
        pass

    def analyze_macro_to_micro_impact(self,
                                     environment: Dict[str, Any],
                                     agent_state: Dict[str, Any],
                                     action: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析宏观环境对微观决策的影响

        Args:
            environment: 环境状态
            agent_state: Agent状态
            action: Agent采取的行动

        Returns:
            影响分析结果
        """
        impacts = {
            "macro_variables": self._extract_macro_variables(environment),
            "micro_outcomes": self._extract_micro_outcomes(action),
            "impact_paths": self._build_impact_paths(environment, agent_state, action),
            "dominant_factor": self._identify_dominant_factor(environment, agent_state),
            "impact_summary": self._generate_impact_summary(environment, agent_state, action)
        }

        return impacts

    def _extract_macro_variables(self, environment: Dict[str, Any]) -> Dict[str, float]:
        """提取宏观变量"""
        return {
            "unemployment_rate": round(environment.get("unemployment_rate", 0.05), 3),
            "price": round(environment.get("price", 1.0), 3),
            "interest_rate": round(environment.get("interest_rate", 0.03), 3),
            "tax_rate": round(environment.get("tax_rate", 0.15), 3),
        }

    def _extract_micro_outcomes(self, action: Dict[str, Any]) -> Dict[str, float]:
        """提取微观决策结果"""
        return {
            "labor_hours": round(action.get("labor", 80), 1),
            "consumption": round(action.get("consumption", 0), 2),
        }

    def _build_impact_paths(self,
                           environment: Dict[str, Any],
                           agent_state: Dict[str, Any],
                           action: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        构建影响路径：宏观变量 → 个体决策参数

        每个路径描述一个因果链:
        macro_var → mechanism → decision_parameter → action
        """
        paths = []

        # 路径1: 失业率 → 劳动时长
        unemployment_rate = environment.get("unemployment_rate", 0.05)
        if unemployment_rate > 0.08:
            paths.append({
                "macro_variable": "unemployment_rate",
                "macro_value": round(unemployment_rate, 3),
                "mechanism": "失业风险增加 → 失业恐惧因子提升",
                "decision_parameter": "labor_hours",
                "impact_direction": "increase",
                "impact_magnitude": round((unemployment_rate - 0.05) * 0.5, 3),
                "explanation": (
                    f"失业率{unemployment_rate:.1%}较高，"
                    f"增加了失业风险，agent通过增加工作时间来降低失业概率，"
                    f"失业恐惧系数为{1 + unemployment_rate * 0.5:.3f}"
                )
            })

        # 路径2: 价格 → 消费
        price = environment.get("price", 1.0)
        if abs(price - 1.0) > 0.03:
            direction = "decrease" if price > 1.0 else "increase"
            paths.append({
                "macro_variable": "price",
                "macro_value": round(price, 3),
                "mechanism": f"物价{'上涨' if price > 1.0 else '下跌'} → 购买力变化",
                "decision_parameter": "consumption",
                "impact_direction": direction,
                "impact_magnitude": round(abs(price - 1.0), 3),
                "explanation": (
                    f"价格{price:.3f}，{'高于' if price > 1.0 else '低于'}基准价格1.0，"
                    f"导致实际购买力{'下降' if price > 1.0 else '上升'}，"
                    f"agent{'减少' if price > 1.0 else '增加'}消费支出"
                )
            })

        # 路径3: 利率 → 储蓄倾向
        interest_rate = environment.get("interest_rate", 0.03)
        if interest_rate > 0.05:
            paths.append({
                "macro_variable": "interest_rate",
                "macro_value": round(interest_rate, 3),
                "mechanism": "利率上升 → 储蓄回报增加",
                "decision_parameter": "savings_rate",
                "impact_direction": "increase",
                "impact_magnitude": round((interest_rate - 0.03) / 0.02, 3),
                "explanation": (
                    f"利率{interest_rate:.1%}较高，"
                    f"储蓄的机会成本增加，鼓励agent增加储蓄、减少消费"
                )
            })

        # 路径4: 财富收入比 → 劳动与消费
        wealth = agent_state.get("wealth", 0)
        income = agent_state.get("income", 0)
        if income > 0:
            wealth_income_ratio = wealth / income
            if wealth_income_ratio < 3:
                paths.append({
                    "macro_variable": "wealth_income_ratio",
                    "macro_value": round(wealth_income_ratio, 2),
                    "mechanism": "财富储备不足 → 增加劳动、控制消费",
                    "decision_parameter": "labor_hours & consumption_rate",
                    "impact_direction": "labor_increase & consumption_decrease",
                    "impact_magnitude": round((3 - wealth_income_ratio) / 3, 3),
                    "explanation": (
                        f"财富收入比{wealth_income_ratio:.2f}低于安全阈值3.0，"
                        f"agent需要增加工作时间(×1.3)并降低消费率来建立安全储备"
                    )
                })

        return paths

    def _identify_dominant_factor(self,
                                 environment: Dict[str, Any],
                                 agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """识别主导因素"""
        factors = []

        # 失业率影响
        unemployment_rate = environment.get("unemployment_rate", 0.05)
        unemployment_impact = abs(unemployment_rate - 0.05) * self.IMPACT_WEIGHTS['unemployment_rate']
        factors.append({
            "factor": "unemployment_rate",
            "impact_score": unemployment_impact,
            "description": "失业率偏离基准"
        })

        # 价格影响
        price = environment.get("price", 1.0)
        price_impact = abs(price - 1.0) * self.IMPACT_WEIGHTS['price']
        factors.append({
            "factor": "price",
            "impact_score": price_impact,
            "description": "价格偏离基准"
        })

        # 财富收入比影响
        wealth = agent_state.get("wealth", 0)
        income = agent_state.get("income", 1)
        wealth_income_ratio = wealth / max(income, 1)
        wealth_impact = max(0, (3 - wealth_income_ratio) / 3) * 0.30 if wealth_income_ratio < 3 else 0
        factors.append({
            "factor": "wealth_income_ratio",
            "impact_score": wealth_impact,
            "description": "财富储备状况"
        })

        # 利率影响
        interest_rate = environment.get("interest_rate", 0.03)
        interest_impact = abs(interest_rate - 0.03) * self.IMPACT_WEIGHTS['interest_rate']
        factors.append({
            "factor": "interest_rate",
            "impact_score": interest_impact,
            "description": "利率水平"
        })

        # 找出主导因素
        dominant = max(factors, key=lambda x: x["impact_score"])

        return {
            "factor": dominant["factor"],
            "impact_score": round(dominant["impact_score"], 3),
            "description": dominant["description"],
            "all_factors_ranked": sorted(factors, key=lambda x: x["impact_score"], reverse=True)
        }

    def _generate_impact_summary(self,
                                environment: Dict[str, Any],
                                agent_state: Dict[str, Any],
                                action: Dict[str, Any]) -> str:
        """生成影响总结"""
        dominant = self._identify_dominant_factor(environment, agent_state)

        unemployment_rate = environment.get("unemployment_rate", 0.05)
        price = environment.get("price", 1.0)
        wealth = agent_state.get("wealth", 0)
        income = agent_state.get("income", 1)
        wealth_income_ratio = wealth / max(income, 1)

        summary_parts = []

        if dominant["factor"] == "unemployment_rate":
            if unemployment_rate > 0.10:
                summary_parts.append(f"高失业率({unemployment_rate:.1%})是主导因素，增加了失业风险")
        elif dominant["factor"] == "price":
            if price > 1.05:
                summary_parts.append(f"价格上涨({price:.2f})是主导因素，降低了购买力")
            elif price < 0.95:
                summary_parts.append(f"价格下跌({price:.2f})是主导因素，提高了购买力")
        elif dominant["factor"] == "wealth_income_ratio":
            if wealth_income_ratio < 3:
                summary_parts.append(f"财富储备不足(比率{wealth_income_ratio:.2f})是主导因素")
        elif dominant["factor"] == "interest_rate":
            interest_rate = environment.get("interest_rate", 0.03)
            if interest_rate > 0.05:
                summary_parts.append(f"高利率({interest_rate:.1%})鼓励储蓄")

        if not summary_parts:
            return "宏观环境总体稳定，无显著主导因素"

        return "；".join(summary_parts)

    def calculate_policy_impact(self,
                               current_env: Dict[str, Any],
                               counterfactual_env: Dict[str, Any],
                               agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算政策影响（反事实分析）

        比较实际环境vs假设环境，量化政策效果

        Args:
            current_env: 当前实际环境
            counterfactual_env: 反事实假设环境
            agent_state: Agent状态

        Returns:
            政策影响分析
        """
        # 这个方法可以用于政策模拟和分析
        # 当前仅提供框架，具体实现可以根据需要扩展
        return {
            "current_scenario": self._extract_macro_variables(current_env),
            "counterfactual_scenario": self._extract_macro_variables(counterfactual_env),
            "expected_behavioral_change": "待实现",
        }
