/**
 * Decision Validation View Component
 *
 * Phase 2: 模型校验能力
 * 展示 agent 决策在模型整体中的位置和合理性
 *
 * 核心原则：
 * - 提供信号，不做裁决
 * - 使用提示型 UI，不使用警告型
 * - 基于统计对比，不是最优性判断
 */

import React, { useState } from 'react';
import { Card, Tag, Collapse, Tooltip, Progress, Badge } from 'antd';
import {
  InfoCircleOutlined,
  BarChartOutlined,
  DashboardOutlined,
  LineChartOutlined,
  DownOutlined,
  UpOutlined
} from '@ant-design/icons';
import './DecisionValidationView.css';

const { Panel } = Collapse;

const DecisionValidationView = ({ validationData }) => {
  const [expanded, setExpanded] = useState(false);

  if (!validationData || !validationData.signals || validationData.signals.length === 0) {
    return null; // 没有校验数据时不显示
  }

  const { overall_status, signals, summary, environment_context } = validationData;

  // 状态映射
  const statusConfig = {
    normal: {
      color: '#52c41a',
      icon: '🟢',
      text: '模型常见范围',
      bgColor: 'rgba(82, 196, 26, 0.05)'
    },
    attention: {
      color: '#faad14',
      icon: '🟡',
      text: '值得关注',
      bgColor: 'rgba(250, 173, 20, 0.05)'
    },
    outlier: {
      color: '#ff7875',
      icon: '🔴',
      text: '显著偏离',
      bgColor: 'rgba(255, 120, 117, 0.05)'
    }
  };

  const config = statusConfig[overall_status] || statusConfig.normal;

  // 计算 z-score 对应的百分位
  const calculatePercentile = (zScore) => {
    // 简化的正态分布百分位计算
    const absZ = Math.abs(zScore);
    if (absZ >= 2.5) return 99;
    if (absZ >= 2.0) return 97;
    if (absZ >= 1.5) return 93;
    if (absZ >= 1.0) return 84;
    if (absZ >= 0.5) return 69;
    return 50;
  };

  // 格式化信号名称
  const formatSignalName = (type) => {
    const mapping = {
      labor_intensity: '劳动强度',
      consumption_ratio: '消费比率',
      wealth_buffer: '财富缓冲',
      skill_outcome: '技能-收入匹配'
    };
    return mapping[type] || type;
  };

  // 渲染信号卡片
  const SignalCard = ({ signal }) => {
    const percentile = calculatePercentile(signal.z_score);
    const isHigher = signal.z_score > 0;
    const absZ = Math.abs(signal.z_score);

    // 决定进度条颜色
    let progressColor = '#52c41a';
    if (absZ >= 2.0) progressColor = '#ff4d4f';
    else if (absZ >= 1.5) progressColor = '#fa8c16';
    else if (absZ >= 1.0) progressColor = '#faad14';

    return (
      <div className="validation-signal-card">
        <div className="signal-header">
          <span className="signal-title">
            <BarChartOutlined style={{ marginRight: 6 }} />
            {formatSignalName(signal.type)}
          </span>
          <Tooltip title={`z-score: ${signal.z_score.toFixed(2)}`}>
            <Tag color={progressColor}>
              {isHigher ? '↑' : '↓'} {percentile}%
            </Tag>
          </Tooltip>
        </div>

        <div className="signal-values">
          <div className="value-item">
            <span className="value-label">当前值:</span>
            <span className="value-number">{signal.agent_value.toFixed(2)}</span>
          </div>
          <div className="value-item">
            <span className="value-label">群体均值:</span>
            <span className="value-number">{signal.peer_avg.toFixed(2)}</span>
          </div>
          <div className="value-item">
            <span className="value-label">标准差:</span>
            <span className="value-number">{signal.peer_std.toFixed(2)}</span>
          </div>
        </div>

        <div className="signal-progress">
          <Progress
            percent={Math.min(Math.abs(signal.z_score) * 33, 100)}
            strokeColor={progressColor}
            showInfo={false}
            size="small"
          />
        </div>

        <div className="signal-interpretation">
          <InfoCircleOutlined style={{ marginRight: 6, color: '#1890ff' }} />
          {signal.interpretation}
        </div>
      </div>
    );
  };

  return (
    <div className="decision-validation-view">
      {/* 简洁版：一句话总结 */}
      <div className="validation-summary" style={{ background: config.bgColor }}>
        <div className="summary-header">
          <span className="summary-icon">{config.icon}</span>
          <span className="summary-title">
            <DashboardOutlined style={{ marginRight: 8 }} />
            模型视角
          </span>
          <Badge
            count={config.text}
            style={{
              backgroundColor: config.color,
              marginLeft: 'auto',
              fontSize: '12px'
            }}
          />
        </div>
        <div className="summary-content">
          {summary}
        </div>
        <div className="summary-expand" onClick={() => setExpanded(!expanded)}>
          {expanded ? (
            <>
              <UpOutlined style={{ marginRight: 4 }} />
              收起详情
            </>
          ) : (
            <>
              <DownOutlined style={{ marginRight: 4 }} />
              展开详情
            </>
          )}
        </div>
      </div>

      {/* 详细版：信号列表（可折叠） */}
      {expanded && (
        <div className="validation-details">
          <div className="details-title">
            <LineChartOutlined style={{ marginRight: 8 }} />
            统计对比分析
            <Tooltip title="基于相似环境下其他 agent 的行为模式进行统计对比">
              <InfoCircleOutlined style={{ marginLeft: 8, color: '#8c8c8c' }} />
            </Tooltip>
          </div>

          <div className="signals-grid">
            {signals.map((signal, index) => (
              <SignalCard key={index} signal={signal} />
            ))}
          </div>

          {/* 环境上下文 */}
          {environment_context && Object.keys(environment_context).length > 0 && (
            <div className="environment-context">
              <div className="context-title">当前环境上下文</div>
              <div className="context-tags">
                {environment_context.unemployment_rate !== undefined && (
                  <Tag icon={<InfoCircleOutlined />}>
                    失业率: {(environment_context.unemployment_rate * 100).toFixed(1)}%
                  </Tag>
                )}
                {environment_context.price !== undefined && (
                  <Tag icon={<InfoCircleOutlined />}>
                    价格: {environment_context.price.toFixed(3)}
                  </Tag>
                )}
                {environment_context.employed !== undefined && (
                  <Tag
                    color={environment_context.employed ? 'green' : 'red'}
                    icon={<InfoCircleOutlined />}
                  >
                    {environment_context.employed ? '已就业' : '未就业'}
                  </Tag>
                )}
              </div>
            </div>
          )}

          <div className="validation-disclaimer">
            💡 提示：此分析基于统计对比，不代表决策的"对错"。每个 agent 在相似环境下可能有不同的合理策略。
          </div>
        </div>
      )}
    </div>
  );
};

export default DecisionValidationView;
