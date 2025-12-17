import React from 'react';
import { Card, Typography, Alert, List, Tag, Space, Tooltip, Badge } from 'antd';
import {
  CheckCircleOutlined,
  WarningOutlined,
  CloseCircleOutlined,
  InfoCircleOutlined,
  SafetyCertificateOutlined
} from '@ant-design/icons';

const { Text, Paragraph } = Typography;

/**
 * 数据校验结果组件
 * 展示数据有效性检查结果
 */
const ValidityCheck = ({ validityCheck }) => {
  if (!validityCheck) {
    return <Card title="数据校验" loading={true} />;
  }

  const {
    is_valid,
    issues,
    errors_count,
    warnings_count,
    total_issues,
    summary
  } = validityCheck;

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'error':
        return <CloseCircleOutlined style={{ color: '#ff4d4f' }} />;
      case 'warning':
        return <WarningOutlined style={{ color: '#faad14' }} />;
      default:
        return <InfoCircleOutlined style={{ color: '#1890ff' }} />;
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'error':
        return '#ff4d4f';
      case 'warning':
        return '#faad14';
      default:
        return '#1890ff';
    }
  };

  const getSeverityTag = (severity) => {
    switch (severity) {
      case 'error':
        return <Tag color="error">错误</Tag>;
      case 'warning':
        return <Tag color="warning">警告</Tag>;
      default:
        return <Tag color="processing">信息</Tag>;
    }
  };

  return (
    <Card
      title={
        <Space>
          <SafetyCertificateOutlined />
          <span>数据校验</span>
          <Tooltip title="检查数据的合理性和一致性">
            <InfoCircleOutlined style={{ color: '#8c8c8c' }} />
          </Tooltip>
        </Space>
      }
      extra={
        is_valid ? (
          <Badge status="success" text="通过" />
        ) : (
          <Badge status="error" text="存在问题" />
        )
      }
    >
      {/* 总体状态 */}
      <Alert
        message={summary}
        type={is_valid ? (warnings_count > 0 ? 'warning' : 'success') : 'error'}
        showIcon
        icon={
          is_valid
            ? warnings_count > 0
              ? <WarningOutlined />
              : <CheckCircleOutlined />
            : <CloseCircleOutlined />
        }
        style={{ marginBottom: 16 }}
      />

      {/* 统计信息 */}
      <div style={{ display: 'flex', gap: 16, marginBottom: 16 }}>
        <Card size="small" style={{ flex: 1, background: '#f6ffed', border: '1px solid #b7eb8f' }}>
          <Space>
            <CheckCircleOutlined style={{ color: '#52c41a', fontSize: 20 }} />
            <div>
              <Text type="secondary">已通过</Text>
              <br />
              <Text strong style={{ fontSize: 18, color: '#52c41a' }}>
                {is_valid ? '是' : '否'}
              </Text>
            </div>
          </Space>
        </Card>
        <Card size="small" style={{ flex: 1, background: '#fff1f0', border: '1px solid #ffa39e' }}>
          <Space>
            <CloseCircleOutlined style={{ color: '#ff4d4f', fontSize: 20 }} />
            <div>
              <Text type="secondary">错误数</Text>
              <br />
              <Text strong style={{ fontSize: 18, color: errors_count > 0 ? '#ff4d4f' : '#52c41a' }}>
                {errors_count}
              </Text>
            </div>
          </Space>
        </Card>
        <Card size="small" style={{ flex: 1, background: '#fffbe6', border: '1px solid #ffe58f' }}>
          <Space>
            <WarningOutlined style={{ color: '#faad14', fontSize: 20 }} />
            <div>
              <Text type="secondary">警告数</Text>
              <br />
              <Text strong style={{ fontSize: 18, color: warnings_count > 0 ? '#faad14' : '#52c41a' }}>
                {warnings_count}
              </Text>
            </div>
          </Space>
        </Card>
      </div>

      {/* 问题列表 */}
      {issues && issues.length > 0 ? (
        <List
          header={<Text strong>校验问题详情</Text>}
          dataSource={issues}
          renderItem={(issue, index) => (
            <List.Item>
              <Card
                size="small"
                style={{
                  width: '100%',
                  borderLeft: `3px solid ${getSeverityColor(issue.severity)}`
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <Space align="start">
                    {getSeverityIcon(issue.severity)}
                    <div>
                      <Text strong>{issue.rule_name || issue.rule}</Text>
                      <br />
                      <Text type="secondary">{issue.message}</Text>
                    </div>
                  </Space>
                  {getSeverityTag(issue.severity)}
                </div>
                {(issue.expected || issue.actual) && (
                  <div style={{ marginTop: 8, paddingLeft: 24 }}>
                    <Text type="secondary" style={{ fontSize: 12 }}>
                      期望: <Tag>{issue.expected}</Tag>
                      实际: <Tag color={issue.severity === 'error' ? 'error' : 'warning'}>{issue.actual}</Tag>
                    </Text>
                  </div>
                )}
              </Card>
            </List.Item>
          )}
        />
      ) : (
        <Card size="small" style={{ background: '#f6ffed', border: '1px solid #b7eb8f' }}>
          <Space>
            <CheckCircleOutlined style={{ color: '#52c41a', fontSize: 24 }} />
            <div>
              <Text strong style={{ color: '#52c41a' }}>所有校验通过!</Text>
              <br />
              <Text type="secondary">数据符合所有预期规则</Text>
            </div>
          </Space>
        </Card>
      )}

      {/* 校验规则说明 */}
      <Card size="small" style={{ marginTop: 16, background: '#fafafa' }}>
        <Text type="secondary">
          <InfoCircleOutlined style={{ marginRight: 4 }} />
          校验规则说明:
        </Text>
        <ul style={{ marginTop: 8, marginBottom: 0, paddingLeft: 20, fontSize: 12 }}>
          <li><Text type="secondary">财富非负: 财富值必须 ≥ 0</Text></li>
          <li><Text type="secondary">消费在可支配范围内: 消费 ≤ 财富 + 收入</Text></li>
          <li><Text type="secondary">税收不超过收入: 税收 ≤ 收入</Text></li>
          <li><Text type="secondary">技能连续变化: 单步技能变化 ≤ 0.5</Text></li>
          <li><Text type="secondary">职业等级符合技能: 等级与技能阈值匹配</Text></li>
          <li><Text type="secondary">劳动时间有效: 0 ≤ 劳动时间 ≤ 168</Text></li>
          <li><Text type="secondary">消费率有效: 0 ≤ 消费率 ≤ 1</Text></li>
        </ul>
      </Card>
    </Card>
  );
};

export default ValidityCheck;
