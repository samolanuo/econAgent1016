import React from 'react';
import { Card, Timeline, Typography, Tag, Space, Tooltip, Empty } from 'antd';
import {
  ClockCircleOutlined,
  TrophyOutlined,
  StarOutlined,
  InfoCircleOutlined
} from '@ant-design/icons';

const { Text, Title } = Typography;

/**
 * 职业时间轴组件
 * 展示 agent 的职业晋升历史
 */
const CareerTimeline = ({ trajectory }) => {
  if (!trajectory || trajectory.length === 0) {
    return (
      <Card title="职业晋升时间轴">
        <Empty description="暂无职业数据" />
      </Card>
    );
  }

  // 职业等级配置
  const careerConfig = {
    'L1': { name: '初级', color: '#1890ff', icon: '🌱' },
    'L2': { name: '中级', color: '#52c41a', icon: '🌿' },
    'L3': { name: '高级', color: '#722ed1', icon: '🌳' },
  };

  // 找出所有职业晋升点
  const promotionEvents = [];
  let lastCareer = null;

  trajectory.forEach((item, index) => {
    const currentCareer = item.growth?.career_after || 'L1';
    const skill = item.growth?.skill_after || 1.0;

    if (lastCareer === null) {
      // 初始状态
      promotionEvents.push({
        step: index,
        type: 'start',
        career: currentCareer,
        skill: skill,
        message: `开始于 ${careerConfig[currentCareer]?.name || currentCareer} 级别`
      });
    } else if (currentCareer !== lastCareer) {
      // 晋升事件
      promotionEvents.push({
        step: index,
        type: 'promotion',
        from: lastCareer,
        to: currentCareer,
        skill: skill,
        message: `从 ${careerConfig[lastCareer]?.name} 晋升为 ${careerConfig[currentCareer]?.name}`
      });
    }

    lastCareer = currentCareer;
  });

  // 添加当前状态
  if (trajectory.length > 0) {
    const lastItem = trajectory[trajectory.length - 1];
    const currentCareer = lastItem.growth?.career_after || 'L1';
    const skill = lastItem.growth?.skill_after || 1.0;

    promotionEvents.push({
      step: trajectory.length - 1,
      type: 'current',
      career: currentCareer,
      skill: skill,
      message: `当前等级: ${careerConfig[currentCareer]?.name || currentCareer}`
    });
  }

  const getTimelineColor = (type, career) => {
    if (type === 'promotion') return 'gold';
    return careerConfig[career]?.color || 'blue';
  };

  const getTimelineDot = (type) => {
    switch (type) {
      case 'start':
        return <ClockCircleOutlined style={{ fontSize: 16 }} />;
      case 'promotion':
        return <TrophyOutlined style={{ fontSize: 16, color: '#faad14' }} />;
      case 'current':
        return <StarOutlined style={{ fontSize: 16 }} />;
      default:
        return null;
    }
  };

  return (
    <Card
      title={
        <Space>
          <TrophyOutlined />
          <span>职业晋升时间轴</span>
          <Tooltip title="展�� Agent 的职业等级变化历程">
            <InfoCircleOutlined style={{ color: '#8c8c8c' }} />
          </Tooltip>
        </Space>
      }
    >
      {/* 职业等级说明 */}
      <div style={{ marginBottom: 16, padding: '8px 12px', background: '#fafafa', borderRadius: 4 }}>
        <Space size="large">
          {Object.entries(careerConfig).map(([level, config]) => (
            <span key={level}>
              <Tag color={config.color}>{config.name}</Tag>
              <Text type="secondary" style={{ fontSize: 12 }}>
                {level === 'L1' ? '< 1.3' : level === 'L2' ? '1.3 - 1.6' : '≥ 1.6'}
              </Text>
            </span>
          ))}
        </Space>
      </div>

      {/* 时间轴 */}
      <Timeline mode="left">
        {promotionEvents.map((event, index) => (
          <Timeline.Item
            key={index}
            color={getTimelineColor(event.type, event.career || event.to)}
            dot={getTimelineDot(event.type)}
            label={
              <Text type="secondary">
                第 {event.step + 1} 月
              </Text>
            }
          >
            <div>
              <Text strong>
                {event.type === 'promotion' ? (
                  <>
                    {careerConfig[event.from]?.icon} → {careerConfig[event.to]?.icon}
                    <Tag color="gold" style={{ marginLeft: 8 }}>晋升</Tag>
                  </>
                ) : event.type === 'start' ? (
                  <>
                    {careerConfig[event.career]?.icon}
                    <Tag color="blue" style={{ marginLeft: 8 }}>起点</Tag>
                  </>
                ) : (
                  <>
                    {careerConfig[event.career]?.icon}
                    <Tag color="green" style={{ marginLeft: 8 }}>当前</Tag>
                  </>
                )}
              </Text>
              <br />
              <Text type="secondary">{event.message}</Text>
              <br />
              <Text type="secondary" style={{ fontSize: 12 }}>
                技能: {event.skill.toFixed(3)}
              </Text>
            </div>
          </Timeline.Item>
        ))}
      </Timeline>

      {/* 统计信息 */}
      <Card size="small" style={{ background: '#f6ffed', border: '1px solid #b7eb8f', marginTop: 16 }}>
        <Space size="large">
          <div>
            <Text type="secondary">晋升次数</Text>
            <br />
            <Text strong style={{ fontSize: 18, color: '#52c41a' }}>
              {promotionEvents.filter(e => e.type === 'promotion').length}
            </Text>
          </div>
          <div>
            <Text type="secondary">当前等级</Text>
            <br />
            <Tag
              color={careerConfig[promotionEvents[promotionEvents.length - 1]?.career]?.color || 'blue'}
              style={{ fontSize: 14, padding: '2px 8px' }}
            >
              {careerConfig[promotionEvents[promotionEvents.length - 1]?.career]?.name || '初级'}
            </Tag>
          </div>
          <div>
            <Text type="secondary">最高技能</Text>
            <br />
            <Text strong style={{ fontSize: 18, color: '#1890ff' }}>
              {trajectory.length > 0
                ? Math.max(...trajectory.map(t => t.growth?.skill_after || t.state_after?.skill || 0)).toFixed(3)
                : '0.000'}
            </Text>
          </div>
        </Space>
      </Card>
    </Card>
  );
};

export default CareerTimeline;
