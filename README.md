# EconAgent - LLM 赋能的宏观经济模拟平台

> 基于大语言模型的智能体经济行为模拟与分析平台

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![OpenSpec](https://img.shields.io/badge/docs-OpenSpec-green.svg)](openspec/)

---

## 项目简介

EconAgent 是一个研究项目，使用大语言模型（LLM）赋能的智能体来模拟宏观经济活动。它基于 [AI Economist Foundation](https://github.com/MaciejMacko/ai-economist) 实现了一个经济模拟框架，允许智能体根据税收政策、市场动态和经济环境做出关于劳动、消费和储蓄的决策。

### 核心特性

- 🤖 **多策略支持**：GPT-based、复合行为模型、强化学习
- 📊 **经济组件**：劳动市场、税收再分配、消费、储蓄
- 🔄 **灵活调度**：单次/批量执行、断点续跑、参数扫描
- 📈 **可视化分析**：指标监控、决策分析、报告生成
- 📝 **规范化管理**：基于 OpenSpec 的开发流程

### 项目背景

本项目实现了 ACL 2024 论文的研究成果：
> "EconAgent: Large Language Model-Empowered Agents for Simulating Macroeconomic Activities"

---

## 项目架构

### 双模块设计

```
econagent/
├── econagent_core/              # 核心引擎（只读）
│   └── ai_economist/            # AI Economist Foundation
│
└── econagent_simulation/        # 业务扩展层
    ├── scenarios/               # 模拟场景
    ├── scheduler/               # 调度器
    ├── policies/                # 自定义策略
    ├── data/                    # 数据处理
    ├── visualization/           # 可视化
    ├── api/                     # 接口服务
    └── utils/                   # 工具函数
```

**设计原则**：
- **econagent_core**：保持稳定，只提供底层能力，不做修改
- **econagent_simulation**：业务层，所有扩展功能在此开发

---

## 快速开始

### 环境要求

- Python 3.8+
- NumPy 1.20+
- OpenAI API key（如使用 GPT 策略）

### 安装

```bash
# 克隆项目
git clone https://github.com/your-repo/econagent.git
cd econagent

# 安装依赖
pip install -r requirements.txt

# 配置 OpenAI API key（可选）
export OPENAI_API_KEY="your-api-key"
```

### 运行第一个模拟

```bash
# 使用 GPT 策略运行模拟
python econagent_core/simulate.py \
  --policy_model gpt \
  --num_agents 100 \
  --episode_length 240

# 使用复合策略运行模拟
python econagent_core/simulate.py \
  --policy_model complex \
  --num_agents 100 \
  --episode_length 240
```

### 查看文档

```bash
# 阅读快速开始指南
cat QUICKSTART.md

# 查看项目上下文
cat openspec/project.md

# 查看 OpenSpec 指南
cat openspec/AGENTS.md
```

---

## 文档体系

### 核心文档

| 文档 | 路径 | 用途 |
|------|------|------|
| **项目 README** | `README.md` | 项目概述和快速开始 |
| **快速开始指南** | `QUICKSTART.md` | 详细的开发流程说明 |
| **项目上下文** | `openspec/project.md` | 技术栈、规范、约束 |
| **OpenSpec 指南** | `openspec/AGENTS.md` | 规范管理工作流程 |

### 文档模板

| 模板 | 路径 | 用途 |
|------|------|------|
| **场景文档** | `templates/scenario-template.md` | 模拟场景定义 |
| **功能需求** | `templates/feature-template.md` | 功能开发规范 |
| **版本发布** | `templates/release-template.md` | 版本发布记录 |

### 能力规范

| 规范 | 路径 | 说明 |
|------|------|------|
| **模拟系统** | `openspec/specs/simulation-system/` | 场景、调度、监控 |
| **数据处理** | `openspec/specs/data-processing/` | 加载、转换、导出 |
| **可视化** | `openspec/specs/visualization/` | 图表、仪表板、报告 |
| **API 服务** | `openspec/specs/api-service/` | REST API、CLI |
| **工具函数** | `openspec/specs/utilities/` | 日志、配置、计时器 |

---

## 开发工作流

### 标准流程

```mermaid
graph LR
    A[需求分析] --> B[创建提案]
    B --> C[编写规范]
    C --> D[技术设计]
    D --> E[实现开发]
    E --> F[测试验证]
    F --> G[文档归档]
```

### 核心命令

```bash
# 创建变更提案
mkdir -p openspec/changes/[change-id]

# 验证规范
openspec validate [change-id] --strict

# 归档变更
openspec archive [change-id] --yes

# 查看所有变更
openspec list

# 查看所有规范
openspec list --specs
```

详细流程参考：[QUICKSTART.md](QUICKSTART.md)

---

## 使用示例

### 示例 1：运行基础模拟

```python
from econagent_simulation.scenarios import load_scenario
from econagent_simulation.scheduler import SingleRunner

# 加载场景
scenario = load_scenario("basic-economy")

# 执行模拟
runner = SingleRunner()
result = runner.run(scenario)

# 查看结果
print(f"总步数：{result.summary.total_steps}")
print(f"基尼系数：{result.metrics['gini']}")
```

### 示例 2：批量参数扫描

```yaml
# config/param_grid.yaml
parameters:
  tax_rate:
    - 0.1
    - 0.2
    - 0.3
  inflation_rate:
    - 0.02
    - 0.05
    - 0.10

scenario: basic-economy
num_runs: 5
```

```bash
python scripts/run_batch.py --param-grid config/param_grid.yaml
```

### 示例 3：自定义决策策略

```python
from econagent_simulation.policies import register_policy

def my_policy(env, obs, **kwargs):
    """我的自定义策略"""
    actions = {}
    for agent_id in range(env.num_agents):
        # 根据观察数据决策
        work = 1 if obs[agent_id]['wealth'] < 1000 else 0
        consumption = 0.5
        actions[str(agent_id)] = [work, consumption]
    return actions

# 注册策略
register_policy("my_policy", my_policy)
```

---

## 贡献指南

### 如何贡献

1. **Fork 项目**并创建特性分支
2. **阅读文档**：`openspec/project.md` 和 `QUICKSTART.md`
3. **创建变更提案**：使用 OpenSpec 流程
4. **实现功能**：遵循代码规范
5. **编写测试**：确保测试覆盖率
6. **提交 PR**：包含变更说明和测试结果

### 代码规范

- 遵循 PEP 8 Python 代码风格
- 使用类型提示和文档字符串
- 单元测试覆盖率 ≥ 80%
- 所有公共接口必须有文档

### 提交信息格式

```
<type>: <subject>

<body>

<footer>
```

**类型**：feat（功能）、fix（修复）、docs（文档）、refactor（重构）

---

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 致谢

- **AI Economist Foundation**：提供核心经济模拟引擎
- **OpenAI**：GPT 模型支持
- **OpenSpec**：规范管理框架

---

## 联系方式

- 📧 **邮箱**：your-email@example.com
- 💬 **讨论区**：[GitHub Discussions](https://github.com/your-repo/econagent/discussions)
- 🐛 **问题反馈**：[GitHub Issues](https://github.com/your-repo/econagent/issues)

---

## 路线图

### v1.0.0（当前）
- ✅ 核心引擎集成
- ✅ GPT/复合策略支持
- ✅ 基础可视化

### v1.1.0（计划中）
- 🚧 标准化开发框架
- 🚧 扩展能力规范
- 🚧 文档模板体系

### v1.2.0（规划中）
- 📋 决策可视化
- 📋 批量模拟优化
- 📋 API 服务

### v2.0.0（未来）
- 💡 分布式执行
- 💡 实时分析
- 💡 Web 仪表板

---

**开始使用**：阅读 [QUICKSTART.md](QUICKSTART.md) 快速上手！🚀
