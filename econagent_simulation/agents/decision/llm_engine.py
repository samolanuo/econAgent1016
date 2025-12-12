"""
LLM-based Decision Engine

Uses Large Language Models to generate agent decisions.
"""

import json
from typing import Dict, Any, List
from .base_engine import BaseDecisionEngine


class LLMEngine(BaseDecisionEngine):
    """
    LLM-based decision engine
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize LLM engine

        Args:
            config: Configuration with keys:
                - model: LLM model name (default: "gpt-4")
                - temperature: Sampling temperature (default: 0.7)
                - max_tokens: Max response tokens (default: 200)
                - api_caller: Function to call LLM API
        """
        super().__init__(config)
        self.model = self.config.get("model", "gpt-4")
        self.temperature = self.config.get("temperature", 0.7)
        self.max_tokens = self.config.get("max_tokens", 200)
        self.api_caller = self.config.get("api_caller", None)

        if not self.api_caller:
            raise ValueError("LLMEngine requires 'api_caller' in config")

    def decide(self,
               agent_state: Dict[str, Any],
               observation: Dict[str, Any],
               **kwargs) -> Dict[str, Any]:
        """
        Generate decision using LLM

        Args:
            agent_state: Current agent state
            observation: Environment observation
            **kwargs: Additional context (memories, personality)

        Returns:
            action: Action dictionary
        """
        # Build prompt
        prompt = self._build_prompt(agent_state, observation, kwargs)

        # Call LLM
        try:
            response = self.api_caller(
                prompt=prompt,
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            # Parse response
            action = self._parse_response(response)

        except Exception as e:
            # Fallback to default action
            print(f"LLM decision failed: {e}, using default action")
            action = {
                "labor": 80.0,
                "consumption_rate": 0.5
            }

        return self._validate_action(action)

    def _build_prompt(self,
                      agent_state: Dict[str, Any],
                      observation: Dict[str, Any],
                      context: Dict[str, Any]) -> str:
        """
        Build prompt for LLM

        Args:
            agent_state: Agent state
            observation: Environment observation
            context: Additional context (memories, personality)

        Returns:
            prompt: Formatted prompt string
        """
        # Extract data
        name = agent_state.get("name", "Agent")
        age = agent_state.get("age", 30)
        city = agent_state.get("city", "City")
        job = agent_state.get("job", "Unemployed")
        skill = agent_state.get("skill", 1.0)
        wealth = agent_state.get("wealth", 0.0)
        income = agent_state.get("income", 0.0)
        consumption = agent_state.get("consumption", 0.0)
        labor = agent_state.get("labor", 0.0)

        price = observation.get("price", 1.0)
        interest_rate = observation.get("interest_rate", 0.03)
        unemployment_rate = observation.get("unemployment_rate", 0.05)
        timestep = observation.get("timestep", 0)

        # Get memories
        memories = context.get("memories", [])
        memory_text = ""
        if memories:
            memory_text = "\n【历史回顾】\n"
            for mem in memories[-3:]:  # Last 3 memories
                memory_text += f"- 第{mem.get('timestep', 0)}月: "
                memory_text += f"工作{mem.get('action', {}).get('labor', 0):.0f}小时, "
                memory_text += f"消费率{mem.get('action', {}).get('consumption_rate', 0):.2f}\n"

        # Build prompt
        prompt = f"""你是{name},年龄{age},居住在{city},职业是{job}。

【当前个人状态】
- 技能水平: {skill:.2f}
- 财富: {wealth:.2f}元
- 上月收入: {income:.2f}元
- 上月消费: {consumption:.2f}元
- 上月工作: {labor:.0f}小时

【当前经济环境】
- 当前时间: 第{timestep}月
- 产品价格: {price:.2f}
- 利率: {interest_rate:.2%}
- 失业率: {unemployment_rate:.2%}
{memory_text}
请根据以上信息,决定本月的:
1. 工作小时数 (0-168小时,168=7天×24小时)
2. 消费率 (0-1之间,表示消费财富的比例)

请以JSON格式回复,格式如下:
{{"labor": 工作小时数, "consumption_rate": 消费率}}

只返回JSON,不要其他解释。"""

        return prompt

    def _parse_response(self, response: str) -> Dict[str, Any]:
        """
        Parse LLM response

        Args:
            response: LLM response string

        Returns:
            action: Parsed action dictionary
        """
        try:
            # Try to find JSON in response
            start = response.find("{")
            end = response.rfind("}") + 1

            if start >= 0 and end > start:
                json_str = response[start:end]
                action = json.loads(json_str)

                # Ensure required keys
                if "labor" in action and "consumption_rate" in action:
                    return {
                        "labor": float(action["labor"]),
                        "consumption_rate": float(action["consumption_rate"])
                    }

        except (json.JSONDecodeError, ValueError, KeyError) as e:
            print(f"Failed to parse LLM response: {e}")

        # Default fallback
        return {
            "labor": 80.0,
            "consumption_rate": 0.5
        }
