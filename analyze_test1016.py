import pickle as pkl
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

# Load the final environment state
data_dir = "test1016/data"
output_dir = "test1016/figs"

import os
# Find the simulation directory (should be complex-*)
sim_dirs = [d for d in os.listdir(data_dir) if d.startswith('complex-') and os.path.isdir(os.path.join(data_dir, d))]
if not sim_dirs:
    print("Error: No simulation directory found in test1016/data")
    exit(1)
sim_dir = os.path.join(data_dir, sim_dirs[0])
print(f"Loading simulation data from: {sim_dir}")

with open(f'{sim_dir}/env_12.pkl', 'rb') as f:
    env = pkl.load(f)

with open(f'{sim_dir}/dense_log.pkl', 'rb') as f:
    dense_log = pkl.load(f)

num_agents = 10
num_months = 12

# Extract data from dense_log
print("Extracting economic indicators...")

# Initialize arrays
gdp_per_month = []
price_per_month = []
unemployment_per_month = []
wealth_per_agent = {str(i): [] for i in range(num_agents)}

# Get agent names
agent_names = []
for i in range(num_agents):
    agent = env.get_agent(str(i))
    agent_names.append(agent.endogenous.get('name', f'Agent {i}'))

# Extract data from states and actions
states = dense_log['states']
actions = dense_log['actions']

for month in range(num_months):
    state = states[month]
    action = actions[month]

    # Calculate GDP (total production = sum of all incomes)
    monthly_gdp = 0
    employed_count = 0

    for i in range(num_agents):
        agent_id = str(i)
        # Get agent wealth
        wealth = state[agent_id]['inventory']['Coin']
        wealth_per_agent[agent_id].append(wealth)

        # Get income
        income = state[agent_id]['income']['Coin']
        monthly_gdp += income

        # Check employment - FIX: actions are stored as lists [work, consumption]
        # work=1 means employed, work=0 means unemployed
        if agent_id in action:
            if isinstance(action[agent_id], dict):
                # Dictionary format (from dense_log)
                worked = action[agent_id].get('SimpleLabor', 0)
            elif isinstance(action[agent_id], list):
                # List format [work, consumption]
                worked = action[agent_id][0] if len(action[agent_id]) > 0 else 0
            else:
                worked = 0

            if worked > 0:
                employed_count += 1

    gdp_per_month.append(monthly_gdp)
    unemployment_rate = (num_agents - employed_count) / num_agents * 100
    unemployment_per_month.append(unemployment_rate)

# Get price data - ensure it matches number of months
price_data = env.world.price
# Take the first num_months prices (skip the last one if there are 13 values)
price_per_month = price_data[:num_months]

# Calculate inflation rate
inflation_per_month = [0]  # No inflation for first month
for i in range(1, len(price_per_month)):
    inflation = (price_per_month[i] - price_per_month[i-1]) / price_per_month[i-1] * 100
    inflation_per_month.append(inflation)

print(f"Total months: {len(gdp_per_month)}")
print(f"GDP range: ${min(gdp_per_month):.2f} - ${max(gdp_per_month):.2f}")
print(f"Inflation range: {min(inflation_per_month):.2f}% - {max(inflation_per_month):.2f}%")
print(f"Unemployment range: {min(unemployment_per_month):.2f}% - {max(unemployment_per_month):.2f}%")

# Create output directory if it doesn't exist
os.makedirs(output_dir, exist_ok=True)

# Create visualizations
print("Creating visualizations...")
fig, axes = plt.subplots(2, 2, figsize=(15, 12))

months = list(range(1, num_months + 1))

# 1. GDP curve
ax1 = axes[0, 0]
ax1.plot(months, gdp_per_month, marker='o', linewidth=2, markersize=6, color='#2E86AB')
ax1.set_xlabel('Month', fontsize=12)
ax1.set_ylabel('GDP ($)', fontsize=12)
ax1.set_title('GDP over Time', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3)
ax1.set_xticks(months)
# Add value labels on some points
for i in [0, num_months//2, num_months-1]:
    ax1.text(months[i], gdp_per_month[i], f'${gdp_per_month[i]:.0f}',
             ha='center', va='bottom', fontsize=9)

# 2. Inflation rate curve
ax2 = axes[0, 1]
ax2.plot(months, inflation_per_month, marker='s', linewidth=2, markersize=6, color='#A23B72')
ax2.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
ax2.set_xlabel('Month', fontsize=12)
ax2.set_ylabel('Inflation Rate (%)', fontsize=12)
ax2.set_title('Inflation Rate over Time', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3)
ax2.set_xticks(months)

# 3. Unemployment rate curve
ax3 = axes[1, 0]
ax3.plot(months, unemployment_per_month, marker='^', linewidth=2, markersize=8,
         color='#F18F01', markeredgewidth=1.5, markeredgecolor='#F18F01')
ax3.fill_between(months, unemployment_per_month, alpha=0.3, color='#F18F01')
ax3.set_xlabel('Month', fontsize=12)
ax3.set_ylabel('Unemployment Rate (%)', fontsize=12)
ax3.set_title('Unemployment Rate over Time', fontsize=14, fontweight='bold')
ax3.grid(True, alpha=0.3)
ax3.set_xticks(months)
# Adjust y-axis to show detail
max_unemployment = max(unemployment_per_month) if unemployment_per_month else 10
y_limit = max(max_unemployment * 1.5, 10)
ax3.set_ylim([0, y_limit])
# Add value labels on data points
for i, (x, y) in enumerate(zip(months, unemployment_per_month)):
    ax3.text(x, y + y_limit*0.02, f'{y:.1f}%', ha='center', va='bottom', fontsize=8)

# 4. Wealth distribution for all agents
ax4 = axes[1, 1]
colors = plt.cm.viridis(np.linspace(0, 1, num_agents))
for i in range(num_agents):
    agent_id = str(i)
    ax4.plot(months, wealth_per_agent[agent_id], marker='o', linewidth=2,
             markersize=5, label=agent_names[i], color=colors[i], alpha=0.8)

ax4.set_xlabel('Month', fontsize=12)
ax4.set_ylabel('Wealth ($)', fontsize=12)
ax4.set_title('Wealth Distribution (10 Agents)', fontsize=14, fontweight='bold')
ax4.legend(loc='best', fontsize=8, ncol=2)
ax4.grid(True, alpha=0.3)
ax4.set_xticks(months)

plt.tight_layout()
output_path = f'{output_dir}/economic_indicators.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"Saved visualization to: {output_path}")

# Create a detailed summary
print("\n" + "="*60)
print("SIMULATION SUMMARY")
print("="*60)
print(f"Number of agents: {num_agents}")
print(f"Simulation period: {num_months} months")
print("\nAgent Profiles:")
for i in range(num_agents):
    agent = env.get_agent(str(i))
    print(f"  {agent_names[i]}: Age {agent.endogenous.get('age', 'N/A')}, "
          f"City: {agent.endogenous.get('city', 'N/A')}, "
          f"Job: {agent.endogenous.get('job', 'N/A')}")

print(f"\nFinal Economic Indicators:")
print(f"  GDP: ${gdp_per_month[-1]:.2f}")
print(f"  Price: ${price_per_month[-1]:.2f}")
print(f"  Inflation: {inflation_per_month[-1]:.2f}%")
print(f"  Unemployment: {unemployment_per_month[-1]:.2f}%")

print("\nAverage Economic Indicators:")
print(f"  Average GDP: ${np.mean(gdp_per_month):.2f}")
print(f"  Average Inflation: {np.mean(inflation_per_month):.2f}%")
print(f"  Average Unemployment: {np.mean(unemployment_per_month):.2f}%")

print("\nFinal Wealth Distribution:")
for i in range(num_agents):
    agent_id = str(i)
    final_wealth = wealth_per_agent[agent_id][-1]
    initial_wealth = wealth_per_agent[agent_id][0]
    wealth_change = ((final_wealth - initial_wealth) / initial_wealth * 100) if initial_wealth > 0 else 0
    print(f"  {agent_names[i]}: ${final_wealth:.2f} (change: {wealth_change:+.1f}%)")

print("="*60)
print("\nAnalysis complete!")
