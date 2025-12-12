# 经济指标说明

## 快速参考

### 当前数据配置
- **智能体数量**: 30个
- **模拟时长**: 12个月
- **随机种子**: 42（固定，确保可复现）

### 新增指标标准流程（3步）

```bash
# 1. 在 metrics.py 中添加计算函数
def calculate_new_indicator(data, timestep):
    # 实现计算逻辑
    return result

# 2. 在 calculate_all_metrics() 中添加指标
metrics_data["new_indicator"] = calculate_new_indicator(data, timestep)

# 3. 重新生成数据（原始数据不变，只更新计算结果）
PYTHONPATH=/path/to/econagent:$PYTHONPATH python3 generate_mock_data.py
```

### 已实现的指标列表

| 序号 | 指标名称 | 字段名 | 单位 | 说明 |
|-----|---------|--------|------|------|
| 1 | 失业率 | `unemployment_rate` | % | 失业人数/总人数 |
| 2 | 通胀率 | `inflation_rate` | % | 价格环比增长率 |
| 3 | GDP增长率 | `gdp_growth_rate` | % | 总收入环比增长率 |
| 4 | CPI | `cpi` | 指数 | 消费者价格指数(基期=100) |
| 5 | CPI增长率 | `cpi_growth_rate` | % | CPI环比增长率 |
| 6 | 基尼系数 | `gini_coefficient` | 0-1 | 财富分配不平等程度 |

### 环境变量（可直接使用）

| 字段名 | 说明 | 单位 |
|-------|------|------|
| `interest_rate` | 利率 | 小数(需×100转百分比) |
| `tax_revenue` | 税收收入 | 货币单位 |
| `price` | 商品价格 | 货币单位 |
| `avg_wage` | 平均工资 | 货币单位 |

---

## 重要提示

### ✅ 优势
- **无需重新模拟**: 新增指标只需计算，原始agent行为数据保持不变
- **数据可复现**: 固定随机种子(seed=42)
- **计算独立**: 每个指标计算相互独立

### ⚠️ 注意事项
1. 新增指标必须基于已有的原始数据字段
2. 如需新的原始数据字段，需修改 `generate_mock_data.py`
3. 重新生成数据会覆盖旧文件，但由于随机种子固定，原始数据一致

---

## 未来计划
- [ ] 动态模拟配置界面
- [ ] 支持多组模拟结果对比
- [ ] 自定义智能体数量和模拟时长
- [ ] 模拟参数可视化配置

---

**详细文档**: 参见 [DATA_ARCHITECTURE.md](./DATA_ARCHITECTURE.md)
