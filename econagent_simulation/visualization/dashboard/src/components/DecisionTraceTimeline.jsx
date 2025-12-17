/**
 * Decision Trace Timeline Component
 *
 * 展示Agent决策推理轨迹的时间线可视化组件
 *
 * 功能:
 * - 感知阶段 (Perception)
 * - 分析阶段 (Factor Analysis)
 * - 推理阶段 (Pre-decision Reasoning)
 * - 决策阶段 (Action)
 * - 反思阶段 (Post-decision Reflection)
 */

import React, { useState, useEffect } from 'react';
import './DecisionTraceTimeline.css';
import DecisionValidationView from './DecisionValidationView';

const DecisionTraceTimeline = ({ agentId, agentName, timestep }) => {
  const [trace, setTrace] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchDecisionTrace = async () => {
      try {
        setLoading(true);
        console.log(`🔄 正在获取决策追踪: Agent ${agentId}, 时间步 ${timestep}`);
        const response = await fetch(
          `http://localhost:5002/api/agent/${agentId}/decision-trace/${timestep}`
        );

        if (!response.ok) {
          throw new Error(`Failed to fetch decision trace: ${response.statusText}`);
        }

        const data = await response.json();
        console.log(`✅ 决策追踪已更新:`, data);
        setTrace(data);
        setError(null);
      } catch (err) {
        setError(err.message);
        console.error('Error fetching decision trace:', err);
      } finally {
        setLoading(false);
      }
    };

    if (agentId !== null && timestep !== null) {
      fetchDecisionTrace();
    }
  }, [agentId, timestep]);

  if (loading) {
    return (
      <div className="decision-trace-loading">
        <div className="spinner"></div>
        <p>加载决策追踪数据...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="decision-trace-error">
        <h3>⚠️ 加载失败</h3>
        <p>{error}</p>
      </div>
    );
  }

  if (!trace || !trace.decision_trace) {
    return (
      <div className="decision-trace-empty">
        <p>无决策追踪数据</p>
      </div>
    );
  }

  const { decision_trace, event_type, decision_style, stress_index, decision_validation } = trace;

  return (
    <div className="decision-trace-timeline">
      {/* 头部信息 */}
      <div className="trace-header">
        <h2>
          {agentName || `Agent ${parseInt(agentId) + 1}`} - 第{timestep + 1}月决策推理轨迹
        </h2>

        {/* 模型视角摘要 */}
        {decision_validation && decision_validation.summary && (
          <div className="model-perspective-summary">
            <span className="label">📊 模型视角:</span>
            <span className="summary-text">{decision_validation.summary}</span>
          </div>
        )}

        <div className="trace-meta">
          <span className={`event-badge ${event_type}`}>
            {getEventLabel(event_type)}
          </span>
          <span className={`style-badge ${decision_style}`}>
            {getStyleLabel(decision_style)}
          </span>
          <span className="stress-badge">
            压力指数: {(stress_index?.value || 0).toFixed(2)}
          </span>
        </div>
      </div>

      {/* 时间线主体 */}
      <div className="trace-body">
        {/* 1. 感知阶段 */}
        <TraceSection
          icon="🔍"
          title="感知阶段"
          subtitle="Perception"
        >
          <PerceptionView data={decision_trace.perception} />
        </TraceSection>

        {/* 2. 分析阶段 */}
        <TraceSection
          icon="🧠"
          title="分析阶段"
          subtitle="Factor Analysis"
        >
          <AnalysisView data={decision_trace.analysis} />
        </TraceSection>

        {/* 2.5 决策校验 - Phase 2 新增 */}
        {decision_validation && (
          <DecisionValidationView validationData={decision_validation} />
        )}

        {/* 3. 推理阶段 */}
        <TraceSection
          icon="💭"
          title="推理阶段"
          subtitle="Pre-decision Reasoning"
        >
          <ReasoningView data={decision_trace.pre_decision_reasoning} />
        </TraceSection>

        {/* 4. 决策阶段 */}
        <TraceSection
          icon="✅"
          title="决策阶段"
          subtitle="Action"
        >
          <ActionView data={decision_trace.action} />
        </TraceSection>

        {/* 5. 反思阶段 */}
        {decision_trace.post_decision_reflection && (
          <TraceSection
            icon="🔄"
            title="执行结果"
            subtitle="Post-decision Reflection"
          >
            <ReflectionView data={decision_trace.post_decision_reflection} />
          </TraceSection>
        )}
      </div>
    </div>
  );
};

// ==================== 子组件 ====================

const TraceSection = ({ icon, title, subtitle, children }) => (
  <div className="trace-section">
    <div className="section-header">
      <span className="section-icon">{icon}</span>
      <div className="section-title">
        <h3>{title}</h3>
        <span className="section-subtitle">{subtitle}</span>
      </div>
    </div>
    <div className="section-content">
      {children}
    </div>
  </div>
);

const PerceptionView = ({ data }) => {
  const { self_state, environment, notable_changes } = data;

  return (
    <div className="perception-view">
      <div className="state-grid">
        <div className="state-card">
          <h4>个体状态</h4>
          <ul>
            <li>财富: <strong>{self_state.wealth.toFixed(2)}</strong></li>
            <li>收入: <strong>{self_state.income.toFixed(2)}</strong></li>
            <li>技能: <strong>{self_state.skill.toFixed(3)}</strong></li>
            <li>职级: <strong>{self_state.career_level}</strong></li>
            <li>财富收入比: <strong>{self_state.wealth_income_ratio.toFixed(2)}</strong></li>
            <li>就业状态: <strong>{self_state.employed ? '就业' : '失业'}</strong></li>
          </ul>
        </div>

        <div className="state-card">
          <h4>环境状态</h4>
          <ul>
            <li>价格: <strong>{environment.price.toFixed(3)}</strong></li>
            <li>利率: <strong>{(environment.interest_rate * 100).toFixed(1)}%</strong></li>
            <li>失业率: <strong>{(environment.unemployment_rate * 100).toFixed(1)}%</strong></li>
            <li>税率: <strong>{(environment.tax_rate * 100).toFixed(1)}%</strong></li>
          </ul>
        </div>
      </div>

      {notable_changes && notable_changes.length > 0 && (
        <div className="notable-changes">
          <h4>⚠️ 关键变化</h4>
          <ul>
            {notable_changes.map((change, i) => (
              <li key={i}>{change}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

const AnalysisView = ({ data }) => {
  const { factors, overall_assessment } = data;

  return (
    <div className="analysis-view">
      <div className="overall-assessment">
        <p>{overall_assessment}</p>
      </div>

      <div className="factors-list">
        <h4>影响因素分析</h4>
        {factors.map((factor, i) => (
          <FactorCard key={i} factor={factor} />
        ))}
      </div>
    </div>
  );
};

const FactorCard = ({ factor }) => {
  const directionIcon = {
    'negative': '🔴',
    'neutral': '🟡',
    'positive': '🟢'
  }[factor.direction] || '⚪';

  const contributionBar = Math.abs(factor.contribution) * 100;

  return (
    <div className={`factor-card ${factor.direction}`}>
      <div className="factor-header">
        <span className="factor-icon">{directionIcon}</span>
        <span className="factor-name">{getFactorName(factor.factor)}</span>
        <span className="factor-value">{formatFactorValue(factor)}</span>
      </div>
      <div className="factor-contribution">
        <div className="contribution-label">
          权重: {(factor.normalized_weight * 100).toFixed(0)}% |
          贡献度: {factor.contribution.toFixed(3)}
        </div>
        <div className="contribution-bar-container">
          <div
            className="contribution-bar"
            style={{
              width: `${contributionBar}%`,
              backgroundColor: factor.direction === 'negative' ? '#e74c3c' : '#2ecc71'
            }}
          />
        </div>
      </div>
      <div className="factor-explanation">
        {factor.explanation}
      </div>
    </div>
  );
};

const ReasoningView = ({ data }) => {
  const { labor_decision, consumption_decision } = data;

  return (
    <div className="reasoning-view">
      <div className="reasoning-section">
        <h4>劳动决策</h4>
        <div className="calculation">
          <p className="formula">{labor_decision.calculation}</p>
          <p className="summary">{labor_decision.summary}</p>
        </div>
        <div className="adjustments">
          {labor_decision.adjustments.map((adj, i) => (
            <div key={i} className="adjustment-item">
              <strong>{adj.reason}:</strong> × {adj.multiplier.toFixed(2)}
              <p className="adjustment-explanation">{adj.explanation}</p>
            </div>
          ))}
        </div>
        <div className="result">
          <span>计算结果: <strong>{labor_decision.final_labor.toFixed(1)}小时</strong></span>
          <span>实际执行: <strong>{labor_decision.actual_labor.toFixed(1)}小时</strong></span>
        </div>
      </div>

      <div className="reasoning-section">
        <h4>消费决策 ({consumption_decision.model})</h4>
        <div className="calculation">
          <p className="formula">{consumption_decision.calculation}</p>
          <p className="summary">{consumption_decision.summary}</p>
        </div>
        <div className="consumption-breakdown">
          <div className="breakdown-item">
            <strong>收入消费:</strong>
            <p>{consumption_decision.income_consumption.effective_income.toFixed(2)} × {(consumption_decision.income_consumption.rate * 100).toFixed(1)}% = {consumption_decision.income_consumption.amount.toFixed(2)}</p>
            <small>{consumption_decision.income_consumption.reasoning}</small>
          </div>
          <div className="breakdown-item">
            <strong>财富消费:</strong>
            <p>{consumption_decision.wealth_consumption.wealth.toFixed(2)} × {(consumption_decision.wealth_consumption.rate * 100).toFixed(1)}% = {consumption_decision.wealth_consumption.amount.toFixed(2)}</p>
            <small>{consumption_decision.wealth_consumption.reasoning}</small>
          </div>
        </div>
        <div className="result">
          <span>计算结果: <strong>{consumption_decision.total_consumption.toFixed(2)}</strong></span>
          <span>实际执行: <strong>{consumption_decision.actual_consumption.toFixed(2)}</strong></span>
        </div>
      </div>
    </div>
  );
};

const ActionView = ({ data }) => {
  return (
    <div className="action-view">
      <div className="action-summary">
        <h4>{data.decision_summary}</h4>
      </div>
      <div className="action-details">
        <div className="action-metric">
          <span className="label">劳动时间</span>
          <span className="value">{data.labor.toFixed(1)}小时</span>
          <span className="level">{data.effort_level}</span>
        </div>
        <div className="action-metric">
          <span className="label">消费支出</span>
          <span className="value">{data.consumption.toFixed(2)}</span>
          <span className="level">{data.consumption_level}</span>
        </div>
        <div className="action-metric">
          <span className="label">预期收入</span>
          <span className="value">{data.expected_income.toFixed(2)}</span>
        </div>
        <div className="action-metric">
          <span className="label">预期储蓄</span>
          <span className="value">{data.expected_savings.toFixed(2)}</span>
        </div>
      </div>
    </div>
  );
};

const ReflectionView = ({ data }) => {
  return (
    <div className="reflection-view">
      <div className="reflection-summary">
        <p>{data.summary}</p>
      </div>
      <div className="reflection-metrics">
        <div className="metric-card">
          <span className="label">财富变化</span>
          <span className={`value ${data.wealth_change >= 0 ? 'positive' : 'negative'}`}>
            {data.wealth_change >= 0 ? '+' : ''}{data.wealth_change.toFixed(2)}
            ({data.wealth_change_pct >= 0 ? '+' : ''}{data.wealth_change_pct.toFixed(1)}%)
          </span>
        </div>
        <div className="metric-card">
          <span className="label">技能增长</span>
          <span className={`value ${data.skill_change >= 0 ? 'positive' : 'negative'}`}>
            {data.skill_change >= 0 ? '+' : ''}{data.skill_change.toFixed(4)}
          </span>
        </div>
        <div className="metric-card">
          <span className="label">收入变化</span>
          <span className={`value ${data.income_change >= 0 ? 'positive' : 'negative'}`}>
            {data.income_change >= 0 ? '+' : ''}{data.income_change.toFixed(2)}
          </span>
        </div>
      </div>
      {data.career_change && (
        <div className="career-promotion">
          <h4>🎯 职业晋升！</h4>
          <p>{data.career_change.from} → {data.career_change.to}</p>
        </div>
      )}
      {data.lessons && data.lessons.length > 0 && (
        <div className="lessons">
          <h4>经验总结</h4>
          <ul>
            {data.lessons.map((lesson, i) => (
              <li key={i}>{lesson}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

// ==================== 辅助函数 ====================

const getEventLabel = (eventType) => {
  const labels = {
    'normal': '正常',
    'unemployment': '失业',
    're_employment': '重新就业',
    'promotion': '晋升',
    'price_shock': '价格冲击',
    'unemployment_shock': '失业率冲击',
    'interest_rate_change': '利率变化',
    'wealth_crisis': '财富危机'
  };
  return labels[eventType] || eventType;
};

const getStyleLabel = (style) => {
  const labels = {
    'conservative': '保守型',
    'balanced': '平衡型',
    'aggressive': '激进型'
  };
  return labels[style] || style;
};

const getFactorName = (factor) => {
  const names = {
    'unemployment_rate': '失业率',
    'wealth_income_ratio': '财富收入比',
    'price': '价格',
    'interest_rate': '利率',
    'skill_level': '技能水平'
  };
  return names[factor] || factor;
};

const formatFactorValue = (factor) => {
  const { factor: name, value } = factor;

  if (name === 'unemployment_rate' || name === 'interest_rate') {
    return `${(value * 100).toFixed(1)}%`;
  } else if (name === 'wealth_income_ratio' || name === 'skill_level') {
    return value.toFixed(2);
  } else if (name === 'price') {
    return value.toFixed(3);
  }
  return value.toString();
};

export default DecisionTraceTimeline;
