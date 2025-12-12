# EconAgent 经济模拟系统 - 项目总结

## 📊 项目概述

EconAgent是一个基于智能体的经济模拟与可视化系统，通过模拟30个智能体在12个月内的经济行为，计算和展示多种宏观经济指标。

---

## ✨ 核心特性

### 1. 数据生成与指标计算分离
- **原始数据**: 固定的30个agent、12个月模拟数据（随机种子seed=42）
- **指标计算**: 独立的计算模块，可灵活添加新指标
- **优势**: 新增指标无需重新模拟，只需基于原始数据计算

### 2. 全面的经济指标体系

#### 已实现的6大核心指标:

| 指标 | 类型 | 说明 |
|-----|------|------|
| **GDP增长率** | 增长指标 | 反映经济规模变化 |
| **CPI** | 价格指标 | 消费者价格指数及增长率 |
| **利率** | 货币政策 | 借贷成本 |
| **税收收入** | 财政指标 | 政府财政收入能力 |
| **失业率** | 就业指标 | 劳动力市场健康度 |
| **基尼系数** | 分配指标 | 财富分配平等程度 |

### 3. 统一的可视化界面

每个指标都包含:
- ✅ **数据统计卡片**: 关键数值展示
- ✅ **智能趋势解读**: 自动生成的分析文本
- ✅ **交互式图表**: 平滑曲线、渐变填充、悬停提示
- ✅ **CSV导出**: 一键下载数据
- ✅ **详细说明**: 计算方法和经济含义

---

## 🏗️ 技术架构

### 架构图
```
┌─────────────────────────────────────────────────────┐
│              数据生成层 (generate_mock_data.py)       │
│  • 30个智能体                                         │
│  • 12个月模拟                                         │
│  • 固定随机种子(seed=42)                             │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│              原始数据 (simulation_data_*.json)        │
│  • agents.timeseries (财富、收入、消费、就业)         │
│  • environment.timeseries (价格、利率、税收)          │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│              指标计算层 (metrics.py)                  │
│  • calculate_unemployment_rate()                     │
│  • calculate_inflation_rate()                        │
│  • calculate_gdp_growth_rate()                       │
│  • calculate_cpi()                                   │
│  • calculate_gini_coefficient()                      │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│              API服务层 (Flask app.py)                 │
│  • GET /api/simulation-data                          │
│  • GET /api/relationship?type=phillips|okun          │
│  • GET /api/agent/<id>                               │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│              前端展示层 (React + ECharts)             │
│  • 概览模块: 6大经济指标                             │
│  • 校验模块: 经济关系分析                            │
│  • 交互式图表与数据导出                              │
└─────────────────────────────────────────────────────┘
```

### 技术栈

#### 后端
- **Python 3.11**: 核心编程语言
- **Flask**: RESTful API服务
- **NumPy**: 数值计算
- **SciPy**: 统计分析（线性回归）

#### 前端
- **React 18**: UI框架
- **Vite**: 构建工具
- **Ant Design**: UI组件库
- **ECharts**: 图表可视化
- **Axios**: HTTP客户端

---

## 📁 项目结构

```
econagent/
├── econagent_simulation/
│   ├── data/
│   │   ├── metrics.py                    # 指标计算核心模块 ⭐
│   │   ├── export.py                     # 数据导出
│   │   ├── generate_mock_data.py         # 数据生成脚本 ⭐
│   │   ├── exports/
│   │   │   └── simulation_data_*.json    # 模拟数据文件
│   │   ├── DATA_ARCHITECTURE.md          # 架构说明文档
│   │   └── README_INDICATORS.md          # 指标快速参考
│   ├── visualization/
│   │   ├── backend/
│   │   │   └── app.py                    # Flask API服务 ⭐
│   │   └── dashboard/
│   │       └── src/
│   │           └── App.jsx               # React前端主应用 ⭐
│   └── utils/
│       └── logging.py                    # 日志工具
├── CHANGELOG.md                          # 变更日志
├── SUMMARY.md                            # 本文档
└── CLAUDE.md                             # 项目指令
```

**⭐ 标记的文件为核心模块**

---

## 🚀 快速开始

### 1. 安装依赖

```bash
# 后端依赖
pip install flask flask-cors numpy scipy

# 前端依赖
cd econagent_simulation/visualization/dashboard
npm install
```

### 2. 生成数据

```bash
PYTHONPATH=/path/to/econagent:$PYTHONPATH \
python3 econagent_simulation/data/generate_mock_data.py
```

### 3. 启动后端

```bash
PYTHONPATH=/path/to/econagent:$PYTHONPATH \
python3 econagent_simulation/visualization/backend/app.py
```

后端运行在: `http://localhost:5002`

### 4. 启动前端

```bash
cd econagent_simulation/visualization/dashboard
npm run dev
```

前端运行在: `http://localhost:5173`（或Vite分配的端口）

---

## 📈 新增指标的标准流程

### 步骤1: 添加计算函数
在 `econagent_simulation/data/metrics.py` 中添加:

```python
def calculate_new_indicator(data_source: List, timestep: int) -> float:
    """计算新指标"""
    # 实现计算逻辑
    result = ...
    return result
```

### 步骤2: 集成到计算流程
在 `calculate_all_metrics()` 函数中添加:

```python
metrics_data = {
    # ... 现有指标 ...
    "new_indicator": calculate_new_indicator(data_source, timestep)
}
```

### 步骤3: 重新生成数据
```bash
PYTHONPATH=/path/to/econagent:$PYTHONPATH \
python3 econagent_simulation/data/generate_mock_data.py
```

> **注意**: 由于使用固定随机种子，原始数据保持不变，只更新计算结果。

### 步骤4: 前端可视化（可选）
在 `App.jsx` 中添加对应的展示组件。

---

## 📊 数据说明

### 当前配置
- **智能体数量**: 30个
- **模拟时长**: 12个月
- **随机种子**: 42（固定）
- **数据文件**: `simulation_data_20251105_115224.json`

### 原始数据字段

#### 智能体数据 (agents)
- `id`: 智能体ID
- `name`: 姓名
- `age`: 年龄
- `city`: 城市
- `job`: 职业
- `skill`: 技能水平
- `timeseries`: 时间序列
  - `wealth`: 财富
  - `income`: 收入
  - `consumption`: 消费
  - `employed`: 是否就业
  - `work_action`: 工作行为
  - `skill`: 技能

#### 环境数据 (environment)
- `timeseries`: 时间序列
  - `price`: 商品价格
  - `interest_rate`: 利率
  - `avg_wage`: 平均工资
  - `tax_revenue`: 税收收入

### 计算指标

所有计算指标保存在 `metrics.monthly` 数组中，每个月包含:
- `unemployment_rate`: 失业率 (%)
- `inflation_rate`: 通胀率 (%)
- `gdp_growth_rate`: GDP增长率 (%)
- `cpi`: CPI指数
- `cpi_growth_rate`: CPI增长率 (%)
- `gini_coefficient`: 基尼系数 (0-1)

---

## 🎯 关键成就

### 1. 完整的指标体系 ✅
- 6大核心经济指标
- 覆盖增长、价格、货币、财政、就业、分配

### 2. 智能趋势分析 ✅
- 自动生成趋势解读
- 包含统计分析、趋势判断、经济含义

### 3. 用户友好的界面 ✅
- 统一的布局设计
- 交互式图表
- 一键数据导出

### 4. 可扩展的架构 ✅
- 数据生成与计算分离
- 新增指标成本低
- 代码模块化清晰

### 5. 数据可复现性 ✅
- 固定随机种子(seed=42)
- 结果完全可复现
- 便于调试和验证

---

## 🔧 问题排查案例

### 案例: GDP增长率波动异常

**现象**:
- 旧数据: 第12月 GDP增长率 = +16.40%
- 新数据: 第12月 GDP增长率 = -13.77%

**原因分析**:
1. 数据是随机生成的
2. 未设置随机种子
3. 每次运行产生不同结果

**解决方案**:
添加固定随机种子 `seed=42`:
```python
random.seed(42)
np.random.seed(42)
```

**效果**:
- 数据完全可复现
- GDP增长率稳定在 +4.87%
- ✅ 问题解决

---

## 🎨 界面特色

### 颜色主题
每个指标都有专属颜色，便于识别:
- GDP增长率: 🟢 绿色 (#52c41a)
- CPI: 🔵 蓝色 (#1890ff)
- 利率: 🟣 紫色 (#722ed1)
- 税收收入: 🔷 青色 (#13c2c2)
- 失业率: 🟠 橙色 (#fa8c16)
- 基尼系数: 🔴 粉色 (#eb2f96)

### 图表特性
- 平滑曲线展示
- 渐变填充效果
- 悬停显示详细数据
- 标记重要参考线（如基尼系数合理区间）

---

## 🚧 未来规划

### 短期目标（1-2周）
- [ ] 动态模拟配置界面
- [ ] 支持自定义智能体数量和模拟时长
- [ ] 多模拟结果存储与切换

### 中期目标（1-2月）
- [ ] 更多经济指标（消费者信心、储蓄率等）
- [ ] 模拟结果对比分析
- [ ] 完整报告导出（PDF）

### 长期目标（3-6月）
- [ ] 真实经济模拟（非随机数据）
- [ ] 策略模拟（改变参数观察结果）
- [ ] 机器学习预测功能

---

## 📝 文档体系

| 文档名称 | 用途 | 路径 |
|---------|------|------|
| **SUMMARY.md** | 项目总结（本文档） | `/SUMMARY.md` |
| **CHANGELOG.md** | 变更日志 | `/CHANGELOG.md` |
| **DATA_ARCHITECTURE.md** | 架构详细说明 | `/econagent_simulation/data/DATA_ARCHITECTURE.md` |
| **README_INDICATORS.md** | 指标快速参考 | `/econagent_simulation/data/README_INDICATORS.md` |
| **FRONTEND_GUIDE.md** | 前端实现指南 | `/econagent_simulation/visualization/FRONTEND_GUIDE.md` |

---

## 💡 设计理念

1. **简单性**: 界面直观，操作简单
2. **可扩展性**: 易于添加新指标和功能
3. **可维护性**: 代码模块化，文档完善
4. **可复现性**: 固定随机种子，结果可验证
5. **专业性**: 符合经济学原理，提供专业分析

---

## 📞 联系方式

- **开发者**: Claude Code
- **项目负责人**: 刘景楠
- **最后更新**: 2025-11-05

---

## 📜 许可证

本项目为内部研究项目，版权归项目团队所有。

---

**感谢您使用 EconAgent 经济模拟系统！** 🎉
