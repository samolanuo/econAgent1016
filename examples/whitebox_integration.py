"""
Whitebox Visualization Integration Example

Demonstrates how to integrate the whitebox visualization module with the existing
econagent simulation system. This example shows:
1. How to use AgentWhiteboxRecorder during simulation
2. How to record before/after states for each step
3. How to export whitebox data for visualization

Usage:
    python whitebox_integration.py

The generated data can be viewed in the frontend dashboard's "白盒可视化" tab.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import json
import random
from datetime import datetime
from typing import Dict, Any, List

from econagent_simulation.agents import AgentBridge
from econagent_simulation.whitebox import AgentWhiteboxRecorder, AgentExplanationEngine


def load_agent_profiles(n_agents=30) -> Dict[str, Dict[str, Any]]:
    """Load or generate agent profiles"""
    names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Henry",
             "Iris", "Jack", "Kate", "Leo", "Mary", "Nathan", "Olivia", "Peter",
             "Quinn", "Rachel", "Sam", "Tina", "Uma", "Victor", "Wendy", "Xavier",
             "Yara", "Zack", "Anna", "Ben", "Cara", "David"]

    cities = ["Beijing", "Shanghai", "Guangzhou", "Shenzhen", "Chengdu",
              "Hangzhou", "Wuhan", "Xi'an", "Nanjing", "Tianjin"]

    jobs = ["Engineer", "Teacher", "Doctor", "Worker", "Manager",
            "Clerk", "Driver", "Chef", "Artist", "Scientist"]

    profiles = {}
    for i in range(n_agents):
        # 技能范围 0.8-2.0
        skill = random.uniform(0.8, 2.0)
        # 预期收入 = 技能 × 基础劳动时间
        expected_income = skill * 80
        # 初始财富 = 预期收入 × 财富收入比（3-5）
        target_wealth_income_ratio = random.uniform(3.0, 5.0)
        initial_wealth = expected_income * target_wealth_income_ratio
        # 消费偏好 0.7-1.3
        consumption_preference = random.uniform(0.7, 1.3)

        profiles[str(i)] = {
            "name": names[i % len(names)],
            "age": random.randint(22, 55),
            "city": random.choice(cities),
            "job": random.choice(jobs),
            "skill": skill,
            "wealth": initial_wealth,
            "income": expected_income,  # 新增：初始收入
            "consumption_preference": consumption_preference  # 新增：消费偏好
        }

    return profiles


def simulate_economic_environment(timestep: int, previous_state: Dict = None) -> Dict[str, Any]:
    """Simulate economic environment dynamics"""
    if previous_state is None:
        return {
            "price": 1.0,
            "unemployment_rate": 0.05,
            "interest_rate": 0.03,
            "inflation": 0.02
        }

    price = previous_state["price"]
    price_change = random.gauss(0, 0.02)
    new_price = max(0.5, min(2.0, price * (1 + price_change)))

    unemployment = previous_state["unemployment_rate"]
    unemployment_change = random.gauss(0, 0.01)
    new_unemployment = max(0.02, min(0.15, unemployment + unemployment_change))

    inflation = previous_state["inflation"]
    target_inflation = 0.02
    interest_rate = 0.01 + target_inflation + 0.5 * (inflation - target_inflation)
    interest_rate = max(0.0, min(0.10, interest_rate))

    return {
        "price": new_price,
        "unemployment_rate": new_unemployment,
        "interest_rate": interest_rate,
        "inflation": (new_price - price) / price if price > 0 else 0.0
    }


class WhiteboxEnabledSimulation:
    """
    Simulation runner with whitebox visualization support.

    This class demonstrates how to integrate whitebox recording into the
    simulation loop, capturing agent states before and after each step.
    """

    def __init__(self, n_agents: int = 30, decision_engine: str = "rule"):
        """
        Initialize simulation with whitebox support.

        Args:
            n_agents: Number of agents in the simulation
            decision_engine: Decision engine type ('rule' or 'llm')
        """
        self.n_agents = n_agents
        self.decision_engine = decision_engine

        # Initialize whitebox components
        self.whitebox_recorder = AgentWhiteboxRecorder()
        self.explanation_engine = AgentExplanationEngine(language='zh')

        # Initialize agent bridge
        self.bridge = AgentBridge(config={
            "decision_engine": decision_engine,
            "enable_memory": True,
            "enable_personality": True,
            "engine_config": {
                "consumption_model": "CATS",
                "beta": 0.5,
                "gamma": 0.3,
                "h": 0.2
            }
        })

        # Create agents
        self.agent_ids = self.bridge.create_agents(n_agents=n_agents)

        # Load profiles
        self.profiles = load_agent_profiles(n_agents)
        self.bridge.reset_agents(self.profiles)

        # Environment state
        self.env_state = None
        self.current_timestep = 0

        # History for export
        self.history = []

    def _get_agent_state_for_whitebox(self, agent_id: str) -> Dict[str, Any]:
        """
        Extract agent state in whitebox-compatible format.

        Args:
            agent_id: Agent identifier

        Returns:
            Dict containing agent state for whitebox recording
        """
        agent = self.bridge.get_agent(agent_id)
        state = agent.get_state()
        profile = self.profiles.get(agent_id, {})

        return {
            'skill': state.get('skill', profile.get('skill', 1.0)),
            'income': state.get('income', 0),
            'employed': state.get('employed', True),
            'inventory': {'Coin': state.get('wealth', profile.get('wealth', 0))},
            'consumption': {'Coin': state.get('consumption', 0)},
            'PeriodicBracketTax-tax_paid': state.get('tax_paid', 0),
            'PeriodicBracketTax-lump_sum': state.get('lump_sum', 0),
            'labor': state.get('labor', 0),
            'name': profile.get('name', ''),
            'age': profile.get('age', 30),
            'city': profile.get('city', ''),
            'job': profile.get('job', '')
        }

    def _record_before_step(self):
        """
        Record all agents' states BEFORE the step.
        Call this at the beginning of each simulation step.
        """
        for agent_id in self.agent_ids:
            internal_id = f"p{agent_id}"
            state = self._get_agent_state_for_whitebox(agent_id)

            # Create environment info for whitebox
            env_info = {
                'price': self.env_state.get('price', 1.0) if self.env_state else 1.0,
                'interest_rate': self.env_state.get('interest_rate', 0.03) if self.env_state else 0.03,
                'unemployment_rate': self.env_state.get('unemployment_rate', 0.05) if self.env_state else 0.05,
                'total_agents': self.n_agents,
                'employed_agents': int(self.n_agents * (1 - (self.env_state.get('unemployment_rate', 0.05) if self.env_state else 0.05)))
            }

            # Record before state
            self.whitebox_recorder.record_before_step(
                internal_id,
                state,
                env_info,
                self.current_timestep
            )

    def _record_after_step(self, actions: Dict[str, Any]):
        """
        Record all agents' states AFTER the step.
        Call this after state updates are complete.

        Args:
            actions: Dict of agent actions {agent_id: action}
        """
        # Create environment info for whitebox
        env_info = {
            'price': self.env_state.get('price', 1.0) if self.env_state else 1.0,
            'interest_rate': self.env_state.get('interest_rate', 0.03) if self.env_state else 0.03,
            'unemployment_rate': self.env_state.get('unemployment_rate', 0.05) if self.env_state else 0.05,
            'total_agents': self.n_agents,
            'employed_agents': int(self.n_agents * (1 - (self.env_state.get('unemployment_rate', 0.05) if self.env_state else 0.05)))
        }

        for agent_id in self.agent_ids:
            internal_id = f"p{agent_id}"
            state = self._get_agent_state_for_whitebox(agent_id)
            action = actions.get(agent_id, {"labor": 0, "consumption_rate": 0})

            # Record after state with action (参数顺序: agent_id, agent_data, world, t, action)
            self.whitebox_recorder.record_after_step(
                internal_id,
                state,
                env_info,
                self.current_timestep,
                action
            )

    def step(self):
        """
        Execute a single simulation step with whitebox recording.

        This demonstrates the correct order of operations:
        1. Record before states
        2. Update environment
        3. Get agent actions
        4. Update agent states
        5. Record after states
        """
        # 1. Record states BEFORE the step
        self._record_before_step()

        # 2. Update environment
        self.env_state = simulate_economic_environment(
            self.current_timestep,
            self.env_state
        )

        # 3. Prepare observations and get actions
        observations = {}
        for agent_id in self.agent_ids:
            observations[agent_id] = {
                "timestep": self.current_timestep,
                **self.env_state
            }

        actions = self.bridge.get_actions(observations)

        # 4. Update agent states
        self._update_agent_states(actions)

        # 5. Record states AFTER the step
        self._record_after_step(actions)

        # 6. Store in history
        self._store_history()

        # 7. Increment timestep
        self.current_timestep += 1

        return self.env_state

    def _update_agent_states(self, actions: Dict[str, Any]):
        """
        Update agent states based on actions and environment

        使用混合消费模型：
        消费 = 收入×收入消费率 + 财富×财富消费率
        """
        new_states = {}

        for agent_id in self.agent_ids:
            agent = self.bridge.get_agent(agent_id)
            state = agent.get_state()
            action = actions.get(agent_id, {"labor": 0, "consumption_rate": 0})

            # Calculate income
            income = action["labor"] * state["skill"]

            # Tax calculation (simplified)
            tax_rate = 0.15
            tax = income * tax_rate

            # Calculate consumption using mixed model (改进版)
            # 优先使用混合消费率，向后兼容旧模型
            income_consumption_rate = action.get("income_consumption_rate", 0.7)
            wealth_consumption_rate = action.get("wealth_consumption_rate", 0.02)

            # 混合消费 = 收入消费 + 财富消费
            income_based_consumption = income * income_consumption_rate
            wealth_based_consumption = state["wealth"] * wealth_consumption_rate
            consumption = income_based_consumption + wealth_based_consumption

            # 消费平滑约束：消费不能超过 (收入 + 财富×15%)
            max_consumption = income + state["wealth"] * 0.15
            consumption = min(consumption, max_consumption)

            # Update wealth
            new_wealth = state["wealth"] + income - consumption - tax
            new_wealth = max(0, new_wealth)

            # Skill growth (Learning by Doing)
            new_skill = self._calculate_skill_growth(state["skill"], action["labor"])

            # Employment status
            employed = action["labor"] > 0

            new_states[agent_id] = {
                "wealth": new_wealth,
                "income": income,
                "consumption": consumption,
                "labor": action["labor"],
                "consumption_rate": action["consumption_rate"],
                "tax_paid": tax,
                "skill": new_skill,
                "employed": employed,
                "consumption_preference": state.get("consumption_preference", 1.0)
            }

        self.bridge.update_states(new_states)

    def _calculate_skill_growth(self, current_skill: float, hours_worked: float) -> float:
        """
        计算技能成长（Learning by Doing）

        推理逻辑：
        1. 基础技能增长率：每小时劳动增加 0.0001 技能点
        2. 边际递减：技能越高，增长越慢
           - skill < 1.3 (L1)：增长系数 = 1.0
           - skill 1.3-1.6 (L2)：增长系数 = 0.7
           - skill >= 1.6 (L3)：增长系数 = 0.4
        3. 技能上限：3.0
        4. 失业时技能下降：-2%
        """
        max_skill = 3.0
        base_gain_rate = 0.0001  # 每小时基础增长

        if hours_worked <= 0:
            # 失业时技能下降 2%
            new_skill = current_skill * 0.98
            return max(0.5, new_skill)  # 最低技能为0.5

        # 边际递减系数
        if current_skill < 1.3:
            diminishing_factor = 1.0
        elif current_skill < 1.6:
            diminishing_factor = 0.7
        else:
            diminishing_factor = 0.4

        # 计算技能增长
        skill_gain = hours_worked * base_gain_rate * diminishing_factor

        # 添加小幅随机波动（±20%）
        skill_gain *= (1 + random.uniform(-0.2, 0.2))

        # 更新技能（不超过上限）
        new_skill = min(max_skill, current_skill + skill_gain)

        return new_skill

    def _store_history(self):
        """Store current state in history for export"""
        step_data = {
            'timestep': self.current_timestep,
            'environment': self.env_state.copy(),
            'agents': []
        }

        for agent_id in self.agent_ids:
            agent = self.bridge.get_agent(agent_id)
            state = agent.get_state()
            profile = self.profiles.get(agent_id, {})

            step_data['agents'].append({
                'id': agent_id,
                'name': profile.get('name', ''),
                **state
            })

        self.history.append(step_data)

    def run(self, n_steps: int = 12):
        """
        Run simulation for n_steps with whitebox recording.

        Args:
            n_steps: Number of simulation steps (months)
        """
        print("=" * 80)
        print(f"Running Whitebox-Enabled Simulation")
        print(f"  Agents: {self.n_agents}")
        print(f"  Steps: {n_steps}")
        print(f"  Decision Engine: {self.decision_engine}")
        print("=" * 80)

        for step in range(n_steps):
            env = self.step()

            if (step + 1) % 3 == 0:
                analytics = self.bridge.get_analytics()
                print(f"Step {step + 1:2d}: "
                      f"Avg Wealth={analytics['average_wealth']:7.2f}, "
                      f"Price={env['price']:.3f}, "
                      f"Unemployment={env['unemployment_rate']:.2%}")

        print("=" * 80)
        print("Simulation complete!")

    def export_whitebox_data(self, output_path: str = None):
        """
        Export whitebox data to JSON file.

        Args:
            output_path: Path for output file. If None, uses default.
        """
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"outputs/whitebox_data_{timestamp}.json"

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Build complete whitebox data for all agents
        export_data = {
            'metadata': {
                'n_agents': self.n_agents,
                'n_steps': self.current_timestep,
                'decision_engine': self.decision_engine,
                'export_time': datetime.now().isoformat()
            },
            'agents': {}
        }

        for agent_id in self.agent_ids:
            internal_id = f"p{agent_id}"
            trajectory = []

            for t in range(self.current_timestep):
                whitebox = self.whitebox_recorder.build_whitebox(
                    internal_id, t, self.explanation_engine
                )
                if 'error' not in whitebox:
                    whitebox['agent_id'] = agent_id
                    trajectory.append(whitebox)

            export_data['agents'][agent_id] = {
                'profile': self.profiles.get(agent_id, {}),
                'trajectory': trajectory
            }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)

        print(f"Whitebox data exported to: {output_path}")
        return output_path

    def get_whitebox_summary(self, step: int = None) -> Dict[str, Any]:
        """
        Get whitebox summary for a specific step or the latest step.

        Args:
            step: Step number. If None, uses latest.

        Returns:
            Dict containing summary statistics
        """
        if step is None:
            step = self.current_timestep - 1

        summaries = []
        career_distribution = {'L1': 0, 'L2': 0, 'L3': 0}
        validity_stats = {'valid': 0, 'warnings': 0, 'errors': 0}

        for agent_id in self.agent_ids:
            internal_id = f"p{agent_id}"
            whitebox = self.whitebox_recorder.build_whitebox(
                internal_id, step, self.explanation_engine
            )

            if 'error' not in whitebox:
                # Collect statistics
                validity = whitebox.get('validity_check', {})
                if validity.get('is_valid', True):
                    validity_stats['valid'] += 1
                validity_stats['warnings'] += validity.get('warnings_count', 0)
                validity_stats['errors'] += validity.get('errors_count', 0)

                growth = whitebox.get('growth', {})
                career = growth.get('career_after', 'L1')
                career_distribution[career] += 1

                summaries.append({
                    'agent_id': agent_id,
                    'skill': whitebox.get('state_after', {}).get('skill', 1.0),
                    'career': career,
                    'wealth': whitebox.get('state_after', {}).get('wealth', 0)
                })

        return {
            'step': step,
            'total_agents': len(summaries),
            'career_distribution': career_distribution,
            'validity_stats': validity_stats,
            'agents': summaries
        }


def main():
    """Main entry point demonstrating whitebox integration"""

    # Create simulation with whitebox support
    sim = WhiteboxEnabledSimulation(
        n_agents=10,
        decision_engine="rule"
    )

    # Run simulation
    sim.run(n_steps=12)

    # Export whitebox data
    output_path = sim.export_whitebox_data()

    # Display summary
    summary = sim.get_whitebox_summary()
    print("\n" + "=" * 80)
    print("Whitebox Summary (Final Step)")
    print("=" * 80)
    print(f"Total Agents: {summary['total_agents']}")
    print(f"Career Distribution: {summary['career_distribution']}")
    print(f"Validity Stats: {summary['validity_stats']}")
    print("=" * 80)

    print("\nIntegration example completed!")
    print(f"\nWhitebox data has been exported to: {output_path}")
    print("\nTo view in the dashboard:")
    print("  1. Start the backend: python -m econagent_simulation.visualization.backend.app")
    print("  2. Start the frontend: cd econagent_simulation/visualization/dashboard && npm start")
    print("  3. Navigate to 'Agent White Box Visualization' in the sidebar")


if __name__ == "__main__":
    main()
