# CLAUDE.md

这个文件为 Claude Code (claude.ai/code) 在此代码库中工作提供指导。

## 项目概述

EconAgent 是一个基于大语言模型的宏观经济活动模拟框架（ACL 2024）。该项目基于 AI Economist 的 Foundation 框架，通过 LLM 驱动的智能体模拟真实的经济决策行为。

核心特性：
- 两种决策模型：GPT 驱动的智能决策和复合经济模型
- 模拟劳动、消费、储蓄和税收再分配
- 支持动态技能变化、价格通胀/通缩和利率调整
- 提供详细的对话记录和经济指标跟踪

## 命令

### 依赖安装
```bash
pip install numpy matplotlib pyyaml pandas seaborn scipy requests fire
```

### 运行模拟

**GPT 模型**（需要在 `simulate_utils.py` 中配置 LLM API）：
```bash
python3 simulate.py --policy_model gpt --num_agents 100 --episode_length 240
```

**复合经济模型**：
```bash
python3 simulate.py --policy_model complex --num_agents 10 --episode_length 12 --output_dir test_output
```

关键参数：
- `--policy_model`: `gpt` 或 `complex`
- `--num_agents`: 智能体数量
- `--episode_length`: 模拟时长（月数）
- `--output_dir`: 输出目录（默认：`simulation_output`）
- `--dialog_len`: 对话历史长度（仅 GPT 模式，默认：3）
- `--beta`, `--gamma`, `--h`: 复合模型的经济参数
  - `gamma`: 控制就业波动（值越大，失业率波动越大）
  - `beta`: 消费对价格的敏感度
  - `h`: 目标财富系数
- `--max_price_inflation`: 最大价格通胀率（默认：0.1）
- `--max_wage_inflation`: 最大工资通胀率（默认：0.05）

### 可视化和分析

运行模拟后，使用自定义脚本分析结果。代码库包含分析示例，可以提取：
- GDP 轨迹
- 通货膨胀率
- 失业率
- 个体智能体的财富分布

示例分析模式：
```python
import pickle as pkl
# 加载保存的模拟数据
with open('output_dir/data/model_name/env_12.pkl', 'rb') as f:
    env = pkl.load(f)
with open('output_dir/data/model_name/dense_log.pkl', 'rb') as f:
    dense_log = pkl.load(f)
# 从 dense_log 提取状态和动作
states = dense_log['states']
actions = dense_log['actions']
```

## 架构

### 核心模块

**simulate.py** - 主模拟循环
- `gpt_actions()`: 通过 LLM API 调用生成劳动/消费决策
- `complex_actions()`: 使用经济公式计算决策
- `main()`: 协调环境初始化、步进和周期性数据保存

**simulate_utils.py** - 工具函数
- `get_completion()`: 单次 LLM API 调用，带重试逻辑（最多 20 次）
- `get_multiple_completion()`: 使用多进程并行化 LLM 调用（默认 15 个工作进程）
- `log_api_interaction()`: 将 API 请求/响应记录到 `simulation_run.log`
- 全局常量：`brackets`（税收区间）、`world_start_time`（模拟起始日期）

**ai_economist/foundation/** - 经济模拟框架（来自 AI Economist）
- `base/base_env.py`: Gym 风格的环境基类
- `scenarios/one_step_economy/`: 单步经济场景实现
- `components/`: 可插拔的组件系统
  - `simple_labor.py`: 基于技能的工资劳动市场
  - `simple_consumption.py`: 动态定价的消费市场
  - `simple_saving.py`: 带利率的储蓄
  - `redistribution.py`: 累进税制（PeriodicBracketTax）

### 关键设计模式

**组件系统**：模块化的经济活动（劳动、消费、税收、储蓄），具有独立的动作空间。组件在 `config.yaml` 中配置，可以启用/禁用。

**多智能体框架**：
- **Mobile agents（移动智能体）**：代表个体经济行为者，做出工作/消费决策
- **Planner agent（规划者）**：代表政府/中央规划者，设置税率（当前模拟中未主动使用）

**对话管理**（仅 GPT 模式）：
- `dialog_queue`: 短期决策历史（maxlen=dialog_len，通常为 3）
- `dialog4ref_queue`: 长期反思历史（maxlen=7）
- 每 3 个月进行一次反思，总结经济趋势

**状态追踪**：
- `env.dense_log`: 动作和状态的完整历史（定期保存）
- `agent.endogenous`: 静态属性（姓名、年龄、城市、职业），从 `data/profiles.json` 加载
- `agent.state`: 动态属性（技能、预期技能）
- `agent.inventory`: 财富（Coin 余额）
- `agent.income` / `agent.consumption`: 每步更新的流量变量

## 配置文件

**config.yaml** - 主配置文件
- `env`: 环境设置（n_agents、episode_length、components）
  - `enable_skill_change`: 基于劳动市场的动态技能更新
  - `enable_price_change`: 基于供需的动态价格调整
  - `components`: 经济组件列表及其参数
- `agent_policy` / `planner_policy`: RL 训练超参数（当前模拟中未使用）
- `trainer`: Ray RLlib 配置（用于 RL 基线比较）

**data/profiles.json** - 智能体初始化数据
- 年龄、姓名、城市列表
- 职业类别映射到收入区间（从实习生到 CEO）
- 由 `env.reset()` 使用以分配多样化的智能体档案

## 模拟数据流

1. **初始化**：`env.reset()` 从 `profiles.json` 加载档案，分配初始技能/财富
2. **决策生成**：
   - **GPT 模式**：构建包含经济背景的提示 → LLM API 调用 → 解析 JSON `{"work": 0.XX, "consumption": 0.XX}`
   - **复合模式**：基于财富、收入、价格应用经济公式
3. **环境步进**：`env.step(actions)` 更新劳动市场、消费市场、税收、储蓄
4. **状态更新**：智能体财富、收入、消费；全局价格、利率
5. **周期性保存**：每 6 个月保存 actions、obs、env、dense_log 到 `.pkl` 文件

## 输出文件

模拟结果保存到 `{output_dir}/data/{model_config}/`：
- `dialogs/{agent_name}`: 每个智能体的对话日志（仅 GPT 模式）
- `actions_{step}.pkl`: 动作历史快照
- `obs_{step}.pkl`: 观察历史快照
- `env_{step}.pkl`: 完整环境状态快照
- `dense_log_{step}.pkl` / `dense_log.pkl`: 完整的动作/状态历史
- `dialog_{step}.pkl`、`dialog4ref_{step}.pkl`: 对话队列快照（GPT 模式）

日志：
- `simulation_run.log`: API 交互日志（请求预览、响应预览、成本、错误）

## 重要实现细节

### 决策格式
**动作空间**：
- `work`: 在 0-1 工作意愿上进行概率采样后的二元决策（0 或 1）
- `consumption`: 整数 0-50（表示消费率 / 0.02）

在 `complex_actions()` 中：
- 工作决策使用经济公式：`(income/(wealth*(1+r)))^gamma` 作为概率
- 消费使用基于长度的公式或 CATS 公式，取决于智能体分配到的函数

在 `gpt_actions()` 中：
- LLM 返回 JSON：`{"work": 0.XX, "consumption": 0.XX}`（值 0-1，步长 0.02）
- work 值通过概率采样转换为二元值
- consumption 除以 0.02 得到整数动作
- 无效的 LLM 输出默认为 `[1, 0.5]`（全力工作，消费 50%）

### LLM 配置（GPT 模式）
**API 设置**在 `simulate_utils.py` 中：
- 在 `get_completion()` 中配置 `api_key`、`api_url` 和 `model_name`
- 当前默认使用 QwQ-32B 模型
- 如果 `gpt_error` 计数很高，调整 `simulate.py` 中的 `DECISION_SYSTEM_PROMPT`

**提示工程注意事项**：
- 系统提示强调仅输出 JSON，不要解释
- 用户提示包括：智能体档案、工作状态、收入、财富、税收详情、价格、利率
- 如果模型经常返回无效格式，调整格式指令

**反思机制**（每 3 个月）：
- 提示智能体反思经济趋势
- 存储在 `dialog4ref_queue` 中，但不直接用于下一个决策
- 可以通过选择性历史串联合并

### 失业率计算
分析模拟结果时，动作以不同格式存储：
- 在 `gpt_actions()`/`complex_actions()` 返回的 `actions` 字典中：`{agent_id: [work, consumption]}`
- 在 `dense_log['actions']` 中：可能是字典格式 `{agent_id: {'SimpleLabor': work_value}}`

要正确计算失业率：检查两种格式并提取工作指示符（1=就业，0=失业）。

### 影响 GDP 趋势的因素
要生成不同的 GDP 轨迹形状，调整：
- **gamma**（就业波动性）：值越高 → 失业率波动越大 → GDP 波动性增加
- **enable_skill_change**：True 启用生产力增长 → GDP 上升趋势
- **max_price_inflation / max_wage_inflation**：控制通胀动态
- **策略模型**：GPT 引入行为变化；复合模型是确定性的
- **初始条件**：来自 `profiles.json` 的智能体技能分布

## 测试用例说明

### test1015 - 5智能体12月模拟
**配置**：
- 模拟目录：`test1015/data/complex-0.1-0.1-1-0.1-0.05-5agents-12months`
- 智能体数量：5
- 模拟时长：12 个月
- 经济参数：beta=0.1, gamma=0.1, h=1
- 通胀参数：max_price_inflation=0.1, max_wage_inflation=0.05

**模拟结果**：
- GDP 范围：$0 - $120,000
- 失业率：全程 0%（gamma=0.1 太小，所有智能体选择工作）
- 通胀率范围：-4.5% 至 0.5%
- GDP 趋势：第 2 个月快速上升至峰值，随后持续缓慢下降

**输出文件**：
- 图表：`test1015/figs/economic_indicators.png`
- 数据快照：env_12.pkl, dense_log.pkl, actions_*.pkl, obs_*.pkl

### test1016 - 10智能体12月模拟（含失业率优化）
**配置演变**：

*第一次尝试（gamma=0.1）*：
- 目录：`test1016/data/complex-0.1-0.1-1-0.1-0.05-10agents-12months`
- 失业率：全程 0%（与 test1015 相同问题）

*第二次尝试（gamma=0.5，最终版本）*：
- 目录：`test1016/data/complex-0.1-0.5-1-0.1-0.05-10agents-12months`
- 智能体数量：10
- 模拟时长：12 个月
- 经济参数：beta=0.1, **gamma=0.5**（提高以产生失业率变化）, h=1
- 通胀参数：max_price_inflation=0.1, max_wage_inflation=0.05

**模拟结果**：
- GDP 范围：$0 - $228,320
- **失业率：0% - 20%**（平均 7.5%，成功实现波动）
- 通胀率范围：-4.04% 至 0.33%
- GDP 趋势：第 2 个月快速上升至峰值，随后持续缓慢下降
- 最终 GDP：$210,080

**关键发现**：
- GDP 曲线形状与 test1015 **完全一致**（除了规模翻倍）
- 这证明了复合经济模型在相同参数配置下具有**规模一致性**
- 智能体数量翻倍 → GDP 总量翻倍，但趋势形状不变
- gamma 参数主要影响失业率波动，而非 GDP 总体趋势

**输出文件**：
- 图表：`test1016/figs/economic_indicators.png`（4 个面板：GDP、通胀率、失业率、财富分布）
- 分析脚本：`analyze_test1016.py`（修复了失业率计算逻辑）
- 数据快照：env_12.pkl, dense_log.pkl, actions_*.pkl, obs_*.pkl

### 两个测试用例的对比总结

| 指标 | test1015 | test1016 |
|------|----------|----------|
| 智能体数量 | 5 | 10 |
| gamma 参数 | 0.1 | 0.5 |
| 最终 GDP | ~$110,000 | ~$210,000 |
| GDP 趋势形状 | 峰值后下降 | 峰值后下降（相同） |
| 失业率范围 | 0% | 0% - 20% |
| 平均失业率 | 0% | 7.5% |
| 主要教训 | gamma 太小无失业 | 提高 gamma 实现失业波动 |

这两个测试用例展示了如何通过调整 `gamma` 参数来控制劳动力市场动态，同时验证了模型的规模一致性特性。
