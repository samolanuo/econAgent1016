# 模拟场景：[场景名称]

> **版本**：v1.0.0
> **创建日期**：YYYY-MM-DD
> **作者**：[作者姓名]
> **状态**：[开发中 | 测试中 | 已发布 | 已废弃]

---

## 场景概述

### 目的
简要描述这个模拟场景的目的和研究目标。

**示例**：
- 研究不同税收政策对收入分配的影响
- 验证智能体在通胀环境下的消费行为

### 研究问题
列出希望通过该场景回答的具体研究问题。

1. 问题 1
2. 问题 2
3. 问题 3

---

## 场景参数

### 环境配置
| 参数名称 | 参数值 | 说明 |
|---------|--------|------|
| 模拟步数（episode_length） | 240 | 20 年，每步 1 个月 |
| 智能体数量（n_agents） | 100 | 模拟人口规模 |
| 世界大小（world_size） | [1, 1] | 空间维度 |

### 智能体配置
| 参数名称 | 参数值 | 说明 |
|---------|--------|------|
| 策略模型（policy_model） | gpt | GPT-based / complex / rl |
| 技能分布（skill_distribution） | 参数描述 | 例如：均匀分布 / 正态分布 |
| 初始财富（initial_wealth） | 参数描述 | 智能体初始资金 |

### 组件配置
列出启用的经济组件及其关键参数。

#### SimpleLabor（劳动组件）
- `num_labor_hours`: 168（每月工作小时数）
- `payment_max_skill_multiplier`: 950
- `pareto_param`: 8（技能分布参数）

#### PeriodicBracketTax（税收组件）
- `tax_model`: us-federal-single-filer-2018-scaled
- `bracket_spacing`: us-federal
- `period`: 1（税收周期，单位：月）

#### SimpleConsumption（消费组件）
- `consumption_rate_step`: 0.02
- `max_price_inflation`: 0.1
- `max_wage_inflation`: 0.05

#### SimpleSaving（储蓄组件）
- `saving_rate`: 0.00（基础储蓄率）

### 自定义参数
列出场景特有的自定义参数。

| 参数名称 | 参数值 | 说明 |
|---------|--------|------|
| 示例参数 | 示例值 | 示例说明 |

---

## 实验设计

### 实验变量

#### 自变量（操纵变量）
- 变量 1：描述及取值范围
- 变量 2：描述及取值范围

#### 因变量（观测指标）
- 指标 1：基尼系数（Gini Coefficient）
- 指标 2：社会总财富（Total Wealth）
- 指标 3：失业率（Unemployment Rate）
- 指标 4：平均消费水平（Average Consumption）

### 对照组设置
如有对照实验，描述对照组的配置。

---

## 预期结果

### 假设
列出研究假设。

**假设 1**：提高税率会降低基尼系数，改善收入分配。
**假设 2**：通胀率上升会降低智能体的消费意愿。

### 预期观测
描述预期看到的现象或趋势。

---

## 执行配置

### 运行参数
```yaml
execution:
  num_runs: 5                    # 重复次数
  checkpoint_interval: 60        # 检查点间隔（步）
  log_level: INFO                # 日志级别
  parallel: false                # 是否并行
  random_seed: 42                # 随机种子
```

### 输出配置
```yaml
output:
  base_path: ./results/[scenario_name]
  save_observations: true        # 保存观察数据
  save_actions: true             # 保存动作数据
  save_logs: true                # 保存日志
  save_checkpoints: true         # 保存检查点
  generate_report: true          # 生成报告
```

---

## 数据分析

### 分析指标
列出需要计算和可视化的指标。

1. **基尼系数时间序列**：观察收入分配的动态变化
2. **财富分布直方图**：展示不同财富层级的人口分布
3. **消费-收入关系散点图**：分析消费倾向
4. **税收收入和再分配效果**：评估政策效果

### 可视化需求
描述需要生成的图表类型。

- 折线图：时间序列指标
- 柱状图：不同场景的对比
- 热力图：参数敏感性分析
- 散点图：变量相关性

---

## 依赖和限制

### 依赖项
- econagent_core >= v1.0.0
- OpenAI API（如使用 GPT 策略）
- 数据文件：`profiles.json`

### 已知限制
列出场景的局限性和注意事项。

- 限制 1：GPT API 调用可能受速率限制
- 限制 2：大规模智能体（>500）可能导致内存不足

---

## 使用方法

### 命令行运行
```bash
# 单次运行
python scripts/run_simulation.py --scenario [scenario_name]

# 批量运行（参数扫描）
python scripts/run_batch.py --scenario [scenario_name] --param-grid config/param_grid.yaml
```

### Python API
```python
from econagent_simulation.scenarios import load_scenario
from econagent_simulation.scheduler import SingleRunner

# 加载场景
scenario = load_scenario("[scenario_name]")

# 执行模拟
runner = SingleRunner()
result = runner.run(scenario)

# 获取结果
print(result.summary)
```

---

## 版本历史

| 版本 | 日期 | 变更说明 | 作者 |
|------|------|---------|------|
| v1.0.0 | YYYY-MM-DD | 初始版本 | [作者] |

---

## 参考资料

- [相关论文]
- [相关场景]
- [技术文档]

---

## 附录

### 配置文件完整示例
```yaml
# 完整的场景配置 YAML
scenario:
  name: example-scenario
  version: "1.0.0"
  description: "示例场景描述"

  # ... 其他配置
```

### 关键代码片段
如有自定义代码，在此提供关键实现。

```python
# 自定义决策函数示例
def custom_policy(env, obs):
    # 实现逻辑
    pass
```
