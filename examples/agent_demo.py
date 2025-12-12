"""
Agent Module Demo

Demonstrates how to use the new agent module.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from econagent_simulation.agents import AgentBridge


def demo_rule_based_agents():
    """Demo: Rule-based decision agents"""
    print("=" * 60)
    print("Demo 1: Rule-based Decision Agents")
    print("=" * 60)

    # Create bridge with rule engine
    bridge = AgentBridge(config={
        "decision_engine": "rule",
        "engine_config": {
            "consumption_model": "CATS",
            "beta": 0.5,
            "gamma": 0.3,
            "h": 0.2
        }
    })

    # Create 5 agents
    agent_ids = bridge.create_agents(n_agents=5)
    print(f"\n✓ Created {len(agent_ids)} agents")

    # Reset with profiles
    profiles = {
        "0": {"name": "Alice", "age": 25, "skill": 1.2, "wealth": 1000, "city": "Beijing", "job": "Engineer"},
        "1": {"name": "Bob", "age": 30, "skill": 1.5, "wealth": 2000, "city": "Shanghai", "job": "Teacher"},
        "2": {"name": "Charlie", "age": 35, "skill": 1.0, "wealth": 500, "city": "Guangzhou", "job": "Worker"},
        "3": {"name": "Diana", "age": 28, "skill": 1.8, "wealth": 3000, "city": "Shenzhen", "job": "Manager"},
        "4": {"name": "Eve", "age": 32, "skill": 0.8, "wealth": 800, "city": "Chengdu", "job": "Clerk"}
    }
    bridge.reset_agents(profiles)
    print("✓ Reset agents with profiles")

    # Simulate 3 timesteps
    print("\n" + "-" * 60)
    print("Simulating 3 timesteps...")
    print("-" * 60)

    for t in range(1, 4):
        print(f"\n--- Timestep {t} ---")

        # Prepare observations
        observations = {}
        for agent_id in agent_ids:
            observations[agent_id] = {
                "timestep": t,
                "price": 1.0 + t * 0.05,  # Price increases
                "unemployment_rate": 0.05,
                "interest_rate": 0.03
            }

        # Get actions
        actions = bridge.get_actions(observations)

        # Display actions
        for agent_id, action in actions.items():
            state = bridge.get_agent(agent_id).get_state()
            print(f"  {state['name']:8s} (wealth={state['wealth']:6.0f}): "
                  f"labor={action['labor']:5.1f}h, consumption_rate={action['consumption_rate']:.2f}")

        # Simulate environment update (mock)
        new_states = {}
        for agent_id, action in actions.items():
            state = bridge.get_agent(agent_id).get_state()
            income = action['labor'] * state['skill']
            consumption = state['wealth'] * action['consumption_rate']
            new_wealth = state['wealth'] + income - consumption

            new_states[agent_id] = {
                "wealth": new_wealth,
                "income": income,
                "consumption": consumption,
                "labor": action['labor']
            }

        bridge.update_states(new_states)

    # Get analytics
    print("\n" + "-" * 60)
    analytics = bridge.get_analytics()
    print(f"Analytics: Average wealth={analytics['average_wealth']:.2f}, "
          f"Average income={analytics['average_income']:.2f}")

    # Export data
    bridge.export_dialogs("outputs/demo_dialogs.json")
    print("✓ Exported dialogs to outputs/demo_dialogs.json")


def demo_with_memory():
    """Demo: Agents with memory system"""
    print("\n\n" + "=" * 60)
    print("Demo 2: Agents with Memory System")
    print("=" * 60)

    # Create bridge with memory enabled
    bridge = AgentBridge(config={
        "decision_engine": "rule",
        "enable_memory": True  # Enable memory
    })

    # Create agents
    bridge.create_agents(n_agents=2)
    profiles = {
        "0": {"name": "Alice", "skill": 1.2, "wealth": 1000},
        "1": {"name": "Bob", "skill": 1.5, "wealth": 2000}
    }
    bridge.reset_agents(profiles)
    print("\n✓ Created 2 agents with memory enabled")

    # Make decisions over 5 timesteps
    print("\nMaking decisions over 5 timesteps...")
    for t in range(1, 6):
        obs = {
            "0": {"timestep": t, "price": 1.0},
            "1": {"timestep": t, "price": 1.0}
        }
        actions = bridge.get_actions(obs)

        # Update states (mock)
        for agent_id in ["0", "1"]:
            state = bridge.get_agent(agent_id).get_state()
            income = actions[agent_id]['labor'] * state['skill']
            bridge.update_states({agent_id: {"income": income}})

    # Check memory
    agent_0 = bridge.get_agent("0")
    history = agent_0.get_history()
    print(f"\n✓ Agent 0 has {len(history)} memories stored")
    print(f"  Last decision: labor={history[-1]['action']['labor']:.1f}, "
          f"consumption_rate={history[-1]['action']['consumption_rate']:.2f}")


def demo_with_personality():
    """Demo: Agents with personality"""
    print("\n\n" + "=" * 60)
    print("Demo 3: Agents with Personality")
    print("=" * 60)

    # Create bridge with personality enabled
    bridge = AgentBridge(config={
        "decision_engine": "rule",
        "enable_personality": True  # Enable personality
    })

    # Create agents
    bridge.create_agents(n_agents=3)
    print("\n✓ Created 3 agents with random personalities")

    # Display personalities
    for agent_id in ["0", "1", "2"]:
        agent = bridge.get_agent(agent_id)
        personality = agent.get_personality()
        print(f"  Agent {agent_id}: risk_aversion={personality['risk_aversion']:.2f}, "
              f"discount_factor={personality['discount_factor']:.2f}, "
              f"patience={personality['patience']:.2f}")


def main():
    """Run all demos"""
    # Create output directory
    os.makedirs("outputs", exist_ok=True)

    # Run demos
    demo_rule_based_agents()
    demo_with_memory()
    demo_with_personality()

    print("\n\n" + "=" * 60)
    print("✓ All demos completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
