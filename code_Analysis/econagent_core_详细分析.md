# EconAgent Core 源代码详细分析

## 目录

1. [概述](#概述)
2. [文件结构](#文件结构)
3. [核心文件详细分析](#核心文件详细分析)
4. [模拟执行流程](#模拟执行流程)
5. [类和方法详解](#类和方法详解)

---

## 概述

`econagent_core` 是一个基于 AI Economist 框架的经济模拟系统，用于模拟多个智能体（agents）在经济环境中的行为。该系统支持劳动、税收、消费、储蓄等经济活动，并能够计算各种经济指标如 GDP、失业率、通货膨胀率等。

### 主要特性

- **多智能体模拟**：支持多个独立的经济主体同时进行决策
- **经济组件化**：劳动、税收、消费、储蓄等经济行为被模块化为独立组件
- **指标追踪**：自动计算并追踪经济指标（GDP、失业率、通胀率等）
- **GPT 智能体支持**：支持使用 GPT 模型作为智能体决策引擎

---

## 文件结构

```
econagent_core/
├── simulate.py                 # 主模拟入口文件
├── simulate_utils.py          # 模拟辅助函数
├── config.yaml                # 配置文件
└── ai_economist/
    └── foundation/
        ├── base/              # 基础类
        │   ├── base_env.py        # 环境基类
        │   ├── base_agent.py      # 智能体基类
        │   ├── base_component.py  # 组件基类
        │   └── world.py          # 世界状态管理
        ├── components/        # 经济组件
        │   ├── simple_labor.py           # 劳动组件
        │   ├── redistribution.py         # 税收与再分配组件
        │   ├── simple_consumption.py     # 消费组件
        │   └── simple_saving.py          # 储蓄组件
        ├── scenarios/         # 场景定义
        │   └── one_step_economy/
        │       └── one_step_economy.py   # 单步经济场景
        └── agents/            # 智能体定义
            ├── mobiles.py                # 移动智能体
            └── planners.py               # 规划者（政府）
```

---

## 核心文件详细分析

### 1. simulate.py - 主模拟入口

**功能**：程序的主入口，负责初始化环境、执行模拟循环、调用 GPT 或其他策略模型生成动作。

#### 主要函数

##### `main(policy_model, num_agents, episode_length, ...)`
**功能**：主模拟函数
- **参数**：
  - `policy_model`：策略模型类型（'gpt' 或 'complex'）
  - `num_agents`：智能体数量
  - `episode_length`：模拟时间步数
  - `dialog_len`：对话历史长度（GPT 模式）
  - `beta, gamma, h`：经济参数（complex 模式）
  - `max_price_inflation`：最大价格通胀率
  - `max_wage_inflation`：最大工资通胀率

**执行流程**：
1. 加载配置文件 `config.yaml`
2. 根据策略模型类型设置环境参数
3. 创建环境实例：`env = foundation.make_env_instance(**env_config)`
4. 重置环境：`obs = env.reset()`
5. 进入模拟循环（`episode_length` 步）：
   - 如果使用 GPT：调用 `gpt_actions()` 生成动作
   - 如果使用 complex 模型：调用 `complex_actions()` 生成动作
   - 执行动作：`obs, rew, done, info = env.step(actions)`
   - 每 3 步输出进度
   - 每 6 步保存状态快照
6. 保存最终的 dense log

##### `gpt_actions(env, obs, dialog_queue, dialog4ref_queue, ...)`
**功能**：使用 GPT 模型生成智能体动作

**详细逻辑**：
1. **构建提示词**：为每个智能体构建包含其当前状态的提示词
   - 个人信息：姓名、年龄、城市、工作
   - 经济状态：技能、财富、消费、税收、利息率、价格
   - 历史回顾：工作状态变化、收入变化、价格变化

2. **调用 GPT**：
   - 每 3 步进行一次反思（reflection）
   - 使用 `get_multiple_completion()` 并行获取所有智能体的决策

3. **解析动作**：
   - 期望 JSON 格式：`{'work': 0-1, 'consumption': 0-1}`
   - `work`：工作意愿（0-1，间隔 0.02）
   - `consumption`：消费倾向（0-1，间隔 0.02）
   - 如果解析失败，使用默认值 `[1, 0.5]`

4. **记录对话**：保存每个智能体的对话历史到文件

##### `complex_actions(env, obs, beta, gamma, h)`
**功能**：使用基于经济理论的复杂模型生成动作

**模型包括**：
1. **消费函数**：
   - `consumption_len`：基于 Leonief 效用函数
   - `consumption_cats`：基于 CATS 模型（考虑收入增长和财富）

2. **工作函数**：
   - `work_income_wealth`：基于收入与财富比率的决策

---

### 2. simulate_utils.py - 辅助函数

#### 核心函数

##### `get_multiple_completion(dialogs, num_cpus, temperature, max_tokens)`
**功能**：并行调用多个 GPT 完成请求

**实现细节**：
- 使用 `multiprocessing.Pool` 实现并行处理
- 池大小：`min(num_cpus, len(dialogs))`
- 返回所有响应和总成本

##### `get_completion(dialogs, temperature, max_tokens)`
**功能**：调用单个 GPT API 请求

**实现细节**：
- API：使用 QwQ-32B 模型（通过 suanli.cn API）
- 重试机制：最多重试 20 次，每次失败后等待 6 秒
- 日志记录：记录每次 API 交互到 `simulation_run.log`
- 成本计算：基于 token 使用量

##### 其他辅助函数
- `prettify_document()`：清理文档格式
- `format_numbers()`：格式化数字为字符串
- `format_percentages()`：格式化百分比
- `log_api_interaction()`：记录 API 交互日志

---

### 3. base_env.py - 环境基类

**类**：`BaseEnvironment`（抽象基类）

#### 核心属性

```python
self.world          # World 对象，管理空间和智能体状态
self.n_agents       # 移动智能体数量
self._components    # 组件列表
self._episode_length  # 单个回合的时间步数
self._completions   # 已完成的回合数
self.dense_log      # 详细日志
```

#### 核心方法

##### `__init__(...)`
**功能**：初始化环境

**执行步骤**：
1. 注册实体（resources, landmarks, endogenous）
2. 创建 World 对象
3. 初始化组件对象
4. 为每个智能体注册：
   - inventory（库存）
   - consumption（消费）
   - investment（投资）
   - saving（储蓄）
   - income（收入）
   - endogenous（内生变量）
   - components（组件）

##### `reset(seed_state, force_dense_logging, ...)`
**功能**：重置环境到初始状态

**执行流程**：
1. 设置随机种子（如果提供）
2. 决定是否进行详细日志记录
3. 重置 dense_log 和 replay_log
4. 调用 `reset_starting_layout()`：重置环境布局（场景实现）
5. 调用 `reset_agent_states()`：重置智能体状态（场景实现）
6. 调用每个组件的 `reset()`
7. 调用 `additional_reset_steps()`：额外重置步骤（场景实现）
8. 重置所有智能体的动作为 NO-OP
9. 重置时间步为 0
10. 生成初始观察值
11. 返回观察值

##### `step(actions, seed_state)`
**功能**：执行一个时间步

**执行流程**：
1. 解析动作：`parse_actions(actions)`
2. 设置随机种子（如果提供）
3. 记录到 replay_log
4. 如果进行详细日志记录：
   - 记录世界状态（每 `world_dense_log_frequency` 步）
   - 记录智能体状态和动作
5. 增加时间步：`self.world.timestep += 1`
6. **执行组件步骤**：
   ```python
   for component in self._components:
       component.component_step()
   ```
7. **执行场景步骤**：`self.scenario_step()`
8. **生成观察值**：`obs = self._generate_observations()`
9. **计算奖励**：`rew = self._generate_rewards()`
10. **检查是否完成**：`done = {"__all__": self.world.timestep >= self._episode_length}`
11. 如果完成：
    - 完成详细日志
    - 增加完成计数
    - 将指标添加到 info
12. 重置所有智能体动作为 NO-OP
13. 返回 `obs, rew, done, info`

##### `_generate_observations(flatten_observations, flatten_masks)`
**功能**：生成观察值

**流程**：
1. 初始化空观察字典
2. 从场景获取观察：`self.generate_observations()`
3. 从每个组件获取观察：`component.obs()`
4. 如果 `flatten_observations=True`：展平观察为单一 "flat" 字段
5. 添加智能体特定的规划者观察
6. 为每个智能体生成动作掩码
7. 返回观察字典

##### `_generate_rewards()`
**功能**：计算奖励

**实现**：调用场景的 `compute_reward()` 方法

---

### 4. world.py - 世界状态管理

#### `Maps` 类

**功能**：管理环境的空间配置

**核心属性**：
```python
self._maps          # 实体地图字典
self._agent_locs    # 智能体位置列表
self._unoccupied    # 未占用位置的布尔地图
self._accessibility # 可访问性地图
```

**核心方法**：
- `set_agent_loc(agent, r, c)`：设置智能体位置
- `clear_agent_loc(agent)`：清除智能体位置
- `get(entity_name)`：获取实体地图
- `set(entity_name, map_state)`：设置实体地图
- `is_accessible(r, c, agent_id)`：检查位置是否可访问

#### `World` 类

**功能**：管理环境的空间和智能体状态

**核心属性**：
```python
self.maps           # Maps 对象
self.agents         # 移动智能体列表
self.planner        # 规划者智能体
self.timestep       # 当前时间步
# 经济指标（在 additional_reset_steps 中初始化）
self.price          # 价格历史
self.wage           # 工资历史
self.inflation      # 通胀率历史
self.wage_inflation # 工资通胀率历史
self.unemployment   # 失业数历史
self.nominal_gdp    # 名义 GDP 历史
self.real_gdp       # 实际 GDP 历史
self.unemployment_rate_inflation  # 失业率变化
self.nominal_gdp_inflation        # 名义 GDP 增长率
self.real_gdp_inflation          # 实际 GDP 增长率
self.interest_rate  # 利率历史
self.period         # 周期长度（月数）
self.total_products # 当前总产品数
```

**核心方法**：
- `set_agent_loc(agent, r, c)`：设置智能体位置
- `get_random_order_agents()`：随机顺序返回智能体
- `is_valid(r, c)`：检查坐标是否有效
- `can_agent_occupy(r, c, agent)`：检查智能体是否能占用位置

---

### 5. base_agent.py - 智能体基类

**类**：`BaseAgent`（抽象基类）

#### 核心属性

```python
self.idx            # 智能体唯一标识符
self.multi_action_mode  # 是否允许多动作模式
self.action         # 当前动作字典
self.action_dim     # 动作维度字典
self.state          # 智能体状态
  ├── loc           # 位置 [r, c]
  ├── inventory     # 库存字典（如 {'Coin': 100}）
  ├── escrow        # 托管字典
  ├── consumption   # 消费字典
  ├── investment    # 投资字典
  ├── saving        # 储蓄字典
  ├── income        # 收入字典
  └── endogenous    # 内生变量字典
```

#### 核心方法

##### `register_inventory(resources)`
**功能**：注册库存资源
- 为每个资源初始化 inventory 和 escrow 字段

##### `register_components(components)`
**功能**：注册组件
- 为每个组件获取动作数量
- 设置动作空间和维度
- 添加组件的额外状态字段

##### `parse_actions(actions)`
**功能**：解析动作

**多动作模式**：
- 期望动作是列表，长度等于动作子空间数量
- 为每个子空间设置对应动作

**单动作模式**：
- 如果动作是字典：直接设置对应组件动作
- 如果动作是整数：使用 `single_action_map` 查找对应组件和动作

##### `inventory_to_escrow(resource, amount)`
**功能**：将资源从库存移到托管

**逻辑**：
```python
transferred = min(inventory[resource], amount)
inventory[resource] -= transferred
escrow[resource] += transferred
return transferred
```

##### `total_endowment(resource)`
**功能**：获取资源的总禀赋（库存+托管）

---

### 6. base_component.py - 组件基类

**类**：`BaseComponent`（抽象基类）

#### 抽象方法（必须实现）

##### `get_n_actions(agent_cls_name)`
**返回**：该组件为指定类型智能体添加的动作数量
- 返回 `None`：不添加动作
- 返回 `int`：添加 n 个动作
- 返回 `list`：添加多个动作子空间

##### `get_additional_state_fields(agent_cls_name)`
**返回**：该组件为智能体添加的额外状态字段字典
- 格式：`{"state_field": reset_value}`

##### `component_step()`
**功能**：执行组件的核心逻辑
- 处理智能体的动作
- 更新世界状态

##### `generate_observations()`
**返回**：该组件生成的观察值字典
- 格式：`{agent.idx: observation_dict}`

##### `generate_masks(completions)`
**返回**：动作掩码字典
- 格式：`{agent.idx: mask_array}`
- mask 中 1 表示有效动作，0 表示无效动作

#### 可选方法

##### `additional_reset_steps()`
**功能**：组件特定的重置步骤

##### `get_metrics()`
**返回**：组件相关的指标字典

##### `get_dense_log()`
**返回**：详细日志数据

---

### 7. one_step_economy.py - 单步经济场景

**类**：`OneStepEconomy`（继承自 `BaseEnvironment`）

#### 核心属性

```python
self.agent_reward_type  # 智能体奖励类型
self.planner_reward_type  # 规划者奖励类型
self.isoelastic_etas    # 等弹性效用参数
self.labor_exponent     # 劳动指数
self.labor_cost         # 劳动成本系数
self.curr_optimization_metrics  # 当前优化指标
# 价格和技能变化参数
self.enable_skill_change
self.enable_price_change
self.skill_change
self.price_change
self.period             # 周期（月）
```

#### 场景实现方法

##### `reset_starting_layout()`
**功能**：重置环境布局（此场景中为空）

##### `reset_agent_states()`
**功能**：重置智能体状态

**执行步骤**：
1. 清除智能体位置
2. 清空所有智能体的库存、消费、投资、储蓄、收入、内生变量
3. 设置规划者的初始硬币
4. 从 `data/profiles.json` 加载智能体档案
5. 随机分配年龄、姓名、城市
6. 设置所有智能体初始职业为失业

##### `scenario_step()`
**功能**：更新世界状态

**执行步骤**：
1. 调用 `set_offer()`：为失业智能体设置工作机会

##### `generate_observations()`
**功能**：生成场景观察值

**返回**：
- 对于每个智能体：空字典（此场景不提供智能体观察）
- 对于规划者：
  - `normalized_per_capita_productivity`：标准化人均生产力
  - `equality`：平等性指标
  - `normalized_per_capita_cum_pretax_income`：标准化人均累计税前收入
  - `normalized_per_capita_consumption`：标准化人均消费
  - `normalized_per_capita_investment`：标准化人均投资
  - `normalized_per_capita_saving`：标准化人均储蓄

##### `compute_reward()`
**功能**：计算奖励

**实现**：
1. 计算当前优化指标（效用/社会福利）
2. 奖励 = 当前指标 - 上一步指标（边际效用/福利）

##### `additional_reset_steps()`
**功能**：额外的重置步骤

**执行步骤**：
1. 初始化 World 对象的经济指标列表
2. 设置初始价格为所有智能体的平均技能
3. 设置初始利率为 0.03
4. 调用 `set_offer()` 设置工作机会
5. 计算初始优化指标

##### `scenario_metrics()`
**功能**：计算场景指标

**返回指标**：
- 社会指标：
  - `social/productivity`：总生产力
  - `social/cum_pretax_income`：累计税前收入
  - `social/consumption`：总消费
  - `social/investment`：总投资
  - `social/saving`：总储蓄
  - `social/equality`：平等性
- 社会福利：
  - `social_welfare/coin_eq_times_productivity`
  - `social_welfare/inv_income_weighted_utility`
- 平均禀赋和内生变量
- 平均效用

##### `get_current_optimization_metrics(...)`
**功能**：计算当前优化指标

**智能体奖励类型**：
1. `isoelastic_coin_minus_labor`：
   ```
   u = (c^(1-η) - 1)/(1-η) - labor_cost * labor
   ```
2. `coin_minus_labor_cost`：
   ```
   u = c - labor_cost * labor^λ
   ```

**规划者奖励类型**：
1. `coin_eq_times_productivity`：平等性 × 生产力
2. `inv_income_weighted_utility`：收入加权的效用总和

---

### 8. simple_labor.py - 劳动组件

**类**：`SimpleLabor`（继承自 `BaseComponent`）

#### 核心属性

```python
self.num_labor_hours  # 最大劳动小时数
self.labor_step       # 劳动步长
self.n_actions        # 动作数量
self.skills           # 智能体技能分布（Pareto 分布）
self.pareto_param     # Pareto 分布参数
```

#### 核心方法

##### `get_n_actions(agent_cls_name)`
**返回**：对于 "BasicMobileAgent" 返回 `self.n_actions`，其他返回 `None`

##### `get_additional_state_fields(agent_cls_name)`
**返回**：
```python
{
    "skill": 0,
    "expected skill": 0,
    "production": 0
}
```

##### `component_step()`
**功能**：执行劳动组件逻辑

**执行步骤**：
1. 对于每个智能体（随机顺序）：
   - 获取劳动动作（0 = NO-OP）
   - 如果动作 > 0：
     - 计算工作小时数：`hours_worked = action * labor_step`
     - 更新内生变量：`agent.endogenous["Labor"] = hours_worked`
     - 计算收入：`payoff = hours_worked * skill`
     - 更新收入和生产：`agent.income["Coin"] = payoff`, `agent.state["production"] += payoff`
     - 更新库存：`agent.inventory["Coin"] += payoff`
     - 根据当前价格计算产品：`agent.inventory["Products"] = Coin / price`

2. 计算总劳动和总供应
3. 更新世界总产品数
4. 更新年度 GDP 和失业统计
5. 如果是周期末：计算失业率、GDP 增长率
6. 如果是新年：所有智能体年龄+1
7. 更新职业状态：
   - 如果工作：`job = offer`
   - 如果失业：`expected skill *= 0.98`（技能衰减）

##### `generate_observations()`
**返回**：
```python
{
    agent.idx: {
        "skill": normalized_skill,
        "labor": labor_hours,
        "age": age / 60
    }
}
```

---

### 9. redistribution.py - 税收与再分配组件

**类**：`PeriodicBracketTax`（继承自 `BaseComponent`）

#### 核心属性

```python
self.tax_model        # 税收模型类型
self.period           # 税收周期
self.n_brackets       # 税收档次数量
self.bracket_cutoffs  # 税收档次分界点
self.bracket_sizes    # 每个档次的大小
self.curr_bracket_tax_rates  # 当前边际税率
self.disc_rates       # 离散化的税率选项
self.tax_cycle_pos    # 税收周期位置
self.last_coin        # 每个智能体的上期硬币
self.last_income      # 每个智能体的上期收入
```

#### 核心方法

##### `get_n_actions(agent_cls_name)`
**返回**：
- 对于 "BasicPlanner"：
  - 如果 `tax_model == "model_wrapper"`：
    - 返回 `[("TaxIndexBracket_XXX", n_disc_rates), ...]`
    - 为每个税收档次提供一个动作子空间
- 其他：返回 0

##### `component_step()`
**功能**：执行税收逻辑

**执行步骤**：
1. **如果是税收周期开始（`tax_cycle_pos == 1`）**：
   - 如果 `tax_model == "model_wrapper"`：调用 `set_new_period_rates_model()` 使用规划者动作设置税率
   - 如果 `tax_model == "saez"`：调用 `compute_and_set_new_period_rates_from_saez_formula()` 使用 Saez 公式计算最优税率

2. **如果是税收周期结束（`tax_cycle_pos >= period`）**：
   - 调用 `enact_taxes()`：征税并重新分配

3. 增加税收周期位置

##### `enact_taxes()`
**功能**：征税并重新分配

**执行步骤**：
1. 对于每个智能体：
   - 计算期间收入：`income = production - last_coin`
   - 计算应缴税额：`tax_due = taxes_due(income)`
   - 实际征税（不超过库存硬币）
   - 计算边际税率和有效税率
   - 从库存中扣除税款

2. 计算人均税收：`lump_sum = total_tax / n_agents`

3. 为每个智能体发放 lump sum

4. 更新 `last_coin` 为当前生产

5. 记录税收信息到 `self.taxes`

##### `taxes_due(income)`
**功能**：计算应缴税额

**逻辑**：
```python
for each bracket:
    income_in_bracket = min(bracket_size, max(0, income - bracket_cutoff))
    tax += income_in_bracket * bracket_rate
return total_tax
```

##### `marginal_rate(income)`
**功能**：返回该收入水平的边际税率

**逻辑**：找到收入所在的税收档次，返回对应的税率

##### `generate_observations()`
**返回**：
- 对于所有智能体：
  - `is_tax_day`：是否是税收日
  - `is_first_day`：是否是周期第一天
  - `tax_phase`：税收周期进度
  - `last_incomes`：上期收入（排序）
  - `curr_rates`：当前税率
  - `marginal_rate`：当前边际税率

- 对于规划者（额外）：
  - `last_consumption`：上期消费（排序）
  - `last_investment`：上期投资（排序）
  - `last_saving`：上期储蓄（排序）

- 对于每个智能体的规划者观察（`"p" + agent.idx`）：
  - `last_income`：该智能体上期收入
  - `tax_paid`：该智能体税款
  - `lump_sum`：该智能体获得的再分配
  - `last_marginal_rate`：上期边际税率
  - `curr_marginal_rate`：当前边际税率

---

### 10. simple_consumption.py - 消费组件

**类**：`SimpleConsumption`（继承自 `BaseComponent`）

#### 核心属性

```python
self.consumption_rate_step  # 消费率步长
self.n_actions              # 动作数量
self.max_price_inflation    # 最大价格通胀率
self.max_wage_inflation     # 最大工资通胀率
```

#### 核心方法

##### `get_n_actions(agent_cls_name)`
**返回**：对于 "BasicMobileAgent" 返回 `self.n_actions`

##### `component_step()`
**功能**：执行消费逻辑

**执行步骤**：
1. 记录上期总产品数

2. 对于每个智能体（随机顺序）：
   - 获取消费动作（0 = NO-OP）
   - 如果动作 > 0：
     - 计算消费率：`consumption_rate = action * consumption_rate_step`
     - 更新内生变量：`agent.endogenous["Consumption Rate"] = consumption_rate`
     - 计算消费金额：`consumption = total_endowment("Coin") * consumption_rate`
     - 计算需求：`demand = consumption / price`
     - 累加总需求
     - 如果总产品 >= 需求：
       - 减少总产品
       - 消费全额
     - 否则：
       - 消费所有剩余产品
       - 总产品归零
     - 更新消费记录和库存

3. **工资变化**（如果启用）：
   - 计算供需差异率：`(demand - supply) / max(demand, supply)`
   - 对于每个智能体：
     - 随机调整技能：`skill *= (1 + uniform(0, change_rate * max_wage_inflation))`
   - 记录平均工资
   - 如果是周期末：计算工资通胀率

4. **价格变化**（如果启用）：
   - 计算价格通胀：`inflation = uniform(0, change_rate * max_price_inflation)`
   - 更新价格：`price *= (1 + inflation)`
   - 如果是周期末：计算价格通胀率

##### `generate_observations()`
**返回**：
```python
{
    agent.idx: {
        "Consumption Rate": consumption_rate,
        "price": normalized_price
    }
}
```

---

### 11. simple_saving.py - 储蓄组件

**类**：`SimpleSaving`（继承自 `BaseComponent`）

#### 核心属性

```python
self.n_actions  # None（无动作）
```

#### 核心方法

##### `get_n_actions(agent_cls_name)`
**返回**：`None`（此组件不添加动作）

##### `component_step()`
**功能**：执行储蓄逻辑

**执行步骤**：
1. **如果是周期末（`timestep % period == 0`）**：
   - 对于每个智能体：
     - 计算储蓄：`saving = total_endowment("Coin")`
     - 计算利息：`payoff = interest_rate * saving`
     - 增加库存：`inventory["Coin"] += payoff`

   - **如果不是第一个周期**：
     - 使用泰勒规则计算利率：
       ```python
       natural_interest_rate = 0.01
       target_inflation = 0.02
       interest_rate = natural_interest_rate + target_inflation
                     + inflation_coeff * (inflation - target_inflation)
                     + unemployment_coeff * (natural_unemployment - unemployment)
       ```
     - 更新 `world.interest_rate`

##### `generate_observations()`
**返回**：
```python
{
    agent.idx: {
        "Saving Return": interest_rate,
        "wealth": normalized_wealth
    }
}
```

---

## 模拟执行流程

### 整体流程图

```
开始
  ↓
1. 加载配置 (config.yaml)
  ↓
2. 创建环境实例 (foundation.make_env_instance)
  ├── 注册实体 (resources, landmarks, endogenous)
  ├── 创建 World 对象
  │   ├── 创建 Maps 对象
  │   ├── 创建智能体对象
  │   └── 创建规划者对象
  ├── 初始化组件
  │   ├── SimpleLabor
  │   ├── PeriodicBracketTax
  │   ├── SimpleConsumption
  │   └── SimpleSaving
  └── 为智能体注册组件和状态
  ↓
3. 重置环境 (env.reset)
  ├── 场景重置
  │   ├── reset_starting_layout()
  │   ├── reset_agent_states()
  │   └── additional_reset_steps()
  ├── 组件重置
  │   ├── SimpleLabor.reset()
  │   ├── PeriodicBracketTax.reset()
  │   ├── SimpleConsumption.reset()
  │   └── SimpleSaving.reset()
  ├── 重置智能体动作
  ├── 重置时间步 (timestep = 0)
  └── 生成初始观察
  ↓
4. 进入模拟循环 (episode_length 步)
  ↓
  [循环开始]
    ↓
  5. 生成动作
    ├── 如果使用 GPT: gpt_actions()
    │   ├── 为每个智能体构建提示词
    │   ├── 调用 GPT API (get_multiple_completion)
    │   ├── 解析 JSON 响应
    │   └── 返回动作字典
    └── 如果使用 complex: complex_actions()
        ├── 使用经济模型计算消费
        ├── 使用经济模型决定工作
        └── 返回动作字典
    ↓
  6. 执行环境步骤 (env.step)
    ├── 解析动作
    ├── 记录日志（如果启用）
    ├── 时间步 +1
    ├── 执行组件步骤（顺序执行）
    │   ├── SimpleLabor.component_step()
    │   │   ├── 处理每个智能体的劳动动作
    │   │   ├── 计算收入和生产
    │   │   ├── 更新 GDP 和失业统计
    │   │   └── 更新职业状态
    │   ├── PeriodicBracketTax.component_step()
    │   │   ├── 如果是周期开始: 设置税率
    │   │   ├── 如果是周期结束: 征税并再分配
    │   │   └── 更新税收周期位置
    │   ├── SimpleConsumption.component_step()
    │   │   ├── 处理每个智能体的消费动作
    │   │   ├── 更新产品库存
    │   │   ├── 调整工资（如果启用）
    │   │   └── 调整价格（如果启用）
    │   └── SimpleSaving.component_step()
    │       ├── 如果是周期末: 发放利息
    │       └── 使用泰勒规则更新利率
    ├── 执行场景步骤
    │   └── scenario_step() [设置工作机会]
    ├── 生成观察
    │   ├── 从场景获取观察
    │   ├── 从每个组件获取观察
    │   ├── 生成动作掩码
    │   └── 返回观察字典
    ├── 计算奖励
    │   └── 基于效用/社会福利的边际变化
    ├── 检查是否完成
    └── 返回 (obs, rew, done, info)
    ↓
  7. 保存状态（每 6 步）
    ↓
  [循环结束: 重复 4-7 直到 episode_length]
    ↓
8. 保存最终 dense log
  ↓
结束
```

### 详细时间步执行顺序

假设当前时间步为 t，下面是详细的执行顺序：

#### 第 t 步

```
1. env.step(actions) 被调用
   ├── actions = {'0': [work_0, consumption_0], '1': [work_1, consumption_1], ..., 'p': [tax_actions]}

2. 解析动作
   ├── 对于每个智能体:
   │   └── agent.parse_actions(actions[agent.idx])
   │       └── 设置 agent.action[component_name] = action_value

3. world.timestep += 1

4. 组件执行（按配置顺序）

   [1] SimpleLabor.component_step()
       ├── 对于每个智能体（随机顺序）:
       │   ├── work_action = agent.get_component_action('SimpleLabor')
       │   ├── if work_action > 0:
       │   │   ├── hours = work_action * labor_step
       │   │   ├── income = hours * skill
       │   │   ├── agent.income['Coin'] = income
       │   │   ├── agent.inventory['Coin'] += income
       │   │   ├── agent.state['production'] += income
       │   │   └── agent.inventory['Products'] = Coin / price
       │   └── else: 失业
       ├── 计算总供应 = sum(hours * productivity_per_labor)
       ├── world.total_products += 总供应
       ├── 更新 GDP 统计
       ├── 更新失业统计
       └── if timestep % period == 0: 计算年度增长率

   [2] PeriodicBracketTax.component_step()
       ├── tax_cycle_pos 位置
       ├── if tax_cycle_pos == 1 (周期开始):
       │   ├── if tax_model == 'model_wrapper':
       │   │   └── 从规划者动作中读取税率
       │   └── if tax_model == 'saez':
       │       └── 使用 Saez 公式计算最优税率
       ├── if tax_cycle_pos >= period (周期结束):
       │   └── enact_taxes():
       │       ├── 对于每个智能体:
       │       │   ├── income = production - last_coin
       │       │   ├── tax = taxes_due(income)
       │       │   ├── agent.inventory['Coin'] -= tax
       │       │   └── 记录税收信息
       │       ├── lump_sum = total_tax / n_agents
       │       └── 对于每个智能体:
       │           └── agent.inventory['Coin'] += lump_sum
       └── tax_cycle_pos += 1

   [3] SimpleConsumption.component_step()
       ├── 对于每个智能体（随机顺序）:
       │   ├── consumption_action = agent.get_component_action('SimpleConsumption')
       │   ├── if consumption_action > 0:
       │   │   ├── rate = consumption_action * consumption_rate_step
       │   │   ├── consumption = total_endowment('Coin') * rate
       │   │   ├── demand = consumption / price
       │   │   ├── if world.total_products >= demand:
       │   │   │   ├── world.total_products -= demand
       │   │   │   └── 消费全额
       │   │   └── else:
       │   │       ├── 消费剩余产品
       │   │       └── world.total_products = 0
       │   │   ├── agent.consumption['Coin'] = consumption
       │   │   └── agent.inventory['Coin'] -= consumption
       │   └── 累加总需求
       ├── if enable_skill_change:
       │   └── 根据供需差异调整所有智能体技能
       ├── if enable_price_change:
       │   └── 根据供需差异调整价格
       └── if timestep % period == 0: 计算年度通胀率

   [4] SimpleSaving.component_step()
       ├── if timestep % period == 0:
       │   ├── 对于每个智能体:
       │   │   ├── saving = total_endowment('Coin')
       │   │   ├── interest = interest_rate * saving
       │   │   └── agent.inventory['Coin'] += interest
       │   └── if timestep > period:
       │       └── 使用泰勒规则更新利率

5. scenario_step()
   └── set_offer(): 为失业智能体设置工作机会

6. 生成观察
   ├── scenario.generate_observations()
   ├── SimpleLabor.generate_observations()
   ├── PeriodicBracketTax.generate_observations()
   ├── SimpleConsumption.generate_observations()
   ├── SimpleSaving.generate_observations()
   └── 生成动作掩码

7. 计算奖励
   └── scenario.compute_reward()
       ├── 计算当前效用/社会福利
       └── reward = current - previous

8. 检查是否完成
   └── done = {'__all__': timestep >= episode_length}

9. 如果完成:
   ├── 完成 dense log
   └── 计算 metrics

10. 返回 (obs, rew, done, info)
```

### 关键变量的生命周期

#### 每个时间步更新的变量

**智能体状态**：
- `agent.inventory['Coin']`：劳动组件增加收入 → 消费组件减少消费 → 储蓄组件增加利息
- `agent.inventory['Products']`：劳动组件设置 → 消费组件减少
- `agent.consumption['Coin']`：消费组件设置
- `agent.income['Coin']`：劳动组件设置
- `agent.state['production']`：劳动组件累加
- `agent.state['endogenous']['Labor']`：劳动组件设置
- `agent.state['endogenous']['Consumption Rate']`：消费组件设置
- `agent.state['endogenous']['job']`：劳动组件更新
- `agent.state['skill']`：消费组件可能调整

**世界状态**：
- `world.total_products`：劳动组件增加 → 消费组件减少
- `world.price`：消费组件可能增加新价格
- `world.wage`：消费组件可能增加新工资
- `world.timestep`：每步 +1

#### 周期性更新的变量（每 period 步）

**经济指标**：
- `world.unemployment[year]`：每步累加
- `world.nominal_gdp[year]`：每步累加
- `world.real_gdp[year]`：每步累加
- `world.interest_rate`：储蓄组件在周期末计算新利率
- `world.inflation`：消费组件在周期末计算
- `world.wage_inflation`：消费组件在周期末计算
- `world.unemployment_rate_inflation`：劳动组件在周期末计算
- `world.nominal_gdp_inflation`：劳动组件在周期末计算
- `world.real_gdp_inflation`：劳动组件在周期末计算

**税收周期**：
- `tax_cycle_pos`：每步 +1
- 当 `tax_cycle_pos == 1`：设置新税率
- 当 `tax_cycle_pos >= period`：征税并再分配，然后重置为 0

---

## 类和方法详解

### 重要设计模式

#### 1. 组件模式（Component Pattern）

所有经济行为都被封装为组件，每个组件继承自 `BaseComponent` 并实现：
- `component_step()`：核心逻辑
- `generate_observations()`：生成观察
- `generate_masks()`：生成动作掩码
- `get_n_actions()`：定义动作空间
- `get_additional_state_fields()`：定义额外状态

**优点**：
- 模块化：可以轻松添加/移除经济行为
- 可组合：不同组件可以组合创建不同的经济场景
- 可扩展：新组件只需继承基类

#### 2. 注册表模式（Registry Pattern）

使用注册表管理场景、组件、智能体、实体类：
```python
@scenario_registry.add
class OneStepEconomy(BaseEnvironment):
    name = "one-step-economy"
    ...

# 使用时
ScenarioClass = scenario_registry.get("one-step-economy")
```

**优点**：
- 解耦：类的定义和使用分离
- 动态：可以在运行时选择类
- 可配置：通过配置文件指定使用的类

#### 3. 观察者模式（Observer Pattern）

环境（BaseEnvironment）协调场景和组件，收集它们的观察值和指标：
```python
# 环境协调观察值
obs = {}
obs.update(scenario.generate_observations())
for component in components:
    obs.update(component.generate_observations())
```

#### 4. 模板方法模式（Template Method Pattern）

`BaseEnvironment.step()` 定义了执行流程的模板：
```python
def step(self, actions):
    # 1. 解析动作
    self.parse_actions(actions)
    # 2. 增加时间步
    self.world.timestep += 1
    # 3. 执行组件（模板）
    for component in self._components:
        component.component_step()
    # 4. 执行场景（模板）
    self.scenario_step()
    # 5. 生成观察
    obs = self._generate_observations()
    # 6. 计算奖励
    rew = self._generate_rewards()
    # 7. 检查完成
    done = ...
    return obs, rew, done, info
```

### 关键算法

#### 1. Pareto 技能分布

在 `SimpleLabor` 组件中，智能体技能遵循 Pareto 分布：

```python
# 生成 1000 批样本，每批 n_agents 个
pareto_samples = np.random.pareto(pareto_param, size=(1000, n_agents))
# 裁剪到 [1, payment_max_skill_multiplier]
clipped_skills = np.minimum(
    payment_max_skill_multiplier,
    (payment_max_skill_multiplier - 1) * pareto_samples + 1
)
# 排序
sorted_clipped_skills = np.sort(clipped_skills, axis=1)
# 取平均作为每个技能等级的技能值
self.skills = sorted_clipped_skills.mean(axis=0)
```

**意义**：模拟现实中的技能不平等，少数人具有高技能，多数人技能较低。

#### 2. 税收计算（Bracket Tax）

边际税率制度：不同收入区间适用不同税率。

```python
def taxes_due(income):
    # 对于每个税收档次
    for i, (cutoff, size, rate) in enumerate(zip(bracket_cutoffs, bracket_sizes, tax_rates)):
        # 计算该档次内的收入
        income_in_bracket = min(size, max(0, income - cutoff))
        # 累加该档次的税款
        tax += income_in_bracket * rate
    return tax
```

**例子**：
- 档次：[0, 100, 200]
- 税率：[0.1, 0.2, 0.3]
- 收入：250

计算：
- 第一档 [0-100]：100 × 0.1 = 10
- 第二档 [100-200]：100 × 0.2 = 20
- 第三档 [200-∞]：50 × 0.3 = 15
- 总税：45

#### 3. Saez 公式（最优税率）

基于 Saez 的最优税收理论：

```python
def get_saez_marginal_rates(gz, az, elas):
    """
    gz: 平均 Pareto 权重 (>= z 的收入者)
    az: Pareto 参数
    elas: 劳动供给弹性
    """
    tau = (1 - gz) / (1 - gz + az * elas)
    return tau
```

**意义**：
- 平衡效率（elasticity）和平等（Pareto weights）
- 高收入者承担更高税率，但要考虑对劳动供给的负面影响

#### 4. 泰勒规则（利率设定）

在 `SimpleSaving` 组件中使用泰勒规则设定利率：

```python
natural_rate = 0.01
target_inflation = 0.02
inflation_coeff = 0.5
unemployment_coeff = 0.5

interest_rate = natural_rate + target_inflation \
              + inflation_coeff * (inflation - target_inflation) \
              + unemployment_coeff * (natural_unemployment - unemployment)
```

**意义**：
- 通胀高于目标：提高利率抑制通胀
- 失业率高：降低利率刺激经济

#### 5. 效用函数

两种智能体效用函数：

**a. 等弹性效用（Isoelastic）**：

```python
def isoelastic_utility(consumption, labor, eta, labor_cost):
    # eta 控制风险厌恶程度
    utility = (consumption ** (1 - eta) - 1) / (1 - eta)
    utility -= labor_cost * labor
    return utility
```

**b. 劳动成本（Coin Minus Labor Cost）**：

```python
def coin_minus_labor_cost(consumption, labor, lambda_, labor_cost):
    # lambda 控制劳动的负效用增长速度
    utility = consumption - labor_cost * (labor ** lambda_)
    return utility
```

#### 6. 社会福利函数

两种规划者社会福利函数：

**a. 平等×生产力**：

```python
def coin_eq_times_productivity(coin_endowments, equality_weight):
    productivity = sum(coin_endowments)
    equality = 1 - gini(coin_endowments)
    swf = equality ** equality_weight * productivity
    return swf
```

**b. 收入加权效用**：

```python
def inv_income_weighted_utility(coin_endowments, utilities):
    weights = 1 / (coin_endowments + epsilon)
    weights /= sum(weights)  # 归一化
    swf = sum(weights * utilities)
    return swf
```

**意义**：
- 第一种直接平衡平等和总产出
- 第二种给予低收入者更高权重（类似 Rawlsian 社会福利）

### 数据流向

#### 输入 → 环境 → 输出

```
输入 (t-1 时刻):
  ├── actions (智能体和规划者的动作)
  │   ├── agent.action['SimpleLabor'] = work_hours
  │   ├── agent.action['SimpleConsumption'] = consumption_rate
  │   └── planner.action['PeriodicBracketTax.TaxIndexBracket_XXX'] = tax_rate_index

环境处理 (t 时刻):
  ├── [1] 劳动组件
  │   ├── 输入: work_hours, skill, price
  │   ├── 处理: income = work_hours * skill
  │   └── 输出: 更新 inventory['Coin'], inventory['Products'], income, production
  ├── [2] 税收组件
  │   ├── 输入: tax_rate_index (如果周期开始), production (如果周期结束)
  │   ├── 处理: 计算税款, 重新分配
  │   └── 输出: 更新 inventory['Coin']
  ├── [3] 消费组件
  │   ├── 输入: consumption_rate, inventory['Coin'], price, total_products
  │   ├── 处理: 消费商品, 更新供需, 调整价格/工资
  │   └── 输出: 更新 inventory['Coin'], consumption, total_products, price, skill
  └── [4] 储蓄组件
      ├── 输入: inventory['Coin'], interest_rate, inflation, unemployment
      ├── 处理: 发放利息, 更新利率
      └── 输出: 更新 inventory['Coin'], interest_rate

输出 (t 时刻):
  ├── obs (观察值)
  │   ├── 智能体观察
  │   │   ├── skill, labor, age (劳动)
  │   │   ├── tax_phase, curr_rates, marginal_rate (税收)
  │   │   ├── consumption_rate, price (消费)
  │   │   └── wealth, interest_rate (储蓄)
  │   └── 规划者观察
  │       ├── equality, productivity, per_capita_income, etc. (场景)
  │       └── last_incomes, curr_rates, tax_paid, etc. (税收)
  ├── rew (奖励)
  │   ├── 智能体: Δutility (效用变化)
  │   └── 规划者: Δsocial_welfare (社会福利变化)
  ├── done (是否完成)
  │   └── {'__all__': timestep >= episode_length}
  └── info (额外信息)
      └── metrics (如果完成)
```

### 配置文件 (config.yaml)

#### 环境配置 (`env`)

```yaml
env:
  n_agents: 100                   # 智能体数量
  episode_length: 240             # 回合长度（月）
  period: 12                      # 周期长度（月/年）
  scenario_name: one-step-economy # 场景名称

  # 奖励配置
  agent_reward_type: isoelastic_coin_minus_labor  # 智能体奖励类型
  isoelastic_etas: [0.5, 0.5]     # 等弹性参数 [消费, 产品]
  labor_exponent: 2               # 劳动指数
  labor_cost: 1                   # 劳动成本系数
  planner_reward_type: inv_income_weighted_utility  # 规划者奖励类型

  # 变化控制
  enable_skill_change: true       # 启用技能变化
  enable_price_change: true       # 启用价格变化
  skill_change: 0.02              # 技能变化率
  price_change: 0.02              # 价格变化率

  # 观察和动作
  flatten_masks: true             # 展平动作掩码
  flatten_observations: true      # 展平观察值
  multi_action_mode_agents: true  # 智能体多动作模式
  multi_action_mode_planner: true # 规划者多动作模式

  # 日志
  dense_log_frequency: 1          # 详细日志频率

  # 组件配置
  components:
    - SimpleLabor:
        mask_first_step: false
        pareto_param: 8             # Pareto 分布参数
        payment_max_skill_multiplier: 950  # 最大技能倍数
        labor_step: 168             # 劳动步长（小时/周）
        num_labor_hours: 168        # 最大劳动小时数
        scale_obs: true

    - PeriodicBracketTax:
        bracket_spacing: us-federal # 税收档次间距
        disable_taxes: false        # 禁用税收
        period: 1                   # 税收周期
        tax_model: us-federal-single-filer-2018-scaled  # 税收模型
        usd_scaling: 12             # 美元缩放
        scale_obs: true

    - SimpleConsumption:
        mask_first_step: false
        consumption_rate_step: 0.02  # 消费率步长
        max_price_inflation: 0.1     # 最大价格通胀率
        max_wage_inflation: 0.05     # 最大工资通胀率

    - SimpleSaving:
        mask_first_step: false
        scale_obs: true
        saving_rate: 0.00           # 储蓄率（未使用）
```

---

## 总结

### 系统特点

1. **模块化设计**：
   - 场景、组件、智能体完全解耦
   - 易于扩展和修改

2. **灵活性**：
   - 支持不同的策略模型（GPT、经济模型、RL）
   - 支持不同的税收模型（AI、Saez、固定税率）
   - 可配置的经济参数

3. **完整性**：
   - 涵盖劳动、税收、消费、储蓄等核心经济活动
   - 自动追踪 GDP、失业率、通胀率等宏观指标

4. **可扩展性**：
   - 易于添加新组件（如投资、贸易等）
   - 易于添加新场景（如多步决策、空间经济等）

### 核心执行流程总结

```
1. 初始化
   └── 创建环境 → 注册实体 → 初始化组件 → 注册智能体

2. 重置
   └── 重置场景 → 重置组件 → 重置智能体 → 生成初始观察

3. 模拟循环（每个时间步）
   ├── 生成动作（GPT 或经济模型）
   ├── 环境步骤
   │   ├── 解析动作
   │   ├── 时间步 +1
   │   ├── 执行组件（顺序）
   │   │   ├── SimpleLabor: 处理工作，计算收入
   │   │   ├── PeriodicBracketTax: 征税和再分配
   │   │   ├── SimpleConsumption: 处理消费，调整价格/工资
   │   │   └── SimpleSaving: 发放利息，更新利率
   │   ├── 执行场景: 设置工作机会
   │   ├── 生成观察
   │   ├── 计算奖励
   │   └── 检查完成
   └── 保存状态（定期）

4. 完成
   └── 保存最终日志和指标
```

### 关键经济机制

1. **劳动市场**：
   - 智能体根据技能和劳动时间获得收入
   - 技能遵循 Pareto 分布
   - 失业会导致预期技能衰减

2. **税收再分配**：
   - 边际税率制度
   - 税收后均分再分配
   - 可使用 AI 学习最优税率

3. **商品市场**：
   - 供需关系影响价格
   - 价格和工资随供需波动
   - 产品不足时无法完全消费

4. **货币政策**：
   - 利率由泰勒规则决定
   - 考虑通胀和失业率
   - 每周期发放利息

5. **宏观追踪**：
   - GDP（名义和实际）
   - 失业率
   - 通货膨胀率（价格和工资）
   - 利率

这个系统为研究税收政策、货币政策、劳动市场动态等经济问题提供了一个灵活的仿真平台。
