"""
Data Converter for Agent Module

Converts agent module export data format to visualization system format.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any


class DataConverter:
    """Convert agent module data to visualization format"""

    def __init__(self):
        pass

    def convert_to_viz_format(
        self,
        dialogs_path: str,
        analytics_path: str,
        output_path: str = None
    ) -> Dict[str, Any]:
        """
        Convert agent module data to visualization format

        Args:
            dialogs_path: Path to simulation_dialogs_rule.json
            analytics_path: Path to simulation_analytics_rule.json
            output_path: Optional path to save converted data

        Returns:
            Dictionary in visualization format
        """
        # Load agent module data
        with open(dialogs_path, 'r', encoding='utf-8') as f:
            dialogs = json.load(f)

        with open(analytics_path, 'r', encoding='utf-8') as f:
            analytics = json.load(f)

        # Extract metadata
        num_agents = len(dialogs)
        num_timesteps = len(dialogs['0']['history']) if num_agents > 0 else 0

        # Build components first to calculate metrics
        agents_data = self._build_agents(dialogs)
        environment_data = self._build_environment(dialogs)
        metrics_data = self._build_metrics(dialogs, num_timesteps)

        # Build metadata with calculated metrics
        metadata = self._build_metadata(dialogs, analytics, num_agents, num_timesteps, metrics_data)

        # Build viz format
        viz_data = {
            "metadata": metadata,
            "agents": agents_data,
            "environment": environment_data,
            "metrics": metrics_data
        }

        # Save if output path provided
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(viz_data, f, indent=2, ensure_ascii=False)
            print(f"✓ Converted data saved to {output_path}")

        return viz_data

    def _build_metadata(
        self,
        dialogs: Dict,
        analytics: Dict,
        num_agents: int,
        num_timesteps: int,
        metrics_data: Dict = None
    ) -> Dict[str, Any]:
        """Build metadata section"""

        # Calculate average metrics across all timesteps
        unemployment_rates = []
        inflation_rates = []

        for agent_id, data in dialogs.items():
            for entry in data['history']:
                obs = entry['observation']
                unemployment_rates.append(obs.get('unemployment_rate', 0) * 100)
                inflation_rates.append(obs.get('inflation', 0) * 100)

        avg_unemployment = sum(unemployment_rates) / len(unemployment_rates) if unemployment_rates else 0
        avg_inflation = sum(inflation_rates) / len(inflation_rates) if inflation_rates else 0

        # Calculate average GDP growth rate from metrics if available
        avg_gdp_growth = 0.0
        if metrics_data and 'monthly' in metrics_data:
            gdp_rates = [m['gdp_growth_rate'] for m in metrics_data['monthly'] if m['timestep'] > 0]  # Skip first month (0%)
            avg_gdp_growth = sum(gdp_rates) / len(gdp_rates) if gdp_rates else 0.0

        return {
            "num_agents": num_agents,
            "num_timesteps": num_timesteps,
            "start_time": "2020-01",
            "end_time": f"2020-{num_timesteps:02d}",
            "export_time": datetime.now().isoformat(),
            "avg_unemployment_rate": round(avg_unemployment, 2),
            "avg_inflation_rate": round(avg_inflation, 2),
            "avg_gdp_growth_rate": round(avg_gdp_growth, 2)
        }

    def _build_agents(self, dialogs: Dict) -> List[Dict[str, Any]]:
        """Build agents section"""
        agents = []

        for agent_id, data in dialogs.items():
            profile = data['profile']
            history = data['history']

            # Build timeseries
            timeseries = []
            for entry in history:
                obs = entry['observation']
                action = entry['action']
                state = entry.get('state', {})  # Get state from history entry

                # Extract wealth, income, consumption from state
                wealth = state.get('wealth', 0)
                income = state.get('income', 0)
                consumption = state.get('consumption', 0)
                skill = state.get('skill', profile.get('skill', 1.0))

                timeseries.append({
                    "timestep": entry['timestep'],
                    "wealth": wealth,
                    "income": income,
                    "consumption": consumption,
                    "employed": action.get('labor', 0) > 0,
                    "work_action": 1 if action.get('labor', 0) > 0 else 0,
                    "consumption_action": action.get('consumption_rate', 0),
                    "skill": skill,
                    "labor_hours": action.get('labor', 0)
                })

            # Calculate average skill from timeseries
            avg_skill = sum(ts['skill'] for ts in timeseries) / len(timeseries) if timeseries else profile.get('skill', 1.0)

            agents.append({
                "id": agent_id,
                "name": profile.get('name', f'Agent {agent_id}'),
                "age": profile.get('age', 30),
                "city": profile.get('city', 'Unknown'),
                "job": profile.get('job', 'Worker'),
                "skill": round(avg_skill, 2),
                "timeseries": timeseries
            })

        return agents

    def _build_environment(self, dialogs: Dict) -> Dict[str, Any]:
        """Build environment section"""

        if not dialogs:
            return {"timeseries": []}

        # Get environment data from first agent's observations
        first_agent = list(dialogs.values())[0]
        history = first_agent['history']

        timeseries = []
        for entry in history:
            obs = entry['observation']
            timeseries.append({
                "timestep": entry['timestep'],
                "price": obs.get('price', 1.0),
                "wage": obs.get('wage', 1.0),
                "unemployment_rate": obs.get('unemployment_rate', 0.0),
                "interest_rate": obs.get('interest_rate', 0.03),
                "inflation": obs.get('inflation', 0.0)
            })

        return {"timeseries": timeseries}

    def _build_metrics(self, dialogs: Dict, num_timesteps: int) -> Dict[str, Any]:
        """Build metrics section"""

        monthly = []

        # Calculate total income and wealth for each timestep to derive GDP
        total_incomes = []
        all_timestep_prices = []  # Store prices for each timestep

        for t in range(num_timesteps):
            timestep_income = 0
            timestep_prices = []

            for agent_id, data in dialogs.items():
                if t < len(data['history']):
                    entry = data['history'][t]
                    action = entry['action']
                    profile = data['profile']
                    obs = entry['observation']

                    # Estimate income from labor
                    labor = action.get('labor', 0)
                    skill = profile.get('skill', 1.0)
                    income = labor * skill

                    timestep_income += income
                    timestep_prices.append(obs.get('price', 1.0))

            total_incomes.append(timestep_income)
            avg_price = sum(timestep_prices) / len(timestep_prices) if timestep_prices else 1.0
            all_timestep_prices.append(avg_price)

        # Get base price (first month) for CPI calculation
        base_price = all_timestep_prices[0] if len(all_timestep_prices) > 0 else 1.0

        for t in range(num_timesteps):
            # Aggregate metrics across all agents for this timestep
            unemployment_rates = []
            inflation_rates = []

            for agent_id, data in dialogs.items():
                if t < len(data['history']):
                    entry = data['history'][t]
                    obs = entry['observation']
                    unemployment_rates.append(obs.get('unemployment_rate', 0) * 100)
                    inflation_rates.append(obs.get('inflation', 0) * 100)

            avg_unemployment = sum(unemployment_rates) / len(unemployment_rates) if unemployment_rates else 0
            avg_inflation = sum(inflation_rates) / len(inflation_rates) if inflation_rates else 0
            avg_price = all_timestep_prices[t]

            # Calculate GDP growth rate (month-over-month percentage change in total income)
            if t == 0:
                gdp_growth = 0.0
            else:
                prev_income = total_incomes[t-1]
                curr_income = total_incomes[t]
                if prev_income > 0:
                    gdp_growth = ((curr_income - prev_income) / prev_income) * 100
                else:
                    gdp_growth = 0.0

            # Calculate CPI (Consumer Price Index) from price level
            # Use first month as base (100)
            cpi = (avg_price / base_price) * 100 if base_price > 0 else 100.0

            # Calculate CPI growth rate (month-over-month)
            if t == 0:
                cpi_growth_rate = 0.0
            else:
                prev_cpi = monthly[t-1]['cpi']
                if prev_cpi > 0:
                    cpi_growth_rate = ((cpi - prev_cpi) / prev_cpi) * 100
                else:
                    cpi_growth_rate = 0.0

            # Calculate Gini coefficient for income inequality
            # Collect all agents' incomes for this timestep
            agent_incomes = []
            for agent_id, data in dialogs.items():
                if t < len(data['history']):
                    entry = data['history'][t]
                    action = entry['action']
                    profile = data['profile']
                    labor = action.get('labor', 0)
                    skill = profile.get('skill', 1.0)
                    income = labor * skill
                    agent_incomes.append(income)

            gini_coefficient = self._calculate_gini(agent_incomes)

            monthly.append({
                "timestep": t,
                "month": f"2020-{t+1:02d}",
                "unemployment_rate": round(avg_unemployment, 2),
                "inflation_rate": round(avg_inflation, 2),
                "gdp_growth_rate": round(gdp_growth, 2),
                "avg_wage": round(total_incomes[t] / len(dialogs) if dialogs else 0, 2),
                "price_level": round(avg_price, 3),
                "cpi": round(cpi, 2),
                "cpi_growth_rate": round(cpi_growth_rate, 2),
                "gini_coefficient": round(gini_coefficient, 4)
            })

        return {"monthly": monthly}

    def _calculate_gini(self, values: List[float]) -> float:
        """
        Calculate Gini coefficient

        Args:
            values: List of income/wealth values

        Returns:
            Gini coefficient (0 = perfect equality, 1 = perfect inequality)
        """
        if not values or len(values) == 0:
            return 0.0

        # Sort values
        sorted_values = sorted(values)
        n = len(sorted_values)

        # Calculate cumulative sum
        cumsum = 0
        for i, value in enumerate(sorted_values):
            cumsum += (i + 1) * value

        # Calculate total
        total = sum(sorted_values)

        if total == 0:
            return 0.0

        # Gini coefficient formula
        gini = (2 * cumsum) / (n * total) - (n + 1) / n

        return max(0.0, min(1.0, gini))  # Clamp between 0 and 1


def main():
    """Main entry point for data conversion"""

    converter = DataConverter()

    # Define paths (relative to current working directory)
    dialogs_path = 'outputs/simulation_dialogs_rule.json'
    analytics_path = 'outputs/simulation_analytics_rule.json'
    output_path = os.path.join(
        'econagent_simulation', 'data', 'exports',
        f'simulation_data_agent_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    )

    # Convert
    print("=" * 80)
    print("Converting Agent Module Data to Visualization Format")
    print("=" * 80)
    print(f"Reading dialogs from: {dialogs_path}")
    print(f"Reading analytics from: {analytics_path}")
    print(f"Output will be saved to: {output_path}")
    print("-" * 80)

    try:
        viz_data = converter.convert_to_viz_format(
            dialogs_path=dialogs_path,
            analytics_path=analytics_path,
            output_path=output_path
        )

        print("-" * 80)
        print("✓ Conversion completed successfully!")
        print(f"  Agents: {viz_data['metadata']['num_agents']}")
        print(f"  Timesteps: {viz_data['metadata']['num_timesteps']}")
        print(f"  Avg Unemployment: {viz_data['metadata']['avg_unemployment_rate']}%")
        print(f"  Avg Inflation: {viz_data['metadata']['avg_inflation_rate']}%")
        print("=" * 80)

    except FileNotFoundError as e:
        print(f"✗ Error: {e}")
        print("  Please run the simulation first to generate data files.")
        print("  Command: python3 examples/complete_integration.py")
    except Exception as e:
        print(f"✗ Error during conversion: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
