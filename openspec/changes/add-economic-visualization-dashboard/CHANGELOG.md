# 变更日志 - 经济模拟数据可视化仪表板

## 变更信息

- **变更ID**: `add-economic-visualization-dashboard`
- **创建日期**: 2025-10-28
- **状态**: 提案阶段 (待审核)
- **优先级**: 高
- **影响范围**: 新增功能模块

## 变更概述

本次变更为EconAgent项目新增一个综合的数据可视化仪表板系统,用于展示和分析30个智能体在12个月内的经济模拟数据,包括失业率、通胀率、GDP增长率等宏观经济指标,以及它们之间的关系(菲利普斯曲线和奥肯定律)。

## 核心功能

### 1. 数据导出模块 (`simulation-data-export`)
- 从AI Economist Foundation的 `dense_log` 提取完整模拟数据
- 导出为结构化JSON格式
- 计算关键宏观经济指标(失业率、通胀率、GDP增长率)
- 提供Python API接口供模拟脚本调用
- 完整的日志记录和错误处理

### 2. Web可视化仪表板 (`visualization-dashboard`)
- **技术栈**: React 18 + Ant Design 5 + ECharts 5
- **后端API**: Flask 3.x
- **页面功能**:
  - 概览页面: 基础统计卡片 + 月度趋势图
  - 关系图表页面: 菲利普斯曲线 + 奥肯定律散点图和回归分析
  - 按月分析页面: 选择特定月份查看详细数据
  - 智能体详情页面: 个体数据表格和时间序列图

## 新增能力规范

### `simulation-data-export` 规范
位置: `openspec/changes/add-economic-visualization-dashboard/specs/simulation-data-export/spec.md`

**主要需求**:
1. 从模拟环境提取数据
2. 导出结构化JSON数据
3. 计算宏观经济指标
4. 数据导出日志记录
5. 数据导出API接口

### `visualization-dashboard` 规范
位置: `openspec/changes/add-economic-visualization-dashboard/specs/visualization-dashboard/spec.md`

**主要需求**:
1. Web仪表板界面框架
2. 概览页面展示
3. 失业率与通胀率关系图(菲利普斯曲线)
4. 失业率与GDP增长率关系图(奥肯定律)
5. 按月数据详细展示
6. 智能体个体数据展示
7. 后端API数据接口
8. 日志和功能标注

## 技术设计亮点

### 架构设计
- **数据流**: 模拟环境 → JSON文件 → Flask API → React前端
- **模块划分**: 遵循项目的双模块设计原则,所有新增代码在 `econagent_simulation/` 下
- **职责分离**: 数据处理、API服务、前端展示清晰分离

### 关键技术决策
1. **JSON文件存储**: 小数据量下简单高效,便于调试和共享
2. **预计算指标**: 在导出阶段计算所有宏观指标,减少API延迟
3. **线性回归在后端**: 利用Python科学计算库,避免前端复杂逻辑
4. **Ant Design风格**: 符合用户要求,提供企业级UI体验

### 经济学可视化
1. **菲利普斯曲线**: 展示失业率与通胀率的短期权衡关系
   - 散点图 + 线性回归趋势线
   - 计算相关系数和R²值
   - 提供经济学解释和政策建议

2. **奥肯定律**: 展示失业率与GDP增长率的负相关关系
   - 散点图 + 线性回归趋势线
   - 计算奥肯系数
   - 提供经济学解释和政策建议

## 新增文件清单

### Python后端模块
```
econagent_simulation/
├── data/
│   ├── __init__.py
│   ├── export.py          # 数据提取和导出
│   ├── metrics.py         # 指标计算
│   └── exports/           # JSON文件存储目录
├── visualization/
│   ├── __init__.py
│   └── backend/
│       ├── __init__.py
│       ├── app.py         # Flask应用主文件
│       └── api.py         # API路由定义
└── utils/
    ├── __init__.py
    └── logging.py         # 统一日志管理
```

### React前端项目
```
econagent_simulation/visualization/dashboard/
├── src/
│   ├── App.jsx            # 主应用和路由
│   ├── main.jsx           # 入口文件
│   ├── layouts/
│   │   └── MainLayout.jsx # 主布局(导航栏+侧边栏)
│   ├── pages/
│   │   ├── Overview.jsx   # 概览页面
│   │   ├── Relationships.jsx  # 关系图表页面
│   │   ├── MonthlyAnalysis.jsx  # 按月分析页面
│   │   └── AgentDetails.jsx  # 智能体详情页面
│   ├── components/
│   │   ├── PhillipsCurve.jsx  # 菲利普斯曲线组件
│   │   ├── OkunLaw.jsx        # 奥肯定律组件
│   │   └── AgentModal.jsx     # 智能体详情模态框
│   └── services/
│       └── api.js         # API调用封装
├── package.json
└── vite.config.js
```

### 配置和脚本
```
scripts/
├── start_backend.sh       # 启动Flask服务
├── start_frontend.sh      # 启动React开发服务器
└── export_data.sh         # 快捷数据导出脚本
```

## 实施任务

共56个实施任务,分为16个主要阶段:

1. 环境准备和目录结构搭建 (5个任务)
2. 数据导出模块实现 (5个任务)
3. 日志工具实现 (2个任务)
4. 后端API实现 (5个任务)
5. 前端项目初始化 (4个任务)
6. 前端布局和路由 (2个任务)
7. 前端页面实现 - 概览页面 (3个任务)
8. 前端页面实现 - 关系图表页面 (4个任务)
9. 前端页面实现 - 按月分析页面 (3个任务)
10. 前端页面实现 - 智能体详情页面 (3个任务)
11. 前端数据服务层 (2个任务)
12. 测试和验证 (4个任务)
13. 文档和注释 (4个任务)
14. 日志和功能标注 (2个任务)
15. 部署准备 (3个任务)
16. 最终验收 (5个任务)

详细任务清单参见: `tasks.md`

## 验证状态

- ✅ OpenSpec结构验证通过
- ✅ 规范格式验证通过
- ✅ Scenario格式检查通过
- ✅ 所有需求包含至少一个场景

验证命令: `openspec validate add-economic-visualization-dashboard --strict`
验证结果: **PASSED**

## 依赖关系

### Python依赖(新增)
```
flask>=3.0.0
flask-cors>=4.0.0
pandas>=2.0.0
scipy>=1.10.0
```

### Node.js依赖(新增)
```json
{
  "antd": "^5.0.0",
  "echarts": "^5.4.0",
  "echarts-for-react": "^3.0.0",
  "axios": "^1.6.0",
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "react-router-dom": "^6.20.0"
}
```

## 风险和缓解措施

### Risk 1: dense_log数据结构变化
- **缓解**: 数据验证和版本检查,记录警告日志

### Risk 2: 模拟数据不足12个月
- **缓解**: 支持可变长度数据,前端动态适配

### Risk 3: 前端图表性能
- **缓解**: 当前数据量小(12个点),性能无忧

## 后续扩展建议

### v1.2.0 (未来)
- [ ] 支持多个模拟结果对比
- [ ] 图表导出为PNG/SVG/PDF
- [ ] 前端静态构建和生产部署
- [ ] 支持更多经济关系分析(储蓄率与投资、税率与收入分配等)

### v2.0.0 (未来)
- [ ] 实时流式数据更新
- [ ] 分布式模拟结果聚合
- [ ] 交互式参数调整和重新模拟
- [ ] 机器学习模型集成(预测失业率趋势等)

## 参考资料

### 经济学理论
- **菲利普斯曲线**: 描述失业率与通胀率短期权衡关系的经济模型
- **奥肯定律**: 描述失业率变化与GDP增长之间负相关关系的经验规律

### 技术文档
- [AI Economist Foundation](https://github.com/MaciejMacko/ai-economist)
- [React Documentation](https://react.dev)
- [Ant Design](https://ant.design)
- [ECharts](https://echarts.apache.org)
- [Flask](https://flask.palletsprojects.com)

## 审核检查清单

提交前确认:
- [x] proposal.md 描述了Why, What Changes, Impact
- [x] design.md 包含技术决策和架构说明
- [x] tasks.md 列出了详细的实施步骤(56个任务)
- [x] specs/ 下有2个能力规范(simulation-data-export, visualization-dashboard)
- [x] 所有Requirement包含至少一个Scenario
- [x] Scenario使用 `#### Scenario:` 格式
- [x] 运行 `openspec validate --strict` 通过
- [x] 代码注释标注功能新增日期和目的
- [x] 日志记录系统已纳入规范

## 下一步行动

1. **等待审核**: 请审核本提案的合理性和完整性
2. **确认需求**: 确认30智能体12月的数据范围和指标定义
3. **开始实施**: 审核通过后,按 `tasks.md` 顺序开始开发
4. **定期同步**: 开发过程中定期更新任务进度

---

**创建者**: Claude Code
**最后更新**: 2025-10-28
**OpenSpec版本**: 1.0
