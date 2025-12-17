"""
Decision Trace Builder

Constructs comprehensive decision reasoning traces for agents,
capturing perception, analysis, reasoning, actions, and reflections.

这个模块负责为每个agent的每个timestep构建完整的决策推理轨迹。
"""

from typing import Dict, Any, List, Optional
import numpy as np
from datetime import datetime
import logging
from .decision_validator import DecisionValidator

logger = logging.getLogger(__name__)


class DecisionTraceBuilder:
    """
    构建Agent的决策推理轨迹 (Decision Reasoning Trace)

    核心职责：
    1. 感知阶段：记录agent和环境的状态
    2. 分析阶段：识别关键因素及其贡献度
    3. 推理阶段：展示决策过程的计算逻辑
    4. 决策阶段：记录最终的action
    5. 反思阶段：决策执行后的结果和反馈
    """

    # 因素权重配置（可根据经济学理论调整）
    FACTOR_WEIGHTS = {
        'unemployment_rate': 0.35,
        'wealth_income_ratio': 0.30,
        'price': 0.15,
        'interest_rate': 0.10,
        'skill_level': 0.10,
    }

    # 阈值定义
    THRESHOLDS = {
        'wealth_income_ratio_safe': 3.0,
        'wealth_income_ratio_high': 10.0,
        'unemployment_high': 0.10,
        'price_high': 1.05,
        'price_low': 0.95,
        'interest_high': 0.05,
    }

    def __init__(self):
        """Initialize DecisionTraceBuilder"""
        self.traces: Dict[str, Dict[int, Dict[str, Any]]] = {}
        self.validator_instance: Optional[DecisionValidator] = None

    def build_trace(self,
                   agent_id: str,
                   timestep: int,
                   agent_state: Dict[str, Any],
                   environment: Dict[str, Any],
                   action: Dict[str, Any],
                   previous_state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Build complete decision reasoning trace for an agent at a timestep.

        Args:
            agent_id: Agent identifier
            timestep: Time step number
            agent_state: Current agent state (wealth, income, skill, etc.)
            environment: Environment state (price, unemployment, etc.)
            action: Action taken by agent (labor, consumption)
            previous_state: Previous state for comparison

        Returns:
            Complete decision trace structure
        """
        trace = {
            "agent_id": agent_id,
            "timestep": timestep,
            "timestamp": datetime.now().isoformat(),
            "decision_trace": {}
        }

        # 1. 感知阶段 (Perception)
        trace["decision_trace"]["perception"] = self._build_perception(
            agent_state, environment, previous_state
        )

        # 2. 分析阶段 (Factor Analysis)
        trace["decision_trace"]["analysis"] = self._build_factor_analysis(
            agent_state, environment, previous_state
        )

        # 3. 推理阶段 (Pre-decision Reasoning)
        trace["decision_trace"]["pre_decision_reasoning"] = self._build_pre_decision_reasoning(
            agent_state, environment, action
        )

        # 4. 决策阶段 (Action)
        trace["decision_trace"]["action"] = self._build_action_record(
            agent_state, action, environment
        )

        # 5. 决策风格与压力指数
        stress_info = self._calculate_stress_index(agent_state, environment)
        trace["stress_index"] = stress_info["stress_index"]
        trace["decision_style"] = stress_info["decision_style"]

        # 6. 事件分类 (由EventDetector提供)
        trace["event_type"] = "normal"  # 会被EventDetector覆盖

        # 7. 决策校验 (Decision Validation) - Phase 2新增
        if self.validator_instance:
            try:
                trace["decision_validation"] = self.validator_instance.validate(
                    agent_id, timestep, trace
                )
            except Exception as e:
                logger.warning(f"Decision validation failed for agent {agent_id} at step {timestep}: {e}")
                trace["decision_validation"] = self._empty_validation()
        else:
            trace["decision_validation"] = self._empty_validation()

        # 8. Phase 3 埋点：事件标签（暂不展示）
        trace["event_tags"] = self._generate_event_tags(agent_state, environment, trace)

        # 存储trace
        if agent_id not in self.traces:
            self.traces[agent_id] = {}
        self.traces[agent_id][timestep] = trace

        return trace

    def build_post_reflection(self,
                            agent_id: str,
                            timestep: int,
                            current_state: Dict[str, Any],
                            previous_state: Dict[str, Any],
                            action_taken: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build post-decision reflection after state update.

        Args:
            agent_id: Agent identifier
            timestep: Time step number
            current_state: Agent state after action execution
            previous_state: Agent state before action execution
            action_taken: The action that was executed

        Returns:
            Post-decision reflection data
        """
        reflection = self._build_post_decision_reflection(
            current_state, previous_state, action_taken
        )

        # 附加到已存在的trace
        if agent_id in self.traces and timestep in self.traces[agent_id]:
            self.traces[agent_id][timestep]["decision_trace"]["post_decision_reflection"] = reflection

        return reflection

    # ==================== 感知阶段 ====================

    def _build_perception(self,
                         agent_state: Dict[str, Any],
                         environment: Dict[str, Any],
                         previous_state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """构建感知阶段数据"""
        perception = {
            "self_state": {
                "wealth": round(agent_state.get("wealth", 0), 2),
                "income": round(agent_state.get("income", 0), 2),
                "skill": round(agent_state.get("skill", 1.0), 3),
                "career_level": self._get_career_level(agent_state.get("skill", 1.0)),
                "wealth_income_ratio": self._calculate_wealth_income_ratio(
                    agent_state.get("wealth", 0),
                    agent_state.get("income", 0)
                ),
                "employed": agent_state.get("employed", True),
                "consumption_preference": round(agent_state.get("consumption_preference", 1.0), 2),
            },
            "environment": {
                "price": round(environment.get("price", 1.0), 3),
                "interest_rate": round(environment.get("interest_rate", 0.03), 3),
                "tax_rate": round(environment.get("tax_rate", 0.15), 3),
                "unemployment_rate": round(environment.get("unemployment_rate", 0.05), 3),
            },
            "notable_changes": self._identify_notable_changes(
                agent_state, environment, previous_state
            )
        }

        return perception

    def _identify_notable_changes(self,
                                 agent_state: Dict[str, Any],
                                 environment: Dict[str, Any],
                                 previous_state: Optional[Dict[str, Any]]) -> List[str]:
        """识别值得关注的变化"""
        changes = []

        if previous_state is None:
            return changes

        # 环境变化
        prev_unemployment = previous_state.get("prev_env", {}).get("unemployment_rate", 0.05)
        curr_unemployment = environment.get("unemployment_rate", 0.05)
        if abs(curr_unemployment - prev_unemployment) > 0.02:
            if curr_unemployment > prev_unemployment:
                changes.append(
                    f"失业率从{prev_unemployment:.1%}上升到{curr_unemployment:.1%} ↗️"
                )
            else:
                changes.append(
                    f"失业率从{prev_unemployment:.1%}下降到{curr_unemployment:.1%} ↘️"
                )

        prev_price = previous_state.get("prev_env", {}).get("price", 1.0)
        curr_price = environment.get("price", 1.0)
        price_change_pct = (curr_price - prev_price) / prev_price * 100 if prev_price > 0 else 0
        if abs(price_change_pct) > 3:
            direction = "↗️" if price_change_pct > 0 else "↘️"
            changes.append(f"价格变化{price_change_pct:.1f}% {direction}")

        # 个人状态变化
        prev_wealth_income_ratio = self._calculate_wealth_income_ratio(
            previous_state.get("wealth", 0),
            previous_state.get("income", 0)
        )
        curr_wealth_income_ratio = self._calculate_wealth_income_ratio(
            agent_state.get("wealth", 0),
            agent_state.get("income", 0)
        )
        if prev_wealth_income_ratio > self.THRESHOLDS['wealth_income_ratio_safe'] and \
           curr_wealth_income_ratio < self.THRESHOLDS['wealth_income_ratio_safe']:
            changes.append(
                f"财富收入比从{prev_wealth_income_ratio:.2f}下降到{curr_wealth_income_ratio:.2f}，"
                f"低于安全阈值{self.THRESHOLDS['wealth_income_ratio_safe']} ⚠️"
            )

        prev_skill = previous_state.get("skill", 1.0)
        curr_skill = agent_state.get("skill", 1.0)
        if self._get_career_level(prev_skill) != self._get_career_level(curr_skill):
            old_level = self._get_career_level(prev_skill)
            new_level = self._get_career_level(curr_skill)
            changes.append(f"职业等级晋升: {old_level} → {new_level} 🎯")

        return changes

    # ==================== 分析阶段 ====================

    def _build_factor_analysis(self,
                              agent_state: Dict[str, Any],
                              environment: Dict[str, Any],
                              previous_state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """构建因素分析阶段"""
        analysis = {
            "factors": self._analyze_factors(agent_state, environment),
            "overall_assessment": self._generate_overall_assessment(agent_state, environment),
            "factor_summary": self._summarize_factor_impacts(agent_state, environment)
        }

        return analysis

    def _analyze_factors(self,
                        agent_state: Dict[str, Any],
                        environment: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分析所有影响因素及其贡献度"""
        factors = []

        # 1. 失业率因素
        unemployment_rate = environment.get("unemployment_rate", 0.05)
        unemployment_factor = self._analyze_unemployment_factor(unemployment_rate, agent_state)
        factors.append(unemployment_factor)

        # 2. 财富收入比因素
        wealth_income_ratio = self._calculate_wealth_income_ratio(
            agent_state.get("wealth", 0),
            agent_state.get("income", 0)
        )
        wealth_factor = self._analyze_wealth_income_ratio_factor(wealth_income_ratio)
        factors.append(wealth_factor)

        # 3. 价格因素
        price = environment.get("price", 1.0)
        price_factor = self._analyze_price_factor(price)
        factors.append(price_factor)

        # 4. 利率因素
        interest_rate = environment.get("interest_rate", 0.03)
        interest_factor = self._analyze_interest_rate_factor(interest_rate)
        factors.append(interest_factor)

        # 5. 技能水平因素
        skill = agent_state.get("skill", 1.0)
        skill_factor = self._analyze_skill_factor(skill)
        factors.append(skill_factor)

        # 归一化权重
        total_weight = sum(f.get("weight", 0) for f in factors)
        if total_weight > 0:
            for factor in factors:
                factor["normalized_weight"] = round(factor.get("weight", 0) / total_weight, 3)

        return factors

    def _analyze_unemployment_factor(self,
                                    unemployment_rate: float,
                                    agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """分析失业率因素"""
        # 失业率越高，压力越大
        # 个人技能越高，抗风险能力越强
        skill = agent_state.get("skill", 1.0)
        skill_mitigation = min(skill / 2.0, 0.5)  # 技能最多降低50%的风险

        impact_intensity = max(0, unemployment_rate - 0.05) * 100  # 以5%为基准
        direction = "negative" if unemployment_rate > 0.08 else "neutral"

        contribution = (unemployment_rate - 0.05) * (1.0 - skill_mitigation)

        return {
            "factor": "unemployment_rate",
            "value": round(unemployment_rate, 3),
            "threshold": 0.10,
            "direction": direction,
            "weight": self.FACTOR_WEIGHTS['unemployment_rate'],
            "contribution": round(contribution, 3),
            "explanation": (
                f"失业率{unemployment_rate:.1%}，"
                f"{'高于' if unemployment_rate > 0.10 else '处于正常'}"
                f"阈值。技能{skill:.2f}可降低{skill_mitigation:.1%}失业风险。"
                f"总体风险系数：{contribution:.3f}。"
            )
        }

    def _analyze_wealth_income_ratio_factor(self,
                                           wealth_income_ratio: float) -> Dict[str, Any]:
        """分析财富收入比因素"""
        safe_threshold = self.THRESHOLDS['wealth_income_ratio_safe']
        high_threshold = self.THRESHOLDS['wealth_income_ratio_high']

        if wealth_income_ratio < safe_threshold:
            direction = "negative"
            impact = (safe_threshold - wealth_income_ratio) / safe_threshold
        elif wealth_income_ratio > high_threshold:
            direction = "positive"
            impact = -0.2  # 高财富可以减少压力
        else:
            direction = "neutral"
            impact = 0.0

        contribution = impact * self.FACTOR_WEIGHTS['wealth_income_ratio']

        return {
            "factor": "wealth_income_ratio",
            "value": round(wealth_income_ratio, 2),
            "threshold": safe_threshold,
            "direction": direction,
            "weight": self.FACTOR_WEIGHTS['wealth_income_ratio'],
            "contribution": round(contribution, 3),
            "explanation": (
                f"财富收入比{wealth_income_ratio:.2f}，"
                f"{'低于' if wealth_income_ratio < safe_threshold else '高于'}"
                f"安全阈值{safe_threshold}。"
                f"{'财富储备不足，需要增加储蓄。' if wealth_income_ratio < safe_threshold else '财富充足，可适度消费。'}"
            )
        }

    def _analyze_price_factor(self, price: float) -> Dict[str, Any]:
        """分析价格因素"""
        base_price = 1.0
        price_change_pct = (price - base_price) / base_price * 100

        if price > self.THRESHOLDS['price_high']:
            direction = "negative"
            impact = (price - self.THRESHOLDS['price_high']) * 10
        elif price < self.THRESHOLDS['price_low']:
            direction = "positive"
            impact = -0.1
        else:
            direction = "neutral"
            impact = 0.0

        contribution = impact * self.FACTOR_WEIGHTS['price']

        return {
            "factor": "price",
            "value": round(price, 3),
            "baseline": 1.0,
            "direction": direction,
            "weight": self.FACTOR_WEIGHTS['price'],
            "contribution": round(contribution, 3),
            "explanation": (
                f"价格{price:.3f}，相对基准{price_change_pct:+.1f}%。"
                f"{'物价上涨，生活成本增加。' if price > 1.0 else '物价下跌，消费更便宜。'}"
            )
        }

    def _analyze_interest_rate_factor(self, interest_rate: float) -> Dict[str, Any]:
        """分析利率因素"""
        direction = "positive" if interest_rate > self.THRESHOLDS['interest_high'] else "neutral"
        impact = (interest_rate - 0.03) / 0.02 if interest_rate > 0.03 else 0
        contribution = impact * self.FACTOR_WEIGHTS['interest_rate']

        return {
            "factor": "interest_rate",
            "value": round(interest_rate, 3),
            "threshold": self.THRESHOLDS['interest_high'],
            "direction": direction,
            "weight": self.FACTOR_WEIGHTS['interest_rate'],
            "contribution": round(contribution, 3),
            "explanation": (
                f"利率{interest_rate:.1%}，"
                f"{'鼓励储蓄。' if interest_rate > self.THRESHOLDS['interest_high'] else '适度水平。'}"
            )
        }

    def _analyze_skill_factor(self, skill: float) -> Dict[str, Any]:
        """分析技能因素"""
        career_level = self._get_career_level(skill)

        # 技能越高，抗风险能力越强
        impact = -(skill - 1.0) * 0.2  # 技能越高，压力越小
        contribution = impact * self.FACTOR_WEIGHTS['skill_level']

        return {
            "factor": "skill_level",
            "value": round(skill, 3),
            "career_level": career_level,
            "direction": "positive",
            "weight": self.FACTOR_WEIGHTS['skill_level'],
            "contribution": round(contribution, 3),
            "explanation": (
                f"技能{skill:.2f}，属于{career_level}级别。"
                f"更高的技能提供更好的职业前景和风险抵御能力。"
            )
        }

    def _summarize_factor_impacts(self,
                                 agent_state: Dict[str, Any],
                                 environment: Dict[str, Any]) -> Dict[str, Any]:
        """汇总因素影响"""
        factors = self._analyze_factors(agent_state, environment)

        negative_factors = [f for f in factors if f["direction"] == "negative"]
        positive_factors = [f for f in factors if f["direction"] == "positive"]

        return {
            "negative_factor_count": len(negative_factors),
            "positive_factor_count": len(positive_factors),
            "most_impactful_negative": max(negative_factors, key=lambda x: abs(x["contribution"]))
            if negative_factors else None,
            "most_impactful_positive": max(positive_factors, key=lambda x: abs(x["contribution"]))
            if positive_factors else None
        }

    def _generate_overall_assessment(self,
                                    agent_state: Dict[str, Any],
                                    environment: Dict[str, Any]) -> str:
        """生成总体评估"""
        unemployment = environment.get("unemployment_rate", 0.05)
        wealth_income_ratio = self._calculate_wealth_income_ratio(
            agent_state.get("wealth", 0),
            agent_state.get("income", 0)
        )
        price = environment.get("price", 1.0)

        # 简单的评估逻辑
        stress_factors = []
        if unemployment > 0.10:
            stress_factors.append("失业率较高")
        if wealth_income_ratio < 3:
            stress_factors.append("财富储备不足")
        if price > 1.05:
            stress_factors.append("物价上涨")

        if not stress_factors:
            return "宏观环境稳定，经济状况良好，适合采取平衡策略"
        else:
            assessment = "宏观环境压力较高（" + "、".join(stress_factors) + "），"
            if len(stress_factors) >= 2:
                assessment += "适合采取保守策略：增加储蓄，控制消费"
            else:
                assessment += "需保持警惕，适度调整决策"
            return assessment

    # ==================== 推理阶段 ====================

    def _build_pre_decision_reasoning(self,
                                    agent_state: Dict[str, Any],
                                    environment: Dict[str, Any],
                                    action: Dict[str, Any]) -> Dict[str, Any]:
        """构建决策前推理过程"""
        reasoning = {
            "labor_decision": self._explain_labor_decision(agent_state, environment, action),
            "consumption_decision": self._explain_consumption_decision(
                agent_state, environment, action
            ),
        }

        return reasoning

    def _explain_labor_decision(self,
                               agent_state: Dict[str, Any],
                               environment: Dict[str, Any],
                               action: Dict[str, Any]) -> Dict[str, Any]:
        """解释劳动决策过程"""
        wealth = agent_state.get("wealth", 0)
        income = agent_state.get("income", 0)
        skill = agent_state.get("skill", 1.0)
        unemployment_rate = environment.get("unemployment_rate", 0.05)

        wealth_income_ratio = self._calculate_wealth_income_ratio(wealth, income)

        # 基础劳动时间
        base_labor = 80.0

        # 财富收入比调整
        if income > 0:
            if wealth_income_ratio < 3:
                labor_adjustment_wr = 1.3
                reason_wr = f"财富收入比({wealth_income_ratio:.2f}) < 3，财富不足，需要多工作"
            elif wealth_income_ratio <= 10:
                labor_adjustment_wr = 1.0
                reason_wr = f"财富收入比({wealth_income_ratio:.2f}) ∈ [3, 10]，中等财富，正常工作"
            else:
                labor_adjustment_wr = 0.8
                reason_wr = f"财富收入比({wealth_income_ratio:.2f}) > 10，财富充足，可减少工作"
        else:
            if wealth < 1000:
                labor_adjustment_wr = 1.3
                reason_wr = "收入未知，财富较低，采用1.3倍调整"
            elif wealth < 3000:
                labor_adjustment_wr = 1.0
                reason_wr = "收入未知，财富中等，采用1.0倍调整"
            else:
                labor_adjustment_wr = 0.8
                reason_wr = "收入未知，财富较高，采用0.8倍调整"

        # 失业风险调整
        unemployment_fear = 1.0 + unemployment_rate * 0.5
        reason_unemployment = (
            f"失业率{unemployment_rate:.1%}，失业恐惧系数 = 1 + {unemployment_rate:.3f} × 0.5 = {unemployment_fear:.3f}"
        )

        final_labor = base_labor * labor_adjustment_wr * unemployment_fear
        final_labor = min(168, max(0, final_labor))

        return {
            "base_labor": 80.0,
            "adjustments": [
                {
                    "reason": "财富收入比调整",
                    "factor_name": "wealth_income_ratio",
                    "factor_value": wealth_income_ratio,
                    "multiplier": labor_adjustment_wr,
                    "explanation": reason_wr
                },
                {
                    "reason": "失业率调整",
                    "factor_name": "unemployment_rate",
                    "factor_value": unemployment_rate,
                    "multiplier": unemployment_fear,
                    "explanation": reason_unemployment
                }
            ],
            "calculation": f"80 × {labor_adjustment_wr:.2f} × {unemployment_fear:.3f} = {final_labor:.1f}",
            "final_labor": round(final_labor, 1),
            "actual_labor": round(action.get("labor", 0), 1),
            "summary": f"基础80小时，通过财富和失业调整至{final_labor:.1f}小时"
        }

    def _explain_consumption_decision(self,
                                     agent_state: Dict[str, Any],
                                     environment: Dict[str, Any],
                                     action: Dict[str, Any]) -> Dict[str, Any]:
        """解释消费决策过程"""
        wealth = agent_state.get("wealth", 0)
        income = agent_state.get("income", 0)
        price = environment.get("price", 1.0)
        consumption_preference = agent_state.get("consumption_preference", 1.0)
        skill = agent_state.get("skill", 1.0)

        # 有效收入（没有收入时用技能×80）
        effective_income = income if income > 0 else skill * 80

        # 基于收入的消费
        if effective_income < 50:
            income_consumption_rate = 0.85
            reason_income = "低收入(<50)，消费比例高(85%)"
        elif effective_income < 150:
            income_consumption_rate = 0.70
            reason_income = "中等收入(50-150)，消费比例中等(70%)"
        else:
            income_consumption_rate = 0.60
            reason_income = "高收入(>150)，消费比例低(60%)"

        # 基于财富的附加消费
        wealth_income_ratio = self._calculate_wealth_income_ratio(wealth, effective_income)

        if wealth_income_ratio < 2:
            wealth_consumption_rate = 0.01
            reason_wealth = f"财富收入比{wealth_income_ratio:.2f}<2，财富很少，几乎不动用储蓄(1%)"
        elif wealth_income_ratio < 5:
            wealth_consumption_rate = 0.02
            reason_wealth = f"财富收入比{wealth_income_ratio:.2f}∈[2,5]，中等财富，适度动用(2%)"
        elif wealth_income_ratio < 10:
            wealth_consumption_rate = 0.03
            reason_wealth = f"财富收入比{wealth_income_ratio:.2f}∈[5,10]，较高财富，可以享受(3%)"
        else:
            wealth_consumption_rate = 0.04
            reason_wealth = f"财富收入比{wealth_income_ratio:.2f}>10，高财富，适度享受(4%)"

        # 应用消费偏好
        income_consumption_rate *= consumption_preference
        wealth_consumption_rate *= consumption_preference

        # 限制在合理范围
        income_consumption_rate = max(0.0, min(1.0, income_consumption_rate))
        wealth_consumption_rate = max(0.0, min(0.10, wealth_consumption_rate))

        # 计算总消费
        income_based_consumption = effective_income * income_consumption_rate
        wealth_based_consumption = wealth * wealth_consumption_rate
        total_consumption = income_based_consumption + wealth_based_consumption

        return {
            "model": "CATS混合消费模型 (v2)",
            "income_consumption": {
                "effective_income": round(effective_income, 2),
                "rate": round(income_consumption_rate, 3),
                "amount": round(income_based_consumption, 2),
                "reasoning": reason_income
            },
            "wealth_consumption": {
                "wealth": round(wealth, 2),
                "rate": round(wealth_consumption_rate, 3),
                "amount": round(wealth_based_consumption, 2),
                "reasoning": reason_wealth
            },
            "consumption_preference": round(consumption_preference, 2),
            "calculation": (
                f"消费 = {effective_income:.1f}×{income_consumption_rate:.1%} + "
                f"{wealth:.1f}×{wealth_consumption_rate:.1%} = {total_consumption:.2f}"
            ),
            "total_consumption": round(total_consumption, 2),
            "actual_consumption": round(action.get("consumption", 0), 2),
            "summary": f"收入消费{income_based_consumption:.1f} + 财富消费{wealth_based_consumption:.1f} = {total_consumption:.1f}"
        }

    # ==================== 决策结果 ====================

    def _build_action_record(self,
                            agent_state: Dict[str, Any],
                            action: Dict[str, Any],
                            environment: Dict[str, Any]) -> Dict[str, Any]:
        """记录决策后的行动"""
        wealth = agent_state.get("wealth", 0)
        income = agent_state.get("income", 0)
        labor = action.get("labor", 0)
        consumption = action.get("consumption", 0)
        skill = agent_state.get("skill", 1.0)

        # 计算预期收入
        expected_income = labor * skill

        # 计算预期储蓄
        tax_rate = environment.get("tax_rate", 0.15)
        expected_tax = expected_income * tax_rate
        expected_savings = expected_income - consumption - expected_tax

        # 决策总结
        if labor > 100:
            effort_level = "高强度"
        elif labor > 80:
            effort_level = "中等强度"
        else:
            effort_level = "低强度"

        if consumption < income * 0.5:
            consumption_level = "保守"
        elif consumption < income * 0.8:
            consumption_level = "平衡"
        else:
            consumption_level = "积极"

        decision_summary = (
            f"采取{effort_level}工作策略（{labor:.0f}小时），"
            f"{consumption_level}消费策略（{consumption:.0f}消费），"
            f"预期储蓄{expected_savings:.0f}"
        )

        return {
            "labor": round(labor, 1),
            "consumption": round(consumption, 2),
            "expected_income": round(expected_income, 2),
            "expected_tax": round(expected_tax, 2),
            "expected_savings": round(expected_savings, 2),
            "effort_level": effort_level,
            "consumption_level": consumption_level,
            "decision_summary": decision_summary
        }

    # ==================== 决策后反思 ====================

    def _build_post_decision_reflection(self,
                                       current_state: Dict[str, Any],
                                       previous_state: Dict[str, Any],
                                       action_taken: Dict[str, Any]) -> Dict[str, Any]:
        """构建决策后的反思"""
        wealth_change = current_state.get("wealth", 0) - previous_state.get("wealth", 0)
        skill_change = current_state.get("skill", 1.0) - previous_state.get("skill", 1.0)
        income_change = current_state.get("income", 0) - previous_state.get("income", 0)

        prev_career = self._get_career_level(previous_state.get("skill", 1.0))
        curr_career = self._get_career_level(current_state.get("skill", 1.0))
        career_change = None if prev_career == curr_career else {
            "from": prev_career,
            "to": curr_career
        }

        # 评估目标达成情况
        employment_maintained = current_state.get("employed", True)
        wealth_increased = wealth_change > 0
        skill_improved = skill_change > 0

        lessons = []
        if wealth_increased and wealth_change > 50:
            lessons.append(f"成功增加储蓄{wealth_change:.0f}，财务状况改善")
        if skill_improved:
            lessons.append(f"技能增长{skill_change:.4f}，职业发展进步")
        if not employment_maintained:
            lessons.append("本期失业，需要在下期重新寻找工作机会")

        reflection = {
            "wealth_change": round(wealth_change, 2),
            "wealth_change_pct": round(wealth_change / max(previous_state.get("wealth", 1), 1) * 100, 1),
            "income_change": round(income_change, 2),
            "skill_change": round(skill_change, 4),
            "career_change": career_change,
            "outcome_evaluation": {
                "employment_maintained": employment_maintained,
                "wealth_increased": wealth_increased,
                "skill_improved": skill_improved
            },
            "lessons": lessons,
            "summary": (
                f"财富变化{wealth_change:+.0f}，技能增长{skill_change:.4f}，"
                f"就业状态{'保持' if employment_maintained else '发生变化'}。"
                + ("晋升成功！" if career_change else "")
            )
        }

        return reflection

    # ==================== 辅助方法 ====================

    def _calculate_wealth_income_ratio(self, wealth: float, income: float) -> float:
        """计算财富收入比"""
        if income <= 0:
            return 0 if wealth <= 0 else float('inf')
        return wealth / income

    def _get_career_level(self, skill: float) -> str:
        """根据技能获取职业等级"""
        if skill >= 1.6:
            return "L3"
        elif skill >= 1.3:
            return "L2"
        return "L1"

    def _calculate_stress_index(self,
                               agent_state: Dict[str, Any],
                               environment: Dict[str, Any]) -> Dict[str, Any]:
        """计算压力指数和决策风格"""
        unemployment_rate = environment.get("unemployment_rate", 0.05)
        price = environment.get("price", 1.0)
        wealth_income_ratio = self._calculate_wealth_income_ratio(
            agent_state.get("wealth", 0),
            agent_state.get("income", 0)
        )

        # 压力指数计算
        # w1: 失业压力 (0-0.5)
        unemployment_stress = min(unemployment_rate / 0.1, 1.0) * 0.35

        # w2: 价格压力 (0-0.3)
        price_stress = max(0, (price - 1.0) * 3) * 0.15

        # w3: 财富压力 (0-0.35)
        wealth_stress = max(0, (3 - wealth_income_ratio) / 3) * 0.30 \
            if wealth_income_ratio > 0 else 0.30

        total_stress = min(1.0, unemployment_stress + price_stress + wealth_stress)

        # 决策风格
        if total_stress > 0.60:
            decision_style = "conservative"
        elif total_stress > 0.35:
            decision_style = "balanced"
        else:
            decision_style = "aggressive"

        return {
            "stress_index": {
                "value": round(total_stress, 3),
                "components": {
                    "unemployment_stress": round(unemployment_stress, 3),
                    "price_stress": round(price_stress, 3),
                    "wealth_stress": round(wealth_stress, 3)
                },
                "formula": (
                    f"stress = {unemployment_stress:.3f}(失业) + "
                    f"{price_stress:.3f}(价格) + {wealth_stress:.3f}(财富) = {total_stress:.3f}"
                ),
                "interpretation": (
                    "高压力环境" if total_stress > 0.6 else
                    "中等压力环境" if total_stress > 0.35 else
                    "低压力环境"
                )
            },
            "decision_style": decision_style
        }

    def get_trace(self, agent_id: str, timestep: int) -> Optional[Dict[str, Any]]:
        """获取特定agent和timestep的trace"""
        if agent_id in self.traces and timestep in self.traces[agent_id]:
            return self.traces[agent_id][timestep]
        return None

    def get_agent_timeline(self, agent_id: str) -> List[Dict[str, Any]]:
        """获取agent的完整时间线"""
        if agent_id not in self.traces:
            return []
        return [self.traces[agent_id][t] for t in sorted(self.traces[agent_id].keys())]

    # ==================== Phase 2: 决策校验能力 ====================

    def set_validator(self, validator: DecisionValidator) -> None:
        """设置决策校验器实例"""
        self.validator_instance = validator

    @staticmethod
    def _empty_validation() -> Dict[str, Any]:
        """返回空的校验结果结构"""
        return {
            'overall_status': 'normal',
            'signals': [],
            'summary': '校验数据不足。',
            'environment_context': {}
        }

    @staticmethod
    def _generate_event_tags(agent_state: Dict[str, Any],
                            environment: Dict[str, Any],
                            trace: Dict[str, Any]) -> List[str]:
        """
        生成事件标签 - Phase 3 埋点

        用于未来的政策视角和案例库聚合
        暂时不展示在UI中
        """
        tags = []

        # 环境标签
        unemployment = environment.get('unemployment_rate', 0)
        if unemployment > 0.05:
            tags.append('high_unemployment')
        elif unemployment < 0.02:
            tags.append('low_unemployment')

        price = environment.get('price', 1.0)
        if price > 1.05:
            tags.append('price_pressure')
        elif price < 0.95:
            tags.append('price_decline')

        # 个体状态标签
        wealth_income_ratio = (agent_state.get('wealth', 0) /
                              (agent_state.get('income', 1) + 0.001))
        if wealth_income_ratio < 2.0:
            tags.append('low_wealth_buffer')
        elif wealth_income_ratio > 10.0:
            tags.append('high_wealth_buffer')

        # 事件标签
        event_type = trace.get('event_type', 'normal')
        if event_type != 'normal':
            tags.append(f'event_{event_type}')

        # 决策风格标签
        decision_style = trace.get('decision_style', 'balanced')
        tags.append(f'style_{decision_style}')

        # 就业状态标签
        employed = agent_state.get('employed', True)
        tags.append('employed' if employed else 'unemployed')

        return list(set(tags))  # 去重

    # ==================== Phase 3: 案例保存接口 ====================

    def save_as_case(self, agent_id: str, timestep: int, case_summary: str) -> Dict[str, Any]:
        """
        保存为典型案例 - Phase 3 接口

        Args:
            agent_id: Agent ID
            timestep: 时间步
            case_summary: 案例摘要

        Returns:
            案例数据结构
        """
        trace = self.get_trace(agent_id, timestep)
        if not trace:
            return {}

        case_data = {
            'agent_id': agent_id,
            'timestep': timestep,
            'time_range': f't={timestep}',
            'event_tags': trace.get('event_tags', []),
            'decision_style': trace.get('decision_style', 'balanced'),
            'summary': case_summary,
            'trace_data': trace,
            'created_at': datetime.now().isoformat(),
        }

        return case_data
