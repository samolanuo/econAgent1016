"""
Decision Style Analyzer

Analyzes agent decision-making style based on behavioral patterns,
stress levels, and risk preferences.

决策风格分类:
- conservative (保守型): 高储蓄、低消费、规避风险
- balanced (平衡型): 适度储蓄和消费
- aggressive (激进型): 高消费、低储蓄、承担风险
"""

from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class DecisionStyleAnalyzer:
    """
    分析Agent的决策风格

    决策风格基于:
    1. 压力指数 (stress_index)
    2. 储蓄率
    3. 劳动强度
    4. 财富收入比
    5. 风险承受能力
    """

    # 决策风格阈值
    STYLE_THRESHOLDS = {
        'stress': {
            'conservative': 0.60,  # 压力>0.6认为是保守
            'balanced': 0.35,      # 压力0.35-0.6是平衡
        },
        'savings_rate': {
            'conservative': 0.30,   # 储蓄率>30%
            'aggressive': 0.10,     # 储蓄率<10%
        },
        'labor_intensity': {
            'high': 100,           # 劳动>100小时
            'low': 60,             # 劳动<60小时
        }
    }

    def __init__(self):
        """Initialize DecisionStyleAnalyzer"""
        pass

    def analyze_decision_style(self,
                              agent_state: Dict[str, Any],
                              environment: Dict[str, Any],
                              action: Dict[str, Any],
                              stress_index: float) -> Dict[str, Any]:
        """
        分析决策风格

        Args:
            agent_state: Agent状态
            environment: 环境状态
            action: Agent行动
            stress_index: 压力指数

        Returns:
            决策风格分析结果
        """
        # 1. 基于压力指数的初步分类
        primary_style = self._classify_by_stress(stress_index)

        # 2. 基于行为特征的修正
        behavioral_indicators = self._analyze_behavioral_indicators(
            agent_state, action
        )

        # 3. 综合判断
        final_style = self._determine_final_style(
            primary_style, behavioral_indicators, stress_index
        )

        # 4. 生成风格描述
        style_description = self._generate_style_description(
            final_style, behavioral_indicators
        )

        return {
            "decision_style": final_style,
            "style_description": style_description,
            "behavioral_indicators": behavioral_indicators,
            "stress_index": stress_index,
            "style_confidence": self._calculate_style_confidence(
                primary_style, behavioral_indicators
            )
        }

    def analyze_style_evolution(self,
                               agent_id: str,
                               historical_styles: List[str]) -> Dict[str, Any]:
        """
        分析决策风格的演变

        Args:
            agent_id: Agent ID
            historical_styles: 历史决策风格列表

        Returns:
            风格演变分析
        """
        if not historical_styles:
            return {
                "trend": "unknown",
                "stability": 0.0,
                "description": "无历史数据"
            }

        # 计算风格稳定性
        most_common_style = max(set(historical_styles), key=historical_styles.count)
        stability = historical_styles.count(most_common_style) / len(historical_styles)

        # 识别趋势
        recent = historical_styles[-5:] if len(historical_styles) >= 5 else historical_styles
        if len(set(recent)) == 1:
            trend = "stable"
        else:
            # 简单趋势分析
            style_scores = {"conservative": 3, "balanced": 2, "aggressive": 1}
            scores = [style_scores.get(s, 2) for s in recent]
            if scores[-1] > scores[0]:
                trend = "becoming_more_conservative"
            elif scores[-1] < scores[0]:
                trend = "becoming_more_aggressive"
            else:
                trend = "fluctuating"

        return {
            "trend": trend,
            "stability": round(stability, 3),
            "most_common_style": most_common_style,
            "recent_pattern": recent,
            "description": self._describe_evolution_trend(trend, stability)
        }

    # ==================== 内部方法 ====================

    def _classify_by_stress(self, stress_index: float) -> str:
        """基于压力指数初步分类"""
        if stress_index > self.STYLE_THRESHOLDS['stress']['conservative']:
            return "conservative"
        elif stress_index > self.STYLE_THRESHOLDS['stress']['balanced']:
            return "balanced"
        else:
            return "aggressive"

    def _analyze_behavioral_indicators(self,
                                      agent_state: Dict[str, Any],
                                      action: Dict[str, Any]) -> Dict[str, Any]:
        """分析行为指标"""
        wealth = agent_state.get("wealth", 0)
        income = agent_state.get("income", 1)
        labor = action.get("labor", 80)
        consumption = action.get("consumption", 0)

        # 1. 储蓄率
        if income > 0:
            # 简化计算：假设税率15%
            after_tax_income = income * 0.85
            savings = after_tax_income - consumption
            savings_rate = savings / after_tax_income if after_tax_income > 0 else 0
        else:
            savings_rate = 0

        # 2. 劳动强度
        if labor > self.STYLE_THRESHOLDS['labor_intensity']['high']:
            labor_intensity = "high"
        elif labor > self.STYLE_THRESHOLDS['labor_intensity']['low']:
            labor_intensity = "medium"
        else:
            labor_intensity = "low"

        # 3. 消费倾向
        wealth_income_ratio = wealth / max(income, 1)
        if wealth_income_ratio > 0:
            consumption_wealth_ratio = consumption / wealth
        else:
            consumption_wealth_ratio = 0

        if consumption_wealth_ratio > 0.15:
            consumption_tendency = "high"
        elif consumption_wealth_ratio > 0.05:
            consumption_tendency = "medium"
        else:
            consumption_tendency = "low"

        return {
            "savings_rate": round(savings_rate, 3),
            "labor_intensity": labor_intensity,
            "consumption_tendency": consumption_tendency,
            "wealth_income_ratio": round(wealth_income_ratio, 2),
            "risk_taking_score": self._calculate_risk_taking_score(
                savings_rate, labor_intensity, consumption_tendency
            )
        }

    def _calculate_risk_taking_score(self,
                                    savings_rate: float,
                                    labor_intensity: str,
                                    consumption_tendency: str) -> float:
        """
        计算风险承担得分 (0-1)

        高储蓄、高劳动强度、低消费 = 低风险承担 (保守)
        低储蓄、低劳动强度、高消费 = 高风险承担 (激进)
        """
        score = 0.5  # 基础分

        # 储蓄率影响
        if savings_rate > 0.30:
            score -= 0.2
        elif savings_rate < 0.10:
            score += 0.2

        # 劳动强度影响
        if labor_intensity == "high":
            score -= 0.15
        elif labor_intensity == "low":
            score += 0.15

        # 消费倾向影响
        if consumption_tendency == "high":
            score += 0.15
        elif consumption_tendency == "low":
            score -= 0.15

        return max(0.0, min(1.0, score))

    def _determine_final_style(self,
                              primary_style: str,
                              behavioral_indicators: Dict[str, Any],
                              stress_index: float) -> str:
        """综合判断最终风格"""
        risk_score = behavioral_indicators["risk_taking_score"]

        # 如果行为指标与压力指数一致，直接返回
        if primary_style == "conservative" and risk_score < 0.4:
            return "conservative"
        elif primary_style == "aggressive" and risk_score > 0.6:
            return "aggressive"
        elif primary_style == "balanced":
            if 0.4 <= risk_score <= 0.6:
                return "balanced"

        # 如果不一致，按照权重综合判断
        # 压力权重60%，行为权重40%
        stress_score = 1.0 - stress_index  # 压力越高，得分越低
        combined_score = stress_score * 0.6 + risk_score * 0.4

        if combined_score < 0.35:
            return "conservative"
        elif combined_score > 0.65:
            return "aggressive"
        else:
            return "balanced"

    def _generate_style_description(self,
                                   style: str,
                                   behavioral_indicators: Dict[str, Any]) -> str:
        """生成风格描述"""
        savings_rate = behavioral_indicators["savings_rate"]
        labor_intensity = behavioral_indicators["labor_intensity"]
        consumption_tendency = behavioral_indicators["consumption_tendency"]

        descriptions = {
            "conservative": (
                f"保守型决策：倾向于高储蓄({savings_rate:.1%})、"
                f"{'高' if labor_intensity == 'high' else '适度'}劳动强度、"
                f"低消费倾向。注重财务安全和风险规避。"
            ),
            "balanced": (
                f"平衡型决策：保持适度储蓄({savings_rate:.1%})、"
                f"{labor_intensity}劳动强度、"
                f"{consumption_tendency}消费水平。在储蓄和消费间寻求平衡。"
            ),
            "aggressive": (
                f"激进型决策：倾向于低储蓄({savings_rate:.1%})、"
                f"{'低' if labor_intensity == 'low' else '适度'}劳动强度、"
                f"高消费倾向。更注重当前享受，较少考虑未来风险。"
            )
        }

        return descriptions.get(style, "未知决策风格")

    def _calculate_style_confidence(self,
                                   primary_style: str,
                                   behavioral_indicators: Dict[str, Any]) -> float:
        """
        计算风格判断的置信度 (0-1)

        如果压力指数和行为指标一致，置信度高
        如果不一致，置信度低
        """
        risk_score = behavioral_indicators["risk_taking_score"]

        # 检查一致性
        if primary_style == "conservative" and risk_score < 0.4:
            confidence = 0.9
        elif primary_style == "aggressive" and risk_score > 0.6:
            confidence = 0.9
        elif primary_style == "balanced" and 0.4 <= risk_score <= 0.6:
            confidence = 0.8
        else:
            # 不一致情况
            confidence = 0.5

        return confidence

    def _describe_evolution_trend(self, trend: str, stability: float) -> str:
        """描述演变趋势"""
        descriptions = {
            "stable": f"决策风格稳定(稳定性{stability:.1%})",
            "becoming_more_conservative": "决策风格逐渐趋向保守",
            "becoming_more_aggressive": "决策风格逐渐趋向激进",
            "fluctuating": f"决策风格波动较大(稳定性{stability:.1%})"
        }
        return descriptions.get(trend, "未知趋势")

    def compare_styles(self,
                      style1: Dict[str, Any],
                      style2: Dict[str, Any]) -> Dict[str, Any]:
        """
        比较两个决策风格

        Args:
            style1: 第一个风格分析结果
            style2: 第二个风格分析结果

        Returns:
            比较结果
        """
        return {
            "style_change": {
                "from": style1["decision_style"],
                "to": style2["decision_style"],
                "changed": style1["decision_style"] != style2["decision_style"]
            },
            "savings_rate_change": {
                "from": style1["behavioral_indicators"]["savings_rate"],
                "to": style2["behavioral_indicators"]["savings_rate"],
                "delta": style2["behavioral_indicators"]["savings_rate"] -
                        style1["behavioral_indicators"]["savings_rate"]
            },
            "risk_taking_change": {
                "from": style1["behavioral_indicators"]["risk_taking_score"],
                "to": style2["behavioral_indicators"]["risk_taking_score"],
                "delta": style2["behavioral_indicators"]["risk_taking_score"] -
                        style1["behavioral_indicators"]["risk_taking_score"]
            },
            "description": self._generate_comparison_description(style1, style2)
        }

    def _generate_comparison_description(self,
                                        style1: Dict[str, Any],
                                        style2: Dict[str, Any]) -> str:
        """生成比较描述"""
        if style1["decision_style"] == style2["decision_style"]:
            return f"决策风格保持{style1['decision_style']}"

        return (
            f"决策风格从{style1['decision_style']}转变为{style2['decision_style']}，"
            f"反映了agent对环境变化的适应性调整"
        )
