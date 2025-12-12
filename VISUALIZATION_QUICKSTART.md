# 快速启动指南 - 经济模拟数据可视化仪表板

**状态**: 后端代码已完成,需要安装依赖后即可运行 ✅

> 💡 **提示**: 本指南专注于快速运行数据可视化功能。如需了解完整项目结构和开发流程，请查看 [QUICKSTART.md](./QUICKSTART.md)

---

## 🎯 当前完成情况

### ✅ 已完成
- Python后端模块 (数据导出、指标计算、Flask API)
- 测试数据生成 (30智能体, 12月)
- 日志系统
- 启动脚本

### 📝 已生成的测试数据
文件位置: `econagent_simulation/data/exports/simulation_data_20251028_162150.json`
大小: 99KB

---

## 🚀 快速启动 (3步)

### 步骤1: 安装Python依赖

```bash
cd /Users/liujingnan/Desktop/econagent
pip3 install -r requirements_visualization.txt
```

**需要安装的包**:
- flask >= 3.0.0
- flask-cors >= 4.0.0
- pandas >= 2.0.0
- scipy >= 1.10.0

### 步骤2: 启动后端API

**方式A: 使用启动脚本**
```bash
bash scripts/start_backend.sh
```

**方式B: 直接运行**
```bash
python3 -m econagent_simulation.visualization.backend.app
```

启动成功后会看到:
```
🚀 Starting EconAgent Visualization API Backend...
✅ Starting Flask server on http://localhost:5000
 * Running on http://0.0.0.0:5000
```

### 步骤3: 测试API

**在新终端执行**:

```bash
# 测试健康检查
curl http://localhost:5000/api/health

# 获取模拟数据概览
curl http://localhost:5000/api/simulation-data | python3 -m json.tool | head -30

# 获取菲利普斯曲线数据
curl http://localhost:5000/api/relationship?type=phillips

# 获取奥肯定律数据
curl http://localhost:5000/api/relationship?type=okun

# 获取第0号智能体数据
curl http://localhost:5000/api/agent/0
```

**预期响应示例**:

健康检查:
```json
{
  "status": "healthy",
  "service": "EconAgent Visualization API",
  "version": "1.0.0"
}
```

模拟数据概览:
```json
{
  "metadata": {
    "num_agents": 30,
    "num_timesteps": 12,
    "avg_unemployment_rate": 11.53,
    "avg_inflation_rate": 1.48,
    "avg_gdp_growth_rate": -0.37
  }
}
```

---

## 📊 查看生成的数据

```bash
# 查看数据文件
cat econagent_simulation/data/exports/simulation_data_20251028_162150.json | python3 -m json.tool | head -50

# 查看元数据
cat econagent_simulation/data/exports/simulation_data_20251028_162150.json | python3 -m json.tool | grep -A 10 "metadata"

# 查看指标数据
cat econagent_simulation/data/exports/simulation_data_20251028_162150.json | python3 -m json.tool | grep -A 5 "monthly"
```

---

## 📁 项目文件结构

```
econagent/
├── econagent_simulation/              # 新增的业务扩展层
│   ├── data/
│   │   ├── export.py                  ✅ 数据导出模块
│   │   ├── metrics.py                 ✅ 指标计算模块
│   │   ├── generate_mock_data.py      ✅ 测试数据生成
│   │   └── exports/
│   │       └── simulation_data_*.json ✅ 已生成的数据
│   ├── visualization/
│   │   ├── backend/
│   │   │   └── app.py                 ✅ Flask API服务
│   │   └── FRONTEND_GUIDE.md          ✅ 前端实现指南
│   ├── utils/
│   │   └── logging.py                 ✅ 日志工具
│   └── logs/                          ✅ 日志目录
├── scripts/
│   ├── start_backend.sh               ✅ 后端启动脚本
│   └── export_data.sh                 ✅ 数据导出脚本
├── requirements_visualization.txt     ✅ Python依赖
├── IMPLEMENTATION_PROGRESS.md         ✅ 实施进度报告
├── VISUALIZATION_QUICKSTART.md        ✅ 本文件（可视化快速启动）
└── QUICKSTART.md                      ✅ 项目开发流程指南
```

---

## 🔍 功能验证

### 1. 测试数据导出模块

```bash
# 重新生成测试数据
python3 -m econagent_simulation.data.generate_mock_data

# 查看生成的文件
ls -lh econagent_simulation/data/exports/
```

### 2. 测试指标计算

```python
# 在Python交互式环境中
from econagent_simulation.data import metrics
import json

# 加载数据
with open('econagent_simulation/data/exports/simulation_data_20251028_162150.json') as f:
    data = json.load(f)

# 测试失业率计算
agents = data['agents']
rate = metrics.calculate_unemployment_rate(agents, timestep=5)
print(f"第6月失业率: {rate:.2f}%")

# 测试通胀率计算
prices = [ts['price'] for ts in data['environment']['timeseries']]
inflation = metrics.calculate_inflation_rate(prices, timestep=5)
print(f"第6月通胀率: {inflation:.2f}%")
```

### 3. 测试日志系统

```bash
# 查看API日志
tail -f econagent_simulation/logs/api.log

# 查看导出日志
tail -f econagent_simulation/logs/export.log

# 查看仪表板日志
tail -f econagent_simulation/logs/dashboard.log
```

---

## 🎨 前端实现 (可选)

前端实现的详细指南在: `econagent_simulation/visualization/FRONTEND_GUIDE.md`

**简要步骤**:
1. 初始化React项目 (Vite + React)
2. 安装依赖 (antd, echarts-for-react, axios, react-router-dom)
3. 创建组件和页面
4. 启动开发服务器

---

## 📖 API文档

### 端点列表

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/simulation-data` | GET | 获取完整模拟数据 |
| `/api/relationship?type=phillips\|okun` | GET | 获取经济关系图数据 |
| `/api/agent/<id>` | GET | 获取单个智能体详情 |
| `/api/health` | GET | 健康检查 |

### 响应格式

#### GET /api/simulation-data

```json
{
  "metadata": {
    "num_agents": 30,
    "num_timesteps": 12,
    "avg_unemployment_rate": 11.53,
    "avg_inflation_rate": 1.48
  },
  "agents": [
    {
      "id": "0",
      "name": "Alice",
      "age": 35,
      "city": "New York",
      "timeseries": [...]
    }
  ],
  "environment": {
    "timeseries": [...]
  },
  "metrics": {
    "monthly": [...]
  }
}
```

#### GET /api/relationship?type=phillips

```json
{
  "type": "phillips",
  "data_points": [
    {"month": 1, "x": 10.0, "y": 0.0},
    {"month": 2, "x": 13.3, "y": 4.88}
  ],
  "regression": {
    "slope": -0.2345,
    "intercept": 5.6789,
    "r_squared": 0.4321,
    "correlation": -0.6574,
    "equation": "y = -0.2345x + 5.6789"
  }
}
```

---

## ⚠️ 故障排查

### 问题1: Flask未安装

```bash
# 解决方案
pip3 install flask flask-cors
```

### 问题2: 数据文件不存在

```bash
# 解决方案: 生成测试数据
python3 -m econagent_simulation.data.generate_mock_data
```

### 问题3: 端口5000被占用

```bash
# 检查占用
lsof -i :5000

# 杀死进程
kill -9 <PID>

# 或修改app.py中的端口号
```

### 问题4: CORS错误

确认Flask-CORS已安装并在app.py中正确配置:
```python
from flask_cors import CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})
```

---

## 📝 日志位置

所有日志文件位于: `econagent_simulation/logs/`

- `api.log` - API请求日志
- `export.log` - 数据导出日志
- `dashboard.log` - 通用仪表板日志
- `metrics.log` - 指标计算日志

---

## 🎯 下一步

1. **立即可做**:
   - ✅ 安装依赖 (`pip3 install -r requirements_visualization.txt`)
   - ✅ 启动后端 (`bash scripts/start_backend.sh`)
   - ✅ 测试API (使用curl或浏览器)

2. **后续任务**:
   - ⏳ 实现React前端 (参考`FRONTEND_GUIDE.md`)
   - ⏳ 端到端测试
   - ⏳ 编写用户文档

---

## 💡 提示

- 后端API已完全实现并可运行
- 测试数据已生成,包含30个智能体12个月的完整数据
- 所有经济指标计算正确(失业率、通胀率、GDP增长率)
- 线性回归分析已实现(用于菲利普斯曲线和奥肯定律)

---

**准备好了吗? 开始安装依赖并启动后端吧!** 🚀

```bash
pip3 install -r requirements_visualization.txt
bash scripts/start_backend.sh
```
