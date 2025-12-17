# Agent 决策追踪系统 - 快速启动指南

## 🎯 系统已完全实现！

恭喜！`Agent 决策推理轨迹系统` 已成功实现和测试。以下是快速启动指南。

---

## 📦 已实现的内容

### ✅ 后端模块 (4个)
1. **DecisionTraceBuilder** - 决策轨迹核心构建器
2. **EventDetector** - 关键事件识别系统
3. **EnvironmentImpactAnalyzer** - 环境影响分析
4. **DecisionStyleAnalyzer** - 决策风格分类

### ✅ API 端点 (5个)
1. `GET /api/agent/{id}/decision-trace/{step}` - 获取单步决策追踪
2. `GET /api/agent/{id}/decision-trace/timeline` - 获取完整时间线
3. `GET /api/agent/{id}/decision-trace/compare` - 对比两个时间步
4. `GET /api/agent/{id}/events/{type}/decision-trace` - 获取事件追踪
5. `POST /api/decision-trace/refresh` - 刷新追踪数据

### ✅ 前端组件
- `DecisionTraceTimeline.jsx` - React 时间线可视化组件
- `DecisionTraceTimeline.css` - 完整样式表

### ✅ 测试与文档
- `test_decision_trace_system.py` - 6项集成测试（全部通过 ✅）
- `DECISION_TRACE_SYSTEM.md` - 完整系统文档

---

## 🚀 快速启动 (3步)

### 第1步: 启动后端服务器

```bash
cd /Users/liujingnan/Desktop/1212/econAgent1016
python3 -m econagent_simulation.visualization.backend.app
```

**预期输出**:
```
WARNING in flask_cors.core: CORS settings for max_age=3600 in flask_cors.CORS
 * Running on http://0.0.0.0:5002
```

### 第2步: 验证 API 工作正常

**在另一个终端中运行**:

```bash
# 健康检查
curl http://localhost:5002/api/health

# 获取一个决策追踪
curl http://localhost:5002/api/agent/0/decision-trace/5 | python3 -m json.tool | head -50
```

### 第3步: 运行集成测试（可选）

```bash
cd /Users/liujingnan/Desktop/1212/econAgent1016
python3 test_decision_trace_system.py
```

**预期输出**:
```
🎉 所有测试通过！决策追踪系统已成功实现！
```

---

## 📊 实际使用示例

### 示例 1: 获取单个时间步的决策追踪

```bash
curl "http://localhost:5002/api/agent/0/decision-trace/5"
```

**返回结构**:
```json
{
  "agent_id": "0",
  "timestep": 5,
  "event_type": "interest_rate_change",
  "decision_style": "aggressive",
  "stress_index": { "value": 0.095 },
  "decision_trace": {
    "perception": { ... },           // 🔍 感知
    "analysis": { ... },              // 🧠 分析
    "pre_decision_reasoning": { ... }, // 💭 推理
    "action": { ... },                // ✅ 决策
    "post_decision_reflection": { ... } // 🔄 反思
  }
}
```

### 示例 2: 获取 Agent 的完整时间线

```bash
curl "http://localhost:5002/api/agent/0/decision-trace/timeline?start=0&end=12"
```

**返回**: 12 个月份的完整决策追踪

### 示例 3: 对比两个时间步

```bash
curl "http://localhost:5002/api/agent/0/decision-trace/compare?step1=3&step2=7"
```

**返回**:
- 事件变化: `normal` → `interest_rate_change`
- 压力变化: `+0.003`
- 风格变化: 是否改变

### 示例 4: 获取特定事件的决策

```bash
curl "http://localhost:5002/api/agent/0/events/unemployment/decision-trace"
```

**返回**: 该 Agent 所有失业事件的决策追踪

---

## 🎨 前端集成

### React 组件使用

```jsx
import React, { useState } from 'react';
import DecisionTraceTimeline from './components/DecisionTraceTimeline';

function DecisionTraceViewer() {
  const [agentId, setAgentId] = useState(0);
  const [timestep, setTimestep] = useState(5);

  return (
    <div>
      <div>
        <label>
          Agent ID:
          <input
            type="number"
            value={agentId}
            onChange={(e) => setAgentId(e.target.value)}
          />
        </label>
        <label>
          Timestep:
          <input
            type="number"
            value={timestep}
            onChange={(e) => setTimestep(e.target.value)}
          />
        </label>
      </div>

      <DecisionTraceTimeline
        agentId={agentId}
        timestep={timestep}
      />
    </div>
  );
}

export default DecisionTraceViewer;
```

### 样式说明

组件自动展示以下 5 个阶段:

| 阶段 | 图标 | 说明 |
|------|------|------|
| 感知 | 🔍 | 环境和自身状态 |
| 分析 | 🧠 | 影响因素权重分析 |
| 推理 | 💭 | 决策过程推导 |
| 决策 | ✅ | 最终行动选择 |
| 反思 | 🔄 | 执行结果评估 |

---

## 🔍 核心数据结构

### 决策追踪完整结构

```python
{
  # 基本信息
  "agent_id": str,              # Agent ID
  "timestep": int,              # 时间步
  "event_type": str,            # 事件类型
  "decision_style": str,        # 决策风格 (conservative|balanced|aggressive)
  "stress_index": dict,         # 压力指数

  # 5阶段决策轨迹
  "decision_trace": {
    "perception": {
      "self_state": dict,       # 个体状态
      "environment": dict,      # 环境状态
      "notable_changes": list   # 关键变化
    },
    "analysis": {
      "factors": list,          # 影响因素列表
      "overall_assessment": str # 总体评估
    },
    "pre_decision_reasoning": {
      "labor_decision": dict,   # 劳动决策推导
      "consumption_decision": dict # 消费决策推导
    },
    "action": {
      "labor": float,           # 劳动时长
      "consumption": float,     # 消费支出
      "decision_summary": str   # 决策总结
    },
    "post_decision_reflection": {
      "wealth_change": float,   # 财富变化
      "skill_change": float,    # 技能增长
      "lessons": list           # 经验总结
    }
  }
}
```

---

## 🎯 关键特性说明

### 1. 压力指数 (Stress Index)

**含义**: 0-1 的数值，表示 agent 面临的环保压力

**计算公式**:
```
stress = 0.35×失业风险 + 0.15×价格压力 + 0.30×财富压力
```

**解释**:
- 高压力 (>0.60): Agent 会采取保守策略
- 中等压力 (0.35-0.60): Agent 会采取平衡策略
- 低压力 (<0.35): Agent 会采取激进策略

### 2. 影响因素分析 (Factor Analysis)

每个因素包含:
- **因素名称** (factor): unemployment_rate, wealth_income_ratio, price 等
- **实际值** (value): 该因素的具体数值
- **方向** (direction): negative|neutral|positive
- **权重** (weight): 该因素的重要程度
- **贡献度** (contribution): 对整体压力的实际贡献

### 3. 决策推理 (Pre-decision Reasoning)

**劳动决策**:
```
最终劳动时长 = 基础80小时 × 财富调整系数 × 失业恐惧系数
```

- 财富收入比<3: ×1.3（需要多工作）
- 财富收入比 3-10: ×1.0（正常工作）
- 财富收入比>10: ×0.8（可以少工作）

**消费决策** (CATS 混合模型):
```
总消费 = 收入消费 + 财富消费
- 收入消费 = 有效收入 × 收入消费率 (60%-85%)
- 财富消费 = 财富 × 财富消费率 (1%-4%)
```

### 4. 事件识别 (Event Detection)

自动识别的关键事件:
- **失业**: 从就业→失业
- **就业**: 从失业→就业
- **晋升**: L1→L2 或 L2→L3
- **价格冲击**: 价格变化超过5%
- **失业率冲击**: 失业率变化超过3%
- **利率变化**: 利率变化超过1%
- **财富危机**: 财富低于500
- **财富里程碑**: 财富达到 1000/5000/10000

---

## 💡 使用建议

### 教学用途
```python
# 展示宏观政策如何影响微观个体
# 1. 设置不同的失业率环境
# 2. 观察 agent 如何调整劳动和消费
# 3. 分析压力指数和决策风格的变化
```

### 研究用途
```python
# 分析 agent 行为规律
# 1. 获取完整时间线
# 2. 识别异常决策
# 3. 验证经济理论
# 4. 修正模型参数
```

### 调试用途
```python
# 快速定位模型问题
# 1. 查看具体的计算过程
# 2. 验证参数是否合理
# 3. 追踪决策逻辑是否正确
# 4. 找出性能瓶颈
```

---

## 📁 关键文件位置

```
econAgent1016/
├── DECISION_TRACE_SYSTEM.md          # 完整系统文档 📖
├── DECISION_TRACE_QUICKSTART.md      # 本文件
├── test_decision_trace_system.py     # 集成测试 ✅
│
├── econagent_simulation/
│   ├── agents/
│   │   └── decision/
│   │       ├── trace_builder.py      # 核心模块 ⭐
│   │       ├── event_detector.py
│   │       ├── impact_analyzer.py
│   │       └── style_analyzer.py
│   │
│   └── visualization/
│       ├── backend/
│       │   └── app.py                # 后端 API
│       └── dashboard/
│           └── src/components/
│               ├── DecisionTraceTimeline.jsx   # 前端组件
│               └── DecisionTraceTimeline.css
```

---

## ✅ 验证清单

使用以下清单验证系统状态:

- [ ] 后端服务器成功启动 (`http://localhost:5002`)
- [ ] API 健康检查通过 (`GET /api/health`)
- [ ] 能获取决策追踪数据 (`GET /api/agent/0/decision-trace/5`)
- [ ] 集成测试全部通过 (6/6)
- [ ] 前端组件能正确显示
- [ ] 可以在 React 应用中导入组件

---

## 🆘 常见问题

### Q1: 后端无法启动
**A**: 确保:
- Python 版本 ≥ 3.8
- Flask 已安装: `pip3 install flask flask-cors`
- 5002 端口未被占用: `lsof -i :5002`

### Q2: API 返回 404
**A**:
- 确认模拟数据已加载
- 查看 API 日志是否有错误
- 运行 `POST /api/decision-trace/refresh` 重新加载

### Q3: 前端组件不显示
**A**:
- 检查网络请求 (浏览器 DevTools → Network)
- 确认后端 API 地址正确
- 查看控制台错误信息

### Q4: 数据显示不完整
**A**:
- 检查模拟数据是否包含 timeseries
- 运行集成测试确认数据完整性
- 查看后端日志

---

## 🎓 学习资源

### 理解决策追踪系统
1. 📖 读 `DECISION_TRACE_SYSTEM.md` 了解架构
2. 🔬 看 `test_decision_trace_system.py` 学习 API 使用
3. 💻 查看源代码注释理解实现细节
4. 🧪 修改测试代码进行实验

### 扩展系统
1. 添加新的影响因素到 `trace_builder.py`
2. 定义新事件类型到 `event_detector.py`
3. 扩展前端组件显示更多信息
4. 实现自定义分析功能

---

## 📞 技术支持

### 问题排查步骤
1. **查看日志**: `cat /tmp/claude/tasks/*.output`
2. **测试 API**: 直接访问 API 端点
3. **运行测试**: 执行 `test_decision_trace_system.py`
4. **查看文档**: 阅读代码注释和 MD 文件

### 常用命令

```bash
# 启动后端
python3 -m econagent_simulation.visualization.backend.app

# 测试 API
curl -s http://localhost:5002/api/health

# 获取数据并格式化
curl -s http://localhost:5002/api/agent/0/decision-trace/5 | python3 -m json.tool

# 运行集成测试
python3 test_decision_trace_system.py

# 查看后端日志
tail -f econagent_simulation/logs/api.log
```

---

## 🎉 恭喜！

你现在可以:
- ✅ 查看每个 agent 的完整决策过程
- ✅ 理解宏观政策如何影响个体行为
- ✅ 识别关键决策事件
- ✅ 对比不同时期的决策变化
- ✅ 可视化决策推理轨迹

**开始探索 agent 的经济决策世界吧！** 🚀

---

**版本**: v1.0.0
**最后更新**: 2024-12-16
**状态**: ✅ 完全实现并测试通过
