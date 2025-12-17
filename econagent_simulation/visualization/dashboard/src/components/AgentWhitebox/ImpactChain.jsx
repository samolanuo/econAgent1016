import React from 'react';
import { Card, Typography, Tag, List, Progress, Space, Tooltip } from 'antd';
import {
  ThunderboltOutlined,
  ArrowRightOutlined,
  InfoCircleOutlined
} from '@ant-design/icons';

const { Text, Title } = Typography;

/**
 * 环境影响链组件
 * 展示环境因素如何影响 agent 行为
 */
const ImpactChain = ({ impacts }) => {
  if (!impacts || impacts.length === 0) {
    return (
      <Card title="环境影响链">
        <Text type="secondary">当前时间步无显著环境影响</Text>
      </Card>
    );
  }

  const getImpactStrengthColor = (strength) => {
    switch (strength) {
      case 'high':
        return '#ff4d4f';
      case 'medium':
        return '#faad14';
      case 'low':
        return '#52c41a';
      default:
        return '#1890ff';
    }
  };

  const getImpactStrengthPercent = (strength) => {
    switch (strength) {
      case 'high':
        return 100;
      case 'medium':
        return 60;
      case 'low':
        return 30;
      default:
        return 50;
    }
  };

  const getFactorIcon = (factor) => {
    const iconStyle = { fontSize: 20 };
    switch (factor) {
      case 'price':
        return <span style={iconStyle}>💰</span>;
      case 'unemployment_rate':
        return <span style={iconStyle}>👥</span>;
      case 'interest_rate':
        return <span style={iconStyle}>📈</span>;
      case 'taxation':
        return <span style={iconStyle}>🏛️</span>;
      default:
        return <ThunderboltOutlined style={iconStyle} />;
    }
  };

  const getEffectColor = (effect) => {
    if (effect.includes('increase') || effect.includes('success')) {
      return 'green';
    } else if (effect.includes('reduce') || effect.includes('loss') || effect.includes('risk')) {
      return 'red';
    } else if (effect.includes('maintain')) {
      return 'blue';
    }
    return 'default';
  };

  return (
    <Card
      title={
        <Space>
          <ThunderboltOutlined />
          <span>环境影响链</span>
          <Tooltip title="展示环境因素如何影响 Agent 的决策和行为">
            <InfoCircleOutlined style={{ color: '#8c8c8c' }} />
          </Tooltip>
        </Space>
      }
    >
      <List
        dataSource={impacts}
        renderItem={(impact, index) => (
          <List.Item>
            <Card
              size="small"
              style={{ width: '100%', background: '#fafafa' }}
              bodyStyle={{ padding: '12px 16px' }}
            >
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: 12 }}>
                {/* 因素图标和名称 */}
                <Space size="middle">
                  {getFactorIcon(impact.factor)}
                  <div>
                    <Text strong>{impact.factor_name || impact.factor}</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: 12 }}>
                      {impact.change || `值: ${impact.value}`}
                    </Text>
                  </div>
                </Space>

                {/* 箭头 */}
                <ArrowRightOutlined style={{ margin: '0 16px', color: '#8c8c8c' }} />

                {/* 效果 */}
                <div>
                  <Tag color={getEffectColor(impact.effect)}>
                    {impact.effect_name || impact.effect}
                  </Tag>
                </div>
              </div>

              {/* 描述 */}
              <Text type="secondary" style={{ display: 'block', marginBottom: 8 }}>
                {impact.description}
              </Text>

              {/* 影响强度 */}
              <div style={{ display: 'flex', alignItems: 'center' }}>
                <Text type="secondary" style={{ marginRight: 8, fontSize: 12 }}>
                  影响强度:
                </Text>
                <Progress
                  percent={getImpactStrengthPercent(impact.impact_strength)}
                  size="small"
                  strokeColor={getImpactStrengthColor(impact.impact_strength)}
                  showInfo={false}
                  style={{ width: 100 }}
                />
                <Tag
                  color={getImpactStrengthColor(impact.impact_strength)}
                  style={{ marginLeft: 8 }}
                >
                  {impact.impact_strength === 'high' ? '高' :
                   impact.impact_strength === 'medium' ? '中' : '低'}
                </Tag>
              </div>
            </Card>
          </List.Item>
        )}
      />
    </Card>
  );
};

export default ImpactChain;
