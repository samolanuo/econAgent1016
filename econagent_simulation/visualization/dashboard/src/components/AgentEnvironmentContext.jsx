/**
 * Agent Environment Context Component - 个体Agent的环境视角
 *
 * 展示：
 * - 该Agent在群体中的相对位置（排名、百分位）
 * - 该Agent与平均水平的对比
 * - 环境变化对该Agent的影响历史
 */

import React, { useState, useEffect } from 'react';
import {
  Card, Row, Col, Statistic, Progress, Tag, Alert, Spin,
  Typography, Space, Divider
} from 'antd';
import {
  ArrowUpOutlined, ArrowDownOutlined, TrophyOutlined,
  DollarOutlined, UserOutlined, RiseOutlined, FallOutlined
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import axios from 'axios';
import EnvironmentImpactAnalysis from './EnvironmentImpactAnalysis.jsx';

const { Title, Text } = Typography;

const API_BASE = 'http://localhost:5002';

/**
 * Agent在群体中的排名卡片
 */
const AgentRankingCard = ({ agentId, ranking, agentInfo }) => {
  if (!ranking) return null;

  const { wealth_rank, wealth_percentile, skill_rank, skill_percentile, total_agents } = ranking;
  const agentName = agentInfo?.name || `Agent ${parseInt(agentId) + 1}`;

  const getPercentileColor = (percentile) => {
    if (percentile >= 80) return '#52c41a';
    if (percentile >= 50) return '#1890ff';
    if (percentile >= 20) return '#faad14';
    return '#ff4d4f';
  };

  return (
    <Card title={`${agentName} 在群体中的位置`} size="small">
      <Row gutter={[16, 16]}>
        <Col span={12}>
          <div style={{ textAlign: 'center', padding: '16px', background: '#fafafa', borderRadius: 8 }}>
            <Text type="secondary" style={{ fontSize: 12 }}>财富排名</Text>
            <div style={{ margin: '12px 0' }}>
              <Text strong style={{ fontSize: 32, color: getPercentileColor(wealth_percentile) }}>
                #{wealth_rank}
              </Text>
              <Text type="secondary"> / {total_agents}</Text>
            </div>
            <Progress
              percent={parseFloat(wealth_percentile.toFixed(2))}
              strokeColor={getPercentileColor(wealth_percentile)}
              format={(percent) => `前 ${(100 - percent).toFixed(2)}%`}
            />
            <Text type="secondary" style={{ fontSize: 11, display: 'block', marginTop: 8 }}>
              超过了 {wealth_percentile.toFixed(2)}% 的智能体
            </Text>
          </div>
        </Col>

        <Col span={12}>
          <div style={{ textAlign: 'center', padding: '16px', background: '#fafafa', borderRadius: 8 }}>
            <Text type="secondary" style={{ fontSize: 12 }}>技能排名</Text>
            <div style={{ margin: '12px 0' }}>
              <Text strong style={{ fontSize: 32, color: getPercentileColor(skill_percentile) }}>
                #{skill_rank}
              </Text>
              <Text type="secondary"> / {total_agents}</Text>
            </div>
            <Progress
              percent={parseFloat(skill_percentile.toFixed(2))}
              strokeColor={getPercentileColor(skill_percentile)}
              format={(percent) => `前 ${(100 - percent).toFixed(2)}%`}
            />
            <Text type="secondary" style={{ fontSize: 11, display: 'block', marginTop: 8 }}>
              超过了 {skill_percentile.toFixed(2)}% 的智能体
            </Text>
          </div>
        </Col>
      </Row>
      <Alert
        message="技能说明"
        description="技能值代表单位时间的生产效率（工资率），所有职业使用相同的计算标准，因此可以直接比较。收入 = 工作时长 × 技能值。"
        type="info"
        showIcon
        style={{ marginTop: 16 }}
      />
    </Card>
  );
};

/**
 * Agent与平均水平对比图表
 */
const AgentVsAverageChart = ({ agentId, comparison }) => {
  if (!comparison || comparison.length === 0) return null;

  const option = {
    title: {
      text: '个体表现 vs 群体平均',
      left: 'center',
      textStyle: { fontSize: 14 }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' }
    },
    legend: {
      data: ['我的财富', '平均财富', '我的收入', '平均收入'],
      top: 30
    },
    grid: {
      left: 60,
      right: 60,
      top: 80,
      bottom: 40
    },
    xAxis: {
      type: 'category',
      data: comparison.map((_, idx) => `第${idx + 1}月`),
      axisLabel: { fontSize: 10 }
    },
    yAxis: [
      {
        type: 'value',
        name: '财富',
        position: 'left',
        axisLabel: { fontSize: 10 }
      },
      {
        type: 'value',
        name: '收入',
        position: 'right',
        axisLabel: { fontSize: 10 }
      }
    ],
    series: [
      {
        name: '我的财富',
        type: 'line',
        data: comparison.map(c => c.agent_wealth),
        smooth: true,
        itemStyle: { color: '#1890ff' },
        lineStyle: { width: 2 },
        yAxisIndex: 0
      },
      {
        name: '平均财富',
        type: 'line',
        data: comparison.map(c => c.avg_wealth),
        smooth: true,
        itemStyle: { color: '#91d5ff' },
        lineStyle: { width: 2, type: 'dashed' },
        yAxisIndex: 0
      },
      {
        name: '我的收入',
        type: 'bar',
        data: comparison.map(c => c.agent_income),
        itemStyle: { color: '#52c41a' },
        yAxisIndex: 1
      },
      {
        name: '平均收入',
        type: 'bar',
        data: comparison.map(c => c.avg_income),
        itemStyle: { color: '#b7eb8f' },
        yAxisIndex: 1
      }
    ]
  };

  return (
    <Card title="与平均水平的对比" size="small">
      <ReactECharts option={option} style={{ height: 350 }} />
    </Card>
  );
};


/**
 * 相对表现摘要
 */
const RelativePerformanceSummary = ({ agentId, summary }) => {
  if (!summary) return null;

  const {
    wealth_vs_avg,
    income_vs_avg,
    skill_vs_avg,
    career_level
  } = summary;

  const renderComparison = (value, label, icon) => {
    const isPositive = value > 0;
    const percentage = Math.abs(value);

    return (
      <Col span={8}>
        <Statistic
          title={label}
          value={percentage}
          precision={1}
          suffix="%"
          prefix={icon}
          valueStyle={{
            color: isPositive ? '#3f8600' : '#cf1322',
            fontSize: 18
          }}
        />
        <Text type="secondary" style={{ fontSize: 11 }}>
          {isPositive ? '高于' : '低于'}平均水平
        </Text>
      </Col>
    );
  };

  return (
    <Card title="相对表现摘要" size="small">
      <Row gutter={[16, 16]}>
        {renderComparison(wealth_vs_avg, '财富差距', <DollarOutlined />)}
        {renderComparison(income_vs_avg, '收入差距', <RiseOutlined />)}
        {renderComparison(skill_vs_avg, '技能差距', <TrophyOutlined />)}
      </Row>
      <Divider style={{ margin: '16px 0' }} />
      <div style={{ textAlign: 'center' }}>
        <Tag color="blue" icon={<UserOutlined />} style={{ fontSize: 14, padding: '6px 16px' }}>
          当前职级: {career_level}
        </Tag>
      </div>
    </Card>
  );
};

/**
 * 主组件：Agent环境上下文
 */
const AgentEnvironmentContext = ({ agentId, currentStep }) => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      if (!agentId) return;

      try {
        setLoading(true);
        const response = await axios.get(
          `${API_BASE}/api/agent/${agentId}/environment-context`
        );
        setData(response.data);
        setError(null);
      } catch (err) {
        console.error('Failed to fetch agent environment context:', err);
        setError(err.message || 'Failed to load data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [agentId]);

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 50 }}>
        <Spin size="large" />
        <div style={{ marginTop: 16 }}>加载环境上下文数据...</div>
      </div>
    );
  }

  if (error) {
    return (
      <Alert
        message="加载失败"
        description={
          <div>
            <p>{error}</p>
            <p style={{ marginTop: 8, fontSize: 12, color: '#666' }}>
              提示：环境背景数据需要完整的模拟数据支持。请确保已运行模拟并生成数据文件。
            </p>
          </div>
        }
        type="error"
        showIcon
      />
    );
  }

  if (!data) {
    return (
      <Alert
        message="暂无数据"
        description="未找到该Agent的环境上下文数据"
        type="info"
        showIcon
      />
    );
  }

  const { ranking, comparison, environment_impact_analysis, summary, agent_info } = data;

  return (
    <div style={{ padding: 16 }}>
      <Row gutter={[16, 16]}>
        {/* 第一行：排名 */}
        <Col span={24}>
          <AgentRankingCard agentId={agentId} ranking={ranking} agentInfo={agent_info} />
        </Col>

        {/* 第二行：相对表现摘要 */}
        <Col span={24}>
          <RelativePerformanceSummary agentId={agentId} summary={summary} />
        </Col>

        {/* 第三行：对比图表 */}
        <Col span={24}>
          <AgentVsAverageChart agentId={agentId} comparison={comparison} />
        </Col>

        {/* 第四行：环境冲击分析 */}
        <Col span={24}>
          <EnvironmentImpactAnalysis agentId={agentId} impactAnalysis={environment_impact_analysis} />
        </Col>
      </Row>
    </div>
  );
};

export default AgentEnvironmentContext;
