# 数据架构说明文档

## 当前架构设计

### 核心原则
**数据生成与指标计算分离**：模拟数据和指标计算是两个独立的步骤，新增指标时只需修改计算逻辑，无需重新模拟。

---

## 当前实现

### 1. 数据生成层 (`generate_mock_data.py`)

#### 功能
生成固定的模拟数据，包含智能体行为和环境变量。

#### 数据规格
- **智能体数量**: 30个
- **模拟时长**: 12个月
- **随机种子**: 42（确保数据可复现）

#### 生成的原始数据
```python
{
  "agents": [
    {
      "id": "0",
      "name": "Alice",
      "timeseries": [
        {
          "timestep": 0,
          "wealth": 7500.0,      # 财富
          "income": 3000.0,      # 收入
          "consumption": 2000.0,  # 消费
          "employed": true,       # 就业状态
          ...
        }
      ]
    }
  ],
  "environment": {
    "timeseries": [
      {
        "timestep": 0,
        "price": 1.0,           # 价格
        "interest_rate": 0.05,  # 利率
        "avg_wage": 3200.0,     # 平均工资
        "tax_revenue": 12000.0  # 税收收入
      }
    ]
  }
}
```

---

### 2. 指标计算层 (`metrics.py`)

#### 功能
基于原始模拟数据计算各种经济指标。

#### 当前支持的指标

| 指标名称 | 计算函数 | 数据来源 | 说明 |
|---------|---------|---------|------|
| **失业率** | `calculate_unemployment_rate()` | agents.timeseries.employed | 失业人数/总人数 × 100% |
| **通胀率** | `calculate_inflation_rate()` | environment.price | (本期价格-上期价格)/上期价格 × 100% |
| **GDP增长率** | `calculate_gdp_growth_rate()` | agents.timeseries.income | (本期总收入-上期总收入)/上期总收入 × 100% |
| **CPI** | `calculate_cpi()` | environment.price | 100 × (当期价格/基期价格) |
| **CPI增长率** | `calculate_cpi_growth_rate()` | 计算出的CPI序列 | (本期CPI-上期CPI)/上期CPI × 100% |
| **基尼系数** | `calculate_gini_coefficient()` | agents.timeseries.wealth | 财富分配不平等程度，0-1之间 |

#### 计算流程
```
原始数据 → calculate_all_metrics() →
  ├─ calculate_unemployment_rate()
  ├─ calculate_inflation_rate()
  ├─ calculate_gdp_growth_rate()
  ├─ calculate_cpi()
  ├─ calculate_cpi_growth_rate()
  └─ calculate_gini_coefficient()
    → 输出包含所有指标的月度数据
```

---

### 3. 新增指标的标准流程

当需要新增一个经济指标时，**只需修改指标计算层**，无需重新生成模拟数据。

#### 步骤：

**步骤1**: 在 `metrics.py` 中添加新的计算函数

```python
def calculate_new_indicator(data_source: List, timestep: int) -> float:
    """
    计算新指标

    Args:
        data_source: 数据源（agents或environment）
        timestep: 时间步

    Returns:
        float: 计算结果
    """
    # 实现计算逻辑
    pass
```

**步骤2**: 在 `calculate_all_metrics()` 中调用新函数

```python
def calculate_all_metrics(data: Dict[str, Any]) -> Dict[str, List[Dict]]:
    # ... 现有代码 ...

    for timestep in range(num_timesteps):
        metrics_data = {
            # ... 现有指标 ...
            "new_indicator": calculate_new_indicator(data_source, timestep)
        }
```

**步骤3**: 重新生成数据文件（调用 `generate_mock_data.py`）

```bash
PYTHONPATH=/path/to/econagent:$PYTHONPATH python3 econagent_simulation/data/generate_mock_data.py
```

> **注意**: 由于使用固定随机种子(seed=42)，重新生成的原始数据（agents行为、环境变量）保持不变，但会包含新计算的指标。

**步骤4**: 在前端添加可视化组件（可选）

---

## 已实现的指标示例

### 示例1: CPI指标
- **需求**: 展示消费者价格指数
- **实现方式**:
  - 添加 `calculate_cpi()` 函数
  - 基于已有的 `environment.price` 数据计算
  - 无需修改数据生成逻辑

### 示例2: 基尼系数
- **需求**: 衡量财富分配不平等程度
- **实现方式**:
  - 添加 `calculate_gini_coefficient()` 函数
  - 基于已有的 `agents.timeseries.wealth` 数据计算
  - 无需修改数据生成逻辑

---

## 未来规划

### 模拟模块（待实现）
根据您的需求，后续将实现**动态模拟配置**功能：

#### 规划功能：
1. **可配置的模拟参数**
   - 智能体数量（当前固定30）
   - 模拟时长（当前固定12个月）
   - 随机种子（当前固定42）
   - 其他模拟参数

2. **模拟控制界面**
   - 在前端添加模拟配置面板
   - 用户可自定义模拟参数
   - 点击"开始模拟"按钮触发新的模拟

3. **API接口**
   ```python
   POST /api/simulate
   Body: {
     "num_agents": 50,
     "num_timesteps": 24,
     "seed": 123,
     "parameters": {...}
   }
   Response: {
     "simulation_id": "xxx",
     "status": "running"
   }
   ```

4. **数据管理**
   - 支持多个模拟结果的存储
   - 可切换查看不同模拟结果
   - 比较不同参数下的模拟结果

#### 架构优势：
- **灵活性**: 用户可根据需求动态调整模拟参数
- **可扩展性**: 新增指标仍然只需修改计算层
- **可复现性**: 通过保存模拟参数和种子，结果可完全复现

---

## 技术栈

### 后端
- **数据生成**: Python + random/numpy
- **指标计算**: Python + numpy/scipy
- **API服务**: Flask

### 前端
- **框架**: React + Vite
- **UI组件**: Ant Design
- **图表库**: ECharts (echarts-for-react)
- **数据请求**: Axios

### 数据流
```
generate_mock_data.py (数据生成)
    ↓
simulation_data_*.json (原始数据)
    ↓
metrics.py (指标计算)
    ↓
Flask API (数据服务)
    ↓
React前端 (数据展示)
```

---

## 文件结构

```
econagent_simulation/
├── data/
│   ├── metrics.py              # 指标计算模块
│   ├── export.py               # 数据导出模块
│   ├── generate_mock_data.py   # 模拟数据生成脚本
│   ├── exports/                # 导出的数据文件
│   │   └── simulation_data_*.json
│   └── DATA_ARCHITECTURE.md    # 本文档
├── visualization/
│   ├── backend/
│   │   └── app.py              # Flask API服务
│   └── dashboard/
│       └── src/
│           └── App.jsx          # React前端主应用
└── utils/
    └── logging.py              # 日志工具
```

---

## 注意事项

### 当前约束
1. **固定数据集**: 所有指标基于同一组30个agent、12个月的模拟数据
2. **随机种子固定**: seed=42，确保数据可复现
3. **指标添加成本低**: 新增指标只需修改计算函数，无需重新模拟

### 最佳实践
1. **新增指标前**: 先确认原始数据中是否包含所需字段
2. **计算函数**: 保持函数独立性，便于单元测试
3. **日志记录**: 在计算过程中记录关键信息
4. **错误处理**: 处理边界情况（如除零、空数据等）

---

## 版本历史

| 日期 | 版本 | 变更说明 |
|------|------|---------|
| 2025-11-05 | v1.0 | 初始版本，记录当前架构 |
| 2025-11-05 | v1.1 | 添加固定随机种子(seed=42) |
| 2025-11-05 | v1.2 | 新增CPI指标 |
| 2025-11-05 | v1.3 | 新增基尼系数指标 |

---

## 联系方式

如有问题或建议，请联系开发团队。

**文档维护**: Claude Code
**最后更新**: 2025-11-05
