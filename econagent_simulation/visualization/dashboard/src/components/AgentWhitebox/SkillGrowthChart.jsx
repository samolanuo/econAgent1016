import React from 'react';
import { Card, Typography, Progress, Row, Col, Statistic, Tag, Space, Tooltip } from 'antd';
import ReactECharts from 'echarts-for-react';
import {
  RiseOutlined,
  FallOutlined,
  TrophyOutlined,
  InfoCircleOutlined
} from '@ant-design/icons';

const { Text, Paragraph } = Typography;

/**
 * 技能成长图表组件
 * 展示 agent 技能变化和职业晋升进度
 */
const SkillGrowthChart = ({ growth, trajectory }) => {
  if (!growth) {
    return <Card title="技能成长" loading={true} />;
  }

  const {
    skill_before,
    skill_after,
    skill_gain,
    skill_gain_percent,
    career_before,
    career_after,
    career_promoted,
    income_multiplier_before,
    income_multiplier_after,
    next_promotion_threshold,
    progress_to_next,
    explanation
  } = growth;

  // 职业等级配置
  const careerConfig = {
    'L1': { name: '初级', color: '#1890ff', threshold: 0 },
    'L2': { name: '中级', color: '#52c41a', threshold: 1.3 },
    'L3': { name: '高级', color: '#722ed1', threshold: 1.6 },
  };

  // 构建技能历史图表数据
  const buildChartOption = () => {
    if (!trajectory || trajectory.length === 0) return null;

    const skillValues = trajectory.map(t => t.growth?.skill_after || t.state_after?.skill || 1);
    const minSkill = Math.min(...skillValues);
    const maxSkill = Math.max(...skillValues);

    return {
      title: {
        text: '技能成长轨迹',
        left: 'center',
        textStyle: { fontSize: 14 }
      },
      tooltip: {
        trigger: 'axis',
        formatter: (params) => {
          const point = params[0];
          return `第 ${point.dataIndex + 1} 月<br/>技能: ${point.value.toFixed(3)}`;
        }
      },
      xAxis: {
        type: 'category',
        data: trajectory.map((_, idx) => `${idx + 1}`),
        name: '月份',
        nameLocation: 'middle',
        nameGap: 25
      },
      yAxis: {
        type: 'value',
        name: '技能水平',
        nameLocation: 'middle',
        nameGap: 40,
        min: minSkill * 0.95,
        max: maxSkill * 1.05
      },
      series: [
        {
          data: skillValues,
          type: 'line',
          smooth: true,
          itemStyle: { color: '#1890ff' },
          lineStyle: { width: 3 },
          areaStyle: {
            color: {
              type: 'linear',
              x: 0, y: 0, x2: 0, y2: 1,
              colorStops: [
                { offset: 0, color: 'rgba(24, 144, 255, 0.3)' },
                { offset: 1, color: 'rgba(24, 144, 255, 0.05)' }
              ]
            }
          },
          markLine: {
            silent: true,
            lineStyle: { type: 'dashed' },
            data: [
              { yAxis: 1.3, label: { formatter: 'L2 门槛 (1.3)' } },
              { yAxis: 1.6, label: { formatter: 'L3 门槛 (1.6)' } }
            ]
          }
        }
      ],
      grid: { left: 60, right: 30, top: 50, bottom: 40 }
    };
  };

  const chartOption = buildChartOption();

  return (
    <Card
      title={
        <Space>
          <TrophyOutlined />
          <span>技能成长</span>
          <Tooltip title="展示 Agent 的技能变化和职业晋升情况">
            <InfoCircleOutlined style={{ color: '#8c8c8c' }} />
          </Tooltip>
        </Space>
      }
    >
      {/* 技能变化统计 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Statistic
            title="技能变化"
            value={skill_gain}
            precision={4}
            valueStyle={{
              color: skill_gain > 0 ? '#52c41a' : skill_gain < 0 ? '#ff4d4f' : '#8c8c8c'
            }}
            prefix={skill_gain > 0 ? <RiseOutlined /> : skill_gain < 0 ? <FallOutlined /> : null}
          />
        </Col>
        <Col span={8}>
          <Statistic
            title="当前技能"
            value={skill_after}
            precision={3}
            valueStyle={{ color: '#1890ff' }}
          />
        </Col>
        <Col span={8}>
          <div>
            <Text type="secondary">当前等级</Text>
            <div style={{ marginTop: 8 }}>
              <Tag color={careerConfig[career_after]?.color || 'default'} style={{ fontSize: 16, padding: '4px 12px' }}>
                {careerConfig[career_after]?.name || career_after}
              </Tag>
              {career_promoted && (
                <Tag color="gold" style={{ marginLeft: 8 }}>
                  晋升!
                </Tag>
              )}
            </div>
          </div>
        </Col>
      </Row>

      {/* 晋升进度 */}
      {next_promotion_threshold !== Infinity && (
        <Card size="small" style={{ background: '#fafafa', marginBottom: 16 }}>
          <Text type="secondary">距离下次晋升 ({career_after === 'L1' ? 'L2' : 'L3'})</Text>
          <Progress
            percent={Math.min(progress_to_next, 100)}
            status={progress_to_next >= 100 ? 'success' : 'active'}
            strokeColor={{
              '0%': '#1890ff',
              '100%': '#52c41a'
            }}
          />
          <Text type="secondary" style={{ fontSize: 12 }}>
            当前: {skill_after.toFixed(3)} / 目标: {next_promotion_threshold.toFixed(1)}
            （还需 {(next_promotion_threshold - skill_after).toFixed(3)}）
          </Text>
        </Card>
      )}

      {/* 收入乘数变化 */}
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={12}>
          <Card size="small" style={{ background: '#f6ffed', border: '1px solid #b7eb8f' }}>
            <Text type="secondary">收入乘数</Text>
            <div style={{ marginTop: 8 }}>
              <Text delete style={{ color: '#8c8c8c', marginRight: 8 }}>
                {income_multiplier_before}x
              </Text>
              <Text strong style={{ fontSize: 18, color: '#52c41a' }}>
                {income_multiplier_after}x
              </Text>
            </div>
          </Card>
        </Col>
        <Col span={12}>
          <Card size="small" style={{ background: '#fff7e6', border: '1px solid #ffd591' }}>
            <Text type="secondary">职业等级</Text>
            <div style={{ marginTop: 8 }}>
              <Tag color={careerConfig[career_before]?.color}>{careerConfig[career_before]?.name}</Tag>
              <span style={{ margin: '0 8px' }}>→</span>
              <Tag color={careerConfig[career_after]?.color}>{careerConfig[career_after]?.name}</Tag>
            </div>
          </Card>
        </Col>
      </Row>

      {/* 解释说明 */}
      {explanation && (
        <Card size="small" style={{ background: '#f0f5ff', border: '1px solid #adc6ff' }}>
          <Paragraph style={{ marginBottom: 0 }}>
            {explanation}
          </Paragraph>
        </Card>
      )}

      {/* 技能历史图表 */}
      {chartOption && (
        <div style={{ marginTop: 16 }}>
          <ReactECharts option={chartOption} style={{ height: 250 }} />
        </div>
      )}
    </Card>
  );
};

export default SkillGrowthChart;
