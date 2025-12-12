# 经济智能体模拟系统 - 数据流程分析

## 1. 系统概览

本文档分析了经济智能体模拟系统在一个完整周期内的数据流向，包括所有核心类的调用关系和数据输入输出。

## 2. 核心类架构

### 2.1 主要类及其职责

| 类名 | 文件路径 | 核心职责 |
|------|---------|---------|
| `BaseEnvironment` | `foundation/base/base_env.py` | 环境总控制器，提供 Gym 风格 API |
| `World` | `foundation/entities/world.py` | 管理全局状态和经济指标 |
| `BaseAgent` | `foundation/agents/base_agent.py` | 个体智能体状态和行为 |
| `BaseComponent` | `foundation/base/base_component.py` | 模块化游戏机制基类 |
| `OneStepEconomy` | `foundation/scenarios/one_step_economy.py` | 经济场景实现 |
| `SimpleLabor` | `foundation/components/simple_labor.py` | 劳动力市场组件 |
| `PeriodicBracketTax` | `foundation/components/periodic_bracket_tax.py` | 税收系统组件 |
| `SimpleConsumption` | `foundation/components/simple_consumption.py` | 消费行为组件 |
| `SimpleSaving` | `foundation/components/simple_saving.py` | 储蓄利息组件 |

## 3. 完整数据流程图

```
┌─────────────────────────────────────────────────────────────────┐
│                    模拟初始化阶段 (env.reset())                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌──────────────────────────────────────┐
        │   BaseEnvironment.__init__()         │
        │   - 创建 World 对象                   │
        │   - 注册实体 (Coin, Products, Labor)  │
        │   - 初始化组件列表                     │
        └──────────────────┬───────────────────┘
                           │
                           ▼
        ┌──────────────────────────────────────┐
        │   World.__init__()                   │
        │   - 创建 Maps (空间状态)              │
        │   - 初始化 agents 列表                │
        │   - 设置 timestep = 0                │
        └──────────────────┬───────────────────┘
                           │
                           ▼
        ┌──────────────────────────────────────┐
        │   创建 Agent 对象                     │
        │   - BasicMobileAgent × N             │
        │   - BasicPlanner × 1                 │
        └──────────────────┬───────────────────┘
                           │
                           ▼
        ┌──────────────────────────────────────┐
        │   Scenario.reset_agent_states()      │
        │   输入: profiles.json                │
        │   输出: agent.endogenous             │
        │     - name, age, city, job           │
        └──────────────────┬───────────────────┘
                           │
                           ▼
        ┌──────────────────────────────────────┐
        │   Component.reset() (各组件)          │
        │   SimpleLabor:                       │
        │     - 分配技能 (Pareto 分布)          │
        │   输出: agent.state["skill"]         │
        └──────────────────┬───────────────────┘
                           │
                           ▼
        ┌──────────────────────────────────────┐
        │   返回初始观察值                       │
        └──────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                  单步模拟循环 (env.step(actions))                 │
└─────────────────────────────────────────────────────────────────┘

    ┌─────────────────────────────────────────────────────┐
    │  1. 解析动作                                         │
    │  输入: actions (dict)                               │
    │  输出: agent.action (各智能体的动作缓冲区)            │
    └─────────────────┬───────────────────────────────────┘
                      │
                      ▼
    ┌─────────────────────────────────────────────────────┐
    │  2. 时间步进                                         │
    │  world.timestep += 1                                │
    └─────────────────┬───────────────────────────────────┘
                      │
                      ▼
    ┌─────────────────────────────────────────────────────┐
    │  3. 组件执行 (按顺序)                                │
    └─────────────────┬───────────────────────────────────┘
                      │
        ┌─────────────┴─────────────┬─────────────┬─────────────┐
        ▼                           ▼             ▼             ▼
┌──────────────┐          ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ SimpleLabor  │          │ Periodic     │  │ Simple       │  │ Simple       │
│              │          │ BracketTax   │  │ Consumption  │  │ Saving       │
└──────┬───────┘          └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                         │                 │                 │
       └─────────────────────────┴─────────────────┴─────────────────┘
                                  │
                                  ▼
    ┌─────────────────────────────────────────────────────┐
    │  4. 场景步进                                         │
    │  Scenario.scenario_step()                           │
    │  - 更新失业者的工作机会                              │
    └─────────────────┬───────────────────────────────────┘
                      │
                      ▼
    ┌─────────────────────────────────────────────────────┐
    │  5. 生成观察值                                       │
    │  - Scenario.generate_observations()                 │
    │  - Component.generate_observations()                │
    └─────────────────┬───────────────────────────────────┘
                      │
                      ▼
    ┌─────────────────────────────────────────────────────┐
    │  6. 计算奖励                                         │
    │  Scenario.compute_reward()                          │
    │  - 智能体: 效用函数                                  │
    │  - 规划者: 社会福利                                  │
    └─────────────────┬───────────────────────────────────┘
                      │
                      ▼
    ┌─────────────────────────────────────────────────────┐
    │  7. 返回结果                                         │
    │  (observations, rewards, done, info)                │
    └─────────────────────────────────────────────────────┘
```

## 4. 详细组件数据流与统计指标计算

### 4.1 SimpleLabor 组件

```
输入数据:
  - agent.action["SimpleLabor"] (劳动小时数: 0-168)
  - agent.state["skill"] (技能水平)
  - world.price (产品价格)
  - world.productivity_per_labor (单位劳动生产率)

处理流程:
  1. 读取劳动决策
  2. 计算收入 = 工作小时 × 技能
  3. 更新智能体库存
  4. 聚合计算总供给
  5. 更新全局经济指标

输出数据:
  - agent.inventory["Coin"] += income
  - agent.inventory["Products"] = Coin / price
  - agent.endogenous["Labor"] = hours_worked
  - agent.income["Coin"] = income
  - world.nominal_gdp
  - world.real_gdp
  - world.unemployment

统计指标计算公式 (simple_labor.py:141-166):

  【个体层面】
  payoff = hours_worked × skill                                    (第130行)
  agent.income["Coin"] = payoff
  agent.inventory["Products"] = Coin / price                       (第135行)

  【聚合层面】
  total_labor = Σ(agent_labors)                                    (第141行)
  total_supply = total_labor × productivity_per_labor              (第142行)
  year = (timestep - 1) // period

  【GDP 计算】
  nominal_gdp[year] += total_supply × price[current]               (第149行)
  real_gdp[year] += total_supply × price[0]                        (第150行)

  【失业率计算】
  unemployment[year] += Σ(agent_labors < 1)                        (第151行)

  【年度通胀率计算】(每个周期结束时)
  unemployment_rate_inflation =
    (unemployment[year] - unemployment[year-1]) / unemployment[year-1]     (第155行)

  nominal_gdp_inflation =
    (nominal_gdp[year] - nominal_gdp[year-1]) / nominal_gdp[year-1]       (第160行)

  real_gdp_inflation =
    (real_gdp[year] - real_gdp[year-1]) / real_gdp[year-1]               (第165行)
```

### 4.2 PeriodicBracketTax 组件

```
输入数据:
  - agent.income["Coin"] (收入)
  - tax_brackets (税率阶梯)

处理流程:
  1. 根据收入和税率阶梯计算应纳税额
  2. 从智能体扣除税款
  3. 计算人均再分配金额
  4. 向所有智能体发放再分配

输出数据:
  - agent.inventory["Coin"] -= tax_owed
  - agent.inventory["Coin"] += lump_sum
  - total_tax_collected (统计)
```

### 4.3 SimpleConsumption 组件

```
输入数据:
  - agent.action["SimpleConsumption"] (消费率: 0-1, 步长0.02)
  - agent.inventory["Coin"] (财富)
  - agent.income["Coin"] (收入)
  - world.price (价格)
  - world.total_products (总产品供给)

处理流程:
  1. 读取消费率决策
  2. 计算消费金额 = 消费率 × (财富 + 收入)
  3. 扣除消费支出
  4. 聚合总需求和总供给
  5. 根据供需调整价格和工资

输出数据:
  - agent.inventory["Coin"] -= consumption
  - agent.consumption["Coin"] = consumption
  - agent.consumption["Products"] = consumption / price
  - world.price (动态调整)
  - world.total_products (供需统计)
  - world.wage (平均工资)
  - world.inflation (价格通胀率)
  - world.wage_inflation (工资通胀率)

统计指标计算公式 (simple_consumption.py:70-131):

  【个体层面】
  consumption_rate = action × consumption_rate_step                (第84行)
  consumption = agent.total_endowment("Coin") × consumption_rate   (第87行)
  demand = consumption / price[current]                            (第88行)
  agent.consumption["Products"] = consumption / price              (第99行)

  【市场供需平衡】
  total_demand = Σ(demand)                                         (第89行)
  if total_products >= demand:
      total_products -= demand                                     (第91行)
  else:
      consumption = total_products × price                         (第93行)
      total_products = 0

  【供需变化率】
  max_change_rate =
    (total_demand - last_total_products) / max(total_demand, last_total_products)  (第104行)

  【工资动态调整】(如果启用)
  agent.skill = max(skill × (1 + random(0, max_change_rate × max_wage_inflation)), 1)  (第110行)
  world.wage.append(mean(agent.skill))                             (第112行)

  【年度工资通胀率】(每个周期结束时)
  this_year_wage = mean(wage[-period:])                            (第115行)
  last_year_wage = mean(wage[-2×period:-period])                   (第116行)
  wage_inflation = (this_year_wage - last_year_wage) / last_year_wage  (第117行)

  【价格动态调整】(如果启用)
  this_inflation = random(0, max_change_rate × max_price_inflation)  (第122行)
  price.append(max(price[-1] × (1 + this_inflation), 1))          (第124行)

  【年度价格通胀率】(每个周期结束时)
  this_year_price = mean(price[-period:])                          (第127行)
  last_year_price = mean(price[-2×period:-period])                 (第128行)
  inflation = (this_year_price - last_year_price) / last_year_price  (第129行)
```

### 4.4 SimpleSaving 组件

```
输入数据:
  - agent.inventory["Coin"] (储蓄)
  - world.interest_rate (利率)

处理流程:
  1. 计算利息 = 储蓄 × 利率
  2. 增加智能体财富

输出数据:
  - agent.inventory["Coin"] += interest
```

## 5. 数据流向统计

### 5.1 数据输入源

| 数据类型 | 来源 | 目标类 |
|---------|------|--------|
| 配置参数 | `config.yaml` | `BaseEnvironment` |
| 智能体档案 | `profiles.json` | `OneStepEconomy` |
| 智能体动作 | 外部策略模型 | `BaseAgent.action` |
| 技能分布 | Pareto 随机生成 | `SimpleLabor` |

### 5.2 数据输出目标

| 数据类型 | 来源类 | 输出格式 |
|---------|--------|---------|
| 观察值 | `BaseEnvironment` | dict (每步) |
| 奖励 | `OneStepEconomy` | dict (每步) |
| 密集日志 | `BaseEnvironment` | `dense_log` dict |
| 持久化数据 | `simulate.py` | `.pkl` 文件 |
| 对话日志 | `simulate.py` | `.json` 文件 (GPT 模式) |

### 5.3 类间数据交换统计

```
数据流向图:

外部输入 ──────────────────────────────────────┐
                                              │
                                              ▼
                                    ┌──────────────────┐
                                    │ BaseEnvironment  │
                                    └────────┬─────────┘
                                             │
                    ┌────────────────────────┼────────────────────────┐
                    │                        │                        │
                    ▼                        ▼                        ▼
            ┌──────────────┐        ┌──────────────┐        ┌──────────────┐
            │    World     │◄───────│  BaseAgent   │───────►│  Component   │
            │              │        │  (N agents)  │        │  (4 types)   │
            └──────┬───────┘        └──────────────┘        └──────┬───────┘
                   │                                                │
                   │                                                │
                   └────────────────────┬───────────────────────────┘
                                        │
                                        ▼
                                ┌──────────────┐
                                │   Scenario   │
                                └──────┬───────┘
                                       │
                                       ▼
                                  外部输出

数据交换频率 (每个时间步):
- Agent → Component: N × 4 次 (动作读取)
- Component → Agent: N × 4 次 (状态更新)
- Component → World: 4 次 (全局指标更新)
- World → Component: 4 次 (全局状态读取)
- Scenario → Environment: 1 次 (观察值和奖励)
```

## 6. 关键数据结构

### 6.1 Agent 状态数据

```python
agent.inventory = {
    "Coin": float,      # 货币持有量
    "Products": float   # 产品持有量
}

agent.endogenous = {
    "Labor": int,       # 工作小时数
    "age": int,         # 年龄
    "name": str,        # 姓名
    "job": str,         # 职业
    "city": str         # 城市
}

agent.state = {
    "skill": float      # 技能水平
}

agent.income = {
    "Coin": float       # 本期收入
}

agent.consumption = {
    "Coin": float       # 本期消费
}
```

### 6.2 World 全局状态

```python
world.timestep: int                 # 当前时间步
world.price: float                  # 产品价格
world.interest_rate: float          # 利率
world.unemployment: float           # 失业率
world.nominal_gdp: float            # 名义 GDP
world.real_gdp: float               # 实际 GDP
world.inflation: float              # 通货膨胀率
world.total_products: float         # 总产品量
```

### 6.3 观察值结构

```python
observations = {
    "agent_id": {
        "skill": float,
        "labor": int,
        "age": int,
        "tax_info": dict,
        ...
    },
    "planner_id": {
        "productivity": float,
        "equality": float,
        "gdp_metrics": dict,
        ...
    }
}
```

## 7. 性能统计

### 7.1 每步操作复杂度

| 操作 | 时间复杂度 | 说明 |
|------|-----------|------|
| 动作解析 | O(N) | N 为智能体数量 |
| 组件执行 | O(N × C) | C 为组件数量 (4) |
| 观察值生成 | O(N × C) | 每个智能体每个组件 |
| 奖励计算 | O(N) | 遍历所有智能体 |

### 7.2 内存占用估算

对于 N=100 个智能体，单步数据量:
- Agent 状态: ~100 × 200 bytes = 20 KB
- World 状态: ~1 KB
- 观察值: ~100 × 500 bytes = 50 KB
- 动作: ~100 × 100 bytes = 10 KB
- **总计**: ~81 KB/步

完整周期 (240 步): ~19.4 MB

## 8. 总结

### 8.1 核心数据流特征

1. **集中式控制**: `BaseEnvironment` 作为总控制器协调所有数据流
2. **模块化设计**: 组件独立处理特定经济机制，数据通过标准接口交换
3. **双向数据流**: Agent ↔ Component ↔ World 形成闭环
4. **分层观察**: 智能体观察局部信息，规划者观察全局指标

### 8.2 主要数据路径

```
初始化: 配置文件 → Environment → World → Agents → Components
执行: 动作 → Agents → Components → World → 状态更新
观察: World/Agents → Components → Scenario → 观察值
输出: Environment → 日志文件/持久化存储
```

### 8.3 系统调用的类清单

**核心类 (9个)**:
1. `BaseEnvironment` - 环境控制器
2. `World` - 全局状态管理
3. `BaseAgent` - 智能体基类
4. `BasicMobileAgent` - 移动智能体
5. `BasicPlanner` - 规划者智能体
6. `BaseComponent` - 组件基类
7. `OneStepEconomy` - 场景实现
8. `SimpleLabor` - 劳动组件
9. `PeriodicBracketTax` - 税收组件
10. `SimpleConsumption` - 消费组件
11. `SimpleSaving` - 储蓄组件

**辅助类**:
- `Maps` - 空间状态
- `Registry` - 实体注册
- `Landmark`, `Resource`, `Endogenous` - 实体类型

## 9. 统计指标产出流程图

### 9.1 指标计算总览

本系统通过预置公式在各组件中计算经济统计指标，以下展示完整的计算流程和数据依赖关系。

### 9.2 指标计算流程图

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        统计指标计算流程                                    │
└─────────────────────────────────────────────────────────────────────────┘

【时间步 t】

    ┌──────────────────────────────────────────────────────────┐
    │  阶段 1: SimpleLabor 组件 - 生产与收入统计                │
    └──────────────────────────────────────────────────────────┘
                            │
                            ▼
    ┌─────────────────────────────────────────────────────────┐
    │  个体层面计算                                            │
    │  ─────────────────────────────────────────────────────  │
    │  输入: hours_worked[i], skill[i], price[t]              │
    │                                                         │
    │  payoff[i] = hours_worked[i] × skill[i]                │
    │  agent[i].income = payoff[i]                           │
    │  agent[i].inventory["Coin"] += payoff[i]               │
    │  agent[i].inventory["Products"] = Coin / price[t]      │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  聚合层面计算                                            │
    │  ─────────────────────────────────────────────────────  │
    │  total_labor = Σ hours_worked[i]                       │
    │  total_supply = total_labor × productivity_per_labor   │
    │  year = (timestep - 1) // period                       │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  GDP 指标输出                                            │
    │  ─────────────────────────────────────────────────────  │
    │  ✓ nominal_gdp[year] += total_supply × price[t]        │
    │  ✓ real_gdp[year] += total_supply × price[0]           │
    │  ✓ unemployment[year] += count(hours_worked < 1)       │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  年度通胀率计算 (周期结束时)                              │
    │  ─────────────────────────────────────────────────────  │
    │  if timestep % period == 0:                            │
    │                                                         │
    │  ✓ unemployment_rate_inflation =                       │
    │      (unemployment[year] - unemployment[year-1])       │
    │      / unemployment[year-1]                            │
    │                                                         │
    │  ✓ nominal_gdp_inflation =                             │
    │      (nominal_gdp[year] - nominal_gdp[year-1])         │
    │      / nominal_gdp[year-1]                             │
    │                                                         │
    │  ✓ real_gdp_inflation =                                │
    │      (real_gdp[year] - real_gdp[year-1])               │
    │      / real_gdp[year-1]                                │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌──────────────────────────────────────────────────────────┐
    │  阶段 2: PeriodicBracketTax 组件 - 税收统计               │
    └──────────────────────────────────────────────────────────┘
                            │
                            ▼
    ┌─────────────────────────────────────────────────────────┐
    │  税收计算                                                │
    │  ─────────────────────────────────────────────────────  │
    │  输入: agent[i].income, tax_brackets                    │
    │                                                         │
    │  tax_owed[i] = calculate_bracket_tax(income[i])        │
    │  total_tax = Σ tax_owed[i]                             │
    │  lump_sum = total_tax / num_agents                     │
    │                                                         │
    │  agent[i].inventory["Coin"] -= tax_owed[i]             │
    │  agent[i].inventory["Coin"] += lump_sum                │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  税收指标输出                                            │
    │  ─────────────────────────────────────────────────────  │
    │  ✓ total_tax_collected                                 │
    └─────────────────────┬───────────────────────────────────���
                          │
                          ▼
    ┌──────────────────────────────────────────────────────────┐
    │  阶段 3: SimpleConsumption 组件 - 消费与价格统计          │
    └──────────────────────────────────────────────────────────┘
                            │
                            ▼
    ┌─────────────────────────────────────────────────────────┐
    │  个体消费计算                                            │
    │  ─────────────────────────────────────────────────────  │
    │  输入: consumption_rate[i], inventory[i], price[t]      │
    │                                                         │
    │  consumption[i] = total_endowment[i] × rate[i]         │
    │  demand[i] = consumption[i] / price[t]                 │
    │  agent[i].consumption["Coin"] = consumption[i]         │
    │  agent[i].inventory["Coin"] -= consumption[i]          │
    └─────────────────────┬─────��─────────────────────────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  市场供需平衡                                            │
    │  ─────────────────────────────────────────────────────  │
    │  total_demand = Σ demand[i]                            │
    │  last_total_products = total_products                  │
    │                                                         │
    │  更新库存:                                               │
    │  if total_products >= demand[i]:                       │
    │      total_products -= demand[i]                       │
    │  else:                                                 │
    │      consumption[i] = total_products × price[t]        │
    │      total_products = 0                                │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  供需变化率计算                                          │
    │  ─────────────────────────────────────────────────────  │
    │  max_change_rate =                                     │
    │    (total_demand - last_total_products)                │
    │    / max(total_demand, last_total_products)            │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  工资动态调整 (如果启用)                                 │
    │  ─────────────────────────────────────────────────────  │
    │  for each agent:                                       │
    │    skill[i] = max(                                     │
    │      skill[i] × (1 + random(0, max_change_rate         │
    │                              × max_wage_inflation)),   │
    │      1                                                 │
    │    )                                                   │
    │                                                         │
    │  ✓ wage[t] = mean(skill[i])                            │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  年度工资通胀率 (周期结束时)                              │
    │  ─────────────────────────────────────────────────────  │
    │  if timestep % period == 0:                            │
    │                                                         │
    │    this_year_wage = mean(wage[t-period+1 : t])        │
    │    last_year_wage = mean(wage[t-2×period+1 : t-period])│
    │                                                         │
    │    ✓ wage_inflation =                                  │
    │        (this_year_wage - last_year_wage)               │
    │        / last_year_wage                                │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  价格动态调整 (如果启用)                                 │
    │  ─────────────────────────────────────────────────────  │
    │  this_inflation = random(0, max_change_rate            │
    │                            × max_price_inflation)      │
    │                                                         │
    │  ✓ price[t+1] = max(                                   │
    │      price[t] × (1 + this_inflation),                  │
    │      1                                                 │
    │    )                                                   │
    └─────────────────────┬──────────────────────────��────────┘
                          │
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │  年度价格通胀率 (周期结束时)                              │
    │  ─────────────────────────────────────────────────────  │
    │  if timestep % period == 0:                            │
    │                                                         │
    │    this_year_price = mean(price[t-period+1 : t])      │
    │    last_year_price = mean(price[t-2×period+1 : t-period])│
    │                                                         │
    │    ✓ inflation =                                       │
    │        (this_year_price - last_year_price)             │
    │        / last_year_price                               │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          ▼
    ┌──────────────────────────────────────────────────────────┐
    │  阶段 4: SimpleSaving 组件 - 储蓄利息                     │
    └──────────────────────────────────────────────────────────┘
                            │
                            ▼
    ┌─────────────────────────────────────────────────────────┐
    │  利息计算                                                │
    │  ─────────────────────────────────────────────────────  │
    │  输入: agent[i].inventory["Coin"], interest_rate        │
    │                                                         │
    │  interest[i] = inventory[i] × interest_rate            │
    │  agent[i].inventory["Coin"] += interest[i]             │
    └─────────────────────────────────────────────────────────┘

【时间步 t 结束】
```

### 9.3 关键统计指标汇总

| 指标名称 | 计算公式 | 计算位置 | 更新频率 |
|---------|---------|---------|---------|
| **nominal_gdp** | Σ(total_supply × price[current]) | SimpleLabor | 每步累加 |
| **real_gdp** | Σ(total_supply × price[0]) | SimpleLabor | 每步累加 |
| **unemployment** | count(hours_worked < 1) | SimpleLabor | 每步累加 |
| **unemployment_rate_inflation** | (unemployment[year] - unemployment[year-1]) / unemployment[year-1] | SimpleLabor | 每周期 |
| **nominal_gdp_inflation** | (nominal_gdp[year] - nominal_gdp[year-1]) / nominal_gdp[year-1] | SimpleLabor | 每周期 |
| **real_gdp_inflation** | (real_gdp[year] - real_gdp[year-1]) / real_gdp[year-1] | SimpleLabor | 每周期 |
| **total_tax_collected** | Σ(tax_owed[i]) | PeriodicBracketTax | 每步 |
| **wage** | mean(agent.skill) | SimpleConsumption | 每步 |
| **wage_inflation** | (this_year_wage - last_year_wage) / last_year_wage | SimpleConsumption | 每周期 |
| **price** | price[t-1] × (1 + random_inflation) | SimpleConsumption | 每步 |
| **inflation** | (this_year_price - last_year_price) / last_year_price | SimpleConsumption | 每周期 |
| **total_products** | 动态供需平衡 | SimpleLabor & SimpleConsumption | 每步 |

### 9.4 指标依赖关系图

```
                    ┌─────────────────┐
                    │  Agent Actions  │
                    │  - labor hours  │
                    │  - consumption  │
                    └────────┬────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
                ▼                         ▼
    ┌──────────────────┐      ┌──────────────────┐
    │  Individual Data │      │   Aggregate Data │
    │  ──────────────  │      │  ──────────────  │
    │  • income        │      │  • total_labor   │
    │  • consumption   │      │  • total_supply  │
    │  • inventory     │      │  • total_demand  │
    │  • skill         │      │  • total_tax     │
    └────────┬─────────┘      └────────┬─────────┘
             │                         │
             └────────────┬────────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │   Market Dynamics     │
              │   ───────────────     │
              │   • supply/demand     │
              │   • max_change_rate   │
              └───────────┬───────────┘
                          │
          ┌───────────────┼───────────────┐
          │               │               │
          ▼               ▼               ▼
    ┌─────────┐    ┌─────────┐    ┌─────────┐
    │  Price  │    │  Wage   │    │   GDP   │
    │ Dynamics│    │ Dynamics│    │ Metrics │
    └────┬────┘    └────┬────┘    └────┬────┘
         │              │              │
         └──────────────┼──────────────┘
                        │
                        ▼
              ┌──────────────────┐
              │  Inflation Rates │
              │  ──────────────  │
              │  • price_infl    │
              │  • wage_infl     │
              │  • gdp_infl      │
              │  • unemp_infl    │
              └──────────────────┘
```

### 9.5 数据流向总结

**输入 → 处理 → 输出** 完整链路:

1. **初始输入**: Agent 动作 (labor, consumption_rate)
2. **个体计算**: income, consumption, inventory 更新
3. **聚合统计**: total_labor, total_supply, total_demand
4. **市场机制**: 供需平衡 → max_change_rate
5. **动态调整**: price, wage 根据供需变化
6. **宏观指标**: GDP, unemployment, inflation
7. **最终输出**: 观察值 (observations) + 奖励 (rewards) + 日志 (dense_log)

---

## 10. Agent 交互与对话数据流程图

### 10.1 概述

本章节详细描述每个 Agent 从定义、初始化、数据产生、到与其他 Agent 交互、最终形成完整会话内容的全过程。重点关注 **Agent 之间如何通过数据传递进行间接交互**,以及 **LLM 驱动的对话系统如何管理 Agent 的决策历史**。

### 10.2 Agent 定义与分类

系统中存在 **三种类型的 Agent**:

| Agent 类型 | 类名 | 定义位置 | 实例数量 | 核心特征 |
|-----------|------|---------|---------|---------|
| **基础 Agent** | `BaseAgent` | `foundation/base/base_agent.py:1-537` | 抽象基类 | 定义状态、动作空间、注册机制 |
| **移动 Agent** | `BasicMobileAgent` | `foundation/agents/mobiles.py:19-38` | 100 | 有位置属性,参与劳动、消费、储蓄 |
| **规划者 Agent** | `BasicPlanner` | `foundation/agents/planners.py:41-62` | 1 | 无位置属性,仅设置税收政策 |

### 10.3 完整的 Agent 生命周期数据流

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      PHASE 1: Agent 定义与创建                                │
└─────────────────────────────────────────────────────────────────────────────┘

【代码位置: foundation/base/base_env.py:__init__()】

    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 1: 从配置文件读取 Agent 参数                              │
    │  ────────────────────────────────────────────────────────    │
    │  输入: config.yaml                                           │
    │    - n_agents: 100                                          │
    │    - n_planners: 1                                          │
    │    - multi_action_mode_agents: true                         │
    │    - multi_action_mode_planner: true                        │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 2: 注册 Agent 状态字段                                   │
    │  ────────────────────────────────────────────────────────    │
    │  位置: base_env.py:340-389                                  │
    │                                                             │
    │  BaseAgent.register_*() 调用:                               │
    │    • state_registry (组件注册的状态,如 "skill")              │
    │    • action_registry (组件注册的动作,如 "SimpleLabor")       │
    │    • income_registry (收入字段,如 "Coin")                   │
    │    • consumption_registry (消费字段)                        │
    │    • inventory_registry (库存字段,如 "Coin", "Products")    │
    │    • endogenous_registry (内生变量,如 "Labor", "age")       │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 3: 创建 Agent 实例                                      │
    │  ────────────────────────────────────────────────────────    │
    │  位置: base_env.py:396-408                                  │
    │                                                             │
    │  for i in range(n_agents):                                  │
    │      agent = BasicMobileAgent(                              │
    │          idx=i,                                             │
    │          multi_action_mode=True                             │
    │      )                                                      │
    │      world.agents.append(agent)                             │
    │                                                             │
    │  planner = BasicPlanner(                                    │
    │      idx="p",                                               │
    │      multi_action_mode=True                                 │
    │  )                                                          │
    │  world.planner = planner                                    │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    【输出】100 个 BasicMobileAgent + 1 个 BasicPlanner 实例
           每个 Agent 拥有独立的状态空间和动作空间


┌─────────────────────────────────────────────────────────────────────────────┐
│                      PHASE 2: Agent 初始化与状态赋值                          │
└─────────────────────────────────────────────────────────────────────────────┘

【代码位置: simulate.py:reset_simulate()】

    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 1: 加载 Agent 档案数据                                   │
    │  ────────────────────────────────────────────────────────    │
    │  输入: profiles.json (100个Agent的个人信息)                   │
    │  {                                                          │
    │      "0": {                                                 │
    │          "name": "张三",                                     │
    │          "age": 25,                                         │
    │          "city": "北京",                                     │
    │          "job": "工程师"                                     │
    │      },                                                     │
    │      ...                                                    │
    │  }                                                          │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 2: Scenario 分配内生变量                                 │
    │  ────────────────────────────────────────────────────────    │
    │  位置: scenarios/one_step_economy.py:reset_agent_states()   │
    │                                                             │
    │  for agent_id, profile in profiles.items():                 │
    │      agent.endogenous["name"] = profile["name"]            │
    │      agent.endogenous["age"] = profile["age"]              │
    │      agent.endogenous["city"] = profile["city"]            │
    │      agent.endogenous["job"] = profile["job"]              │
    │      agent.endogenous["Labor"] = 0                         │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 3: SimpleLabor 分配技能                                 │
    │  ────────────────────────────────────────────────────────    │
    │  位置: components/simple_labor.py:reset()                   │
    │                                                             │
    │  skill_distribution = Pareto(alpha=4, scale=skill_dist)    │
    │  for agent in agents:                                       │
    │      agent.state["skill"] = sample(skill_distribution)     │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 4: 初始化 Agent 财富                                     │
    │  ────────────────────────────────────────────────────────    │
    │  for agent in agents:                                       │
    │      agent.inventory["Coin"] = initial_endowment           │
    │      agent.inventory["Products"] = 0                       │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    【输出】每个 Agent 拥有完整的初始状态:
           • endogenous: {name, age, city, job, Labor}
           • state: {skill}
           • inventory: {Coin, Products}


┌─────────────────────────────────────────────────────────────────────────────┐
│                  PHASE 3: Agent 数据产生 (LLM 驱动决策)                       │
└─────────────────────────────────────────────────────────────────────────────┘

【代码位置: simulate.py:gpt_actions() 函数 (行23-146)】

每个时间步 (月) 都会调用此函数,为 100 个 Agent 并发生成决策。

    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 1: 提取 Agent 当前状态                                   │
    │  ────────────────────────────────────────────────────────    │
    │  位置: simulate.py:29-45                                    │
    │                                                             │
    │  for agent_id in range(n_agents):                           │
    │      agent = env.world.agents[agent_id]                     │
    │                                                             │
    │      agent_state = {                                        │
    │          "name": agent.endogenous["name"],                 │
    │          "age": agent.endogenous["age"],                   │
    │          "city": agent.endogenous["city"],                 │
    │          "job": agent.endogenous["job"],                   │
    │          "skill": agent.state["skill"],                    │
    │          "coin": agent.inventory["Coin"],                  │
    │          "products": agent.inventory["Products"],          │
    │          "income": agent.income.get("Coin", 0),            │
    │          "consumption": agent.consumption.get("Coin", 0),  │
    │          "labor_hours": agent.endogenous["Labor"]          │
    │      }                                                      │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 2: 提取全局经济状态                                      │
    │  ────────────────────────────────────────────────────────    │
    │  world_state = {                                            │
    │      "timestep": env.world.timestep,                        │
    │      "price": env.world.price,                              │
    │      "interest_rate": env.world.interest_rate,              │
    │      "unemployment": env.world.unemployment,                │
    │      "nominal_gdp": env.world.nominal_gdp,                  │
    │      "real_gdp": env.world.real_gdp,                        │
    │      "wage": env.world.wage,                                │
    │      "inflation": env.world.inflation                       │
    │  }                                                          │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 3: 构建自然语言提示 (Prompt)                             │
    │  ────────────────────────────────────────────────────────    │
    │  位置: simulate.py:46-91                                    │
    │                                                             │
    │  prompt = f"""                                              │
    │  你是 {agent_state['name']},年龄 {agent_state['age']},      │
    │  居住在 {agent_state['city']},职业是 {agent_state['job']}。 │
    │                                                             │
    │  【当前个人状态】                                             │
    │  - 技能水平: {agent_state['skill']}                         │
    │  - 货币持有: {agent_state['coin']}                          │
    │  - 产品持有: {agent_state['products']}                      │
    │  - 上月收入: {agent_state['income']}                        │
    │  - 上月消费: {agent_state['consumption']}                   │
    │  - 上月工作小时: {agent_state['labor_hours']}               │
    │                                                             │
    │  【当前宏观经济环境】                                         │
    │  - 当前时间: 第 {world_state['timestep']} 月                │
    │  - 产品价格: {world_state['price']}                         │
    │  - 利率: {world_state['interest_rate']}                    │
    │  - 失业率: {world_state['unemployment']}                    │
    │  - GDP: {world_state['nominal_gdp']}                       │
    │  - 通胀率: {world_state['inflation']}                       │
    │                                                             │
    │  【历史对话】                                                │
    │  {dialog_queue[agent_id][-5:]}  # 最近5轮对话               │
    │                                                             │
    │  请根据以上信息,决定本月的:                                   │
    │  1. 工作小时数 (0-168小时)                                   │
    │  2. 消费率 (0-1之间,步长0.02)                               │
    │                                                             │
    │  请以JSON格式回复: {"labor": X, "consumption_rate": Y}      │
    │  """                                                        │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 4: 并发调用 LLM API                                     │
    │  ────────────────────────────────────────────────────────    │
    │  位置: simulate.py:100-105                                  │
    │                                                             │
    │  使用 multiprocessing.Pool(15)                              │
    │  并发为 100 个 Agent 调用 LLM                                │
    │                                                             │
    │  for prompt in prompts:                                     │
    │      response = call_llm_api(                               │
    │          model="free:QwQ-32B",                              │
    │          prompt=prompt,                                     │
    │          max_tokens=200                                     │
    │      )                                                      │
    │      responses.append(response)                             │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 5: 解析 LLM 响应                                        │
    │  ────────────────────────────────────────────────────────    │
    │  位置: simulate.py:106-121                                  │
    │                                                             │
    │  for agent_id, response in enumerate(responses):            │
    │      try:                                                   │
    │          action_dict = json.loads(response)                │
    │          labor_hours = action_dict["labor"]                │
    │          consumption_rate = action_dict["consumption_rate"]│
    │                                                             │
    │          # 存储到 Agent 的动作缓冲区                         │
    │          agent.action["SimpleLabor"] = labor_hours         │
    │          agent.action["SimpleConsumption"] =               │
    │              int(consumption_rate / 0.02)                  │
    │      except:                                                │
    │          # 使用默认动作                                      │
    │          agent.action["SimpleLabor"] = 40                  │
    │          agent.action["SimpleConsumption"] = 25            │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 6: 保存对话历史                                         │
    │  ────────────────────────────────────────────────────────    │
    │  位置: simulate.py:123-145                                  │
    │                                                             │
    │  dialog_queue[agent_id].append({                            │
    │      "role": "assistant",                                   │
    │      "content": response,                                   │
    │      "timestep": timestep,                                  │
    │      "state": agent_state.copy(),                           │
    │      "action": {                                            │
    │          "labor": labor_hours,                             │
    │          "consumption_rate": consumption_rate              │
    │      }                                                      │
    │  })                                                         │
    │                                                             │
    │  # 每3个月进行一次反思                                        │
    │  if timestep % 3 == 0:                                      │
    │      reflection = generate_reflection(                      │
    │          dialog_queue[agent_id][-3:]                        │
    │      )                                                      │
    │      dialog4ref_queue[agent_id].append(reflection)         │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    【输出】每个 Agent 产生:
           • agent.action["SimpleLabor"]: 工作小时数
           • agent.action["SimpleConsumption"]: 消费率索引
           • dialog_queue: 更新的对话历史


┌─────────────────────────────────────────────────────────────────────────────┐
│              PHASE 4: Agent 间接交互 (通过 World 状态)                        │
└─────────────────────────────────────────────────────────────────────────────┘

Agent 之间不直接通信,而是通过 **World 全局状态** 进行间接交互。

    ┌──────────────────────────────────────────────────────────────┐
    │  交互类型 1: Agent → Agent (通过市场供需)                      │
    │  ────────────────────────────────────────────────────────    │
    │                                                             │
    │  [Agent 0 生产] → total_supply ↑                            │
    │                           ↓                                 │
    │                    price 下降 (supply > demand)             │
    │                           ↓                                 │
    │  [Agent 1 消费] ← 受到价格影响                               │
    │                                                             │
    │  数据流:                                                     │
    │    Agent[0].action[labor] = 80小时                          │
    │    → SimpleLabor.component_step()                           │
    │    → world.total_products += 80 × skill × productivity     │
    │    → SimpleConsumption.component_step()                     │
    │    → world.price *= (1 - supply_demand_gap)                │
    │    → Agent[1].observation["price"] = new_price             │
    │    → 影响 Agent[1] 下一轮的消费决策                          │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  交互类型 2: Planner → All Agents (税收政策)                  │
    │  ────────────────────────────────────────────────────────    │
    │                                                             │
    │  [Planner] 设置税率                                          │
    │       ↓                                                     │
    │  planner.action["PeriodicBracketTax"] = [0.1, 0.3, 0.5]    │
    │       ↓                                                     │
    │  PeriodicBracketTax.component_step()                        │
    │       ↓                                                     │
    │  for agent in agents:                                       │
    │      tax = calculate_tax(agent.income, tax_brackets)       │
    │      agent.inventory["Coin"] -= tax                        │
    │       ↓                                                     │
    │  lump_sum = total_tax / n_agents                           │
    │  for agent in agents:                                       │
    │      agent.inventory["Coin"] += lump_sum                   │
    │       ↓                                                     │
    │  [All Agents] 的财富受到影响                                 │
    │       ↓                                                     │
    │  影响下一轮的消费和劳动决策                                    │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  交互类型 3: Agent → Planner (通过宏观指标反馈)                │
    │  ────────────────────────────────────────────────────────    │
    │                                                             │
    │  [All Agents] 的劳动决策                                     │
    │       ↓                                                     │
    │  SimpleLabor 计算聚合指标:                                   │
    │    - unemployment = count(labor < 1) / n_agents            │
    │    - real_gdp = Σ(labor × skill × productivity)            │
    │    - inequality = gini(agent.inventory)                    │
    │       ↓                                                     │
    │  planner.observation["unemployment"] = unemployment         │
    │  planner.observation["gdp"] = real_gdp                     │
    │  planner.observation["inequality"] = inequality            │
    │       ↓                                                     │
    │  [Planner] 根据这些指标调整税收政策                           │
    │       ↓                                                     │
    │  形成闭环反馈                                                │
    └──────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│                    PHASE 5: Agent 状态更新 (组件执行)                         │
└─────────────────────────────────────────────────────────────────────────────┘

【代码位置: base_env.py:step() → component.component_step()】

每个时间步,4 个组件按顺序执行,更新 Agent 状态。

    ┌──────────────────────────────────────────────────────────────┐
    │  组件 1: SimpleLabor                                         │
    │  ────────────────────────────────────────────────────────    │
    │  for agent in agents:                                       │
    │      labor_hours = agent.action["SimpleLabor"]             │
    │      income = labor_hours × agent.state["skill"]           │
    │                                                             │
    │      # 更新 Agent 状态                                       │
    │      agent.income["Coin"] = income                         │
    │      agent.inventory["Coin"] += income                     │
    │      agent.inventory["Products"] = Coin / price            │
    │      agent.endogenous["Labor"] = labor_hours               │
    │                                                             │
    │      # 更新 World 状态                                       │
    │      world.total_products += labor × productivity          │
    │      world.nominal_gdp += labor × skill × price            │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  组件 2: PeriodicBracketTax                                  │
    │  ────────────────────────────────────────────────────────    │
    │  tax_brackets = planner.action["PeriodicBracketTax"]       │
    │  total_tax = 0                                              │
    │                                                             │
    │  for agent in agents:                                       │
    │      tax = calculate_bracket_tax(                           │
    │          agent.income["Coin"],                             │
    │          tax_brackets                                       │
    │      )                                                      │
    │      agent.inventory["Coin"] -= tax                        │
    │      total_tax += tax                                       │
    │                                                             │
    │  lump_sum = total_tax / n_agents                           │
    │  for agent in agents:                                       │
    │      agent.inventory["Coin"] += lump_sum                   │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  组件 3: SimpleConsumption                                   │
    │  ────────────────────────────────────────────────────────    │
    │  total_demand = 0                                           │
    │                                                             │
    │  for agent in agents:                                       │
    │      rate_idx = agent.action["SimpleConsumption"]          │
    │      consumption_rate = rate_idx × 0.02                    │
    │                                                             │
    │      total_endowment = (agent.inventory["Coin"] +          │
    │                         agent.income["Coin"])              │
    │      consumption = total_endowment × consumption_rate      │
    │                                                             │
    │      agent.consumption["Coin"] = consumption               │
    │      agent.inventory["Coin"] -= consumption                │
    │                                                             │
    │      demand = consumption / price                          │
    │      total_demand += demand                                │
    │                                                             │
    │  # 市场出清                                                  │
    │  if total_products >= total_demand:                         │
    │      world.total_products -= total_demand                  │
    │  else:                                                      │
    │      # 按比例分配                                            │
    │      ratio = total_products / total_demand                 │
    │      for agent: agent.consumption *= ratio                 │
    │      world.total_products = 0                              │
    │                                                             │
    │  # 价格调整                                                  │
    │  supply_demand_gap = (total_demand - total_supply) /       │
    │                      max(total_demand, total_supply)       │
    │  world.price *= (1 + supply_demand_gap × inflation_rate)  │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  组件 4: SimpleSaving                                        │
    │  ────────────────────────────────────────────────────────    │
    │  for agent in agents:                                       │
    │      interest = (agent.inventory["Coin"] ×                 │
    │                  world.interest_rate)                       │
    │      agent.inventory["Coin"] += interest                   │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    【输出】每个 Agent 的状态完全更新:
           • inventory: 财富变化
           • income: 本期收入
           • consumption: 本期消费
           • endogenous: 工作小时


┌─────────────────────────────────────────────────────────────────────────────┐
│                  PHASE 6: 生成观察值与完整会话内容                             │
└─────────────────────────────────────────────────────────────────────────────┘

【代码位置: base_env.py:step() → scenario.generate_observations()】

    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 1: 组件生成观察值                                       │
    │  ────────────────────────────────────────────────────────    │
    │  for component in components:                               │
    │      component_obs = component.generate_observations()      │
    │                                                             │
    │  示例 (SimpleLabor):                                        │
    │  {                                                          │
    │      "agent_0": {                                           │
    │          "skill": 1.5,                                      │
    │          "labor": 80                                        │
    │      },                                                     │
    │      ...                                                    │
    │  }                                                          │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 2: Scenario 聚合观察值                                  │
    │  ────────────────────────────────────────────────────────    │
    │  位置: one_step_economy.py:generate_observations()          │
    │                                                             │
    │  observations = {}                                          │
    │                                                             │
    │  for agent in agents:                                       │
    │      observations[agent.idx] = {                            │
    │          # 个人状态                                          │
    │          "skill": agent.state["skill"],                    │
    │          "labor": agent.endogenous["Labor"],               │
    │          "age": agent.endogenous["age"],                   │
    │          "name": agent.endogenous["name"],                 │
    │          "coin": agent.inventory["Coin"],                  │
    │          "products": agent.inventory["Products"],          │
    │          "income": agent.income["Coin"],                   │
    │          "consumption": agent.consumption["Coin"],         │
    │                                                             │
    │          # 全局经济状态 (所有 Agent 看到相同的宏观信息)       │
    │          "price": world.price,                             │
    │          "interest_rate": world.interest_rate,             │
    │          "unemployment": world.unemployment,               │
    │          "gdp": world.nominal_gdp                          │
    │      }                                                      │
    │                                                             │
    │  # Planner 观察值                                            │
    │  observations["p"] = {                                      │
    │      "nominal_gdp": world.nominal_gdp,                     │
    │      "real_gdp": world.real_gdp,                           │
    │      "unemployment": world.unemployment,                   │
    │      "inequality": calculate_gini(agents),                 │
    │      "inflation": world.inflation,                         │
    │      "wage_inflation": world.wage_inflation                │
    │  }                                                          │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  步骤 3: 构建完整会话内容                                     │
    │  ────────────────────────────────────────────────────────    │
    │  位置: simulate.py:save_dialog()                            │
    │                                                             │
    │  完整会话结构 (每个 Agent 独立的对话历史):                    │
    │                                                             │
    │  conversation_log = {                                       │
    │      "agent_0": {                                           │
    │          "profile": {                                       │
    │              "name": "张三",                                │
    │              "age": 25,                                     │
    │              "city": "北京",                                │
    │              "job": "工程师"                                │
    │          },                                                 │
    │          "dialog_history": [                                │
    │              {                                              │
    │                  "timestep": 1,                            │
    │                  "month": "第1月",                          │
    │                  "state_before": {                          │
    │                      "coin": 1000.0,                       │
    │                      "skill": 1.5,                         │
    │                      "income": 0,                          │
    │                      "consumption": 0                      │
    │                  },                                         │
    │                  "world_state": {                           │
    │                      "price": 1.0,                         │
    │                      "unemployment": 0.05,                 │
    │                      "gdp": 50000                          │
    │                  },                                         │
    │                  "prompt": "你是张三...(完整提示)",         │
    │                  "llm_response": "根据当前经济情况...",    │
    │                  "action": {                                │
    │                      "labor": 80,                          │
    │                      "consumption_rate": 0.5               │
    │                  },                                         │
    │                  "state_after": {                           │
    │                      "coin": 1120.0,                       │
    │                      "income": 120.0,                      │
    │                      "consumption": 560.0                  │
    │                  }                                          │
    │              },                                             │
    │              {                                              │
    │                  "timestep": 2,                            │
    │                  ...                                        │
    │              },                                             │
    │              ...  # 240 个月的完整历史                       │
    │          ],                                                 │
    │          "reflection_history": [                            │
    │              {                                              │
    │                  "timestep": 3,                            │
    │                  "content": "过去3个月我的策略是..."        │
    │              },                                             │
    │              ...                                            │
    │          ]                                                  │
    │      },                                                     │
    │      "agent_1": { ... },                                    │
    │      ...  # 100 个 Agent                                    │
    │      "planner": {                                           │
    │          "dialog_history": [                                │
    │              {                                              │
    │                  "timestep": 1,                            │
    │                  "world_state": {                           │
    │                      "unemployment": 0.05,                 │
    │                      "inequality": 0.35,                   │
    │                      "gdp": 50000                          │
    │                  },                                         │
    │                  "action": {                                │
    │                      "tax_brackets": [0.1, 0.3, 0.5]      │
    │                  }                                          │
    │              },                                             │
    │              ...                                            │
    │          ]                                                  │
    │      }                                                      │
    │  }                                                          │
    │                                                             │
    │  保存为: dialogs_QwQ-32B_episode_X.json                     │
    └──────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
    【最终输出】完整的多智能体会话数据集,包含:
               • 100个Agent × 240个月 = 24,000 条个体决策对话
               • 1个Planner × 240个月 = 240 条政策决策对话
               • 每条对话包含完整的状态-动作-结果链
               • 反思对话 (每3个月)
               • 时间序列完整可追溯
```

### 10.4 Agent 输入输出数据流汇总表

#### 10.4.1 BasicMobileAgent (移动智能体)

| 阶段 | 输入数据 | 数据来源 | 输出数据 | 输出目标 |
|-----|---------|---------|---------|---------|
| **初始化** | profiles.json (name, age, city, job) | 外部文件 | agent.endogenous | Agent 实例 |
| | Pareto 分布采样 | SimpleLabor | agent.state["skill"] | Agent 实例 |
| | initial_endowment | 配置文件 | agent.inventory["Coin"] | Agent 实例 |
| **决策生成** | agent.state (skill, coin, products, income, consumption, labor) | Agent 自身状态 | prompt | LLM API |
| | world.state (price, unemployment, gdp, inflation) | World 全局状态 | | |
| | dialog_queue (历史对话) | 对话队列 | | |
| | LLM response | LLM API | agent.action["SimpleLabor"] | Agent 动作缓冲区 |
| | | | agent.action["SimpleConsumption"] | Agent 动作缓冲区 |
| | | | dialog_queue (更新) | 对话队列 |
| **状态更新** | agent.action["SimpleLabor"] | Agent 动作缓冲区 | agent.income["Coin"] | Agent 状态 |
| | agent.state["skill"] | Agent 状态 | agent.inventory["Coin"] += income | Agent 状态 |
| | world.price | World 状态 | agent.endogenous["Labor"] | Agent 状态 |
| | agent.action["SimpleConsumption"] | Agent 动作缓冲区 | agent.consumption["Coin"] | Agent 状态 |
| | agent.inventory["Coin"] | Agent 状态 | agent.inventory["Coin"] -= consumption | Agent 状态 |
| | tax_brackets | Planner 动作 | agent.inventory["Coin"] -= tax + lump_sum | Agent 状态 |
| | world.interest_rate | World 状态 | agent.inventory["Coin"] += interest | Agent 状态 |
| **观察生成** | agent.state, agent.inventory, agent.income, agent.consumption | Agent 状态 | observations[agent_id] | Environment |
| | world.price, world.unemployment, world.gdp | World 状态 | | |
| **会话保存** | agent.state, agent.action, dialog_queue | Agent + 对话队列 | conversation_log[agent_id] | JSON 文件 |

#### 10.4.2 BasicPlanner (规划者智能体)

| 阶段 | 输入数据 | 数据来源 | 输出数据 | 输出目标 |
|-----|---------|---------|---------|---------|
| **初始化** | 无特殊档案 | N/A | planner 实例 (idx="p") | World |
| **决策生成** | world.nominal_gdp | World 状态 | planner.action["PeriodicBracketTax"] | Planner 动作缓冲区 |
| | world.real_gdp | World 状态 | | |
| | world.unemployment | World 状态 | | |
| | world.inequality (Gini 系数) | 计算得出 | | |
| | world.inflation | World 状态 | | |
| | dialog_queue["p"] | 对话队列 | dialog_queue["p"] (更新) | 对话队列 |
| **状态更新** | planner.action["PeriodicBracketTax"] | Planner 动作缓冲区 | tax_brackets | 传递给 PeriodicBracketTax 组件 |
| **观察生成** | world.nominal_gdp, world.real_gdp, world.unemployment, world.inequality | World 状态 | observations["p"] | Environment |
| **会话保存** | world.state, planner.action, dialog_queue["p"] | World + 对话队列 | conversation_log["planner"] | JSON 文件 |

#### 10.4.3 World (全局状态容器)

| 数据字段 | 输入来源 | 输出目标 | 更新频率 |
|---------|---------|---------|---------|
| **timestep** | BaseEnvironment.step() | 所有组件 | 每步 +1 |
| **price** | SimpleConsumption (供需调整) | 所有 Agent 观察值 | 每步 |
| **interest_rate** | 配置文件 (固定) | SimpleSaving 组件 | 初始化 |
| **unemployment** | SimpleLabor (聚合计算) | Planner 观察值 | 每步 |
| **nominal_gdp** | SimpleLabor (累加) | Planner 观察值 | 每步 |
| **real_gdp** | SimpleLabor (累加) | Planner 观察值 | 每步 |
| **inflation** | SimpleConsumption (年度计算) | 所有 Agent 观察值 | 每周期 |
| **wage** | SimpleConsumption (平均技能) | 所有 Agent 观察值 | 每步 |
| **total_products** | SimpleLabor (生产) + SimpleConsumption (消费) | SimpleConsumption 组件 | 每步 |
| **agents** | BaseEnvironment.__init__() | 所有组件 | 初始化 |
| **planner** | BaseEnvironment.__init__() | PeriodicBracketTax 组件 | 初始化 |

### 10.5 关键数据流路径总结

#### 路径 1: Agent 决策链

```
Agent 当前状态 → 提取状态 → 构建 Prompt → LLM API → 解析响应 → Agent 动作
```

**代码路径**: `simulate.py:gpt_actions()` → `base_agent.py:action` → `base_env.py:step()`

#### 路径 2: 市场间接交互链

```
Agent A 劳动 → total_supply ↑ → price ↓ → Agent B 观察 → 影响 Agent B 决策
```

**代码路径**: `simple_labor.py:component_step()` → `world.total_products` → `simple_consumption.py:component_step()` → `world.price` → `one_step_economy.py:generate_observations()`

#### 路径 3: 政策影响链

```
Planner 设置税率 → 计算税收 → 扣除与再分配 → 影响 Agent 财富 → 影响下一轮决策
```

**代码路径**: `planner.action` → `periodic_bracket_tax.py:component_step()` → `agent.inventory["Coin"]` → `gpt_actions()`

#### 路径 4: 反馈闭环链

```
All Agents 劳动 → 聚合失业率 → Planner 观察 → 调整税率 → 影响 Agents → 再次聚合
```

**代码路径**: `simple_labor.py` → `world.unemployment` → `generate_observations()` → `gpt_actions()` → `planner.action` → `periodic_bracket_tax.py`

#### 路径 5: 会话数据生成链

```
Agent 状态 → LLM Prompt → LLM Response → 保存对话 → 反思生成 → 完整会话日志
```

**代码路径**: `gpt_actions()` → `dialog_queue.append()` → `generate_reflection()` → `dialog4ref_queue.append()` → `save_dialog()`

### 10.6 会话数据结构示例

```json
{
  "agent_0": {
    "profile": {
      "name": "张三",
      "age": 25,
      "city": "北京",
      "job": "工程师"
    },
    "dialog_history": [
      {
        "timestep": 1,
        "month": "第1月",
        "state_before": {
          "coin": 1000.0,
          "skill": 1.5,
          "income": 0,
          "consumption": 0,
          "labor_hours": 0
        },
        "world_state": {
          "price": 1.0,
          "interest_rate": 0.02,
          "unemployment": 0.05,
          "gdp": 50000,
          "inflation": 0.0
        },
        "prompt": "你是张三,年龄25,居住在北京,职业是工程师。\n【当前个人状态】...",
        "llm_response": "根据当前经济情况,我决定...",
        "action": {
          "labor": 80,
          "consumption_rate": 0.5
        },
        "state_after": {
          "coin": 1120.0,
          "income": 120.0,
          "consumption": 560.0,
          "labor_hours": 80
        }
      },
      {
        "timestep": 2,
        "month": "第2月",
        "..."
      }
    ],
    "reflection_history": [
      {
        "timestep": 3,
        "content": "过去3个月,我的平均收入为120元,消费率保持在0.5左右。考虑到价格上涨,下个月可能需要减少消费..."
      }
    ]
  },
  "planner": {
    "dialog_history": [
      {
        "timestep": 1,
        "world_state": {
          "unemployment": 0.05,
          "inequality": 0.35,
          "nominal_gdp": 50000,
          "real_gdp": 50000
        },
        "action": {
          "tax_brackets": [0.1, 0.3, 0.5]
        },
        "reasoning": "当前失业率较低,不平等程度中等,维持当前税率..."
      }
    ]
  }
}
```

### 10.7 数据流性能统计

| 操作 | 每步次数 | 数据量 | 总计 (240 步) |
|-----|---------|--------|--------------|
| **Agent 状态提取** | 100 | ~200 bytes/agent | 4.8 MB |
| **LLM API 调用** | 100 | ~1 KB prompt/agent | 24 MB |
| **LLM 响应解析** | 100 | ~200 bytes/response | 4.8 MB |
| **对话历史保存** | 100 | ~1.5 KB/turn | 36 MB |
| **组件状态更新** | 100 × 4 | ~50 bytes/update | 4.8 MB |
| **观察值生成** | 101 (含 Planner) | ~500 bytes/obs | 12 MB |
| **反思对话生成** | 100 ÷ 3 | ~500 bytes/reflection | 4 MB |
| **总计** | | | **~90 MB** |

---

## 11. 总结

本文档详细描述了经济智能体模拟系统的完整数据流程,从 Agent 的定义、初始化、决策生成、间接交互、状态更新、到最终形成完整的多智能体会话数据集。

### 关键要点

1. **Agent 定义**: 通过 `BaseAgent` 基类和两个子类 (`BasicMobileAgent`, `BasicPlanner`) 实现,使用注册表模式管理状态和动作空间。

2. **LLM 驱动**: 每个 Agent 的决策由 GPT-LLM 生成,输入包含个人状态、全局经济状态和历史对话,输出为结构化动作。

3. **间接交互**: Agent 之间不直接通信,而是通过 World 全局状态 (价格、失业率、GDP 等) 进行间接交互。

4. **数据闭环**: 形成 "状态 → 决策 → 执行 → 更新 → 观察 → 新状态" 的完整闭环,每个周期 (240 个月) 产生丰富的时间序列数据。

5. **会话管理**: 使用 `dialog_queue` 和 `dialog4ref_queue` 管理每个 Agent 的对话历史,支持反思机制 (每 3 个月),最终导出为完整的 JSON 会话日志。

6. **可扩展性**: 模块化设计允许轻松添加新的 Agent 类型、组件和经济机制,数据流保持清晰可追溯。
