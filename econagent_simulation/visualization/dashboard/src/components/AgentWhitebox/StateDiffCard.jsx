import React from 'react';
import { Card, Row, Col, Typography, Tag, Statistic, Divider } from 'antd';
import { ArrowUpOutlined, ArrowDownOutlined, MinusOutlined } from '@ant-design/icons';

const { Text, Title } = Typography;

/**
 * 状态对比卡片组件
 * 展示 step 前后的状态变化
 */
const StateDiffCard = ({ stateBefore, stateAfter, currentStep = 0 }) => {
  if (!stateBefore || !stateAfter) {
    return (
      <Card title="状态对比" loading={true} />
    );
  }

  // 检查是否是初始状态（step 0 且 before/after 完全相同）
  const isInitialState = currentStep === 0 &&
    Math.abs((stateBefore.wealth || 0) - (stateAfter.wealth || 0)) < 0.01 &&
    Math.abs((stateBefore.income || 0) - (stateAfter.income || 0)) < 0.01;

  const renderChangeIndicator = (before, after, precision = 2, isPercent = false) => {
    const change = after - before;
    const suffix = isPercent ? '%' : '';

    if (Math.abs(change) < 0.001) {
      return (
        <span style={{ color: '#8c8c8c' }}>
          <MinusOutlined /> 无变化
        </span>
      );
    }

    return (
      <span style={{ color: change > 0 ? '#52c41a' : '#ff4d4f' }}>
        {change > 0 ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
        {' '}{Math.abs(change).toFixed(precision)}{suffix}
      </span>
    );
  };

  const stateItems = [
    { key: 'wealth', label: '财富', precision: 2 },
    { key: 'income', label: '收入', precision: 2 },
    { key: 'consumption', label: '消费', precision: 2 },
    { key: 'skill', label: '技能', precision: 3 },
    { key: 'tax_paid', label: '税收支出', precision: 2 },
    { key: 'lump_sum', label: '税收补贴', precision: 2 },
    { key: 'labor', label: '劳动时间', precision: 0 },
  ];

  return (
    <Card title={isInitialState ? "初始状态 (第1月)" : "状态对比 (Before → After)"}>
      {isInitialState && (
        <div style={{
          marginBottom: 16,
          padding: 12,
          background: '#e6f7ff',
          borderRadius: 4,
          border: '1px solid #91d5ff'
        }}>
          <Text type="secondary">
            这是模拟的第一个月，显示的是智能体的初始状态。从第2月开始可以看到状态变化。
          </Text>
        </div>
      )}
      <Row gutter={[16, 16]}>
        {stateItems.map(item => {
          const before = stateBefore[item.key] || 0;
          const after = stateAfter[item.key] || 0;

          return (
            <Col span={12} key={item.key}>
              <Card size="small" style={{ background: '#fafafa' }}>
                <Text type="secondary">{item.label}</Text>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 8 }}>
                  <div>
                    <Text delete style={{ color: '#8c8c8c', marginRight: 8 }}>
                      {before.toFixed(item.precision)}
                    </Text>
                    <Text strong style={{ fontSize: 16 }}>
                      {after.toFixed(item.precision)}
                    </Text>
                  </div>
                  <div>
                    {renderChangeIndicator(before, after, item.precision)}
                  </div>
                </div>
              </Card>
            </Col>
          );
        })}
      </Row>

      <Divider />

      {/* 就业状态 */}
      <Row gutter={16}>
        <Col span={12}>
          <Card size="small" style={{ background: '#fafafa' }}>
            <Text type="secondary">就业状态</Text>
            <div style={{ marginTop: 8 }}>
              <Tag color={stateBefore.employed ? 'green' : 'red'}>
                {stateBefore.employed ? '已就业' : '失业'}
              </Tag>
              <span style={{ margin: '0 8px' }}>→</span>
              <Tag color={stateAfter.employed ? 'green' : 'red'}>
                {stateAfter.employed ? '已就业' : '失业'}
              </Tag>
            </div>
          </Card>
        </Col>
        <Col span={12}>
          <Card size="small" style={{ background: '#fafafa' }}>
            <Text type="secondary">职业等级</Text>
            <div style={{ marginTop: 8 }}>
              <Tag color="blue">{stateBefore.career_level || 'L1'}</Tag>
              <span style={{ margin: '0 8px' }}>→</span>
              <Tag color={stateAfter.career_level !== stateBefore.career_level ? 'gold' : 'blue'}>
                {stateAfter.career_level || 'L1'}
              </Tag>
            </div>
          </Card>
        </Col>
      </Row>
    </Card>
  );
};

export default StateDiffCard;
