# EconAgent Simulation 快速开始指南

> 本指南帮助您快速了解项目结构和标准化开发流程

---

## 项目结构概览

```
econagent/
├── econagent_core/              # 核心引擎（只读，不要修改）
│   ├── ai_economist/            # AI Economist Foundation
│   └── simulate.py              # 原始模拟脚本
│
├── econagent_simulation/        # 业务扩展层（主要工作区）
│   ├── scenarios/               # 模拟场景定义
│   ├── scheduler/               # 模拟调度器
│   ├── policies/                # 自定义策略
│   ├── data/                    # 数据处理
│   ├── visualization/           # 可视化
│   ├── api/                     # 接口服务
│   ├── utils/                   # 工具函数
│   └── tests/                   # 测试代码
│
├── openspec/                    # OpenSpec 规范管理
│   ├── project.md               # 项目上下文（重要！）
│   ├── specs/                   # 能力规范
│   └── changes/                 # 变更提案
│
└── templates/                   # 文档模板
    ├── scenario-template.md     # 场景文档模板
    ├── feature-template.md      # 功能需求模板
    └── release-template.md      # 版本发布模板
```

---

## 开发流程

### 标准工作流

```
需求分析 → 创建提案 → 编写规范 → 技术设计 → 实现开发 → 测试验证 → 文档归档
```

### 1. 需求分析阶段

**任务**：明确要做什么，为什么做

**产出**：需求描述文档

**示例**：
```markdown
需求：添加智能体决策可视化功能
目标：帮助研究人员理解智能体决策过程
范围：包含决策树、影响因素、历史时间线
```

### 2. 创建变更提案

**任务**：使用 OpenSpec 创建规范化的变更提案

**步骤**：

```bash
# 1. 确定变更 ID（使用 kebab-case，动词开头）
CHANGE_ID="add-decision-visualization"

# 2. 创建变更目录结构
mkdir -p openspec/changes/$CHANGE_ID/specs

# 3. 创建 proposal.md
cp templates/feature-template.md openspec/changes/$CHANGE_ID/proposal.md

# 4. 编辑 proposal.md，填写：
#    - 为什么（Why）：问题背景和动机
#    - 变更内容（What Changes）：具体要做什么
#    - 影响范围（Impact）：影响哪些模块和文件
```

**proposal.md 示例**：
```markdown
## 为什么（Why）
当前系统缺少对智能体决策的可视化，研究人员需要手动分析日志，效率低下。

## 变更内容（What Changes）
- 新增决策可视化模块
- 提供交互式仪表板
- 支持实时和历史数据展示

## 影响范围（Impact）
- 新增规范：`visualization` 能力规范
- 新增代码：`econagent_simulation/visualization/decision_viz.py`
- 依赖：Plotly, Dash
```

### 3. 编写规范增量

**任务**：定义功能的详细需求和验收标准

**步骤**：

```bash
# 1. 创建规范增量文件
mkdir -p openspec/changes/$CHANGE_ID/specs/visualization
touch openspec/changes/$CHANGE_ID/specs/visualization/spec.md
```

**spec.md 格式**：
```markdown
## ADDED Requirements

### Requirement: 决策可视化
系统必须支持可视化智能体的决策过程。

#### Scenario: 展示单个智能体决策
- **WHEN** 用户选择一个智能体和时间步
- **THEN** 系统应展示该智能体的决策数据
- **AND** 包含决策树、影响因素、历史趋势
- **AND** 支持交互式探索

#### Scenario: 对比多个智能体
- **WHEN** 用户选择多个智能体
- **THEN** 系统应并排展示各智能体的决策
- **AND** 高亮显示差异点
```

**注意**：
- 使用 `## ADDED|MODIFIED|REMOVED Requirements`
- 每个 Requirement 必须至少有一个 `#### Scenario:`
- Scenario 使用 **WHEN**、**THEN**、**AND** 格式

### 4. 技术设计（可选）

**何时需要**：
- 跨模块的复杂变更
- 引入新依赖或架构模式
- 有性能、安全性考虑

**步骤**：
```bash
# 创建 design.md
touch openspec/changes/$CHANGE_ID/design.md
```

**design.md 结构**：
```markdown
## 上下文
说明背景和约束

## 目标与非目标
明确做什么和不做什么

## 技术决策
- 决策 1：选择 Plotly 作为可视化库
  - 理由：交互性强，支持 Python
  - 替代方案：Matplotlib（静态图）、D3.js（复杂度高）

## 风险与权衡
- 风险：Plotly 依赖大，安装包体积增加
  - 缓解：提供轻量级的静态图模式
```

### 5. 创建任务清单

**步骤**：
```bash
# 创建 tasks.md
touch openspec/changes/$CHANGE_ID/tasks.md
```

**tasks.md 格式**：
```markdown
## 1. 实现核心功能
- [ ] 1.1 创建 DecisionVisualizer 类
- [ ] 1.2 实现决策树可视化
- [ ] 1.3 实现影响因素分析

## 2. 集成和测试
- [ ] 2.1 编写单元测试
- [ ] 2.2 编写集成测试
- [ ] 2.3 添加示例场景

## 3. 文档和发布
- [ ] 3.1 编写用户文档
- [ ] 3.2 更新 API 文档
- [ ] 3.3 运行 openspec validate
```

### 6. 验证规范

**运行验证**：
```bash
# 验证单个变更
openspec validate add-decision-visualization --strict

# 验证所有变更
openspec validate --strict
```

**常见错误**：
- ❌ "Change must have at least one delta" → 缺少 specs/ 目录或文件
- ❌ "Requirement must have at least one scenario" → 缺少 `#### Scenario:`
- ❌ "Invalid scenario format" → Scenario 格式不正确

### 7. 实现开发

**按 tasks.md 顺序实现**：

```python
# 示例：实现决策可视化
# econagent_simulation/visualization/decision_viz.py

from typing import Dict, List
import plotly.graph_objects as go

class DecisionVisualizer:
    """智能体决策可视化器"""

    def show_decision_tree(self, agent_id: str, timestep: int) -> go.Figure:
        """
        展示智能体决策树

        Args:
            agent_id: 智能体 ID
            timestep: 时间步

        Returns:
            Plotly Figure 对象
        """
        # 实现逻辑
        pass
```

**开发规范**：
- 遵循 PEP 8 代码风格
- 使用类型提示
- 编写文档字符串
- 添加单元测试

### 8. 测试验证

**编写测试**：
```python
# econagent_simulation/tests/test_decision_viz.py

import pytest
from econagent_simulation.visualization import DecisionVisualizer

def test_decision_tree_creation():
    """测试决策树创建"""
    viz = DecisionVisualizer()
    fig = viz.show_decision_tree(agent_id="001", timestep=10)

    assert fig is not None
    assert len(fig.data) > 0

def test_invalid_agent_id():
    """测试无效智能体 ID"""
    viz = DecisionVisualizer()

    with pytest.raises(ValueError):
        viz.show_decision_tree(agent_id="invalid", timestep=10)
```

**运行测试**：
```bash
# 运行所有测试
pytest econagent_simulation/tests/

# 运行特定测试
pytest econagent_simulation/tests/test_decision_viz.py

# 查看覆盖率
pytest --cov=econagent_simulation
```

### 9. 文档归档

**完成后归档**：

```bash
# 1. 将变更归档
openspec archive add-decision-visualization --yes

# 这会：
# - 将 changes/add-decision-visualization/ 移动到 changes/archive/2025-10-24-add-decision-visualization/
# - 更新 specs/ 目录（应用增量）
# - 验证归档后的规范

# 2. 创建发布记录
cp templates/release-template.md docs/releases/v1.2.0.md
# 填写版本信息
```

---

## 常见场景

### 场景 0：快速运行数据可视化功能

**如果您想立即体验数据可视化仪表板功能，请查看**：📊 **[VISUALIZATION_QUICKSTART.md](./VISUALIZATION_QUICKSTART.md)**

该指南提供：
- 3步快速启动Flask后端API
- 测试数据生成和查看
- API端点测试方法
- 前端React实现指南

---

### 场景 1：创建新的模拟场景

```bash
# 1. 使用场景模板
cp templates/scenario-template.md econagent_simulation/docs/scenarios/my-scenario.md

# 2. 填写场景参数
# 编辑 my-scenario.md

# 3. 创建场景配置文件
vim econagent_simulation/config/scenarios/my-scenario.yaml

# 4. 实现场景逻辑（如需自定义）
vim econagent_simulation/scenarios/my_scenario.py

# 5. 运行场景
python scripts/run_simulation.py --scenario my-scenario
```

### 场景 2：添加新的决策策略

```bash
# 1. 创建变更提案
mkdir -p openspec/changes/add-custom-policy

# 2. 编写规范增量
# openspec/changes/add-custom-policy/specs/simulation-system/spec.md

# 3. 实现策略函数
# econagent_simulation/policies/custom/my_policy.py

def my_custom_policy(env, obs, **kwargs):
    """自定义决策策略"""
    actions = {}
    # 实现逻辑
    return actions

# 4. 注册策略
from econagent_simulation.policies import register_policy
register_policy("my_policy", my_custom_policy)

# 5. 在场景配置中使用
# config/scenarios/test.yaml:
agents:
  policy_model: my_policy
```

### 场景 3：版本发布流程

```bash
# 1. 确保所有变更已归档
openspec list  # 应为空

# 2. 更新版本号
# setup.py 或 pyproject.toml

# 3. 创建发布文档
cp templates/release-template.md docs/releases/v1.2.0.md
# 填写变更内容

# 4. 创建 Git 标签（如果使用 Git）
git tag -a v1.2.0 -m "Release version 1.2.0"

# 5. 生成变更日志
# 汇总所有归档的变更

# 6. 发布
# 根据项目需要发布到 PyPI 或其他平台
```

---

## 工具命令速查

### OpenSpec 命令

```bash
# 列出所有变更
openspec list

# 列出所有能力规范
openspec list --specs

# 查看变更详情
openspec show add-feature-name

# 查看规范详情
openspec show visualization --type spec

# 查看变更差异
openspec diff add-feature-name

# 验证变更
openspec validate add-feature-name --strict

# 归档变更
openspec archive add-feature-name --yes

# 初始化 OpenSpec（如需要）
openspec init .

# 更新指令文件
openspec update .
```

### 开发命令

```bash
# 运行单次模拟
python scripts/run_simulation.py --scenario my-scenario

# 运行批量模拟
python scripts/run_batch.py --param-grid config/param_grid.yaml

# 运行测试
pytest

# 代码格式化
black econagent_simulation/
isort econagent_simulation/

# 代码检查
flake8 econagent_simulation/
mypy econagent_simulation/
```

---

## 最佳实践

### ✅ 推荐做法

1. **小步迭代**：每个变更聚焦单一功能，避免过大的提案
2. **规范先行**：先编写规范增量，再开始编码
3. **测试驱动**：编写测试用例，确保质量
4. **文档同步**：代码和文档同步更新，避免脱节
5. **及时归档**：功能完成后立即归档，保持 changes/ 目录整洁

### ❌ 避免做法

1. **跳过规范**：直接修改代码，缺少设计文档
2. **修改核心**：不要修改 econagent_core/ 目录
3. **巨型提案**：一个提案包含多个不相关的功能
4. **忽略验证**：不运行 openspec validate
5. **遗留变更**：完成的变更长期不归档

---

## 获取帮助

### 文档资源
- 📖 **项目上下文**：`openspec/project.md`
- 📖 **OpenSpec 指南**：`openspec/AGENTS.md`
- 📖 **能力规范**：`openspec/specs/`
- 📖 **文档模板**：`templates/`

### 命令帮助
```bash
# OpenSpec 帮助
openspec --help
openspec validate --help

# 脚本帮助
python scripts/run_simulation.py --help
```

### 社区支持
- 💬 讨论区：[链接]
- 🐛 问题反馈：[链接]
- 📧 邮件支持：[邮箱]

---

## 下一步

### 如果您想立即运行项目
👉 **查看 [VISUALIZATION_QUICKSTART.md](./VISUALIZATION_QUICKSTART.md)** - 3步启动数据可视化功能

### 如果您想深入开发
1. **阅读项目上下文**：`cat openspec/project.md`
2. **查看现有规范**：`openspec list --specs`
3. **查看示例变更**：`ls openspec/changes/archive/`
4. **尝试第一个变更**：按本指南创建一个简单功能

祝您开发顺利！🚀
