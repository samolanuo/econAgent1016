# 技术设计：项目开发框架

## 上下文

EconAgent 项目需要建立标准化的二次开发框架，实现：
1. 核心引擎（econagent_core）与业务层（econagent_simulation）的清晰分离
2. 版本迭代、功能扩展的规范化管理
3. 完整的文档体系和开发工作流

## 目标与非目标

### 目标
- 建立清晰的双模块架构（core vs simulation）
- 提供标准化的文档模板和能力规范
- 定义规范的开发工作流程
- 支持渐进式的功能扩展和版本管理

### 非目标
- 不改动 econagent_core 现有代码
- 不要求立即重构所有现有代码
- 不引入复杂的自动化工具链

## 技术决策

### 决策 1：采用 OpenSpec 作为规范管理框架

**理由**：
- OpenSpec 提供结构化的变更提案流程
- 支持能力规范（specs）和变更增量（deltas）的分离
- 自带验证工具，确保规范一致性
- 轻量级，基于 Markdown，易于版本控制

**替代方案**：
- ADR（Architecture Decision Records）：过于关注架构决策，缺少需求管理
- RFC 流程：过于重量级，适合大型开源项目
- 自定义文档体系：缺少工具支持，难以保证一致性

### 决策 2：目录结构设计

```
econagent/
├── econagent_core/              # 核心引擎（只读，不修改）
│   ├── ai_economist/            # AI Economist Foundation
│   ├── simulate.py              # 原始模拟脚本
│   ├── simulate_utils.py        # 原始工具函数
│   ├── config.yaml              # 原始配置
│   └── README.md                # 核心引擎说明
│
├── econagent_simulation/        # 业务扩展层（主要工作区）
│   ├── scenarios/               # 模拟场景
│   │   ├── __init__.py
│   │   ├── base_scenario.py     # 场景基类
│   │   └── examples/            # 示例场景
│   │
│   ├── scheduler/               # 模拟调度
│   │   ├── __init__.py
│   │   ├── single_runner.py     # 单次执行
│   │   ├── batch_runner.py      # 批量执行
│   │   └── checkpoint.py        # 检查点管理
│   │
│   ├── policies/                # 扩展策略
│   │   ├── __init__.py
│   │   ├── registry.py          # 策略注册表
│   │   └── custom/              # 自定义策略
│   │
│   ├── data/                    # 数据处理
│   │   ├── __init__.py
│   │   ├── loader.py            # 数据加载
│   │   ├── processor.py         # 数据处理
│   │   ├── exporter.py          # 数据导出
│   │   └── schema.py            # 数据模式定义
│   │
│   ├── visualization/           # 可视化
│   │   ├── __init__.py
│   │   ├── metrics.py           # 指标可视化
│   │   ├── dashboards/          # 仪表板
│   │   └── reports.py           # 报告生成
│   │
│   ├── api/                     # 接口服务
│   │   ├── __init__.py
│   │   ├── rest/                # REST API
│   │   └── cli.py               # 命令行接口
│   │
│   ├── utils/                   # 工具函数
│   │   ├── __init__.py
│   │   ├── logger.py            # 日志工具
│   │   ├── config.py            # 配置管理
│   │   ├── timer.py             # 计时器
│   │   └── validators.py        # 验证工具
│   │
│   ├── tests/                   # 测试代码
│   │   ├── unit/                # 单元测试
│   │   ├── integration/         # 集成测试
│   │   └── scenarios/           # 场景测试
│   │
│   ├── docs/                    # 文档归档
│   │   ├── features/            # 功能文档
│   │   ├── releases/            # 版本发布
│   │   ├── designs/             # 设计文档
│   │   └── guides/              # 使用指南
│   │
│   ├── config/                  # 配置文件
│   │   ├── scenarios/           # 场景配置
│   │   └── settings.yaml        # 全局设置
│   │
│   └── README.md                # 业务层说明
│
├── openspec/                    # OpenSpec 规范
│   ├── project.md               # 项目上下文
│   ├── AGENTS.md                # AI 助手指南
│   ├── specs/                   # 能力规范
│   │   ├── simulation-system/
│   │   ├── data-processing/
│   │   ├── visualization/
│   │   ├── api-service/
│   │   └── utilities/
│   └── changes/                 # 变更提案
│       └── archive/             # 归档的变更
│
├── templates/                   # 文档模板
│   ├── scenario-template.md
│   ├── feature-template.md
│   ├── design-template.md
│   └── release-template.md
│
└── scripts/                     # 工具脚本
    ├── create_scenario.py       # 创建场景
    ├── run_simulation.py        # 运行模拟
    └── generate_docs.py         # 生成文档
```

**理由**：
- 清晰分离核心引擎和业务层
- 按功能模块组织代码，便于定位和维护
- 文档和代码分离，避免混淆
- 支持渐进式扩展，不破坏现有结构

### 决策 3：文档模板设计

提供五类标准模板：

1. **scenario-template.md**：模拟场景文档
2. **feature-template.md**：功能需求文档
3. **design-template.md**：技术设计文档
4. **release-template.md**：版本发布记录
5. **data-pipeline-template.md**：数据处理流程

**理由**：
- 覆盖开发全流程的主要文档需求
- 模板提供结构，降低文档编写门槛
- 统一格式便于检索和归档

### 决策 4：开发工作流程

```
需求分析 → 创建变更提案 → 编写规范增量 → 技术设计 → 实现开发 → 测试验证 → 文档归档 → 版本发布
```

**各阶段产出**：
1. **需求分析**：理解业务需求，明确目标和范围
2. **创建变更提案**：使用 OpenSpec 创建 `proposal.md`
3. **编写规范增量**：在 `changes/[id]/specs/` 下编写 delta
4. **技术设计**（可选）：复杂变更需要 `design.md`
5. **实现开发**：按 `tasks.md` 清单逐步实现
6. **测试验证**：编写测试，验证功能正确性
7. **文档归档**：将变更文档归档到 `docs/`
8. **版本发布**：使用 `openspec archive` 归档变更

**理由**：
- 规范化流程确保质量
- 每个阶段产出可追溯
- 支持评审和回滚

## 风险与权衡

### 风险 1：文档维护负担
**描述**：过多的文档模板可能增加开发负担
**缓解**：
- 提供最小化模板，支持渐进式完善
- 关键变更必须有完整文档，小改动可简化
- 提供脚本自动生成模板骨架

### 风险 2：规范与实际代码不一致
**描述**：代码快速迭代可能导致文档过时
**缓解**：
- 使用 `openspec validate` 定期检查
- 在 PR 流程中要求同步更新文档
- 定期 review 规范和代码的一致性

### 风险 3：学习曲线
**描述**：团队需要时间学习 OpenSpec 和新流程
**缓解**：
- 提供快速开始指南（QUICKSTART.md）
- 创建示例场景和变更提案作为参考
- 渐进式推广，先在新功能中使用

## 迁移计划

### 阶段 1：框架搭建（当前变更）
1. 创建 `econagent_simulation/` 目录结构
2. 建立文档模板
3. 编写初始能力规范
4. 提供示例和指南

### 阶段 2：首个功能迁移（下一个变更）
1. 选择一个简单功能作为示例
2. 按新流程完成完整开发周期
3. 总结经验，优化流程

### 阶段 3：全面推广
1. 将新功能全部采用新流程
2. 渐进式重构现有代码
3. 完善工具和自动化

## 开放问题

1. **是否需要引入 CI/CD**？
   - 当前不强制要求，待团队规模扩大后考虑

2. **版本号如何管理**？
   - 建议采用语义化版本（Semantic Versioning）
   - 格式：主版本.次版本.修订号（如 1.2.3）

3. **如何处理紧急修复**？
   - 紧急修复可跳过完整流程，但事后必须补充文档

## 成功指标

- 新功能开发 100% 使用标准化流程
- 文档覆盖率达到 80% 以上
- 变更可追溯率 100%
- 团队成员满意度调查 ≥ 4/5 分
