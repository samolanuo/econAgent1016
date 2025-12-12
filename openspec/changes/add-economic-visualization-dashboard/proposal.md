# 经济模拟数据可视化仪表板

## Why

EconAgent 项目当前缺少一个综合的数据可视化和分析工具。用户需要手动分析模拟生成的数据文件（pickle、JSON），无法实时查看经济指标和智能体行为。为了提高研究效率和数据洞察能力,需要构建一个基于Web的可视化仪表板,展示30个智能体在12个月内的经济活动数据,包括失业率、通胀率、GDP增长率等关键宏观经济指标及其关系分析。

## What Changes

- **新增数据导出模块**:从模拟环境的 `dense_log` 提取并导出结构化数据(JSON格式)
- **新增Web可视化仪表板**:使用React + Ant Design构建前端界面
- **新增数据统计分析**:计算失业率、通胀率、GDP增长率等宏观指标
- **新增关系图表分析**:展示失业率与通胀率(菲利普斯曲线)、失业率与GDP增长率(奥肯定律)的关系
- **新增按月数据展示**:提供时间序列图表和月度对比分析
- **新增日志记录系统**:记录功能新增和数据处理过程

## Impact

### 受影响的能力规范
- 新增: `visualization-dashboard` - Web可视化仪表板能力
- 新增: `simulation-data-export` - 模拟数据导出能力

### 受影响的代码
- 新增: `econagent_simulation/data/export.py` - 数据导出模块
- 新增: `econagent_simulation/data/metrics.py` - 指标计算模块
- 新增: `econagent_simulation/visualization/dashboard/` - Web仪表板前端代码
- 新增: `econagent_simulation/visualization/backend/` - 后端API服务
- 新增: `econagent_simulation/utils/logging.py` - 日志记录工具

### 技术栈
- 前端: React 18.x + Ant Design 5.x + ECharts 5.x
- 后端: Flask 3.x (轻量级API服务)
- 数据处理: Pandas + NumPy
- 部署: 本地开发环境(支持未来扩展)

### 数据流
```
模拟环境(dense_log) → 数据导出(JSON) → 指标计算 → API服务 → Web仪表板
```
