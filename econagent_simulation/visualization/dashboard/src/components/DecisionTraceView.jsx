/**
 * Decision Trace View
 *
 * 决策追踪主视图 - 用于展示 Agent 决策推理轨迹
 */

import React, { useState, useEffect } from 'react';
import { Card, Select, Slider, Row, Col, Statistic, Tag, Button, Space, message } from 'antd';
import { LeftOutlined, RightOutlined, ReloadOutlined } from '@ant-design/icons';
import DecisionTraceTimeline from './DecisionTraceTimeline';
import axios from 'axios';

const { Option } = Select;

const DecisionTraceView = () => {
  const [agents, setAgents] = useState([]);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [selectedStep, setSelectedStep] = useState(0);
  const [maxSteps, setMaxSteps] = useState(12);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAgents();
  }, []);

  const loadAgents = async () => {
    try {
      setLoading(true);
      // 获取白盒数据中的智能体列表
      const response = await axios.get('http://localhost:5002/api/whitebox/agents');
      const agentsData = response.data.agents || [];

      setAgents(agentsData);
      if (agentsData.length > 0) {
        setSelectedAgent(agentsData[0].id);
        setMaxSteps(agentsData[0].max_step || 11);
      }
    } catch (error) {
      console.error('加载智能体列表失败:', error);
      message.error('加载智能体列表失败，请确保后端服务正在运行');
    } finally {
      setLoading(false);
    }
  };

  const handleAgentChange = (agentId) => {
    setSelectedAgent(agentId);
    const agent = agents.find(a => a.id === agentId);
    if (agent) {
      setMaxSteps(agent.max_step || 11);
      setSelectedStep(0); // 重置到第一步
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

  const handleRefresh = async () => {
    try {
      await axios.post('http://localhost:5002/api/decision-trace/refresh');
      message.success('决策追踪数据已刷新');
      loadAgents();
    } catch (error) {
      console.error('刷新失败:', error);
      message.error('刷新失败，请检查后端服务');
    }
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 50 }}>
        <p>加载中...</p>
      </div>
    );
  }

  if (agents.length === 0) {
    return (
      <Card>
        <div style={{ textAlign: 'center', padding: 50 }}>
          <p>无智能体数据</p>
          <Button type="primary" onClick={handleRefresh}>刷新数据</Button>
        </div>
      </Card>
    );
  }

  const currentAgent = agents.find(a => a.id === selectedAgent);

  return (
    <div>
      {/* 控制面板 */}
      <Card style={{ marginBottom: 20 }}>
        <Row gutter={16} align="middle">
          <Col span={6}>
            <div style={{ marginBottom: 8 }}>
              <strong>选择智能体:</strong>
            </div>
            <Select
              style={{ width: '100%' }}
              value={selectedAgent}
              onChange={handleAgentChange}
              placeholder="选择智能体"
            >
              {agents.map(agent => (
                <Option key={agent.id} value={agent.id}>
                  {agent.name || `Agent ${parseInt(agent.id) + 1}`}
                  {agent.city && ` - ${agent.city}`}
                  {agent.job && ` (${agent.job})`}
                </Option>
              ))}
            </Select>
          </Col>

          <Col span={12}>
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
              <Button
                icon={<ReloadOutlined />}
                onClick={handleRefresh}
              >
                刷新
              </Button>
            </Space>
          </Col>
        </Row>

        {/* 智能体信息 */}
        {currentAgent && (
          <Row gutter={16} style={{ marginTop: 20 }}>
            <Col span={6}>
              <Statistic
                title="智能体名称"
                value={currentAgent.name || `Agent ${parseInt(currentAgent.id) + 1}`}
              />
            </Col>
            <Col span={6}>
              <Statistic
                title="城市"
                value={currentAgent.city || 'N/A'}
              />
            </Col>
            <Col span={6}>
              <Statistic
                title="职业"
                value={currentAgent.job || 'N/A'}
              />
            </Col>
            <Col span={6}>
              <Statistic
                title="总时间步"
                value={currentAgent.total_steps || maxSteps + 1}
              />
            </Col>
          </Row>
        )}
      </Card>

      {/* 决策追踪时间线 */}
      {selectedAgent !== null && currentAgent && (
        <DecisionTraceTimeline
          agentId={selectedAgent}
          agentName={currentAgent.name}
          timestep={selectedStep}
        />
      )}
    </div>
  );
};

export default DecisionTraceView;
