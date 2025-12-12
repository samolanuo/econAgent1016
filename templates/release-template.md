# 版本发布记录：v[X.Y.Z]

> **发布日期**：YYYY-MM-DD
> **发布类型**：[主版本 | 次版本 | 修订版]
> **状态**：[计划中 | 开发中 | 测试中 | 已发布]

---

## 版本概述

### 版本说明
简要描述本版本的主要内容和发布原因。

**示例**：
本次发布是 EconAgent Simulation v1.2.0 版本，新增了智能体决策可视化功能，优化了批量模拟的性能，修复了多项已知问题。该版本主要面向需要深入分析智能体行为的研究人员。

### 版本亮点
列出本版本最重要的 3-5 个亮点。

- ✨ **新增决策可视化**：实时展示智能体的决策过程和影响因素
- ⚡ **性能优化**：批量模拟速度提升 40%
- 🐛 **问题修复**：修复了 GPT 决策偶尔超时的问题
- 📊 **数据分析增强**：新增社会福利分析指标

---

## 变更详情

### 新增功能（New Features）

#### FEAT-001：智能体决策可视化
**描述**：
提供交互式仪表板，可视化智能体的决策过程，包括：
- 决策树可视化
- 影响因素权重分析
- 决策历史时间线

**使用方法**：
```python
from econagent_simulation.visualization import DecisionDashboard

dashboard = DecisionDashboard()
dashboard.show(agent_id="001", timestep=100)
```

**相关 PR**：#123
**文档**：[链接]

#### FEAT-002：批量模拟参数扫描
**描述**：
支持通过配置文件定义参数网格，自动执行多组参数组合的模拟。

**使用方法**：
```bash
python scripts/run_batch.py --param-grid config/param_grid.yaml
```

**相关 PR**：#124
**文档**：[链接]

### 功能增强（Enhancements）

#### ENH-001：模拟调度器性能优化
**描述**：
- 优化检查点保存逻辑，减少 I/O 开销
- 改进内存管理，降低大规模模拟的内存占用
- 并行执行时支持动态负载均衡

**性能对比**：
| 指标 | v1.1.0 | v1.2.0 | 提升 |
|------|--------|--------|------|
| 单次模拟时间 | 28 分钟 | 17 分钟 | 39% |
| 内存峰值 | 4.2 GB | 2.8 GB | 33% |
| 批量模拟速度 | 3.2 runs/hour | 4.5 runs/hour | 41% |

**相关 PR**：#125

#### ENH-002：数据导出格式扩展
**描述**：
新增支持导出为 CSV、Parquet、Excel 格式，方便与其他分析工具集成。

**使用方法**：
```python
from econagent_simulation.data import DataExporter

exporter = DataExporter()
exporter.export(result, format="parquet", path="output.parquet")
```

**相关 PR**：#126

### 问题修复（Bug Fixes）

#### BUG-001：GPT 决策超时问题
**问题描述**：
在高并发场景下，GPT API 调用偶尔超时，导致模拟中断。

**修复方案**：
- 增加超时重试机制（最多 3 次）
- 优化批量请求的并发控制
- 添加降级策略（超时后使用默认决策）

**影响范围**：使用 GPT 策略的所有场景
**相关 Issue**：#89
**相关 PR**：#127

#### BUG-002：检查点恢复数据不完整
**问题描述**：
从检查点恢复模拟时，部分智能体状态丢失。

**修复方案**：
- 完善检查点序列化逻辑
- 增加检查点数据完整性验证
- 添加恢复前的数据校验

**影响范围**：所有使用检查点的场景
**相关 Issue**：#92
**相关 PR**：#128

#### BUG-003：可视化图表中文乱码
**问题描述**：
在 macOS 系统上，matplotlib 生成的图表中文显示为方框。

**修复方案**：
- 配置中文字体支持
- 提供跨平台字体配置指南

**影响范围**：可视化模块
**相关 Issue**：#95
**相关 PR**：#129

### 文档更新（Documentation）

- 📖 新增《决策可视化使用指南》
- 📖 更新《批量模拟配置手册》
- 📖 完善 API 文档，增加更多示例
- 📖 新增《性能优化最佳实践》

### 技术债务（Technical Debt）

- 🔧 重构数据处理模块，提高代码可读性
- 🔧 移除废弃的旧版接口（保留兼容性警告）
- 🔧 统一日志格式，改进日志分析体验

---

## 破坏性变更（Breaking Changes）

### BC-001：废弃旧版配置格式
**变更说明**：
v1.2.0 开始，不再支持 v1.0.x 的配置文件格式，必须使用新的 YAML 格式。

**迁移指南**：
1. 使用迁移脚本自动转换配置
   ```bash
   python scripts/migrate_config.py old_config.json --output new_config.yaml
   ```
2. 手动检查并调整配置
3. 验证配置有效性
   ```bash
   python scripts/validate_config.py new_config.yaml
   ```

**影响评估**：
- 影响所有使用旧版配置的用户
- 迁移时间：约 10-30 分钟

---

## 升级指南

### 环境要求

#### 软件依赖
| 依赖项 | 最低版本 | 推荐版本 | 备注 |
|-------|---------|---------|------|
| Python | 3.8 | 3.10+ | 需要更新到 3.8+ |
| NumPy | 1.20 | 1.24+ | - |
| Matplotlib | 3.4 | 3.7+ | 支持中文需要 3.5+ |
| OpenAI | 0.27 | 1.0+ | API 接口有变化 |

#### 硬件要求
- CPU：4 核以上（推荐 8 核）
- 内存：8GB 以上（推荐 16GB）
- 磁盘：10GB 可用空间

### 升级步骤

#### 从 v1.1.x 升级

1. **备份现有数据**
   ```bash
   cp -r ./data ./data_backup_v1.1
   cp -r ./config ./config_backup_v1.1
   ```

2. **更新依赖包**
   ```bash
   pip install --upgrade econagent-simulation==1.2.0
   ```

3. **迁移配置文件**
   ```bash
   python scripts/migrate_config.py config/old.json --output config/new.yaml
   ```

4. **验证安装**
   ```bash
   python -c "import econagent_simulation; print(econagent_simulation.__version__)"
   # 应输出: 1.2.0
   ```

5. **运行测试**
   ```bash
   python -m pytest tests/
   ```

#### 从 v1.0.x 升级

由于存在破坏性变更，建议：
1. 先升级到 v1.1.5（过渡版本）
2. 完成配置迁移
3. 再升级到 v1.2.0

详细步骤参考：[升级指南文档链接]

---

## 已知问题（Known Issues）

### ISSUE-001：大规模智能体模拟内存占用高
**描述**：
当智能体数量超过 500 时，内存占用可能超过 8GB。

**临时解决方案**：
- 减少智能体数量
- 增加系统内存
- 使用检查点分段执行

**计划修复版本**：v1.3.0

### ISSUE-002：Windows 系统下并行模拟偶发死锁
**描述**：
在 Windows 环境下，并行执行多个模拟实例时偶尔出现死锁。

**临时解决方案**：
- 暂时禁用并行执行（`parallel: false`）
- 或在 Linux/macOS 环境下运行

**计划修复版本**：v1.2.1（补丁版本）

---

## 弃用公告（Deprecations）

以下功能已标记为弃用，将在未来版本中移除：

### DEP-001：旧版配置格式
**当前版本**：显示警告
**移除版本**：v2.0.0
**替代方案**：使用新的 YAML 格式

### DEP-002：`run_simulation_legacy()` 函数
**当前版本**：显示警告
**移除版本**：v1.3.0
**替代方案**：使用 `SimulationScheduler.run_single()`

---

## 贡献者（Contributors）

感谢以下贡献者对本版本的贡献：

- @contributor1 - 决策可视化功能
- @contributor2 - 性能优化
- @contributor3 - 文档改进
- @contributor4 - 问题修复

**完整贡献列表**：[GitHub Contributors](https://github.com/...)

---

## 统计数据

### 变更统计
- 新增功能：2 项
- 功能增强：2 项
- 问题修复：3 项
- 文档更新：4 项

### 代码统计
- 新增代码：+2,345 行
- 删除代码：-876 行
- 修改文件：45 个
- 合并 PR：8 个

### 测试统计
- 测试覆盖率：87%（↑5%）
- 单元测试：156 个（+23）
- 集成测试：28 个（+5）

---

## 下一版本计划（Roadmap）

### v1.2.1（补丁版本）- 计划 2 周内发布
- 修复 Windows 并行执行问题
- 优化文档和示例

### v1.3.0（次版本）- 计划 1-2 个月内发布
- 新增强化学习策略支持
- 大规模模拟内存优化
- 分布式执行支持

### v2.0.0（主版本）- 计划 6 个月内发布
- 全新架构设计
- 移除所有弃用功能
- 性能全面优化

---

## 获取帮助

### 文档资源
- 📚 [完整文档](https://docs.example.com)
- 🚀 [快速开始](https://docs.example.com/quickstart)
- 📖 [API 参考](https://docs.example.com/api)
- 💡 [示例代码](https://github.com/.../examples)

### 社区支持
- 💬 [讨论区](https://github.com/.../discussions)
- 🐛 [问题反馈](https://github.com/.../issues)
- 📧 [邮件列表](mailto:support@example.com)

---

## 附录

### 完整变更日志
详细的 commit 级别变更记录，参考：[CHANGELOG.md](./CHANGELOG.md)

### 下载链接
- [源代码 (zip)](https://github.com/.../archive/v1.2.0.zip)
- [源代码 (tar.gz)](https://github.com/.../archive/v1.2.0.tar.gz)
- [PyPI 包](https://pypi.org/project/econagent-simulation/1.2.0/)

### 校验和
```
SHA256(v1.2.0.tar.gz) = abc123...
MD5(v1.2.0.tar.gz) = def456...
```
