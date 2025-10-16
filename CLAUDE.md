# CLAUDE.md

这个文件为 Claude Code (claude.ai/code) 在此代码库中工作提供指导。

## 项目概述

EconAgent 是一个基于大语言模型的宏观经济活动模拟框架,发表于 ACL 2024。该项目基于 AI Economist 的 Foundation 经济模拟框架,通过 LLM 驱动的智能体模拟真实的经济决策行为。

核心特性:
- 支持两种决策模型:GPT 驱动的智能决策和复合经济模型(Composite)
- 模拟包括劳动、消费、储蓄、税收再分配等经济活动
- 支持动态技能变化、价格变化和利率调整
- 提供详细的对话记录和经济指标跟踪


### 运行模拟

使用 GPT-3.5 模型运行模拟(100个智能体,240个月):
```bash
python simulate.py --policy_model gpt --num_agents 100 --episode_length 240
```

使用复合经济模型运行模拟:
```bash
python simulate.py --policy_model complex --num_agents 100 --episode_length 240
```

参数说明:
- `--policy_model`: 策略模型类型,可选 `gpt` 或 `complex`
- `--num_agents`: 智能体数量
- `--episode_length`: 模拟时长(月数)
- `--dialog_len`: 对话历史长度(仅用于 GPT 模型)
- `--beta`, `--gamma`, `--h`: 复合模型的经济参数
- `--max_price_inflation`: 最大价格通胀率
- `--max_wage_inflation`: 最大工资通胀率

### 依赖安装

项目需要以下主要依赖:
```bash
pip install numpy matplotlib pyyaml pandas seaborn scipy requests fire
```

## 代码架构

### 核心模块

1. **simulate.py** - 主模拟脚本
   - `gpt_actions()`: 使用 LLM 生成智能体的劳动和消费决策
   - `complex_actions()`: 使用经济模型公式计算决策
   - `main()`: 主模拟循环,负责环境初始化、步进和数据保存

2. **simulate_utils.py** - 工具函数
   - `get_completion()`: 调用 LLM API 获取单个响应
   - `get_multiple_completion()`: 并行调用 LLM API 处理多个请求
   - `log_api_interaction()`: 记录 API 交互日志到 simulation_run.log
   - 定义全局变量:`brackets`(税收区间)、`quantiles`(分位数)、`world_start_time`(模拟起始时间)

3. **ai_economist/foundation/** - 经济模拟框架
   - `base/base_env.py`: 环境基类,提供 Gym 风格的 API
   - `scenarios/one_step_economy/`: 单步经济场景实现
   - `components/`: 组件系统
     - `simple_labor.py`: 劳动力市场组件
     - `simple_consumption.py`: 消费市场组件
     - `simple_saving.py`: 储蓄组件
     - `redistribution.py`: 税收和再分配组件(PeriodicBracketTax)
   - `agents/`: 智能体定义(mobiles 和 planners)
   - `entities/`: 实体定义(resources, landmarks, endogenous)

### 关键设计模式

1. **组件系统**: 使用可插拔的组件架构,每个组件定义特定的经济活动(劳动、消费、税收等)和对应的动作空间

2. **多智能体框架**:
   - Mobile agents: 代表个体经济参与者,做出劳动和消费决策
   - Planner agent: 代表政府/中央规划者,设置税率等宏观政策

3. **对话队列管理**:
   - `dialog_queue`: 用于决策的短期历史(maxlen=dialog_len)
   - `dialog4ref_queue`: 用于反思的长期历史(maxlen=7)
   - 每3个月进行一次反思,总结经济环境变化

4. **状态追踪**:
   - `env.dense_log`: 记录所有历史动作和状态
   - Agent 的 `endogenous` 属性存储个体特征(姓名、年龄、城市、职业等)
   - Agent 的 `state` 存储技能等动态属性
   - Agent 的 `inventory` 存储财富(Coin)

## 配置文件

### config.yaml
- `env`: 环境配置,包括智能体数量、回合长度、组件参数等
- `agent_policy`: 智能体策略的超参数(用于 RL 训练)
- `planner_policy`: 规划者策略的超参数
- `trainer`: Ray RLlib 训练器配置(用于 RL 方法)

重要配置项:
- `env.n_agents`: 智能体数量
- `env.episode_length`: 回合长度
- `env.components`: 组件列表及其参数
- `env.enable_skill_change`: 是否启用技能变化
- `env.enable_price_change`: 是否启用价格变化

### data/profiles.json
包含智能体的初始档案数据:
- `Age`: 年龄列表
- `Name`: 姓名列表
- `City`: 城市列表
- 收入区间对应的职业类别(从实习生到 CEO)

## 数据流

1. **初始化**: `env.reset()` 从 profiles.json 加载智能体档案,初始化技能、财富等状态

2. **决策生成**:
   - GPT 模式: 构建包含经济状况的 prompt → 调用 LLM API → 解析 JSON 响应获取 work/consumption 决策
   - Complex 模式: 基于财富、收入、价格等使用经济公式计算决策

3. **环境步进**: `env.step(actions)` 执行动作,更新劳动市场、消费市场、税收、储蓄等

4. **状态更新**: 更新智能体的财富、收入、消费,以及全局的价格、利率等

5. **数据保存**: 每6个月保存一次 actions, obs, env, dense_log(以及 GPT 模式的 dialog)

## 输出文件

模拟结果保存在 `data/{policy_model_save}/` 目录:
- `dialogs/`: 每个智能体的对话历史(仅 GPT 模式)
- `actions_{step}.pkl`: 各时间步的动作
- `obs_{step}.pkl`: 各时间步的观察
- `env_{step}.pkl`: 各时间步的环境状态
- `dense_log_{step}.pkl`: 详细日志
- `dialog_{step}.pkl` 和 `dialog4ref_{step}.pkl`: 对话队列快照(仅 GPT 模式)

日志文件:
- `simulation_run.log`: API 调用日志,包含请求/响应预览、成本和错误信息

## 重要注意事项

1. **API 配置**:
   - 在 simulate_utils.py 中配置 LLM API 密钥和端点
   - 当前使用 QwQ-32B 模型,需要根据实际使用的模型调整 prompt

2. **Prompt 调整**:
   - 如果 gpt_error 显著大于0,需要调整 DECISION_SYSTEM_PROMPT 和 format 指令
   - 确保 LLM 返回格式为: `{"work": 0.XX, "consumption": 0.XX}`

3. **决策约束**:
   - work: 0-1之间的值,以0.02为步长,表示工作意愿
   - consumption: 0-1之间的值,以0.02为步长,表示消费比例

4. **反思机制**:
   - 每3个月(timestep % 3 == 0)进行一次经济环境反思
   - 反思结果仅存储在 dialog4ref_queue,不直接影响决策队列

5. **错误处理**:
   - LLM 返回无效格式时,使用默认值 [1, 0.5](全力工作,消费50%)
   - API 调用失败时自动重试最多20次,间隔6秒

6. **性能优化**:
   - 使用多进程并行处理多个智能体的 LLM 请求
   - 默认使用15个进程,可通过 num_cpus 参数调整
