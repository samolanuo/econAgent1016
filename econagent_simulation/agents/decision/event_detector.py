"""
Event Detector

Identifies significant events in agent trajectories that warrant
special attention in decision reasoning traces.

事件类型:
- unemployment: 失业事件
- re_employment: 重新就业
- promotion: 晋升
- price_shock: 价格冲击
- policy_change: 政策变化
- wealth_crisis: 财富危机
- wealth_milestone: 财富里程碑
"""

from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class EventDetector:
    """
    检测Agent决策过程中的关键事件

    事件检测逻辑基于:
    1. 状态变化阈值
    2. 环境变化幅度
    3. 多时间步模式识别
    """

    # 事件检测阈值
    THRESHOLDS = {
        'price_shock': 0.05,  # 价格变化超过5%
        'unemployment_shock': 0.03,  # 失业率变化超过3%
        'interest_shock': 0.01,  # 利率变化超过1%
        'wealth_crisis': 500,  # 财富低于阈值
        'wealth_milestone': [1000, 5000, 10000],  # 财富里程碑
        'skill_promotion': 0.1,  # 技能大幅增长（从边界晋升）
    }

    # 职业等级阈值
    CAREER_THRESHOLDS = {
        'L1': (0.0, 1.3),
        'L2': (1.3, 1.6),
        'L3': (1.6, float('inf'))
    }

    def __init__(self):
        """Initialize EventDetector"""
        self.event_history: Dict[str, List[Dict[str, Any]]] = {}

    def detect_events(self,
                     agent_id: str,
                     timestep: int,
                     current_state: Dict[str, Any],
                     previous_state: Optional[Dict[str, Any]],
                     current_env: Dict[str, Any],
                     previous_env: Optional[Dict[str, Any]]) -> List[str]:
        """
        检测当前时间步发生的所有事件

        Args:
            agent_id: Agent identifier
            timestep: Time step number
            current_state: Current agent state
            previous_state: Previous agent state
            current_env: Current environment state
            previous_env: Previous environment state

        Returns:
            List of event types detected
        """
        events = []

        if previous_state is None or previous_env is None:
            # 第一个时间步，没有previous，返回normal
            return ["normal"]

        # 1. 检测失业/就业事件
        employment_event = self._detect_employment_events(current_state, previous_state)
        if employment_event:
            events.append(employment_event)

        # 2. 检测晋升事件
        if self._detect_promotion(current_state, previous_state):
            events.append("promotion")

        # 3. 检测价格冲击
        if self._detect_price_shock(current_env, previous_env):
            events.append("price_shock")

        # 4. 检测失业率冲击
        if self._detect_unemployment_shock(current_env, previous_env):
            events.append("unemployment_shock")

        # 5. 检测利率变化
        if self._detect_interest_rate_change(current_env, previous_env):
            events.append("interest_rate_change")

        # 6. 检测财富危机
        if self._detect_wealth_crisis(current_state):
            events.append("wealth_crisis")

        # 7. 检测财富里程碑
        milestone = self._detect_wealth_milestone(current_state, previous_state)
        if milestone:
            events.append(f"wealth_milestone_{milestone}")

        # 记录事件历史
        if agent_id not in self.event_history:
            self.event_history[agent_id] = []
        self.event_history[agent_id].append({
            "timestep": timestep,
            "events": events
        })

        # 如果没有检测到特殊事件，返回normal
        return events if events else ["normal"]

    def get_primary_event(self, events: List[str]) -> str:
        """
        从多个事件中选择最重要的事件作为主事件

        优先级:
        1. unemployment (失业最重要)
        2. re_employment (重新就业)
        3. promotion (晋升)
        4. wealth_crisis (财富危机)
        5. price_shock (价格冲击)
        6. unemployment_shock (失业率冲击)
        7. interest_rate_change (利率变化)
        8. wealth_milestone (财富里程碑)
        9. normal (正常)
        """
        priority_order = [
            "unemployment",
            "re_employment",
            "promotion",
            "wealth_crisis",
            "price_shock",
            "unemployment_shock",
            "interest_rate_change",
        ]

        for event_type in priority_order:
            if event_type in events:
                return event_type

        # 检查是否有财富里程碑
        for event in events:
            if event.startswith("wealth_milestone_"):
                return event

        return "normal"

    # ==================== 具体事件检测 ====================

    def _detect_employment_events(self,
                                  current_state: Dict[str, Any],
                                  previous_state: Dict[str, Any]) -> Optional[str]:
        """检测失业/就业变化"""
        current_employed = current_state.get("employed", True)
        previous_employed = previous_state.get("employed", True)

        if previous_employed and not current_employed:
            return "unemployment"
        elif not previous_employed and current_employed:
            return "re_employment"

        return None

    def _detect_promotion(self,
                         current_state: Dict[str, Any],
                         previous_state: Dict[str, Any]) -> bool:
        """检测晋升事件"""
        current_skill = current_state.get("skill", 1.0)
        previous_skill = previous_state.get("skill", 1.0)

        current_level = self._get_career_level(current_skill)
        previous_level = self._get_career_level(previous_skill)

        return current_level != previous_level and \
               self._career_level_to_number(current_level) > self._career_level_to_number(previous_level)

    def _detect_price_shock(self,
                           current_env: Dict[str, Any],
                           previous_env: Dict[str, Any]) -> bool:
        """检测价格冲击"""
        current_price = current_env.get("price", 1.0)
        previous_price = previous_env.get("price", 1.0)

        if previous_price <= 0:
            return False

        price_change_pct = abs(current_price - previous_price) / previous_price
        return price_change_pct > self.THRESHOLDS['price_shock']

    def _detect_unemployment_shock(self,
                                  current_env: Dict[str, Any],
                                  previous_env: Dict[str, Any]) -> bool:
        """检测失业率冲击"""
        current_unemployment = current_env.get("unemployment_rate", 0.05)
        previous_unemployment = previous_env.get("unemployment_rate", 0.05)

        unemployment_change = abs(current_unemployment - previous_unemployment)
        return unemployment_change > self.THRESHOLDS['unemployment_shock']

    def _detect_interest_rate_change(self,
                                    current_env: Dict[str, Any],
                                    previous_env: Dict[str, Any]) -> bool:
        """检测利率大幅变化"""
        current_interest = current_env.get("interest_rate", 0.03)
        previous_interest = previous_env.get("interest_rate", 0.03)

        interest_change = abs(current_interest - previous_interest)
        return interest_change > self.THRESHOLDS['interest_shock']

    def _detect_wealth_crisis(self, current_state: Dict[str, Any]) -> bool:
        """检测财富危机（财富低于阈值）"""
        wealth = current_state.get("wealth", 0)
        return wealth < self.THRESHOLDS['wealth_crisis']

    def _detect_wealth_milestone(self,
                                current_state: Dict[str, Any],
                                previous_state: Dict[str, Any]) -> Optional[int]:
        """检测财富里程碑（跨越重要阈值）"""
        current_wealth = current_state.get("wealth", 0)
        previous_wealth = previous_state.get("wealth", 0)

        for milestone in self.THRESHOLDS['wealth_milestone']:
            if previous_wealth < milestone <= current_wealth:
                return milestone

        return None

    # ==================== 辅助方法 ====================

    def _get_career_level(self, skill: float) -> str:
        """根据技能获取职业等级"""
        if skill >= 1.6:
            return "L3"
        elif skill >= 1.3:
            return "L2"
        return "L1"

    def _career_level_to_number(self, level: str) -> int:
        """将职业等级转换为数字"""
        mapping = {"L1": 1, "L2": 2, "L3": 3}
        return mapping.get(level, 0)

    def get_event_history(self, agent_id: str) -> List[Dict[str, Any]]:
        """获取agent的事件历史"""
        return self.event_history.get(agent_id, [])

    def get_events_by_type(self, agent_id: str, event_type: str) -> List[int]:
        """获取特定类型事件发生的时间步"""
        history = self.event_history.get(agent_id, [])
        timesteps = []
        for record in history:
            if event_type in record["events"]:
                timesteps.append(record["timestep"])
        return timesteps

    def describe_event(self, event_type: str) -> str:
        """获取事件的描述"""
        descriptions = {
            "normal": "正常决策周期",
            "unemployment": "失业事件",
            "re_employment": "重新就业",
            "promotion": "职业晋升",
            "price_shock": "价格冲击",
            "unemployment_shock": "失业率冲击",
            "interest_rate_change": "利率变化",
            "wealth_crisis": "财富危机",
            "wealth_milestone_1000": "财富突破1000",
            "wealth_milestone_5000": "财富突破5000",
            "wealth_milestone_10000": "财富突破10000",
        }
        return descriptions.get(event_type, event_type)

    def get_event_priority(self, event_type: str) -> int:
        """获取事件的优先级（数字越小优先级越高）"""
        priority_map = {
            "unemployment": 1,
            "re_employment": 2,
            "promotion": 3,
            "wealth_crisis": 4,
            "price_shock": 5,
            "unemployment_shock": 6,
            "interest_rate_change": 7,
            "wealth_milestone": 8,
            "normal": 9
        }
        # 处理财富里程碑
        if event_type.startswith("wealth_milestone_"):
            return priority_map["wealth_milestone"]
        return priority_map.get(event_type, 10)
