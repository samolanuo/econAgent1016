"""
Complete Integration Example

Demonstrates how to integrate the agent module with the existing econagent system.
This example simulates a complete economic scenario with 30 agents over 12 months.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import json
import random
from econagent_simulation.agents import AgentBridge


def load_agent_profiles(n_agents=30):
    """Load or generate agent profiles"""

    # Sample names, cities, jobs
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
        # 技能范围 0.8-2.0，劳动时间约 80h，预期收入 = skill * labor ≈ 64-160
        skill = random.uniform(0.8, 2.0)
        expected_income = skill * 80  # 基础劳动时间 80 小时

        # 初始财富 = 预期收入 × 目标财富收入比（3-5）
        # 这样可以确保初始状态接近经济均衡
        target_wealth_income_ratio = random.uniform(3.0, 5.0)
        initial_wealth = expected_income * target_wealth_income_ratio

        # 添加消费偏好差异：不同Agent有不同的消费倾向
        # consumption_preference: 0.7-1.3，影响消费率的个体差异
        consumption_preference = random.uniform(0.7, 1.3)

        profiles[str(i)] = {
            "name": names[i % len(names)],
            "age": random.randint(22, 55),
            "city": random.choice(cities),
            "job": random.choice(jobs),
            "skill": skill,
            "wealth": initial_wealth,
            "income": expected_income,  # 新增：初始收入，避免第一个月触发应急消费模式
            "consumption_preference": consumption_preference  # 消费偏好
        }

    return profiles


def simulate_economic_environment(timestep, previous_state=None):
    """Simulate economic environment dynamics"""

    if previous_state is None:
        return {
            "price": 1.0,
            "unemployment_rate": 0.05,
            "interest_rate": 0.03,
            "inflation": 0.02
        }

    # Price dynamics: random walk with mean reversion
    price = previous_state["price"]
    price_change = random.gauss(0, 0.02)
    new_price = max(0.5, min(2.0, price * (1 + price_change)))

    # Unemployment: random fluctuation
    unemployment = previous_state["unemployment_rate"]
    unemployment_change = random.gauss(0, 0.01)
    new_unemployment = max(0.02, min(0.15, unemployment + unemployment_change))

    # Interest rate: Taylor rule simulation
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


def update_agent_states(bridge, actions, env_state):
    """
    Update agent states based on actions and environment

    ======== 状态更新逻辑说明（适用于所有Agent，未来模拟需保持一致）========

    1. 【收入计算】income = labor × skill
    2. 【消费计算】（改进版混合模型）
       consumption = income × income_consumption_rate + wealth × wealth_consumption_rate
       - 收入消费：日常生活必需消费
       - 财富消费：额外享受性消费
    3. 【财富更新】new_wealth = wealth + income - consumption
    4. 【技能成长】（Learning by Doing）
       - 基础增长率：每小时劳动增加 0.0001 技能点
       - 边际递减：技能越高，增长越慢
         * skill < 1.3 (L1)：增长系数 = 1.0
         * skill 1.3-1.6 (L2)：增长系数 = 0.7
         * skill >= 1.6 (L3)：增长系数 = 0.4
       - 技能上限：3.0
       - 失业时技能下降：-2%

    ================================================================
    """

    new_states = {}

    for agent_id in bridge.get_agent_ids():
        agent = bridge.get_agent(agent_id)
        state = agent.get_state()
        action = actions.get(agent_id, {"labor": 0, "consumption_rate": 0})

        # Calculate income
        labor = action["labor"]
        current_skill = state.get("skill", 1.0)
        income = labor * current_skill

        # Calculate consumption using improved mixed model
        # 优先使用新的混合消费率，向后兼容旧模型
        income_consumption_rate = action.get("income_consumption_rate", 0.7)
        wealth_consumption_rate = action.get("wealth_consumption_rate", 0.02)

        # 混合消费 = 收入消费 + 财富消费
        income_based_consumption = income * income_consumption_rate
        wealth_based_consumption = state["wealth"] * wealth_consumption_rate
        consumption = income_based_consumption + wealth_based_consumption

        # Update wealth
        new_wealth = state["wealth"] + income - consumption
        new_wealth = max(0, new_wealth)  # Can't go negative

        # Calculate skill growth (Learning by Doing)
        new_skill = _calculate_skill_growth(current_skill, labor)

        # Determine employment status
        employed = labor > 0

        # Store new state
        new_states[agent_id] = {
            "wealth": new_wealth,
            "income": income,
            "consumption": consumption,
            "labor": labor,
            "skill": new_skill,
            "employed": employed,
            # 保存消费偏好到状态以便后续使用
            "consumption_preference": state.get("consumption_preference", 1.0)
        }

    bridge.update_states(new_states)


def _calculate_skill_growth(current_skill: float, hours_worked: float) -> float:
    """
    计算技能成长（Learning by Doing）

    推理逻辑（适用于所有Agent，未来模拟需保持一致）：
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
    import random
    skill_gain *= (1 + random.uniform(-0.2, 0.2))

    # 更新技能（不超过上限）
    new_skill = min(max_skill, current_skill + skill_gain)

    return new_skill


def run_simulation(n_agents=30, n_months=12, decision_engine="rule"):
    """Run complete simulation"""

    print("=" * 80)
    print(f"Running Economic Simulation")
    print(f"  Agents: {n_agents}")
    print(f"  Duration: {n_months} months")
    print(f"  Decision Engine: {decision_engine}")
    print("=" * 80)

    # Create agent bridge
    print("\n[1/5] Initializing agent module...")
    bridge = AgentBridge(config={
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
    print(f"[2/5] Creating {n_agents} agents...")
    agent_ids = bridge.create_agents(n_agents=n_agents)

    # Load profiles
    print("[3/5] Loading agent profiles...")
    profiles = load_agent_profiles(n_agents)
    bridge.reset_agents(profiles)

    # Initialize environment
    env_state = simulate_economic_environment(0)

    # Simulation loop
    print(f"\n[4/5] Running simulation for {n_months} months...")
    print("-" * 80)

    for month in range(1, n_months + 1):
        # Update environment
        env_state = simulate_economic_environment(month, env_state)

        # Prepare observations
        observations = {}
        for agent_id in agent_ids:
            observations[agent_id] = {
                "timestep": month,
                **env_state
            }

        # Get actions from agents
        actions = bridge.get_actions(observations)

        # Update agent states
        update_agent_states(bridge, actions, env_state)

        # Progress report every 3 months
        if month % 3 == 0:
            analytics = bridge.get_analytics()
            print(f"Month {month:2d}: "
                  f"Avg Wealth={analytics['average_wealth']:7.2f}, "
                  f"Avg Income={analytics['average_income']:6.2f}, "
                  f"Price={env_state['price']:.3f}, "
                  f"Unemployment={env_state['unemployment_rate']:.2%}")

    print("-" * 80)

    # Export data
    print("\n[5/5] Exporting results...")
    os.makedirs("outputs", exist_ok=True)

    bridge.export_dialogs(f"outputs/simulation_dialogs_{decision_engine}.json")
    print(f"  ✓ Dialogs exported to outputs/simulation_dialogs_{decision_engine}.json")

    bridge.export_trajectories(f"outputs/simulation_trajectories_{decision_engine}.pkl")
    print(f"  ✓ Trajectories exported to outputs/simulation_trajectories_{decision_engine}.pkl")

    # Final analytics
    final_analytics = bridge.get_analytics()

    with open(f"outputs/simulation_analytics_{decision_engine}.json", 'w') as f:
        json.dump(final_analytics, f, indent=2)
    print(f"  ✓ Analytics exported to outputs/simulation_analytics_{decision_engine}.json")

    # Summary
    print("\n" + "=" * 80)
    print("Simulation Complete!")
    print("=" * 80)
    print(f"Final Average Wealth: {final_analytics['average_wealth']:.2f}")
    print(f"Final Average Income: {final_analytics['average_income']:.2f}")
    print(f"Final Price Level: {env_state['price']:.3f}")
    print(f"Final Unemployment Rate: {env_state['unemployment_rate']:.2%}")
    print("=" * 80)

    return bridge, env_state


def compare_decision_engines():
    """Compare different decision engines"""
    print("\n" + "=" * 80)
    print("Comparing Decision Engines")
    print("=" * 80)

    results = {}

    for engine in ["rule"]:  # Can add "llm" if API is configured
        print(f"\nRunning simulation with {engine} engine...")
        bridge, final_env = run_simulation(
            n_agents=10,  # Smaller for comparison
            n_months=6,
            decision_engine=engine
        )

        analytics = bridge.get_analytics()
        results[engine] = {
            "final_wealth": analytics['average_wealth'],
            "final_income": analytics['average_income']
        }

    # Display comparison
    print("\n" + "=" * 80)
    print("Comparison Results")
    print("=" * 80)
    for engine, metrics in results.items():
        print(f"{engine.upper()} Engine:")
        print(f"  Average Wealth: {metrics['final_wealth']:.2f}")
        print(f"  Average Income: {metrics['final_income']:.2f}")
    print("=" * 80)


def main():
    """Main entry point"""

    # Run standard simulation
    bridge, env_state = run_simulation(
        n_agents=30,
        n_months=12,
        decision_engine="rule"
    )

    # Optional: Compare engines
    # compare_decision_engines()

    print("\n✓ Integration example completed successfully!")
    print("\nNext steps:")
    print("  1. Check outputs/ directory for exported data")
    print("  2. Analyze simulation results")
    print("  3. Try with LLM engine (if API configured)")
    print("  4. Integrate with econagent_core system")


if __name__ == "__main__":
    main()
