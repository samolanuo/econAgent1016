# EconAgent 代码库详细探索报告

## 执行摘要

本报告详细分析了EconAgent经济模拟系统中所有Agent的定义、初始化、数据流转和交互机制。该系统包含两种Agent类型（BasicMobileAgent和BasicPlanner）和四个经济组件，通过复杂的状态管理和动作处理实现完整的经济模拟。

---

## 目录
1. [Agent类的定义位置](#1-agent类的定义位置)
2. [Agent初始化与配置](#2-agent初始化与配置)
3. [数据传递与通信机制](#3-数据传递与通信机制)
4. [核心模块与架构](#4-核心模块与架构)
5. [会话与对话管理](#5-会话与对话管理)
6. [数据流转完整流程](#6-数据流转完整流程)

---

## 1. Agent类的定义位置

### 1.1 类继承树

```
object
  └── BaseAgent (基类)
      ├── BasicMobileAgent (100个实例)
      └── BasicPlanner (1个实例)
```

### 1.2 详细位置信息

| Agent类型 | 文件路径 | 关键特征 |
|-----------|---------|---------|
| **BaseAgent** | `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/base_agent.py` | 基础类，管理状态/动作/属性 |
| **BasicMobileAgent** | `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/agents/mobiles.py` | 移动Agent，100个实例，参与经济活动 |
| **BasicPlanner** | `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/agents/planners.py` | 规划者，1个实例，设置税收政策 |

### 1.3 BaseAgent 详解

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/base_agent.py` (537行)

**类名**: `BaseAgent`

**核心属性** (行64-73):
```python
self.state = dict(
    loc=[0, 0],              # 2D位置
    inventory={},            # 资源库存
    escrow={},               # 托管资产
    consumption={},          # 消费
    investment={},           # 投资
    saving={},               # 储蓄
    income={},               # 收入
    endogenous={}            # 内生变量
)

self.action = {}             # 当前动作
self.action_dim = {}         # 动作维度
self.multi_action_mode       # True=多动作模式
```

**关键方法** (行数):
- `__init__()` (38-77): 初始化Agent
- `register_inventory()` (88-94): 注册库存资源
- `register_consumption()` (96-100): 注册消费资源
- `register_investment()` (102-106): 注册投资资源
- `register_saving()` (108-112): 注册储蓄资源
- `register_income()` (114-118): 注册收入资源
- `register_endogenous()` (120-125): 注册内生变量
- `register_components()` (146-200): **关键**：注册组件，设置动作空间
- `parse_actions()` (453-484): 解析动作指令
- `flatten_masks()` (486-506): 转换掩膜

### 1.4 BasicMobileAgent 详解

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/agents/mobiles.py` (19行)

**代码**:
```python
@agent_registry.add
class BasicMobileAgent(BaseAgent):
    """
    A basic mobile agent represents an individual actor in the economic simulation.
    "Mobile" refers to agents of this type being able to move around in the 2D world.
    """
    name = "BasicMobileAgent"
```

**特征**:
- 继承BaseAgent所有功能
- 保留loc属性（可以移动）
- 代表100个经济参与者
- 可执行劳动、消费、储蓄等动作

### 1.5 BasicPlanner 详解

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/agents/planners.py` (41行)

**代码**:
```python
@agent_registry.add
class BasicPlanner(BaseAgent):
    """
    A basic planner agent represents a social planner that sets macroeconomic policy.
    Unlike the "mobile" agent, the planner does not represent an embodied agent in
    the world environment. BasicPlanner modifies the BaseAgent class to remove
    location as part of the agent state.
    """
    name = "BasicPlanner"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        del self.state["loc"]        # 删除位置属性
        self._idx = "p"              # 强制设为"p"
    
    @property
    def loc(self):
        raise AttributeError("BasicPlanner agents do not occupy a location.")
```

**特征**:
- 无位置属性
- 索引固定为"p"
- 只有1个实例
- 控制税收政策

---

## 2. Agent初始化与配置

### 2.1 环境创建全流程

**主控位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/base_env.py`

**BaseEnvironment.__init__()** (178-349行):

```
步骤1: 验证配置 (195-250)
  ├─ 验证agent_subclasses声明
  ├─ 验证world_size为[H, W]
  ├─ 验证n_agents >= 2
  └─ 验证components格式

步骤2: 初始化World对象 (318-325)
  └─ self.world = World(
        world_size, n_agents,
        resources, landmarks,
        multi_action_mode_agents,
        multi_action_mode_planner
     )

步骤3: 创建Component对象 (327-337)
  ├─ 遍历每个component配置
  ├─ 获取Component类: component_registry.get(name)
  └─ 实例化: component_cls(..., inventory_scale=...)

步骤4: 注册Agent状态空间 (339-361)
  └─ for agent in self.world.agents:
        ├─ agent.register_inventory(resources)
        ├─ agent.register_consumption(resources)
        ├─ agent.register_investment(resources)
        ├─ agent.register_saving(resources)
        ├─ agent.register_income(resources)
        ├─ agent.register_endogenous(endogenous)
        └─ agent.register_components(components)
```

### 2.2 World对象创建

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/world.py`

**关键属性**:
```python
class World:
    self.agents = []                    # BasicMobileAgent列表
    self.planner = None                 # BasicPlanner实例
    self.n_agents = n_agents            # Agent数量
    self.timestep = 0                   # 全局时间步
    self.price = [1.0]                  # 价格时间序列
    self.interest_rate = [0.05]         # 利率时间序列
    self.productivity_per_labor = 1.0   # 劳动生产率
    self.total_products = 0             # 总产品数
    self.nominal_gdp = []               # 名义GDP
    self.real_gdp = []                  # 实际GDP
    self.unemployment = []              # 失业统计
```

### 2.3 配置文件结构

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/config.yaml`

**核心配置**:
```yaml
env:
  scenario_name: one-step-economy      # 场景名称
  n_agents: 100                        # Agent数量
  episode_length: 240                  # 月数(20年)
  world_size: [1, 1]                   # 2D世界大小
  
  multi_action_mode_agents: true       # Agent支持多动作
  multi_action_mode_planner: true      # Planner支持多动作
  
  flatten_observations: true           # 展平观察
  flatten_masks: true                  # 展平掩膜
  
  components:
    - SimpleLabor:
        num_labor_hours: 168           # 最大工作小时
        labor_step: 168                # 劳动步长
        pareto_param: 8                # 技能分布参数
        payment_max_skill_multiplier: 950
        mask_first_step: false
        scale_obs: true
    
    - PeriodicBracketTax:
        tax_model: us-federal-single-filer-2018-scaled
        bracket_spacing: us-federal
        period: 1                      # 税收更新周期(月)
        disable_taxes: false
        usd_scaling: 12
        scale_obs: true
    
    - SimpleConsumption:
        mask_first_step: false
        consumption_rate_step: 0.02
        max_price_inflation: 0.1
    
    - SimpleSaving:
        mask_first_step: false
        saving_rate: 0.00
        scale_obs: true
```

---

## 3. 数据传递与通信机制

### 3.1 观察生成与传递

**位置**: `base_env.py::generate_observations()` 和 `components/xxx.py::generate_observations()`

**数据流向**:
```
environment.reset()
  ├─ world.reset()
  ├─ component.additional_reset_steps()
  └─ obs = environment.generate_observations()
      └─ 对每个component调用generate_observations()
         └─ 返回 {agent_id: {field: value, ...}, ...}

环境使用中:
environment.step(actions)
  ├─ 处理动作
  ├─ component.component_step()
  └─ obs = environment.generate_observations()
```

**观察结构示例**:
```python
obs = {
    '0': {  # Agent 0的观察
        'SimpleLabor-expected_income': 5000,
        'SimpleLabor-production': 5000,
        'PeriodicBracketTax-tax_paid': 1200,
        'PeriodicBracketTax-lump_sum': 800,
        'SimpleConsumption-consumption_rate': 0.5,
        'SimpleSaving-saving_rate': 0.3,
        'inventory': {'Coin': 4600, 'Products': 0},
        'endogenous': {'Labor': 168, 'age': 35, 'name': 'John', ...}
    },
    '1': {...},
    ...
    'p': {  # Planner观察
        'PeriodicBracketTax-curr_rates': [0.1, 0.2, 0.3, 0.35],
        'PeriodicBracketTax-brackets': [0, 10000, 40000, ...],
        ...
    }
}
```

### 3.2 动作接收与处理

**主控位置**: `/Users/liujingnan/Desktop/econagent/simulate.py::gpt_actions()` (23-146行)

**核心流程**:

```python
# 步骤4a: 提取Agent状态
for idx in range(env.num_agents):
    agent = env.get_agent(str(idx))
    skill = agent.state['skill']
    wealth = agent.inventory['Coin']
    consumption = agent.consumption['Coin']
    tax_paid = obs['p'][f'p{idx}']['PeriodicBracketTax-tax_paid']
    
# 步骤4b: 构建提示词
obs_prompt = f"""
You're {name}, a {age}-year-old living in {city}.
Current wealth: ${wealth:.2f}
Current skill: {skill:.2f}
Tax brackets: {brackets}
Tax rates: {curr_rates}
Expected income: ${skill*max_l:.2f}
Price: ${price:.2f}
Interest rate: {interest_rate*100:.2f}%

Please respond in JSON:
{{'work': 0-1 with 0.02 step, 'consumption': 0-1 with 0.02 step}}
"""

# 步骤4c: 添加到对话队列
dialog_queue[idx].append({'role': 'user', 'content': obs_prompt})

# 步骤4d: 批量调用LLM
results, cost = get_multiple_completion([
    list(dialogs) for dialogs in dialog_queue
], temperature=0, max_tokens=100)

# 步骤4e: 解析响应
for idx in range(env.num_agents):
    content = results[idx]  # "{'work': 0.8, 'consumption': 0.6}"
    try:
        extracted_actions = list(eval(content).values())  # [0.8, 0.6]
        if action_check(extracted_actions):  # 验证
            actions[str(idx)] = extracted_actions
        else:
            actions[str(idx)] = [1, 0.5]  # 默认
    except:
        actions[str(idx)] = [1, 0.5]
    
    # 更新对话记录
    dialog_queue[idx].append({
        'role': 'assistant',
        'content': content
    })
```

### 3.3 动作解析与执行

**位置**: `base_agent.py::parse_actions()` (453-484行)

```python
def parse_actions(self, actions):
    """Parse actions array to fill component action buffers"""
    
    if self.multi_action_mode:
        # 多动作模式：actions为列表
        # actions = [work_hours_action, consumption_action, ...]
        assert len(actions) == self._unique_actions
        for action_name, action in zip(self._action_names, actions):
            self.set_component_action(action_name, int(action))
    else:
        # 单动作模式：actions为整数或字典
        # 需要通过single_action_map查表
        if isinstance(actions, dict):
            action_name = list(actions.keys())[0]
            action = list(actions.values())[0]
            self.set_component_action(action_name, action)
        else:
            # 根据单动作索引查表
            action = int(actions)
            if action == 0:  # NO-OP
                return
            action_name, action = self.single_action_map.get(action)
            self.set_component_action(action_name, action)
```

### 3.4 Agent间接交互机制

**通过World全局状态**:

```python
# 示例：Agent通过World影响他人
class SimpleLabor(BaseComponent):
    def component_step(self):
        total_labor = 0
        for agent in self.world.agents:
            action = agent.get_component_action('SimpleLabor')
            hours = action * self.labor_step
            income = hours * agent.state['skill']
            agent.inventory['Coin'] += income
            total_labor += hours
        
        # 更新全局指标
        total_supply = total_labor * self.world.productivity_per_labor
        year = self.world.timestep // self.world.period
        self.world.total_products += total_supply
        self.world.nominal_gdp[year] += total_supply * self.world.price[-1]
```

**通过Planner政策**:

```python
class PeriodicBracketTax(BaseComponent):
    def component_step(self):
        # Planner设置税率
        planner_action = self.world.planner.get_component_action(self.name)
        self.curr_rates = self.compute_tax_rates(planner_action)
        
        # 计算所有Agent的税收
        total_tax = 0
        for agent in self.world.agents:
            income = agent.income['Coin']
            tax = self.compute_bracket_tax(income, self.curr_rates)
            agent.inventory['Coin'] -= tax
            total_tax += tax
        
        # 再分配
        redistribution = total_tax / len(self.world.agents)
        for agent in self.world.agents:
            agent.inventory['Coin'] += redistribution
```

---

## 4. 核心模块与架构

### 4.1 BaseComponent架构

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/base_component.py` (335行)

**核心方法**:

| 方法 | 行数 | 功能 |
|------|------|------|
| `get_n_actions()` | ~150 | 返回Agent动作数量 |
| `get_additional_state_fields()` | ~160 | 为Agent添加状态字段 |
| `component_step()` | ~180 | 执行每步逻辑 |
| `generate_observations()` | ~200 | 生成观察 |
| `generate_masks()` | ~220 | 生成动作掩膜 |
| `additional_reset_steps()` | ~250 | 重置步骤 |

### 4.2 四大经济组件

#### A. SimpleLabor (劳动力市场)

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/components/simple_labor.py` (150行)

**主要功能**:
```python
class SimpleLabor(BaseComponent):
    name = "SimpleLabor"
    agent_subclasses = ["BasicMobileAgent"]
    required_entities = ["Coin"]
    
    def __init__(self, num_labor_hours=168, pareto_param=4.0, ...):
        self.num_labor_hours = 168
        self.n_actions = 168
        # 技能分布：Pareto分布采样
        self.skills = pareto_samples
    
    def get_n_actions(self, agent_cls_name):
        # 返回168（工作小时选择）
        return self.n_actions if agent_cls_name == "BasicMobileAgent" else None
    
    def get_additional_state_fields(self, agent_cls_name):
        return {"skill": 0, "production": 0}
    
    def component_step(self):
        # 计算收入：hours × skill
        for agent in self.world.agents:
            action = agent.get_component_action('SimpleLabor')
            hours = action * self.labor_step
            income = hours * agent.state['skill']
            agent.income['Coin'] = income
            agent.inventory['Coin'] += income
```

**经济意义**:
- Agent选择工作小时数(0-168)
- 收入 = 技能 × 工作小时
- 技能分布遵循Pareto分布（收入不平等）

#### B. PeriodicBracketTax (税收与再分配)

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/components/redistribution.py` (150行)

**主要功能**:
```python
class PeriodicBracketTax(BaseComponent):
    name = "PeriodicBracketTax"
    agent_subclasses = ["BasicMobileAgent", "BasicPlanner"]
    
    def __init__(self, tax_model='us-federal-single-filer-2018-scaled', ...):
        self.tax_model = tax_model
        self.brackets = [0, 10000, 40000, ...]  # 税收括号
        self.period = period  # 更新周期
    
    def component_step(self):
        # Planner设置税率
        planner_action = self.world.planner.get_component_action(self.name)
        self.curr_rates = self.compute_rates(planner_action)
        
        # 对每个Agent计算税收
        total_tax = 0
        for agent in self.world.agents:
            income = agent.income['Coin']
            tax = self.compute_bracket_tax(income, self.curr_rates)
            agent.inventory['Coin'] -= tax
            total_tax += tax
        
        # 均匀再分配
        per_agent = total_tax / len(agents)
        for agent in self.world.agents:
            agent.inventory['Coin'] += per_agent
```

**经济意义**:
- 累进税制（分级税率）
- Planner优化税率以最大化社会福利
- 收入再分配机制

#### C. SimpleConsumption (消费市场)

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/components/simple_consumption.py`

**主要功能**:
```python
class SimpleConsumption(BaseComponent):
    name = "SimpleConsumption"
    agent_subclasses = ["BasicMobileAgent"]
    
    def component_step(self):
        # Agent选择消费比例
        for agent in self.world.agents:
            action = agent.get_component_action('SimpleConsumption')
            consumption = action * self.consumption_step
            if agent.inventory['Coin'] >= consumption:
                agent.inventory['Coin'] -= consumption
                agent.consumption['Coin'] += consumption
        
        # 调整价格（供需关系）
        # 消费增加 → 价格上升
```

#### D. SimpleSaving (储蓄系统)

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/components/simple_saving.py`

**主要功能**:
```python
class SimpleSaving(BaseComponent):
    name = "SimpleSaving"
    
    def component_step(self):
        # 计算储蓄利息
        for agent in self.world.agents:
            savings = agent.saving['Coin']
            interest = savings * self.world.interest_rate[-1]
            agent.inventory['Coin'] += interest
```

### 4.3 OneStepEconomy场景

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/scenarios/one_step_economy/one_step_economy.py` (300行)

**核心类**:
```python
@scenario_registry.add
class OneStepEconomy(BaseEnvironment):
    name = "one-step-economy"
    agent_subclasses = ["BasicMobileAgent", "BasicPlanner"]
    required_entities = ["Coin"]
    
    def __init__(self, ...):
        # 20年 = 240个月
        self.enable_skill_change = True      # 技能随时间变化
        self.enable_price_change = True      # 价格随供需变化
        self.period = 12                     # 12个月=1年
    
    def scenario_step(self):
        # 每步更新经济指标
        # - 调整价格
        # - 更新失业率
        # - 计算GDP
```

---

## 5. 会话与对话管理

### 5.1 对话队列架构

**位置**: `/Users/liujingnan/Desktop/econagent/simulate.py`

**初始化** (第23行之前):
```python
# 为每个Agent维护对话历史
dialog_queue = [[] for _ in range(env.num_agents)]      # 主对话
dialog4ref_queue = [[] for _ in range(env.num_agents)]  # 反思对话

# 初始化世界时间
world_start_time = datetime.strptime('2001.01', '%Y.%m')
```

### 5.2 对话循环逻辑

**gpt_actions()函数** (23-146行):

```
步骤1: 构建提示 (29-93行)
  for idx in range(env.num_agents):
    - 提取Agent状态
    - 生成自然语言描述
    - 构建problem_prompt（背景）
    - 构建job_prompt（就业信息）
    - 构建tax_prompt（税收信息）
    - 构建price_prompt（价格信息）
    - 合并为obs_prompt
    - 添加到dialog_queue

步骤2: 批量调用LLM (100-105行)
  if timestep % 3 == 0:
    results = get_multiple_completion(
      [list(dialogs)[:2] + list(dialog4ref)[-3:-1] + list(dialogs)[-1:]
       for dialogs, dialog4ref in zip(...)]
    )
  else:
    results = get_multiple_completion([list(dialogs) for dialogs in dialog_queue])

步骤3: 解析响应 (106-121行)
  for idx in range(env.num_agents):
    - 提取JSON: "{'work': 0.8, 'consumption': 0.6}"
    - 验证范围
    - 转换为动作: [work_hours, consumption_amount]
    - 更新dialog_queue

步骤4: 保存对话 (123-145行)
  for idx in range(env.num_agents):
    - 写入文件: gpt_path/{agent_name}
    - 记录user和assistant消息
    - 每3个月执行反思性提示

步骤5: 返回动作 (122-146行)
  actions['p'] = [0]  # Planner动作
  return actions
```

### 5.3 LLM调用细节

**get_multiple_completion()** (simulate_utils.py::60-69行):

```python
def get_multiple_completion(dialogs, num_cpus=15, temperature=0, max_tokens=100):
    # 使用多进程并发调用LLM
    pool_size = max(1, min(num_cpus, len(dialogs)))
    with multiprocessing.Pool(processes=pool_size) as pool:
        results = pool.map(get_completion, dialogs)
    # 返回 (response列表, 总成本)
    return [response for response, _ in results], sum(costs)
```

**get_completion()** (simulate_utils.py::71-120行):

```python
def get_completion(dialogs, temperature=0, max_tokens=100):
    # API调用配置
    api_key = 'sk-...'
    api_url = 'https://api.suanli.cn/v1/chat/completions'
    model_name = 'free:QwQ-32B'
    
    # 重试逻辑（max_retries=20）
    response = requests.post(
        api_url,
        headers={'Authorization': f'Bearer {api_key}'},
        json={
            'model': model_name,
            'messages': dialogs,
            'temperature': temperature,
            'max_tokens': max_tokens
        },
        timeout=120
    )
    
    # 返回 (响应文本, 成本)
    return content, cost
```

### 5.4 会话日志管理

**日志文件位置**: `gpt_path/{agent_name}`

**日志格式**:
```
>>>>>>>>>user: You're Alice, a 35-year-old living in New York...
>>>>>>>>>assistant: {'work': 0.8, 'consumption': 0.6}
>>>>>>>>>user: Given the economic trends...
>>>>>>>>>assistant: In this quarter, I observe strong growth in...
```

---

## 6. 数据流转完整流程

### 6.1 完整执行时序

```
时间点         |  执行事项              | 代码位置
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
初始化阶段:
T0            | 加载config.yaml        | simulate.py:20
T1            | 创建env实例            | base_env.py:178
T2            | 创建World             | base_env.py:318
T3            | 初始化Component        | base_env.py:327
T4            | 注册Agent状态/动作     | base_env.py:339

重置阶段:
T5            | env.reset()            | base_env.py:~400
T6            | world.reset()          | world.py
T7            | component.additional_reset_steps() | component
T8            | generate_observations() | component

模拟循环 (month=0到239):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
每个月:
  M1        | obs = gen_observations() | component
  M2        | gpt_actions()            | simulate.py:23
    M2a     |  ├─ 提取状态             | 29-45
    M2b     |  ├─ 构建提示             | 46-91
    M2c     |  ├─ 调用LLM              | 100-105
    M2d     |  ├─ 解析响应             | 106-121
    M2e     |  └─ 保存对话             | 123-145
  M3        | env.step(actions)        | base_env.py
    M3a     | ├─ parse_actions()       | base_agent.py:453
    M3b     | ├─ component_step()      | 4个component
    M3c     |   ├─ SimpleLabor         | simple_labor.py:112
    M3d     |   ├─ PeriodicBracketTax  | redistribution.py
    M3e     |   ├─ SimpleConsumption   | simple_consumption.py
    M3f     |   └─ SimpleSaving        | simple_saving.py
    M3g     | ├─ 记录状态快照          | base_env.py
    M3h     | └─ 返回新obs             | base_env.py

数据导出:
T9            | export_simulation_data() | export.py:28
T10           | extract_agent_data()     | export.py:100
T11           | extract_environment_data()| export.py:140
T12           | 计算指标                 | metrics.py
T13           | 保存JSON                | export.py
```

### 6.2 Agent状态变化追踪

```
Agent '0' 的一个月变化:

初始状态:
  inventory: {'Coin': 5000, 'Products': 0}
  income: {'Coin': 0}
  consumption: {'Coin': 0}
  state['skill']: 1.5
  endogenous: {'Labor': 0, 'age': 35, 'name': 'Alice', ...}

→ 生成观察:
  obs['0'] = {
    'SimpleLabor-expected_income': 5000 * 1.5 = 7500,
    'PeriodicBracketTax-tax_paid': ...,
    'PeriodicBracketTax-lump_sum': ...,
    'SimpleConsumption-consumption': 0,
    ...
  }

→ LLM生成动作:
  "{'work': 0.8, 'consumption': 0.6}"
  
→ 动作转换:
  work: 0.8 → hours_worked = 0.8 × 168 = 134.4 小时
  consumption: 0.6 → consumption_amount = 0.6 × max_consumption

→ 组件处理:
  SimpleLabor.component_step():
    income = 134.4 × 1.5 = 201.6
    agent.income['Coin'] = 201.6
    agent.inventory['Coin'] += 201.6 = 5201.6
  
  PeriodicBracketTax.component_step():
    tax = compute_bracket_tax(201.6, curr_rates)
    agent.inventory['Coin'] -= tax
    agent.inventory['Coin'] += redistribution
  
  SimpleConsumption.component_step():
    consumption = consumption_amount
    agent.inventory['Coin'] -= consumption
    agent.consumption['Coin'] += consumption
  
  SimpleSaving.component_step():
    interest = savings × interest_rate
    agent.inventory['Coin'] += interest

→ 更新后状态:
  inventory: {'Coin': 5201.6 - tax + redistribution - consumption + interest, ...}
  income: {'Coin': 201.6}
  consumption: {'Coin': consumption_amount}
  endogenous: {'Labor': 134.4, ...}

→ 记录到dense_log:
  dense_log['states'][month]['0'] = {
    'inventory': {...},
    'consumption': {...},
    'income': {...},
    'skill': 1.5,
    'endogenous': {...}
  }
```

### 6.3 数据导出流程

**位置**: `/Users/liujingnan/Desktop/econagent/econagent_simulation/data/export.py`

**extract_agent_data()** (28-93行):
```python
agents_data = []
dense_log = env.dense_log
states = dense_log.get('states', [])
actions = dense_log.get('actions', [])

for agent_idx in range(env.num_agents):
    agent_info = {
        'id': str(agent_idx),
        'name': agent.endogenous['name'],
        'age': agent.endogenous['age'],
        'city': agent.endogenous['city'],
        'skill': agent.state['skill'],
        'timeseries': []
    }
    
    for timestep in range(len(states)):
        ts_data = {
            'timestep': timestep,
            'wealth': state['inventory']['Coin'],
            'income': state['income']['Coin'],
            'consumption': state['consumption']['Coin'],
            'employed': state['employed'],
            'work_action': action['SimpleLabor'],
            'consumption_action': action['SimpleConsumption'],
            'skill': state['skill']
        }
        agent_info['timeseries'].append(ts_data)
    
    agents_data.append(agent_info)
```

**计算指标** (位置: metrics.py):

```python
# 失业率
unemployment_rate = (unemployed_count / total_agents) * 100

# 通胀率
inflation_rate = ((price[t] - price[t-1]) / price[t-1]) * 100

# GDP增长率
gdp_growth = ((gdp[t] - gdp[t-1]) / gdp[t-1]) * 100

# CPI
cpi = price[t] / price[0] * 100

# 基尼系数
gini = 1 - (2 * sum(sorted_wealth * (i+1)) / (n * sum(wealth)))
```

---

## 总结表格

### Agent类型对比

| 特征 | BasicMobileAgent | BasicPlanner |
|-----|-----------------|--------------|
| 数量 | 100个 | 1个 |
| 位置 | 有(loc) | 无 |
| 索引 | 0-99 | "p" |
| 职责 | 经济参与者 | 政策制定者 |
| 动作 | 劳动、消费、储蓄 | 设置税率 |
| 文件 | mobiles.py | planners.py |

### 核心文件速查

| 功能 | 文件路径 | 行数 |
|-----|---------|------|
| Agent基类 | base_agent.py | 537 |
| MobileAgent | mobiles.py | 19 |
| Planner | planners.py | 41 |
| 环境基类 | base_env.py | ~700 |
| 组件基类 | base_component.py | 335 |
| 劳动组件 | simple_labor.py | 150 |
| 税收组件 | redistribution.py | 150 |
| 消费组件 | simple_consumption.py | 80 |
| 储蓄组件 | simple_saving.py | 80 |
| 场景 | one_step_economy.py | 300 |
| 主模拟器 | simulate.py | 500+ |
| 工具函数 | simulate_utils.py | 200+ |
| 数据导出 | export.py | 200+ |
| 指标计算 | metrics.py | 300+ |
| 配置 | config.yaml | 129 |

