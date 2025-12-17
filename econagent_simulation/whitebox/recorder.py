"""
Agent Whitebox Recorder

Records agent state before and after each simulation step,
building comprehensive whitebox data for visualization and analysis.
"""

from typing import Dict, Any, List, Optional
from copy import deepcopy
import logging

logger = logging.getLogger(__name__)


class AgentWhiteboxRecorder:
    """
    Records agent whitebox data during simulation steps.

    Usage:
        recorder = AgentWhiteboxRecorder()

        # Before step
        recorder.record_before_step(agent, world, t)

        # ... execute step ...

        # After step
        recorder.record_after_step(agent, world, t, action, reasoning)

        # Get whitebox data
        whitebox = recorder.build_whitebox(agent_id, t)
    """

    # Career level thresholds and multipliers
    CAREER_LEVELS = {
        'L1': {'min_skill': 0.0, 'max_skill': 1.3, 'income_multiplier': 1.0},
        'L2': {'min_skill': 1.3, 'max_skill': 1.6, 'income_multiplier': 1.2},
        'L3': {'min_skill': 1.6, 'max_skill': float('inf'), 'income_multiplier': 1.5},
    }

    def __init__(self):
        # Storage: {agent_id: {step: {'before': ..., 'after': ..., ...}}}
        self._records: Dict[str, Dict[int, Dict[str, Any]]] = {}
        # Environment snapshots: {step: {...}}
        self._env_snapshots: Dict[int, Dict[str, Any]] = {}

    def _get_career_level(self, skill: float) -> str:
        """Determine career level based on skill value."""
        if skill >= 1.6:
            return 'L3'
        elif skill >= 1.3:
            return 'L2'
        return 'L1'

    def _extract_agent_state(self, agent_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract relevant state from agent data."""
        # Handle both raw dense_log format and AgentBase format
        state = {}

        # Core attributes
        state['skill'] = agent_data.get('skill', agent_data.get('_state', {}).get('skill', 1.0))
        state['income'] = agent_data.get('income', agent_data.get('_state', {}).get('income', 0))
        state['employed'] = agent_data.get('employed', agent_data.get('_state', {}).get('employed', True))

        # Wealth from inventory
        if 'inventory' in agent_data:
            state['wealth'] = agent_data['inventory'].get('Coin', 0)
        elif '_state' in agent_data and 'wealth' in agent_data['_state']:
            state['wealth'] = agent_data['_state']['wealth']
        else:
            state['wealth'] = agent_data.get('wealth', 0)

        # Consumption
        if 'consumption' in agent_data:
            if isinstance(agent_data['consumption'], dict):
                state['consumption'] = agent_data['consumption'].get('Coin', 0)
            else:
                state['consumption'] = agent_data['consumption']
        else:
            state['consumption'] = agent_data.get('_state', {}).get('consumption', 0)

        # Tax info
        state['tax_paid'] = agent_data.get('PeriodicBracketTax-tax_paid',
                                           agent_data.get('tax_paid', 0))
        state['lump_sum'] = agent_data.get('PeriodicBracketTax-lump_sum',
                                           agent_data.get('lump_sum', 0))

        # Labor
        state['labor'] = agent_data.get('labor', agent_data.get('_state', {}).get('labor', 0))

        # Career level
        state['career_level'] = self._get_career_level(state['skill'])

        # Demographics
        state['age'] = agent_data.get('age', agent_data.get('_state', {}).get('age', 30))
        state['name'] = agent_data.get('name', agent_data.get('_state', {}).get('name', ''))
        state['city'] = agent_data.get('city', agent_data.get('_state', {}).get('city', ''))
        state['job'] = agent_data.get('job', agent_data.get('_state', {}).get('job', ''))

        return state

    def _extract_environment_state(self, world: Any, t: int) -> Dict[str, Any]:
        """Extract environment state from world object."""
        env_state = {
            'timestep': t,
            'price': 1.0,
            'interest_rate': 0.03,
            'unemployment_rate': 0.05,
            'total_agents': 100,
            'employed_agents': 95,
        }

        if world is None:
            return env_state

        # Extract price
        if hasattr(world, 'price'):
            prices = world.price
            if isinstance(prices, (list, tuple)) and len(prices) > t:
                env_state['price'] = prices[t]
            elif isinstance(prices, (int, float)):
                env_state['price'] = prices

        # Extract interest rate
        if hasattr(world, 'interest_rate'):
            rates = world.interest_rate
            if isinstance(rates, (list, tuple)) and len(rates) > t:
                env_state['interest_rate'] = rates[t]
            elif isinstance(rates, (int, float)):
                env_state['interest_rate'] = rates

        # Agent counts
        if hasattr(world, 'n_agents'):
            env_state['total_agents'] = world.n_agents
            # 同步更新 employed_agents 默认值（假设默认95%就业率）
            env_state['employed_agents'] = int(world.n_agents * 0.95)

        if hasattr(world, '_agents'):
            agents = world._agents
            employed = sum(1 for a in agents if getattr(a, 'state', {}).get('employed', True))
            env_state['employed_agents'] = employed
            env_state['unemployment_rate'] = 1 - (employed / max(len(agents), 1))

        return env_state

    def record_before_step(self, agent_id: str, agent_data: Dict[str, Any],
                           world: Any, t: int) -> None:
        """
        Record agent state before step execution.

        Args:
            agent_id: Unique agent identifier
            agent_data: Agent state data (from dense_log or agent object)
            world: World object for environment state
            t: Current timestep
        """
        if agent_id not in self._records:
            self._records[agent_id] = {}

        if t not in self._records[agent_id]:
            self._records[agent_id][t] = {}

        self._records[agent_id][t]['state_before'] = self._extract_agent_state(agent_data)

        # Record environment snapshot (once per timestep)
        if t not in self._env_snapshots:
            self._env_snapshots[t] = self._extract_environment_state(world, t)

    def record_after_step(self, agent_id: str, agent_data: Dict[str, Any],
                          world: Any, t: int,
                          action: Optional[Dict[str, Any]] = None,
                          reasoning: Optional[str] = None) -> None:
        """
        Record agent state after step execution.

        Args:
            agent_id: Unique agent identifier
            agent_data: Agent state data after step
            world: World object
            t: Current timestep
            action: Action taken by agent (e.g., {'labor': 80, 'consumption_rate': 0.5})
            reasoning: Optional reasoning string from decision engine
        """
        if agent_id not in self._records:
            self._records[agent_id] = {}

        if t not in self._records[agent_id]:
            self._records[agent_id][t] = {}

        self._records[agent_id][t]['state_after'] = self._extract_agent_state(agent_data)

        # Store action and reasoning
        if action is not None:
            self._records[agent_id][t]['action'] = action
        if reasoning is not None:
            self._records[agent_id][t]['reasoning'] = reasoning

        # Update environment snapshot
        if t not in self._env_snapshots:
            self._env_snapshots[t] = self._extract_environment_state(world, t)

    def record_from_dense_log(self, dense_log: Dict[str, Any], world: Any = None) -> None:
        """
        Populate whitebox records from existing dense_log data.

        Args:
            dense_log: The dense_log dictionary from environment
            world: Optional world object for additional context
        """
        states = dense_log.get('states', [])
        actions = dense_log.get('actions', [])

        for t, state_snapshot in enumerate(states):
            # Record environment
            if world and t not in self._env_snapshots:
                self._env_snapshots[t] = self._extract_environment_state(world, t)

            for agent_key, agent_data in state_snapshot.items():
                if agent_key == 'p':  # Skip planner
                    continue

                agent_id = agent_key  # e.g., 'p0', 'p1', etc.

                # Initialize agent records
                if agent_id not in self._records:
                    self._records[agent_id] = {}
                if t not in self._records[agent_id]:
                    self._records[agent_id][t] = {}

                # Get previous state as "before" if available
                if t > 0 and t - 1 < len(states) and agent_key in states[t - 1]:
                    self._records[agent_id][t]['state_before'] = \
                        self._extract_agent_state(states[t - 1][agent_key])
                else:
                    # For first step, use current as before
                    self._records[agent_id][t]['state_before'] = \
                        self._extract_agent_state(agent_data)

                # Current state as "after"
                self._records[agent_id][t]['state_after'] = \
                    self._extract_agent_state(agent_data)

                # Extract action if available
                if t < len(actions) and agent_key in actions[t]:
                    action_data = actions[t][agent_key]
                    if isinstance(action_data, list) and len(action_data) >= 2:
                        self._records[agent_id][t]['action'] = {
                            'labor': action_data[0],
                            'consumption_rate': action_data[1]
                        }
                    elif isinstance(action_data, dict):
                        self._records[agent_id][t]['action'] = action_data

    def build_whitebox(self, agent_id: str, t: int, explainer: Any = None) -> Dict[str, Any]:
        """
        Build complete whitebox data structure for an agent at a specific step.

        Args:
            agent_id: Agent identifier
            t: Timestep
            explainer: Optional AgentExplanationEngine for generating explanations

        Returns:
            Complete whitebox data structure
        """
        if agent_id not in self._records or t not in self._records[agent_id]:
            return {
                'error': f'No data for agent {agent_id} at step {t}',
                'agent_id': agent_id,
                'step': t
            }

        record = self._records[agent_id][t]
        env = self._env_snapshots.get(t, {})

        state_before = record.get('state_before', {})
        state_after = record.get('state_after', {})
        action = record.get('action', {})
        reasoning = record.get('reasoning', '')

        # Calculate decision confidence
        confidence = self._calculate_confidence(state_before, state_after, action, env)

        whitebox = {
            'agent_id': agent_id,
            'step': t,
            'state_before': state_before,
            'state_after': state_after,
            'decision': {
                'action': self._format_action(action),
                'actions': self._get_action_list(action),
                'reasoning': reasoning or self._generate_basic_reasoning(
                    state_before, state_after, action, env
                ),
                'confidence': confidence
            },
            'environment_impact': self._analyze_environment_impact(
                state_before, state_after, env
            ),
            'growth': self._analyze_growth(state_before, state_after),
            'validity_check': self._check_validity(state_before, state_after, action),
            'environment': env
        }

        # Use explainer if provided
        if explainer is not None:
            whitebox['decision']['reasoning'] = explainer.explain_decision(
                state_before, state_after, action, env
            )
            whitebox['environment_impact'] = explainer.explain_environment_impact(
                state_before, state_after, env
            )
            whitebox['growth'] = explainer.explain_growth(state_before, state_after)
            whitebox['validity_check'] = explainer.check_validity(
                state_before, state_after, action
            )

        return whitebox

    def _get_action_list(self, action: Dict[str, Any]) -> List[str]:
        """Convert action dict to list of action strings."""
        actions = []
        if not action:
            return ['unknown']

        if 'labor' in action:
            labor = action['labor']
            if labor > 100:
                actions.append('work_hard')
            elif labor > 40:
                actions.append('work')
            else:
                actions.append('rest')

        if 'consumption_rate' in action:
            rate = action['consumption_rate']
            if rate > 0.7:
                actions.append('high_consumption')
            elif rate > 0.3:
                actions.append('moderate_consumption')
            else:
                actions.append('save')

        return actions if actions else ['unknown']

    def _calculate_confidence(self, before: Dict, after: Dict,
                              action: Dict, env: Dict) -> float:
        """
        Calculate decision confidence based on multiple factors.

        置信度计算逻辑说明：

        决策置信度反映了Agent做出当前决策的确定性程度。
        计算基于以下几个维度：

        1. 财务状况清晰度 (30% 权重)
           - 财富收入比极低(<2)或极高(>15)时，决策更明确，置信度更高
           - 财富收入比处于中间范围时，决策选择更多，置信度较低

        2. 环境稳定性 (25% 权重)
           - 价格、失业率、利率接近基准值时，环境稳定，置信度更高
           - 环境波动大时，不确定性增加，置信度降低

        3. 行动一致性 (25% 权重)
           - 劳动时间和消费率符合财务状况预期时，置信度更高
           - 行为与财务状况不一致时，可能存在特殊考虑，置信度降低

        4. 数据完整性 (20% 权重)
           - 所有必要数据字段都存在且有效时，置信度更高
           - 缺少关键数据时，置信度降低

        最终置信度 = 各维度加权平均，范围 [0.3, 0.95]

        Args:
            before: Agent state before step
            after: Agent state after step
            action: Action taken by agent
            env: Environment state

        Returns:
            Confidence value between 0.3 and 0.95
        """
        confidence_components = []

        # 1. Financial clarity (30%)
        wealth_before = before.get('wealth', 0)
        income_before = before.get('income', 1)
        wealth_ratio = wealth_before / max(income_before, 1)

        if wealth_ratio < 2 or wealth_ratio > 15:
            # Clear financial situation - high confidence
            financial_conf = 0.9
        elif wealth_ratio < 3 or wealth_ratio > 10:
            # Moderately clear
            financial_conf = 0.75
        else:
            # Middle range - more choices, lower confidence
            financial_conf = 0.6

        confidence_components.append(('financial', financial_conf, 0.30))

        # 2. Environment stability (25%)
        price = env.get('price', 1.0)
        unemployment = env.get('unemployment_rate', 0.05)
        interest = env.get('interest_rate', 0.03)

        # Calculate deviations from baseline
        price_deviation = abs(price - 1.0)
        unemployment_deviation = abs(unemployment - 0.05)
        interest_deviation = abs(interest - 0.03)

        # Lower deviations = more stable = higher confidence
        env_stability = 1.0 - min(1.0, (price_deviation * 2 + unemployment_deviation * 5 + interest_deviation * 10))
        env_conf = 0.5 + (env_stability * 0.45)  # Range [0.5, 0.95]

        confidence_components.append(('environment', env_conf, 0.25))

        # 3. Action consistency (25%)
        labor = action.get('labor', 80)
        consumption_rate = action.get('consumption_rate', 0.5)

        # Expected behavior based on financial situation
        action_conf = 0.7  # Base confidence

        # Check if labor matches expectations
        if wealth_ratio < 3:
            # Low wealth - expect more work
            if labor > 80:
                action_conf += 0.15
            elif labor < 60:
                action_conf -= 0.1
        elif wealth_ratio > 10:
            # High wealth - expect less work
            if labor < 80:
                action_conf += 0.15
            elif labor > 100:
                action_conf -= 0.1

        # Check if consumption matches expectations
        if wealth_ratio < 3:
            # Low wealth - expect lower consumption
            if consumption_rate < 0.5:
                action_conf += 0.1
            elif consumption_rate > 0.7:
                action_conf -= 0.15
        elif wealth_ratio > 10:
            # High wealth - consumption is more flexible
            action_conf += 0.05

        action_conf = max(0.4, min(0.95, action_conf))
        confidence_components.append(('action', action_conf, 0.25))

        # 4. Data completeness (20%)
        required_fields = ['wealth', 'income', 'skill', 'employed']
        present_before = sum(1 for f in required_fields if f in before and before[f] is not None)
        present_after = sum(1 for f in required_fields if f in after and after[f] is not None)

        data_completeness = (present_before + present_after) / (2 * len(required_fields))
        data_conf = 0.5 + (data_completeness * 0.45)  # Range [0.5, 0.95]

        confidence_components.append(('data', data_conf, 0.20))

        # Calculate weighted average
        total_confidence = sum(conf * weight for _, conf, weight in confidence_components)

        # Clamp to [0.3, 0.95] range
        return round(max(0.3, min(0.95, total_confidence)), 2)

    def _format_action(self, action: Dict[str, Any]) -> str:
        """Format action as human-readable string."""
        if not action:
            return 'unknown'

        parts = []
        if 'labor' in action:
            labor = action['labor']
            if labor > 100:
                parts.append('work_hard')
            elif labor > 40:
                parts.append('work')
            else:
                parts.append('rest')

        if 'consumption_rate' in action:
            rate = action['consumption_rate']
            if rate > 0.7:
                parts.append('high_consumption')
            elif rate > 0.3:
                parts.append('moderate_consumption')
            else:
                parts.append('save')

        return ' / '.join(parts) if parts else 'unknown'

    def _generate_basic_reasoning(self, before: Dict, after: Dict,
                                  action: Dict, env: Dict) -> str:
        """
        Generate basic reasoning without full explainer.

        推理逻辑说明（适用于所有Agent，未来模拟需保持一致）：
        1. 消费与收入对比分析：当消费>收入时，说明动用了储蓄
        2. 财富变化分析：当财富大幅下降时，提示储蓄消耗状态
        3. 劳动时长动态调整：基于财富收入比和失业率
        4. 价格因素：高价格时调整消费
        5. 失业率因素：高失业率时增加工作努力
        6. 财富收入比分析（基于CATS消费模型）
        7. 技能成长（Learning by Doing）
        """
        reasons = []

        # 提取关键数据
        price = env.get('price', 1.0)
        unemployment = env.get('unemployment_rate', 0.05)
        wealth_before = before.get('wealth', 0)
        wealth_after = after.get('wealth', 0)
        income_before = before.get('income', 1)
        income_after = after.get('income', 0)
        consumption_after = after.get('consumption', 0)
        wealth_ratio = wealth_before / max(income_before, 1)
        labor_before = before.get('labor', 80)
        labor_after = after.get('labor', 80)

        # 1. 消费与收入对比分析（最重要的用户理解维度）
        if consumption_after > income_after > 0:
            consumption_income_ratio = consumption_after / income_after
            wealth_used = consumption_after - income_after
            if consumption_income_ratio > 3:
                reasons.append(
                    f"消费 ({consumption_after:.2f}) 是收入 ({income_after:.2f}) 的 "
                    f"{consumption_income_ratio:.1f} 倍，动用了 {wealth_used:.2f} 的储蓄"
                )
            elif consumption_income_ratio > 1.5:
                reasons.append(
                    f"消费高于收入，使用了部分储蓄 ({wealth_used:.2f}) 补充消费"
                )

        # 2. 财富变化分析
        wealth_change = wealth_after - wealth_before
        if wealth_change < -100:
            reasons.append(
                f"本期财富减少 {abs(wealth_change):.2f}，储蓄处于消耗状态"
            )

        # 3. 劳动时长动态调整
        if labor_after != 80:
            if labor_after > 100:
                reasons.append(
                    f"由于财富收入比较低或失业率较高，增加劳动至 {labor_after:.0f} 小时"
                )
            elif labor_after < 65:
                reasons.append(
                    f"财富储备充足，减少劳动至 {labor_after:.0f} 小时享受生活"
                )

        # 4. 价格因素
        if price > 1.1:
            reasons.append(f"价格较高 ({price:.2f})，调整消费策略")

        # 5. 失业率因素
        if unemployment > 0.1:
            reasons.append(f"高失业率 ({unemployment:.1%})，增加工作努力以保障就业")

        # 6. 财富收入比分析
        if wealth_ratio < 3:
            reasons.append(f"财富收入比较低 ({wealth_ratio:.1f})，需要增加储蓄")
        elif wealth_ratio > 10:
            reasons.append(f"财富储备充足 (财富收入比: {wealth_ratio:.1f})，消费更加从容")
        elif 3 <= wealth_ratio <= 10:
            # 中等范围 - 解释CATS消费模型行为
            if consumption_after > income_after:
                reasons.append(
                    f"基于CATS消费模型，财富收入比 ({wealth_ratio:.1f}) 处于中等水平，"
                    f"可从储蓄中支取部分用于消费"
                )

        # 7. 技能成长（Learning by Doing）
        skill_before = before.get('skill', 1.0)
        skill_after = after.get('skill', 1.0)
        skill_gain = skill_after - skill_before
        if skill_gain > 0.001:
            reasons.append(
                f"通过 {labor_after:.0f} 小时劳动，技能从 {skill_before:.3f} 提升至 "
                f"{skill_after:.3f} (+{skill_gain:.4f})"
            )
        elif skill_gain < -0.001:
            reasons.append(
                f"由于失业，技能从 {skill_before:.3f} 下降至 {skill_after:.3f}"
            )

        # 8. 就业状态变化分析（新增）
        employed_before = before.get('employed', True)
        employed_after = after.get('employed', True)

        if employed_before and not employed_after:
            # 从就业变为失业
            if wealth_ratio > 10:
                reasons.append(
                    f"财富储备充足（财富收入比 {wealth_ratio:.1f}），选择暂时退出劳动市场休息"
                )
            elif labor_after == 0:
                reasons.append(
                    "本期选择不工作，进入失业状态，技能将开始衰减"
                )
            else:
                reasons.append("进入失业状态")
        elif not employed_before and employed_after:
            # 从失业变为就业（重新就业）
            if wealth_ratio < 3:
                reasons.append(
                    f"财富不足（财富收入比 {wealth_ratio:.1f}），重新进入劳动市场工作"
                )
            elif unemployment > 0.1:
                reasons.append(
                    f"面对高失业率环境（{unemployment:.1%}），选择重新就业以保障收入"
                )
            else:
                reasons.append(
                    f"结束休息期，重新就业，投入 {labor_after:.0f} 小时劳动"
                )
        elif not employed_before and not employed_after:
            # 持续失业
            reasons.append(
                f"持续失业状态，技能持续衰减（每期 -2%）"
            )

        if not reasons:
            reasons.append("基于当前经济环境做出标准决策")

        return "；".join(reasons) + "。"

    def _analyze_environment_impact(self, before: Dict, after: Dict,
                                    env: Dict) -> List[Dict[str, Any]]:
        """Analyze how environment factors affected agent behavior."""
        impacts = []

        # Price impact
        price = env.get('price', 1.0)
        if price > 1.05:
            impacts.append({
                'factor': 'price',
                'factor_name': '价格水平',
                'value': price,
                'effect': 'reduce_consumption',
                'effect_name': '减少消费',
                'description': f'价格水平 {price:.2f} 高于基准，降低购买力',
                'impact_strength': 'high' if price > 1.2 else 'medium'
            })
        elif price < 0.95:
            impacts.append({
                'factor': 'price',
                'factor_name': '价格水平',
                'value': price,
                'effect': 'increase_consumption',
                'effect_name': '增加消费',
                'description': f'价格水平 {price:.2f} 低于基准，有利于消费',
                'impact_strength': 'medium'
            })

        # Unemployment impact
        unemployment = env.get('unemployment_rate', 0.05)
        employed_after = after.get('employed', True)
        if unemployment > 0.1:
            effect = 'employment_risk' if employed_after else 'job_loss'
            effect_name = '就业风险' if employed_after else '失业'
            impacts.append({
                'factor': 'unemployment_rate',
                'factor_name': '失业率',
                'value': unemployment,
                'effect': effect,
                'effect_name': effect_name,
                'description': f'失业率 {unemployment:.1%} 较高，就业市场不稳定',
                'impact_strength': 'high' if unemployment > 0.15 else 'medium'
            })

        # Interest rate impact
        interest = env.get('interest_rate', 0.03)
        if interest > 0.05:
            impacts.append({
                'factor': 'interest_rate',
                'factor_name': '利率',
                'value': interest,
                'effect': 'increase_savings',
                'effect_name': '增加储蓄',
                'description': f'利率 {interest:.2%} 较高，鼓励储蓄',
                'impact_strength': 'medium'
            })

        # Tax impact (新增)
        tax_paid = after.get('tax_paid', 0)
        income = before.get('income', 0)
        lump_sum = after.get('lump_sum', 0)

        if income > 0 or tax_paid > 0 or lump_sum > 0:
            net_tax = tax_paid - lump_sum
            if abs(net_tax) > 0.01:  # 有实际税收影响
                tax_rate = tax_paid / max(income, 1)
                if net_tax > 0:
                    impacts.append({
                        'factor': 'taxation',
                        'factor_name': '税收',
                        'value': tax_paid,
                        'effect': 'wealth_transfer_out',
                        'effect_name': '财富转出',
                        'description': f'缴税 {tax_paid:.2f}，获得补贴 {lump_sum:.2f}，净缴税 {net_tax:.2f}',
                        'impact_strength': 'high' if tax_rate > 0.3 else 'medium' if tax_rate > 0.15 else 'low'
                    })
                else:
                    impacts.append({
                        'factor': 'taxation',
                        'factor_name': '税收',
                        'value': tax_paid,
                        'effect': 'wealth_transfer_in',
                        'effect_name': '财富转入',
                        'description': f'缴税 {tax_paid:.2f}，获得补贴 {lump_sum:.2f}，净获益 {-net_tax:.2f}',
                        'impact_strength': 'medium'
                    })

        return impacts

    def _analyze_growth(self, before: Dict, after: Dict) -> Dict[str, Any]:
        """Analyze skill and career growth."""
        skill_before = before.get('skill', 1.0)
        skill_after = after.get('skill', 1.0)
        career_before = before.get('career_level', self._get_career_level(skill_before))
        career_after = after.get('career_level', self._get_career_level(skill_after))

        return {
            'skill_before': skill_before,
            'skill_after': skill_after,
            'skill_gain': skill_after - skill_before,
            'career_before': career_before,
            'career_after': career_after,
            'career_promoted': career_after != career_before and \
                              self._career_rank(career_after) > self._career_rank(career_before),
            'income_multiplier_before': self.CAREER_LEVELS[career_before]['income_multiplier'],
            'income_multiplier_after': self.CAREER_LEVELS[career_after]['income_multiplier']
        }

    def _career_rank(self, level: str) -> int:
        """Get numeric rank for career level."""
        return {'L1': 1, 'L2': 2, 'L3': 3}.get(level, 0)

    def _check_validity(self, before: Dict, after: Dict,
                        action: Dict) -> Dict[str, Any]:
        """Check data validity and consistency."""
        issues = []

        # Wealth must be non-negative
        wealth_after = after.get('wealth', 0)
        if wealth_after < 0:
            issues.append({
                'rule': 'wealth_non_negative',
                'message': f'Wealth is negative: {wealth_after}',
                'severity': 'error'
            })

        # Consumption should not exceed available wealth
        consumption = after.get('consumption', 0)
        wealth_before = before.get('wealth', 0)
        income = before.get('income', 0)
        available = wealth_before + income
        if consumption > available * 1.1:  # 10% tolerance
            issues.append({
                'rule': 'consumption_within_means',
                'message': f'Consumption ({consumption}) exceeds available funds ({available})',
                'severity': 'warning'
            })

        # Tax should not exceed income
        tax_paid = after.get('tax_paid', 0)
        if tax_paid > income * 1.1:  # 10% tolerance
            issues.append({
                'rule': 'tax_within_income',
                'message': f'Tax paid ({tax_paid}) exceeds income ({income})',
                'severity': 'warning'
            })

        # Skill should change continuously
        skill_before = before.get('skill', 1.0)
        skill_after = after.get('skill', 1.0)
        skill_change = abs(skill_after - skill_before)
        if skill_change > 0.5:  # Max 0.5 skill gain per step
            issues.append({
                'rule': 'skill_continuous',
                'message': f'Skill change too large: {skill_change:.3f}',
                'severity': 'warning'
            })

        # Career promotion should follow thresholds
        career_before = before.get('career_level', self._get_career_level(skill_before))
        career_after = after.get('career_level', self._get_career_level(skill_after))
        expected_career = self._get_career_level(skill_after)
        if career_after != expected_career:
            issues.append({
                'rule': 'career_threshold',
                'message': f'Career level {career_after} does not match skill {skill_after:.2f}',
                'severity': 'warning'
            })

        return {
            'is_valid': len([i for i in issues if i['severity'] == 'error']) == 0,
            'issues': issues,
            'warnings_count': len([i for i in issues if i['severity'] == 'warning']),
            'errors_count': len([i for i in issues if i['severity'] == 'error'])
        }

    def get_agent_trajectory(self, agent_id: str) -> List[Dict[str, Any]]:
        """Get complete whitebox trajectory for an agent."""
        if agent_id not in self._records:
            return []

        trajectory = []
        for t in sorted(self._records[agent_id].keys()):
            trajectory.append(self.build_whitebox(agent_id, t))
        return trajectory

    def get_all_agents(self) -> List[str]:
        """Get list of all recorded agent IDs."""
        return list(self._records.keys())

    def get_step_range(self, agent_id: str) -> tuple:
        """Get min and max steps for an agent."""
        if agent_id not in self._records:
            return (0, 0)
        steps = list(self._records[agent_id].keys())
        return (min(steps), max(steps)) if steps else (0, 0)

    def clear(self) -> None:
        """Clear all recorded data."""
        self._records.clear()
        self._env_snapshots.clear()
