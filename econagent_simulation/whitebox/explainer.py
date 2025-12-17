# -*- coding: utf-8 -*-
"""
Agent Explanation Engine

Generates natural language explanations for agent behavior,
analyzes environment impact, tracks growth, and validates data.
"""

from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class AgentExplanationEngine:
    """
    Generates explanations and performs validity checks for agent behavior.

    This engine provides:
    - Natural language decision explanations
    - Environment factor impact analysis
    - Skill and career growth tracking
    - Data validity checking
    """

    # Career level configuration
    CAREER_LEVELS = {
        'L1': {'min_skill': 0.0, 'max_skill': 1.3, 'income_multiplier': 1.0, 'name': '初级'},
        'L2': {'min_skill': 1.3, 'max_skill': 1.6, 'income_multiplier': 1.2, 'name': '中级'},
        'L3': {'min_skill': 1.6, 'max_skill': float('inf'), 'income_multiplier': 1.5, 'name': '高级'},
    }

    # Environment factor thresholds
    PRICE_HIGH_THRESHOLD = 1.05
    PRICE_LOW_THRESHOLD = 0.95
    UNEMPLOYMENT_HIGH_THRESHOLD = 0.1
    INTEREST_HIGH_THRESHOLD = 0.05
    WEALTH_RATIO_LOW = 3
    WEALTH_RATIO_HIGH = 10

    def __init__(self, language: str = 'zh'):
        """
        Initialize the explanation engine.

        Args:
            language: Language for explanations ('zh' for Chinese, 'en' for English)
        """
        self.language = language

    def explain_decision(self, before: Dict[str, Any], after: Dict[str, Any],
                         action: Dict[str, Any], env: Dict[str, Any]) -> str:
        """
        Generate natural language explanation for agent's decision.

        ======== 推理逻辑说明（适用于所有Agent，未来模拟需保持一致）========

        本方法生成Agent决策的自然语言解释，遵循以下优先级顺序：

        1. 【消费与收入对比分析】（最重要 - 帮助用户理解资金流向）
           - 当消费 > 收入 > 0 时：
             * 消费/收入 > 3倍：明确说明"消费是收入的X倍，动用了Y的储蓄"
             * 消费/收入 > 1.5倍：说明"消费高于收入，使用储蓄补充"
           - 这解释了为什么Agent可以消费超过其当期收入

        2. 【财富变化分析】
           - 当财富减少 > 100：提示"储蓄处于消耗状态"
           - 帮助用户理解Agent的财务趋势

        3. 【劳动时长动态调整】
           - 基础劳动时长为80小时
           - 财富收入比 < 3：增加劳动（×1.3）
           - 财富收入比 > 10：减少劳动（×0.8）
           - 高失业率环境增加劳动意愿

        4. 【价格因素】
           - 价格 > 1.05：高价格影响消费决策
           - 价格 < 0.95：低价格有利于消费

        5. 【失业率因素】
           - 失业率 > 10%：影响劳动供给决策
           - 考虑Agent是否失业

        6. 【财富收入比分析】（基于CATS消费模型）
           - 比率 < 3：财富不足，需要增加储蓄
           - 比率 3-10：中等水平，可从储蓄支取消费（CATS模型核心行为）
           - 比率 > 10：储备充足，消费从容

        7. 【利率因素】
           - 利率 > 5%：鼓励储蓄行为

        8. 【技能成长】（Learning by Doing）
           - 技能随劳动时长增长
           - 基础增长率：每小时0.0001
           - 边际递减：L1增长快，L3增长慢

        注意：当以上条件都不满足时，返回默认解释"基于当前经济环境做出标准决策"

        ================================================================

        Args:
            before: Agent state before step
            after: Agent state after step
            action: Action taken by agent
            env: Environment state

        Returns:
            Natural language explanation string
        """
        explanations = []

        # Extract key values
        price = env.get('price', 1.0)
        unemployment = env.get('unemployment_rate', 0.05)
        interest = env.get('interest_rate', 0.03)

        wealth_before = before.get('wealth', 0)
        wealth_after = after.get('wealth', 0)
        income_before = before.get('income', 1)
        income_after = after.get('income', 0)
        consumption_after = after.get('consumption', 0)
        wealth_ratio = wealth_before / max(income_before, 1)

        labor_before = before.get('labor', 80)
        labor_after = after.get('labor', 80)
        consumption_rate = action.get('consumption_rate', 0.5)

        # Consumption vs Income analysis (most important for user understanding)
        if consumption_after > income_after > 0:
            consumption_income_ratio = consumption_after / income_after
            wealth_used = consumption_after - income_after
            if consumption_income_ratio > 3:
                explanations.append(
                    f"消费 ({consumption_after:.2f}) 是收入 ({income_after:.2f}) 的 {consumption_income_ratio:.1f} 倍，"
                    f"动用了 {wealth_used:.2f} 的储蓄"
                )
            elif consumption_income_ratio > 1.5:
                explanations.append(
                    f"消费高于收入，使用了部分储蓄 ({wealth_used:.2f}) 补充消费"
                )

        # Wealth change analysis
        wealth_change = wealth_after - wealth_before
        if wealth_change < -100:
            explanations.append(
                f"本期财富减少 {abs(wealth_change):.2f}，储蓄处于消耗状态"
            )

        # Labor hours dynamic adjustment explanation
        if labor_after != 80:
            if labor_after > 100:
                explanations.append(
                    f"由于财富收入比较低或失业率较高，增加劳动至 {labor_after:.0f} 小时"
                )
            elif labor_after < 65:
                explanations.append(
                    f"财富储备充足，减少劳动至 {labor_after:.0f} 小时享受生活"
                )

        # Price-based explanation
        if price > self.PRICE_HIGH_THRESHOLD:
            if consumption_rate < 0.4:
                explanations.append(
                    f"由于价格上涨至 {price:.2f}，Agent 降低了消费率至 {consumption_rate:.1%}"
                )
            else:
                explanations.append(
                    f"尽管价格较高 ({price:.2f})，Agent 维持了 {consumption_rate:.1%} 的消费率"
                )
        elif price < self.PRICE_LOW_THRESHOLD:
            explanations.append(
                f"价格较低 ({price:.2f})，有利于消费"
            )

        # Unemployment-based explanation
        if unemployment > self.UNEMPLOYMENT_HIGH_THRESHOLD:
            if labor_after > 100:
                explanations.append(
                    f"面对 {unemployment:.1%} 的高失业率，Agent 增加劳动时间以保障就业"
                )
            elif not after.get('employed', True):
                explanations.append(
                    f"在 {unemployment:.1%} 的失业率下，Agent 不幸失业"
                )

        # Wealth-based explanation
        if wealth_ratio < self.WEALTH_RATIO_LOW:
            explanations.append(
                f"财富收入比较低 ({wealth_ratio:.1f})，需要增加储蓄"
            )
        elif wealth_ratio > self.WEALTH_RATIO_HIGH:
            explanations.append(
                f"财富储备充足 (财富收入比: {wealth_ratio:.1f})，消费更加从容"
            )
        elif self.WEALTH_RATIO_LOW <= wealth_ratio <= self.WEALTH_RATIO_HIGH:
            # Middle range - explain the CATS consumption model behavior
            if consumption_after > income_after:
                explanations.append(
                    f"基于CATS消费模型，财富收入比 ({wealth_ratio:.1f}) 处于中等水平，"
                    f"可从储蓄中支取部分用于消费"
                )

        # Interest rate explanation
        if interest > self.INTEREST_HIGH_THRESHOLD:
            explanations.append(
                f"高利率 ({interest:.1%}) 鼓励储蓄行为"
            )

        # Skill/career growth explanation (Learning by Doing)
        skill_before = before.get('skill', 1.0)
        skill_after = after.get('skill', 1.0)
        skill_gain = skill_after - skill_before
        if skill_gain > 0.001:
            explanations.append(
                f"通过 {labor_after:.0f} 小时劳动，技能从 {skill_before:.3f} 提升至 {skill_after:.3f} (+{skill_gain:.4f})"
            )
        elif skill_gain < -0.001:
            explanations.append(
                f"由于失业，技能从 {skill_before:.3f} 下降至 {skill_after:.3f}"
            )

        # Default explanation
        if not explanations:
            explanations.append("基于当前经济环境做出标准决策")

        return "；".join(explanations) + "。"

    def explain_environment_impact(self, before: Dict[str, Any],
                                   after: Dict[str, Any],
                                   env: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Analyze how environment factors impacted agent behavior.

        Args:
            before: Agent state before step
            after: Agent state after step
            env: Environment state

        Returns:
            List of impact factor dictionaries
        """
        impacts = []

        # Price impact
        price = env.get('price', 1.0)
        price_impact = self._analyze_price_impact(price, before, after)
        if price_impact:
            impacts.append(price_impact)

        # Unemployment impact
        unemployment = env.get('unemployment_rate', 0.05)
        unemployment_impact = self._analyze_unemployment_impact(unemployment, before, after)
        if unemployment_impact:
            impacts.append(unemployment_impact)

        # Interest rate impact
        interest = env.get('interest_rate', 0.03)
        interest_impact = self._analyze_interest_impact(interest, before, after)
        if interest_impact:
            impacts.append(interest_impact)

        # Tax impact
        tax_impact = self._analyze_tax_impact(before, after)
        if tax_impact:
            impacts.append(tax_impact)

        return impacts

    def _analyze_price_impact(self, price: float, before: Dict,
                              after: Dict) -> Optional[Dict[str, Any]]:
        """Analyze price level impact on agent."""
        consumption_before = before.get('consumption', 0)
        consumption_after = after.get('consumption', 0)

        if price > self.PRICE_HIGH_THRESHOLD:
            effect = 'reduce_consumption' if consumption_after < consumption_before else 'maintain_consumption'
            return {
                'factor': 'price',
                'factor_name': '价格水平',
                'value': price,
                'change': f"+{(price - 1) * 100:.1f}%",
                'effect': effect,
                'effect_name': '减少消费' if effect == 'reduce_consumption' else '维持消费',
                'description': f'价格水平为 {price:.2f}，高于基准价格',
                'impact_strength': 'high' if price > 1.2 else 'medium'
            }
        elif price < self.PRICE_LOW_THRESHOLD:
            effect = 'increase_consumption' if consumption_after > consumption_before else 'maintain_consumption'
            return {
                'factor': 'price',
                'factor_name': '价格水平',
                'value': price,
                'change': f"{(price - 1) * 100:.1f}%",
                'effect': effect,
                'effect_name': '增加消费' if effect == 'increase_consumption' else '维持消费',
                'description': f'价格水平为 {price:.2f}，低于基准价格',
                'impact_strength': 'medium'
            }
        return None

    def _analyze_unemployment_impact(self, unemployment: float, before: Dict,
                                     after: Dict) -> Optional[Dict[str, Any]]:
        """Analyze unemployment rate impact on agent."""
        employed_before = before.get('employed', True)
        employed_after = after.get('employed', True)

        if unemployment > self.UNEMPLOYMENT_HIGH_THRESHOLD:
            if not employed_after and employed_before:
                effect = 'job_loss'
                effect_name = '失业'
            elif employed_after:
                effect = 'employment_risk'
                effect_name = '就业风险'
            else:
                effect = 'continued_unemployment'
                effect_name = '持续失业'

            return {
                'factor': 'unemployment_rate',
                'factor_name': '失业率',
                'value': unemployment,
                'change': f"{unemployment * 100:.1f}%",
                'effect': effect,
                'effect_name': effect_name,
                'description': f'失业率 {unemployment:.1%} 超过警戒线 {self.UNEMPLOYMENT_HIGH_THRESHOLD:.0%}',
                'impact_strength': 'high' if unemployment > 0.15 else 'medium'
            }
        elif unemployment < 0.05:
            return {
                'factor': 'unemployment_rate',
                'factor_name': '失业率',
                'value': unemployment,
                'change': f"{unemployment * 100:.1f}%",
                'effect': 'employment_success',
                'effect_name': '就业稳定',
                'description': f'失业率低 ({unemployment:.1%})，就业市场良好',
                'impact_strength': 'low'
            }
        return None

    def _analyze_interest_impact(self, interest: float, before: Dict,
                                 after: Dict) -> Optional[Dict[str, Any]]:
        """Analyze interest rate impact on agent."""
        if interest > self.INTEREST_HIGH_THRESHOLD:
            return {
                'factor': 'interest_rate',
                'factor_name': '利率',
                'value': interest,
                'change': f"{interest * 100:.2f}%",
                'effect': 'increase_savings',
                'effect_name': '增加储蓄',
                'description': f'利率 {interest:.2%} 较高，鼓励储蓄',
                'impact_strength': 'medium'
            }
        elif interest < 0.02:
            return {
                'factor': 'interest_rate',
                'factor_name': '利率',
                'value': interest,
                'change': f"{interest * 100:.2f}%",
                'effect': 'reduce_savings_incentive',
                'effect_name': '储蓄意愿降低',
                'description': f'利率较低 ({interest:.2%})，储蓄回报有限',
                'impact_strength': 'low'
            }
        return None

    def _analyze_tax_impact(self, before: Dict, after: Dict) -> Optional[Dict[str, Any]]:
        """Analyze tax impact on agent."""
        tax_paid = after.get('tax_paid', 0)
        income = before.get('income', 0)
        lump_sum = after.get('lump_sum', 0)

        if income > 0:
            tax_rate = tax_paid / income
            net_tax = tax_paid - lump_sum

            if net_tax > 0:
                return {
                    'factor': 'taxation',
                    'factor_name': '税收',
                    'value': tax_paid,
                    'change': f"净缴税 {net_tax:.2f}",
                    'effect': 'wealth_transfer_out',
                    'effect_name': '财富转出',
                    'description': f'缴税 {tax_paid:.2f}，获得补贴 {lump_sum:.2f}，净缴税 {net_tax:.2f}',
                    'impact_strength': 'high' if tax_rate > 0.3 else 'medium' if tax_rate > 0.15 else 'low'
                }
            else:
                return {
                    'factor': 'taxation',
                    'factor_name': '税收',
                    'value': tax_paid,
                    'change': f"净获益 {-net_tax:.2f}",
                    'effect': 'wealth_transfer_in',
                    'effect_name': '财富转入',
                    'description': f'缴税 {tax_paid:.2f}，获得补贴 {lump_sum:.2f}，净获益 {-net_tax:.2f}',
                    'impact_strength': 'medium'
                }
        return None

    def explain_growth(self, before: Dict[str, Any],
                       after: Dict[str, Any]) -> Dict[str, Any]:
        """
        Explain skill and career growth.

        ======== 技能增长说明（Learning by Doing）========

        技能增长机制：
        1. 基础增长率：每小时劳动增加 0.0001 技能点
        2. 边际递减：技能越高，增长越慢
           - L1 (skill < 1.3)：增长系数 = 1.0
           - L2 (skill 1.3-1.6)：增长系数 = 0.7
           - L3 (skill >= 1.6)：增长系数 = 0.4
        3. 技能上限：3.0
        4. 失业时技能下降：-2%

        ================================================

        Args:
            before: Agent state before step
            after: Agent state after step

        Returns:
            Growth analysis dictionary
        """
        skill_before = before.get('skill', 1.0)
        skill_after = after.get('skill', 1.0)
        skill_gain = skill_after - skill_before

        career_before = self._get_career_level(skill_before)
        career_after = self._get_career_level(skill_after)

        promoted = career_after != career_before and \
                   self._career_rank(career_after) > self._career_rank(career_before)

        growth_data = {
            'skill_before': skill_before,
            'skill_after': skill_after,
            'skill_gain': skill_gain,
            'skill_gain_percent': (skill_gain / max(skill_before, 0.01)) * 100,
            'career_before': career_before,
            'career_after': career_after,
            'career_before_name': self.CAREER_LEVELS[career_before]['name'],
            'career_after_name': self.CAREER_LEVELS[career_after]['name'],
            'career_promoted': promoted,
            'income_multiplier_before': self.CAREER_LEVELS[career_before]['income_multiplier'],
            'income_multiplier_after': self.CAREER_LEVELS[career_after]['income_multiplier'],
            'next_promotion_threshold': self._get_next_threshold(skill_after),
            'progress_to_next': self._get_progress_to_next(skill_after),
        }

        # Generate explanation
        if promoted:
            growth_data['explanation'] = (
                f"恭喜！技能从 {skill_before:.2f} 提升至 {skill_after:.2f}，"
                f"成功从 {self.CAREER_LEVELS[career_before]['name']} 晋升为 "
                f"{self.CAREER_LEVELS[career_after]['name']}，"
                f"收入乘数从 {self.CAREER_LEVELS[career_before]['income_multiplier']}x "
                f"提升至 {self.CAREER_LEVELS[career_after]['income_multiplier']}x"
            )
        elif skill_gain > 0:
            next_threshold = growth_data['next_promotion_threshold']
            if next_threshold is not None:
                growth_data['explanation'] = (
                    f"技能稳步提升：从 {skill_before:.2f} 增长到 {skill_after:.2f} "
                    f"(+{skill_gain:.4f})，"
                    f"距离下次晋升还需 {next_threshold - skill_after:.2f}"
                )
            else:
                growth_data['explanation'] = (
                    f"技能稳步提升：从 {skill_before:.2f} 增长到 {skill_after:.2f} "
                    f"(+{skill_gain:.4f})，已达到最高等级"
                )
        elif skill_gain < 0:
            growth_data['explanation'] = (
                f"技能有所下降：从 {skill_before:.2f} 降至 {skill_after:.2f}，"
                f"需要增加劳动以恢复技能水平"
            )
        else:
            growth_data['explanation'] = (
                f"技能保持稳定：{skill_after:.2f}，"
                f"当前等级 {self.CAREER_LEVELS[career_after]['name']}"
            )

        return growth_data

    def _get_career_level(self, skill: float) -> str:
        """Determine career level from skill value."""
        if skill >= 1.6:
            return 'L3'
        elif skill >= 1.3:
            return 'L2'
        return 'L1'

    def _career_rank(self, level: str) -> int:
        """Get numeric rank for career level."""
        return {'L1': 1, 'L2': 2, 'L3': 3}.get(level, 0)

    def _get_next_threshold(self, skill: float) -> Optional[float]:
        """Get skill threshold for next career level.

        Returns:
            Next promotion threshold, or None if already at max level (L3).
        """
        if skill < 1.3:
            return 1.3
        elif skill < 1.6:
            return 1.6
        return None  # Already at max level, no next threshold

    def _get_progress_to_next(self, skill: float) -> float:
        """Get progress percentage to next career level."""
        if skill < 1.3:
            return (skill / 1.3) * 100
        elif skill < 1.6:
            return ((skill - 1.3) / 0.3) * 100
        return 100.0

    def check_validity(self, before: Dict[str, Any], after: Dict[str, Any],
                       action: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive validity checks on agent data.

        Args:
            before: Agent state before step
            after: Agent state after step
            action: Action taken by agent

        Returns:
            Validity check results
        """
        issues = []

        # Rule 1: Wealth must be non-negative
        wealth_after = after.get('wealth', 0)
        if wealth_after < 0:
            issues.append({
                'rule': 'wealth_non_negative',
                'rule_name': '财富非负',
                'message': f'财富为负值: {wealth_after:.2f}',
                'severity': 'error',
                'expected': '>= 0',
                'actual': f'{wealth_after:.2f}'
            })

        # Rule 2: Consumption should not exceed available resources
        consumption = after.get('consumption', 0)
        wealth_before = before.get('wealth', 0)
        income = before.get('income', 0)
        available = wealth_before + income
        if consumption > available * 1.1:  # 10% tolerance
            issues.append({
                'rule': 'consumption_within_means',
                'rule_name': '消费在可支配范围内',
                'message': f'消费 ({consumption:.2f}) 超过可用资金 ({available:.2f})',
                'severity': 'warning',
                'expected': f'<= {available:.2f}',
                'actual': f'{consumption:.2f}'
            })

        # Rule 3: Tax should not exceed income
        tax_paid = after.get('tax_paid', 0)
        if tax_paid > income * 1.1:  # 10% tolerance
            issues.append({
                'rule': 'tax_within_income',
                'rule_name': '税收不超过收入',
                'message': f'税收 ({tax_paid:.2f}) 超过收入 ({income:.2f})',
                'severity': 'warning',
                'expected': f'<= {income:.2f}',
                'actual': f'{tax_paid:.2f}'
            })

        # Rule 4: Skill change should be continuous
        skill_before = before.get('skill', 1.0)
        skill_after = after.get('skill', 1.0)
        skill_change = abs(skill_after - skill_before)
        if skill_change > 0.5:
            issues.append({
                'rule': 'skill_continuous',
                'rule_name': '技能连续变化',
                'message': f'技能变化过大: {skill_change:.3f}',
                'severity': 'warning',
                'expected': '<= 0.5',
                'actual': f'{skill_change:.3f}'
            })

        # Rule 5: Career level should match skill
        career_after = after.get('career_level', self._get_career_level(skill_after))
        expected_career = self._get_career_level(skill_after)
        if career_after != expected_career:
            issues.append({
                'rule': 'career_threshold',
                'rule_name': '职业等级符合技能',
                'message': f'职业等级 {career_after} 与技能 {skill_after:.2f} 不匹配',
                'severity': 'warning',
                'expected': expected_career,
                'actual': career_after
            })

        # Rule 6: Labor hours should be within valid range
        labor = action.get('labor', 80)
        if labor < 0 or labor > 168:
            issues.append({
                'rule': 'labor_valid_range',
                'rule_name': '劳动时间有效',
                'message': f'劳动时间 {labor} 超出有效范围 [0, 168]',
                'severity': 'error',
                'expected': '0-168',
                'actual': f'{labor}'
            })

        # Rule 7: Consumption rate should be between 0 and 1
        consumption_rate = action.get('consumption_rate', 0.5)
        if consumption_rate < 0 or consumption_rate > 1:
            issues.append({
                'rule': 'consumption_rate_valid',
                'rule_name': '消费率有效',
                'message': f'消费率 {consumption_rate} 超出有效范围 [0, 1]',
                'severity': 'error',
                'expected': '0-1',
                'actual': f'{consumption_rate}'
            })

        # Calculate summary
        errors = [i for i in issues if i['severity'] == 'error']
        warnings = [i for i in issues if i['severity'] == 'warning']

        return {
            'is_valid': len(errors) == 0,
            'issues': issues,
            'errors_count': len(errors),
            'warnings_count': len(warnings),
            'total_issues': len(issues),
            'summary': self._generate_validity_summary(errors, warnings)
        }

    def _generate_validity_summary(self, errors: List, warnings: List) -> str:
        """Generate human-readable validity summary."""
        if not errors and not warnings:
            return "✓ 所有数据校验通过"
        elif not errors:
            return f"⚠ 数据基本有效，但有 {len(warnings)} 个警告需关注"
        else:
            return f"✗ 发现 {len(errors)} 个错误和 {len(warnings)} 个警告，需要检查"

    def generate_step_summary(self, whitebox: Dict[str, Any]) -> str:
        """
        Generate a comprehensive summary for a whitebox step.

        Args:
            whitebox: Complete whitebox data for a step

        Returns:
            Summary string
        """
        agent_id = whitebox.get('agent_id', 'unknown')
        step = whitebox.get('step', 0)
        before = whitebox.get('state_before', {})
        after = whitebox.get('state_after', {})
        decision = whitebox.get('decision', {})
        growth = whitebox.get('growth', {})
        validity = whitebox.get('validity_check', {})

        wealth_change = after.get('wealth', 0) - before.get('wealth', 0)
        income = after.get('income', 0)
        consumption = after.get('consumption', 0)

        summary = f"""
=== Agent {agent_id} - Step {step} 摘要 ===

【财务状况】
- 财富变化: {before.get('wealth', 0):.2f} → {after.get('wealth', 0):.2f} ({'+' if wealth_change >= 0 else ''}{wealth_change:.2f})
- 本期收入: {income:.2f}
- 本期消费: {consumption:.2f}
- 税收支出: {after.get('tax_paid', 0):.2f}
- 税收补贴: {after.get('lump_sum', 0):.2f}

【决策行为】
- 行动: {decision.get('action', 'unknown')}
- 原因: {decision.get('reasoning', 'N/A')}

【技能成长】
- 技能变化: {growth.get('skill_before', 1.0):.2f} → {growth.get('skill_after', 1.0):.2f}
- 职业等级: {growth.get('career_before', 'L1')} → {growth.get('career_after', 'L1')}
{'- 晋升成功！' if growth.get('career_promoted', False) else ''}

【数据校验】
{validity.get('summary', 'N/A')}
"""
        return summary.strip()
