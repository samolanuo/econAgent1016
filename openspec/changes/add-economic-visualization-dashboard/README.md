# OpenSpec 变更提案: 经济模拟数据可视化仪表板

> **变更ID**: `add-economic-visualization-dashboard`
> **状态**: 提案阶段 (待审核批准)
> **创建日期**: 2025-10-28
> **优先级**: 高

---

## 快速概览

为EconAgent项目新增一个完整的Web可视化仪表板系统,用于展示和分析30个智能体在12个月内的经济模拟数据。

### 核心价值
- ✅ 直观展示失业率、通胀率、GDP增长率等宏观经济指标
- ✅ 可视化菲利普斯曲线(失业率 vs 通胀率)和奥肯定律(失业率 vs GDP增长率)
- ✅ 支持按月查看详细数据和智能体个体行为分析
- ✅ 基于Ant Design的企业级UI体验

### 技术栈
- **前端**: React 18 + Ant Design 5 + ECharts 5
- **后端**: Flask 3.x
- **数据**: JSON文件存储 + NumPy/Pandas处理

---

## 文档导航

### 核心文档
| 文档 | 用途 | 链接 |
|------|------|------|
| **proposal.md** | 变更提案概述 | [查看](./proposal.md) |
| **design.md** | 技术设计文档 | [查看](./design.md) |
| **tasks.md** | 实施任务清单 (56个任务) | [查看](./tasks.md) |
| **CHANGELOG.md** | 详细变更日志 | [查看](./CHANGELOG.md) |
| **DEMO_GUIDE.md** | 功能演示指南 | [查看](./DEMO_GUIDE.md) |

### 能力规范
| 规范 | 描述 | 链接 |
|------|------|------|
| **simulation-data-export** | 模拟数据导出能力 | [查看](./specs/simulation-data-export/spec.md) |
| **visualization-dashboard** | Web可视化仪表板能力 | [查看](./specs/visualization-dashboard/spec.md) |

---

## 变更概述

### Why - 为什么需要这个变更?

EconAgent项目当前缺少直观的数据可视化工具,研究人员需要手动分析pickle文件和原始数据,效率低下。本变更通过构建Web仪表板,提供:
- 实时的宏观经济指标展示
- 经济理论关系的可视化验证(菲利普斯曲线、奥肯定律)
- 按月和按智能体的细粒度数据分析

### What - 变更了什么?

**新增2个能力规范**:
1. `simulation-data-export`: 从模拟环境提取数据并导出为JSON
2. `visualization-dashboard`: 基于React的Web可视化仪表板

**新增5个代码模块**:
- `econagent_simulation/data/export.py` - 数据提取和导出
- `econagent_simulation/data/metrics.py` - 宏观指标计算
- `econagent_simulation/visualization/backend/` - Flask API服务
- `econagent_simulation/visualization/dashboard/` - React前端应用
- `econagent_simulation/utils/logging.py` - 统一日志管理

### Impact - 影响范围

- ✅ **零侵入**: 完全在 `econagent_simulation/` 下开发,不修改核心引擎
- ✅ **向后兼容**: 不影响现有模拟脚本和工作流
- ✅ **可扩展**: 清晰的模块划分,便于未来添加新功能

---

## 关键特性

### 1. 数据导出 (simulation-data-export)

**功能**:
- 从 `env.dense_log` 提取完整模拟数据
- 计算失业率、通胀率、GDP增长率
- 导出为结构化JSON格式
- 提供Python API接口

**使用示例**:
```python
from econagent_simulation.data.export import export_simulation_data

# 运行模拟后导出数据
export_simulation_data(env, output_path="data/exports/sim_2025_01.json")
```

### 2. Web可视化仪表板 (visualization-dashboard)

**页面功能**:
1. **概览页面**: 统计卡片 + 月度趋势图
2. **关系图表页面**:
   - 菲利普斯曲线(失业率 vs 通胀率)
   - 奥肯定律(失业率 vs GDP增长率)
   - 线性回归分析 + 经济学解释
3. **按月分析页面**: 选择特定月份查看详细数据
4. **智能体详情页面**: 个体数据表格和时间序列图

**核心图表**:
- 失业率与通胀率散点图 + 回归趋势线
- 失业率与GDP增长率散点图 + 回归趋势线
- 月度指标折线图
- 智能体财富/收入/消费时间序列图

---

## 实施计划

### 任务统计
- **总任务数**: 56个任务
- **主要阶段**: 16个阶段
- **预计工期**: 3-5天(全职开发)

### 阶段概览
1. **环境准备** (5任务): 目录结构、依赖安装
2. **数据导出** (5任务): 提取、计算、导出功能
3. **后端API** (5任务): Flask服务、路由、回归计算
4. **前端开发** (28任务): React应用、页面、组件
5. **测试验证** (4任务): 单元测试、集成测试
6. **文档日志** (6任务): 代码注释、用户文档
7. **部署准备** (3任务): 启动脚本、配置文件

详细任务清单: [tasks.md](./tasks.md)

---

## 数据流架构

```
┌─────────────────────┐
│  EconAgent 模拟引擎  │
│  (econagent_core)   │
└──────────┬──────────┘
           │ env.dense_log
           ▼
┌─────────────────────┐
│   数据导出模块       │
│  (data/export.py)   │
│  - 提取数据          │
│  - 计算指标          │
│  - 导出JSON          │
└──────────┬──────────┘
           │ simulation_data.json
           ▼
┌─────────────────────┐
│   Flask API 后端     │
│  (backend/app.py)   │
│  - 读取JSON          │
│  - 线性回归计算       │
│  - REST API接口      │
└──────────┬──────────┘
           │ HTTP JSON
           ▼
┌─────────────────────┐
│  React 前端仪表板    │
│  (dashboard/)       │
│  - 概览页面          │
│  - 关系图表页面       │
│  - 按月分析页面       │
│  - 智能体详情页面     │
└─────────────────────┘
```

---

## 验证状态

### OpenSpec验证
```bash
$ openspec validate add-economic-visualization-dashboard --strict
✅ Change 'add-economic-visualization-dashboard' is valid
```

### 验证项通过
- ✅ 提案结构完整(proposal.md, design.md, tasks.md)
- ✅ 2个能力规范(simulation-data-export, visualization-dashboard)
- ✅ 所有Requirement包含至少1个Scenario
- ✅ Scenario格式正确 (`#### Scenario:`)
- ✅ 无验证错误或警告

---

## 演示数据说明

### 模拟参数
- **智能体数量**: 30
- **模拟月数**: 12
- **策略模型**: GPT或复合模型

### 展示指标
**基础指标**:
- 失业率: 0-20%
- 通胀率: -5% 到 +10%
- GDP增长率: -10% 到 +15%

**关系分析**:
- 菲利普斯曲线相关系数: -0.3 到 -0.8(预期)
- 奥肯定律相关系数: -0.4 到 -0.7(预期)

详细演示指南: [DEMO_GUIDE.md](./DEMO_GUIDE.md)

---

## 依赖安装

### Python依赖
```bash
pip install flask flask-cors pandas scipy
```

### Node.js依赖
```bash
cd econagent_simulation/visualization/dashboard
npm install antd echarts echarts-for-react axios react-router-dom
```

---

## 快速开始

### 1. 运行模拟并导出数据
```bash
python econagent_core/simulate.py --num_agents 30 --episode_length 12
python -m econagent_simulation.data.export --env-path <path>
```

### 2. 启动服务
```bash
# Terminal 1: 启动后端
python econagent_simulation/visualization/backend/app.py

# Terminal 2: 启动前端
cd econagent_simulation/visualization/dashboard
npm run dev
```

### 3. 访问仪表板
打开浏览器访问: `http://localhost:3000`

---

## 下一步行动

### 审核检查清单
- [ ] 审核提案的业务价值和必要性
- [ ] 审核技术设计的合理性
- [ ] 确认30智能体12月的数据范围
- [ ] 确认指标计算公式(失业率、通胀率、GDP增长率)
- [ ] 确认经济学解释的准确性

### 审核通过后
1. 开始实施: 按 `tasks.md` 顺序开发
2. 定期同步: 更新任务进度
3. 最终验收: 端到端测试 + 功能演示

---

## 联系和反馈

如有疑问或建议,请:
1. 查看详细文档(上方导航表格)
2. 检查 `DEMO_GUIDE.md` 了解功能细节
3. 审核 `design.md` 了解技术决策

---

**提案创建者**: Claude Code
**OpenSpec版本**: 1.0
**最后更新**: 2025-10-28

---

## 附录: 文件清单

```
openspec/changes/add-economic-visualization-dashboard/
├── README.md              # 本文件 - 提案总览
├── proposal.md            # 简要提案(Why, What, Impact)
├── design.md              # 技术设计文档
├── tasks.md               # 实施任务清单(56个任务)
├── CHANGELOG.md           # 详细变更日志
├── DEMO_GUIDE.md          # 功能演示指南
└── specs/                 # 能力规范
    ├── simulation-data-export/
    │   └── spec.md        # 数据导出能力规范
    └── visualization-dashboard/
        └── spec.md        # 可视化仪表板能力规范
```

**所有文档已完成! 请审核提案并批准后开始实施。** 🚀
