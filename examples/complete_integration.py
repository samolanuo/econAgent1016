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
        profiles[str(i)] = {
            "name": names[i % len(names)],
            "age": random.randint(22, 55),
            "city": random.choice(cities),
            "job": random.choice(jobs),
            "skill": random.uniform(0.8, 2.0),
            "wealth": random.uniform(500, 5000)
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
    """Update agent states based on actions and environment"""

    new_states = {}

    for agent_id in bridge.get_agent_ids():
        agent = bridge.get_agent(agent_id)
        state = agent.get_state()
        action = actions.get(agent_id, {"labor": 0, "consumption_rate": 0})

        # Calculate income
        income = action["labor"] * state["skill"]

        # Calculate consumption
        consumption = state["wealth"] * action["consumption_rate"]

        # Update wealth
        new_wealth = state["wealth"] + income - consumption
        new_wealth = max(0, new_wealth)  # Can't go negative

        # Store new state
        new_states[agent_id] = {
            "wealth": new_wealth,
            "income": income,
            "consumption": consumption,
            "labor": action["labor"]
        }

    bridge.update_states(new_states)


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
