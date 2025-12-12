# EconAgent 系统 - Agent 定义与交互方式详解

## 1. Agent类的定义与继承关系

### 1.1 基础Agent类 (BaseAgent)
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/base_agent.py`

**核心职责**:
- 管理agent的状态（位置、库存、收入、消费等）
- 管理agent的动作（多动作或单动作模式）
- 提供动作解析和掩膜处理接口

**主要属性**:
```python
self.state = {
    'loc': [0, 0],           # Agent位置
    'inventory': {},         # 库存（金币、商品）
    'escrow': {},            # 托管资产
    'consumption': {},       # 消费
    'investment': {},        # 投资
    'saving': {},            # 储蓄
    'income': {},            # 收入
    'endogenous': {}         # 内生变量（技能、劳动等）
}

self.action = {}             # 当前动作字典
self.action_dim = {}         # 动作维度字典
self.multi_action_mode       # 是否允许多动作
```

**关键方法**:
- `__init__(idx, multi_action_mode)`: 初始化
- `register_inventory(resources)`: 注册库存资源
- `register_components(components)`: 注册组件（设置动作和状态空间）
- `parse_actions(actions)`: 解析传入的动作
- `flatten_masks(mask_dict)`: 转换掩膜字典为向量
- `set_component_action(component_name, action)`: 设置组件动作

---

### 1.2 BasicMobileAgent (移动代理)
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/agents/mobiles.py`

**定义**:
```python
@agent_registry.add
class BasicMobileAgent(BaseAgent):
    name = "BasicMobileAgent"
```

**特点**:
- 可以在2D世界中移动
- 有位置(loc)属性
- 代表经济模拟中的个体参与者
- 可执行劳动、消费、储蓄等经济活动

**经济特征**:
```
技能水平(skill) → 影响工作收入 = 技能 × 劳动小时数
年龄(age) → 影响工作能力和消费倾向
城市(city) → 影响就业机会
职业(job) → 当前就业状态
```

---

### 1.3 BasicPlanner (社会规划者)
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/agents/planners.py`

**定义**:
```python
@agent_registry.add
class BasicPlanner(BaseAgent):
    name = "BasicPlanner"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        del self.state["loc"]  # Planner无位置属性
        self._idx = "p"        # Planner索引固定为"p"
```

**特点**:
- 不占据世界中的位置
- 只有一个实例（idx="p"）
- 设置宏观经济政策（税收政策）
- 不参与个体经济活动，只优化社会福利

**政策权力**:
- 设置税收括号(brackets)和税率(rates)
- 控制收入再分配
- 优化社会福利函数

---

## 2. Agent 初始化与配置

### 2.1 环境创建过程
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/base_env.py`

**步骤流程**:

```python
# 1. 创建环境实例
env = OneStepEconomy(
    components=[
        ("SimpleLabor", {...}),
        ("PeriodicBracketTax", {...}),
        ("SimpleConsumption", {...}),
        ("SimpleSaving", {...})
    ],
    n_agents=100,
    world_size=[1, 1],
    episode_length=240,
    multi_action_mode_agents=True,
    multi_action_mode_planner=True
)

# 2. 创建World对象
self.world = World(
    world_size,
    n_agents,
    resources=['Coin', 'Products'],
    landmarks=[],
    multi_action_mode_agents,
    multi_action_mode_planner
)

# 3. 创建Agent实例
for i in range(n_agents):
    agent = BasicMobileAgent(idx=i, multi_action_mode=True)
planner = BasicPlanner(idx=None, multi_action_mode=True)  # idx自动设为"p"

# 4. 注册Agent的状态和动作空间
for agent in world.agents:
    agent.register_inventory(resources=['Coin', 'Products'])
    agent.register_consumption(resources=['Coin', 'Products'])
    agent.register_investment(resources=['Coin', 'Products'])
    agent.register_saving(resources=['Coin', 'Products'])
    agent.register_income(resources=['Coin', 'Products'])
    agent.register_endogenous(endogenous=['Labor', 'Consumption Rate', ...])
    agent.register_components(components)  # 关键步骤
```

### 2.2 配置文件结构
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/config.yaml`

```yaml
env:
  n_agents: 100                    # Agent数量
  episode_length: 240              # 模拟时长(月)
  multi_action_mode_agents: true   # Agent多动作模式
  multi_action_mode_planner: true  # Planner多动作模式
  
  components:
    - SimpleLabor:
        num_labor_hours: 168       # 最大劳动小时数
        pareto_param: 8            # 技能分布参数
        payment_max_skill_multiplier: 950
    
    - PeriodicBracketTax:
        tax_model: us-federal-single-filer-2018-scaled
        period: 1                  # 税收政策更新周期(月)
    
    - SimpleConsumption:
        consumption_rate_step: 0.02
    
    - SimpleSaving:
        saving_rate: 0.00
```

---

## 3. Agent 之间的数据传递与消息通信

### 3.1 Agent状态管理与观察
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/base_env.py` (step方法)

**观察生成流程**:

```python
# 环境step()返回观察字典
obs = {
    agent_id: {
        'inventory': {...},        # agent库存观察
        'endogenous': {...},       # 内生变量观察
        'component_name-field': value  # 组件特定观察
    }
    for agent_id in env.all_agents
}

# 示例观察结构
obs['0']['SimpleLabor-expected_income'] = 5000  # 预期收入
obs['0']['PeriodicBracketTax-tax_paid'] = 1200  # 已缴税
obs['0']['SimpleConsumption-consumption'] = 2000 # 消费
obs['p']['PeriodicBracketTax-curr_rates'] = [0.1, 0.2, 0.3]  # Planner观察：当前税率
```

### 3.2 Agent动作传递
**位置**: `/Users/liujingnan/Desktop/econagent/simulate.py` (gpt_actions函数)

**动作流转**:

```python
# 1. Agent收到观察和提示
obs_prompt = f"""
    You're {name}, a {age}-year-old living in {city}.
    Current wealth: ${wealth:.2f}
    Current skill: {skill:.2f}
    Tax rates: {curr_rates}
    Price: ${price:.2f}
    Interest rate: {interest_rate*100:.2f}%
    
    Decisions needed:
    - 'work': How much to work (0-1)
    - 'consumption': How much to consume (0-1)
"""

# 2. LLM(GPT)生成决策
response = get_completion(dialog_queue)  # 调用LLM API
# 返回: "{'work': 0.8, 'consumption': 0.6}"

# 3. 解析并验证动作
extracted_actions = list(eval(content).values())  # [0.8, 0.6]
if action_check(extracted_actions):  # 验证范围
    actions[str(idx)] = extracted_actions
else:
    actions[str(idx)] = [1, 0.5]  # 默认动作

# 4. 动作转换为环境动作
actions['0'] = [0, 30]  # [work_hours, consumption_amount]
actions['1'] = [1, 50]
# ...
actions['p'] = [0]  # Planner动作

# 5. 传递到环境
obs, rewards, done, info = env.step(actions)
```

### 3.3 Agent间接通信机制
**通过World对象**:

```python
class World:
    def __init__(self, ...):
        self.agents = []           # 所有Mobile Agent
        self.planner = None        # 唯一Planner
        self.timestep = 0          # 全局时间步
        self.price = [1.0]         # 商品价格时间序列
        self.interest_rate = [0.05] # 利率时间序列
        self.productivity_per_labor = 1.0
        self.total_products = 0

# Agent通过World间接交互
# 示例：劳动组件更新全局经济指标
class SimpleLabor(BaseComponent):
    def component_step(self):
        for agent in self.world.get_random_order_agents():
            hours = agent.get_component_action('SimpleLabor')
            income = hours * agent.state['skill']
            # 更新World层面的指标
            self.world.total_products += income * self.world.productivity_per_labor
            self.world.nominal_gdp[year] += income * self.world.price[-1]
```

---

## 4. 数据流转的核心模块

### 4.1 BaseComponent 架构
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/base_component.py`

**核心方法**:

```python
class BaseComponent(ABC):
    def get_n_actions(self, agent_cls_name) -> int:
        """返回该Agent类型的动作数量"""
        # SimpleLabor: 返回 168 (工作小时数)
        # PeriodicBracketTax: 返回动态数量(基于括号数)
        pass
    
    def get_additional_state_fields(self, agent_cls_name) -> dict:
        """为Agent添加额外状态字段"""
        # SimpleLabor: return {"skill": 0, "production": 0}
        # PeriodicBracketTax: return {"tax_paid": 0, "lump_sum": 0}
        pass
    
    def component_step(self):
        """执行组件逻辑，修改agent和world状态"""
        for agent in self.world.agents:
            action = agent.get_component_action(self.name)
            # 处理动作，更新agent.state和self.world属性
        pass
    
    def generate_observations(self) -> dict:
        """为所有Agent生成观察"""
        obs = {
            agent.idx: {
                f"{self.name}-field1": value1,
                f"{self.name}-field2": value2,
                ...
            }
            for agent in self.world.agents
        }
        return obs
    
    def generate_masks(self) -> dict:
        """生成动作掩膜（可选动作标记）"""
        # 用于限制某些时间步的可用动作
        pass
```

### 4.2 四大经济组件

#### A. SimpleLabor - 劳动力市场
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/components/simple_labor.py`

```python
@component_registry.add
class SimpleLabor(BaseComponent):
    name = "SimpleLabor"
    agent_subclasses = ["BasicMobileAgent"]
    
    def __init__(self, num_labor_hours=168, pareto_param=4.0, ...):
        self.n_actions = 168  # 168小时工作时间选择
        self.skills = [pareto分布随机采样]  # 每个Agent的技能
    
    def component_step(self):
        for agent in self.world.agents:
            action = agent.get_component_action('SimpleLabor')
            hours_worked = action * self.labor_step
            # 收入 = 技能 × 工作小时
            income = hours_worked * agent.state['skill']
            agent.income['Coin'] += income
            agent.inventory['Coin'] += income
```

**经济意义**:
- Agent选择工作小时数(0-168)
- 收入受技能和劳动时间影响
- 形成劳动力供给

#### B. PeriodicBracketTax - 税收系统
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/components/redistribution.py`

```python
@component_registry.add
class PeriodicBracketTax(BaseComponent):
    name = "PeriodicBracketTax"
    agent_subclasses = ["BasicMobileAgent", "BasicPlanner"]
    
    def component_step(self):
        # Planner设置税率括号
        planner_action = self.world.planner.get_component_action('PeriodicBracketTax')
        self.curr_rates = [updated tax rates]
        
        # 计算每个Agent的税收
        for agent in self.world.agents:
            income = agent.income['Coin']
            tax = self.compute_bracket_tax(income, self.curr_rates)
            agent.inventory['Coin'] -= tax
            total_tax += tax
        
        # 重新分配税收
        redistribution = total_tax / len(agents)
        for agent in self.world.agents:
            agent.inventory['Coin'] += redistribution
```

**经济意义**:
- Planner决定税率政策
- 累进税制(分级税率)
- 财政再分配机制

#### C. SimpleConsumption - 消费市场
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/components/simple_consumption.py`

```python
@component_registry.add
class SimpleConsumption(BaseComponent):
    name = "SimpleConsumption"
    
    def component_step(self):
        for agent in self.world.agents:
            action = agent.get_component_action('SimpleConsumption')
            consumption_amount = action * self.consumption_step
            # 消费支出
            if agent.inventory['Coin'] >= consumption_amount:
                agent.inventory['Coin'] -= consumption_amount
                agent.consumption['Coin'] += consumption_amount
```

**经济意义**:
- Agent的消费决策
- 影响商品价格
- 驱动经济需求

#### D. SimpleSaving - 储蓄系统
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/components/simple_saving.py`

```python
@component_registry.add
class SimpleSaving(BaseComponent):
    name = "SimpleSaving"
    
    def component_step(self):
        for agent in self.world.agents:
            action = agent.get_component_action('SimpleSaving')
            # 储蓄收益 = 储蓄 × 利率
            savings = agent.saving['Coin']
            interest = savings * self.world.interest_rate[-1]
            agent.inventory['Coin'] += interest
```

**经济意义**:
- 储蓄倾向决策
- 影响货币供应
- 反映时间偏好

---

## 5. 会话与对话管理

### 5.1 对话队列管理
**位置**: `/Users/liujingnan/Desktop/econagent/simulate.py`

```python
# 初始化对话队列
dialog_queue = [[] for _ in range(env.num_agents)]
dialog4ref_queue = [[] for _ in range(env.num_agents)]

# 每个时间步更新对话
for idx in range(env.num_agents):
    obs_prompt = f"""[详细经济描述]"""
    dialog_queue[idx].append({
        'role': 'user',
        'content': obs_prompt
    })

# 批量调用LLM API
results, cost = get_multiple_completion([
    list(dialogs) for dialogs in dialog_queue
])

# 接收LLM响应
for idx in range(env.num_agents):
    dialog_queue[idx].append({
        'role': 'assistant',
        'content': results[idx]
    })

# 每3个月进行反思性对话
if (env.world.timestep + 1) % 3 == 0:
    reflection_prompt = "Reflect on the economic trends..."
    dialog4ref_queue[idx].append({
        'role': 'user',
        'content': reflection_prompt
    })
```

### 5.2 Agent状态追踪
**位置**: `/Users/liujingnan/Desktop/econagent/econagent_core/ai_economist/foundation/base/base_env.py`

```python
class BaseEnvironment:
    def reset(self):
        self.dense_log = {
            'agents': {},      # agent状态日志
            'actions': [],     # 动作序列
            'states': [],      # 状态序列
            'rewards': [],     # 奖励序列
            'timestep': 0
        }
    
    def step(self, actions):
        # 记录动作
        self.dense_log['actions'].append(actions)
        
        # 执行组件
        for component in self._components:
            component.component_step()
        
        # 记录状态
        state_snapshot = {
            agent.idx: {
                'inventory': agent.inventory.copy(),
                'consumption': agent.consumption.copy(),
                'income': agent.income.copy(),
                'skill': agent.state['skill'],
                'endogenous': agent.state['endogenous'].copy()
            }
            for agent in self.all_agents
        }
        self.dense_log['states'].append(state_snapshot)
        
        # 生成观察
        obs = self.generate_observations()
        
        return obs, rewards, done, info
```

---

## 6. 数据流转流程总结

```
┌─────────────────────────────────────────────────────┐
│ 1. 初始化阶段                                         │
│ - 加载config.yaml配置                               │
│ - 创建Environment(OneStepEconomy)                   │
│ - 创建100个BasicMobileAgent + 1个BasicPlanner      │
│ - 初始化4个Component                                │
│ - 注册所有Agent的状态和动作空间                      │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│ 2. 重置阶段 (env.reset())                             │
│ - 清空World状态(price, interest_rate, timestep)     │
│ - 为每个Agent设置初始财富、技能、年龄等              │
│ - 调用Component.additional_reset_steps()            │
│ - 生成初始观察(obs)                                 │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│ 3. 模拟循环 (240个月)                                 │
│ for timestep in range(240):                         │
│   ├─ 4a. 观察生成                                   │
│   │  └─ obs = environment.generate_observations()   │
│   │     返回所有Agent的观察                         │
│   │                                                 │
│   ├─ 4b. Agent决策                                 │
│   │  └─ 提取Agent状态(wealth, income, skill...)    │
│   │  └─ 构建LLM提示词                              │
│   │  └─ 调用GPT API生成动作                        │
│   │     work: 0-1 (工作意愿)                        │
│   │     consumption: 0-1 (消费比例)                │
│   │                                                 │
│   ├─ 4c. 动作转换                                 │
│   │  └─ work → hours_worked (0-168小时)           │
│   │  └─ consumption → consumption_amount           │
│   │                                                 │
│   ├─ 4d. 环境更新 (env.step())                     │
│   │  └─ SimpleLabor.component_step()              │
│   │     计算收入 = 技能 × 工作小时                │
│   │                                                 │
│   │  └─ PeriodicBracketTax.component_step()       │
│   │     计算税收(累进制)                          │
│   │     重新分配税收                               │
│   │                                                 │
│   │  └─ SimpleConsumption.component_step()        │
│   │     更新消费，调整价格                         │
│   │                                                 │
│   │  └─ SimpleSaving.component_step()             │
│   │     计算利息收入                               │
│   │                                                 │
│   ├─ 4e. 数据记录                                 │
│   │  └─ 记录states(状态快照)                      │
│   │  └─ 记录actions(执行的动作)                   │
│   │  └─ 记录rewards(奖励)                         │
│   │  └─ 更新dense_log                             │
│   │                                                 │
│   └─ 4f. 观察返回                                 │
│      └─ 返回新的obs供下一步使用                  │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│ 5. 数据导出阶段                                       │
│ - 调用export_simulation_data(env)                   │
│ - 提取所有Agent的时间序列数据                       │
│ - 计算宏观经济指标                                 │
│ - 保存为JSON格式                                   │
└─────────────────────────────────────────────────────┘
```

---

## 7. 关键交互模式总结

| 交互类型 | 参与者 | 机制 | 位置 |
|---------|--------|------|------|
| **Agent→Agent** | 100 Mobile Agents | 通过World全局状态间接交互 | world.py |
| **Agent→Planner** | 100 Mobile Agents + 1 Planner | Planner设置税收政策影响Agent收入 | redistribution.py |
| **Planner→Agent** | Planner → 100 Mobile Agents | 税收政策、再分配 | redistribution.py |
| **Agent→Component** | Agent + Component | 动作解析、状态更新 | base_component.py |
| **Component→World** | 4 Components → World | 更新global指标(price, GDP等) | base_env.py |
| **LLM→Agent** | GPT API → Agent | 生成决策动作 | simulate.py |
| **Agent→观察** | Agent → Observation | 生成obs返回给决策模块 | generate_observations() |

