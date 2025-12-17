# Agent 决策推理轨迹系统 (Decision Reasoning Trace System)

## 📋 系统概述

本系统为 EconAgent 经济模拟平台新增了**决策推理轨迹**功能，能够显式展示每个 agent 在每个时间步的决策依据、影响因素、推理逻辑和执行结果。

### 核心特性

✅ **可计算性**: 所有展示内容基于可追溯的计算逻辑
✅ **结构化**: 完整的 JSON 数据结构，支持前后端分离
✅ **多维度**: 感知 → 分析 → 推理 → 决策 → 反思 五阶段完整流程
✅ **事件驱动**: 自动识别失业、晋升、价格冲击等关键事件
✅ **权重量化**: 每个影响因素都有明确的权重和贡献度

---

## 🏗️ 系统架构

### 后端模块 (Backend Modules)

```
econagent_simulation/agents/decision/
├── trace_builder.py          # 决策轨迹构建器 (核心)
├── event_detector.py          # 事件检测器
├── impact_analyzer.py         # 环境影响分析器
└── style_analyzer.py          # 决策风格分析器
```

#### 1. DecisionTraceBuilder (决策轨迹构建器)

**职责**: 为每个 agent 的每个 timestep 构建完整的决策推理轨迹

**核心方法**:
- `build_trace()`: 构建决策前的轨迹（感知、分析、推理、决策）
- `build_post_reflection()`: 构建决策后的反思（执行结果）
- `get_trace()`: 获取特定 agent 和 timestep 的轨迹
- `get_agent_timeline()`: 获取 agent 的完整时间线

**数据结构**:
```python
{
  "agent_id": "0",
  "timestep": 5,
  "event_type": "interest_rate_change",
  "decision_style": "aggressive",
  "stress_index": { "value": 0.095, ... },
  "decision_trace": {
    "perception": { ... },          # 感知阶段
    "analysis": { ... },             # 分析阶段
    "pre_decision_reasoning": { ... }, # 推理阶段
    "action": { ... },               # 决策阶段
    "post_decision_reflection": { ... } # 反思阶段
  }
}
```

#### 2. EventDetector (事件检测器)

**职责**: 识别 agent 决策过程中的关键事件

**检测事件类型**:
- `unemployment`: 失业事件
- `re_employment`: 重新就业
- `promotion`: 职业晋升（L1→L2→L3）
- `price_shock`: 价格冲击（变化>5%）
- `unemployment_shock`: 失业率冲击（变化>3%）
- `interest_rate_change`: 利率变化（变化>1%）
- `wealth_crisis`: 财富危机（财富<500）
- `wealth_milestone_X`: 财富里程碑（1000/5000/10000）

**核心方法**:
- `detect_events()`: 检测当前时间步的所有事件
- `get_primary_event()`: 从多个事件中选择最重要的事件
- `get_events_by_type()`: 获取特定类型事件发生的时间步

#### 3. EnvironmentImpactAnalyzer (环境影响分析器)

**职责**: 分析宏观变量对个体决策的影响

**核心功能**:
- 量化宏观变量（失业率、价格、利率）对决策参数的影响
- 构建影响路径：`宏观变量 → 机制 → 决策参数 → 行动`
- 识别主导因素

**示例影响路径**:
```
失业率 12% → 失业风险增加 → 劳动时长 × 1.06 → 工作时间增加
```

#### 4. DecisionStyleAnalyzer (决策风格分析器)

**职责**: 分析 agent 的决策风格

**决策风格分类**:
- **conservative (保守型)**: 高储蓄、低消费、规避风险
- **balanced (平衡型)**: 适度储蓄和消费
- **aggressive (激进型)**: 高消费、低储蓄、承担风险

**分析维度**:
- 压力指数 (stress_index)
- 储蓄率
- 劳动强度
- 风险承担得分

---

### API 端点 (API Endpoints)

服务器地址: `http://localhost:5002`

#### 1. 获取单个决策追踪
```http
GET /api/agent/{agent_id}/decision-trace/{step}
```

**示例**:
```bash
curl http://localhost:5002/api/agent/0/decision-trace/5
```

**响应**: 完整的决策推理轨迹数据

#### 2. 获取决策追踪时间线
```http
GET /api/agent/{agent_id}/decision-trace/timeline?start=0&end=12
```

**示例**:
```bash
curl "http://localhost:5002/api/agent/0/decision-trace/timeline?start=0&end=12"
```

**响应**: agent 的完整决策轨迹时间线

#### 3. 对比两个时间步
```http
GET /api/agent/{agent_id}/decision-trace/compare?step1=3&step2=7
```

**示例**:
```bash
curl "http://localhost:5002/api/agent/0/decision-trace/compare?step1=3&step2=7"
```

**响应**: 两个时间步的对比数据（事件变化、压力变化、风格变化）

#### 4. 获取特定事件类型的追踪
```http
GET /api/agent/{agent_id}/events/{event_type}/decision-trace
```

**示例**:
```bash
curl http://localhost:5002/api/agent/0/events/unemployment/decision-trace
```

**响应**: 该 agent 所有失业事件的决策追踪

#### 5. 刷新决策追踪数据
```http
POST /api/decision-trace/refresh
```

**示例**:
```bash
curl -X POST http://localhost:5002/api/decision-trace/refresh
```

---

### 前端组件 (Frontend Components)

```
dashboard/src/components/
├── DecisionTraceTimeline.jsx   # 时间线可视化组件
└── DecisionTraceTimeline.css   # 样式文件
```

#### DecisionTraceTimeline 组件

**功能**: 时间线展开式可视化

**Props**:
- `agentId`: Agent ID
- `timestep`: 时间步

**显示内容**:
1. 🔍 **感知阶段**: 个体状态 + 环境状态 + 关键变化
2. 🧠 **分析阶段**: 影响因素分析 + 权重可视化 + 总体评估
3. 💭 **推理阶段**: 劳动决策推导 + 消费决策推导
4. ✅ **决策阶段**: 最终行动 + 预期结果
5. 🔄 **执行结果**: 财富变化 + 技能增长 + 经验总结

**使用示例**:
```jsx
import DecisionTraceTimeline from './components/DecisionTraceTimeline';

<DecisionTraceTimeline agentId="0" timestep={5} />
```

---

## 🚀 快速开始

### 1. 启动后端服务器

```bash
cd /path/to/econAgent1016
python3 -m econagent_simulation.visualization.backend.app
```

服务器将在 `http://localhost:5002` 启动

### 2. 测试 API

```bash
# 测试健康状态
curl http://localhost:5002/api/health

# 获取决策追踪
curl http://localhost:5002/api/agent/0/decision-trace/5 | python3 -m json.tool

# 获取时间线
curl http://localhost:5002/api/agent/0/decision-trace/timeline
```

### 3. 运行集成测试

```bash
python3 test_decision_trace_system.py
```

预期输出:
```
🎉 所有测试通过！决策追踪系统已成功实现！
```

### 4. 前端集成

```jsx
// 在你的 React 应用中导入组件
import DecisionTraceTimeline from './components/DecisionTraceTimeline';

function App() {
  const [selectedAgent, setSelectedAgent] = useState(0);
  const [selectedStep, setSelectedStep] = useState(5);

  return (
    <div>
      <DecisionTraceTimeline
        agentId={selectedAgent}
        timestep={selectedStep}
      />
    </div>
  );
}
```

---

## 📊 数据示例

### 完整决策追踪示例

```json
{
  "agent_id": "0",
  "timestep": 5,
  "event_type": "interest_rate_change",
  "decision_style": "aggressive",
  "stress_index": {
    "value": 0.095,
    "components": {
      "unemployment_stress": 0.000,
      "price_stress": 0.015,
      "wealth_stress": 0.000
    },
    "interpretation": "低压力环境"
  },
  "decision_trace": {
    "perception": {
      "self_state": {
        "wealth": 793.94,
        "income": 136.75,
        "skill": 1.709,
        "career_level": "L3",
        "wealth_income_ratio": 5.80,
        "employed": true
      },
      "environment": {
        "price": 0.898,
        "interest_rate": 0.014,
        "unemployment_rate": 0.027,
        "tax_rate": 0.15
      },
      "notable_changes": []
    },
    "analysis": {
      "factors": [
        {
          "factor": "unemployment_rate",
          "value": 0.027,
          "direction": "neutral",
          "weight": 0.35,
          "contribution": -0.011,
          "explanation": "失业率2.7%，处于正常阈值。技能1.71可降低50.0%失业风险。总体风险系数：-0.011。"
        },
        {
          "factor": "wealth_income_ratio",
          "value": 5.80,
          "direction": "neutral",
          "weight": 0.30,
          "contribution": 0.0,
          "explanation": "财富收入比5.80，高于安全阈值3.0。财富充足，可适度消费。"
        }
      ],
      "overall_assessment": "宏观环境稳定，经济状况良好，适合采取平衡策略"
    },
    "pre_decision_reasoning": {
      "labor_decision": {
        "base_labor": 80.0,
        "adjustments": [
          {
            "reason": "财富收入比调整",
            "multiplier": 1.0,
            "explanation": "财富收入比5.80 ∈ [3, 10]，中等财富，正常工作"
          }
        ],
        "calculation": "80 × 1.00 × 1.014 = 81.1",
        "final_labor": 81.1,
        "summary": "基础80小时，通过财富和失业调整至81.1小时"
      },
      "consumption_decision": {
        "model": "CATS混合消费模型 (v2)",
        "income_consumption": {
          "effective_income": 136.75,
          "rate": 0.60,
          "amount": 82.05,
          "reasoning": "高收入(>150)，消费比例低(60%)"
        },
        "wealth_consumption": {
          "wealth": 793.94,
          "rate": 0.02,
          "amount": 15.88,
          "reasoning": "财富收入比5.80∈[5,10]，较高财富，可以享受(3%)"
        },
        "total_consumption": 97.93
      }
    },
    "action": {
      "labor": 80.0,
      "consumption": 97.06,
      "expected_income": 136.75,
      "expected_savings": 19.18,
      "decision_summary": "采取低强度工作策略(80小时)，平衡消费策略(97消费)，预期储蓄19"
    },
    "post_decision_reflection": {
      "wealth_change": 20.38,
      "skill_change": 0.009,
      "income_change": 0.0,
      "outcome_evaluation": {
        "employment_maintained": true,
        "wealth_increased": true,
        "skill_improved": true
      },
      "lessons": [
        "成功增加储蓄20，财务状况改善",
        "技能增长0.0088，职业发展进步"
      ]
    }
  }
}
```

---

## 🔬 技术细节

### 压力指数计算公式

```python
stress_index = w1 × unemployment_stress + w2 × price_stress + w3 × wealth_stress

其中:
- unemployment_stress = min(unemployment_rate / 0.1, 1.0) × 0.35
- price_stress = max(0, (price - 1.0) × 3) × 0.15
- wealth_stress = max(0, (3 - wealth_income_ratio) / 3) × 0.30
```

### 决策风格判断规则

```python
if stress_index > 0.60:
    style = "conservative"  # 保守型
elif stress_index > 0.35:
    style = "balanced"      # 平衡型
else:
    style = "aggressive"    # 激进型

# 同时考虑行为指标（储蓄率、劳动强度、消费倾向）进行修正
```

### 劳动决策推理逻辑

```python
final_labor = base_labor × wealth_adjustment × unemployment_fear

其中:
- base_labor = 80.0
- wealth_adjustment = {1.3 if wealth_income_ratio < 3,
                       1.0 if 3 <= wealth_income_ratio <= 10,
                       0.8 if wealth_income_ratio > 10}
- unemployment_fear = 1.0 + unemployment_rate × 0.5
```

### 消费决策推理逻辑 (CATS 混合模型)

```python
total_consumption = income_consumption + wealth_consumption

其中:
- income_consumption = effective_income × income_consumption_rate
  - income_consumption_rate ∈ [0.60, 0.85]，收入越低比例越高

- wealth_consumption = wealth × wealth_consumption_rate
  - wealth_consumption_rate ∈ [0.01, 0.04]，财富收入比越高比例越高
```

---

## 📈 使用场景

### 场景 1: 单个时间点分析

**用途**: 理解 agent 在特定月份的决策逻辑

```python
# 获取 agent 0 在第 5 月的决策追踪
trace = get_trace("0", 5)

# 查看主导因素
dominant_factor = trace['analysis']['factor_summary']['most_impactful_negative']
print(f"主导因素: {dominant_factor['factor']}")
print(f"影响程度: {dominant_factor['contribution']}")
```

### 场景 2: 时间序列分析

**用途**: 观察 agent 决策风格和压力指数的演变

```python
# 获取完整时间线
timeline = get_timeline("0")

# 提取压力指数
stress_values = [t['stress_index']['value'] for t in timeline['timeline']]

# 绘制趋势图
plot_stress_trend(stress_values)
```

### 场景 3: 事件影响分析

**用途**: 研究特定事件对决策的影响

```python
# 获取所有失业事件
unemployment_traces = get_event_traces("0", "unemployment")

# 分析失业前后的决策变化
for trace in unemployment_traces['traces']:
    before_labor = trace['pre_decision_reasoning']['labor_decision']['base_labor']
    after_labor = trace['action']['labor']
    print(f"失业时 ({trace['timestep']}) 劳动时长: {before_labor} -> {after_labor}")
```

### 场景 4: 多 Agent 对比

**用途**: 对比不同 agent 在相同环境下的决策差异

```python
# 获取多个 agent 在同一时间步的追踪
agents = ["0", "1", "2"]
traces = [get_trace(agent_id, 5) for agent_id in agents]

# 对比决策风格
for i, trace in enumerate(traces):
    print(f"Agent {agents[i]}: {trace['decision_style']}")
```

---

## 🎯 核心价值

### 1. 教育价值
- 帮助学生理解经济决策的复杂性
- 展示宏观政策如何影响微观个体
- 可视化经济模型的运作机制

### 2. 研究价值
- 分析 agent 行为模式
- 识别决策异常和模型问题
- 验证经济理论假设

### 3. 调试价值
- 快速定位模型问题
- 追踪参数影响
- 验证代码逻辑正确性

### 4. 展示价值
- 增强系统可解释性
- 提升用户信任度
- 区别于黑箱模拟系统

---

## 🔧 扩展建议

### 短期扩展 (Phase 2)
- [ ] 添加多 agent 对比视图
- [ ] 实现决策追踪动画回放
- [ ] 添加决策建议生成
- [ ] 导出决策报告（PDF/Excel）

### 中期扩展 (Phase 3)
- [ ] 集成大模型生成自然语言解释
- [ ] 添加反事实分析（What-if Analysis）
- [ ] 实现政策模拟与影响预测
- [ ] 支持自定义决策规则

### 长期扩展 (Phase 4)
- [ ] 多模态可视化（3D/VR）
- [ ] 实时决策追踪（流式更新）
- [ ] 决策智能推荐系统
- [ ] 跨模拟对比分析

---

## 📞 支持与反馈

如有问题或建议，请：
1. 查看 `test_decision_trace_system.py` 中的测试用例
2. 检查 API 端点响应格式
3. 阅读源代码注释
4. 联系开发团队

---

## 📝 更新日志

### v1.0.0 (2024-12-16)
- ✅ 实现核心决策追踪系统
- ✅ 完成 4 个后端模块
- ✅ 实现 5 个 API 端点
- ✅ 创建前端时间线组件
- ✅ 通过集成测试
- ✅ 完成系统文档

---

**系统版本**: v1.0.0
**最后更新**: 2024-12-16
**维护状态**: ✅ 活跃维护中
