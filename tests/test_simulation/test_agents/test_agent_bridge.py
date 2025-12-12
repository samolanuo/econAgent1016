"""
Test Agent Bridge

Tests the main interface between agent module and environment.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..'))

from econagent_simulation.agents import AgentBridge


def test_agent_creation():
    """Test agent creation"""
    print("Testing agent creation...")

    bridge = AgentBridge(config={
        "decision_engine": "rule",
        "engine_config": {
            "consumption_model": "CATS",
            "beta": 0.5,
            "gamma": 0.3
        }
    })

    # Create 10 agents
    agent_ids = bridge.create_agents(n_agents=10)

    assert len(agent_ids) == 10
    assert bridge.get_agent_count() == 10
    print(f"✓ Created {len(agent_ids)} agents")


def test_decision_flow():
    """Test decision flow"""
    print("\nTesting decision flow...")

    bridge = AgentBridge(config={
        "decision_engine": "rule"
    })

    # Create agents
    bridge.create_agents(n_agents=3)

    # Reset with profiles
    profiles = {
        "0": {"name": "Alice", "age": 25, "skill": 1.2, "wealth": 1000},
        "1": {"name": "Bob", "age": 30, "skill": 1.5, "wealth": 2000},
        "2": {"name": "Charlie", "age": 35, "skill": 1.0, "wealth": 500}
    }
    bridge.reset_agents(profiles)

    # Prepare observations
    observations = {
        "0": {"timestep": 1, "price": 1.0, "unemployment_rate": 0.05},
        "1": {"timestep": 1, "price": 1.0, "unemployment_rate": 0.05},
        "2": {"timestep": 1, "price": 1.0, "unemployment_rate": 0.05}
    }

    # Get actions
    actions = bridge.get_actions(observations)

    assert len(actions) == 3
    for agent_id, action in actions.items():
        assert "labor" in action
        assert "consumption_rate" in action
        assert 0 <= action["labor"] <= 168
        assert 0 <= action["consumption_rate"] <= 1
        print(f"✓ Agent {agent_id}: labor={action['labor']:.1f}, consumption_rate={action['consumption_rate']:.2f}")


def test_state_sync():
    """Test state synchronization"""
    print("\nTesting state synchronization...")

    bridge = AgentBridge(config={"decision_engine": "rule"})
    bridge.create_agents(n_agents=2)

    # Update states
    new_states = {
        "0": {"wealth": 1500, "income": 200, "consumption": 100},
        "1": {"wealth": 2500, "income": 300, "consumption": 150}
    }
    bridge.update_states(new_states)

    # Get states
    states = bridge.get_states()

    assert states["0"]["wealth"] == 1500
    assert states["1"]["income"] == 300
    print("✓ State synchronization working")


def test_data_export():
    """Test data export"""
    print("\nTesting data export...")

    bridge = AgentBridge(config={"decision_engine": "rule"})
    bridge.create_agents(n_agents=2)

    # Reset with profiles
    profiles = {
        "0": {"name": "Alice", "age": 25, "city": "Beijing", "job": "Engineer"},
        "1": {"name": "Bob", "age": 30, "city": "Shanghai", "job": "Teacher"}
    }
    bridge.reset_agents(profiles)

    # Make some decisions
    obs = {"0": {"timestep": 1, "price": 1.0}, "1": {"timestep": 1, "price": 1.0}}
    bridge.get_actions(obs)

    # Export dialogs
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        dialog_path = f.name

    bridge.export_dialogs(dialog_path)

    # Check file exists
    assert os.path.exists(dialog_path)

    # Read and verify
    import json
    with open(dialog_path, 'r') as f:
        dialogs = json.load(f)

    assert "0" in dialogs
    assert dialogs["0"]["profile"]["name"] == "Alice"
    print("✓ Dialog export working")

    # Cleanup
    os.remove(dialog_path)


def test_analytics():
    """Test analytics"""
    print("\nTesting analytics...")

    bridge = AgentBridge(config={"decision_engine": "rule"})
    bridge.create_agents(n_agents=5)

    # Set some states
    for i in range(5):
        bridge.update_states({str(i): {"wealth": 1000 * (i + 1), "income": 100 * (i + 1)}})

    # Get analytics
    analytics = bridge.get_analytics()

    assert analytics["total_agents"] == 5
    assert analytics["average_wealth"] == 3000  # (1000+2000+3000+4000+5000)/5
    assert analytics["average_income"] == 300   # (100+200+300+400+500)/5
    print(f"✓ Analytics: {analytics}")


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("Running Agent Bridge Tests")
    print("=" * 60)

    try:
        test_agent_creation()
        test_decision_flow()
        test_state_sync()
        test_data_export()
        test_analytics()

        print("\n" + "=" * 60)
        print("✓ All tests passed!")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
