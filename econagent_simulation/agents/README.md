# Agent Module

高内聚低耦合的智能体模块,为EconAgent系统提供增强的Agent能力。

## 特性

- ✅ **多种决策引擎**: 支持规则引擎、LLM引擎、混合引擎
- ✅ **认知系统**: 记忆系统、信念系统、个性系统
- ✅ **可插拔设计**: 所有组件都可以独立替换
- ✅ **最小侵入**: 通过AgentBridge与现有系统对接,无需大规模修改
- ✅ **完整测试**: 包含单元测试和集成测试

## 快速开始

### 1. 基础使用

```python
from econagent_simulation.agents import AgentBridge

# 创建Agent Bridge
bridge = AgentBridge(config={
    "decision_engine": "rule",  # 使用规则引擎
    "engine_config": {
        "consumption_model": "CATS",
        "beta": 0.5,
        "gamma": 0.3
    }
})

# 创建30个Agent
agent_ids = bridge.create_agents(n_agents=30)

# 重置Agent(加载档案)
profiles = {
    "0": {"name": "Alice", "age": 25, "skill": 1.2, "wealth": 1000},
    "1": {"name": "Bob", "age": 30, "skill": 1.5, "wealth": 2000},
    # ...
}
bridge.reset_agents(profiles)

# 获取决策
observations = {
    "0": {"timestep": 1, "price": 1.0, "unemployment_rate": 0.05},
    "1": {"timestep": 1, "price": 1.0, "unemployment_rate": 0.05},
    # ...
}
actions = bridge.get_actions(observations)

# 同步状态
new_states = {
    "0": {"wealth": 1200, "income": 200, "consumption": 100},
    # ...
}
bridge.update_states(new_states)

# 导出数据
bridge.export_dialogs("dialogs.json")
bridge.export_trajectories("trajectories.pkl")
```

### 2. 启用记忆系统

```python
bridge = AgentBridge(config={
    "decision_engine": "rule",
    "enable_memory": True,  # 启用记忆
})
```

Agent会自动记住过去的决策和状态,并在决策时参考历史。

### 3. 启用个性系统

```python
bridge = AgentBridge(config={
    "decision_engine": "rule",
    "enable_personality": True,  # 启用个性
})
```

每个Agent会获得随机的个性参数(风险厌恶、时间偏好等)。

### 4. 使用LLM决策引擎

```python
from econagent_core.simulate_utils import get_completion

bridge = AgentBridge(config={
    "decision_engine": "llm",
    "engine_config": {
        "model": "gpt-4",
        "temperature": 0.7,
        "api_caller": get_completion  # 传入API调用函数
    }
})
```

## 与现有系统集成

### 方式1: 最小修改(推荐)

只需修改`econagent_core/simulate.py`:

```python
# 在文件开头添加
from econagent_simulation.agents import AgentBridge

def main(policy_model, num_agents, episode_length, **kwargs):
    # 创建环境(不变)
    env = foundation.make_env_instance(**env_config)
    obs = env.reset()

    # 创建Agent Bridge(新增)
    agent_bridge = AgentBridge(config={
        "decision_engine": policy_model,  # "rule" or "llm"
        "enable_memory": True,
        "enable_personality": True
    })
    agent_bridge.create_agents(n_agents=num_agents)
    agent_bridge.reset_agents(profiles=load_profiles())

    # 模拟循环(修改)
    for t in range(episode_length):
        # 旧代码: actions = gpt_actions(env, obs, ...)
        # 新代码:
        actions = agent_bridge.get_actions(observations=obs)

        # 执行环境步骤(不变)
        obs, rew, done, info = env.step(actions)

        # 同步状态(新增)
        agent_bridge.update_states(extract_states(obs))

        if done['__all__']:
            agent_bridge.export_dialogs(f"dialogs_ep{t}.json")
            break

    return env.previous_episode_dense_log
```

### 方式2: 配置文件驱动

在`config.yaml`中添加:

```yaml
agent:
  module: "agent_module"
  decision_engine:
    type: "rule"  # or "llm"
    config:
      consumption_model: "CATS"
      beta: 0.5
  cognitive:
    enable_memory: true
    enable_personality: true
```

## 架构设计

```
AgentBridge (唯一对外接口)
    ├── AgentRegistry (Agent注册管理)
    ├── AgentBase (Agent基类)
    │   ├── DecisionEngine (可插拔)
    │   │   ├── RuleEngine
    │   │   ├── LLMEngine
    │   │   └── HybridEngine
    │   ├── MemorySystem (可选)
    │   └── Personality (可选)
    └── Storage (数据导出)
```

## API文档

### AgentBridge

#### `__init__(config: Dict[str, Any])`
初始化桥接器

**参数:**
- `config`: 配置字典
  - `decision_engine`: "rule" | "llm" | "hybrid"
  - `enable_memory`: bool
  - `enable_personality`: bool
  - `engine_config`: dict

#### `create_agents(n_agents: int) -> List[str]`
创建Agent

**返回:** Agent ID列表

#### `reset_agents(profiles: Dict[str, Any]) -> None`
重置Agent状态

**参数:**
- `profiles`: {agent_id: profile_dict}

#### `get_actions(observations: Dict[str, Any]) -> Dict[str, Any]`
获取所有Agent的动作

**参数:**
- `observations`: {agent_id: obs_dict}

**返回:**
- `actions`: {agent_id: action_dict}
  - `action_dict`: {"labor": float, "consumption_rate": float}

#### `update_states(states: Dict[str, Any]) -> None`
更新Agent状态

**参数:**
- `states`: {agent_id: state_dict}

#### `export_dialogs(filepath: str) -> None`
导出对话历史到JSON

#### `export_trajectories(filepath: str) -> None`
导出行为轨迹到PKL

#### `get_analytics() -> Dict[str, Any]`
获取分析数据

## 测试

运行测试:

```bash
python3 tests/test_simulation/test_agents/test_agent_bridge.py
```

运行示例:

```bash
python3 examples/agent_demo.py
```

## 扩展开发

### 添加新的决策引擎

1. 继承`BaseDecisionEngine`
2. 实现`decide()`方法
3. 在`AgentBridge._create_decision_engine()`中注册

```python
from econagent_simulation.agents.decision import BaseDecisionEngine

class MyEngine(BaseDecisionEngine):
    def decide(self, agent_state, observation, **kwargs):
        # 你的决策逻辑
        return {"labor": 80, "consumption_rate": 0.5}
```

### 添加新的认知系统

1. 继承对应接口(如`IMemorySystem`)
2. 实现所需方法
3. 在`AgentBase`中使用

```python
from econagent_simulation.agents.core import IMemorySystem

class MyMemory(IMemorySystem):
    def store(self, memory):
        # 存储逻辑
        pass

    def retrieve(self, query, limit=5):
        # 检索逻辑
        return []

    def clear(self):
        # 清空逻辑
        pass
```

## 目录结构

```
econagent_simulation/agents/
├── __init__.py
├── README.md
├── core/                   # 核心层
│   ├── agent_base.py
│   ├── agent_registry.py
│   └── agent_interface.py
├── decision/               # 决策层
│   ├── base_engine.py
│   ├── rule_engine.py
│   ├── llm_engine.py
│   └── hybrid_engine.py
├── cognitive/              # 认知层
│   ├── memory.py
│   ├── belief.py
│   └── personality.py
├── social/                 # 社交层
│   ├── network.py
│   └── communication.py
├── storage/                # 存储层
│   ├── state_store.py
│   └── dialog_store.py
├── bridge/                 # 桥接层
│   └── env_bridge.py
└── utils/                  # 工具层
    ├── config.py
    └── logger.py
```

## 设计原则

1. **高内聚低耦合**: 模块内部高度内聚,与外部系统低耦合
2. **接口隔离**: 通过AgentBridge统一对外接口
3. **依赖注入**: 决策引擎、记忆系统等可插拔
4. **开闭原则**: 对扩展开放,对修改封闭

## 未来规划

- [ ] 强化学习决策引擎
- [ ] 社交网络系统
- [ ] 信念系统
- [ ] 反思与规划系统
- [ ] 企业Agent
- [ ] 银行Agent

## 许可证

与主项目保持一致
