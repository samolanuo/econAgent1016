# 模拟数据导出能力规范

## ADDED Requirements

### Requirement: 从模拟环境提取数据

系统 SHALL 能够从 AI Economist Foundation 的 `dense_log` 中提取完整的模拟运行数据,包括智能体状态、动作、经济指标和时间序列信息。

#### Scenario: 成功提取30智能体12月模拟数据
- **WHEN** 模拟运行完成,环境包含30个智能体和12个时间步的数据
- **THEN** 系统提取所有智能体的财富、就业状态、消费、收入等状态数据
- **AND** 提取环境层面的价格、利率、税率、再分配等经济参数
- **AND** 数据按月度时间步组织(timestep 0-11对应12个月)

#### Scenario: 处理不完整的模拟数据
- **WHEN** 模拟运行中断或数据缺失
- **THEN** 系统识别缺失的时间步或智能体数据
- **AND** 记录警告日志并返回可用数据范围

### Requirement: 导出结构化JSON数据

系统 SHALL 将提取的数据导出为结构化的JSON格式,支持后续的数据分析和可视化处理。

#### Scenario: 导出标准JSON格式
- **WHEN** 数据提取完成
- **THEN** 生成包含以下结构的JSON文件:
  - `metadata`: 模拟配置(智能体数量、时间步长、开始时间)
  - `agents`: 智能体个体数据数组(id, name, age, city, job, timeseries)
  - `environment`: 环境层面时间序列(price, interest_rate, avg_wage, tax_revenue)
  - `metrics`: 预计算的宏观指标(unemployment_rate, inflation_rate, gdp_growth)
- **AND** JSON文件编码为UTF-8,包含换行和缩进格式化

#### Scenario: 导出文件命名和存储
- **WHEN** 导出JSON数据
- **THEN** 文件命名格式为 `simulation_data_{timestamp}.json`
- **AND** 文件存储到 `econagent_simulation/data/exports/` 目录
- **AND** 记录导出操作到日志文件

### Requirement: 计算宏观经济指标

系统 SHALL 根据模拟数据计算关键的宏观经济指标,包括失业率、通胀率和GDP增长率。

#### Scenario: 计算月度失业率
- **WHEN** 给定某月的智能体就业状态数据
- **THEN** 计算失业率 = (失业智能体数量 / 总智能体数量) × 100%
- **AND** 失业定义为 `agent.state['employed'] == False` 或 `work_action == 0`

#### Scenario: 计算月度通胀率
- **WHEN** 给定当月和上月的价格水平数据
- **THEN** 计算通胀率 = ((当月价格 - 上月价格) / 上月价格) × 100%
- **AND** 价格数据来源于 `env.world.price` 时间序列
- **AND** 首月(timestep=0)通胀率设为0或N/A

#### Scenario: 计算GDP增长率代理指标
- **WHEN** 给定当月和上月的经济产出数据
- **THEN** 计算GDP增长率 = ((当月总收入 - 上月总收入) / 上月总收入) × 100%
- **AND** 总收入 = sum(所有智能体的月收入)
- **AND** 首月GDP增长率设为0或N/A

### Requirement: 数据导出日志记录

系统 SHALL 记录所有数据导出操作的详细日志,包括导出时间、数据范围、文件路径和任何错误或警告。

#### Scenario: 成功导出日志
- **WHEN** 数据导出成功完成
- **THEN** 记录INFO级别日志包含:
  - 导出时间戳
  - 数据范围(智能体数量、时间步数)
  - 导出文件路径
  - 数据大小(字节数)

#### Scenario: 导出错误日志
- **WHEN** 数据导出过程中发生错误(如文件写入失败)
- **THEN** 记录ERROR级别日志包含:
  - 错误类型和消息
  - 失败的操作步骤
  - 堆栈跟踪信息
- **AND** 向上层抛出异常

### Requirement: 数据导出API接口

系统 SHALL 提供Python函数接口,支持从模拟环境对象直接调用数据导出功能。

#### Scenario: 从环境对象导出数据
- **WHEN** 调用 `export_simulation_data(env, output_path=None)` 函数
- **THEN** 系统从 `env` 对象提取数据
- **AND** 如果 `output_path` 为None,使用默认路径
- **AND** 返回导出的文件路径字符串

#### Scenario: 批量导出多个模拟结果
- **WHEN** 调用 `batch_export(env_list, output_dir)` 函数
- **THEN** 系统遍历 `env_list` 中的每个环境对象
- **AND** 为每个环境生成独立的JSON文件
- **AND** 返回导出文件路径列表
