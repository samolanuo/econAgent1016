/**
 * 环境冲击分析组件 - 个体Agent视角
 *
 * 展示：
 * - 失业冲击事件 - 失业率高峰期间该Agent的劳动反应
 * - 价格冲击事件 - 价格变化与该Agent消费的关系
 * - 相关性分析 - 环境指标与Agent行为的相关系数
 * - 适应指标 - 高压力vs稳定时期的经济表现对比
 */

import React from 'react';
import {
  Card, Row, Col, Alert, Empty, Statistic, Progress, Tag, Timeline,
  Typography, Space, Descriptions, Divider, Table
} from 'antd';
import {
  ArrowUpOutlined, ArrowDownOutlined, WarningOutlined,
  CheckCircleOutlined, ExclamationOutlined, DollarOutlined,
  ThunderboltOutlined, HomeOutlined
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';

const { Title, Text, Paragraph } = Typography;

/**
 * 失业冲击事件组件
 */
const UnemploymentShocksSection = ({ shocks }) => {
  if (!shocks || shocks.length === 0) {
    return (
      <Card title="失业冲击事件" size="small">
        <Alert
          message="无失业冲击事件"
          description="该Agent在模拟期间未遭遇显著失业率冲击"
          type="success"
          showIcon
        />
      </Card>
    );
  }

  return (
    <Card title="失业冲击事件" size="small">
      <Space direction="vertical" style={{ width: '100%' }}>
        {shocks.map((shock, idx) => {
          const reactionColor = {
            'increased_effort': 'green',
            'normal': 'blue',
            'reduced_effort': 'orange'
          };

          const reactionLabel = {
            'increased_effort': '增加努力',
            'normal': '正常反应',
            'reduced_effort': '减少努力'
          };

          return (
            <div key={idx} style={{
              padding: '16px',
              background: '#fafafa',
              borderRadius: 8,
              borderLeft: '4px solid #1890ff'
            }}>
              <Row gutter={[16, 12]}>
                <Col span={24}>
                  <Space>
                    <Text strong>{shock.period}</Text>
                    <Tag color={reactionColor[shock.reaction]}>
                      {reactionLabel[shock.reaction]}
                    </Tag>
                    {shock.was_unemployed && (
                      <Tag color="red" icon={<ExclamationOutlined />}>
                        经历失业
                      </Tag>
                    )}
                  </Space>
                </Col>

                <Col span={6}>
                  <Statistic
                    title="失业率"
                    value={shock.unemployment_rate_avg}
                    suffix="%"
                    valueStyle={{ fontSize: 16 }}
                  />
                </Col>

                <Col span={6}>
                  <Statistic
                    title="冲击前劳动"
                    value={shock.agent_labor_before}
                    suffix="h"
                    valueStyle={{ fontSize: 16 }}
                  />
                </Col>

                <Col span={6}>
                  <Statistic
                    title="冲击期劳动"
                    value={shock.agent_labor_during}
                    suffix="h"
                    valueStyle={{ fontSize: 16 }}
                  />
                </Col>

                <Col span={6}>
                  <Statistic
                    title="劳动变化"
                    value={shock.labor_change_pct}
                    suffix="%"
                    prefix={shock.labor_change_pct > 0 ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
                    valueStyle={{
                      fontSize: 16,
                      color: shock.labor_change_pct > 0 ? '#3f8600' : '#cf1322'
                    }}
                  />
                </Col>
              </Row>

              {/* 解释 */}
              <div style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid #eee' }}>
                <Text type="secondary" style={{ fontSize: 12 }}>
                  {shock.labor_change_pct > 5
                    ? `在失业率达到${shock.unemployment_rate_avg.toFixed(1)}%的高峰时期，该Agent增加了劳动时长(+${shock.labor_change_pct.toFixed(1)}%)，体现了"失业恐惧效应"。`
                    : shock.labor_change_pct > -5
                      ? `在失业率达到${shock.unemployment_rate_avg.toFixed(1)}%的高峰时期，该Agent的劳动时长基本保持不变，反应相对稳定。`
                      : `在失业率达到${shock.unemployment_rate_avg.toFixed(1)}%的高峰时期，该Agent减少了劳动时长(${shock.labor_change_pct.toFixed(1)}%)，可能因为已经失业或者选择了减少工作。`}
                </Text>
              </div>
            </div>
          );
        })}
      </Space>
    </Card>
  );
};

/**
 * 价格冲击事件组件
 */
const PriceShocksSection = ({ shocks }) => {
  if (!shocks || shocks.length === 0) {
    return (
      <Card title="价格冲击事件" size="small">
        <Alert
          message="无价格冲击事件"
          description="该Agent在模拟期间未遭遇显著价格波动冲击"
          type="success"
          showIcon
        />
      </Card>
    );
  }

  return (
    <Card title="价格冲击事件" size="small">
      <Space direction="vertical" style={{ width: '100%' }}>
        {shocks.map((shock, idx) => {
          const shockType = shock.direction === 'inflation' ? '通胀冲击' : '通缩冲击';
          const shockColor = shock.direction === 'inflation' ? '#ff7a45' : '#52c41a';

          return (
            <div key={idx} style={{
              padding: '16px',
              background: '#fafafa',
              borderRadius: 8,
              borderLeft: `4px solid ${shockColor}`
            }}>
              <Row gutter={[16, 12]}>
                <Col span={24}>
                  <Space>
                    <Text strong>{shock.period}</Text>
                    <Tag color={shock.direction === 'inflation' ? 'orange' : 'cyan'}>
                      {shockType}
                    </Tag>
                  </Space>
                </Col>

                <Col span={6}>
                  <Statistic
                    title="价格变化"
                    value={Math.abs(shock.price_change_pct)}
                    suffix="%"
                    prefix={shock.price_change_pct > 0 ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
                    valueStyle={{
                      fontSize: 16,
                      color: shock.price_change_pct > 0 ? '#ff7a45' : '#52c41a'
                    }}
                  />
                </Col>

                <Col span={6}>
                  <Statistic
                    title="消费前"
                    value={shock.consumption_before}
                    valueStyle={{ fontSize: 16 }}
                  />
                </Col>

                <Col span={6}>
                  <Statistic
                    title="消费后"
                    value={shock.consumption_after}
                    valueStyle={{ fontSize: 16 }}
                  />
                </Col>

                <Col span={6}>
                  <Statistic
                    title="消费变化"
                    value={Math.abs(shock.consumption_change_pct)}
                    suffix="%"
                    prefix={shock.consumption_change_pct > 0 ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
                    valueStyle={{
                      fontSize: 16,
                      color: shock.consumption_change_pct > 0 ? '#3f8600' : '#cf1322'
                    }}
                  />
                </Col>
              </Row>

              <div style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid #eee' }}>
                <Text type="secondary" style={{ fontSize: 12 }}>
                  {shock.direction === 'inflation'
                    ? `价格上升${shock.price_change_pct.toFixed(2)}%（通胀冲击）。该Agent的消费反应：${
                      shock.consumption_change_pct < -2
                        ? `明显下降(${shock.consumption_change_pct.toFixed(1)}%)，表现出对购买力下降的敏感反应。`
                        : `基本保持稳定(${shock.consumption_change_pct.toFixed(1)}%)，表现出较强的消费平滑能力。`
                    }`
                    : `价格下降${Math.abs(shock.price_change_pct).toFixed(2)}%（通缩冲击）。该Agent的消费反应：${
                      shock.consumption_change_pct > 2
                        ? `明显上升(${shock.consumption_change_pct.toFixed(1)}%)，体现了对价格下降的正面回应。`
                        : `基本保持稳定(${shock.consumption_change_pct.toFixed(1)}%)，可能是延迟购买或已达消费饱和。`
                    }`}
                </Text>
              </div>
            </div>
          );
        })}
      </Space>
    </Card>
  );
};

/**
 * 相关性分析组件
 */
const CorrelationAnalysisSection = ({ correlations }) => {
  if (!correlations) return null;

  const {
    unemployment_vs_labor = 0,
    price_vs_consumption = 0
  } = correlations;

  // 相关性强度评估
  const getCorrelationStrength = (corr) => {
    const absCorr = Math.abs(corr);
    if (absCorr >= 0.7) return { label: '强相关', color: 'red' };
    if (absCorr >= 0.4) return { label: '中等相关', color: 'orange' };
    if (absCorr >= 0.2) return { label: '弱相关', color: 'blue' };
    return { label: '极弱相关', color: 'green' };
  };

  const unemp_strength = getCorrelationStrength(unemployment_vs_labor);
  const price_strength = getCorrelationStrength(price_vs_consumption);

  return (
    <Card title="环境-行为相关性分析" size="small">
      <Paragraph type="secondary" style={{ marginBottom: 16 }}>
        分析环境指标与该Agent行为决策之间的关系强度（相关系数）
      </Paragraph>

      <Row gutter={[16, 16]}>
        {/* 失业率vs劳动 */}
        <Col span={12}>
          <div style={{
            padding: '16px',
            background: '#fafafa',
            borderRadius: 8,
            borderLeft: '4px solid #1890ff'
          }}>
            <Text strong>失业率 vs 劳动时长</Text>
            <div style={{ marginTop: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Text>相关系数：</Text>
                <Text strong style={{ fontSize: 18, color: unemployment_vs_labor > 0 ? '#ff7a45' : '#1890ff' }}>
                  {unemployment_vs_labor > 0 ? '+' : ''}{unemployment_vs_labor.toFixed(3)}
                </Text>
              </div>
              <div style={{ marginTop: 8 }}>
                <Tag color={unemp_strength.color}>{unemp_strength.label}</Tag>
              </div>

              <div style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid #eee' }}>
                <Text type="secondary" style={{ fontSize: 12, lineHeight: '1.6' }}>
                  {unemployment_vs_labor > 0.3
                    ? `正相关：当失业率上升时，该Agent倾向于增加劳动时长。这反映了"失业恐惧效应"——在经济不确定性增加时，Agent通过增加工作来应对风险。`
                    : unemployment_vs_labor > 0
                      ? `弱正相关：失业率和劳动时长有轻微正相关，该Agent对经济压力的反应不够敏感。`
                      : unemployment_vs_labor < -0.3
                        ? `负相关：当失业率上升时，该Agent反而减少劳动时长。这可能因为已经失业或缺乏工作机会。`
                        : `几乎无相关：该Agent的劳动决策与失业率基本无关，可能有其他因素主导其工作选择。`}
                </Text>
              </div>
            </div>
          </div>
        </Col>

        {/* 价格vs消费 */}
        <Col span={12}>
          <div style={{
            padding: '16px',
            background: '#fafafa',
            borderRadius: 8,
            borderLeft: '4px solid #52c41a'
          }}>
            <Text strong>价格 vs 消费支出</Text>
            <div style={{ marginTop: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Text>相关系数：</Text>
                <Text strong style={{ fontSize: 18, color: price_vs_consumption > 0 ? '#ff7a45' : '#1890ff' }}>
                  {price_vs_consumption > 0 ? '+' : ''}{price_vs_consumption.toFixed(3)}
                </Text>
              </div>
              <div style={{ marginTop: 8 }}>
                <Tag color={price_strength.color}>{price_strength.label}</Tag>
              </div>

              <div style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid #eee' }}>
                <Text type="secondary" style={{ fontSize: 12, lineHeight: '1.6' }}>
                  {price_vs_consumption < -0.3
                    ? `强负相关：当价格上升时，该Agent的消费明显下降。这反映了典型的"价格敏感性"——购买力下降会直接减少消费。`
                    : price_vs_consumption < 0
                      ? `弱负相关：价格和消费有轻微负相关，该Agent有一定的消费平滑能力。`
                      : price_vs_consumption > 0.3
                        ? `正相关：当价格上升时，该Agent的消费反而增加。这可能因为名义收入增加（如工资上升）抵消了价格效应。`
                        : `几乎无相关：该Agent的消费决策与价格基本无关，可能其他因素（如财富、偏好）更为重要。`}
                </Text>
              </div>
            </div>
          </div>
        </Col>
      </Row>
    </Card>
  );
};

/**
 * 适应指标组件 - 高压力vs稳定时期对比
 */
const AdaptationMetricsSection = ({ metrics }) => {
  if (!metrics) return null;

  const { high_stress, stable } = metrics;

  if (!high_stress || !stable || Object.keys(high_stress).length === 0) {
    return (
      <Card title="适应指标" size="small">
        <Alert
          message="数据不足"
          description="无法进行高压力vs稳定时期的对比分析"
          type="info"
          showIcon
        />
      </Card>
    );
  }

  // 创建对比表数据
  const comparisonData = [
    {
      metric: '平均收入',
      high_stress: high_stress.avg_income || 0,
      stable: stable.avg_income || 0,
      unit: '元'
    },
    {
      metric: '平均消费',
      high_stress: high_stress.avg_consumption || 0,
      stable: stable.avg_consumption || 0,
      unit: '元'
    },
    {
      metric: '平均劳动',
      high_stress: high_stress.avg_labor || 0,
      stable: stable.avg_labor || 0,
      unit: '小时'
    },
    {
      metric: '就业率',
      high_stress: high_stress.employment_rate || 0,
      stable: stable.employment_rate || 0,
      unit: '%'
    },
    {
      metric: '储蓄率',
      high_stress: (high_stress.savings_rate || 0) * 100,
      stable: (stable.savings_rate || 0) * 100,
      unit: '%'
    },
    {
      metric: '财富日增长',
      high_stress: high_stress.avg_wealth_change || 0,
      stable: stable.avg_wealth_change || 0,
      unit: '元'
    }
  ];

  const columns = [
    {
      title: '经济指标',
      dataIndex: 'metric',
      key: 'metric',
      width: '30%'
    },
    {
      title: '高压力时期',
      key: 'high_stress',
      width: '25%',
      render: (_, record) => (
        <div>
          <Text strong>{record.high_stress.toFixed(2)}</Text>
          <Text type="secondary" style={{ marginLeft: 4 }}>{record.unit}</Text>
        </div>
      )
    },
    {
      title: '稳定时期',
      key: 'stable',
      width: '25%',
      render: (_, record) => (
        <div>
          <Text strong>{record.stable.toFixed(2)}</Text>
          <Text type="secondary" style={{ marginLeft: 4 }}>{record.unit}</Text>
        </div>
      )
    },
    {
      title: '差异',
      key: 'diff',
      width: '20%',
      render: (_, record) => {
        const diff = record.high_stress - record.stable;
        const diffPct = record.stable !== 0 ? (diff / record.stable * 100) : 0;
        return (
          <div>
            <Text style={{
              color: diff > 0 ? '#3f8600' : diff < 0 ? '#cf1322' : '#666'
            }}>
              {diff > 0 ? '+' : ''}{diff.toFixed(2)}
            </Text>
            <Text type="secondary" style={{ marginLeft: 4 }}>
              ({diffPct > 0 ? '+' : ''}{diffPct.toFixed(1)}%)
            </Text>
          </div>
        );
      }
    }
  ];

  return (
    <Card title="适应指标 - 高压力vs稳定时期对比" size="small">
      <Table
        dataSource={comparisonData}
        columns={columns}
        pagination={false}
        rowKey="metric"
        size="small"
      />

      {/* 分析摘要 */}
      <div style={{ marginTop: 16, paddingTop: 16, borderTop: '1px solid #eee' }}>
        <Text strong>分析摘要：</Text>
        <div style={{ marginTop: 8 }}>
          <Paragraph type="secondary" style={{ fontSize: 12, lineHeight: '1.6' }}>
            {high_stress.avg_income > stable.avg_income
              ? `• 收入：高压力时期收入更高(+${((high_stress.avg_income / stable.avg_income - 1) * 100).toFixed(1)}%)，可能因为Agent被迫增加劳动时长。`
              : `• 收入：高压力时期收入更低(${((high_stress.avg_income / stable.avg_income - 1) * 100).toFixed(1)}%)，可能因为失业或工作机会减少。`}
            <br />
            {high_stress.avg_consumption > stable.avg_consumption
              ? `• 消费：高压力时期消费更高，说明Agent难以有效调整消费以应对收入变化。`
              : `• 消费：高压力时期消费更低，表现出Agent的消费平滑和风险应对能力。`}
            <br />
            {high_stress.savings_rate > stable.savings_rate
              ? `• 储蓄：高压力时期储蓄率更高(${(high_stress.savings_rate * 100).toFixed(1)}%)，表明Agent在经济压力下选择保守的储蓄策略。`
              : `• 储蓄：高压力时期储蓄率更低(${(high_stress.savings_rate * 100).toFixed(1)}%)，可能因为收入下降被迫消耗储蓄。`}
          </Paragraph>
        </div>
      </div>
    </Card>
  );
};

/**
 * 主组件：环境冲击分析
 */
const EnvironmentImpactAnalysis = ({ agentId, impactAnalysis }) => {
  if (!impactAnalysis) {
    return <Empty description="无环境冲击分析数据" />;
  }

  const {
    unemployment_shocks = [],
    price_shocks = [],
    correlations = {},
    adaptation_metrics = {}
  } = impactAnalysis;

  return (
    <div style={{ padding: 16 }}>
      <Row gutter={[16, 16]}>
        {/* 第一行：失业冲击 */}
        <Col span={24}>
          <UnemploymentShocksSection shocks={unemployment_shocks} />
        </Col>

        {/* 第二行：价格冲击 */}
        <Col span={24}>
          <PriceShocksSection shocks={price_shocks} />
        </Col>

        {/* 第三行：相关性分析 */}
        <Col span={24}>
          <CorrelationAnalysisSection correlations={correlations} />
        </Col>

        {/* 第四行：适应指标 */}
        <Col span={24}>
          <AdaptationMetricsSection metrics={adaptation_metrics} />
        </Col>
      </Row>
    </div>
  );
};

export default EnvironmentImpactAnalysis;
