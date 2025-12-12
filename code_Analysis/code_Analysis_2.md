# EconAgent Core 代码功能分析文档

## 目录
1. [系统架构总览](#1-系统架构总览)
2. [核心功能模块](#2-核心功能模块)
3. [经济指标与公式](#3-经济指标与公式)
4. [功能关联关系](#4-功能关联关系)
5. [数据流向分析](#5-数据流向分析)
6. [可视化开发建议](#6-可视化开发建议)

---

## 1. 系统架构总览

### 1.1 整体框架设计
EconAgent Core 是一个基于 AI Economist 的经济仿真系统,采用多智能体强化学习框架。

**核心设计理念:**
- **Component-Based Architecture**: 通过组件化设计实现模块化功能
- **Scenario-Driven Simulation**: 场景驱动的仿真框架
- **Agent-Environment Interaction**: 智能体与环境的交互循环

**目录结构:**
```
econagent_core/
├── simulate.py              # 主仿真脚本
├── simulate_utils.py        # 仿真工具函数
├── config.yaml              # 配置文件
└── ai_economist/foundation/
    ├── base/                # 基础框架
    │   ├── base_env.py      # 环境基类
    │   ├── base_component.py # 组件基类
    │   ├── base_agent.py    # 智能体基类
    │   └── world.py         # 世界状态管理
    ├── components/          # 功能组件
    │   ├── simple_labor.py
    │   ├── simple_consumption.py
    │   ├── simple_saving.py
    │   └── redistribution.py
    ├── scenarios/           # 仿真场景
    │   └── one_step_economy/
    └── entities/            # 实体定义
```

### 1.2 核心类层次结构
```
BaseEnvironment (场景基类)
└── OneStepEconomy (经济场景)
    └── 包含多个 Components

BaseComponent (组件基类)
├── SimpleLabor (劳动市场)
├── SimpleConsumption (消费市场)
├── SimpleSaving (储蓄投资)
└── PeriodicBracketTax (税收再分配)

BaseAgent (智能体基类)
├── BasicMobileAgent (移动智能体/经济个体)
└── BasicPlanner (规划者/政府)

World (世界状态)
└── Maps (空间地图管理)
```

---

## 2. 核心功能模块

### 2.1 SimpleLabor (劳动市场组件)
**文件位置:** `components/simple_labor.py`

**功能描述:**
模拟劳动力市场,智能体选择工作时长并根据技能获得收入。

**核心参数:**
```python
num_labor_hours: 168        # 最大工作时长(小时/月,168=7天*24小时)
labor_step: 1              # 劳动步长
payment_max_skill_multiplier: 3  # 技能倍数上限
pareto_param: 4.0          # 技能分布的 Pareto 参数
```

**核心功能实现:**

1. **技能分配** (agent.state['skill']):
```python
# 使用 Pareto 分布生成技能值
pareto_samples = np.random.pareto(pareto_param, size=(1000, num_agents))
clipped_skills = np.minimum(max_skill, (max_skill - 1) * pareto_samples + 1)
skills = sorted_clipped_skills.mean(axis=0)
```

2. **收入计算** (component_step):
```python
hours_worked = action * labor_step
payoff = hours_worked * agent.state["skill"]
agent.income["Coin"] = payoff
agent.inventory["Coin"] += payoff
agent.inventory["Products"] = agent.inventory["Coin"] / price
```

3. **宏观经济指标更新**:
- GDP 计算: `nominal_gdp += total_supply * price`
- 失业率统计: `unemployment += sum(agent_labors < 1)`
- 通胀率计算: `inflation = (this_year_gdp - last_year_gdp) / last_year_gdp`

**输出观察值:**
```python
{
    "skill": normalized_skill,
    "labor": hours_worked,
    "age": agent_age / 60
}
```

**关键公式:**
- **收入公式**: `Income = Hours_Worked × Skill`
- **产出公式**: `Products = Income / Price`
- **名义 GDP**: `Sum(Supply × Price)`
- **实际 GDP**: `Sum(Supply × Price_0)` (使用初始价格)

---

### 2.2 SimpleConsumption (消费市场组件)
**文件位置:** `components/simple_consumption.py`

**功能描述:**
模拟商品消费市场,智能体选择消费比例,影响价格和工资水平。

**核心参数:**
```python
consumption_rate_step: 0.02  # 消费率步长(2%)
max_price_inflation: 0.1     # 最大价格通胀率(10%)
max_wage_inflation: 0.05     # 最大工资通胀率(5%)
```

**核心功能实现:**

1. **消费计算**:
```python
consumption_rate = action * consumption_rate_step
consumption = agent.total_endowment("Coin") * consumption_rate
demand = consumption / price

# 如果供给充足
if total_products >= demand:
    total_products -= demand
    agent.consumption["Coin"] = consumption
else:
    # 供给不足,按比例分配
    consumption = total_products * price
    total_products = 0
    agent.consumption["Coin"] = consumption

agent.inventory["Coin"] -= consumption
agent.consumption["Products"] = consumption / price
```

2. **价格调整机制**:
```python
# 计算供需差异
max_change_rate = (total_demand - last_supply) / max(total_demand, last_supply)

# 价格通胀
if enable_price_change:
    inflation_rate = random.uniform(0, max_change_rate * max_price_inflation)
    new_price = max(price * (1 + inflation_rate), 1)
    world.price.append(new_price)
```

3. **工资调整机制**:
```python
if enable_skill_change:
    for agent in agents:
        wage_change = random.uniform(0, max_change_rate * max_wage_inflation)
        agent.state["skill"] = max(skill * (1 + wage_change), 1)
```

**输出观察值:**
```python
{
    "Consumption Rate": consumption_rate,
    "price": current_price / initial_price  # 标准化价格
}
```

**关键公式:**
- **消费支出**: `Consumption = Wealth × Consumption_Rate`
- **需求量**: `Demand = Consumption / Price`
- **价格调整**: `Price_new = Price_old × (1 + Inflation_Rate)`
- **供需差异率**: `Change_Rate = (Demand - Supply) / max(Demand, Supply)`

---

### 2.3 SimpleSaving (储蓄投资组件)
**文件位置:** `components/simple_saving.py`

**功能描述:**
模拟储蓄利息和中央银行利率政策,实现货币政策调控。

**核心参数:**
```python
period: 12  # 计息周期(月)
```

**核心功能实现:**

1. **利息支付** (每个周期):
```python
if timestep % period == 0:
    for agent in agents:
        saving = agent.total_endowment("Coin")
        interest = interest_rate * saving
        agent.inventory["Coin"] += interest
```

2. **泰勒规则利率调整**:
```python
# 参数设定
natural_rate = 0.01          # 自然利率
target_inflation = 0.02      # 目标通胀率
natural_unemployment = 0.04  # 自然失业率
inflation_coeff = 0.5        # 通胀系数
unemployment_coeff = 0.5     # 失业系数
tau = 1                      # 平滑参数

# 泰勒规则公式
interest_rate = natural_rate + target_inflation + \
                inflation_coeff * (avg_inflation - target_inflation) + \
                unemployment_coeff * (natural_unemployment - avg_unemployment)

interest_rate = max(interest_rate, 0)  # 利率下限为0
```

**输出观察值:**
```python
{
    "Saving Return": interest_rate,
    "wealth": normalized_wealth  # inventory["Coin"] / timestep
}
```

**关键公式:**
- **利息收入**: `Interest = Saving × Interest_Rate`
- **泰勒规则**: `i = r* + π + α(π - π*) + β(u* - u)`
  - i: 名义利率
  - r*: 自然利率
  - π: 实际通胀率
  - π*: 目标通胀率
  - u: 失业率
  - u*: 自然失业率

---

### 2.4 PeriodicBracketTax (税收再分配组件)
**文件位置:** `components/redistribution.py`

**功能描述:**
实现累进税制和一次性再分配,模拟政府财政政策。

**核心参数:**
```python
tax_model: "us-federal-single-filer-2018-scaled"  # 税制模型
period: 1                    # 税收周期
bracket_spacing: "us-federal"  # 税级划分
usd_scaling: 1000.0          # 美元缩放
```

**税级设定 (美国联邦税率 2018):**
```python
bracket_cutoffs = [0, 9700, 39475, 84200, 160725, 204100, 510300] / usd_scaling
tax_rates = [0.1, 0.12, 0.22, 0.24, 0.32, 0.35, 0.37]
```

**核心功能实现:**

1. **税收计算**:
```python
def taxes_due(income):
    # 超过各税级起点的收入
    past_cutoff = max(0, income - bracket_cutoffs)
    # 各税级内的收入
    bin_income = min(bracket_sizes, past_cutoff)
    # 各税级应缴税额
    bin_taxes = marginal_rates * bin_income
    return sum(bin_taxes)
```

2. **征税与再分配**:
```python
def enact_taxes():
    net_tax_revenue = 0

    for agent in agents:
        income = agent.state["production"] - last_coin
        tax_due = taxes_due(income)
        # 实际征税(不超过现金余额)
        effective_tax = min(agent.inventory["Coin"], tax_due)
        agent.inventory["Coin"] -= effective_tax
        net_tax_revenue += effective_tax

    # 平均分配
    lump_sum = net_tax_revenue / n_agents
    for agent in agents:
        agent.inventory["Coin"] += lump_sum
```

**输出观察值:**
```python
# 对每个智能体:
{
    "is_tax_day": 0/1,
    "tax_phase": phase_progress,
    "last_incomes": sorted_incomes,
    "curr_rates": marginal_rates,
    "marginal_rate": current_marginal_rate,
    "tax_paid": tax_amount,
    "lump_sum": redistribution_amount
}
```

**关键公式:**
- **应缴税额**: `Tax = Σ(Income_in_Bracket_i × Rate_i)`
- **边际税率**: `Marginal_Rate = Rate of highest bracket reached`
- **有效税率**: `Effective_Rate = Total_Tax / Income`
- **一次性支付**: `Lump_Sum = Total_Tax_Revenue / N_Agents`

---

### 2.5 OneStepEconomy (经济场景)
**文件位置:** `scenarios/one_step_economy/one_step_economy.py`

**功能描述:**
定义整体经济场景,协调各组件运作,计算奖励函数。

**核心参数:**
```python
agent_reward_type: "isoelastic_coin_minus_labor"  # 智能体效用函数
planner_reward_type: "inv_income_weighted_utility"  # 规划者社会福利函数
isoelastic_etas: [0.5, 0.5]  # 等弹性参数
labor_exponent: 3.5          # 劳动指数
labor_cost: 0.05             # 劳动成本系数
```

**智能体效用函数:**

1. **Isoelastic 效用函数**:
```python
def isoelastic_coin_minus_labor(coin_comps, total_labor, isoelastic_etas, labor_coefficient):
    inventory, consumption = coin_comps
    eta_inv, eta_con = isoelastic_etas

    # 等弹性效用: U = (C^(1-η) - 1) / (1 - η)
    utility_inventory = (inventory**(1 - eta_inv) - 1) / (1 - eta_inv)
    utility_consumption = (consumption**(1 - eta_con) - 1) / (1 - eta_con)

    # 劳动成本
    labor_cost = labor_coefficient * total_labor

    return utility_inventory + utility_consumption - labor_cost
```

2. **Coin minus Labor Cost** (备选):
```python
def coin_minus_labor_cost(coin_comps, total_labor, labor_exponent, labor_coefficient):
    inventory, consumption = coin_comps
    labor_cost = labor_coefficient * (total_labor ** labor_exponent)
    return inventory + consumption - labor_cost
```

**社会福利函数:**

1. **收入加权效用**:
```python
def inv_income_weighted_utility(coin_endowments, utilities):
    # 使用 1/income 作为 Pareto 权重
    pareto_weights = 1 / (coin_endowments + 1e-10)
    normalized_weights = pareto_weights / sum(pareto_weights)

    # 加权平均效用
    social_welfare = sum(normalized_weights * utilities)
    return social_welfare
```

2. **平等×生产率** (备选):
```python
def coin_eq_times_productivity(coin_endowments, equality_weight):
    equality = get_equality(coin_endowments)  # 1 - Gini
    productivity = get_productivity(coin_endowments)  # Total wealth

    return equality_weight * equality + (1 - equality_weight) * productivity
```

---

## 3. 经济指标与公式

### 3.1 宏观经济指标

#### 3.1.1 GDP (国内生产总值)
**名义 GDP:**
```python
nominal_gdp[year] = sum(supply_i * price)
```

**实际 GDP:**
```python
real_gdp[year] = sum(supply_i * price_0)  # price_0 为基期价格
```

**GDP 增长率:**
```python
gdp_growth = (gdp_current - gdp_last) / gdp_last
```

**人均 GDP:**
```python
per_capita_gdp = gdp / n_agents
```

#### 3.1.2 通货膨胀率
**价格通胀:**
```python
# 年度平均价格
year_price = mean(prices[year_start:year_end])
price_inflation = (year_price - last_year_price) / last_year_price
```

**工资通胀:**
```python
year_wage = mean(wages[year_start:year_end])
wage_inflation = (year_wage - last_year_wage) / last_year_wage
```

#### 3.1.3 失业率
**失业人数统计:**
```python
unemployment[year] += sum(agent_labors < 1)  # 工作时长<1视为失业
```

**失业率:**
```python
unemployment_rate = unemployment[year] / (period * n_agents)
```

**失业率变化:**
```python
unemployment_growth = (unemployment_rate - last_unemployment_rate) / last_unemployment_rate
```

#### 3.1.4 利率
**泰勒规则利率:**
```python
i = r_natural + π_target +
    α * (π_actual - π_target) +
    β * (u_natural - u_actual)
```
- 当通胀高于目标时,提高利率抑制需求
- 当失业率高于自然率时,降低利率刺激经济

### 3.2 微观经济指标

#### 3.2.1 收入与财富
**劳动收入:**
```python
income = hours_worked * skill_level
```

**总财富:**
```python
wealth = inventory["Coin"] + escrow["Coin"]
```

**税后收入:**
```python
after_tax_income = income - tax_paid + lump_sum_transfer
```

#### 3.2.2 消费与储蓄
**消费支出:**
```python
consumption_expenditure = wealth * consumption_rate
consumption_quantity = consumption_expenditure / price
```

**储蓄:**
```python
saving = wealth - consumption_expenditure
```

**储蓄率:**
```python
saving_rate = saving / (income + 1e-8)
```

#### 3.2.3 效用指标
**等弹性效用:**
```python
U(c, l) = [inventory^(1-η_inv) - 1] / (1 - η_inv) +
          [consumption^(1-η_con) - 1] / (1 - η_con) -
          λ * labor
```
- η < 1: 风险厌恶
- η = 1: 对数效用
- η > 1: 风险偏好

**劳动成本效用:**
```python
U(c, l) = inventory + consumption - λ * labor^γ
```
- γ > 1: 劳动边际负效用递增

### 3.3 社会福利指标

#### 3.3.1 Gini 系数
**计算公式:**
```python
def get_gini(endowments):
    n = len(endowments)
    diff_matrix = abs(endowments[i] - endowments[j]) for all i,j
    diff_sum = sum(diff_matrix)
    norm = 2 * n * sum(endowments)
    unscaled_gini = diff_sum / (norm + 1e-10)
    gini = unscaled_gini / ((n - 1) / n)
    return gini
```
- Gini = 0: 完全平等
- Gini = 1: 完全不平等

#### 3.3.2 平等指数
```python
equality = 1 - gini
```

#### 3.3.3 生产率
```python
productivity = sum(coin_endowments)
```

#### 3.3.4 社会福利
**收入加权效用:**
```python
SWF = Σ(w_i * U_i)
where w_i = (1/income_i) / Σ(1/income_j)
```
- 低收入者权重更高,体现社会公平偏好

**平等-生产率权衡:**
```python
SWF = α * equality + (1 - α) * productivity
```
- α = 0: 只关注效率
- α = 1: 只关注公平
- 0 < α < 1: 在公平与效率间权衡

---

## 4. 功能关联关系

### 4.1 组件依赖关系图

```
┌─────────────────────────────────────────────────────────┐
│                   OneStepEconomy                        │
│                   (经济场景协调器)                       │
└──────────────────┬──────────────────────────────────────┘
                   │
         ┌─────────┴─────────┐
         │                   │
    ┌────▼────┐         ┌───▼────┐
    │ Agents  │         │Planner │
    │ (经济个体)│         │(政府)  │
    └────┬────┘         └───┬────┘
         │                  │
         └──────┬───────────┘
                │
    ┌───────────┴────────────────────────┐
    │         Component System            │
    │         (组件执行顺序)              │
    └────────────────────────────────────┘
           │        │        │        │
    ┌──────▼──┐ ┌──▼──────┐ ┌▼──────┐ ┌▼────────┐
    │ Simple  │ │Periodic │ │Simple │ │ Simple  │
    │ Labor   │ │Bracket  │ │Consum-│ │ Saving  │
    │         │ │  Tax    │ │ ption │ │         │
    └──┬──────┘ └──┬──────┘ └─┬─────┘ └─┬───────┘
       │           │           │          │
       └───────────┴───────────┴──────────┘
                   │
           ┌───────▼────────┐
           │  World State   │
           │  (全局状态)    │
           └────────────────┘
```

### 4.2 数据流向与依赖

#### 4.2.1 SimpleLabor → 其他组件
**输出数据:**
- `agent.income["Coin"]`: 劳动收入 → 影响 Tax 的税基
- `agent.inventory["Coin"]`: 现金增加 → 影响 Consumption 的消费能力
- `agent.inventory["Products"]`: 产品库存 → 影响效用计算
- `agent.state["skill"]`: 技能水平 → 影响工资水平
- `agent.state["production"]`: 累计产出 → 用于 Tax 计算收入
- `world.total_products`: 总供给 → 影响 Consumption 的市场供给
- `world.nominal_gdp`: 名义GDP → 宏观经济指标
- `world.real_gdp`: 实际GDP → 宏观经济指标
- `world.unemployment`: 失业人数 → 影响 Saving 的利率政策

**依赖数据:**
- `world.price`: 从 Consumption 获取的当前价格
- `world.period`: 从 Scenario 设定的计算周期
- `agent.state["endogenous"]["Labor"]`: 智能体的劳动决策

#### 4.2.2 PeriodicBracketTax → 其他组件
**输出数据:**
- `agent.inventory["Coin"]`: 税后财富 → 影响 Consumption 和 Saving
- Tax metrics: 税收统计 → 用于政策评估
- 收入分配统计 → 影响社会福利计算

**依赖数据:**
- `agent.state["production"]`: 从 Labor 获取的累计产出
- `agent.income["Coin"]`: 从 Labor 获取的收入
- `agent.consumption["Coin"]`: 从 Consumption 获取的消费数据

#### 4.2.3 SimpleConsumption → 其他组件
**输出数据:**
- `agent.consumption["Coin"]`: 消费支出 → 减少财富,影响 Saving
- `agent.consumption["Products"]`: 消费量 → 影响效用计算
- `agent.inventory["Coin"]`: 消费后财富 → 影响下期决策
- `world.total_products`: 剩余供给 → 影响下期价格
- `world.price`: 新价格 → 影响 Labor 的收入价值
- `agent.state["skill"]`: 更新后的工资 → 影响 Labor 的收入
- `world.inflation`: 价格通胀率 → 影响 Saving 的利率政策
- `world.wage_inflation`: 工资通胀率 → 宏观经济指标

**依赖数据:**
- `agent.total_endowment("Coin")`: 总财富
- `world.total_products`: 从 Labor 获取的总供给
- `world.price`: 上期价格
- `agent.state["skill"]`: 从 Labor 获取的技能

#### 4.2.4 SimpleSaving → 其他组件
**输出数据:**
- `agent.inventory["Coin"]`: 利息收入 → 增加财富
- `world.interest_rate`: 新利率 → 影响智能体储蓄决策

**依赖数据:**
- `agent.total_endowment("Coin")`: 总储蓄
- `world.inflation`: 从 Consumption 获取的通胀率
- `world.unemployment`: 从 Labor 获取的失业数据
- `world.period`: 计息周期

### 4.3 执行顺序与因果链

**每个 timestep 的执行顺序:**
```
1. SimpleLabor.component_step()
   ├─ 智能体选择工作时长
   ├─ 计算劳动收入和产出
   ├─ 更新 inventory["Coin"] 和 inventory["Products"]
   └─ 统计 GDP、失业率

2. PeriodicBracketTax.component_step()
   ├─ 如果是税期第1天: 设定税率
   ├─ 如果是税期最后1天:
   │  ├─ 计算应缴税额
   │  ├─ 征收税款
   │  └─ 平均再分配
   └─ 更新税收统计

3. SimpleConsumption.component_step()
   ├─ 智能体选择消费率
   ├─ 计算消费支出和需求
   ├─ 执行消费(减少 inventory 和 total_products)
   ├─ 根据供需调整价格
   └─ 根据供需调整工资

4. SimpleSaving.component_step()
   ├─ 如果是计息周期:
   │  ├─ 支付利息
   │  └─ 使用泰勒规则更新利率
   └─ 无操作(其他时间)

5. Scenario.scenario_step()
   └─ 执行场景特定逻辑(如更新 offer)

6. 生成 observations
   └─ 各组件和场景生成观察值

7. 计算 rewards
   └─ 基于效用函数计算奖励
```

**因果链示例:**
```
智能体工作决策 (Labor action)
  → 收入增加 (income ↑)
    → 产品供给增加 (total_products ↑)
      → 价格可能下降 (price ↓)
        → 工资可能调整 (skill adjustment)
    → 税基增加 (production ↑)
      → 税收增加 (tax_paid ↑)
        → 再分配金额增加 (lump_sum ↑)
    → 财富增加 (inventory["Coin"] ↑)
      → 消费能力提升
        → 可能增加消费 (consumption ↑)
          → 产品供给减少
            → 价格可能上涨
      → 储蓄增加
        → 利息收入增加
```

### 4.4 状态变量依赖矩阵

| 变量 | 被影响 by | 影响 to |
|------|----------|---------|
| agent.inventory["Coin"] | Labor(+), Tax(-/+), Consumption(-), Saving(+) | Consumption, Saving, Tax |
| agent.inventory["Products"] | Labor(+), Consumption(-) | 效用计算 |
| agent.state["skill"] | Consumption(wage adjust) | Labor(income) |
| agent.state["production"] | Labor(+) | Tax(税基) |
| world.total_products | Labor(+), Consumption(-) | Consumption(price adjust) |
| world.price | Consumption(adjust) | Labor(value), Consumption |
| world.interest_rate | Saving(Taylor rule) | Saving(决策), 效用 |
| world.inflation | Consumption(calc) | Saving(Taylor rule) |
| world.unemployment | Labor(calc) | Saving(Taylor rule) |
| world.nominal_gdp | Labor(calc) | 社会福利指标 |
| world.real_gdp | Labor(calc) | 社会福利指标 |

---

## 5. 数据流向分析

### 5.1 智能体状态数据结构

```python
agent.state = {
    "loc": [r, c],              # 位置(本项目未使用空间)
    "inventory": {
        "Coin": float,          # 现金余额
        "Products": float       # 产品库存
    },
    "escrow": {
        "Coin": 0,              # 托管(本项目未使用)
        "Products": 0
    },
    "consumption": {
        "Coin": float,          # 本期消费支出
        "Products": float       # 本期消费量
    },
    "investment": {
        "Coin": 0,              # 投资(预留)
        "Products": 0
    },
    "saving": {
        "Coin": 0,              # 储蓄(预留)
        "Products": 0
    },
    "income": {
        "Coin": float,          # 本期劳动收入
        "Products": 0
    },
    "endogenous": {
        "Labor": float,         # 工作时长
        "Consumption Rate": float,  # 消费率
        "Investment Rate": float,   # 投资率(预留)
        "Saving Rate": float,       # 储蓄率(预留)
        "age": int,             # 年龄
        "name": str,            # 姓名
        "city": str,            # 城市
        "job": str,             # 当前职业
        "offer": str            # 工作邀请
    },
    "skill": float,             # 技能水平/工资率
    "expected skill": float,    # 期望技能
    "production": float         # 累计产出
}
```

### 5.2 世界状态数据结构

```python
world.state = {
    "timestep": int,            # 当前时间步
    "period": int,              # 计算周期(月)
    "n_agents": int,            # 智能体数量

    # 市场状态
    "total_products": float,    # 市场总供给
    "price": [float],           # 价格历史
    "wage": [float],            # 工资历史
    "interest_rate": [float],   # 利率历史

    # 宏观经济指标
    "nominal_gdp": [float],     # 名义GDP(按年)
    "real_gdp": [float],        # 实际GDP(按年)
    "unemployment": [int],      # 失业人数(按年)
    "inflation": [float],       # 价格通胀率(年度)
    "wage_inflation": [float],  # 工资通胀率(年度)
    "unemployment_rate_inflation": [float],  # 失业率变化
    "nominal_gdp_inflation": [float],        # 名义GDP增长率
    "real_gdp_inflation": [float],           # 实际GDP增长率

    # 配置参数
    "productivity_per_labor": float,  # 单位劳动生产率
    "enable_skill_change": bool,      # 启用工资调整
    "enable_price_change": bool       # 启用价格调整
}
```

### 5.3 观察空间结构

**移动智能体观察 (agent obs):**
```python
obs = {
    # from SimpleLabor
    "SimpleLabor-skill": normalized_skill,
    "SimpleLabor-labor": hours_worked,
    "SimpleLabor-age": age / 60,

    # from SimpleConsumption
    "SimpleConsumption-Consumption Rate": consumption_rate,
    "SimpleConsumption-price": price / initial_price,

    # from SimpleSaving
    "SimpleSaving-Saving Return": interest_rate,
    "SimpleSaving-wealth": wealth / timestep,

    # from PeriodicBracketTax
    "PeriodicBracketTax-is_tax_day": 0/1,
    "PeriodicBracketTax-is_first_day": 0/1,
    "PeriodicBracketTax-tax_phase": phase,
    "PeriodicBracketTax-last_incomes": sorted_incomes,
    "PeriodicBracketTax-curr_rates": tax_rates,
    "PeriodicBracketTax-marginal_rate": marginal_rate,

    # from Scenario
    "world-time": timestep / episode_length
}
```

**规划者观察 (planner obs):**
```python
obs = {
    # from Scenario
    "world-normalized_per_capita_productivity": productivity,
    "world-equality": equality,
    "world-normalized_per_capita_cum_pretax_income": income,
    "world-normalized_per_capita_consumption": consumption,
    "world-normalized_per_capita_investment": investment,
    "world-normalized_per_capita_saving": saving,
    "world-time": timestep / episode_length,

    # from PeriodicBracketTax
    "PeriodicBracketTax-is_tax_day": 0/1,
    "PeriodicBracketTax-is_first_day": 0/1,
    "PeriodicBracketTax-tax_phase": phase,
    "PeriodicBracketTax-last_incomes": sorted_incomes,
    "PeriodicBracketTax-last_consumption": sorted_consumption,
    "PeriodicBracketTax-last_investment": sorted_investment,
    "PeriodicBracketTax-last_saving": sorted_saving,
    "PeriodicBracketTax-curr_rates": tax_rates,

    # 每个智能体的详细信息
    "PeriodicBracketTax-p0": {...},  # agent 0的税收信息
    "PeriodicBracketTax-p1": {...},  # agent 1的税收信息
    ...
}
```

### 5.4 动作空间结构

**移动智能体动作 (multi_action_mode):**
```python
actions = [
    labor_action,       # 0-168: 工作时长选择
    consumption_action  # 0-50: 消费率选择(0-100%,步长2%)
]
```

**规划者动作 (tax_model="model_wrapper"):**
```python
actions = [
    tax_rate_bracket_0,  # 第0税级的税率索引
    tax_rate_bracket_1,  # 第1税级的税率索引
    ...
    tax_rate_bracket_6   # 第6税级的税率索引
]
# 每个动作从离散税率中选择: [0.0, 0.05, 0.10, ..., 1.0]
```

### 5.5 关键数据传递时序图

```
Time: t=0 (reset)
├─ Scenario.reset_starting_layout()
├─ Scenario.reset_agent_states()
│  └─ 初始化 agent.state
├─ Components.reset()
│  ├─ SimpleLabor.reset()
│  │  └─ 分配 agent.state["skill"]
│  ├─ Tax.reset()
│  ├─ Consumption.reset()
│  └─ Saving.reset()
└─ Scenario.additional_reset_steps()
   └─ 初始化 world 状态

Time: t (每个step)
├─ Components.component_step() [按注册顺序]
│  │
│  ├─ SimpleLabor.component_step()
│  │  ├─ 读取: agent.action, world.price
│  │  └─ 写入: agent.income, agent.inventory,
│  │            agent.state["production"], world.total_products,
│  │            world.nominal_gdp, world.real_gdp, world.unemployment
│  │
│  ├─ PeriodicBracketTax.component_step()
│  │  ├─ 读取: agent.state["production"], planner.action
│  │  └─ 写入: agent.inventory["Coin"] (税后),
│  │            tax statistics
│  │
│  ├─ SimpleConsumption.component_step()
│  │  ├─ 读取: agent.action, agent.inventory,
│  │  │        world.total_products, world.price
│  │  └─ 写入: agent.consumption, agent.inventory["Coin"],
│  │            world.total_products, world.price,
│  │            agent.state["skill"], world.inflation, world.wage_inflation
│  │
│  └─ SimpleSaving.component_step()
│     ├─ 读取: agent.inventory, world.inflation,
│     │        world.unemployment, world.period
│     └─ 写入: agent.inventory["Coin"] (利息),
│               world.interest_rate
│
├─ Scenario.scenario_step()
│  └─ 更新 agent.state["endogenous"]["offer"]
│
├─ generate_observations()
│  └─ 各组件和场景提供观察值
│
└─ compute_reward()
   └─ 基于当前状态计算效用和社会福利
```

---

## 6. 可视化开发建议

### 6.1 宏观经济指标仪表盘

**推荐可视化内容:**

1. **GDP 趋势图**
   - X轴: 时间(月/年)
   - Y轴: GDP值
   - 双线图: 名义GDP vs 实际GDP
   - 数据来源: `world.nominal_gdp`, `world.real_gdp`

2. **通胀率面板**
   - 价格通胀率曲线: `world.inflation`
   - 工资通胀率曲线: `world.wage_inflation`
   - 目标通胀线: 2%
   - 时间序列图

3. **失业率监控**
   - 当前失业率: `world.unemployment[year] / (period * n_agents)`
   - 自然失业率基准线: 4%
   - 失业率变化: `world.unemployment_rate_inflation`
   - 柱状图 + 折线图

4. **利率政策**
   - 利率历史: `world.interest_rate`
   - 泰勒规则分解:
     - 自然利率部分: 1%
     - 通胀部分: 0.5 * (π - 2%)
     - 失业部分: 0.5 * (4% - u)
   - 堆叠面积图

5. **价格与工资**
   - 价格指数: `world.price` (基期=100)
   - 工资指数: `world.wage`
   - 双轴折线图

**实现代码示例:**
```python
import matplotlib.pyplot as plt
import numpy as np

def plot_macro_dashboard(dense_log):
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))

    # 1. GDP趋势
    timesteps = range(len(dense_log['world']))
    nominal_gdp = [w.get('Nominal GDP', 0) for w in dense_log['world']]
    real_gdp = [w.get('Real GDP', 0) for w in dense_log['world']]

    axes[0, 0].plot(timesteps, nominal_gdp, label='Nominal GDP')
    axes[0, 0].plot(timesteps, real_gdp, label='Real GDP')
    axes[0, 0].set_title('GDP Trends')
    axes[0, 0].set_xlabel('Month')
    axes[0, 0].set_ylabel('GDP')
    axes[0, 0].legend()
    axes[0, 0].grid(True)

    # 2. 通胀率
    inflation = [w.get('Price Inflation', 0) for w in dense_log['world']]
    wage_inflation = [w.get('Wage Inflation', 0) for w in dense_log['world']]

    axes[0, 1].plot(timesteps, inflation, label='Price Inflation')
    axes[0, 1].plot(timesteps, wage_inflation, label='Wage Inflation')
    axes[0, 1].axhline(y=0.02, color='r', linestyle='--', label='Target (2%)')
    axes[0, 1].set_title('Inflation Rates')
    axes[0, 1].set_xlabel('Month')
    axes[0, 1].set_ylabel('Rate')
    axes[0, 1].legend()
    axes[0, 1].grid(True)

    # 3. 失业率
    unemployment_rate = [w.get('Unemployment Rate', 0) for w in dense_log['world']]

    axes[0, 2].plot(timesteps, unemployment_rate, label='Unemployment Rate')
    axes[0, 2].axhline(y=0.04, color='r', linestyle='--', label='Natural Rate (4%)')
    axes[0, 2].set_title('Unemployment Rate')
    axes[0, 2].set_xlabel('Month')
    axes[0, 2].set_ylabel('Rate')
    axes[0, 2].legend()
    axes[0, 2].grid(True)

    # 4. 利率
    interest_rate = [w.get('Interest Rate', 0) for w in dense_log['world']]

    axes[1, 0].plot(timesteps, interest_rate)
    axes[1, 0].set_title('Interest Rate (Taylor Rule)')
    axes[1, 0].set_xlabel('Month')
    axes[1, 0].set_ylabel('Rate')
    axes[1, 0].grid(True)

    # 5. 价格指数
    price = [w.get('Price', 1) for w in dense_log['world']]
    price_index = [p / price[0] * 100 for p in price]

    axes[1, 1].plot(timesteps, price_index)
    axes[1, 1].set_title('Price Index (Base=100)')
    axes[1, 1].set_xlabel('Month')
    axes[1, 1].set_ylabel('Index')
    axes[1, 1].grid(True)

    # 6. 产品市场
    total_products = [w.get('#Products', 0) for w in dense_log['world']]

    axes[1, 2].plot(timesteps, total_products)
    axes[1, 2].set_title('Total Products Supply')
    axes[1, 2].set_xlabel('Month')
    axes[1, 2].set_ylabel('Quantity')
    axes[1, 2].grid(True)

    plt.tight_layout()
    return fig
```

### 6.2 微观个体行为分析

**推荐可视化内容:**

1. **收入分布**
   - 直方图: 智能体收入分布
   - 洛伦兹曲线: 累计收入份额
   - Gini系数: 不平等程度
   - 数据来源: `dense_log['states'][t][agent_id]['production']`

2. **财富分布**
   - 箱线图: 各分位数财富
   - 时间演化: 财富分布的动态变化
   - 数据来源: `states[agent_id].inventory["Coin"]`

3. **消费模式**
   - 散点图: 收入 vs 消费
   - 消费率分布
   - 边际消费倾向: ΔC/ΔY
   - 数据来源: `states[agent_id].consumption["Coin"]`

4. **劳动供给**
   - 工作时长分布直方图
   - 技能 vs 工作时长散点图
   - 劳动参与率: 工作人数/总人数
   - 数据来源: `states[agent_id].endogenous["Labor"]`

5. **税收负担**
   - 税率 vs 收入分组
   - 有效税率分布
   - 税后基尼系数变化
   - 数据来源: `dense_log['PeriodicTax-tax']`

**实现代码示例:**
```python
def plot_micro_analysis(dense_log, timestep):
    states = dense_log['states'][timestep]
    n_agents = len(states) - 1  # 排除planner

    fig, axes = plt.subplots(2, 3, figsize=(18, 10))

    # 收集数据
    incomes = []
    wealths = []
    consumptions = []
    labors = []
    skills = []

    for agent_id in range(n_agents):
        agent_state = states[str(agent_id)]
        incomes.append(agent_state.get('production', 0))
        wealths.append(agent_state.get('inventory', {}).get('Coin', 0))
        consumptions.append(agent_state.get('consumption', {}).get('Coin', 0))
        labors.append(agent_state.get('endogenous', {}).get('Labor', 0))
        skills.append(agent_state.get('skill', 0))

    # 1. 收入分布
    axes[0, 0].hist(incomes, bins=20, edgecolor='black')
    axes[0, 0].set_title(f'Income Distribution (t={timestep})')
    axes[0, 0].set_xlabel('Income')
    axes[0, 0].set_ylabel('Frequency')
    axes[0, 0].grid(True, alpha=0.3)

    # 2. 洛伦兹曲线
    sorted_incomes = np.sort(incomes)
    cumsum_incomes = np.cumsum(sorted_incomes)
    lorenz_curve = cumsum_incomes / cumsum_incomes[-1]
    cumsum_pop = np.linspace(0, 1, len(lorenz_curve))

    axes[0, 1].plot(cumsum_pop, lorenz_curve, label='Lorenz Curve')
    axes[0, 1].plot([0, 1], [0, 1], 'r--', label='Perfect Equality')

    # 计算Gini
    gini = 2 * (0.5 - np.trapz(lorenz_curve, cumsum_pop))
    axes[0, 1].set_title(f'Lorenz Curve (Gini={gini:.3f})')
    axes[0, 1].set_xlabel('Cumulative Population')
    axes[0, 1].set_ylabel('Cumulative Income Share')
    axes[0, 1].legend()
    axes[0, 1].grid(True)

    # 3. 财富箱线图
    axes[0, 2].boxplot(wealths, vert=True)
    axes[0, 2].set_title('Wealth Distribution')
    axes[0, 2].set_ylabel('Wealth')
    axes[0, 2].grid(True, alpha=0.3)

    # 4. 收入vs消费
    axes[1, 0].scatter(incomes, consumptions, alpha=0.5)
    axes[1, 0].set_title('Income vs Consumption')
    axes[1, 0].set_xlabel('Income')
    axes[1, 0].set_ylabel('Consumption')
    axes[1, 0].grid(True, alpha=0.3)

    # 添加拟合线
    if len(incomes) > 1:
        z = np.polyfit(incomes, consumptions, 1)
        p = np.poly1d(z)
        axes[1, 0].plot(incomes, p(incomes), "r--", alpha=0.8,
                       label=f'MPC={z[0]:.3f}')
        axes[1, 0].legend()

    # 5. 技能vs工作时长
    axes[1, 1].scatter(skills, labors, alpha=0.5)
    axes[1, 1].set_title('Skill vs Labor Supply')
    axes[1, 1].set_xlabel('Skill Level')
    axes[1, 1].set_ylabel('Hours Worked')
    axes[1, 1].grid(True, alpha=0.3)

    # 6. 工作时长分布
    axes[1, 2].hist(labors, bins=20, edgecolor='black')
    axes[1, 2].set_title('Labor Supply Distribution')
    axes[1, 2].set_xlabel('Hours Worked')
    axes[1, 2].set_ylabel('Frequency')
    axes[1, 2].grid(True, alpha=0.3)

    plt.tight_layout()
    return fig
```

### 6.3 政策效果评估

**推荐可视化内容:**

1. **税收累进性**
   - X轴: 收入分位数
   - Y轴: 边际税率和有效税率
   - 双线图对比
   - 数据来源: tax schedules, effective rates

2. **再分配效果**
   - 税前Gini vs 税后Gini
   - 收入五分位数的税负和转移支付
   - 数据来源: tax_paid, lump_sum

3. **效率-公平权衡**
   - 散点图: 不同税率下的(生产率, 平等性)
   - 帕累托前沿
   - 社会福利等高线

4. **利率政策效果**
   - 利率变化 vs 储蓄率变化
   - 利率变化 vs 消费变化
   - 时滞效应分析

**实现代码示例:**
```python
def plot_policy_effects(dense_log):
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # 1. 税收累进性
    tax_data = dense_log.get('PeriodicTax-tax', [])
    if tax_data:
        last_tax = [t for t in tax_data if t][-1]

        incomes = []
        marginal_rates = []
        effective_rates = []

        for agent_id in sorted([k for k in last_tax.keys() if k.isdigit()]):
            incomes.append(last_tax[agent_id]['income'])
            marginal_rates.append(last_tax[agent_id]['marginal_rate'])
            effective_rates.append(last_tax[agent_id]['effective_rate'])

        # 按收入排序
        sorted_indices = np.argsort(incomes)
        sorted_incomes = np.array(incomes)[sorted_indices]
        sorted_marginal = np.array(marginal_rates)[sorted_indices]
        sorted_effective = np.array(effective_rates)[sorted_indices]

        axes[0, 0].plot(sorted_incomes, sorted_marginal,
                       label='Marginal Rate', linewidth=2)
        axes[0, 0].plot(sorted_incomes, sorted_effective,
                       label='Effective Rate', linewidth=2)
        axes[0, 0].set_title('Tax Progressivity')
        axes[0, 0].set_xlabel('Income')
        axes[0, 0].set_ylabel('Tax Rate')
        axes[0, 0].legend()
        axes[0, 0].grid(True)

    # 2. 再分配效果
    timesteps = range(len(dense_log['states']))
    pre_tax_gini = []
    post_tax_gini = []

    for t in timesteps:
        states = dense_log['states'][t]
        n_agents = len(states) - 1

        pre_tax_incomes = []
        post_tax_wealths = []

        for agent_id in range(n_agents):
            agent_state = states[str(agent_id)]
            pre_tax_incomes.append(agent_state.get('production', 0))
            post_tax_wealths.append(
                agent_state.get('inventory', {}).get('Coin', 0)
            )

        # 计算Gini
        def gini(x):
            x = np.array(x)
            n = len(x)
            if n == 0 or np.sum(x) == 0:
                return 0
            x_sorted = np.sort(x)
            cumsum = np.cumsum(x_sorted)
            return 1 - (2 / (n + 1)) * np.sum(cumsum / (np.sum(x) + 1e-10))

        pre_tax_gini.append(gini(pre_tax_incomes))
        post_tax_gini.append(gini(post_tax_wealths))

    axes[0, 1].plot(timesteps, pre_tax_gini, label='Pre-tax Gini')
    axes[0, 1].plot(timesteps, post_tax_gini, label='Post-tax Gini')
    axes[0, 1].set_title('Redistribution Effect')
    axes[0, 1].set_xlabel('Month')
    axes[0, 1].set_ylabel('Gini Coefficient')
    axes[0, 1].legend()
    axes[0, 1].grid(True)

    # 3. 效率-公平权衡
    productivity = []
    equality = []

    for t in timesteps:
        states = dense_log['states'][t]
        n_agents = len(states) - 1

        wealths = []
        for agent_id in range(n_agents):
            agent_state = states[str(agent_id)]
            wealths.append(
                agent_state.get('inventory', {}).get('Coin', 0)
            )

        productivity.append(np.sum(wealths))
        equality.append(1 - gini(wealths))

    sc = axes[1, 0].scatter(productivity, equality,
                           c=timesteps, cmap='viridis', alpha=0.6)
    axes[1, 0].set_title('Efficiency-Equity Tradeoff')
    axes[1, 0].set_xlabel('Total Productivity')
    axes[1, 0].set_ylabel('Equality (1-Gini)')
    plt.colorbar(sc, ax=axes[1, 0], label='Month')
    axes[1, 0].grid(True)

    # 4. 利率vs储蓄
    interest_rates = []
    avg_savings = []

    for t, world_state in enumerate(dense_log['world']):
        ir = world_state.get('Interest Rate')
        if ir is not None:
            interest_rates.append(ir)

            states = dense_log['states'][t]
            n_agents = len(states) - 1

            total_saving = 0
            for agent_id in range(n_agents):
                agent_state = states[str(agent_id)]
                total_saving += agent_state.get('inventory', {}).get('Coin', 0)

            avg_savings.append(total_saving / n_agents)

    if interest_rates:
        ax1 = axes[1, 1]
        ax2 = ax1.twinx()

        ax1.plot(interest_rates, 'b-', label='Interest Rate')
        ax2.plot(avg_savings, 'r-', label='Avg Savings')

        ax1.set_title('Interest Rate vs Savings')
        ax1.set_xlabel('Month')
        ax1.set_ylabel('Interest Rate', color='b')
        ax2.set_ylabel('Avg Savings', color='r')

        ax1.tick_params(axis='y', labelcolor='b')
        ax2.tick_params(axis='y', labelcolor='r')

        ax1.grid(True)

    plt.tight_layout()
    return fig
```

### 6.4 动态演化可视化

**推荐可视化内容:**

1. **热力图时序动画**
   - 收入/财富分布的时间演化
   - 使用seaborn heatmap
   - 按时间步更新

2. **网络图**
   - 智能体间的经济关系
   - 节点大小: 财富
   - 节点颜色: 收入
   - 边: 市场交易流

3. **3D曲面图**
   - X轴: 时间
   - Y轴: 智能体(按收入排序)
   - Z轴: 财富/消费/效用
   - 观察跨期演化

**实现代码示例:**
```python
def create_evolution_animation(dense_log):
    import matplotlib.animation as animation
    from matplotlib.animation import FuncAnimation

    fig, ax = plt.subplots(figsize=(10, 6))

    # 准备数据
    timesteps = len(dense_log['states'])
    n_agents = len(dense_log['states'][0]) - 1

    wealth_matrix = np.zeros((timesteps, n_agents))

    for t in range(timesteps):
        states = dense_log['states'][t]
        for agent_id in range(n_agents):
            agent_state = states[str(agent_id)]
            wealth_matrix[t, agent_id] = agent_state.get(
                'inventory', {}
            ).get('Coin', 0)

    # 按最终财富排序智能体
    final_wealth_order = np.argsort(wealth_matrix[-1, :])
    wealth_matrix_sorted = wealth_matrix[:, final_wealth_order]

    # 初始化热力图
    im = ax.imshow(wealth_matrix_sorted.T, aspect='auto',
                   cmap='YlOrRd', interpolation='nearest')
    ax.set_xlabel('Month')
    ax.set_ylabel('Agent (sorted by final wealth)')
    ax.set_title('Wealth Evolution Heatmap')
    plt.colorbar(im, ax=ax, label='Wealth')

    return fig

def create_3d_surface(dense_log):
    from mpl_toolkits.mplot3d import Axes3D

    fig = plt.figure(figsize=(12, 8))
    ax = fig.add_subplot(111, projection='3d')

    # 准备数据
    timesteps = len(dense_log['states'])
    n_agents = len(dense_log['states'][0]) - 1

    X = np.arange(timesteps)
    Y = np.arange(n_agents)
    X, Y = np.meshgrid(X, Y)

    Z = np.zeros_like(X, dtype=float)

    for t in range(timesteps):
        states = dense_log['states'][t]
        for agent_id in range(n_agents):
            agent_state = states[str(agent_id)]
            Z[agent_id, t] = agent_state.get('inventory', {}).get('Coin', 0)

    # 绘制曲面
    surf = ax.plot_surface(X, Y, Z, cmap='coolwarm',
                          linewidth=0, antialiased=True, alpha=0.8)

    ax.set_xlabel('Month')
    ax.set_ylabel('Agent ID')
    ax.set_zlabel('Wealth')
    ax.set_title('3D Wealth Evolution')

    fig.colorbar(surf, ax=ax, shrink=0.5, aspect=5)

    return fig
```

### 6.5 交互式仪表盘

**使用 Plotly Dash 或 Streamlit 构建:**

```python
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def create_interactive_dashboard(dense_log):
    st.title('EconAgent 经济仿真监控面板')

    # 侧边栏控件
    st.sidebar.header('控制面板')

    timestep = st.sidebar.slider(
        '选择时间步',
        0, len(dense_log['states'])-1,
        len(dense_log['states'])-1
    )

    metric_choice = st.sidebar.selectbox(
        '选择指标',
        ['Wealth', 'Income', 'Consumption', 'Labor']
    )

    # 主面板
    col1, col2 = st.columns(2)

    with col1:
        st.subheader('宏观经济指标')

        # GDP图表
        timesteps = range(len(dense_log['world']))
        nominal_gdp = [w.get('Nominal GDP', 0) for w in dense_log['world']]

        fig_gdp = go.Figure()
        fig_gdp.add_trace(go.Scatter(
            x=list(timesteps),
            y=nominal_gdp,
            mode='lines',
            name='Nominal GDP'
        ))
        fig_gdp.update_layout(
            title='GDP Trend',
            xaxis_title='Month',
            yaxis_title='GDP'
        )
        st.plotly_chart(fig_gdp, use_container_width=True)

    with col2:
        st.subheader('微观分布')

        # 当前时间步的分布
        states = dense_log['states'][timestep]
        n_agents = len(states) - 1

        values = []
        for agent_id in range(n_agents):
            agent_state = states[str(agent_id)]
            if metric_choice == 'Wealth':
                values.append(agent_state.get('inventory', {}).get('Coin', 0))
            elif metric_choice == 'Income':
                values.append(agent_state.get('production', 0))
            elif metric_choice == 'Consumption':
                values.append(agent_state.get('consumption', {}).get('Coin', 0))
            elif metric_choice == 'Labor':
                values.append(agent_state.get('endogenous', {}).get('Labor', 0))

        fig_dist = go.Figure()
        fig_dist.add_trace(go.Histogram(
            x=values,
            nbinsx=20,
            name=metric_choice
        ))
        fig_dist.update_layout(
            title=f'{metric_choice} Distribution (t={timestep})',
            xaxis_title=metric_choice,
            yaxis_title='Frequency'
        )
        st.plotly_chart(fig_dist, use_container_width=True)

    # 底部统计表
    st.subheader('关键统计指标')

    metrics_df = pd.DataFrame({
        'Indicator': ['Mean', 'Median', 'Std', 'Gini', 'Max', 'Min'],
        'Value': [
            np.mean(values),
            np.median(values),
            np.std(values),
            calculate_gini(values),
            np.max(values),
            np.min(values)
        ]
    })

    st.table(metrics_df.style.format({'Value': '{:.2f}'}))

    return

# 辅助函数
def calculate_gini(x):
    x = np.array(x)
    n = len(x)
    if n == 0 or np.sum(x) == 0:
        return 0
    x_sorted = np.sort(x)
    cumsum = np.cumsum(x_sorted)
    return 1 - (2 / (n + 1)) * np.sum(cumsum / (np.sum(x) + 1e-10))
```

### 6.6 可视化数据提取工具

**创建统一的数据提取接口:**

```python
class EconDataExtractor:
    """从 dense_log 中提取和预处理可视化数据"""

    def __init__(self, dense_log):
        self.dense_log = dense_log
        self.n_timesteps = len(dense_log['states'])
        self.n_agents = len(dense_log['states'][0]) - 1

    def get_macro_timeseries(self):
        """提取宏观经济时间序列"""
        data = {
            'timestep': [],
            'nominal_gdp': [],
            'real_gdp': [],
            'price': [],
            'interest_rate': [],
            'unemployment_rate': [],
            'inflation': [],
            'wage_inflation': []
        }

        for t, world_state in enumerate(self.dense_log['world']):
            data['timestep'].append(t)
            data['nominal_gdp'].append(world_state.get('Nominal GDP', 0))
            data['real_gdp'].append(world_state.get('Real GDP', 0))
            data['price'].append(world_state.get('Price', 0))
            data['interest_rate'].append(world_state.get('Interest Rate', 0))
            data['unemployment_rate'].append(world_state.get('Unemployment Rate', 0))
            data['inflation'].append(world_state.get('Price Inflation', 0))
            data['wage_inflation'].append(world_state.get('Wage Inflation', 0))

        return pd.DataFrame(data)

    def get_micro_panel(self):
        """提取微观面板数据"""
        data = {
            'timestep': [],
            'agent_id': [],
            'wealth': [],
            'income': [],
            'consumption': [],
            'labor': [],
            'skill': [],
            'tax_paid': [],
            'lump_sum': []
        }

        for t in range(self.n_timesteps):
            states = self.dense_log['states'][t]

            for agent_id in range(self.n_agents):
                agent_state = states[str(agent_id)]

                data['timestep'].append(t)
                data['agent_id'].append(agent_id)
                data['wealth'].append(
                    agent_state.get('inventory', {}).get('Coin', 0)
                )
                data['income'].append(agent_state.get('production', 0))
                data['consumption'].append(
                    agent_state.get('consumption', {}).get('Coin', 0)
                )
                data['labor'].append(
                    agent_state.get('endogenous', {}).get('Labor', 0)
                )
                data['skill'].append(agent_state.get('skill', 0))

                # 税收数据可能不是每个timestep都有
                tax_data = self.dense_log.get('PeriodicTax-tax', [])
                if t < len(tax_data) and tax_data[t]:
                    agent_tax = tax_data[t].get(str(agent_id), {})
                    data['tax_paid'].append(agent_tax.get('tax_paid', 0))
                    data['lump_sum'].append(agent_tax.get('lump_sum', 0))
                else:
                    data['tax_paid'].append(0)
                    data['lump_sum'].append(0)

        return pd.DataFrame(data)

    def get_distribution_snapshot(self, timestep, metric='wealth'):
        """获取某时刻的分布快照"""
        states = self.dense_log['states'][timestep]

        values = []
        agent_ids = []

        for agent_id in range(self.n_agents):
            agent_state = states[str(agent_id)]
            agent_ids.append(agent_id)

            if metric == 'wealth':
                values.append(agent_state.get('inventory', {}).get('Coin', 0))
            elif metric == 'income':
                values.append(agent_state.get('production', 0))
            elif metric == 'consumption':
                values.append(agent_state.get('consumption', {}).get('Coin', 0))
            elif metric == 'labor':
                values.append(agent_state.get('endogenous', {}).get('Labor', 0))
            elif metric == 'skill':
                values.append(agent_state.get('skill', 0))

        return pd.DataFrame({
            'agent_id': agent_ids,
            metric: values
        })

    def calculate_inequality_metrics(self, timestep):
        """计算不平等指标"""
        df = self.get_distribution_snapshot(timestep, 'wealth')
        wealths = df['wealth'].values

        # Gini系数
        gini = self._gini(wealths)

        # 十分位数比率
        sorted_wealth = np.sort(wealths)
        n = len(sorted_wealth)
        p90 = sorted_wealth[int(n * 0.9)]
        p10 = sorted_wealth[int(n * 0.1)]
        p90_p10_ratio = p90 / (p10 + 1e-10)

        # 顶部1%份额
        top1_threshold = sorted_wealth[int(n * 0.99)]
        top1_share = np.sum(wealths[wealths >= top1_threshold]) / np.sum(wealths)

        return {
            'gini': gini,
            'p90_p10_ratio': p90_p10_ratio,
            'top1_share': top1_share
        }

    @staticmethod
    def _gini(x):
        x = np.array(x)
        n = len(x)
        if n == 0 or np.sum(x) == 0:
            return 0
        x_sorted = np.sort(x)
        cumsum = np.cumsum(x_sorted)
        return 1 - (2 / (n + 1)) * np.sum(cumsum / (np.sum(x) + 1e-10))

# 使用示例
"""
import pickle

# 加载dense_log
with open('dense_log.pkl', 'rb') as f:
    dense_log = pickle.load(f)

# 创建提取器
extractor = EconDataExtractor(dense_log)

# 提取数据
macro_df = extractor.get_macro_timeseries()
micro_df = extractor.get_micro_panel()

# 保存为CSV
macro_df.to_csv('macro_timeseries.csv', index=False)
micro_df.to_csv('micro_panel.csv', index=False)

# 绘图
import matplotlib.pyplot as plt

plt.figure(figsize=(12, 6))
plt.plot(macro_df['timestep'], macro_df['nominal_gdp'])
plt.title('Nominal GDP Over Time')
plt.xlabel('Month')
plt.ylabel('GDP')
plt.grid(True)
plt.savefig('gdp_trend.png', dpi=300, bbox_inches='tight')
"""
```

---

## 7. 模拟运行流程总结

### 7.1 完整的仿真循环

```python
# 伪代码展示完整流程
def run_simulation(config):
    # 1. 初始化环境
    env = OneStepEconomy(**config['env'])

    # 2. 重置环境
    obs = env.reset()
    # reset过程:
    # - reset_starting_layout()
    # - reset_agent_states() -> 初始化智能体状态
    # - components.reset() -> 初始化组件(分配技能等)
    # - additional_reset_steps() -> 初始化world状态

    # 3. 仿真循环
    for episode in range(episode_length):
        # 3.1 获取动作
        if policy == 'gpt':
            actions = gpt_actions(env, obs)  # GPT决策
        elif policy == 'complex':
            actions = complex_actions(env, obs)  # 规则决策
        else:
            actions = rl_policy.get_actions(obs)  # RL决策

        # 3.2 执行一步
        obs, rewards, done, info = env.step(actions)
        # step过程:
        # - 解析actions -> agent.action
        # - SimpleLabor.component_step()
        # - PeriodicBracketTax.component_step()
        # - SimpleConsumption.component_step()
        # - SimpleSaving.component_step()
        # - scenario_step()
        # - generate_observations()
        # - compute_reward()

        # 3.3 记录数据
        if done['__all__']:
            dense_log = env.previous_episode_dense_log
            metrics = env.previous_episode_metrics
            # 保存数据
            save_data(dense_log, metrics)

    return dense_log, metrics
```

### 7.2 关键配置参数

**环境配置 (config.yaml):**
```yaml
env:
  n_agents: 100                    # 智能体数量
  episode_length: 240              # 仿真时长(月)
  period: 12                       # 年周期

  # 劳动市场
  labor_step: 168                  # 工作步长
  num_labor_hours: 168             # 最大工作时长
  payment_max_skill_multiplier: 950  # 技能倍数
  pareto_param: 8                  # 技能分布参数

  # 消费市场
  consumption_rate_step: 0.02      # 消费率步长
  max_price_inflation: 0.1         # 最大价格通胀
  max_wage_inflation: 0.05         # 最大工资通胀
  enable_price_change: true        # 启用价格调整
  enable_skill_change: true        # 启用工资调整

  # 税收
  tax_model: "us-federal-single-filer-2018-scaled"
  bracket_spacing: "us-federal"
  usd_scaling: 12

  # 奖励函数
  agent_reward_type: "isoelastic_coin_minus_labor"
  planner_reward_type: "inv_income_weighted_utility"
  isoelastic_etas: [0.5, 0.5]
  labor_cost: 1
  labor_exponent: 2
```

---

## 8. 后续开发建议

### 8.1 优先级1: 数据提取和基础可视化
1. 实现 `EconDataExtractor` 类
2. 创建宏观指标仪表盘 (GDP, 通胀, 失业率, 利率)
3. 创建微观分布图 (收入, 财富, 消费)
4. 实现洛伦兹曲线和Gini系数计算

### 8.2 优先级2: 政策分析工具
1. 税收累进性可视化
2. 再分配效果评估
3. 效率-公平权衡分析
4. 利率政策效果追踪

### 8.3 优先级3: 交互式工具
1. 使用 Streamlit 构建交互式仪表盘
2. 实现时间步滑块,动态查看演化
3. 添加指标选择器
4. 支持多次运行对比

### 8.4 优先级4: 高级可视化
1. 3D演化曲面图
2. 热力图动画
3. 网络关系图
4. 帕累托前沿拟合

### 8.5 扩展功能建议
1. **添加新组件**:
   - Investment组件: 实现资本积累
   - Education组件: 技能提升机制
   - Trade组件: 智能体间交易

2. **丰富场景**:
   - 多部门经济
   - 开放经济(进出口)
   - 金融市场(股票债券)

3. **优化算法**:
   - 智能体学习算法改进
   - 税收政策优化算法
   - 利率规则优化

---

## 附录: 公式速查表

### A.1 微观经济公式

| 公式名称 | 数学表达 | 代码实现 |
|---------|---------|---------|
| 劳动收入 | $Y = h \cdot w$ | `income = hours * skill` |
| 消费支出 | $C = W \cdot \mu$ | `consumption = wealth * rate` |
| 消费量 | $Q_C = C / P$ | `quantity = consumption / price` |
| 储蓄 | $S = W - C$ | `saving = wealth - consumption` |
| 利息 | $I = S \cdot r$ | `interest = saving * rate` |
| 税收 | $T = \sum_i (Y_i \cdot \tau_i)$ | `tax = sum(income_bracket * rate)` |
| 效用(等弹性) | $U = \frac{C^{1-\eta}-1}{1-\eta} - \lambda h$ | 见 isoelastic_coin_minus_labor |
| 效用(幂函数) | $U = C - \lambda h^\gamma$ | 见 coin_minus_labor_cost |

### A.2 宏观经济公式

| 指标 | 数学表达 | 代码实现 |
|-----|---------|---------|
| 名义GDP | $GDP_n = \sum Q_i \cdot P$ | `gdp = sum(supply * price)` |
| 实际GDP | $GDP_r = \sum Q_i \cdot P_0$ | `gdp = sum(supply * price_0)` |
| GDP增长率 | $g = \frac{GDP_t - GDP_{t-1}}{GDP_{t-1}}$ | `(gdp - gdp_last) / gdp_last` |
| 通胀率 | $\pi = \frac{P_t - P_{t-1}}{P_{t-1}}$ | `(price - price_last) / price_last` |
| 失业率 | $u = \frac{\#\{h_i < \bar{h}\}}{N}$ | `sum(labor < 1) / n_agents` |
| 泰勒规则 | $i = r^* + \pi + \alpha(\pi-\pi^*) + \beta(u^*-u)$ | 见SimpleSaving |
| Gini系数 | $G = \frac{\sum_{i,j} |x_i - x_j|}{2n\sum x_i}$ | 见 get_gini |

### A.3 社会福利公式

| 函数名称 | 数学表达 | 用途 |
|---------|---------|-----|
| 收入加权效用 | $SW = \sum \frac{1/Y_i}{\sum 1/Y_j} U_i$ | 强调低收入者福利 |
| 平等×生产率 | $SW = \alpha E + (1-\alpha) P$ | 权衡公平与效率 |
| 平等指数 | $E = 1 - Gini$ | 衡量平等性 |
| 生产率 | $P = \sum W_i$ | 衡量总产出 |

---

**文档版本:** v1.0
**创建日期:** 2025-01-XX
**最后更新:** 2025-01-XX
**作者:** Claude Code Analysis
**适用项目:** EconAgent Core

---
