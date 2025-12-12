# EconAgent 经济模拟系统架构与流程详解

## 目录
- [1. 总体架构概览](#1-总体架构概览)
- [2. 运行流程详解](#2-运行流程详解)
- [3. 核心类与方法映射](#3-核心类与方法映射)
- [4. 功能与指标计算](#4-功能与指标计算)
- [5. Agent命令解释与处理](#5-agent命令解释与处理)
- [6. 数据流转与导出](#6-数据流转与导出)

---

## 1. 总体架构概览

### 1.1 项目分层架构

```
┌─────────────────────────────────────────────────────────────┐
│                     前端可视化层                               │
│                (Dashboard - React/D3.js)                     │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP REST API
┌────────────────────────▼────────────────────────────────────┐
│                  业务扩展层 (econagent_simulation)            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Flask API    │  │ 数据导出      │  │ 指标计算      │      │
│  │ (app.py)     │  │ (export.py)  │  │ (metrics.py) │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │ 调用核心模拟接口
┌────────────────────────▼────────────────────────────────────┐
│                核心引擎层 (econagent_core)                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         主模拟器 (simulate.py)                        │   │
│  │  ┌──────────────┐        ┌──────────────┐           │   │
│  │  │ GPT策略      │        │ 复合策略      │           │   │
│  │  │ gpt_actions  │        │ complex_*    │           │   │
│  │  └──────────────┘        └──────────────┘           │   │
│  └────────────────────┬─────────────────────────────────┘   │
│                       │                                      │
│  ┌────────────────────▼─────────────────────────────────┐   │
│  │    AI Economist Foundation (foundation/)             │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │         基础类 (base/)                       │    │   │
│  │  │  • BaseEnvironment - 环境基类               │    │   │
│  │  │  • BaseAgent - Agent基类                   │    │   │
│  │  │  • BaseComponent - 组件基类                │    │   │
│  │  │  • World - 世界状态管理                    │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  │                                                       │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │         Agent实现 (agents/)                  │    │   │
│  │  │  • BasicMobileAgent - 普通经济Agent         │    │   │
│  │  │  • BasicPlanner - 社会规划者Agent          │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  │                                                       │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │      经济组件 (components/)                  │    │   │
│  │  │  • SimpleLabor - 劳动力市场                │    │   │
│  │  │  • PeriodicBracketTax - 税收系统           │    │   │
│  │  │  • SimpleConsumption - 消费市场            │    │   │
│  │  │  • SimpleSaving - 储蓄系统                 │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  │                                                       │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │       场景定义 (scenarios/)                  │    │   │
│  │  │  • OneStepEconomy - 单步经济场景           │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  └───────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 核心模块职责

| 模块 | 类型 | 职责 | 关键文件 |
|------|------|------|----------|
| **核心引擎** | 只读框架 | 提供经济模拟底层能力 | `econagent_core/` |
| **业务扩展** | 可修改 | 数据处理、可视化、API服务 | `econagent_simulation/` |
| **配置系统** | 可修改 | 环境参数、组件配置 | `config.yaml` |
| **规范管理** | 可修改 | 功能规范、变更管理 | `openspec/` |

---

## 2. 运行流程详解

### 2.1 完整执行流程图

```
┌─────────────────────────────────────────────────────────────┐
│ 启动阶段                                                      │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
[1] 加载配置 (config.yaml)
    ├─ 环境参数: n_agents=100, episode_length=240
    ├─ 组件配置: SimpleLabor, PeriodicBracketTax, 等
    └─ 策略模型: policy_model='gpt' 或 'complex'
    │
    ▼
[2] 创建环境实例
    调用: foundation.make_env_instance(**env_config)
    │
    ├─ 实例化 OneStepEconomy 环境
    │   └─ 位置: ai_economist/foundation/scenarios/one_step_economy/one_step_economy.py
    │
    ├─ 注册经济组件 (4个核心组件)
    │   ├─ SimpleLabor (劳动力市场)
    │   ├─ PeriodicBracketTax (税收系统)
    │   ├─ SimpleConsumption (消费市场)
    │   └─ SimpleSaving (储蓄系统)
    │
    ├─ 创建 100 个 BasicMobileAgent 实例
    │   └─ 每个Agent分配: idx, skill, 初始财富
    │
    └─ 创建 1 个 BasicPlanner 实例
        └─ 负责设置税收政策
    │
    ▼
[3] 环境重置
    调用: obs = env.reset()
    │
    ├─ 重置世界状态
    │   └─ World.reset()
    │       ├─ 价格 price = [1.0]
    │       ├─ 利率 interest_rate = [0.05]
    │       ├─ 时间步 timestep = 0
    │       └─ 清空历史记录
    │
    ├─ 重置所有Agent状态
    │   └─ 对每个 agent in env.all_agents:
    │       ├─ agent.inventory['Coin'] = 初始财富
    │       ├─ agent.state['skill'] = 随机技能
    │       ├─ agent.state['loc'] = [0, 0]
    │       └─ agent.income = {}
    │
    ├─ 调用组件重置
    │   └─ 对每个 component in components:
    │       └─ component.additional_reset_steps(env)
    │
    └─ 生成初始观察
        └─ component.generate_observations() → obs
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ 模拟循环阶段 (240个月 / 20年)                                 │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
for epi in range(episode_length):  # 0 到 239
    │
    ├─────────────────────────────────────────────────────────┐
    │ [4] Agent决策阶段                                        │
    └─────────────────────────────────────────────────────────┘
    │
    ├─ 如果 policy_model == 'gpt':
    │   │
    │   ├─ 调用: gpt_actions(env, obs, dialog_queue, ...)
    │   │   │
    │   │   ├─ 步骤 4.1: 为每个Agent构建观察提示
    │   │   │   │
    │   │   │   └─ for agent_idx in range(100):
    │   │   │       ├─ 提取Agent状态
    │   │   │       │   ├─ skill = agent.state['skill']
    │   │   │       │   ├─ wealth = agent.inventory['Coin']
    │   │   │       │   ├─ consumption = agent.consumption['Coin']
    │   │   │       │   ├─ tax_paid = obs['p'][...]['PeriodicBracketTax-tax_paid']
    │   │   │       │   └─ lump_sum = obs['p'][...]['PeriodicBracketTax-lump_sum']
    │   │   │       │
    │   │   │       ├─ 生成自然语言提示
    │   │   │       │   └─ problem_prompt = f"""
    │   │   │       │       You're {name}, a {age}-year-old living in {city}.
    │   │   │       │       Current time: {current_time}
    │   │   │       │       Your skill level: {skill:.2f}
    │   │   │       │       Current wealth: ${wealth:.2f}
    │   │   │       │       ...
    │   │   │       │       Please respond in JSON: {{'work': 0-1, 'consumption': 0-1}}
    │   │   │       │       """
    │   │   │       │
    │   │   │       └─ 添加到对话队列
    │   │   │           └─ dialog_queue[idx].append({'role': 'user', 'content': obs_prompt})
    │   │   │
    │   │   ├─ 步骤 4.2: 批量调用 GPT API
    │   │   │   │
    │   │   │   └─ results, cost = get_multiple_completion(
    │   │   │       [list(dialogs) for dialogs in dialog_queue],
    │   │   │       model=gpt_path,
    │   │   │       temperature=0.7,
    │   │   │       max_tokens=150
    │   │   │       )
    │   │   │       └─ 使用 OpenAI API 并发调用100次
    │   │   │
    │   │   ├─ 步骤 4.3: 解析和验证响应
    │   │   │   │
    │   │   │   └─ for idx in range(100):
    │   │   │       ├─ content = results[idx]
    │   │   │       │   └─ 例如: "{'work': 0.8, 'consumption': 0.6}"
    │   │   │       │
    │   │   │       ├─ 解析 JSON
    │   │   │       │   └─ extracted_actions = list(eval(content).values())
    │   │   │       │       └─ [0.8, 0.6]
    │   │   │       │
    │   │   │       ├─ 验证范围
    │   │   │       │   └─ if not action_check(extracted_actions):
    │   │   │       │       └─ extracted_actions = [1, 0.5]  # 默认值
    │   │   │       │
    │   │   │       ├─ 转换为环境动作格式
    │   │   │       │   ├─ work_action = int(np.random.uniform() <= 0.8)  # 二值化
    │   │   │       │   └─ consumption_action = 0.6 / 0.02  # 转换为索引
    │   │   │       │
    │   │   │       └─ actions[str(idx)] = [work_action, consumption_action]
    │   │   │
    │   │   ├─ 步骤 4.4: 季度反思 (每3个月)
    │   │   │   │
    │   │   │   └─ if (env.world.timestep+1) % 3 == 0:
    │   │   │       ├─ reflection_prompt = """
    │   │   │       │   Reflect on this quarter's economic conditions:
    │   │   │       │   - Inflation rate: {inflation}%
    │   │   │       │   - Unemployment: {unemployment}%
    │   │   │       │   - Your wealth change: {wealth_change}
    │   │   │       │   """
    │   │   │       └─ 调用 GPT 生成反思
    │   │   │
    │   │   └─ 返回: actions (dict), gpt_error (int), total_cost (float)
    │   │
    │   └─ 文件位置: econagent_core/simulate.py:23-146
    │
    ├─ 如果 policy_model == 'complex':
    │   │
    │   └─ 调用: complex_actions(env, obs, beta, gamma, h)
    │       │
    │       ├─ for agent_idx in range(100):
    │       │   │
    │       │   ├─ 提取经济变量
    │       │   │   ├─ price = env.world.price[-1]
    │       │   │   ├─ wealth = agent.inventory['Coin']
    │       │   │   ├─ max_income = skill × num_labor_hours
    │       │   │   ├─ last_income = agent.income['Coin']
    │       │   │   └─ interest_rate = env.world.interest_rate[-1]
    │       │   │
    │       │   ├─ 计算工作意愿
    │       │   │   └─ l = work_income_wealth(
    │       │   │       price, wealth, max_income, last_income,
    │       │   │       expected_income, interest_rate
    │       │   │       )
    │       │   │       └─ 基于效用函数: U = log(consumption) - γ×work²
    │       │   │
    │       │   ├─ 计算消费水平
    │       │   │   └─ c = consumption_fun(
    │       │   │       price, wealth, income, last_income, interest_rate
    │       │   │       )
    │       │   │       └─ 基于消费平滑理论
    │       │   │
    │       │   └─ actions[str(idx)] = [l, c]
    │       │
    │       └─ 文件位置: econagent_core/simulate.py:148-188
    │
    ▼
    ├─────────────────────────────────────────────────────────┐
    │ [5] 环境执行阶段                                         │
    └─────────────────────────────────────────────────────────┘
    │
    ├─ 调用: obs, rew, done, info = env.step(actions)
    │   │
    │   ├─ 步骤 5.1: 生成动作掩码
    │   │   └─ 对每个组件: component.generate_masks(world)
    │   │
    │   ├─ 步骤 5.2: 执行组件逻辑 (按顺序)
    │   │   │
    │   │   ├─ [5.2.1] SimpleLabor.component_step()
    │   │   │   └─ 位置: components/simple_labor.py
    │   │   │   │
    │   │   │   ├─ for agent in mobile_agents:
    │   │   │   │   ├─ work_action = actions[agent.idx][0]  # 0 或 1
    │   │   │   │   │
    │   │   │   │   ├─ if work_action == 1:
    │   │   │   │   │   ├─ hours_worked = num_labor_hours  # 168小时
    │   │   │   │   │   ├─ productivity = agent.state['skill']
    │   │   │   │   │   ├─ labor_income = hours_worked × productivity
    │   │   │   │   │   └─ agent.inventory['Coin'] += labor_income
    │   │   │   │   │       agent.income['Coin'] = labor_income
    │   │   │   │   │
    │   │   │   │   └─ else:
    │   │   │   │       └─ agent.income['Coin'] = 0  # 失业
    │   │   │   │
    │   │   │   └─ 更新世界工资水平
    │   │   │       └─ world.avg_wage = mean(all_incomes)
    │   │   │
    │   │   ├─ [5.2.2] PeriodicBracketTax.component_step()
    │   │   │   └─ 位置: components/redistribution.py
    │   │   │   │
    │   │   │   ├─ 计算税收 (美国联邦税表)
    │   │   │   │   └─ for agent in mobile_agents:
    │   │   │   │       ├─ income = agent.income['Coin']
    │   │   │   │       ├─ tax_brackets = [0, 9525, 38700, 82500, ...]
    │   │   │   │       ├─ tax_rates = [0.1, 0.12, 0.22, 0.24, ...]
    │   │   │   │       │
    │   │   │   │       ├─ 计算累进税
    │   │   │   │       │   └─ tax_owed = Σ(bracket_amount × rate)
    │   │   │   │       │
    │   │   │   │       ├─ agent.inventory['Coin'] -= tax_owed
    │   │   │   │       └─ total_tax_revenue += tax_owed
    │   │   │   │
    │   │   │   └─ 税收再分配
    │   │   │       ├─ lump_sum = total_tax_revenue / n_agents
    │   │   │       └─ for agent in mobile_agents:
    │   │   │           └─ agent.inventory['Coin'] += lump_sum
    │   │   │
    │   │   ├─ [5.2.3] SimpleConsumption.component_step()
    │   │   │   └─ 位置: components/simple_consumption.py
    │   │   │   │
    │   │   │   ├─ for agent in mobile_agents:
    │   │   │   │   ├─ consumption_action = actions[agent.idx][1]
    │   │   │   │   ├─ consumption_rate = consumption_action × 0.02
    │   │   │   │   ├─ consumption_amount = agent.inventory['Coin'] × consumption_rate
    │   │   │   │   │
    │   │   │   │   ├─ 价格调整
    │   │   │   │   │   └─ price = world.price[-1]
    │   │   │   │   │       real_consumption = consumption_amount / price
    │   │   │   │   │
    │   │   │   │   ├─ 扣除财富
    │   │   │   │   │   └─ agent.inventory['Coin'] -= consumption_amount
    │   │   │   │   │
    │   │   │   │   └─ 记录消费
    │   │   │   │       └─ agent.consumption['Coin'] = real_consumption
    │   │   │   │
    │   │   │   └─ 更新商品价格 (供需平衡)
    │   │   │       ├─ total_demand = Σ(real_consumption)
    │   │   │       ├─ total_supply = 固定值或根据生产
    │   │   │       └─ new_price = old_price × (1 + α×(demand - supply)/supply)
    │   │   │           world.price.append(new_price)
    │   │   │
    │   │   └─ [5.2.4] SimpleSaving.component_step()
    │   │       └─ 位置: components/simple_saving.py
    │   │       │
    │   │       ├─ for agent in mobile_agents:
    │   │       │   ├─ wealth = agent.inventory['Coin']
    │   │       │   ├─ interest_rate = world.interest_rate[-1]
    │   │       │   ├─ interest_income = wealth × interest_rate
    │   │       │   └─ agent.inventory['Coin'] += interest_income
    │   │       │       agent.income['interest'] = interest_income
    │   │       │
    │   │       └─ 更新利率 (基于宏观经济状态)
    │   │           └─ world.interest_rate.append(new_rate)
    │   │
    │   ├─ 步骤 5.3: 生成新观察
    │   │   └─ obs = {}
    │   │       └─ for component in components:
    │   │           └─ obs.update(component.generate_observations())
    │   │
    │   ├─ 步骤 5.4: 计算奖励
    │   │   └─ rew = calculate_rewards(world, agents)
    │   │       └─ 基于社会福利函数 (例如: 基尼系数、总财富)
    │   │
    │   ├─ 步骤 5.5: 记录到 dense_log
    │   │   └─ env.dense_log['states'][timestep] = {
    │   │       agent_id: {
    │   │           'inventory': agent.inventory,
    │   │           'state': agent.state,
    │   │           'income': agent.income,
    │   │           'consumption': agent.consumption,
    │   │           ...
    │   │       }
    │   │       for agent in all_agents
    │   │   }
    │   │   └─ env.dense_log['actions'][timestep] = actions
    │   │
    │   └─ 步骤 5.6: 更新时间步
    │       └─ world.timestep += 1
    │
    ▼
    ├─────────────────────────────────────────────────────────┐
    │ [6] 数据保存阶段 (每3-6步保存检查点)                      │
    └─────────────────────────────────────────────────────────┘
    │
    ├─ if epi % save_interval == 0:
    │   │
    │   ├─ 保存动作历史
    │   │   └─ pickle.dump(actions, f'actions_{epi+1}.pkl')
    │   │
    │   ├─ 保存观察
    │   │   └─ pickle.dump(obs, f'obs_{epi+1}.pkl')
    │   │
    │   ├─ 保存环境对象
    │   │   └─ pickle.dump(env, f'env_{epi+1}.pkl')
    │   │
    │   ├─ 保存详细日志
    │   │   └─ pickle.dump(env.dense_log, f'dense_log_{epi+1}.pkl')
    │   │
    │   └─ 保存对话历史 (仅 GPT 策略)
    │       └─ pickle.dump(dialog_queue, f'dialog_{epi+1}.pkl')
    │
    └─ 日志输出
        └─ print(f"Episode {epi+1}/{episode_length} completed")
    │
    ▼
[循环结束]

┌─────────────────────────────────────────────────────────────┐
│ 数据导出阶段                                                  │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
[7] 导出模拟数据
    调用: export_simulation_data(env, output_path)
    文件: econagent_simulation/data/export.py
    │
    ├─ 步骤 7.1: 提取 Agent 数据
    │   └─ extract_agent_data(env)
    │       │
    │       ├─ for agent_idx in range(n_agents):
    │       │   ├─ 提取基本信息
    │       │   │   ├─ id = agent_idx
    │       │   │   ├─ name = 随机生成
    │       │   │   ├─ age = 随机 25-65
    │       │   │   ├─ city = 随机城市
    │       │   │   ├─ job = 根据技能分配
    │       │   │   └─ skill = agent.state['skill']
    │       │   │
    │       │   └─ 提取时间序列数据
    │       │       └─ for t in range(num_timesteps):
    │       │           ├─ wealth[t] = dense_log['states'][t][agent_idx]['inventory']['Coin']
    │       │           ├─ income[t] = dense_log['states'][t][agent_idx]['income']['Coin']
    │       │           ├─ consumption[t] = dense_log['states'][t][agent_idx]['consumption']['Coin']
    │       │           ├─ work_action[t] = dense_log['actions'][t][agent_idx][0]
    │       │           └─ consumption_action[t] = dense_log['actions'][t][agent_idx][1]
    │       │
    │       └─ 返回: agents_data = [agent_0, agent_1, ..., agent_99]
    │
    ├─ 步骤 7.2: 提取环境数据
    │   └─ extract_environment_data(env)
    │       │
    │       ├─ price_series = env.world.price[:]
    │       ├─ interest_rate_series = env.world.interest_rate[:]
    │       ├─ avg_wage_series = env.world.avg_wage[:]
    │       └─ tax_revenue_series = [从 dense_log 提取]
    │       │
    │       └─ 返回: environment_data = {
    │           'price': [...],
    │           'interest_rate': [...],
    │           'avg_wage': [...],
    │           'tax_revenue': [...]
    │           }
    │
    ├─ 步骤 7.3: 计算宏观指标
    │   └─ calculate_all_metrics(full_data)
    │       └─ [详见第4节]
    │
    ├─ 步骤 7.4: 组装完整数据
    │   └─ full_data = {
    │       'metadata': {
    │           'num_agents': 100,
    │           'num_timesteps': 240,
    │           'policy_model': 'gpt',
    │           'simulation_date': '2025-01-15'
    │       },
    │       'agents': agents_data,
    │       'environment': environment_data,
    │       'metrics': metrics_data
    │       }
    │
    └─ 步骤 7.5: 导出 JSON
        └─ export_to_json(full_data, output_path)
            └─ 保存为: simulation_data_20250115_143022.json
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ 可视化服务阶段                                                │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
[8] 启动 Flask API
    文件: econagent_simulation/visualization/backend/app.py
    │
    ├─ 路由: GET /api/simulation-data
    │   └─ 加载最新的 JSON 文件
    │       └─ 返回完整模拟数据
    │
    ├─ 路由: GET /api/relationship?type=phillips
    │   └─ 提取失业率 vs 通胀率
    │       └─ 计算线性回归
    │
    ├─ 路由: GET /api/agent/<agent_id>
    │   └─ 返回指定 Agent 的详细数据
    │
    └─ 前端请求数据 → 渲染图表
    │
    ▼
[完成]
```

---

## 3. 核心类与方法映射

### 3.1 核心类分类

#### 类别 A: 核心框架类 (Core - 只读)

| 类名 | 文件位置 | 行数 | 核心方法 | 职责 |
|------|----------|------|----------|------|
| **BaseAgent** | `ai_economist/foundation/base/base_agent.py` | ~200 | `__init__()`, `register_inventory()`, `register_consumption()`, `register_income()` | Agent状态管理基类 |
| **BasicMobileAgent** | `ai_economist/foundation/agents/mobiles.py` | ~100 | `__init__()` (继承BaseAgent) | 普通经济Agent实现 |
| **BasicPlanner** | `ai_economist/foundation/agents/planners.py` | ~80 | `__init__()` (继承BaseAgent) | 社会规划者实现 |
| **BaseEnvironment** | `ai_economist/foundation/base/base_env.py` | ~500 | `reset()`, `step(actions)`, `seed()`, `render()` | 环境基类 (Gym接口) |
| **OneStepEconomy** | `ai_economist/foundation/scenarios/one_step_economy/one_step_economy.py` | ~400 | `reset()`, `step()`, `dense_log()` | 单步经济场景实现 |
| **World** | `ai_economist/foundation/base/world.py` | ~300 | `reset()`, `update()`, `get_state()` | 世界状态管理 |
| **BaseComponent** | `ai_economist/foundation/base/base_component.py` | ~200 | `component_step()`, `generate_masks()`, `generate_observations()` | 组件抽象基类 |
| **SimpleLabor** | `ai_economist/foundation/components/simple_labor.py` | ~250 | `component_step()`, `generate_observations()` | 劳动力市场组件 |
| **PeriodicBracketTax** | `ai_economist/foundation/components/redistribution.py` | ~400 | `component_step()`, `calculate_tax()`, `redistribute()` | 税收与再分配组件 |
| **SimpleConsumption** | `ai_economist/foundation/components/simple_consumption.py` | ~180 | `component_step()`, `update_price()` | 消费市场组件 |
| **SimpleSaving** | `ai_economist/foundation/components/simple_saving.py` | ~120 | `component_step()`, `calculate_interest()` | 储蓄与利息组件 |

#### 类别 B: 业务扩展类 (新生成/可修改)

| 类名 | 文件位置 | 行数 | 核心方法 | 职责 |
|------|----------|------|----------|------|
| **MacroMetricsCalculator** | `econagent_simulation/data/metrics.py` | 255 | `calculate_unemployment()`, `calculate_inflation()`, `calculate_gdp_growth()` | 宏观指标计算 |
| **DataExporter** | `econagent_simulation/data/export.py` | 324 | `extract_agent_data()`, `extract_environment_data()`, `export_to_json()` | 数据提取与导出 |
| **FlaskAPI** (app对象) | `econagent_simulation/visualization/backend/app.py` | 347 | 路由函数: `simulation_data()`, `get_relationship()`, `get_agent()` | Web API服务 |

### 3.2 关键流程节点与调用映射

```
执行阶段                    调用的类                     核心方法                        类型
─────────────────────────────────────────────────────────────────────────────────────
环境创建                    OneStepEconomy              __init__()                     Core
                           BasicMobileAgent (×100)      __init__()                     Core
                           BasicPlanner (×1)            __init__()                     Core
                           SimpleLabor                  __init__()                     Core
                           PeriodicBracketTax           __init__()                     Core
                           SimpleConsumption            __init__()                     Core
                           SimpleSaving                 __init__()                     Core

环境重置                    OneStepEconomy              reset()                        Core
                           World                        reset()                        Core
                           BaseComponent (×4)           additional_reset_steps()       Core

Agent决策 (GPT)            simulate.py                  gpt_actions()                  新增
                           simulate_utils.py            get_multiple_completion()      新增
                           simulate.py                  action_check()                 新增

Agent决策 (复合)           simulate.py                  complex_actions()              新增
                           simulate.py                  work_income_wealth()           新增
                           simulate.py                  consumption_fun()              新增

环境执行                    OneStepEconomy              step()                         Core
                           SimpleLabor                  component_step()               Core
                           PeriodicBracketTax           component_step()               Core
                           SimpleConsumption            component_step()               Core
                           SimpleSaving                 component_step()               Core
                           BaseComponent (×4)           generate_observations()        Core

数据导出                    DataExporter                export_simulation_data()       新增
                           DataExporter                extract_agent_data()           新增
                           DataExporter                extract_environment_data()     新增

指标计算                    MacroMetricsCalculator      calculate_all_metrics()        新增
                           MacroMetricsCalculator      calculate_unemployment()       新增
                           MacroMetricsCalculator      calculate_inflation()          新增
                           MacroMetricsCalculator      calculate_gdp_growth()         新增

API服务                     FlaskAPI                    simulation_data()              新增
                           FlaskAPI                    get_relationship()             新增
                           FlaskAPI                    load_simulation_data()         新增
```

---

## 4. 功能与指标计算

### 4.1 经济组件功能详解

#### 4.1.1 劳动力市场 (SimpleLabor)

**文件**: `ai_economist/foundation/components/simple_labor.py`

**核心逻辑**:
```python
def component_step(self):
    """
    执行劳动力市场逻辑
    """
    for agent in self.world.agents:
        # 获取Agent的工作决策 (0=不工作, 1=工作)
        work_action = agent.get_component_action(self.name)

        if work_action == 1:
            # Agent选择工作
            hours_worked = self.num_labor_hours  # 默认168小时/月
            productivity = agent.state['skill']   # 技能水平 [0.5, 2.0]

            # 计算劳动收入
            labor_income = hours_worked * productivity

            # 增加Agent财富
            agent.inventory['Coin'] += labor_income

            # 记录收入
            agent.income['Coin'] = labor_income
        else:
            # Agent失业
            agent.income['Coin'] = 0.0

    # 更新世界平均工资
    total_income = sum(agent.income.get('Coin', 0) for agent in self.world.agents)
    employed_count = sum(1 for agent in self.world.agents if agent.income.get('Coin', 0) > 0)

    if employed_count > 0:
        self.world.avg_wage = total_income / employed_count
    else:
        self.world.avg_wage = 0.0
```

**关键参数**:
- `num_labor_hours`: 工作小时数 (默认168小时/月)
- `pareto_param`: 技能分布的帕累托参数 (默认8.0)

**计算公式**:
```
劳动收入 = 工作小时数 × 技能水平
技能水平 ~ Pareto(α=8.0) → 范围约 [0.5, 2.0]
```

#### 4.1.2 税收系统 (PeriodicBracketTax)

**文件**: `ai_economist/foundation/components/redistribution.py`

**核心逻辑**:
```python
def component_step(self):
    """
    执行税收和再分配
    """
    total_tax_revenue = 0.0

    # 第一阶段: 征税
    for agent in self.world.agents:
        income = agent.income.get('Coin', 0.0)

        # 使用美国联邦税级距计算累进税
        tax_owed = self.calculate_progressive_tax(income)

        # 扣除税款
        agent.inventory['Coin'] -= tax_owed

        # 记录税款
        agent.state['tax_paid'] = tax_owed
        total_tax_revenue += tax_owed

    # 第二阶段: 再分配 (均分给所有Agent)
    lump_sum = total_tax_revenue / len(self.world.agents)

    for agent in self.world.agents:
        agent.inventory['Coin'] += lump_sum
        agent.state['lump_sum_received'] = lump_sum

    # 记录总税收
    self.world.total_tax_revenue = total_tax_revenue

def calculate_progressive_tax(self, income):
    """
    计算累进税 (美国联邦税表 2018)
    """
    # 税级距 (年收入, 已缩放到月度)
    brackets = [0, 9525, 38700, 82500, 157500, 200000, 500000]
    rates = [0.10, 0.12, 0.22, 0.24, 0.32, 0.35, 0.37]

    tax = 0.0
    for i in range(len(brackets) - 1):
        if income > brackets[i]:
            taxable_in_bracket = min(income, brackets[i+1]) - brackets[i]
            tax += taxable_in_bracket * rates[i]
        else:
            break

    # 处理最高档
    if income > brackets[-1]:
        tax += (income - brackets[-1]) * rates[-1]

    return tax
```

**税率表** (美国联邦税 2018, 单身申报):

| 收入范围 | 边际税率 |
|---------|---------|
| $0 - $9,525 | 10% |
| $9,525 - $38,700 | 12% |
| $38,700 - $82,500 | 22% |
| $82,500 - $157,500 | 24% |
| $157,500 - $200,000 | 32% |
| $200,000 - $500,000 | 35% |
| $500,000+ | 37% |

**计算示例**:
```
假设Agent月收入 = $5000

税款计算:
- 前 $9525: $9525 × 0.10 = $952.50
- 但月收入只有 $5000, 所以:
  税款 = $5000 × 0.10 = $500

税后收入 = $5000 - $500 + 再分配 = $4500 + lump_sum
```

#### 4.1.3 消费市场 (SimpleConsumption)

**文件**: `ai_economist/foundation/components/simple_consumption.py`

**核心逻辑**:
```python
def component_step(self):
    """
    执行消费和价格更新
    """
    total_demand = 0.0

    # 第一阶段: Agent消费
    for agent in self.world.agents:
        # 获取消费决策 (0-50, 代表消费率 0-100%)
        consumption_action = agent.get_component_action(self.name)
        consumption_rate = consumption_action * self.consumption_rate_step  # 0.02

        # 计算消费金额
        wealth = agent.inventory['Coin']
        consumption_amount = wealth * consumption_rate

        # 当前价格
        price = self.world.price[-1]

        # 实际消费商品数量
        real_consumption = consumption_amount / price

        # 扣除财富
        agent.inventory['Coin'] -= consumption_amount

        # 记录消费
        agent.consumption['Coin'] = real_consumption

        total_demand += real_consumption

    # 第二阶段: 更新价格 (简化的供需模型)
    # 假设供给固定为 S
    supply = self.fixed_supply  # 例如 10000单位

    # 价格调整
    old_price = self.world.price[-1]

    # 如果需求 > 供给, 价格上涨; 反之下降
    price_change_rate = 0.01 * (total_demand - supply) / supply
    new_price = old_price * (1 + price_change_rate)

    # 限制价格范围
    new_price = max(0.5, min(2.0, new_price))

    # 更新价格
    self.world.price.append(new_price)
```

**关键参数**:
- `consumption_rate_step`: 消费率步长 (默认 0.02)
- `fixed_supply`: 固定商品供给量

**计算公式**:
```
消费金额 = 财富 × 消费率
消费率 = 消费动作 × 0.02  (动作范围 0-50, 消费率 0-100%)
实际消费 = 消费金额 / 价格

价格调整:
Δprice = old_price × 0.01 × (需求 - 供给) / 供给
new_price = old_price + Δprice
```

#### 4.1.4 储蓄系统 (SimpleSaving)

**文件**: `ai_economist/foundation/components/simple_saving.py`

**核心逻辑**:
```python
def component_step(self):
    """
    执行储蓄利息计算
    """
    current_interest_rate = self.world.interest_rate[-1]  # 例如 0.05 (5%)

    for agent in self.world.agents:
        # 当前财富 (即储蓄)
        wealth = agent.inventory['Coin']

        # 计算利息收入 (月度)
        interest_income = wealth * (current_interest_rate / 12)

        # 增加财富
        agent.inventory['Coin'] += interest_income

        # 记录利息收入
        agent.income['interest'] = interest_income

    # 更新利率 (简化模型: 基于通胀和失业率)
    # 这里可以实现泰勒规则等货币政策
    new_interest_rate = self.calculate_new_interest_rate()
    self.world.interest_rate.append(new_interest_rate)

def calculate_new_interest_rate(self):
    """
    使用简化的泰勒规则
    """
    # 获取通胀率和失业率
    inflation_rate = self.get_inflation_rate()
    unemployment_rate = self.get_unemployment_rate()

    # 泰勒规则: r = r* + 1.5×(π - π*) - 0.5×(u - u*)
    # r*: 自然利率 (2%)
    # π*: 目标通胀率 (2%)
    # u*: 自然失业率 (5%)

    natural_rate = 0.02
    target_inflation = 0.02
    natural_unemployment = 0.05

    new_rate = (natural_rate +
                1.5 * (inflation_rate - target_inflation) -
                0.5 * (unemployment_rate - natural_unemployment))

    # 限制利率范围 [0%, 10%]
    new_rate = max(0.0, min(0.10, new_rate))

    return new_rate
```

**计算公式**:
```
月度利息收入 = 财富 × (年利率 / 12)

泰勒规则:
r_t = r* + 1.5×(π_t - π*) - 0.5×(u_t - u*)

其中:
- r*: 自然利率 (2%)
- π_t: 当前通胀率
- π*: 目标通胀率 (2%)
- u_t: 当前失业率
- u*: 自然失业率 (5%)
```

### 4.2 宏观指标计算详解

**文件**: `econagent_simulation/data/metrics.py:24-163`

#### 4.2.1 失业率 (Unemployment Rate)

```python
def calculate_unemployment(agents_data: list, timestep: int) -> float:
    """
    计算指定时间步的失业率

    参数:
        agents_data: Agent数据列表
        timestep: 时间步索引

    返回:
        失业率 (百分比, 0-100)
    """
    total_agents = len(agents_data)
    unemployed_count = 0

    for agent in agents_data:
        # 从时间序列中提取工作决策
        work_action = agent['timeseries']['work_action'][timestep]

        # work_action = 0 表示失业
        if work_action == 0:
            unemployed_count += 1

    # 计算失业率
    unemployment_rate = (unemployed_count / total_agents) * 100

    return round(unemployment_rate, 2)
```

**计算公式**:
```
失业率 = (失业Agent数 / 总Agent数) × 100%

失业定义: work_action = 0
```

**示例**:
```
时间步 t=10:
- 总Agent数: 100
- work_action=0 的Agent数: 15
- 失业率 = (15 / 100) × 100% = 15.0%
```

#### 4.2.2 通胀率 (Inflation Rate)

```python
def calculate_inflation(environment_data: dict, timestep: int) -> float:
    """
    计算指定时间步的通胀率 (月度同比)

    参数:
        environment_data: 环境数据字典
        timestep: 时间步索引

    返回:
        通胀率 (百分比, -100 到 +∞)
    """
    price_series = environment_data['price']

    # 第一个时间步没有通胀 (无参考点)
    if timestep == 0:
        return 0.0

    # 当前价格
    current_price = price_series[timestep]

    # 上期价格
    previous_price = price_series[timestep - 1]

    # 计算通胀率
    if previous_price > 0:
        inflation_rate = ((current_price - previous_price) / previous_price) * 100
    else:
        inflation_rate = 0.0

    return round(inflation_rate, 2)
```

**计算公式**:
```
通胀率_t = ((价格_t - 价格_{t-1}) / 价格_{t-1}) × 100%
```

**示例**:
```
时间步 t=10:
- 价格_9 = 1.05
- 价格_10 = 1.08
- 通胀率 = ((1.08 - 1.05) / 1.05) × 100% = 2.86%
```

#### 4.2.3 GDP增长率 (GDP Growth Rate)

```python
def calculate_gdp_growth(agents_data: list, timestep: int) -> float:
    """
    计算指定时间步的GDP增长率 (用总收入代理GDP)

    参数:
        agents_data: Agent数据列表
        timestep: 时间步索引

    返回:
        GDP增长率 (百分比, -100 到 +∞)
    """
    # 第一个时间步没有增长率
    if timestep == 0:
        return 0.0

    # 计算当前时间步的总收入 (代理GDP)
    current_gdp = sum(
        agent['timeseries']['income'][timestep]
        for agent in agents_data
    )

    # 计算上一时间步的总收入
    previous_gdp = sum(
        agent['timeseries']['income'][timestep - 1]
        for agent in agents_data
    )

    # 计算增长率
    if previous_gdp > 0:
        gdp_growth = ((current_gdp - previous_gdp) / previous_gdp) * 100
    else:
        gdp_growth = 0.0

    return round(gdp_growth, 2)
```

**计算公式**:
```
GDP_t = Σ(所有Agent的收入_t)
GDP增长率_t = ((GDP_t - GDP_{t-1}) / GDP_{t-1}) × 100%
```

**示例**:
```
时间步 t=10:
- GDP_9 = $450,000 (100个Agent的总收入)
- GDP_10 = $468,000
- GDP增长率 = ((468000 - 450000) / 450000) × 100% = 4.0%
```

#### 4.2.4 基尼系数 (Gini Coefficient)

```python
def calculate_gini(agents_data: list, timestep: int) -> float:
    """
    计算指定时间步的基尼系数 (财富不平等度)

    参数:
        agents_data: Agent数据列表
        timestep: 时间步索引

    返回:
        基尼系数 (0-1, 0=完全平等, 1=完全不平等)
    """
    # 提取所有Agent的财富
    wealth_list = [
        agent['timeseries']['wealth'][timestep]
        for agent in agents_data
    ]

    # 排序
    wealth_sorted = sorted(wealth_list)
    n = len(wealth_sorted)

    # 计算基尼系数
    # 公式: G = (2 * Σ(i * x_i)) / (n * Σ(x_i)) - (n+1)/n

    cumulative_wealth = 0.0
    weighted_sum = 0.0

    for i, wealth in enumerate(wealth_sorted, start=1):
        cumulative_wealth += wealth
        weighted_sum += i * wealth

    if cumulative_wealth > 0:
        gini = (2 * weighted_sum) / (n * cumulative_wealth) - (n + 1) / n
    else:
        gini = 0.0

    return round(gini, 3)
```

**计算公式**:
```
基尼系数 G = (2 × Σ(i × x_i)) / (n × Σ(x_i)) - (n+1)/n

其中:
- x_i: 第i个Agent的财富 (已排序)
- n: Agent总数
- i: 排名 (1到n)
```

**解释**:
- G = 0: 完全平等 (所有人财富相同)
- G = 1: 完全不平等 (一个人拥有所有财富)
- G ∈ [0.3, 0.4]: 相对平等
- G > 0.5: 高度不平等

#### 4.2.5 总财富 (Total Wealth)

```python
def calculate_total_wealth(agents_data: list, timestep: int) -> float:
    """
    计算指定时间步的总财富
    """
    total_wealth = sum(
        agent['timeseries']['wealth'][timestep]
        for agent in agents_data
    )

    return round(total_wealth, 2)
```

#### 4.2.6 平均财富 (Average Wealth)

```python
def calculate_average_wealth(agents_data: list, timestep: int) -> float:
    """
    计算指定时间步的平均财富
    """
    total_wealth = calculate_total_wealth(agents_data, timestep)
    avg_wealth = total_wealth / len(agents_data)

    return round(avg_wealth, 2)
```

### 4.3 经济关系计算

#### 4.3.1 菲利普斯曲线 (Phillips Curve)

**文件**: `econagent_simulation/visualization/backend/app.py:240-270`

```python
def calculate_phillips_curve(metrics_data: list) -> dict:
    """
    计算失业率与通胀率的关系 (菲利普斯曲线)

    返回:
        {
            'unemployment': [5.2, 6.1, 4.8, ...],
            'inflation': [2.1, 1.8, 2.5, ...],
            'regression': {
                'slope': -0.43,      # 斜率
                'intercept': 4.5,    # 截距
                'r_squared': 0.65    # 拟合度
            }
        }
    """
    unemployment = [m['unemployment_rate'] for m in metrics_data]
    inflation = [m['inflation_rate'] for m in metrics_data]

    # 线性回归: inflation = a * unemployment + b
    from scipy.stats import linregress

    slope, intercept, r_value, p_value, std_err = linregress(unemployment, inflation)

    return {
        'unemployment': unemployment,
        'inflation': inflation,
        'regression': {
            'slope': round(slope, 3),
            'intercept': round(intercept, 3),
            'r_squared': round(r_value**2, 3)
        }
    }
```

**理论背景**:
```
菲利普斯曲线: π = -α × u + β

其中:
- π: 通胀率
- u: 失业率
- α: 负相关系数 (理论上 α > 0)
- β: 截距

经济含义:
- 失业率高 → 需求不足 → 通胀率低
- 失业率低 → 需求旺盛 → 通胀率高
```

#### 4.3.2 奥肯定律 (Okun's Law)

```python
def calculate_okun_law(metrics_data: list) -> dict:
    """
    计算失业率与GDP增长率的关系 (奥肯定律)

    返回:
        {
            'unemployment': [5.2, 6.1, 4.8, ...],
            'gdp_growth': [3.2, 2.1, 4.5, ...],
            'regression': {
                'slope': -2.1,       # 斜率 (奥肯系数)
                'intercept': 8.5,
                'r_squared': 0.72
            }
        }
    """
    unemployment = [m['unemployment_rate'] for m in metrics_data]
    gdp_growth = [m['gdp_growth_rate'] for m in metrics_data]

    from scipy.stats import linregress

    slope, intercept, r_value, p_value, std_err = linregress(unemployment, gdp_growth)

    return {
        'unemployment': unemployment,
        'gdp_growth': gdp_growth,
        'regression': {
            'slope': round(slope, 3),
            'intercept': round(intercept, 3),
            'r_squared': round(r_value**2, 3)
        }
    }
```

**理论背景**:
```
奥肯定律: ΔY = α - β × Δu

其中:
- ΔY: GDP增长率
- Δu: 失业率变化
- β: 奥肯系数 (经验值约为2-3)

经济含义:
- 失业率上升1% → GDP增长率下降约2-3%
```

---

## 5. Agent命令解释与处理

### 5.1 GPT策略详解

#### 5.1.1 提示词构建

**文件**: `econagent_core/simulate.py:23-146`

**步骤1: Agent观察提取**

```python
# 为每个Agent构建观察提示
for agent_idx in range(env.num_agents):
    agent = env.get_agent(str(agent_idx))

    # 提取Agent状态
    skill = agent.state['skill']                      # 例如: 1.25
    wealth = agent.inventory['Coin']                  # 例如: 15230.45
    consumption = agent.consumption.get('Coin', 0)    # 例如: 1200.00

    # 提取环境状态
    interest_rate = env.world.interest_rate[-1]       # 例如: 0.05
    price = env.world.price[-1]                       # 例如: 1.08

    # 提取税收信息
    tax_paid = obs['p'][f'p{agent_idx}']['PeriodicBracketTax-tax_paid']      # 例如: 520.00
    lump_sum = obs['p'][f'p{agent_idx}']['PeriodicBracketTax-lump_sum']      # 例如: 350.00

    # 计算可支配收入
    last_income = agent.income.get('Coin', 0)
    disposable_income = last_income - tax_paid + lump_sum
```

**步骤2: 生成自然语言提示**

```python
# 生成个性化角色信息
name = random.choice(['Alice', 'Bob', 'Carol', 'David', 'Eve', ...])
age = random.randint(25, 65)
city = random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', ...])
current_time = f"Month {env.world.timestep + 1}, Year {(env.world.timestep // 12) + 1}"

# 根据技能分配职业
if skill < 0.8:
    job = random.choice(['Cashier', 'Waiter', 'Cleaner'])
elif skill < 1.2:
    job = random.choice(['Teacher', 'Nurse', 'Accountant'])
else:
    job = random.choice(['Engineer', 'Doctor', 'Lawyer'])

# 构建完整提示
problem_prompt = f"""
You are {name}, a {age}-year-old {job} living in {city}.
It is currently {current_time}.

**Your Current Situation:**
- Skill level: {skill:.2f} (determines your earning potential)
- Current wealth: ${wealth:.2f}
- Last month's income: ${last_income:.2f}
- Tax paid last month: ${tax_paid:.2f}
- Government transfer received: ${lump_sum:.2f}
- Disposable income: ${disposable_income:.2f}

**Economic Environment:**
- Current interest rate: {interest_rate*100:.2f}% per year
- Current price level: {price:.2f} (base = 1.00)
- Inflation rate: {inflation_rate:.2f}%

**Decision Time:**
This month, you need to decide:
1. **Work**: Will you work this month? (0 = no, 1 = yes)
   - If you work, you will earn approximately ${skill * 168:.2f}
   - If you don't work, you will have more leisure time but no income

2. **Consumption**: What fraction of your wealth will you spend on consumption? (0.0 to 1.0)
   - Higher consumption improves your current well-being
   - Lower consumption preserves wealth for the future
   - Consider the current price level when deciding

**Your Response:**
Please respond in JSON format with your decisions:
{{"work": <0 or 1>, "consumption": <0.0 to 1.0>}}

Example: {{"work": 1, "consumption": 0.15}}

Think about:
- Do you need income this month, or can you afford to rest?
- How much should you consume vs. save for the future?
- How does the current economic environment affect your decisions?
"""

# 添加到对话历史
dialog_queue[agent_idx].append({
    'role': 'user',
    'content': problem_prompt
})
```

#### 5.1.2 GPT API调用

**文件**: `econagent_core/simulate_utils.py`

```python
def get_multiple_completion(
    dialogs: list,
    model: str = "gpt-4",
    temperature: float = 0.7,
    max_tokens: int = 150,
    n: int = 1
) -> tuple[list, float]:
    """
    批量调用 GPT API

    参数:
        dialogs: 对话历史列表, 每个元素是一个对话
                 例如: [[{'role': 'user', 'content': '...'}, ...], ...]
        model: GPT模型名称
        temperature: 温度参数 (0-2, 越高越随机)
        max_tokens: 最大生成token数
        n: 每个请求生成的响应数

    返回:
        (responses, total_cost)
        responses: 响应列表, 长度与dialogs相同
        total_cost: 总费用 (美元)
    """
    import openai
    import asyncio

    # 设置 API key
    openai.api_key = os.getenv('OPENAI_API_KEY')

    responses = []
    total_cost = 0.0

    # 并发调用 (提高速度)
    async def call_api(dialog):
        response = await openai.ChatCompletion.acreate(
            model=model,
            messages=dialog,
            temperature=temperature,
            max_tokens=max_tokens,
            n=n
        )

        # 提取响应内容
        content = response['choices'][0]['message']['content']

        # 计算费用
        prompt_tokens = response['usage']['prompt_tokens']
        completion_tokens = response['usage']['completion_tokens']

        # GPT-4 定价 (示例)
        cost = (prompt_tokens * 0.00003 + completion_tokens * 0.00006)

        return content, cost

    # 并发执行
    async def run_all():
        tasks = [call_api(dialog) for dialog in dialogs]
        results = await asyncio.gather(*tasks)
        return results

    results = asyncio.run(run_all())

    for content, cost in results:
        responses.append(content)
        total_cost += cost

    return responses, total_cost
```

#### 5.1.3 响应解析与验证

```python
# 步骤3: 解析 GPT 响应
actions = {}
gpt_error_count = 0

for idx in range(env.num_agents):
    content = results[idx]

    try:
        # 示例响应: "{'work': 1, 'consumption': 0.15}"
        # 或: '{"work": 0, "consumption": 0.25}'

        # 提取 JSON
        import re
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            json_str = json_match.group()
            action_dict = eval(json_str)  # 或使用 json.loads()

            work_decision = action_dict['work']
            consumption_decision = action_dict['consumption']

            # 验证范围
            if not (0 <= work_decision <= 1):
                raise ValueError("work out of range")
            if not (0 <= consumption_decision <= 1):
                raise ValueError("consumption out of range")

            extracted_actions = [work_decision, consumption_decision]
        else:
            raise ValueError("No JSON found in response")

    except Exception as e:
        # 解析失败, 使用默认值
        print(f"Agent {idx} GPT error: {e}")
        extracted_actions = [1, 0.5]  # 默认: 工作, 中等消费
        gpt_error_count += 1

    # 二值化工作决策
    # 如果 GPT 返回 0.8, 则有 80% 概率工作
    work_action = int(np.random.uniform() <= extracted_actions[0])

    # 转换消费为环境动作索引
    # 消费率 ∈ [0, 1] → 动作索引 ∈ [0, 50]
    consumption_rate = extracted_actions[1]
    consumption_action = consumption_rate / 0.02  # 0.02 是步长
    consumption_action = int(np.clip(consumption_action, 0, 50))

    # 组装动作
    actions[str(idx)] = [work_action, consumption_action]

    # 保存 GPT 响应到对话历史
    dialog_queue[idx].append({
        'role': 'assistant',
        'content': content
    })

# 日志
print(f"GPT errors: {gpt_error_count}/{env.num_agents}")
print(f"Total cost: ${total_cost:.4f}")
```

#### 5.1.4 季度反思机制

```python
# 每3个月 (1个季度) 进行反思
if (env.world.timestep + 1) % 3 == 0:
    # 计算季度统计
    quarter_inflation = np.mean(env.world.price[-3:]) - env.world.price[-4]
    quarter_unemployment = calculate_unemployment_for_quarter()

    reflection_prompt = f"""
**Quarterly Economic Review**

The past quarter (Months {env.world.timestep-2} to {env.world.timestep+1}) has concluded.

**Macroeconomic Indicators:**
- Average inflation: {quarter_inflation:.2f}%
- Average unemployment: {quarter_unemployment:.2f}%
- Interest rate: {env.world.interest_rate[-1]*100:.2f}%

**Your Personal Performance:**
- Wealth change: ${agent.inventory['Coin'] - wealth_3_months_ago:.2f}
- Average income: ${np.mean(income_last_3_months):.2f}
- Total consumption: ${np.sum(consumption_last_3_months):.2f}

**Reflection Questions:**
1. How did the economic environment affect your decisions?
2. Were you satisfied with your work-consumption balance?
3. What will you change in the next quarter?

Please provide a brief reflection (2-3 sentences) and any adjustments to your strategy.
"""

    # 调用 GPT 进行反思
    reflection_response, cost = get_single_completion(
        dialog_queue[idx] + [{'role': 'user', 'content': reflection_prompt}]
    )

    # 保存反思
    dialog4ref_queue[idx].append({
        'timestep': env.world.timestep,
        'reflection': reflection_response
    })

    total_cost += cost
```

### 5.2 复合策略详解

**文件**: `econagent_core/simulate.py:148-188`

复合策略基于经济学理论,使用数学函数而非LLM。

#### 5.2.1 工作决策函数

```python
def work_income_wealth(
    price: float,
    wealth: float,
    max_income: float,
    last_income: float,
    expected_income: float,
    interest_rate: float,
    beta: float = 0.1,
    gamma: float = 0.1
) -> float:
    """
    计算工作意愿 (概率)

    基于效用理论:
    U(work) = log(income + interest) - γ × work_disutility
    U(not_work) = log(interest) + leisure_value

    参数:
        price: 当前价格
        wealth: 当前财富
        max_income: 最大劳动收入 (技能 × 小时数)
        last_income: 上期收入
        expected_income: 期望收入
        interest_rate: 利率
        beta: 价格敏感度
        gamma: 工作厌恶系数

    返回:
        工作概率 ∈ [0, 1]
    """
    # 实际收入 (考虑价格)
    real_max_income = max_income / price

    # 工作效用
    if wealth > 0:
        interest_income = wealth * interest_rate / 12
        utility_work = np.log(real_max_income + interest_income + 1) - gamma
    else:
        utility_work = np.log(real_max_income + 1) - gamma

    # 不工作效用
    if wealth > 0:
        interest_income = wealth * interest_rate / 12
        utility_not_work = np.log(interest_income + 1) + 1.0  # 闲暇价值
    else:
        utility_not_work = 0.0

    # Sigmoid 函数转换为概率
    utility_diff = utility_work - utility_not_work
    work_probability = 1 / (1 + np.exp(-utility_diff))

    # 调整: 如果财富很低, 强制提高工作概率
    if wealth < expected_income * 2:
        work_probability = min(work_probability + 0.3, 1.0)

    return np.clip(work_probability, 0.0, 1.0)
```

**经济学原理**:
```
效用函数 (CRRA):
U(c, l) = log(c) - γ × (1-l)²

其中:
- c: 消费
- l: 闲暇时间 (1 - 工作时间)
- γ: 闲暇偏好参数

Agent权衡:
- 工作 → 获得收入 → 更高消费
- 不工作 → 获得闲暇 → 效用提升

决策规则:
如果 U(work) > U(not_work), 则工作
```

#### 5.2.2 消费决策函数

```python
def consumption_fun(
    price: float,
    wealth: float,
    current_income: float,
    last_income: float,
    interest_rate: float,
    h: float = 1.0
) -> float:
    """
    计算消费水平 (基于消费平滑理论)

    参数:
        price: 当前价格
        wealth: 当前财富
        current_income: 当前收入
        last_income: 上期收入
        interest_rate: 利率
        h: 消费平滑参数

    返回:
        消费率 ∈ [0, 1]
    """
    # 生命周期假设剩余期数 (例如: 假设Agent还有20年=240个月)
    remaining_periods = 240

    # 永久收入 (permanent income)
    permanent_income = (current_income + last_income) / 2

    # 人力资本现值 (present value of human capital)
    r_monthly = interest_rate / 12
    if r_monthly > 0:
        human_capital = permanent_income * (1 - (1 + r_monthly)**(-remaining_periods)) / r_monthly
    else:
        human_capital = permanent_income * remaining_periods

    # 总财富 = 金融财富 + 人力资本
    total_wealth = wealth + human_capital

    # 消费平滑: 每期消费固定比例的总财富
    # 消费 = total_wealth / remaining_periods
    optimal_consumption = total_wealth / remaining_periods

    # 转换为消费率
    if wealth > 0:
        consumption_rate = optimal_consumption / wealth

        # 限制范围 [5%, 50%]
        consumption_rate = np.clip(consumption_rate, 0.05, 0.50)
    else:
        consumption_rate = 0.10  # 默认

    # 价格调整
    # 如果价格高, 减少消费; 如果价格低, 增加消费
    price_adjustment = 1.0 / price
    consumption_rate *= price_adjustment

    # 再次限制
    consumption_rate = np.clip(consumption_rate, 0.0, 1.0)

    return consumption_rate
```

**经济学原理**:
```
消费平滑理论 (Consumption Smoothing):
- Agent希望在生命周期内保持稳定的消费水平
- 不会因为暂时的收入波动而大幅改变消费

永久收入假说 (Permanent Income Hypothesis):
C_t = α × (W_t + H_t)

其中:
- C_t: 第t期消费
- W_t: 金融财富
- H_t: 人力资本现值
- α: 消费倾向 (通常 ≈ 1/剩余寿命)

人力资本现值:
H = Σ_{s=1}^{T} Y_s / (1+r)^s

简化为:
H = Y × (1 - (1+r)^{-T}) / r

其中:
- Y: 永久收入
- r: 利率
- T: 剩余期数
```

#### 5.2.3 复合策略主函数

```python
def complex_actions(
    env,
    obs,
    beta: float = 0.1,
    gamma: float = 0.1,
    h: float = 1.0
) -> dict:
    """
    生成所有Agent的动作 (复合策略)

    参数:
        env: 环境对象
        obs: 观察
        beta: 价格敏感度
        gamma: 工作厌恶系数
        h: 消费平滑参数

    返回:
        actions: {agent_id: [work_action, consumption_action], ...}
    """
    actions = {}

    for idx in range(env.num_agents):
        agent = env.get_agent(str(idx))

        # 提取状态
        skill = agent.state['skill']
        wealth = agent.inventory['Coin']
        last_income = agent.income.get('Coin', 0)

        # 提取环境
        price = env.world.price[-1]
        interest_rate = env.world.interest_rate[-1]

        # 计算最大收入
        max_income = skill * env._components_dict['SimpleLabor'].num_labor_hours

        # 期望收入 (基于技能的平均收入)
        expected_income = env.world.avg_wage if hasattr(env.world, 'avg_wage') else max_income

        # 工作决策
        work_probability = work_income_wealth(
            price=price,
            wealth=wealth,
            max_income=max_income,
            last_income=last_income,
            expected_income=expected_income,
            interest_rate=interest_rate,
            beta=beta,
            gamma=gamma
        )

        # 随机采样
        work_action = int(np.random.uniform() <= work_probability)

        # 消费决策
        # 如果决定工作, 使用预期收入; 否则使用当前财富
        if work_action == 1:
            current_income = max_income
        else:
            current_income = 0.0

        consumption_rate = consumption_fun(
            price=price,
            wealth=wealth,
            current_income=current_income,
            last_income=last_income,
            interest_rate=interest_rate,
            h=h
        )

        # 转换为动作索引
        consumption_action = int(consumption_rate / 0.02)
        consumption_action = np.clip(consumption_action, 0, 50)

        actions[str(idx)] = [work_action, consumption_action]

    return actions
```

### 5.3 策略对比

| 维度 | GPT策略 | 复合策略 |
|------|---------|----------|
| **决策机制** | 基于LLM的自然语言理解 | 基于经济学函数的数学计算 |
| **输入** | 自然语言提示词 | 数值型状态变量 |
| **输出** | JSON格式的动作 | 概率/比率 |
| **优点** | 灵活、可解释、考虑宏观环境 | 快速、稳定、理论基础强 |
| **缺点** | 慢、昂贵、可能出错 | 缺乏灵活性、难以应对异常 |
| **适用场景** | 研究Agent行为、探索性分析 | 大规模模拟、基准测试 |
| **成本** | ~$0.01-0.05 每Agent每步 | 几乎为0 |
| **速度** | ~2-5秒 每步 (100个Agent) | <0.1秒 每步 |

---

## 6. 数据流转与导出

### 6.1 数据收集机制

**dense_log结构**:

```python
env.dense_log = {
    'states': {
        0: {  # 时间步0
            '0': {  # Agent 0
                'inventory': {'Coin': 10000.0},
                'state': {
                    'skill': 1.25,
                    'loc': [0, 0],
                    'tax_paid': 0.0,
                    'lump_sum_received': 0.0
                },
                'income': {'Coin': 0.0},
                'consumption': {'Coin': 0.0},
                'endogenous': {}
            },
            '1': {...},  # Agent 1
            ...
            'p': {  # Planner
                'inventory': {},
                'state': {},
                ...
            }
        },
        1: {...},  # 时间步1
        ...
    },
    'actions': {
        0: {
            '0': [1, 25],  # Agent 0: work=1, consumption_action=25
            '1': [0, 10],
            ...
        },
        1: {...},
        ...
    },
    'rewards': {
        0: {'0': 0.52, '1': -0.13, ...},
        1: {...},
        ...
    }
}
```

### 6.2 导出流程

**文件**: `econagent_simulation/data/export.py:205-287`

```python
def export_simulation_data(env, output_path=None):
    """
    导出完整模拟数据到JSON

    参数:
        env: 环境对象
        output_path: 输出路径 (可选)

    返回:
        导出文件路径
    """
    # 生成输出路径
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = "econagent_simulation/data/exports"
        os.makedirs(output_dir, exist_ok=True)
        output_path = f"{output_dir}/simulation_data_{timestamp}.json"

    # 提取数据
    print("Extracting agent data...")
    agents_data = extract_agent_data(env)

    print("Extracting environment data...")
    environment_data = extract_environment_data(env)

    # 计算指标
    print("Calculating metrics...")
    full_data = {
        'metadata': {
            'num_agents': env.num_agents,
            'num_timesteps': env.world.timestep,
            'policy_model': getattr(env, 'policy_model', 'unknown'),
            'simulation_date': datetime.now().isoformat(),
            'scenario': env.scenario_name
        },
        'agents': agents_data,
        'environment': environment_data
    }

    metrics_data = calculate_all_metrics(full_data)
    full_data['metrics'] = metrics_data

    # 导出JSON
    print(f"Exporting to {output_path}...")
    export_to_json(full_data, output_path)

    print(f"✓ Export complete: {output_path}")
    print(f"  - Agents: {len(agents_data)}")
    print(f"  - Timesteps: {env.world.timestep}")
    print(f"  - File size: {os.path.getsize(output_path) / 1024 / 1024:.2f} MB")

    return output_path
```

### 6.3 JSON数据格式

```json
{
  "metadata": {
    "num_agents": 100,
    "num_timesteps": 240,
    "policy_model": "gpt",
    "simulation_date": "2025-01-15T14:30:22",
    "scenario": "one-step-economy"
  },
  "agents": [
    {
      "id": 0,
      "name": "Alice",
      "age": 32,
      "city": "New York",
      "job": "Engineer",
      "skill": 1.45,
      "timeseries": {
        "wealth": [10000.0, 10520.5, 11025.3, ...],
        "income": [0.0, 243.6, 243.6, ...],
        "consumption": [0.0, 150.2, 175.8, ...],
        "work_action": [0, 1, 1, 0, 1, ...],
        "consumption_action": [0, 25, 30, 15, ...]
      }
    },
    ...
  ],
  "environment": {
    "price": [1.0, 1.02, 1.05, 1.03, ...],
    "interest_rate": [0.05, 0.05, 0.051, ...],
    "avg_wage": [0.0, 210.5, 215.3, ...],
    "tax_revenue": [0.0, 5230.2, 5450.8, ...]
  },
  "metrics": [
    {
      "timestep": 0,
      "unemployment_rate": 12.0,
      "inflation_rate": 0.0,
      "gdp_growth_rate": 0.0,
      "gini_coefficient": 0.0,
      "total_wealth": 1000000.0,
      "average_wealth": 10000.0
    },
    {
      "timestep": 1,
      "unemployment_rate": 8.5,
      "inflation_rate": 2.1,
      "gdp_growth_rate": 3.2,
      "gini_coefficient": 0.05,
      "total_wealth": 1052050.0,
      "average_wealth": 10520.5
    },
    ...
  ]
}
```

---

## 总结

### 核心流程回顾

```
[配置加载] → [环境创建] → [环境重置] →
[模拟循环] → [数据导出] → [API服务] → [可视化]
    ↓
每个循环步骤:
[Agent决策] → [环境执行] → [组件更新] → [数据记录]
```

### 关键技术点

1. **模块化架构**: 核心引擎 + 业务扩展,清晰分离
2. **组件系统**: 4个经济组件独立运行,松耦合
3. **双策略支持**: GPT (灵活) + 复合 (高效)
4. **完整数据链**: dense_log → extract → calculate → export → API
5. **宏观指标**: 失业率、通胀率、GDP增长、基尼系数等

### 文件清单

| 功能 | 文件路径 | 行数 |
|------|----------|------|
| 主模拟器 | `econagent_core/simulate.py` | 259 |
| 指标计算 | `econagent_simulation/data/metrics.py` | 255 |
| 数据导出 | `econagent_simulation/data/export.py` | 324 |
| API服务 | `econagent_simulation/visualization/backend/app.py` | 347 |
| Agent基类 | `ai_economist/foundation/base/base_agent.py` | ~200 |
| 环境基类 | `ai_economist/foundation/base/base_env.py` | ~500 |

---

**文档版本**: v1.0
**最后更新**: 2025-01-15
**作者**: Claude Code
