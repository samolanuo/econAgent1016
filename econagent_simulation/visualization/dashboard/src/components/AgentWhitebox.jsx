/**
 * Agent 白盒可视化子组件
 *
 * 包含：
 * - StepSelector: 时间步选择器
 * - StateDiffCard: 状态前后对比卡片
 * - DecisionExplanation: 决策解释
 * - ImpactChain: 环境影响链
 * - SkillGrowthChart: 技能成长图表
 * - CareerTimeline: 职业时间线
 * - ValidityCheck: 数据有效性检查
 */

import React from 'react';
import {
  Card, Row, Col, Slider, Tag, Progress, Timeline, Alert, Statistic,
  Typography, Space, Tooltip, Descriptions, List, Badge, Select, InputNumber, Button
} from 'antd';
import {
  ArrowUpOutlined, ArrowDownOutlined, CheckCircleOutlined,
  WarningOutlined, CloseCircleOutlined, RiseOutlined,
  TrophyOutlined, ThunderboltOutlined, DollarOutlined,
  UserOutlined, LeftOutlined, RightOutlined
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';

const { Text, Title, Paragraph } = Typography;

/**
 * 时间步选择器组件
 */
export const StepSelector = ({
  currentStep,
  maxStep,
  minStep = 0,
  onChange,
  marks = {}
}) => {
  // 生成默认标记
  const defaultMarks = {
    0: '第1月',
    [Math.floor(maxStep / 2)]: `第${Math.floor(maxStep / 2) + 1}月`,
    [maxStep]: `第${maxStep + 1}月`
  };

  // 生成月份选项
  const monthOptions = Array.from({ length: maxStep - minStep + 1 }, (_, i) => ({
    value: minStep + i,
    label: `第 ${minStep + i + 1} 月`
  }));

  const handleStepBackward = () => {
    if (currentStep > minStep) {
      onChange(currentStep - 1);
    }
  };

  const handleStepForward = () => {
    if (currentStep < maxStep) {
      onChange(currentStep + 1);
    }
  };

  return (
    <Card size="small" title="时间步选择">
      {/* 控制区域 */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        marginBottom: 16
      }}>
        {/* 左侧：上一月大按钮 */}
        <Button
          type="primary"
          size="large"
          icon={<LeftOutlined />}
          onClick={handleStepBackward}
          disabled={currentStep === minStep}
          style={{
            width: 120,
            height: 48,
            fontSize: 16,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}
        >
          上一月
        </Button>

        {/* 中间：月份选择和当前状态 */}
        <div style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 8
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <Text>跳转到:</Text>
            <Select
              style={{ width: 100 }}
              value={currentStep}
              onChange={(value) => onChange(value)}
              options={monthOptions}
            />
            <InputNumber
              style={{ width: 60 }}
              min={minStep + 1}
              max={maxStep + 1}
              value={currentStep + 1}
              onChange={(value) => {
                if (value !== null && value >= minStep + 1 && value <= maxStep + 1) {
                  onChange(value - 1);
                }
              }}
            />
            <Text>月</Text>
          </div>
        </div>

        {/* 右侧：下一月大按钮 */}
        <Button
          type="primary"
          size="large"
          onClick={handleStepForward}
          disabled={currentStep === maxStep}
          style={{
            width: 120,
            height: 48,
            fontSize: 16,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}
        >
          下一月
          <RightOutlined />
        </Button>
      </div>

      <Slider
        min={minStep}
        max={maxStep}
        value={currentStep}
        onChange={onChange}
        marks={Object.keys(marks).length > 0 ? marks : defaultMarks}
        tooltip={{
          formatter: (value) => `第${value + 1}月`
        }}
      />
      <div style={{ textAlign: 'center', marginTop: 8 }}>
        <Text strong>当前: 第{currentStep + 1}月 / 共{maxStep + 1}月</Text>
      </div>
    </Card>
  );
};

/**
 * 状态前后对比卡片
 */
export const StateDiffCard = ({
  stateBefore,
  stateAfter,
  title = "状态变化"
}) => {
  console.log('StateDiffCard received:', { stateBefore, stateAfter });

  if (!stateBefore || !stateAfter) {
    console.log('StateDiffCard: missing data, stateBefore:', !!stateBefore, 'stateAfter:', !!stateAfter);
    return <Card title={title}><Text type="secondary">暂无数据</Text></Card>;
  }

  const renderChange = (before, after, label, unit = '', precision = 2) => {
    const change = after - before;
    const isPositive = change > 0;
    const isZero = Math.abs(change) < 0.001;

    return (
      <Col span={8}>
        <Statistic
          title={label}
          value={after}
          precision={precision}
          suffix={unit}
          valueStyle={{
            color: isZero ? '#666' : (isPositive ? '#3f8600' : '#cf1322'),
            fontSize: '18px'
          }}
          prefix={!isZero && (isPositive ? <ArrowUpOutlined /> : <ArrowDownOutlined />)}
        />
        <Text type="secondary" style={{ fontSize: '12px' }}>
          之前: {before.toFixed(precision)}{unit}
          {!isZero && ` (${isPositive ? '+' : ''}${change.toFixed(precision)})`}
        </Text>
      </Col>
    );
  };

  return (
    <Card title={title} size="small">
      <Row gutter={[16, 16]}>
        {renderChange(
          stateBefore.wealth || 0,
          stateAfter.wealth || 0,
          '财富'
        )}
        {renderChange(
          stateBefore.income || 0,
          stateAfter.income || 0,
          '收入'
        )}
        {renderChange(
          stateBefore.consumption || 0,
          stateAfter.consumption || 0,
          '消费'
        )}
      </Row>
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        {renderChange(
          stateBefore.skill || 1,
          stateAfter.skill || 1,
          '技能',
          '',
          4
        )}
        {renderChange(
          stateBefore.labor || 0,
          stateAfter.labor || 0,
          '劳动时间',
          'h',
          1
        )}
        <Col span={8}>
          <Statistic
            title="就业状态"
            value={stateAfter.employed ? '在职' : '失业'}
            valueStyle={{
              color: stateAfter.employed ? '#3f8600' : '#cf1322',
              fontSize: '18px'
            }}
          />
          {stateBefore.employed !== stateAfter.employed && (
            <Tag color={stateAfter.employed ? 'green' : 'red'}>
              状态变化
            </Tag>
          )}
        </Col>
      </Row>
    </Card>
  );
};

/**
 * 决策解释组件
 */
export const DecisionExplanation = ({ decision }) => {
  if (!decision) {
    return <Card title="决策解释"><Text type="secondary">暂无决策数据</Text></Card>;
  }

  const { actions = [], reasoning: rawReasoning = [], confidence = 0.5 } = decision;

  // 处理 reasoning：可能是字符串（后端用 "; " 连接）或数组
  const reasoning = Array.isArray(rawReasoning)
    ? rawReasoning
    : (typeof rawReasoning === 'string' && rawReasoning.length > 0)
      ? rawReasoning.split('; ').filter(r => r.trim())
      : [];

  const actionLabels = {
    'work_hard': { label: '努力工作', color: 'green', icon: <ThunderboltOutlined /> },
    'work': { label: '正常工作', color: 'blue', icon: <UserOutlined /> },
    'rest': { label: '休息', color: 'orange', icon: <UserOutlined /> },
    'high_consumption': { label: '高消费', color: 'red', icon: <DollarOutlined /> },
    'moderate_consumption': { label: '适度消费', color: 'blue', icon: <DollarOutlined /> },
    'save': { label: '储蓄', color: 'green', icon: <DollarOutlined /> }
  };

  return (
    <Card title="决策解释" size="small">
      <Space direction="vertical" style={{ width: '100%' }}>
        {/* 行动标签 */}
        <div>
          <Text strong>本期行动: </Text>
          {actions.map((action, idx) => {
            const actionInfo = actionLabels[action] || { label: action, color: 'default' };
            return (
              <Tag key={idx} color={actionInfo.color} icon={actionInfo.icon}>
                {actionInfo.label}
              </Tag>
            );
          })}
        </div>

        {/* 推理说明 */}
        <div>
          <Text strong>推理过程:</Text>
          <List
            size="small"
            dataSource={reasoning}
            renderItem={(item, idx) => (
              <List.Item style={{ padding: '4px 0' }}>
                <Text type="secondary">{idx + 1}. {item}</Text>
              </List.Item>
            )}
          />
        </div>

        {/* 置信度 */}
        <div>
          <Text strong>决策置信度: </Text>
          <Progress
            percent={Math.round(confidence * 100)}
            size="small"
            status={confidence > 0.8 ? 'success' : confidence > 0.5 ? 'normal' : 'exception'}
            style={{ width: 200, display: 'inline-block', marginLeft: 8 }}
            format={(percent) => `${percent}%`}
          />
          <Text style={{ marginLeft: 8 }}>
            ({(confidence * 100).toFixed(1)}%)
          </Text>
        </div>
      </Space>
    </Card>
  );
};

/**
 * 环境影响链组件
 */
export const ImpactChain = ({ environment, environmentImpact }) => {
  if (!environment || !environmentImpact) {
    return <Card title="环境影响"><Text type="secondary">暂无数据</Text></Card>;
  }

  const { impacts = [] } = environmentImpact;

  const strengthColors = {
    'high': '#ff4d4f',
    'medium': '#faad14',
    'low': '#52c41a'
  };

  const directionIcons = {
    'positive': <ArrowUpOutlined style={{ color: '#52c41a' }} />,
    'negative': <ArrowDownOutlined style={{ color: '#ff4d4f' }} />,
    'neutral': <span style={{ color: '#999' }}>—</span>
  };

  return (
    <Card title="环境影响分析" size="small">
      {/* 环境指标 */}
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <Statistic
            title="价格水平"
            value={environment.price || 1}
            precision={4}
            valueStyle={{ fontSize: '16px' }}
          />
        </Col>
        <Col span={6}>
          <Statistic
            title="利率"
            value={(environment.interest_rate || 0) * 100}
            precision={2}
            suffix="%"
            valueStyle={{ fontSize: '16px' }}
          />
        </Col>
        <Col span={6}>
          <Statistic
            title="失业率"
            value={(environment.unemployment_rate || 0) * 100}
            precision={2}
            suffix="%"
            valueStyle={{ fontSize: '16px' }}
          />
        </Col>
        <Col span={6}>
          <Statistic
            title="就业人数"
            value={environment.employed_agents || 0}
            suffix={`/${environment.total_agents || 0}`}
            valueStyle={{ fontSize: '16px' }}
          />
        </Col>
      </Row>

      {/* 影响分析 */}
      {impacts && impacts.length > 0 ? (
        <List
          size="small"
          dataSource={impacts}
          renderItem={(impact) => (
            <List.Item>
              <Space>
                {directionIcons[impact.direction]}
                <Tag color={strengthColors[impact.strength]}>
                  {impact.strength === 'high' ? '强' : impact.strength === 'medium' ? '中' : '弱'}
                </Tag>
                <Text strong>{impact.factor_name || impact.factor}: </Text>
                <Text>{impact.description}</Text>
              </Space>
            </List.Item>
          )}
        />
      ) : (
        <Alert
          message="当前环境稳定"
          description="价格、利率、失业率均在正常范围内，无显著影响因素。"
          type="success"
          showIcon
          style={{ marginTop: 16 }}
        />
      )}
    </Card>
  );
};

/**
 * 技能成长图表
 */
export const SkillGrowthChart = ({ trajectory, growth }) => {
  // 如果有轨迹数据，显示图表
  if (trajectory && trajectory.length > 0) {
    // 提取技能数据并计算Y轴范围
    const skillData = trajectory.map(t => t.state_after?.skill || t.growth?.skill_after || t.skill || 1);
    const minSkill = Math.min(...skillData);
    const maxSkill = Math.max(...skillData);

    // Y轴范围：确保包含数据范围和阈值线(1.3, 1.6)，并留出边距
    const yMin = Math.floor(Math.min(minSkill, 1.2) * 10) / 10;  // 至少显示到 L2 阈值下方
    const yMax = Math.ceil(Math.max(maxSkill, 1.7) * 10) / 10;   // 至少显示到 L3 阈值上方

    const option = {
      title: {
        text: '技能成长曲线',
        left: 'center',
        textStyle: { fontSize: 14 }
      },
      tooltip: {
        trigger: 'axis',
        formatter: (params) => {
          const point = params[0];
          return `第${point.dataIndex + 1}月<br/>技能: ${point.value.toFixed(4)}`;
        }
      },
      xAxis: {
        type: 'category',
        data: trajectory.map((_, idx) => `第${idx + 1}月`),
        axisLabel: { fontSize: 10 }
      },
      yAxis: {
        type: 'value',
        name: '技能值',
        min: yMin,
        max: yMax,
        nameTextStyle: { fontSize: 10 },
        axisLabel: { fontSize: 10 }
      },
      series: [{
        data: skillData,
        type: 'line',
        smooth: true,
        itemStyle: { color: '#1890ff' },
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
            { yAxis: 1.3, label: { formatter: 'L2阈值', fontSize: 10 } },
            { yAxis: 1.6, label: { formatter: 'L3阈值', fontSize: 10 } }
          ]
        }
      }],
      grid: { left: 50, right: 20, top: 50, bottom: 30 }
    };

    return (
      <Card title="技能成长" size="small">
        <ReactECharts option={option} style={{ height: 250 }} />
      </Card>
    );
  }

  // 如果有单步 growth 数据，显示技能变化详情
  if (growth) {
    const {
      skill_before = 1,
      skill_after = 1,
      skill_gain = 0,
      career_before = 'L1',
      career_after = 'L1',
      career_promoted = false,
      income_multiplier_before = 1,
      income_multiplier_after = 1,
      next_promotion_threshold,
      progress_to_next = 0
    } = growth;

    const careerColors = {
      'L1': '#52c41a',
      'L2': '#1890ff',
      'L3': '#722ed1'
    };

    const careerLabels = {
      'L1': '初级',
      'L2': '中级',
      'L3': '高级'
    };

    return (
      <Card title="技能成长" size="small">
        <Row gutter={[16, 16]}>
          <Col span={8}>
            <Statistic
              title="技能变化"
              value={skill_gain}
              precision={4}
              valueStyle={{
                color: skill_gain > 0 ? '#3f8600' : skill_gain < 0 ? '#cf1322' : '#666',
                fontSize: '18px'
              }}
              prefix={skill_gain > 0 ? <ArrowUpOutlined /> : skill_gain < 0 ? <ArrowDownOutlined /> : null}
            />
            <Text type="secondary" style={{ fontSize: '12px' }}>
              {skill_before.toFixed(4)} → {skill_after.toFixed(4)}
            </Text>
          </Col>
          <Col span={8}>
            <Statistic
              title="当前职级"
              value={careerLabels[career_after] || career_after}
              valueStyle={{
                color: careerColors[career_after] || '#666',
                fontSize: '18px'
              }}
              prefix={<TrophyOutlined />}
            />
            {career_promoted && (
              <Tag color="gold" style={{ marginTop: 4 }}>已晋升!</Tag>
            )}
          </Col>
          <Col span={8}>
            <Statistic
              title="收入倍数"
              value={income_multiplier_after}
              precision={1}
              suffix="x"
              valueStyle={{ fontSize: '18px' }}
            />
            {income_multiplier_after !== income_multiplier_before && (
              <Text type="secondary" style={{ fontSize: '12px' }}>
                之前: {income_multiplier_before}x
              </Text>
            )}
          </Col>
        </Row>
        {next_promotion_threshold && career_after !== 'L3' && (
          <div style={{ marginTop: 16 }}>
            <Text strong>晋升进度: </Text>
            <Progress
              percent={Math.round(progress_to_next * 100)}
              size="small"
              status={progress_to_next >= 0.9 ? 'success' : 'active'}
              style={{ width: 200, display: 'inline-block', marginLeft: 8 }}
            />
            <Text type="secondary" style={{ fontSize: '12px', marginLeft: 8 }}>
              目标: {next_promotion_threshold}
            </Text>
          </div>
        )}
      </Card>
    );
  }

  return <Card title="技能成长"><Text type="secondary">暂无数据</Text></Card>;
};

/**
 * 职业时间线组件
 */
export const CareerTimeline = ({ growth, trajectory }) => {
  if (!growth) {
    return <Card title="职业发展"><Text type="secondary">暂无数据</Text></Card>;
  }

  const {
    skill_before = 1,
    skill_after = 1,
    skill_gain = 0,  // 修复：使用 skill_gain 而非 skill_change
    career_before = 'L1',
    career_after = 'L1',
    career_promoted = false,  // 修复：使用 career_promoted 而非 promoted
    next_promotion_threshold = 1.3,  // 修复：使用正确的字段名
    progress_to_next = 0
  } = growth;

  const careerColors = {
    'L1': '#52c41a',
    'L2': '#1890ff',
    'L3': '#722ed1'
  };

  const careerLabels = {
    'L1': '初级 (技能 < 1.3)',
    'L2': '中级 (1.3 ≤ 技能 < 1.6)',
    'L3': '高级 (技能 ≥ 1.6)'
  };

  return (
    <Card title="职业发展" size="small">
      <Row gutter={16}>
        <Col span={12}>
          <Space direction="vertical" style={{ width: '100%' }}>
            <div>
              <Text strong>当前职级: </Text>
              <Tag color={careerColors[career_after]} icon={<TrophyOutlined />}>
                {career_after}
              </Tag>
              <Text type="secondary" style={{ fontSize: 12 }}>
                {careerLabels[career_after]}
              </Text>
            </div>

            {career_promoted && (
              <Alert
                message="恭喜晋升!"
                description={`从 ${career_before} 晋升到 ${career_after}`}
                type="success"
                showIcon
                icon={<RiseOutlined />}
              />
            )}

            <div>
              <Text strong>技能变化: </Text>
              <Text style={{ color: skill_gain >= 0 ? '#3f8600' : '#cf1322' }}>
                {skill_before.toFixed(4)} → {skill_after.toFixed(4)}
                ({skill_gain >= 0 ? '+' : ''}{skill_gain.toFixed(4)})
              </Text>
            </div>

            {next_promotion_threshold && (
              <div>
                <Text strong>距离下次晋升: </Text>
                <Progress
                  percent={Math.round(progress_to_next * 100)}
                  size="small"
                  status={progress_to_next >= 0.9 ? 'success' : 'active'}
                />
                <Text type="secondary" style={{ fontSize: 12 }}>
                  目标技能: {next_promotion_threshold}
                </Text>
              </div>
            )}
          </Space>
        </Col>
        <Col span={12}>
          {/* 职级进度可视化 */}
          <Timeline>
            <Timeline.Item
              color={career_after === 'L3' ? careerColors['L3'] : 'gray'}
              dot={career_after === 'L3' ? <TrophyOutlined /> : undefined}
            >
              <Text strong={career_after === 'L3'}>L3 高级</Text>
              <Text type="secondary"> (技能 ≥ 1.6)</Text>
            </Timeline.Item>
            <Timeline.Item
              color={career_after === 'L2' ? careerColors['L2'] : 'gray'}
              dot={career_after === 'L2' ? <TrophyOutlined /> : undefined}
            >
              <Text strong={career_after === 'L2'}>L2 中级</Text>
              <Text type="secondary"> (技能 ≥ 1.3)</Text>
            </Timeline.Item>
            <Timeline.Item
              color={career_after === 'L1' ? careerColors['L1'] : 'gray'}
              dot={career_after === 'L1' ? <TrophyOutlined /> : undefined}
            >
              <Text strong={career_after === 'L1'}>L1 初级</Text>
              <Text type="secondary"> (技能 &lt; 1.3)</Text>
            </Timeline.Item>
          </Timeline>
        </Col>
      </Row>
    </Card>
  );
};

/**
 * 数据有效性检查组件
 */
export const ValidityCheck = ({ validityCheck }) => {
  if (!validityCheck) {
    return <Card title="数据校验"><Text type="secondary">���无校验数据</Text></Card>;
  }

  const {
    is_valid = true,
    issues = [],
    errors_count = 0,
    warnings_count = 0,
    summary = '全部通过'
  } = validityCheck;

  const severityConfig = {
    'error': { color: 'red', icon: <CloseCircleOutlined /> },
    'warning': { color: 'orange', icon: <WarningOutlined /> },
    'info': { color: 'blue', icon: <CheckCircleOutlined /> }
  };

  return (
    <Card
      title={
        <Space>
          <span>数据校验</span>
          {is_valid ? (
            <Tag color="green" icon={<CheckCircleOutlined />}>通过</Tag>
          ) : (
            <Tag color="red" icon={<CloseCircleOutlined />}>存在问题</Tag>
          )}
        </Space>
      }
      size="small"
    >
      {/* 统计摘要 */}
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={8}>
          <Statistic
            title="错误数"
            value={errors_count}
            valueStyle={{ color: errors_count > 0 ? '#cf1322' : '#3f8600' }}
          />
        </Col>
        <Col span={8}>
          <Statistic
            title="警告数"
            value={warnings_count}
            valueStyle={{ color: warnings_count > 0 ? '#faad14' : '#3f8600' }}
          />
        </Col>
        <Col span={8}>
          <Statistic
            title="状态"
            value={is_valid ? '有效' : '无效'}
            valueStyle={{ color: is_valid ? '#3f8600' : '#cf1322' }}
          />
        </Col>
      </Row>

      {/* 问题列表 */}
      {issues.length > 0 ? (
        <List
          size="small"
          dataSource={issues}
          renderItem={(issue) => {
            const config = severityConfig[issue.severity] || severityConfig['info'];
            return (
              <List.Item>
                <Space>
                  <Tag color={config.color} icon={config.icon}>
                    {issue.severity === 'error' ? '错误' : '警告'}
                  </Tag>
                  <Text strong>{issue.rule_name || issue.rule}:</Text>
                  <Text>{issue.message}</Text>
                  {issue.expected && (
                    <Text type="secondary">
                      (期望: {issue.expected}, 实际: {issue.actual})
                    </Text>
                  )}
                </Space>
              </List.Item>
            );
          }}
        />
      ) : (
        <Alert
          message={summary}
          type="success"
          showIcon
        />
      )}
    </Card>
  );
};

// 默认导出所有组件
export default {
  StepSelector,
  StateDiffCard,
  DecisionExplanation,
  ImpactChain,
  SkillGrowthChart,
  CareerTimeline,
  ValidityCheck
};
