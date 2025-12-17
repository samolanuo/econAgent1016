"""
Mock data generator for whitebox visualization testing.
Provides realistic test data for frontend development.
"""

import random
import math
from typing import Dict, List, Any


def generate_mock_agent_state(timestep: int, agent_id: int = 1) -> Dict[str, Any]:
    """Generate mock agent state for a single timestep."""
    # Base values with some variation
    base_skill = 1.0 + (timestep * 0.02) + random.uniform(-0.01, 0.01)
    base_wealth = 100 + (timestep * 5) + random.uniform(-10, 20)

    # Determine career level based on skill
    if base_skill >= 1.6:
        career = 'L3'
        base_income = random.uniform(80, 120)
    elif base_skill >= 1.3:
        career = 'L2'
        base_income = random.uniform(50, 80)
    else:
        career = 'L1'
        base_income = random.uniform(30, 50)

    # Employment status (90% chance of being employed)
    employed = random.random() < 0.9
    income = base_income if employed else random.uniform(5, 15)  # Unemployment benefits

    # Consumption based on income and some randomness
    consumption_rate = random.uniform(0.3, 0.7)
    consumption = income * consumption_rate

    # Tax
    tax_rate = 0.15
    tax = income * tax_rate

    # Labor hours
    labor = random.uniform(140, 168) if employed else random.uniform(0, 40)

    return {
        'wealth': round(base_wealth, 2),
        'income': round(income, 2),
        'consumption': round(consumption, 2),
        'skill': round(base_skill, 4),
        'career': career,
        'employed': employed,
        'tax': round(tax, 2),
        'labor': round(labor, 2),
        'consumption_rate': round(consumption_rate, 4)
    }


def generate_mock_environment(timestep: int) -> Dict[str, Any]:
    """Generate mock environment data for a single timestep."""
    # Price with slight inflation
    base_price = 1.0 + (timestep * 0.002)
    price = base_price + random.uniform(-0.01, 0.01)

    # Interest rate with some variation
    interest_rate = 0.03 + random.uniform(-0.01, 0.02)

    # Unemployment rate
    unemployment_rate = 0.05 + random.uniform(-0.02, 0.03)

    # Total agents (fixed for simulation)
    total_agents = 100
    employed_agents = int(total_agents * (1 - unemployment_rate))

    return {
        'price': round(price, 4),
        'interest_rate': round(interest_rate, 4),
        'unemployment_rate': round(unemployment_rate, 4),
        'total_agents': total_agents,
        'employed_agents': employed_agents,
        'timestep': timestep
    }


def generate_mock_decision(state_before: Dict, state_after: Dict) -> Dict[str, Any]:
    """Generate mock decision explanation."""
    actions = []
    reasoning = []

    # Determine work action
    labor_after = state_after.get('labor', 0)
    if labor_after > 150:
        actions.append('work_hard')
        reasoning.append('Agent chose to work hard to maximize income')
    elif labor_after > 100:
        actions.append('work')
        reasoning.append('Agent maintained normal work hours')
    else:
        actions.append('rest')
        reasoning.append('Agent chose to rest or reduce work hours')

    # Determine consumption action
    consumption_rate = state_after.get('consumption_rate', 0.5)
    if consumption_rate > 0.6:
        actions.append('high_consumption')
        reasoning.append('High consumption rate indicates optimistic expectations')
    elif consumption_rate < 0.4:
        actions.append('save')
        reasoning.append('Low consumption suggests cautious saving behavior')
    else:
        actions.append('moderate_consumption')
        reasoning.append('Balanced consumption and saving strategy')

    return {
        'actions': actions,
        'reasoning': reasoning,
        'confidence': round(random.uniform(0.7, 0.95), 2)
    }


def generate_mock_environment_impact(environment: Dict, state_before: Dict, state_after: Dict) -> Dict[str, Any]:
    """Generate mock environment impact analysis."""
    impacts = []

    # Price impact
    price = environment.get('price', 1.0)
    if price > 1.05:
        impacts.append({
            'factor': 'price',
            'description': 'High price level reduced purchasing power',
            'strength': 'high',
            'direction': 'negative'
        })
    elif price < 0.95:
        impacts.append({
            'factor': 'price',
            'description': 'Low price level increased purchasing power',
            'strength': 'medium',
            'direction': 'positive'
        })
    else:
        impacts.append({
            'factor': 'price',
            'description': 'Stable price level',
            'strength': 'low',
            'direction': 'neutral'
        })

    # Unemployment impact
    unemployment = environment.get('unemployment_rate', 0.05)
    if unemployment > 0.1:
        impacts.append({
            'factor': 'unemployment',
            'description': 'High unemployment increased job insecurity',
            'strength': 'high',
            'direction': 'negative'
        })
    elif unemployment < 0.04:
        impacts.append({
            'factor': 'unemployment',
            'description': 'Low unemployment provided job security',
            'strength': 'medium',
            'direction': 'positive'
        })
    else:
        impacts.append({
            'factor': 'unemployment',
            'description': 'Normal unemployment level',
            'strength': 'low',
            'direction': 'neutral'
        })

    # Interest rate impact
    interest = environment.get('interest_rate', 0.03)
    if interest > 0.05:
        impacts.append({
            'factor': 'interest_rate',
            'description': 'High interest rate encouraged saving',
            'strength': 'medium',
            'direction': 'positive'
        })
    elif interest < 0.02:
        impacts.append({
            'factor': 'interest_rate',
            'description': 'Low interest rate discouraged saving',
            'strength': 'medium',
            'direction': 'negative'
        })
    else:
        impacts.append({
            'factor': 'interest_rate',
            'description': 'Moderate interest rate',
            'strength': 'low',
            'direction': 'neutral'
        })

    # Tax impact
    tax = state_after.get('tax', 0)
    income = state_after.get('income', 1)
    tax_rate = tax / income if income > 0 else 0
    impacts.append({
        'factor': 'tax',
        'description': f'Effective tax rate: {tax_rate*100:.1f}%',
        'strength': 'medium' if tax_rate > 0.2 else 'low',
        'direction': 'negative' if tax_rate > 0.2 else 'neutral'
    })

    return {
        'impacts': impacts,
        'overall_sentiment': 'neutral'
    }


def generate_mock_growth(state_before: Dict, state_after: Dict) -> Dict[str, Any]:
    """Generate mock growth data."""
    skill_before = state_before.get('skill', 1.0)
    skill_after = state_after.get('skill', 1.0)
    career_before = state_before.get('career', 'L1')
    career_after = state_after.get('career', 'L1')

    skill_change = skill_after - skill_before
    promoted = career_after != career_before and career_after > career_before

    # Calculate progress to next promotion
    if career_after == 'L1':
        next_threshold = 1.3
        progress = (skill_after - 1.0) / (1.3 - 1.0)
    elif career_after == 'L2':
        next_threshold = 1.6
        progress = (skill_after - 1.3) / (1.6 - 1.3)
    else:
        next_threshold = None
        progress = 1.0

    return {
        'skill_before': round(skill_before, 4),
        'skill_after': round(skill_after, 4),
        'skill_change': round(skill_change, 4),
        'career_before': career_before,
        'career_after': career_after,
        'promoted': promoted,
        'next_threshold': next_threshold,
        'progress_to_next': round(min(max(progress, 0), 1), 4)
    }


def generate_mock_validity_check(state_after: Dict) -> Dict[str, Any]:
    """Generate mock validity check results."""
    issues = []

    # Check wealth non-negative
    if state_after.get('wealth', 0) < 0:
        issues.append({
            'rule': 'wealth_non_negative',
            'rule_name': 'Wealth Non-negative',
            'message': 'Wealth should not be negative',
            'severity': 'error',
            'expected': '>= 0',
            'actual': str(state_after.get('wealth', 0))
        })

    # Check consumption within means
    consumption = state_after.get('consumption', 0)
    income = state_after.get('income', 0)
    wealth = state_after.get('wealth', 0)
    if consumption > income + wealth:
        issues.append({
            'rule': 'consumption_within_means',
            'rule_name': 'Consumption Within Means',
            'message': 'Consumption should not exceed income + wealth',
            'severity': 'error',
            'expected': f'<= {income + wealth:.2f}',
            'actual': str(consumption)
        })

    # Check labor hours
    labor = state_after.get('labor', 0)
    if labor < 0 or labor > 168:
        issues.append({
            'rule': 'labor_valid',
            'rule_name': 'Valid Labor Hours',
            'message': 'Labor hours should be between 0 and 168',
            'severity': 'warning',
            'expected': '0-168',
            'actual': str(labor)
        })

    # Check consumption rate
    consumption_rate = state_after.get('consumption_rate', 0)
    if consumption_rate < 0 or consumption_rate > 1:
        issues.append({
            'rule': 'consumption_rate_valid',
            'rule_name': 'Valid Consumption Rate',
            'message': 'Consumption rate should be between 0 and 1',
            'severity': 'warning',
            'expected': '0-1',
            'actual': str(consumption_rate)
        })

    errors_count = sum(1 for i in issues if i['severity'] == 'error')
    warnings_count = sum(1 for i in issues if i['severity'] == 'warning')

    return {
        'is_valid': errors_count == 0,
        'issues': issues,
        'errors_count': errors_count,
        'warnings_count': warnings_count,
        'total_issues': len(issues),
        'summary': 'All checks passed' if len(issues) == 0 else f'{errors_count} errors, {warnings_count} warnings'
    }


def generate_mock_whitebox_step(agent_id: int, timestep: int, prev_state: Dict = None) -> Dict[str, Any]:
    """Generate complete mock whitebox data for a single step."""
    # Generate states
    if prev_state is None:
        state_before = generate_mock_agent_state(timestep, agent_id)
    else:
        state_before = prev_state.copy()

    state_after = generate_mock_agent_state(timestep + 1, agent_id)

    # Ensure some continuity
    state_after['wealth'] = state_before['wealth'] + state_after['income'] - state_after['consumption'] - state_after['tax']

    # Generate environment
    environment = generate_mock_environment(timestep)

    # Generate other components
    decision = generate_mock_decision(state_before, state_after)
    environment_impact = generate_mock_environment_impact(environment, state_before, state_after)
    growth = generate_mock_growth(state_before, state_after)
    validity_check = generate_mock_validity_check(state_after)

    return {
        'agent_id': agent_id,
        'timestep': timestep,
        'state_before': state_before,
        'state_after': state_after,
        'decision': decision,
        'environment': environment,
        'environment_impact': environment_impact,
        'growth': growth,
        'validity_check': validity_check
    }


def generate_mock_trajectory(agent_id: int, num_steps: int = 12) -> List[Dict[str, Any]]:
    """Generate complete mock trajectory for an agent."""
    trajectory = []
    prev_state = None

    for step in range(num_steps):
        whitebox = generate_mock_whitebox_step(agent_id, step, prev_state)
        trajectory.append(whitebox)
        prev_state = whitebox['state_after']

    return trajectory


def generate_mock_agents_list(num_agents: int = 10) -> List[Dict[str, Any]]:
    """Generate mock agent list for API."""
    agents = []
    for i in range(1, num_agents + 1):
        agents.append({
            'id': i,
            'name': f'Agent {i}',
            'total_steps': 12,
            'max_step': 11
        })
    return agents


# Pre-generated mock data for quick access
MOCK_AGENTS = generate_mock_agents_list(10)
MOCK_TRAJECTORIES = {i: generate_mock_trajectory(i, 12) for i in range(1, 11)}


def get_mock_whitebox_data(agent_id: int, step: int) -> Dict[str, Any]:
    """Get mock whitebox data for a specific agent and step."""
    if agent_id in MOCK_TRAJECTORIES and 0 <= step < len(MOCK_TRAJECTORIES[agent_id]):
        return MOCK_TRAJECTORIES[agent_id][step]
    return generate_mock_whitebox_step(agent_id, step)


def get_mock_trajectory(agent_id: int) -> List[Dict[str, Any]]:
    """Get mock trajectory for an agent."""
    if agent_id in MOCK_TRAJECTORIES:
        return MOCK_TRAJECTORIES[agent_id]
    return generate_mock_trajectory(agent_id)


def get_mock_agents() -> List[Dict[str, Any]]:
    """Get mock agent list."""
    return MOCK_AGENTS


if __name__ == '__main__':
    # Test mock data generation
    import json

    print("Testing mock data generation...")

    # Test single step
    step_data = generate_mock_whitebox_step(1, 5)
    print("\nSingle step whitebox data:")
    print(json.dumps(step_data, indent=2, ensure_ascii=False))

    # Test trajectory
    trajectory = generate_mock_trajectory(1, 3)
    print(f"\nTrajectory length: {len(trajectory)}")

    # Test agents list
    agents = generate_mock_agents_list(5)
    print(f"\nAgents list: {agents}")

    print("\nMock data generation test completed!")
