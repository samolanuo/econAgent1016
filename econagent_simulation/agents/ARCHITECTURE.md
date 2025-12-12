# Agent模块架构文档

## 目录

1. [概述](#概述)
2. [代码结构](#代码结构)
3. [模拟执行流程](#模拟执行流程)
4. [当前能力](#当前能力)
5. [未来扩展方向](#未来扩展方向)
6. [数据流与模块关系](#数据流与模块关系)

---

## 概述

Agent模块是EconAgent经济模拟系统的核心组件,采用**高内聚、低耦合**的设计原则,通过**AgentBridge桥接模式**实现与主系统的隔离。该模块支持大规模异构智能体模拟,每个智能体具有独立的认知、决策、记忆和行为能力。

### 设计哲学

- **模块化**: 每个组件职责单一,便于测试和维护
- **可插拔**: 决策引擎、记忆系统、个性系统均可替换
- **可扩展**: 预留社交、存储、工具等扩展接口
- **数据一致性**: 单一数据源,确保所有可视化模块数据同步

---

## 代码结构

```
econagent_simulation/agents/
├── core/                    # 核心基础设施
│   ├── agent_interface.py   # 接口定义 (IAgent, IDecisionEngine, IMemorySystem)
│   ├── agent_base.py        # 智能体基类实现
│   └── agent_registry.py    # 智能体注册与管理
├── decision/                # 决策引擎
│   ├── base_engine.py       # 决策引擎基类
│   ├── rule_engine.py       # 规则决策引擎 (已实现)
│   └── llm_engine.py        # LLM决策引擎 (已实现)
├── cognitive/               # 认知系统
│   ├── memory.py            # 记忆系统 (SimpleMemory已实现)
│   └── personality.py       # 个性系统 (待实现)
├── bridge/                  # 桥接层
│   ├── env_bridge.py        # AgentBridge主接口
│   └── data_converter.py    # 数据格式转换器
├── social/                  # 社交系统 (待实现)
│   └── __init__.py
├── storage/                 # 持久化存储 (待实现)
│   └── __init__.py
├── utils/                   # 工具函数 (待实现)
│   └── __init__.py
├── tests/                   # 单元测试
│   └── test_agent.py
└── README.md                # 使用文档
```

### 各文件夹详细说明

#### 1. `core/` - 核心基础设施

**文件**: `agent_interface.py`
- **作用**: 定义标准接口,确保所有组件遵循统一契约
- **关键接口**:
  - `IAgent`: 智能体基本能力 (decide, update_state, reset, get_history)
  - `IDecisionEngine`: 决策引擎接口 (decide方法)
  - `IMemorySystem`: 记忆系统接口 (store, retrieve, clear)
- **设计意义**: 依赖接口而非实现,支持运行时替换组件

**文件**: `agent_base.py`
- **作用**: 实现通用智能体逻辑,聚合决策引擎和记忆系统
- **关键方法**:
  - `decide()`: 决策主流程 (检索记忆 → 调用决策引擎 → 存储记忆 → 记录历史)
  - `update_state()`: 接收环境反馈更新状态
  - `get_history()`: 导出完整决策历史
- **重要修复**: 第94行添加 `"state": self._state.copy()`,确保历史包含财富/收入等状态
- **代码位置**: `econagent_simulation/agents/core/agent_base.py:89-95`

**文件**: `agent_registry.py`
- **作用**: 集中管理所有智能体实例
- **关键功能**:
  - 注册/注销智能体
  - 批量获取智能体列表
  - 防止ID冲突

#### 2. `decision/` - 决策引擎

**文件**: `rule_engine.py`
- **作用**: 基于经济理论模型的规则决策引擎
- **实现模型**:
  - **CATS消费模型**: `C = beta * Y + gamma * W + h * (Y - Y_prev)`
    - beta: 边际消费倾向 (默认0.5)
    - gamma: 财富效应 (默认0.3)
    - h: 收入增长效应 (默认0.2)
  - **收入-财富比劳动模型**: 根据财富/收入比调整劳动时长
  - **失业机制** (第88-96行):
    ```python
    unemployment_probability = unemployment_rate * (1.0 / (skill + 0.5))
    if np.random.random() < unemployment_probability:
        return 0.0  # 失业
    ```
    - 环境失业率越高 → 个体失业概率越高
    - 技能水平越高 → 失业风险越低
    - 引入随机性,创造异质性
- **代码位置**: `econagent_simulation/agents/decision/rule_engine.py:76-122`

**文件**: `llm_engine.py`
- **作用**: 基于大语言模型的决策引擎 (支持OpenAI/Anthropic API)
- **特点**: 生成式决策,可解释性强,但性能开销大
- **适用场景**: 复杂社会互动、政策评估、定性分析

#### 3. `cognitive/` - 认知系统

**文件**: `memory.py`
- **作用**: 实现FIFO记忆系统,存储智能体历史经验
- **当前实现**: `SimpleMemory` (固定容量,先进先出)
- **未来扩展**:
  - 加权记忆 (根据重要性)
  - 遗忘曲线
  - 情景记忆 vs 语义记忆

**文件**: `personality.py` (待实现)
- **规划**: 五大人格特质 (OCEAN模型)对决策的影响

#### 4. `bridge/` - 桥接层

**文件**: `env_bridge.py`
- **作用**: AgentBridge主接口,主系统与智能体模块的唯一通信渠道
- **关键方法**:
  - `add_agent()`: 创建智能体实例
  - `reset()`: 初始化所有智能体状态
  - `get_decisions()`: 批量获取决策
  - `update_states()`: 批量更新状态
  - `export_data()`: 导出仿真数据
- **设计意义**: 隔离内部实现,主系统无需了解智能体内部逻辑

**文件**: `data_converter.py`
- **作用**: 将智能体模块数据转换为可视化系统格式
- **关键功能**:
  - `_build_agents()`: 提取智能体时间序列 (财富、收入、就业状态)
  - `_build_environment()`: 提取环境变量 (价格、工资、失业率)
  - `_build_metrics()`: 计算宏观指标 (GDP增长率、CPI、基尼系数)
  - `_calculate_gini()`: 基尼系数计算 (衡量收入不平等)
- **重要修复**:
  - 第125行: 从 `entry.get('state', {})` 提取状态 (而非observation)
  - 第245行: CPI计算 `(avg_price / base_price) * 100`
  - 第287-318行: 基尼系数计算逻辑
- **代码位置**: `econagent_simulation/agents/bridge/data_converter.py`

#### 5. `social/`, `storage/`, `utils/` - 扩展预留

- **social/**: 社交网络、信息传播、群体行为
- **storage/**: 数据库持久化、检查点、快照恢复
- **utils/**: 日志、配置、数学工具

---

## 模拟执行流程

### 完整流程图

```
[1] 初始化阶段
    ↓
[2] 智能体创建
    ↓
[3] 状态重置
    ↓
[4] 时间步循环 (t=0 到 t=T-1)
    ├── [4.1] 环境观测
    ├── [4.2] 智能体决策
    ├── [4.3] 状态更新
    └── [4.4] 记录历史
    ↓
[5] 数据导出
    ↓
[6] 格式转换
    ↓
[7] 可视化展示
```

### 详细执行步骤

#### [1] 初始化阶段
**文件**: `examples/complete_integration.py`
```python
# 创建AgentBridge实例
bridge = AgentBridge()
```

#### [2] 智能体创建
**文件**: `examples/complete_integration.py:23-70`
```python
# 加载30个异构智能体
profiles = load_agent_profiles()  # 从JSON加载个性化配置

for profile in profiles:
    bridge.add_agent(
        agent_id=profile["id"],
        decision_engine_type="rule",  # 使用规则引擎
        memory_config={"capacity": 50},
        personality=None,
        profile=profile
    )
```
**过程**:
1. `AgentBridge.add_agent()` 调用
2. 创建 `RuleEngine` 实例
3. 创建 `SimpleMemory` 实例 (可选)
4. 创建 `AgentBase` 实例,注入引擎和记忆
5. 注册到 `AgentRegistry`

#### [3] 状态重置
```python
initial_states = {agent_id: profile for agent_id, profile in ...}
bridge.reset(initial_states)
```
**过程**:
- 调用每个智能体的 `reset()` 方法
- 设置初始财富、技能、年龄等
- 清空历史记录

#### [4] 时间步循环
**文件**: `examples/complete_integration.py:112-156`
```python
for timestep in range(num_timesteps):
    # [4.1] 环境观测
    env_state = generate_env_observation(timestep)

    # [4.2] 智能体决策
    actions = bridge.get_decisions(env_state)

    # [4.3] 状态更新
    new_states = update_agent_states(bridge, actions, env_state)
    bridge.update_states(new_states)

    # [4.4] 记录历史 (在agent_base.py内自动完成)
```

**[4.2] 决策过程详解** (agent_base.py:55-97):
```python
def decide(self, observation):
    # 1. 检索相关记忆
    relevant_memories = self._memory_system.retrieve(query=observation, limit=5)

    # 2. 调用决策引擎
    action = self._decision_engine.decide(
        agent_state=self._state,  # 当前财富、收入
        observation=observation,  # 价格、工资、失业率
        memories=relevant_memories,
        personality=self._personality
    )

    # 3. 存储新记忆
    self._memory_system.store({
        "timestep": observation["timestep"],
        "observation": observation,
        "action": action,
        "state": self._state.copy()
    })

    # 4. 记录历史
    self._history.append({
        "timestep": observation["timestep"],
        "observation": observation,
        "action": action,
        "state": self._state.copy()  # ✅ 关键修复
    })

    return action
```

**[4.3] 状态更新逻辑** (examples/complete_integration.py:81-109):
```python
def update_agent_states(bridge, actions, env_state):
    new_states = {}

    for agent_id in bridge.get_agent_ids():
        agent = bridge.get_agent(agent_id)
        state = agent.get_state()
        action = actions[agent_id]

        # 计算收入
        income = action["labor"] * state["skill"]

        # 计算消费
        consumption = state["wealth"] * action["consumption_rate"]

        # 更新财富
        new_wealth = state["wealth"] + income - consumption
        new_wealth = max(0, new_wealth)

        new_states[agent_id] = {
            "wealth": new_wealth,
            "income": income,
            "consumption": consumption,
            "labor": action["labor"]
        }

    bridge.update_states(new_states)
```

#### [5] 数据导出
```python
bridge.export_data(
    output_path="outputs/simulation_dialogs_rule.json",
    analytics_path="outputs/simulation_analytics_rule.json"
)
```
**导出内容**:
- `simulation_dialogs_rule.json`: 每个智能体的完整历史
  ```json
  {
    "0": {
      "profile": {"name": "Alice", "age": 30, "skill": 1.2, ...},
      "history": [
        {
          "timestep": 0,
          "observation": {"price": 1.0, "wage": 1.0, ...},
          "action": {"labor": 100, "consumption_rate": 0.5},
          "state": {"wealth": 500, "income": 120, ...}
        },
        ...
      ]
    },
    ...
  }
  ```
- `simulation_analytics_rule.json`: 汇总统计

#### [6] 格式转换
```bash
python3 econagent_simulation/agents/bridge/data_converter.py
```
**转换过程** (data_converter.py:343-348):
```python
viz_data = converter.convert_to_viz_format(
    dialogs_path='outputs/simulation_dialogs_rule.json',
    analytics_path='outputs/simulation_analytics_rule.json',
    output_path='econagent_simulation/data/exports/simulation_data_agent_*.json'
)
```

**转换内容**:
1. **agents数组**: 每个智能体的时间序列
   - wealth, income, consumption, employed, work_action, consumption_action
2. **environment时间序列**: 价格、工资、失业率、利率、通胀
3. **metrics月度指标**:
   - GDP增长率 (环比)
   - 失业率 (聚合)
   - 通胀率 (聚合)
   - CPI (价格指数)
   - 基尼系数 (收入不平等)
   - 平均工资

#### [7] 可视化展示

**后端API** (visualization/backend/app.py):
```python
@app.route('/api/simulation-data')
def get_simulation_data():
    # 读取最新转换的JSON文件
    return jsonify(data)
```

**前端渲染** (visualization/dashboard/src/App.jsx):
- **概览模块**: GDP、CPI、利率、税收、失业率、基尼系数趋势图
- **校验模块**: 菲利普斯曲线、奥肯定律散点图与回归分析
- **智能体详情**: 30个智能体的个体财富/收入轨迹,就业率统计

---

## 当前能力

### 已实现功能 (对应12项功能清单)

#### ✅ 1. 核心基础设施
- **接口定义**: IAgent, IDecisionEngine, IMemorySystem
- **基类实现**: AgentBase (通用逻辑)
- **注册管理**: AgentRegistry (批量管理)
- **桥接模式**: AgentBridge (系统解耦)
- **代码位置**: `core/agent_interface.py`, `core/agent_base.py`, `core/agent_registry.py`, `bridge/env_bridge.py`

#### ✅ 2. 决策引擎
- **规则引擎**: RuleEngine (CATS模型, 收入-财富比劳动模型)
- **LLM引擎**: LLMEngine (OpenAI/Anthropic API集成)
- **失业机制**: 概率失业模型 (环境影响 + 技能调节)
- **代码位置**: `decision/rule_engine.py:38-154`, `decision/llm_engine.py`

#### ✅ 3. 记忆系统
- **SimpleMemory**: FIFO记忆队列,固定容量
- **存储/检索**: 支持基于时间步的查询
- **代码位置**: `cognitive/memory.py:10-55`

#### ✅ 4. 状态管理
- **完整状态跟踪**: wealth, income, consumption, labor, skill, age, name, city, job
- **历史记录**: 包含observation, action, state三元组
- **状态更新**: 环境反馈 → 状态变化 → 下一轮决策
- **代码位置**: `core/agent_base.py:36-46, 99-101`

#### ✅ 5. 数据导出与转换
- **JSON导出**: 完整历史记录导出
- **格式转换**: 智能体数据 → 可视化格式
- **指标计算**: GDP、CPI、基尼系数、失业率
- **代码位置**: `bridge/env_bridge.py:105-130`, `bridge/data_converter.py`

#### ✅ 6. 可视化集成
- **三大模块**:
  - 概览模块: 宏观经济指标趋势
  - 校验模块: 经济理论验证 (菲利普斯曲线、奥肯定律)
  - 智能体详情: 个体行为轨迹
- **数据一致性**: 单一数据源,所有模块同步
- **代码位置**: `visualization/dashboard/src/App.jsx`

### 部分实现功能

#### ⚠️ 7. 个性系统
- **状态**: 接口已定义,但未实现具体逻辑
- **规划**: 五大人格特质 (OCEAN) 影响风险偏好、消费倾向
- **代码位置**: `cognitive/personality.py` (待实现)

### 未实现功能 (扩展预留)

#### ❌ 8. 学习与适应
- **强化学习**: 根据历史收益调整策略
- **进化算法**: 跨代学习,策略优化
- **模仿学习**: 观察他人行为并模仿

#### ❌ 9. 社交网络
- **网络拓扑**: 社交关系图
- **信息传播**: 消息扩散、舆论影响
- **群体行为**: 从众效应、羊群效应
- **代码预留**: `social/` 文件夹

#### ❌ 10. 异构性与多样性
- **当前状态**: 支持不同技能、财富、年龄
- **未来扩展**: 不同决策模型混合 (部分用规则,部分用LLM)

#### ❌ 11. 工具与技能系统
- **工具使用**: 智能体调用外部API、数据库
- **技能树**: 动态学习新技能,解锁新能力
- **代码预留**: `utils/` 文件夹

#### ❌ 12. 可扩展性与性能
- **当前性能**: 单机运行,30智能体 × 12时间步 < 1秒
- **未来优化**:
  - 并行计算 (多进程/多线程)
  - 分布式仿真 (大规模智能体)
  - GPU加速 (神经网络决策)

---

## 未来扩展方向

### 短期扩展 (3-6个月)

#### 1. 增强个性系统
**目标**: 让智能体具有稳定的个性特质,影响长期决策

**实现方案**:
```python
# cognitive/personality.py
class PersonalitySystem:
    def __init__(self, ocean_traits: Dict[str, float]):
        """
        ocean_traits:
            - openness: 开放性 (0-1)
            - conscientiousness: 尽责性 (0-1)
            - extraversion: 外向性 (0-1)
            - agreeableness: 宜人性 (0-1)
            - neuroticism: 神经质 (0-1)
        """
        self.traits = ocean_traits

    def adjust_risk_preference(self, base_risk: float) -> float:
        """根据开放性和神经质调整风险偏好"""
        return base_risk * (1 + self.traits['openness'] - self.traits['neuroticism'])

    def adjust_consumption_rate(self, base_rate: float) -> float:
        """根据尽责性调整消费率"""
        return base_rate * (1 - 0.2 * self.traits['conscientiousness'])
```

**应用场景**:
- 高开放性智能体更愿意尝试新投资
- 高尽责性智能体更倾向储蓄
- 高神经质智能体在不确定环境下更保守

#### 2. 实现社交网络
**目标**: 智能体之间可以交流信息、影响决策

**实现方案**:
```python
# social/network.py
class SocialNetwork:
    def __init__(self, network_type: str = "small_world"):
        """
        network_type: "random", "small_world", "scale_free"
        """
        self.graph = self._generate_network(network_type)

    def get_neighbors(self, agent_id: str) -> List[str]:
        """获取智能体的邻居列表"""
        return list(self.graph.neighbors(agent_id))

    def broadcast_message(self, sender_id: str, message: Dict):
        """向邻居广播消息"""
        for neighbor_id in self.get_neighbors(sender_id):
            # 传递消息到邻居
            pass
```

**应用场景**:
- 失业信息传播: 邻居失业 → 本人预期失业风险上升 → 增加储蓄
- 消费攀比: 观察邻居消费水平 → 调整自己的消费
- 舆论影响: 政策评价在网络中扩散

#### 3. 强化学习决策引擎
**目标**: 智能体从经验中学习,优化长期收益

**实现方案**:
```python
# decision/rl_engine.py
class RLEngine(BaseDecisionEngine):
    def __init__(self, config: Dict):
        self.q_table = {}  # 状态-动作价值表
        self.alpha = config.get("learning_rate", 0.1)
        self.gamma = config.get("discount_factor", 0.95)

    def decide(self, agent_state, observation, **kwargs):
        state_key = self._discretize_state(agent_state, observation)

        # ε-greedy策略
        if np.random.random() < self.epsilon:
            action = self._random_action()
        else:
            action = self._best_action(state_key)

        return action

    def update(self, state, action, reward, next_state):
        """Q-learning更新"""
        current_q = self.q_table.get((state, action), 0)
        max_next_q = max([self.q_table.get((next_state, a), 0) for a in self.actions])

        new_q = current_q + self.alpha * (reward + self.gamma * max_next_q - current_q)
        self.q_table[(state, action)] = new_q
```

**应用场景**:
- 投资组合优化: 学习何时买入/卖出资产
- 劳动供给优化: 学习最优工作时长
- 消费平滑: 学习跨期消费最优路径

### 中期扩展 (6-12个月)

#### 4. 政策干预模拟
**目标**: 测试UBI、税收政策、货币政策对智能体的影响

**实现方案**:
```python
# environment/policy.py
class PolicyEngine:
    def __init__(self):
        self.policies = []

    def add_policy(self, policy: Policy):
        """添加政策"""
        self.policies.append(policy)

    def apply_policies(self, agents: List[IAgent], env_state: Dict):
        """在每个时间步应用所有政策"""
        for policy in self.policies:
            if policy.is_active(env_state["timestep"]):
                policy.execute(agents, env_state)

class UBIPolicy(Policy):
    def __init__(self, amount: float, start_time: int):
        self.amount = amount
        self.start_time = start_time

    def execute(self, agents, env_state):
        """每个智能体获得固定UBI"""
        for agent in agents:
            state = agent.get_state()
            state["wealth"] += self.amount
            agent.update_state(state)
```

**应用场景**:
- UBI实验: 观察无条件基本收入对就业/消费的影响
- 累进税: 测试不同税率对财富分配的影响
- 利率政策: 观察加息/降息对投资和消费的影响

#### 5. 危机场景模拟
**目标**: 模拟金融危机、疫情、自然灾害等极端事件

**实现方案**:
```python
# environment/crisis.py
class CrisisEvent:
    def __init__(self, trigger_time: int, duration: int, severity: float):
        self.trigger_time = trigger_time
        self.duration = duration
        self.severity = severity

    def is_active(self, timestep: int) -> bool:
        return self.trigger_time <= timestep < self.trigger_time + self.duration

    def impact_agent(self, agent: IAgent):
        """对智能体施加冲击"""
        state = agent.get_state()

        # 财富损失
        state["wealth"] *= (1 - 0.3 * self.severity)

        # 失业风险上升
        if np.random.random() < 0.5 * self.severity:
            state["employed"] = False

        agent.update_state(state)
```

**应用场景**:
- 金融危机: 资产价格暴跌,失业率飙升
- 疫情封锁: 劳动供给受限,消费模式改变
- 自然灾害: 财富损失,供应链中断

#### 6. 市场机制
**目标**: 引入价格发现、供需平衡的市场机制

**实现方案**:
```python
# environment/market.py
class Market:
    def __init__(self):
        self.supply = 0
        self.demand = 0
        self.price = 1.0

    def update_price(self):
        """根据供需调整价格"""
        if self.demand > self.supply:
            self.price *= 1.1  # 供不应求,价格上涨
        elif self.demand < self.supply:
            self.price *= 0.9  # 供过于求,价格下降

    def clear_market(self, agents: List[IAgent]):
        """市场出清"""
        # 收集所有智能体的供给和需求
        self.supply = sum([agent.get_supply() for agent in agents])
        self.demand = sum([agent.get_demand() for agent in agents])

        # 更新价格
        self.update_price()
```

**应用场景**:
- 劳动力市场: 工资由供需决定
- 商品市场: 价格由消费者需求和生产者供给决定
- 资本市场: 资产价格由投资者买卖行为决定

### 长期扩展 (12个月+)

#### 7. 多区域/多国模拟
**目标**: 模拟不同地区的经济互动

**实现方案**:
```python
# environment/multi_region.py
class Region:
    def __init__(self, name: str, agents: List[IAgent], policy: PolicyEngine):
        self.name = name
        self.agents = agents
        self.policy = policy
        self.gdp = 0
        self.unemployment_rate = 0

    def trade_with(self, other_region: 'Region', goods: Dict, tariff: float):
        """与其他地区贸易"""
        # 计算贸易流量
        # 应用关税
        # 更新两地区的财富
        pass
```

**应用场景**:
- 贸易战: 关税对两国经济的影响
- 货币汇率: 汇率波动对进出口的影响
- 移民流动: 劳动力跨地区流动对工资和就业的影响

#### 8. 代际模拟
**目标**: 智能体生老病死,财富代际传递

**实现方案**:
```python
# core/lifecycle.py
class LifecycleManager:
    def __init__(self):
        self.birth_rate = 0.02
        self.death_rate = 0.01

    def update_lifecycle(self, agents: List[IAgent], timestep: int):
        """更新智能体生命周期"""
        # 老年智能体死亡
        for agent in agents:
            state = agent.get_state()
            if state["age"] > 80 and np.random.random() < self.death_rate:
                self.remove_agent(agent)

        # 新生智能体
        num_births = int(len(agents) * self.birth_rate)
        for _ in range(num_births):
            self.create_new_agent()

    def inherit_wealth(self, parent: IAgent, children: List[IAgent]):
        """财富继承"""
        parent_wealth = parent.get_state()["wealth"]
        per_child_wealth = parent_wealth / len(children)

        for child in children:
            state = child.get_state()
            state["wealth"] += per_child_wealth
            child.update_state(state)
```

**应用场景**:
- 代际财富不平等: 观察财富集中度如何随时间演化
- 人口老龄化: 劳动力减少对经济的影响
- 遗产税: 测试遗产税对财富分配的影响

#### 9. 深度学习决策引擎
**目标**: 使用神经网络进行复杂决策

**实现方案**:
```python
# decision/dnn_engine.py
import torch
import torch.nn as nn

class DNNEngine(BaseDecisionEngine):
    def __init__(self, config: Dict):
        self.model = self._build_network(config)
        self.optimizer = torch.optim.Adam(self.model.parameters())

    def _build_network(self, config):
        """构建神经网络"""
        return nn.Sequential(
            nn.Linear(config["input_dim"], 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, config["output_dim"])
        )

    def decide(self, agent_state, observation, **kwargs):
        """使用神经网络预测动作"""
        state_tensor = self._state_to_tensor(agent_state, observation)
        with torch.no_grad():
            action_logits = self.model(state_tensor)

        action = self._logits_to_action(action_logits)
        return action

    def train(self, states, actions, rewards):
        """训练神经网络"""
        # 强化学习训练逻辑
        pass
```

**应用场景**:
- 高维状态空间: 处理复杂的市场信息
- 非线性关系: 捕捉复杂的因果关系
- 迁移学习: 将一个场景学到的策略迁移到另一个场景

#### 10. 大规模并行仿真
**目标**: 支持10万+智能体的大规模仿真

**实现方案**:
```python
# utils/parallel.py
from multiprocessing import Pool
import ray

@ray.remote
class DistributedAgent:
    def __init__(self, agent_id, decision_engine_type):
        self.agent = AgentBase(agent_id, decision_engine_type)

    def decide(self, observation):
        return self.agent.decide(observation)

class ParallelSimulator:
    def __init__(self, num_agents: int, num_workers: int):
        ray.init(num_cpus=num_workers)
        self.agents = [DistributedAgent.remote(i, "rule") for i in range(num_agents)]

    def run_timestep(self, observations: List[Dict]):
        """并行执行一个时间步"""
        futures = [agent.decide.remote(obs) for agent, obs in zip(self.agents, observations)]
        actions = ray.get(futures)  # 等待所有决策完成
        return actions
```

**应用场景**:
- 城市级模拟: 模拟整个城市的居民行为
- 国家级模拟: 模拟国家级经济系统
- 全球模拟: 模拟全球经济互动

---

## 数据流与模块关系

### 完整数据流图

```
┌─────────────────────────────────────────────────────────────────┐
│                    1. 智能体模块 (Agent Module)                    │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  AgentBridge                                              │   │
│  │  ├── 创建30个Agent实例 (AgentBase + RuleEngine)          │   │
│  │  ├── 初始化状态 (wealth=500, skill=random, ...)         │   │
│  │  └── 执行12个时间步循环:                                  │   │
│  │      ├── 获取环境观测 (price, wage, unemployment_rate)  │   │
│  │      ├── 调用agent.decide() → 返回action               │   │
│  │      ├── 更新状态 (wealth += income - consumption)     │   │
│  │      └── 记录历史 (observation, action, state)         │   │
│  └──────────────────────────────────────────────────────────┘   │
│                              ↓                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  导出JSON文件                                             │   │
│  │  ├── simulation_dialogs_rule.json (完整历史)            │   │
│  │  └── simulation_analytics_rule.json (汇总统计)          │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                 2. 数据转换模块 (Data Converter)                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  DataConverter                                            │   │
│  │  ├── 读取 simulation_dialogs_rule.json                   │   │
│  │  ├── 提取智能体时间序列 (wealth, income, employed)       │   │
│  │  ├── 提取环境时间序列 (price, wage, unemployment_rate)  │   │
│  │  ├── 计算宏观指标:                                        │   │
│  │  │   ├── GDP增长率 (环比)                                │   │
│  │  │   ├── CPI (价格指数)                                  │   │
│  │  │   ├── 基尼系数 (收入不平等)                           │   │
│  │  │   ├── 失业率 (聚合)                                   │   │
│  │  │   └── 通胀率 (聚合)                                   │   │
│  │  └── 生成可视化格式JSON:                                 │   │
│  │      ├── metadata (num_agents, num_timesteps, avg_*)   │   │
│  │      ├── agents[] (个体时间序列)                        │   │
│  │      ├── environment{timeseries[]} (环境时间序列)       │   │
│  │      └── metrics{monthly[]} (月度宏观指标)              │   │
│  └──────────────────────────────────────────────────────────┘   │
│                              ↓                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  simulation_data_agent_20250118_*.json                   │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                   3. 后端API (Flask Backend)                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  app.py (Flask服务器, 端口5002)                          │   │
│  │  ├── /api/simulation-data → 读取最新JSON文件             │   │
│  │  ├── /api/relationship?type=phillips → 菲利普斯曲线数据   │   │
│  │  └── /api/relationship?type=okun → 奥肯定律数据          │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                4. 前端可视化 (React + Vite, 端口3000)              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  App.jsx                                                  │   │
│  │  ├── 概览模块 (OverviewView)                              │   │
│  │  │   ├── GDP增长率趋势图 (当月变化 vs 累计指数)          │   │
│  │  │   ├── CPI趋势图 (绝对值 vs 增长率)                    │   │
│  │  │   ├── 利率趋势图                                      │   │
│  │  │   ├── 税收收入趋势图 (当月 vs 累计)                   │   │
│  │  │   ├── 失业率趋势图                                    │   │
│  │  │   └── 基尼系数趋势图 (含合理区间标线)                │   │
│  │  ├── 校验模块 (ValidationView)                           │   │
│  │  │   ├── 失业率 vs 通胀率组合图                         │   │
│  │  │   ├── 失业率 vs GDP增长率组合图                      │   │
│  │  │   ├── 菲利普斯曲线散点图 (含回归线)                  │   │
│  │  │   └── 奥肯定律散点图 (含回归线)                      │   │
│  │  └── 智能体详情 (AgentsView)                             │   │
│  │      ├── 统计卡片 (平均最终财富, 平均就业率, 平均收入)  │   │
│  │      ├── 智能体列表表格 (可排序)                        │   │
│  │      └── 展开行:                                         │   │
│  │          ├── 财富变化图                                  │   │
│  │          ├── 收入变化图                                  │   │
│  │          └── 基本信息卡片                                │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### 微观-宏观聚合机制

#### 微观层面 (Agent Level)
**数据源**: `agents[i].timeseries[]`
- `wealth`: 个人财富
- `income`: 个人收入
- `consumption`: 个人消费
- `employed`: 就业状态 (true/false)
- `labor_hours`: 工作时长

**示例**:
```json
{
  "id": "0",
  "name": "Alice",
  "skill": 1.2,
  "timeseries": [
    {
      "timestep": 0,
      "wealth": 500,
      "income": 120,
      "consumption": 250,
      "employed": true,
      "labor_hours": 100
    },
    ...
  ]
}
```

#### 宏观层面 (Macro Level)
**数据源**: `metrics.monthly[]`
- `unemployment_rate`: 聚合所有智能体的就业状态
  ```python
  unemployed_count = sum([1 for agent in agents if agent.employed == False])
  unemployment_rate = (unemployed_count / total_agents) * 100
  ```
- `gdp_growth_rate`: 聚合所有智能体的收入变化
  ```python
  total_income_t = sum([agent.income for agent in agents])
  gdp_growth_rate = ((total_income_t - total_income_t-1) / total_income_t-1) * 100
  ```
- `gini_coefficient`: 基于所有智能体的收入分布计算
  ```python
  incomes = [agent.income for agent in agents]
  gini = calculate_gini(incomes)
  ```

**示例**:
```json
{
  "timestep": 0,
  "month": "2020-01",
  "unemployment_rate": 5.0,
  "gdp_growth_rate": 2.5,
  "gini_coefficient": 0.35,
  "avg_wage": 95.5
}
```

#### 理论验证层面 (Theory Validation)
**数据源**: 校验模块的回归分析
- **菲利普斯曲线**: `inflation = α - β * unemployment + ε`
  - 使用 `metrics.monthly[]` 中的 `unemployment_rate` 和 `inflation_rate`
  - 计算相关系数和回归方程
  - 验证负相关关系是否成立

- **奥肯定律**: `gdp_growth = α - β * unemployment + ε`
  - 使用 `metrics.monthly[]` 中的 `unemployment_rate` 和 `gdp_growth_rate`
  - 计算奥肯系数 (β)
  - 验证负相关关系是否成立

### 模块间数据一致性保证

#### 问题场景
在实现过程中遇到过的问题:
1. **历史记录缺失状态**: `agent_base.py` 最初只记录observation和action,导致导出的数据中wealth/income全为0
2. **数据提取错误**: `data_converter.py` 试图从observation中提取wealth,但wealth实际在state中
3. **指标缺失**: 前端代码期待CPI和Gini,但data_converter未计算

#### 解决方案
1. **单一真实来源**: 所有可视化模块都从同一个JSON文件读取数据
   ```
   outputs/simulation_dialogs_rule.json  (原始数据)
        ↓ 转换
   econagent_simulation/data/exports/simulation_data_agent_*.json  (可视化格式)
        ↓ API读取
   Backend API  (http://localhost:5002/api/simulation-data)
        ↓ Axios请求
   Frontend (三个模块共享同一份data对象)
   ```

2. **状态完整记录**: `agent_base.py:94` 确保历史包含完整状态
   ```python
   self._history.append({
       "timestep": observation.get("timestep", 0),
       "observation": observation,
       "action": action,
       "state": self._state.copy()  # 关键
   })
   ```

3. **指标完整计算**: `data_converter.py` 确保所有前端需要的字段都计算
   - GDP增长率 (第232-241行)
   - CPI (第243-245行)
   - CPI增长率 (第247-255行)
   - 基尼系数 (第257-283行)

4. **时间步对齐**: 所有时间序列数据使用统一的timestep索引
   ```python
   for t in range(num_timesteps):  # 0, 1, 2, ..., 11
       # 所有模块都使用相同的t索引
   ```

---

## 关键代码位置索引

| 功能 | 文件路径 | 行号 | 说明 |
|------|---------|------|------|
| 智能体接口定义 | `core/agent_interface.py` | 9-47 | IAgent, IDecisionEngine, IMemorySystem |
| 智能体基类 | `core/agent_base.py` | 11-152 | AgentBase实现 |
| 状态记录修复 | `core/agent_base.py` | 89-95 | 历史包含state字段 |
| 规则决策引擎 | `decision/rule_engine.py` | 12-154 | RuleEngine (CATS模型) |
| 失业机制 | `decision/rule_engine.py` | 76-122 | 概率失业模型 |
| AgentBridge接口 | `bridge/env_bridge.py` | 8-130 | 主系统与智能体的唯一接口 |
| 数据转换器 | `bridge/data_converter.py` | 13-369 | 格式转换 + 指标计算 |
| 状态提取修复 | `bridge/data_converter.py` | 125-131 | 从state提取wealth/income |
| CPI计算 | `bridge/data_converter.py` | 243-255 | CPI和CPI增长率 |
| 基尼系数计算 | `bridge/data_converter.py` | 287-318 | Gini coefficient |
| 完整仿真示例 | `examples/complete_integration.py` | 1-235 | 30智能体×12时间步 |
| 状态更新逻辑 | `examples/complete_integration.py` | 81-109 | 财富=财富+收入-消费 |
| 前端主组件 | `visualization/dashboard/src/App.jsx` | 1-1899 | React可视化 |
| 智能体详情模块 | `visualization/dashboard/src/App.jsx` | 1614-1863 | AgentsView组件 |
| Flask后端API | `visualization/backend/app.py` | 1-80 | 数据API服务 |

---

## 总结

### 当前成就
1. ✅ 完整的智能体基础设施 (接口、基类、注册、桥接)
2. ✅ 两种决策引擎 (规则、LLM)
3. ✅ 基础记忆系统
4. ✅ 经济模型集成 (CATS、失业机制)
5. ✅ 完整的数据导出与转换管道
6. ✅ 三模块可视化系统 (概览、校验、智能体详情)
7. ✅ 微观-宏观聚合机制
8. ✅ 经济理论验证 (菲利普斯曲线、奥肯定律)

### 核心优势
- **高内聚低耦合**: 桥接模式隔离内部实现
- **可插拔架构**: 决策引擎、记忆系统可运行时替换
- **数据一致性**: 单一数据源,所有模块同步
- **可扩展性**: 预留社交、存储、工具等扩展接口
- **理论验证**: 不仅模拟数据,还验证经济学理论

### 下一步重点
1. **短期**: 增强个性系统,实现社交网络
2. **中期**: 政策干预,危机场景,市场机制
3. **长期**: 多区域模拟,代际传递,深度学习引擎

### 扩展路径图
```
当前 (v1.0)
  ├── 核心基础设施 ✅
  ├── 决策引擎 (规则+LLM) ✅
  └── 可视化系统 ✅

短期 (v1.5, 3-6月)
  ├── 个性系统 (OCEAN)
  ├── 社交网络 (信息传播)
  └── 强化学习引擎

中期 (v2.0, 6-12月)
  ├── 政策干预 (UBI, 税收)
  ├── 危机场景 (金融危机, 疫情)
  └── 市场机制 (价格发现)

长期 (v3.0, 12月+)
  ├── 多区域模拟 (贸易, 汇率)
  ├── 代际模拟 (财富继承)
  ├── 深度学习引擎
  └── 大规模并行 (10万+智能体)
```

---

**文档版本**: v1.0
**创建日期**: 2025-01-18
**最后更新**: 2025-01-18
**维护者**: EconAgent开发团队
