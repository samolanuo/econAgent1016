import React from 'react';
import { Card, Typography, Tag, Space, Tooltip } from 'antd';
import {
  BulbOutlined,
  QuestionCircleOutlined,
  RobotOutlined
} from '@ant-design/icons';

const { Text, Paragraph, Title } = Typography;

/**
 * 决策解释卡片组件
 * 展示 agent 的决策行为和原因
 */
const DecisionExplanation = ({ decision }) => {
  if (!decision) {
    return <Card title="决策解释" loading={true} />;
  }

  const { action, reasoning } = decision;

  const getActionTag = (actionStr) => {
    if (!actionStr) return <Tag>未知</Tag>;

    const actions = actionStr.split(' / ');
    return (
      <Space>
        {actions.map((act, idx) => {
          let color = 'default';
          let label = act;

          switch (act) {
            case 'work_hard':
              color = 'green';
              label = '努力工作';
              break;
            case 'work':
              color = 'blue';
              label = '正常工作';
              break;
            case 'rest':
              color = 'orange';
              label = '休息';
              break;
            case 'high_consumption':
              color = 'red';
              label = '高消费';
              break;
            case 'moderate_consumption':
              color = 'cyan';
              label = '适度消费';
              break;
            case 'save':
              color = 'purple';
              label = '储蓄';
              break;
            default:
              color = 'default';
          }

          return (
            <Tag key={idx} color={color}>
              {label}
            </Tag>
          );
        })}
      </Space>
    );
  };

  return (
    <Card
      title={
        <Space>
          <RobotOutlined />
          <span>决策解释</span>
        </Space>
      }
    >
      {/* 行动标签 */}
      <div style={{ marginBottom: 16 }}>
        <Text type="secondary" style={{ marginRight: 8 }}>
          本期行动:
        </Text>
        {getActionTag(action)}
      </div>

      {/* 决策原因 */}
      <Card
        size="small"
        style={{ background: '#f6ffed', border: '1px solid #b7eb8f' }}
      >
        <Space align="start">
          <BulbOutlined style={{ color: '#52c41a', fontSize: 20, marginTop: 4 }} />
          <div>
            <Text strong style={{ color: '#389e0d' }}>决策原因</Text>
            <Paragraph style={{ marginBottom: 0, marginTop: 8 }}>
              {reasoning || '基于当前经济环境做出标准决策。'}
            </Paragraph>
          </div>
        </Space>
      </Card>

      {/* 决策逻辑说明 */}
      <div style={{ marginTop: 16, padding: '12px', background: '#fafafa', borderRadius: 4 }}>
        <Text type="secondary">
          <QuestionCircleOutlined style={{ marginRight: 4 }} />
          决策逻辑说明:
        </Text>
        <ul style={{ marginTop: 8, marginBottom: 0, paddingLeft: 20 }}>
          <li>
            <Text type="secondary">劳动决策基于失业风险、财富收入比等因素</Text>
          </li>
          <li>
            <Text type="secondary">消费决策遵循 CATS 模型 (消费与资产-收入比相关)</Text>
          </li>
          <li>
            <Text type="secondary">环境因素如价格、利率会影响最终决策</Text>
          </li>
        </ul>
      </div>
    </Card>
  );
};

export default DecisionExplanation;
