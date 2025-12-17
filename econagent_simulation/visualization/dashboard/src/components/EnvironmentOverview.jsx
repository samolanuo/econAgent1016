/**
 * Environment Overview Component - 增强版环境信息模块
 *
 * 包含：
 * - 环境指标历史趋势图
 * - 宏观经济汇总
 * - 全体 Agent 统计
 * - 经济健康度评分
 */

import React, { useState, useEffect } from 'react';
import {
  Card, Row, Col, Statistic, Progress, Tag, Alert, Spin, Tooltip,
  Typography, Space, Descriptions, Divider
} from 'antd';
import {
  ArrowUpOutlined, ArrowDownOutlined, CheckCircleOutlined,
  WarningOutlined, CloseCircleOutlined, TeamOutlined,
  DollarOutlined, RiseOutlined, FallOutlined, BankOutlined,
  TrophyOutlined, UserOutlined
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import axios from 'axios';

const { Title, Text, Paragraph } = Typography;

const API_BASE = 'http://localhost:5002';

/**
 * 经济健康度仪表盘
 */
const HealthScoreGauge = ({ healthScore }) => {
  if (!healthScore) return null;

  const { total_score, overall_status, overall_label, dimensions } = healthScore;

  const statusColors = {
    excellent: '#52c41a',
    good: '#1890ff',
    warning: '#faad14',
    danger: '#ff4d4f'
  };

  const gaugeOption = {
    series: [{
      type: 'gauge',
      startAngle: 180,
      endAngle: 0,
      min: 0,
      max: 100,
      splitNumber: 10,
      radius: '100%',
      center: ['50%', '70%'],
      axisLine: {
        lineStyle: {
          width: 20,
          color: [
            [0.55, '#ff4d4f'],
            [0.70, '#faad14'],
            [0.85, '#1890ff'],
            [1, '#52c41a']
          ]
        }
      },
      pointer: {
        icon: 'path://M12.8,0.7l12,40.1H0.7L12.8,0.7z',
        length: '60%',
        width: 12,
        offsetCenter: [0, '-20%'],
        itemStyle: {
          color: statusColors[overall_status] || '#666'
        }
      },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: {
        distance: 25,
        fontSize: 10,
        color: '#666'
      },
      title: {
        offsetCenter: [0, '10%'],
        fontSize: 14,
        color: '#333'
      },
      detail: {
        fontSize: 24,
        offsetCenter: [0, '-40%'],
        valueAnimation: true,
        formatter: (value) => `${value}`,
        color: statusColors[overall_status] || '#666'
      },
      data: [{
        value: total_score,
        name: overall_label
      }]
    }]
  };

  return (
    <Card title="经济健康度" size="small">
      <ReactECharts option={gaugeOption} style={{ height: 200 }} />
      <Row gutter={[12, 16]} style={{ marginTop: 24 }}>
        {Object.entries(dimensions).map(([key, dim]) => (
          <Col span={12} key={key}>
            <div style={{
              padding: '12px',
              background: '#fafafa',
              borderRadius: 4,
              minHeight: '68px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between'
            }}>
              <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '6px'
              }}>
                <Text strong style={{ fontSize: 12 }}>{dim.label}</Text>
                <Tag color={
                  dim.status === 'good' ? 'green' :
                  dim.status === 'warning' ? 'orange' : 'red'
                }>
                  {dim.score}分
                </Tag>
              </div>
              <Text type="secondary" style={{ fontSize: 11, lineHeight: '1.4' }}>{dim.description}</Text>
            </div>
          </Col>
        ))}
      </Row>
    </Card>
  );
};

/**
 * 环境指标历史趋势图
 */
const EnvironmentTrendChart = ({ history }) => {
  if (!history || history.length === 0) return null;

  const option = {
    title: {
      text: '环境指标历史趋势',
      left: 'center',
      textStyle: { fontSize: 14 }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' }
    },
    legend: {
      data: ['价格水平', '通胀率', '失业率'],
      top: 30
    },
    grid: {
      left: 50,
      right: 50,
      top: 70,
      bottom: 30
    },
    xAxis: {
      type: 'category',
      data: history.map((_, idx) => `第${idx + 1}月`),
      axisLabel: { fontSize: 10 }
    },
    yAxis: [
      {
        type: 'value',
        name: '价格',
        position: 'left',
        axisLabel: { fontSize: 10 }
      },
      {
        type: 'value',
        name: '百分比 (%)',
        position: 'right',
        axisLabel: {
          fontSize: 10,
          formatter: '{value}%'
        }
      }
    ],
    series: [
      {
        name: '价格水平',
        type: 'line',
        data: history.map(h => h.price?.toFixed(4)),
        smooth: true,
        itemStyle: { color: '#1890ff' }
      },
      {
        name: '通胀率',
        type: 'line',
        yAxisIndex: 1,
        data: history.map(h => (h.inflation * 100)?.toFixed(2)),
        smooth: true,
        itemStyle: { color: '#ff7a45' }
      },
      {
        name: '失业率',
        type: 'line',
        yAxisIndex: 1,
        data: history.map(h => (h.unemployment_rate * 100)?.toFixed(2)),
        smooth: true,
        itemStyle: { color: '#722ed1' }
      }
    ]
  };

  return (
    <Card title="环境指标趋势" size="small">
      <ReactECharts option={option} style={{ height: 300 }} />
    </Card>
  );
};

/**
 * 宏观经济指标卡片
 */
const MacroIndicators = ({ macro }) => {
  if (!macro) return null;

  const formatPercent = (val) => val !== undefined ? `${val.toFixed(2)}%` : '-';

  return (
    <Card title="宏观经济指标" size="small">
      <Row gutter={[16, 16]}>
        <Col span={8}>
          <Statistic
            title="平均失业率"
            value={macro.avg_unemployment_rate}
            precision={2}
            suffix="%"
            valueStyle={{ fontSize: 18 }}
            prefix={macro.avg_unemployment_rate > 5 ? <WarningOutlined style={{ color: '#faad14' }} /> : null}
          />
        </Col>
        <Col span={8}>
          <Statistic
            title="平均通胀率"
            value={macro.avg_inflation_rate}
            precision={2}
            suffix="%"
            valueStyle={{ fontSize: 18 }}
          />
        </Col>
        <Col span={8}>
          <Statistic
            title="平均GDP增长率"
            value={macro.avg_gdp_growth_rate}
            precision={2}
            suffix="%"
            valueStyle={{
              fontSize: 18,
              color: macro.avg_gdp_growth_rate > 0 ? '#3f8600' : '#cf1322'
            }}
            prefix={macro.avg_gdp_growth_rate > 0 ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
          />
        </Col>
      </Row>
      <Divider style={{ margin: '12px 0' }} />
      <Row gutter={[16, 16]}>
        <Col span={8}>
          <Statistic
            title="当前基尼系数"
            value={macro.current_gini}
            precision={4}
            valueStyle={{ fontSize: 18 }}
          />
        </Col>
        <Col span={8}>
          <Statistic
            title="当前CPI"
            value={macro.current_cpi}
            precision={2}
            valueStyle={{ fontSize: 18 }}
          />
        </Col>
        <Col span={8}>
          <Statistic
            title="模拟周期"
            value={macro.simulation_period}
            valueStyle={{ fontSize: 14 }}
          />
        </Col>
      </Row>
    </Card>
  );
};

/**
 * Agent 统计卡片
 */
const AgentStatistics = ({ agentStats }) => {
  if (!agentStats) return null;

  const { wealth_distribution, career_distribution, employment_rate, avg_wealth, avg_skill, total_agents } = agentStats;

  // 职业分布饼图
  const careerPieOption = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      top: 'center'
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['60%', '50%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 4,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: { show: false },
      emphasis: {
        label: {
          show: true,
          fontSize: 12,
          fontWeight: 'bold'
        }
      },
      labelLine: { show: false },
      data: [
        { value: career_distribution?.L1 || 0, name: 'L1 初级', itemStyle: { color: '#52c41a' } },
        { value: career_distribution?.L2 || 0, name: 'L2 中级', itemStyle: { color: '#1890ff' } },
        { value: career_distribution?.L3 || 0, name: 'L3 高级', itemStyle: { color: '#722ed1' } }
      ]
    }]
  };

  // 财富分布箱线图数据
  const wealthBoxOption = {
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        return `最小值: ${wealth_distribution?.min?.toFixed(2)}<br/>
                Q1: ${wealth_distribution?.q1?.toFixed(2)}<br/>
                中位数: ${wealth_distribution?.median?.toFixed(2)}<br/>
                Q3: ${wealth_distribution?.q3?.toFixed(2)}<br/>
                最大值: ${wealth_distribution?.max?.toFixed(2)}`;
      }
    },
    grid: {
      left: 50,
      right: 20,
      top: 20,
      bottom: 30
    },
    xAxis: {
      type: 'category',
      data: ['财富分布']
    },
    yAxis: {
      type: 'value',
      name: '财富'
    },
    series: [{
      type: 'boxplot',
      data: [[
        wealth_distribution?.min || 0,
        wealth_distribution?.q1 || 0,
        wealth_distribution?.median || 0,
        wealth_distribution?.q3 || 0,
        wealth_distribution?.max || 0
      ]],
      itemStyle: { color: '#1890ff' }
    }]
  };

  return (
    <Card title="全体 Agent 统计" size="small">
      <Row gutter={[16, 16]}>
        {/* 左侧：基础统计 */}
        <Col span={8}>
          <Space direction="vertical" style={{ width: '100%' }}>
            <Statistic
              title={<span><TeamOutlined /> Agent 总数</span>}
              value={total_agents}
              valueStyle={{ fontSize: 24 }}
            />
            <Statistic
              title="就业率"
              value={employment_rate}
              precision={1}
              suffix="%"
              valueStyle={{
                color: employment_rate >= 95 ? '#3f8600' : employment_rate >= 90 ? '#1890ff' : '#cf1322'
              }}
            />
            <div style={{ marginTop: 8 }}>
              <Text type="secondary">就业: {agentStats.employed_count}</Text>
              <Text type="secondary" style={{ marginLeft: 8 }}>失业: {agentStats.unemployed_count}</Text>
            </div>
          </Space>
        </Col>

        {/* 中间：职业分布 */}
        <Col span={8}>
          <Text strong style={{ display: 'block', marginBottom: 8 }}>职业等级分布</Text>
          <ReactECharts option={careerPieOption} style={{ height: 150 }} />
        </Col>

        {/* 右侧：财富统计 */}
        <Col span={8}>
          <Space direction="vertical" style={{ width: '100%' }}>
            <Statistic
              title={<span><DollarOutlined /> 平均财富</span>}
              value={avg_wealth}
              precision={2}
              valueStyle={{ fontSize: 18 }}
            />
            <Statistic
              title={<span><TrophyOutlined /> 平均技能</span>}
              value={avg_skill}
              precision={4}
              valueStyle={{ fontSize: 18 }}
            />
            <div style={{ marginTop: 8 }}>
              <Text type="secondary" style={{ fontSize: 11 }}>
                财富范围: {wealth_distribution?.min?.toFixed(0)} - {wealth_distribution?.max?.toFixed(0)}
              </Text>
            </div>
          </Space>
        </Col>
      </Row>
    </Card>
  );
};

/**
 * GDP 和经济增长趋势图
 */
const GrowthTrendChart = ({ history }) => {
  if (!history || history.length === 0) return null;

  const option = {
    title: {
      text: 'GDP增长与基尼系数趋势',
      left: 'center',
      textStyle: { fontSize: 14 }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    legend: {
      data: ['GDP增长率', '基尼系数'],
      top: 30
    },
    grid: {
      left: 50,
      right: 50,
      top: 70,
      bottom: 30
    },
    xAxis: {
      type: 'category',
      data: history.map((_, idx) => `第${idx + 1}月`),
      axisLabel: { fontSize: 10 }
    },
    yAxis: [
      {
        type: 'value',
        name: 'GDP增长率 (%)',
        position: 'left',
        axisLabel: { fontSize: 10 }
      },
      {
        type: 'value',
        name: '基尼系数',
        position: 'right',
        min: 0,
        max: 0.5,
        axisLabel: { fontSize: 10 }
      }
    ],
    series: [
      {
        name: 'GDP增长率',
        type: 'bar',
        data: history.map(h => h.gdp_growth_rate || 0),
        itemStyle: {
          color: (params) => params.value >= 0 ? '#52c41a' : '#ff4d4f'
        }
      },
      {
        name: '基尼系数',
        type: 'line',
        yAxisIndex: 1,
        data: history.map(h => h.gini_coefficient || 0),
        smooth: true,
        itemStyle: { color: '#faad14' },
        lineStyle: { width: 2 }
      }
    ]
  };

  return (
    <Card title="经济增长趋势" size="small">
      <ReactECharts option={option} style={{ height: 250 }} />
    </Card>
  );
};

/**
 * 主组件：环境概览
 */
const EnvironmentOverview = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const response = await axios.get(`${API_BASE}/api/environment/overview`);
        setData(response.data);
        setError(null);
      } catch (err) {
        console.error('Failed to fetch environment overview:', err);
        setError(err.message || 'Failed to load data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 50 }}>
        <Spin size="large" />
        <div style={{ marginTop: 16 }}>加载环境数据中...</div>
      </div>
    );
  }

  if (error) {
    return (
      <Alert
        message="加载失败"
        description={error}
        type="error"
        showIcon
      />
    );
  }

  if (!data) {
    return (
      <Alert
        message="暂无数据"
        description="未找到环境数据"
        type="info"
        showIcon
      />
    );
  }

  const { history, macro_summary, agent_stats, health_score } = data;

  return (
    <div style={{ padding: 16 }}>
      <Row gutter={[16, 16]}>
        {/* 第一行：经济健康度 + 宏观指标 */}
        <Col span={10}>
          <HealthScoreGauge healthScore={health_score} />
        </Col>
        <Col span={14}>
          <MacroIndicators macro={macro_summary} />
        </Col>

        {/* 第二行：环境趋势图 */}
        <Col span={24}>
          <EnvironmentTrendChart history={history} />
        </Col>

        {/* 第三行：Agent 统计 */}
        <Col span={24}>
          <AgentStatistics agentStats={agent_stats} />
        </Col>

        {/* 第四行：增长趋势 */}
        <Col span={24}>
          <GrowthTrendChart history={history} />
        </Col>
      </Row>
    </div>
  );
};

export default EnvironmentOverview;
