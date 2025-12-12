# 能力规范：模拟系统

## 概述
模拟系统负责扩展 econagent_core 的核心能力，提供场景定义、模拟调度、行为扩展等功能。

---

## ADDED Requirements

### Requirement: 模拟场景管理
系统 SHALL 支持定义和管理多个独立的模拟场景。

#### Scenario: 创建新场景
- **WHEN** 用户创建新的模拟场景
- **THEN** 系统应生成标准化的场景配置文件
- **AND** 场景包含名称、描述、参数配置、智能体配置
- **AND** 场景配置符合 JSON Schema 验证

#### Scenario: 加载场景配置
- **WHEN** 用户加载场景配置文件
- **THEN** 系统应验证配置完整性
- **AND** 初始化 econagent_core 环境
- **AND** 返回场景实例对象

#### Scenario: 场景版本管理
- **WHEN** 场景配置发生变更
- **THEN** 系统应保存历史版本
- **AND** 支持版本对比和回滚
- **AND** 记录变更时间和描述

### Requirement: 模拟调度器
系统 SHALL 提供灵活的模拟执行调度能力。

#### Scenario: 单次模拟执行
- **WHEN** 用户启动单次模拟
- **THEN** 系统应按配置参数执行模拟
- **AND** 记录执行日志和中间状态
- **AND** 模拟完成后保存结果数据
- **AND** 返回执行摘要（耗时、步数、错误数）

#### Scenario: 批量模拟执行
- **WHEN** 用户提交批量模拟任务
- **THEN** 系统应支持参数网格搜索
- **AND** 并行执行多个模拟实例
- **AND** 汇总所有实例的结果
- **AND** 生成对比分析报告

#### Scenario: 断点续跑
- **WHEN** 模拟因异常中断
- **THEN** 系统应保存检查点数据
- **AND** 支持从最近检查点恢复执行
- **AND** 合并续跑数据到完整结果

### Requirement: 智能体行为扩展
系统 SHALL 支持扩展智能体的决策行为。

#### Scenario: 注册自定义决策函数
- **WHEN** 用户定义新的决策策略函数
- **THEN** 系统应验证函数签名符合接口规范
- **AND** 注册到策略库
- **AND** 可在场景配置中引用

#### Scenario: 组合多种决策策略
- **WHEN** 场景需要混合多种决策策略
- **THEN** 系统应支持按智能体分配不同策略
- **AND** 支持策略参数的独立配置
- **AND** 记录每个智能体使用的策略类型

### Requirement: 模拟监控
系统 SHALL 提供实时监控和诊断能力。

#### Scenario: 实时进度监控
- **WHEN** 模拟正在执行
- **THEN** 系统应输出当前进度（步数/总步数）
- **AND** 显示关键指标（错误数、平均决策时间）
- **AND** 支持通过日志或 API 查询状态

#### Scenario: 异常检测和告警
- **WHEN** 模拟过程中检测到异常
- **THEN** 系统应记录异常详情（类型、时间、上下文）
- **AND** 根据配置决定是否中断模拟
- **AND** 发送告警通知（日志、邮件、回调）

#### Scenario: 性能分析
- **WHEN** 模拟完成
- **THEN** 系统应生成性能报告
- **AND** 包含各阶段耗时统计
- **AND** 包含内存和 CPU 使用情况
- **AND** 标记性能瓶颈点

---

## 数据模型

### 场景配置结构
```yaml
scenario:
  name: str              # 场景名称
  version: str           # 版本号（语义化版本）
  description: str       # 场景描述

  environment:           # 环境配置
    episode_length: int  # 模拟步数
    n_agents: int        # 智能体数量
    components: list     # 组件列表

  agents:                # 智能体配置
    policy_model: str    # 策略模型类型
    policy_params: dict  # 策略参数
    profiles: str        # 档案文件路径

  execution:             # 执行配置
    checkpoint_interval: int  # 检查点间隔
    log_level: str            # 日志级别
    parallel: bool            # 是否并行
```

### 执行结果结构
```yaml
result:
  scenario_id: str       # 场景标识
  execution_id: str      # 执行标识
  start_time: datetime   # 开始时间
  end_time: datetime     # 结束时间
  status: str            # 状态（success/failed/interrupted）

  summary:               # 执行摘要
    total_steps: int     # 总步数
    error_count: int     # 错误数
    avg_step_time: float # 平均步时间

  data:                  # 数据路径
    observations: str    # 观察数据路径
    actions: str         # 动作数据路径
    logs: str            # 日志路径
    checkpoints: list    # 检查点列表
```

---

## 接口规范

### 决策函数接口
```python
def custom_policy(env, obs, **kwargs) -> dict:
    """
    自定义决策策略函数

    Args:
        env: 环境实例
        obs: 观察数据
        **kwargs: 额外参数

    Returns:
        dict: 动作字典 {agent_id: [work, consumption]}
    """
    pass
```

### 调度器接口
```python
class SimulationScheduler:
    def run_single(self, scenario_config: dict) -> SimulationResult:
        """执行单次模拟"""
        pass

    def run_batch(self, scenario_configs: list, parallel: bool = True) -> list[SimulationResult]:
        """执行批量模拟"""
        pass

    def resume(self, checkpoint_path: str) -> SimulationResult:
        """从检查点恢复"""
        pass
```

---

## 非功能性需求

### 性能要求
- 单次模拟（100 智能体，240 步）应在 30 分钟内完成
- 批量模拟支持至少 4 个并行实例
- 检查点保存不应超过 5 秒

### 可靠性要求
- 异常情况下必须保存检查点
- 配置文件必须通过 Schema 验证
- 关键错误必须中断执行并记录详细日志

### 可维护性要求
- 场景配置使用 YAML 格式，易于人工编辑
- 所有公共接口必须有类型提示和文档字符串
- 代码遵循项目代码风格规范
