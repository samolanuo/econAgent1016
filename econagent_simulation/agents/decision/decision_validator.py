"""
Decision Validator Module

用于校验单个agent的决策是否符合模型在类似环境下的常见行为模式。

核心目的：
- 不做最优性判断，只做统计对比
- 基于"相似环境样本"计算z-score
- 提供信号而不是结论
"""

import numpy as np
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class ValidationSignal:
    """校验信号"""
    type: str  # labor_intensity, consumption_ratio, wealth_buffer, etc.
    metric: str  # 指标名称
    agent_value: float  # agent的实际值
    peer_avg: float  # 同类环境下平均值
    peer_std: float  # 同类环境下标准差
    z_score: float  # z分数
    interpretation: str  # 人类可读的解释


class DecisionValidator:
    """决策校验器"""

    def __init__(self, all_traces: Dict[str, List[Dict[str, Any]]]):
        """
        初始化校验器

        Args:
            all_traces: 所有agent的完整决策追踪数据
                {agent_id: [{timestep: t, decision_trace: {...}}, ...]}
        """
        self.all_traces = all_traces
        self._build_similarity_index()

    def _build_similarity_index(self):
        """构建环境相似度索引，用于快速查找相似环境样本"""
        self.similarity_index = {}

        for agent_id, traces in self.all_traces.items():
            for trace in traces:
                if not trace or 'decision_trace' not in trace:
                    continue

                environment = trace.get('decision_trace', {}).get('perception', {}).get('environment', {})

                # 环境特征向量：(失业率区间, 税率区间, 价格区间, 就业状态)
                env_key = self._get_environment_key(environment, trace.get('decision_trace', {}))

                if env_key not in self.similarity_index:
                    self.similarity_index[env_key] = []

                self.similarity_index[env_key].append({
                    'agent_id': agent_id,
                    'timestep': trace.get('timestep'),
                    'data': trace
                })

    def _get_environment_key(self, environment: Dict, decision_trace: Dict) -> str:
        """
        获取环境特征键

        将连续的环境变量分组到离散的"相似环境"桶中
        """
        unemployment_rate = environment.get('unemployment_rate', 0)
        tax_rate = environment.get('tax_rate', 0.15)
        price = environment.get('price', 1.0)
        employed = decision_trace.get('perception', {}).get('self_state', {}).get('employed', True)

        # 分组策略
        unemployment_bucket = self._bucket_unemployment(unemployment_rate)
        tax_bucket = self._bucket_tax(tax_rate)
        price_bucket = self._bucket_price(price)
        employment_status = "employed" if employed else "unemployed"

        return f"{unemployment_bucket}_{tax_bucket}_{price_bucket}_{employment_status}"

    @staticmethod
    def _bucket_unemployment(rate: float) -> str:
        """失业率分组"""
        if rate < 0.02:
            return "low_unemployment"
        elif rate < 0.05:
            return "normal_unemployment"
        elif rate < 0.10:
            return "high_unemployment"
        else:
            return "severe_unemployment"

    @staticmethod
    def _bucket_tax(rate: float) -> str:
        """税率分组"""
        if rate < 0.10:
            return "low_tax"
        elif rate < 0.15:
            return "normal_tax"
        elif rate < 0.20:
            return "high_tax"
        else:
            return "severe_tax"

    @staticmethod
    def _bucket_price(price: float) -> str:
        """价格分组"""
        if price < 0.90:
            return "low_price"
        elif price < 1.05:
            return "normal_price"
        elif price < 1.15:
            return "high_price"
        else:
            return "severe_price"

    def get_peer_stats(self, env_key: str, metric_name: str) -> tuple:
        """
        获取相似环境下该指标的平均值和标准差

        Returns:
            (avg, std) 或 (None, None) 如果没有足够样本
        """
        if env_key not in self.similarity_index:
            return None, None

        samples = self.similarity_index[env_key]
        if len(samples) < 3:  # 需要至少3个样本
            return None, None

        # 从每个样本中提取指标值
        values = []
        for sample in samples:
            trace = sample['data']
            value = self._extract_metric(trace, metric_name)
            if value is not None:
                values.append(value)

        if not values or len(values) < 2:
            return None, None

        return float(np.mean(values)), float(np.std(values))

    @staticmethod
    def _extract_metric(trace: Dict, metric_name: str) -> Optional[float]:
        """从trace中提取指标值"""
        dt = trace.get('decision_trace', {})

        # 映射指标名称到trace中的位置
        metric_map = {
            'labor_hours': lambda: dt.get('action', {}).get('labor'),
            'consumption': lambda: dt.get('action', {}).get('consumption'),
            'consumption_income_ratio': lambda: (
                dt.get('action', {}).get('consumption', 0) /
                (dt.get('perception', {}).get('self_state', {}).get('income', 1) + 0.001)
            ),
            'wealth_income_ratio': lambda: (
                dt.get('perception', {}).get('self_state', {}).get('wealth', 0) /
                (dt.get('perception', {}).get('self_state', {}).get('income', 1) + 0.001)
            ),
            'skill_level': lambda: dt.get('perception', {}).get('self_state', {}).get('skill'),
            'stress_index': lambda: trace.get('stress_index', {}).get('value'),
        }

        if metric_name in metric_map:
            try:
                value = metric_map[metric_name]()
                return float(value) if value is not None else None
            except:
                return None

        return None

    def validate(self, agent_id: str, timestep: int, trace: Dict[str, Any]) -> Dict[str, Any]:
        """
        校验单个agent的决策

        Args:
            agent_id: agent ID
            timestep: 时间步
            trace: 完整的决策追踪数据

        Returns:
            decision_validation 数据结构
        """
        if not trace or 'decision_trace' not in trace:
            return self._empty_validation()

        dt = trace['decision_trace']
        environment = dt.get('perception', {}).get('environment', {})

        # 获取环境特征键
        env_key = self._get_environment_key(environment, dt)

        # 收集校验信号
        signals = []

        # 信号1: 劳动强度
        labor_signal = self._validate_labor_intensity(env_key, dt)
        if labor_signal:
            signals.append(labor_signal)

        # 信号2: 消费比率
        consumption_signal = self._validate_consumption_ratio(env_key, dt)
        if consumption_signal:
            signals.append(consumption_signal)

        # 信号3: 财富缓冲
        wealth_signal = self._validate_wealth_buffer(env_key, dt)
        if wealth_signal:
            signals.append(wealth_signal)

        # 信号4: 技能-结果匹配
        skill_signal = self._validate_skill_outcome(env_key, dt)
        if skill_signal:
            signals.append(skill_signal)

        # 计算整体状态
        overall_status = self._compute_overall_status(signals)

        # 生成总结
        summary = self._generate_summary(signals, dt, environment)

        return {
            'overall_status': overall_status,
            'signals': [self._signal_to_dict(s) for s in signals],
            'summary': summary,
            'environment_context': {
                'unemployment_rate': environment.get('unemployment_rate'),
                'tax_rate': environment.get('tax_rate'),
                'price': environment.get('price'),
                'employed': dt.get('perception', {}).get('self_state', {}).get('employed'),
            }
        }

    def _validate_labor_intensity(self, env_key: str, dt: Dict) -> Optional[ValidationSignal]:
        """校验劳动强度"""
        agent_value = dt.get('action', {}).get('labor', 80)
        peer_avg, peer_std = self.get_peer_stats(env_key, 'labor_hours')

        if peer_avg is None:
            return None

        z_score = (agent_value - peer_avg) / (peer_std + 0.01)

        if abs(z_score) < 1.0:
            interpretation = "劳动投入处于该环境下的常见水平"
        elif z_score > 1.5:
            interpretation = "劳动投入显著高于同类环境下平均水平，可能反映较高的风险规避或收入压力"
        elif z_score > 1.0:
            interpretation = "劳动投入高于同类环境下平均水平"
        elif z_score < -1.5:
            interpretation = "劳动投入显著低于同类环境下平均水平，可能反映较高的风险承受或充足的财富缓冲"
        else:
            interpretation = "劳动投入低于同类环境下平均水平"

        return ValidationSignal(
            type='labor_intensity',
            metric='labor_hours',
            agent_value=float(agent_value),
            peer_avg=float(peer_avg),
            peer_std=float(peer_std),
            z_score=float(z_score),
            interpretation=interpretation
        )

    def _validate_consumption_ratio(self, env_key: str, dt: Dict) -> Optional[ValidationSignal]:
        """校验消费比率"""
        income = dt.get('perception', {}).get('self_state', {}).get('income', 1)
        consumption = dt.get('action', {}).get('consumption', 0)
        agent_value = consumption / (income + 0.001)

        peer_avg, peer_std = self.get_peer_stats(env_key, 'consumption_income_ratio')

        if peer_avg is None:
            return None

        z_score = (agent_value - peer_avg) / (peer_std + 0.01)

        if abs(z_score) < 1.0:
            interpretation = "消费率处于该环境下的常见水平"
        elif z_score > 1.5:
            interpretation = "消费率显著高于同类环境下平均水平，可能反映较强的消费倾向"
        elif z_score > 1.0:
            interpretation = "消费率高于同类环境下平均水平"
        elif z_score < -1.5:
            interpretation = "消费率显著低于同类环境下平均水平，可能反映较强的储蓄和保守倾向"
        else:
            interpretation = "消费率低于同类环境下平均水平"

        return ValidationSignal(
            type='consumption_ratio',
            metric='consumption_income_ratio',
            agent_value=float(agent_value),
            peer_avg=float(peer_avg),
            peer_std=float(peer_std),
            z_score=float(z_score),
            interpretation=interpretation
        )

    def _validate_wealth_buffer(self, env_key: str, dt: Dict) -> Optional[ValidationSignal]:
        """校验财富缓冲"""
        wealth = dt.get('perception', {}).get('self_state', {}).get('wealth', 0)
        income = dt.get('perception', {}).get('self_state', {}).get('income', 1)
        agent_value = wealth / (income + 0.001)

        peer_avg, peer_std = self.get_peer_stats(env_key, 'wealth_income_ratio')

        if peer_avg is None:
            return None

        z_score = (agent_value - peer_avg) / (peer_std + 0.01)

        if agent_value < 2.0:
            risk_level = "较低"
        elif agent_value < 5.0:
            risk_level = "适度"
        else:
            risk_level = "较高"

        if abs(z_score) < 1.0:
            interpretation = f"财富缓冲处于该环境下的常见水平（{risk_level}风险缓冲）"
        elif z_score > 1.5:
            interpretation = f"财富缓冲显著高于同类环境，风险防护能力强"
        elif z_score < -1.5:
            interpretation = f"财富缓冲显著低于同类环境，可能增加经济脆弱性"
        else:
            interpretation = f"财富缓冲与同类环境有差异（{risk_level}风险缓冲）"

        return ValidationSignal(
            type='wealth_buffer',
            metric='wealth_income_ratio',
            agent_value=float(agent_value),
            peer_avg=float(peer_avg),
            peer_std=float(peer_std),
            z_score=float(z_score),
            interpretation=interpretation
        )

    def _validate_skill_outcome(self, env_key: str, dt: Dict) -> Optional[ValidationSignal]:
        """校验技能与结果的匹配"""
        skill = dt.get('perception', {}).get('self_state', {}).get('skill', 1.5)
        income = dt.get('perception', {}).get('self_state', {}).get('income', 100)
        stress = dt.get('perception', {}).get('environment', {}).get('unemployment_rate', 0.03)

        # 预期收入 = 基础收入（100）+ 技能溢价 + 环境调整
        expected_income = 100 + skill * 20 - stress * 30
        agent_value = income / (expected_income + 0.001)

        # 这里peer_avg和peer_std的计算比较复杂，简化处理
        peer_avg = 1.0
        peer_std = 0.15

        z_score = (agent_value - peer_avg) / (peer_std + 0.01)

        if abs(z_score) < 1.0:
            interpretation = "收入与技能水平相匹配"
        elif z_score > 1.5:
            interpretation = "收入高于技能预期，可能反映额外优势或幸运"
        elif z_score < -1.5:
            interpretation = "收入低于技能预期，可能需要关注"
        else:
            interpretation = "收入与技能预期有差异"

        return ValidationSignal(
            type='skill_outcome',
            metric='income_skill_ratio',
            agent_value=float(agent_value),
            peer_avg=float(peer_avg),
            peer_std=float(peer_std),
            z_score=float(z_score),
            interpretation=interpretation
        )

    def _compute_overall_status(self, signals: List[ValidationSignal]) -> str:
        """
        计算整体状态

        基于z-score的分布：
        - normal: 大多数信号 |z| < 1.5
        - attention: 有1-2个信号 |z| >= 1.5
        - outlier: 有3个以上信号 |z| >= 1.5，或有|z| >= 2.5的信号
        """
        if not signals:
            return "normal"

        outlier_count = sum(1 for s in signals if abs(s.z_score) >= 1.5)
        severe_count = sum(1 for s in signals if abs(s.z_score) >= 2.5)

        if severe_count > 0:
            return "outlier"
        elif outlier_count >= 2:
            return "outlier"
        elif outlier_count >= 1:
            return "attention"
        else:
            return "normal"

    def _generate_summary(self, signals: List[ValidationSignal], dt: Dict, environment: Dict) -> str:
        """生成一句话总结"""
        if not signals:
            return "该决策处于模型常见行为范围内。"

        # 找出最显著的信号
        strongest_signals = sorted(signals, key=lambda s: abs(s.z_score), reverse=True)[:2]

        # 提取决策风格（从decision_style或从signals推断）
        decision_style = dt.get('decision_style', 'balanced')

        # 提取关键环境因素
        unemployment = environment.get('unemployment_rate', 0)
        price = environment.get('price', 1.0)

        env_desc_parts = []
        if unemployment > 0.05:
            env_desc_parts.append("高失业率")
        if price > 1.05:
            env_desc_parts.append("物价上升")
        elif price < 0.95:
            env_desc_parts.append("物价下降")

        env_desc = "、".join(env_desc_parts) if env_desc_parts else "相对稳定的环境"

        # 组织总结句子
        signal_descriptions = []
        for signal in strongest_signals:
            if signal.z_score > 1.5:
                signal_descriptions.append(f"显著提高了{self._get_signal_name(signal.type)}")
            elif signal.z_score < -1.5:
                signal_descriptions.append(f"显著降低了{self._get_signal_name(signal.type)}")

        if signal_descriptions:
            action_part = "、".join(signal_descriptions)
            return f"在{env_desc}下，该agent{action_part}，表现出{decision_style}型应对模式。"
        else:
            return f"在{env_desc}下，该agent的行为整体符合{decision_style}型应对特征。"

    @staticmethod
    def _get_signal_name(signal_type: str) -> str:
        """获取信号的中文名称"""
        mapping = {
            'labor_intensity': '劳动投入',
            'consumption_ratio': '消费水平',
            'wealth_buffer': '财富缓冲',
            'skill_outcome': '收入',
        }
        return mapping.get(signal_type, signal_type)

    @staticmethod
    def _signal_to_dict(signal: ValidationSignal) -> Dict[str, Any]:
        """将ValidationSignal转换为字典"""
        return {
            'type': signal.type,
            'metric': signal.metric,
            'agent_value': signal.agent_value,
            'peer_avg': signal.peer_avg,
            'peer_std': signal.peer_std,
            'z_score': signal.z_score,
            'interpretation': signal.interpretation,
        }

    @staticmethod
    def _empty_validation() -> Dict[str, Any]:
        """返回空校验结果"""
        return {
            'overall_status': 'normal',
            'signals': [],
            'summary': '无法进行校验。',
            'environment_context': {}
        }
