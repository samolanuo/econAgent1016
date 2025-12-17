/**
 * Agent Comparison View
 *
 * Agent 对比视图 - 用于对比多个 Agent 在同一时间步的决策差异
 */

import React, { useState, useEffect } from 'react';
import { Card, Select, Slider, Row, Col, Button, Space, Table, Tag, Statistic, message } from 'antd';
import { LeftOutlined, RightOutlined, ReloadOutlined, PlusOutlined, MinusOutlined } from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import axios from 'axios';
import './AgentComparisonView.css';

const { Option } = Select;

const AgentComparisonView = () => {
  const [agents, setAgents] = useState([]);
  const [selectedAgents, setSelectedAgents] = useState([]);
  const [selectedStep, setSelectedStep] = useState(0);
  const [maxSteps, setMaxSteps] = useState(12);
  const [comparisonData, setComparisonData] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadAgents();
  }, []);

  useEffect(() => {
    if (selectedAgents.length > 0) {
      loadComparisonData();
    }
  }, [selectedAgents, selectedStep]);

  const loadAgents = async () => {
    try {
      const response = await axios.get('http://localhost:5002/api/whitebox/agents');
      const agentsData = response.data.agents || [];
      setAgents(agentsData);

      // 默认选择前两个 Agent
      if (agentsData.length >= 2) {
        setSelectedAgents([agentsData[0].id, agentsData[1].id]);
        setMaxSteps(agentsData[0].max_step || 11);
      }
    } catch (error) {
      console.error('加载智能体列表失败:', error);
      message.error('加载智能体列表失败');
    }
  };

  const loadComparisonData = async () => {
    try {
      setLoading(true);
      const promises = selectedAgents.map(agentId =>
        axios.get(`http://localhost:5002/api/agent/${agentId}/decision-trace/${selectedStep}`)
      );

      const responses = await Promise.all(promises);
      const data = responses.map(res => res.data);
      setComparisonData(data);
    } catch (error) {
      console.error('加载对比数据失败:', error);
      message.error('加载对比数据失败');
    } finally {
      setLoading(false);
    }
  };

  const handleAddAgent = (agentId) => {
    if (selectedAgents.length < 4 && !selectedAgents.includes(agentId)) {
      setSelectedAgents([...selectedAgents, agentId]);
    }
  };

  const handleRemoveAgent = (agentId) => {
    if (selectedAgents.length > 1) {
      setSelectedAgents(selectedAgents.filter(id => id !== agentId));
    }
  };

  const handleStepChange = (value) => {
    setSelectedStep(value);
  };

  const handlePrevStep = () => {
    if (selectedStep > 0) {
      setSelectedStep(selectedStep - 1);
    }
  };

  const handleNextStep = () => {
    if (selectedStep < maxSteps) {
      setSelectedStep(selectedStep + 1);
    }
  };

  // 获取 Agent 信息
  const getAgentInfo = (agentId) => {
    return agents.find(a => a.id === agentId);
  };

  // 构建对比表格数据
  const buildComparisonTable = () => {
    if (comparisonData.length === 0) return [];

    const metrics = [
      { key: 'agent_name', label: 'Agent 名称', getValue: (data) => {
        const agent = getAgentInfo(data.agent_id);
        return agent ? agent.name : `Agent ${parseInt(data.agent_id) + 1}`;
      }},
      { key: 'city', label: '城市', getValue: (data) => {
        const agent = getAgentInfo(data.agent_id);
        return agent ? agent.city : 'N/A';
      }},
      { key: 'job', label: '职业', getValue: (data) => {
        const agent = getAgentInfo(data.agent_id);
        return agent ? agent.job : 'N/A';
      }},
      { key: 'event_type', label: '事件类型', getValue: (data) => data.event_type },
      { key: 'decision_style', label: '决策风格', getValue: (data) => data.decision_style },
      { key: 'stress_index', label: '压力指数', getValue: (data) => data.stress_index?.value.toFixed(3) },
      { key: 'wealth', label: '财富', getValue: (data) => data.decision_trace.perception.self_state.wealth.toFixed(2) },
      { key: 'income', label: '收入', getValue: (data) => data.decision_trace.perception.self_state.income.toFixed(2) },
      { key: 'skill', label: '技能', getValue: (data) => data.decision_trace.perception.self_state.skill.toFixed(2) },
      { key: 'labor', label: '劳动时长', getValue: (data) => data.decision_trace.action.labor.toFixed(2) },
      { key: 'consumption', label: '消费', getValue: (data) => data.decision_trace.action.consumption.toFixed(2) },
      { key: 'unemployment_rate', label: '环境失业率', getValue: (data) => (data.decision_trace.perception.environment.unemployment_rate * 100).toFixed(1) + '%' },
      { key: 'price', label: '环境价格', getValue: (data) => data.decision_trace.perception.environment.price.toFixed(3) },
    ];

    return metrics.map(metric => {
      const row = { metric: metric.label };
      comparisonData.forEach((data, index) => {
        row[`agent${index}`] = metric.getValue(data);
      });
      return row;
    });
  };

  // 构建对比图表配置
  const buildComparisonCharts = () => {
    if (comparisonData.length === 0) return [];

    const agentNames = comparisonData.map(data => {
      const agent = getAgentInfo(data.agent_id);
      return agent ? agent.name : `Agent ${parseInt(data.agent_id) + 1}`;
    });

    // 图表1: 压力指数对比
    const stressChart = {
      title: { text: '压力指数对比', left: 'center' },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: agentNames },
      yAxis: { type: 'value', name: '压力指数' },
      series: [{
        name: '压力指数',
        type: 'bar',
        data: comparisonData.map(d => d.stress_index?.value || 0),
        itemStyle: {
          color: (params) => {
            const value = params.value;
            if (value > 0.6) return '#ff4d4f';
            if (value > 0.35) return '#faad14';
            return '#52c41a';
          }
        }
      }]
    };

    // 图表2: 财富对比
    const wealthChart = {
      title: { text: '财富对比', left: 'center' },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: agentNames },
      yAxis: { type: 'value', name: '财富（元）' },
      series: [{
        name: '财富',
        type: 'bar',
        data: comparisonData.map(d => d.decision_trace.perception.self_state.wealth),
        itemStyle: { color: '#1890ff' }
      }]
    };

    // 图表3: 劳动与消费对比
    const laborConsumptionChart = {
      title: { text: '劳动与消费对比', left: 'center' },
      tooltip: { trigger: 'axis' },
      legend: { data: ['劳动时长', '消费'], top: 30 },
      xAxis: { type: 'category', data: agentNames },
      yAxis: { type: 'value' },
      series: [
        {
          name: '劳动时长',
          type: 'bar',
          data: comparisonData.map(d => d.decision_trace.action.labor),
          itemStyle: { color: '#52c41a' }
        },
        {
          name: '消费',
          type: 'bar',
          data: comparisonData.map(d => d.decision_trace.action.consumption),
          itemStyle: { color: '#faad14' }
        }
      ]
    };

    // 图表4: 决策风格分布
    const styleData = {};
    comparisonData.forEach(d => {
      const style = d.decision_style;
      styleData[style] = (styleData[style] || 0) + 1;
    });

    const styleChart = {
      title: { text: '决策风格分布', left: 'center' },
      tooltip: { trigger: 'item' },
      series: [{
        name: '决策风格',
        type: 'pie',
        radius: '50%',
        data: Object.entries(styleData).map(([name, value]) => ({ name, value })),
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }]
    };

    return [stressChart, wealthChart, laborConsumptionChart, styleChart];
  };

  const charts = buildComparisonCharts();
  const tableData = buildComparisonTable();

  // 构建表格列定义
  const columns = [
    {
      title: '指标',
      dataIndex: 'metric',
      key: 'metric',
      fixed: 'left',
      width: 150,
    },
    ...selectedAgents.map((agentId, index) => {
      const agent = getAgentInfo(agentId);
      return {
        title: agent ? `${agent.name} (${agent.city})` : `Agent ${parseInt(agentId) + 1}`,
        dataIndex: `agent${index}`,
        key: `agent${index}`,
        width: 150,
      };
    })
  ];

  return (
    <div className="agent-comparison-view">
      {/* 控制面板 */}
      <Card style={{ marginBottom: 20 }}>
        <Row gutter={16} align="middle">
          <Col span={24}>
            <div style={{ marginBottom: 16 }}>
              <strong>已选择 Agent ({selectedAgents.length}/4):</strong>
            </div>
            <Space wrap>
              {selectedAgents.map(agentId => {
                const agent = getAgentInfo(agentId);
                return (
                  <Tag
                    key={agentId}
                    closable={selectedAgents.length > 1}
                    onClose={() => handleRemoveAgent(agentId)}
                    color="blue"
                    style={{ fontSize: '14px', padding: '4px 8px' }}
                  >
                    {agent ? `${agent.name} (${agent.city})` : `Agent ${parseInt(agentId) + 1}`}
                  </Tag>
                );
              })}
              {selectedAgents.length < 4 && (
                <Select
                  placeholder="添加 Agent"
                  style={{ width: 200 }}
                  onChange={handleAddAgent}
                  value={null}
                >
                  {agents
                    .filter(a => !selectedAgents.includes(a.id))
                    .map(agent => (
                      <Option key={agent.id} value={agent.id}>
                        {agent.name} ({agent.city})
                      </Option>
                    ))}
                </Select>
              )}
            </Space>
          </Col>
        </Row>

        <Row gutter={16} align="middle" style={{ marginTop: 20 }}>
          <Col span={18}>
            <div style={{ marginBottom: 8 }}>
              <strong>选择时间步: 第 {selectedStep + 1} 月</strong>
            </div>
            <Slider
              min={0}
              max={maxSteps}
              value={selectedStep}
              onChange={handleStepChange}
              marks={{
                0: '第1月',
                [Math.floor(maxSteps / 2)]: `第${Math.floor(maxSteps / 2) + 1}月`,
                [maxSteps]: `第${maxSteps + 1}月`
              }}
            />
          </Col>

          <Col span={6}>
            <Space>
              <Button
                icon={<LeftOutlined />}
                onClick={handlePrevStep}
                disabled={selectedStep === 0}
              >
                上一月
              </Button>
              <Button
                icon={<RightOutlined />}
                onClick={handleNextStep}
                disabled={selectedStep === maxSteps}
              >
                下一月
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 对比图表 */}
      {!loading && comparisonData.length > 0 && (
        <>
          <Card title="📊 可视化对比" style={{ marginBottom: 20 }}>
            <Row gutter={16}>
              {charts.map((chart, index) => (
                <Col span={12} key={index} style={{ marginBottom: 20 }}>
                  <ReactECharts option={chart} style={{ height: 300 }} />
                </Col>
              ))}
            </Row>
          </Card>

          {/* 详细指标对比表 */}
          <Card title="📋 详细指标对比">
            <Table
              columns={columns}
              dataSource={tableData}
              pagination={false}
              scroll={{ x: 'max-content' }}
              rowKey="metric"
              bordered
            />
          </Card>

          {/* 关键差异分析 */}
          <Card title="🔍 关键差异分析" style={{ marginTop: 20 }}>
            <Row gutter={16}>
              <Col span={8}>
                <Statistic
                  title="财富差距"
                  value={(() => {
                    const wealths = comparisonData.map(d => d.decision_trace.perception.self_state.wealth);
                    return (Math.max(...wealths) - Math.min(...wealths)).toFixed(2);
                  })()}
                  suffix="元"
                  valueStyle={{ color: '#1890ff' }}
                />
              </Col>
              <Col span={8}>
                <Statistic
                  title="压力指数差距"
                  value={(() => {
                    const stresses = comparisonData.map(d => d.stress_index?.value || 0);
                    return (Math.max(...stresses) - Math.min(...stresses)).toFixed(3);
                  })()}
                  valueStyle={{ color: '#faad14' }}
                />
              </Col>
              <Col span={8}>
                <Statistic
                  title="劳动时长差距"
                  value={(() => {
                    const labors = comparisonData.map(d => d.decision_trace.action.labor);
                    return (Math.max(...labors) - Math.min(...labors)).toFixed(2);
                  })()}
                  suffix="小时"
                  valueStyle={{ color: '#52c41a' }}
                />
              </Col>
            </Row>
          </Card>
        </>
      )}

      {loading && (
        <Card>
          <div style={{ textAlign: 'center', padding: 50 }}>
            <p>加载对比数据中...</p>
          </div>
        </Card>
      )}
    </div>
  );
};

export default AgentComparisonView;
