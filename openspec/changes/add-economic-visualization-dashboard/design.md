# 经济模拟数据可视化仪表板 - 技术设计

## Context

EconAgent项目使用AI Economist Foundation进行经济模拟,生成智能体行为和宏观经济指标数据。当前数据存储在Python对象(env.dense_log)和pickle文件中,缺少直观的可视化工具。用户(研究人员)需要快速理解30个智能体在12个月内的经济活动模式,特别是失业率、通胀率、GDP增长率之间的关系。

### 技术约束
- 必须从现有的 `env.dense_log` 数据结构提取数据
- 前端技术栈要求使用React + Ant Design
- 需要支持本地开发环境运行
- 数据量较小(30智能体 × 12月),无需复杂的数据库

### 利益相关者
- 研究人员:需要快速理解模拟结果和经济关系
- 开发者:需要清晰的模块划分和接口定义

## Goals / Non-Goals

### Goals
- ✅ 实现30智能体12月数据的完整提取和导出
- ✅ 构建清晰直观的Web界面展示关键经济指标
- ✅ 可视化失业率与通胀率(菲利普斯曲线)、失业率与GDP增长率(奥肯定律)的关系
- ✅ 提供按月查看详细数据的功能
- ✅ 添加完善的日志记录和代码注释

### Non-Goals
- ❌ 支持实时流式数据更新(当前为静态数据分析)
- ❌ 支持多用户并发访问(单机研究工具)
- ❌ 复杂的用户权限管理
- ❌ 移动端优化(仅桌面浏览器)
- ❌ 数据库存储(使用JSON文件即可满足需求)

## Decisions

### Decision 1: 数据流架构

**选择**: 模拟环境 → JSON文件 → Flask API → React前端

**理由**:
- JSON文件作为中间存储,便于调试和数据共享
- Flask轻量级,适合小规模API服务
- 前后端分离,便于独立开发和测试

**替代方案**:
- 方案A: 直接从Python对象传递数据到前端 → 需要复杂的序列化,不便于数据持久化
- 方案B: 使用数据库(SQLite/PostgreSQL) → 对于30×12的小数据集过度设计

### Decision 2: 前端技术栈

**选择**: React 18 + Ant Design 5 + ECharts 5

**理由**:
- Ant Design提供完整的企业级UI组件库,符合用户要求
- ECharts是成熟的图表库,支持散点图、趋势线、回归分析等功能
- React组件化开发,易于维护和扩展

**替代方案**:
- 方案A: Vue + Element Plus → 团队可能不熟悉Vue生态
- 方案B: 纯HTML+jQuery → 缺少组件化能力,代码难以维护

### Decision 3: 指标计算位置

**选择**: 在数据导出阶段预计算所有宏观指标

**理由**:
- 数据量小,计算开销可忽略
- 前端直接使用预计算结果,减少API延迟
- 便于数据验证和调试

**替代方案**:
- 方案A: 在API层实时计算 → 增加API响应时间
- 方案B: 在前端计算 → 增加前端逻辑复杂度,不便于复用

### Decision 4: 线性回归计算

**选择**: 使用NumPy/SciPy在后端计算,结果通过API返回

**理由**:
- Python科学计算库成熟可靠
- 前端无需引入复杂的数学库
- 便于单元测试和精度验证

### Decision 5: 目录结构

**选择**: 遵循项目现有的双模块设计,在 `econagent_simulation/` 下新增子模块

```
econagent_simulation/
├── data/
│   ├── export.py          # 数据导出函数
│   ├── metrics.py         # 指标计算
│   └── exports/           # 导出JSON文件存储目录
├── visualization/
│   ├── backend/
│   │   ├── app.py         # Flask应用
│   │   └── api.py         # API路由
│   └── dashboard/         # React前端项目
│       ├── src/
│       ├── package.json
│       └── public/
└── utils/
    └── logging.py         # 日志工具
```

**理由**:
- 符合项目规范(核心引擎只读,业务扩展在simulation层)
- 清晰的职责划分(data/导出, visualization/展示)
- 便于未来扩展其他可视化功能

## Architecture Overview

### 系统组件图

```
┌─────────────────────────────────────────────────────────────┐
│                    EconAgent 核心模拟引擎                      │
│          (econagent_core/simulate.py + AI Economist)         │
└─────────────────────┬───────────────────────────────────────┘
                      │ env.dense_log
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              数据导出模块 (data/export.py)                    │
│  - extract_from_dense_log()                                 │
│  - calculate_metrics()                                      │
│  - export_to_json()                                         │
└─────────────────────┬───────────────────────────────────────┘
                      │ simulation_data.json
                      ▼
┌─────────────────────────────────────────────────────────────┐
│          Flask API 后端 (visualization/backend/app.py)       │
│  - GET /api/simulation-data                                 │
│  - GET /api/relationship?type=phillips|okun                 │
│  - GET /api/agent/:id                                       │
└─────────────────────┬───────────────────────────────────────┘
                      │ HTTP JSON
                      ▼
┌─────────────────────────────────────────────────────────────┐
│        React + Ant Design 前端 (dashboard/)                  │
│  - Overview Page (概览)                                      │
│  - Relationship Charts (关系图表)                            │
│  - Monthly Analysis (按月分析)                               │
│  - Agent Details (智能体详情)                                │
└─────────────────────────────────────────────────────────────┘
```

### 数据模型

#### JSON导出数据结构
```json
{
  "metadata": {
    "num_agents": 30,
    "num_timesteps": 12,
    "start_time": "2020-01",
    "end_time": "2020-12"
  },
  "agents": [
    {
      "id": "0",
      "name": "Alice",
      "age": 35,
      "city": "New York",
      "job": "Engineer",
      "timeseries": [
        {
          "timestep": 0,
          "wealth": 5000,
          "income": 3000,
          "consumption": 2000,
          "employed": true,
          "work_action": 1
        }
        // ... 12个月数据
      ]
    }
    // ... 30个智能体
  ],
  "environment": {
    "timeseries": [
      {
        "timestep": 0,
        "price": 1.0,
        "interest_rate": 0.05,
        "avg_wage": 2500,
        "tax_revenue": 50000
      }
      // ... 12个月数据
    ]
  },
  "metrics": {
    "monthly": [
      {
        "timestep": 0,
        "unemployment_rate": 10.0,
        "inflation_rate": 0.0,
        "gdp_growth_rate": 0.0
      }
      // ... 12个月数据
    ]
  }
}
```

## Risks / Trade-offs

### Risk 1: dense_log数据结构变化
- **风险**: AI Economist Foundation更新导致 `env.dense_log` 结构变化
- **缓解**: 在导出模块中添加数据验证和版本检查,记录警告日志

### Risk 2: 模拟数据不足12个月
- **风险**: 模拟运行中断,实际数据少于12个月
- **缓解**: 导出模块支持可变长度数据,前端动态适配数据点数量

### Risk 3: 前端图表性能
- **风险**: ECharts渲染大量数据点时性能下降
- **缓解**: 当前仅12个数据点,性能无忧;未来如需扩展,可使用数据采样或虚拟滚动

### Trade-off 1: 预计算 vs 实时计算
- **选择**: 预计算所有指标
- **优点**: API响应快,前端逻辑简单
- **缺点**: 修改指标计算公式需重新导出数据
- **评估**: 对于研究工具,离线批处理模式更合适

### Trade-off 2: 文件存储 vs 数据库
- **选择**: JSON文件存储
- **优点**: 简单,易于调试和共享
- **缺点**: 不支持复杂查询和并发写入
- **评估**: 当前数据规模和使用场景下,文件存储完全满足需求

## Migration Plan

本变更为新增功能,无需迁移现有数据或代码。

### 安装步骤
1. 创建目录结构: `econagent_simulation/data/`, `econagent_simulation/visualization/`
2. 安装Python依赖: `pip install flask pandas scipy`
3. 初始化React项目: `cd visualization/dashboard && npm create vite@latest . -- --template react`
4. 安装前端依赖: `npm install antd echarts axios`
5. 配置后端CORS支持(开发环境)

### 使用流程
1. 运行模拟: `python econagent_core/simulate.py --num_agents 30 --episode_length 12`
2. 导出数据: `python -m econagent_simulation.data.export --env-path <path_to_env_pickle>`
3. 启动后端: `python econagent_simulation/visualization/backend/app.py`
4. 启动前端: `cd econagent_simulation/visualization/dashboard && npm run dev`
5. 访问仪表板: `http://localhost:3000`

### 回滚计划
- 如有问题,直接删除 `econagent_simulation/` 下的新增模块
- 核心模拟功能不受影响(零侵入设计)

## Open Questions

### Q1: 是否需要支持多个模拟结果对比?
- **现状**: 当前设计仅支持单次模拟结果展示
- **建议**: 暂不支持,可作为未来扩展功能(v1.2.0)

### Q2: 前端部署方式?
- **现状**: 开发环境使用Vite dev server
- **建议**: 后续可构建静态文件,通过Flask提供或部署到Nginx

### Q3: 日志级别和输出目标?
- **现状**: 未明确规定
- **建议**: INFO级别,输出到 `econagent_simulation/logs/dashboard.log` 和控制台

### Q4: 图表导出功能?
- **现状**: 未包含在当前需求中
- **建议**: ECharts内置导出功能(PNG/SVG),可直接使用,无需额外开发
