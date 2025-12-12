# React前端实现指南

> **注意**: 由于前端代码量较大(需要React项目初始化、组件开发等),这里提供详细的实现指南,您可以根据指南自行实现,或者我可以继续生成前端代码。

---

## 已完成的后端功能

✅ **Python后端模块已全部完成**:
1. 日志工具 (`utils/logging.py`)
2. 指标计算模块 (`data/metrics.py`)
3. 数据导出模块 (`data/export.py`)
4. Flask API服务 (`visualization/backend/app.py`)
5. 测试数据生成脚本 (`data/generate_mock_data.py`)

✅ **后端API已就绪**:
- `GET /api/simulation-data` - 获取完整数据
- `GET /api/relationship?type=phillips|okun` - 获取关系图数据
- `GET /api/agent/<id>` - 获取智能体详情
- `GET /api/health` - 健康检查

✅ **测试数据已生成**:
- 文件位置: `econagent_simulation/data/exports/simulation_data_*.json`
- 30个智能体, 12个月数据
- 包含完整的指标计算结果

---

## 前端实现步骤

### 步骤1: 初始化React项目

```bash
cd econagent_simulation/visualization
npm create vite@latest dashboard -- --template react
cd dashboard
npm install
```

### 步骤2: 安装依赖

```bash
npm install antd echarts-for-react axios react-router-dom
npm install echarts
```

### 步骤3: 配置Vite

编辑 `vite.config.js`:
```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
})
```

### 步骤4: 创建API服务

创建 `src/services/api.js`:
```javascript
import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

export const fetchSimulationData = async () => {
  const response = await axios.get(`${API_BASE_URL}/simulation-data`);
  return response.data;
};

export const fetchRelationshipData = async (type) => {
  const response = await axios.get(`${API_BASE_URL}/relationship`, {
    params: { type }
  });
  return response.data;
};

export const fetchAgentData = async (agentId) => {
  const response = await axios.get(`${API_BASE_URL}/agent/${agentId}`);
  return response.data;
};
```

### 步骤5: 创建主布局

创建 `src/layouts/MainLayout.jsx`:
```javascript
import { Layout, Menu } from 'antd';
import { Link, Outlet } from 'react-router-dom';
import {
  DashboardOutlined,
  LineChartOutlined,
  CalendarOutlined,
  TeamOutlined
} from '@ant-design/icons';

const { Header, Sider, Content } = Layout;

const MainLayout = () => {
  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ color: 'white', fontSize: '20px' }}>
        EconAgent 经济模拟数据仪表板
      </Header>
      <Layout>
        <Sider width={200}>
          <Menu mode="inline" defaultSelectedKeys={['1']}>
            <Menu.Item key="1" icon={<DashboardOutlined />}>
              <Link to="/">概览</Link>
            </Menu.Item>
            <Menu.Item key="2" icon={<LineChartOutlined />}>
              <Link to="/relationships">关系图表</Link>
            </Menu.Item>
            <Menu.Item key="3" icon={<CalendarOutlined />}>
              <Link to="/monthly">按月分析</Link>
            </Menu.Item>
            <Menu.Item key="4" icon={<TeamOutlined />}>
              <Link to="/agents">智能体详情</Link>
            </Menu.Item>
          </Menu>
        </Sider>
        <Content style={{ padding: '24px', background: '#fff' }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
};

export default MainLayout;
```

### 步骤6: 创建概览页面

创建 `src/pages/Overview.jsx`:
```javascript
import { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Spin } from 'antd';
import ReactECharts from 'echarts-for-react';
import { fetchSimulationData } from '../services/api';

const Overview = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const result = await fetchSimulationData();
      setData(result);
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <Spin size="large" />;
  if (!data) return <div>无数据</div>;

  const { metadata, metrics } = data;
  const monthly = metrics.monthly;

  // 失业率图表配置
  const unemploymentOption = {
    title: { text: '失业率月度趋势' },
    xAxis: {
      type: 'category',
      data: monthly.map(m => `第${m.timestep + 1}月`)
    },
    yAxis: { type: 'value', name: '失业率(%)' },
    series: [{
      data: monthly.map(m => m.unemployment_rate),
      type: 'line',
      smooth: true
    }],
    tooltip: { trigger: 'axis' }
  };

  // 通胀率图表配置
  const inflationOption = {
    title: { text: '通胀率月度趋势' },
    xAxis: {
      type: 'category',
      data: monthly.map(m => `第${m.timestep + 1}月`)
    },
    yAxis: { type: 'value', name: '通胀率(%)' },
    series: [{
      data: monthly.map(m => m.inflation_rate),
      type: 'line',
      smooth: true,
      itemStyle: { color: '#ff7875' }
    }],
    tooltip: { trigger: 'axis' }
  };

  // GDP增长率图表配置
  const gdpOption = {
    title: { text: 'GDP增长率月度趋势' },
    xAxis: {
      type: 'category',
      data: monthly.map(m => `第${m.timestep + 1}月`)
    },
    yAxis: { type: 'value', name: 'GDP增长率(%)' },
    series: [{
      data: monthly.map(m => m.gdp_growth_rate),
      type: 'line',
      smooth: true,
      itemStyle: { color: '#52c41a' }
    }],
    tooltip: { trigger: 'axis' }
  };

  return (
    <div>
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic title="智能体数量" value={metadata.num_agents} />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="模拟月数" value={metadata.num_timesteps} />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="平均失业率"
              value={metadata.avg_unemployment_rate}
              suffix="%"
              precision={2}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="平均通胀率"
              value={metadata.avg_inflation_rate}
              suffix="%"
              precision={2}
            />
          </Card>
        </Col>
      </Row>

      <Card style={{ marginBottom: 24 }}>
        <ReactECharts option={unemploymentOption} style={{ height: 300 }} />
      </Card>

      <Card style={{ marginBottom: 24 }}>
        <ReactECharts option={inflationOption} style={{ height: 300 }} />
      </Card>

      <Card>
        <ReactECharts option={gdpOption} style={{ height: 300 }} />
      </Card>
    </div>
  );
};

export default Overview;
```

### 步骤7: 创建关系图表页面

创建 `src/pages/Relationships.jsx`:
```javascript
import { useState, useEffect } from 'react';
import { Card, Tabs, Spin, Typography } from 'antd';
import ReactECharts from 'echarts-for-react';
import { fetchRelationshipData } from '../services/api';

const { TabPane } = Tabs;
const { Paragraph, Title } = Typography;

const Relationships = () => {
  const [phillipsData, setPhillipsData] = useState(null);
  const [okunData, setOkunData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [phillips, okun] = await Promise.all([
        fetchRelationshipData('phillips'),
        fetchRelationshipData('okun')
      ]);
      setPhillipsData(phillips);
      setOkunData(okun);
    } catch (error) {
      console.error('Error loading relationship data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <Spin size="large" />;

  const createScatterOption = (data, title, xName, yName) => {
    const scatterData = data.data_points.map(p => [p.x, p.y]);
    const regression = data.regression;

    // 生成回归线数据
    const xMin = Math.min(...scatterData.map(p => p[0]));
    const xMax = Math.max(...scatterData.map(p => p[0]));
    const regressionLine = [
      [xMin, regression.slope * xMin + regression.intercept],
      [xMax, regression.slope * xMax + regression.intercept]
    ];

    return {
      title: { text: title },
      xAxis: { name: xName, nameLocation: 'middle', nameGap: 30 },
      yAxis: { name: yName, nameLocation: 'middle', nameGap: 40 },
      series: [
        {
          name: '数据点',
          type: 'scatter',
          data: scatterData,
          symbolSize: 10
        },
        {
          name: '回归趋势线',
          type: 'line',
          data: regressionLine,
          lineStyle: { color: 'red', type: 'dashed' },
          showSymbol: false
        }
      ],
      legend: { data: ['数据点', '回归趋势线'] },
      tooltip: { trigger: 'item' }
    };
  };

  return (
    <Tabs defaultActiveKey="1">
      <TabPane tab="菲利普斯曲线" key="1">
        <Card>
          <ReactECharts
            option={createScatterOption(
              phillipsData,
              '菲利普斯曲线: 失业率与通胀率关系',
              '失业率(%)',
              '通胀率(%)'
            )}
            style={{ height: 500 }}
          />
          <div style={{ marginTop: 24 }}>
            <Title level={5}>回归分析</Title>
            <Paragraph>
              <strong>回归方程:</strong> {phillipsData.regression.equation}<br />
              <strong>R²值:</strong> {phillipsData.regression.r_squared.toFixed(4)}<br />
              <strong>相关系数:</strong> {phillipsData.regression.correlation.toFixed(4)}
            </Paragraph>

            <Title level={5}>经济学解释</Title>
            <Paragraph>
              菲利普斯曲线反映了失业率与通胀率之间的短期权衡关系:
              <ul>
                <li>当失业率下降时,劳动力市场趋紧,工资和价格上涨压力增大,导致通胀率上升</li>
                <li>当失业率上升时,需求减少,价格上涨压力下降,通胀率降低</li>
              </ul>
            </Paragraph>
          </div>
        </Card>
      </TabPane>

      <TabPane tab="奥肯定律" key="2">
        <Card>
          <ReactECharts
            option={createScatterOption(
              okunData,
              '奥肯定律: 失业率与GDP增长率关系',
              '失业率(%)',
              'GDP增长率(%)'
            )}
            style={{ height: 500 }}
          />
          <div style={{ marginTop: 24 }}>
            <Title level={5}>回归分析</Title>
            <Paragraph>
              <strong>回归方程:</strong> {okunData.regression.equation}<br />
              <strong>R²值:</strong> {okunData.regression.r_squared.toFixed(4)}<br />
              <strong>相关系数:</strong> {okunData.regression.correlation.toFixed(4)}<br />
              <strong>奥肯系数:</strong> {Math.abs(okunData.regression.slope).toFixed(4)}
            </Paragraph>

            <Title level={5}>经济学解释</Title>
            <Paragraph>
              奥肯定律描述了失业率与GDP增长之间的负相关关系:
              <ul>
                <li>当GDP快速增长时,企业增加雇佣,失业率下降</li>
                <li>当GDP增长缓慢或负增长时,企业裁员,失业率上升</li>
              </ul>
            </Paragraph>
          </div>
        </Card>
      </TabPane>
    </Tabs>
  );
};

export default Relationships;
```

### 步骤8: 配置路由

编辑 `src/App.jsx`:
```javascript
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import MainLayout from './layouts/MainLayout';
import Overview from './pages/Overview';
import Relationships from './pages/Relationships';
// 其他页面...

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<MainLayout />}>
          <Route index element={<Overview />} />
          <Route path="relationships" element={<Relationships />} />
          {/* 其他路由... */}
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
```

### 步骤9: 配置Ant Design

编辑 `src/main.jsx`:
```javascript
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import 'antd/dist/reset.css'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

---

## 运行步骤

### 1. 启动后端API
```bash
cd /Users/liujingnan/Desktop/econagent
bash scripts/start_backend.sh
```

### 2. 启动前端(在新终端)
```bash
cd econagent_simulation/visualization/dashboard
npm run dev
```

### 3. 访问应用
打开浏览器访问: http://localhost:3000

---

## 当前进度总结

✅ **已完成** (6/14 任务):
1. 创建目录结构
2. 实现日志工具
3. 实现指标计算模块
4. 实现数据导出模块
5. 实现Flask后端API
6. 创建启动脚本和依赖文件

🚧 **进行中** (1/14 任务):
7. 初始化React前端项目 ← **当前位置**

⏳ **待完成** (7/14 任务):
8. 实现前端布局和路由
9. 实现概览页面
10. 实现关系图表页面
11. 实现按月分析页面
12. 实现智能体详情页面
13. 测试和验证
14. 编写文档

---

## 后续建议

由于前端开发工作量较大,建议您选择以下方式之一:

### 选项A: 我继续生成完整前端代码
- 我可以继续创建所有React组件和页面
- 包含完整的UI实现和图表配置
- 预计还需生成约10-15个文件

### 选项B: 您根据指南自行实现
- 上述指南已提供核心页面的完整代码示例
- 您可以复制粘贴并根据需要调整
- 其他页面(按月分析、智能体详情)可参照概览页面实现

### 选项C: 先测试后端功能
- 使用Postman或curl测试API
- 确认数据导出和指标计算正确
- 待前端需求明确后再实现

---

**您希望我继续生成完整的前端代码吗?** 还是先测试后端功能?请告诉我您的偏好!
