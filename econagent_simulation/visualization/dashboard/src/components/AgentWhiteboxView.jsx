import React, { useState, useEffect, useCallback } from 'react';
import {
  Card, Row, Col, Select, Spin, Typography, Space, Button,
  Tabs, Alert, Statistic, message
} from 'antd';
import {
  ReloadOutlined,
  UserOutlined,
  EyeOutlined,
  HistoryOutlined
} from '@ant-design/icons';
import axios from 'axios';
import ReactECharts from 'echarts-for-react';

// 明确导入 .jsx 文件，避免与同名文件夹冲突
import {
  StepSelector,
  StateDiffCard,
  DecisionExplanation,
  ImpactChain,
  SkillGrowthChart,
  CareerTimeline,
  ValidityCheck
} from './AgentWhitebox.jsx';
import AgentEnvironmentContext from './AgentEnvironmentContext.jsx';

const { Title, Text, Paragraph } = Typography;
const { TabPane } = Tabs;
const { Option } = Select;

const API_BASE = 'http://localhost:5002';

/**
 * Agent 白盒可视化页面
 * 展示单个 Agent 的详细白盒信息
 */
const AgentWhiteboxView = () => {
  // 状态管理
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [agentList, setAgentList] = useState([]);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [currentStep, setCurrentStep] = useState(0);
  const [maxStep, setMaxStep] = useState(11);
  const [whiteboxData, setWhiteboxData] = useState(null);
  const [trajectory, setTrajectory] = useState(null);
  const [error, setError] = useState(null);

  // 加载 Agent 列表
  const loadAgentList = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE}/api/whitebox/agents`);
      const agents = response.data.agents || [];
      setAgentList(agents);

      if (agents.length > 0) {
        const firstAgent = agents[0];
        setSelectedAgent(firstAgent.id);
        setMaxStep(firstAgent.max_step || 11);
      }
    } catch (err) {
      console.error('加载 Agent 列表失败:', err);
      setError('加载 Agent 列表失败，请确保后端服务运行在 5002 端口');
    }
  }, []);

  // 加载单个时间步的白盒数据
  const loadWhiteboxData = useCallback(async (agentId, step) => {
    if (!agentId) return;

    try {
      setLoading(true);
      console.log(`Loading whitebox data: agent=${agentId}, step=${step}`);
      const response = await axios.get(
        `${API_BASE}/api/agent/${agentId}/whitebox/${step}`
      );
      console.log('Whitebox API response:', response.data);
      console.log('state_before:', response.data.state_before);
      console.log('state_after:', response.data.state_after);

      // 检查数据是否有变化
      const beforeWealth = response.data.state_before?.wealth;
      const afterWealth = response.data.state_after?.wealth;
      console.log(`Step ${step} wealth change: ${beforeWealth?.toFixed(2)} -> ${afterWealth?.toFixed(2)}`);

      setWhiteboxData(response.data);
      setError(null);
    } catch (err) {
      console.error('加载白盒数据失败:', err);
      setError(`加载 Agent ${parseInt(agentId) + 1} 在第${step + 1}月的数据失败`);
      setWhiteboxData(null);
    } finally {
      setLoading(false);
    }
  }, []);

  // 加载完整轨迹数据
  const loadTrajectory = useCallback(async (agentId) => {
    if (!agentId) return;

    try {
      const response = await axios.get(
        `${API_BASE}/api/agent/${agentId}/whitebox`
      );
      setTrajectory(response.data.trajectory || []);
    } catch (err) {
      console.error('加载轨迹数据失败:', err);
      setTrajectory([]);
    }
  }, []);

  // 刷新数据
  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      const refreshResponse = await axios.post(`${API_BASE}/api/whitebox/refresh`);
      const agentsLoaded = refreshResponse.data.agents_loaded || 0;

      await loadAgentList();
      if (selectedAgent) {
        await loadWhiteboxData(selectedAgent, currentStep);
        await loadTrajectory(selectedAgent);
      }
      message.success(`数据已刷新，加载了 ${agentsLoaded} 个智能体的数据`);
    } catch (err) {
      console.error('刷新失败:', err);
      message.error('刷新失败: ' + (err.response?.data?.message || err.message));
    } finally {
      setRefreshing(false);
    }
  };

  // 初始化加载
  useEffect(() => {
    loadAgentList();
  }, [loadAgentList]);

  // 当选中的 Agent 变化时
  useEffect(() => {
    if (selectedAgent) {
      loadWhiteboxData(selectedAgent, currentStep);
      loadTrajectory(selectedAgent);

      // 更新最大步数
      const agent = agentList.find(a => a.id === selectedAgent);
      if (agent) {
        setMaxStep(agent.max_step || 11);
      }
    }
  }, [selectedAgent, loadWhiteboxData, loadTrajectory, agentList]);

  // 当时间步变化时
  useEffect(() => {
    if (selectedAgent) {
      loadWhiteboxData(selectedAgent, currentStep);
    }
  }, [currentStep, selectedAgent, loadWhiteboxData]);

  // Agent 选择变化处理
  const handleAgentChange = (value) => {
    setSelectedAgent(value);
    setCurrentStep(0);
  };

  // 时间步变化处理
  const handleStepChange = (value) => {
    if (typeof value === 'function') {
      setCurrentStep((prev) => {
        const newValue = value(prev);
        return Math.min(Math.max(newValue, 0), maxStep);
      });
    } else {
      setCurrentStep(value);
    }
  };

  // 错误显示
  if (error && !whiteboxData) {
    return (
      <div style={{ padding: 24 }}>
        <Alert
          message="加载失败"
          description={error}
          type="error"
          showIcon
          action={
            <Button onClick={handleRefresh}>重试</Button>
          }
        />
      </div>
    );
  }

  return (
    <div>
      <Title level={2}>
        <EyeOutlined style={{ marginRight: 8 }} />
        Agent 白盒可视化
      </Title>
      <Paragraph type="secondary">
        深入观察单个智能体的内部状态变化、决策过程、环境影响和成长轨迹
      </Paragraph>

      {/* 控制面板 */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={16} align="middle">
          <Col span={6}>
            <Text type="secondary">选择智能体:</Text>
            <Select
              style={{ width: '100%', marginTop: 8 }}
              value={selectedAgent}
              onChange={handleAgentChange}
              placeholder="选择一个 Agent"
              loading={agentList.length === 0}
            >
              {agentList.map(agent => (
                <Option key={agent.id} value={agent.id}>
                  <Space>
                    <UserOutlined />
                    Agent {parseInt(agent.id) + 1}
                    {agent.name && <Text strong>- {agent.name}</Text>}
                    <Text type="secondary">({agent.total_steps} 步)</Text>
                  </Space>
                </Option>
              ))}
            </Select>
          </Col>
          <Col span={14}>
            <StepSelector
              currentStep={currentStep}
              minStep={0}
              maxStep={maxStep}
              onChange={handleStepChange}
            />
          </Col>
          <Col span={4} style={{ textAlign: 'right' }}>
            <Button
              icon={<ReloadOutlined spin={refreshing} />}
              onClick={handleRefresh}
              loading={refreshing}
              disabled={refreshing}
            >
              {refreshing ? '刷新中...' : '刷新数据'}
            </Button>
          </Col>
        </Row>
      </Card>

      {/* 主要内容 */}
      {loading ? (
        <div style={{ textAlign: 'center', padding: 100 }}>
          <Spin size="large" tip="加载白盒数据..." />
        </div>
      ) : whiteboxData ? (
        <Tabs defaultActiveKey="snapshot" type="card">
          {/* 时间点快照 */}
          <TabPane
            tab={<span><EyeOutlined /> 时间点快照</span>}
            key="snapshot"
          >
            <Row gutter={[16, 16]}>
              {/* 状态对比 */}
              <Col span={12}>
                <StateDiffCard
                  stateBefore={whiteboxData.state_before}
                  stateAfter={whiteboxData.state_after}
                  currentStep={currentStep}
                />
              </Col>

              {/* 决策解释 */}
              <Col span={12}>
                <DecisionExplanation
                  decision={whiteboxData.decision}
                />
              </Col>

              {/* 环境影响 */}
              <Col span={12}>
                <ImpactChain
                  environment={whiteboxData.environment}
                  environmentImpact={{ impacts: whiteboxData.environment_impact || [] }}
                />
              </Col>

              {/* 数据校验 */}
              <Col span={12}>
                <ValidityCheck
                  validityCheck={whiteboxData.validity_check}
                />
              </Col>

              {/* 技能成长 - 单步 */}
              <Col span={24}>
                <SkillGrowthChart
                  growth={whiteboxData.growth}
                  trajectory={null}
                />
              </Col>
            </Row>
          </TabPane>

          {/* 全周期轨迹 */}
          <TabPane
            tab={<span><HistoryOutlined /> 全周期轨迹</span>}
            key="trajectory"
          >
            <Row gutter={[16, 16]}>
              {/* 技能成长轨迹 */}
              <Col span={16}>
                <SkillGrowthChart
                  growth={whiteboxData.growth}
                  trajectory={trajectory}
                />
              </Col>

              {/* 职业晋升时间轴 */}
              <Col span={8}>
                <CareerTimeline
                  growth={whiteboxData.growth}
                  trajectory={trajectory}
                />
              </Col>

              {/* 财富和收入趋势 */}
              <Col span={24}>
                {trajectory && trajectory.length > 0 && (
                  <WealthIncomeChart trajectory={trajectory} />
                )}
              </Col>
            </Row>
          </TabPane>

          {/* Agent环境背景 */}
          <TabPane
            tab={<span>环境背景</span>}
            key="environment"
          >
            <AgentEnvironmentContext
              agentId={selectedAgent}
              currentStep={currentStep}
            />
          </TabPane>
        </Tabs>
      ) : (
        <Alert
          message="暂无数据"
          description="请选择一个 Agent 查看白盒信息"
          type="info"
          showIcon
        />
      )}
    </div>
  );
};

/**
 * 财富和收入趋势图组件
 */
const WealthIncomeChart = ({ trajectory }) => {
  if (!trajectory || trajectory.length === 0) {
    return null;
  }

  const chartOption = {
    title: {
      text: '财富和收入趋势',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['财富', '收入', '消费'],
      top: 30
    },
    xAxis: {
      type: 'category',
      data: trajectory.map((_, idx) => `第${idx + 1}月`),
      name: '月份',
      nameLocation: 'middle',
      nameGap: 25
    },
    yAxis: [
      {
        type: 'value',
        name: '财富',
        position: 'left'
      },
      {
        type: 'value',
        name: '收入/消费',
        position: 'right'
      }
    ],
    series: [
      {
        name: '财富',
        type: 'line',
        data: trajectory.map(t => t.state_after?.wealth || 0),
        smooth: true,
        itemStyle: { color: '#1890ff' },
        yAxisIndex: 0
      },
      {
        name: '收入',
        type: 'bar',
        data: trajectory.map(t => t.state_after?.income || 0),
        itemStyle: { color: '#52c41a' },
        yAxisIndex: 1
      },
      {
        name: '消费',
        type: 'bar',
        data: trajectory.map(t => t.state_after?.consumption || 0),
        itemStyle: { color: '#ff7875' },
        yAxisIndex: 1
      }
    ],
    grid: { left: 70, right: 70, top: 80, bottom: 50 }
  };

  return (
    <Card title="财富和收支趋势">
      <ReactECharts option={chartOption} style={{ height: 400 }} />
    </Card>
  );
};

export default AgentWhiteboxView;
