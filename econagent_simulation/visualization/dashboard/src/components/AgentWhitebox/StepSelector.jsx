import React from 'react';
import { Slider, Button, Typography, InputNumber, Select } from 'antd';
import {
  LeftOutlined,
  RightOutlined
} from '@ant-design/icons';

const { Text } = Typography;

/**
 * 时间步选择器组件
 * 支持滑动选择、大按钮前进/后退
 */
const StepSelector = ({
  currentStep,
  minStep = 0,
  maxStep = 11,
  onChange
}) => {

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

  // 生成滑动条刻度标记
  const marks = {
    [minStep]: `第${minStep + 1}月`,
    [Math.floor((maxStep - minStep) / 2) + minStep]: `第${Math.floor((maxStep - minStep) / 2) + minStep + 1}月`,
    [maxStep]: `第${maxStep + 1}月`
  };

  return (
    <div style={{
      padding: '16px 24px',
      background: '#fafafa',
      borderRadius: 8,
      border: '1px solid #e8e8e8'
    }}>
      <Text strong style={{ display: 'block', marginBottom: 12 }}>
        时间步选择
      </Text>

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
              options={Array.from({ length: maxStep - minStep + 1 }, (_, i) => ({
                value: minStep + i,
                label: `第 ${minStep + i + 1} 月`
              }))}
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
          <Text type="secondary">
            当前: 第{currentStep + 1}月 / 共{maxStep + 1}月
          </Text>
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

      {/* 滑动条 */}
      <Slider
        min={minStep}
        max={maxStep}
        value={currentStep}
        onChange={onChange}
        marks={marks}
        tooltip={{
          formatter: (value) => `第 ${value + 1} 月`
        }}
      />
    </div>
  );
};

export default StepSelector;
