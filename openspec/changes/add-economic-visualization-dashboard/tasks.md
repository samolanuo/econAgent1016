# 实施任务清单

## 1. 环境准备和目录结构搭建
- [ ] 1.1 创建 `econagent_simulation/` 主目录
- [ ] 1.2 创建子目录结构: `data/`, `visualization/backend/`, `visualization/dashboard/`, `utils/`
- [ ] 1.3 创建数据导出目录: `data/exports/`
- [ ] 1.4 创建日志目录: `logs/`
- [ ] 1.5 创建 `__init__.py` 文件使模块可导入

## 2. 数据导出模块实现
- [ ] 2.1 实现 `data/export.py` - 从 dense_log 提取数据
  - [ ] 2.1.1 实现 `extract_agent_data(env)` 函数
  - [ ] 2.1.2 实现 `extract_environment_data(env)` 函数
  - [ ] 2.1.3 实现 `export_to_json(data, output_path)` 函数
- [ ] 2.2 实现 `data/metrics.py` - 计算宏观经济指标
  - [ ] 2.2.1 实现 `calculate_unemployment_rate(agent_data, timestep)` 函数
  - [ ] 2.2.2 实现 `calculate_inflation_rate(price_series, timestep)` 函数
  - [ ] 2.2.3 实现 `calculate_gdp_growth_rate(income_series, timestep)` 函数
  - [ ] 2.2.4 实现 `calculate_all_metrics(data)` 主函数
- [ ] 2.3 添加数据验证逻辑
  - [ ] 2.3.1 验证 dense_log 数据完整性
  - [ ] 2.3.2 处理缺失数据的边界情况
- [ ] 2.4 编写数据导出模块的单元测试
- [ ] 2.5 编写模块文档字符串和使用示例

## 3. 日志工具实现
- [ ] 3.1 实现 `utils/logging.py` - 统一日志管理
  - [ ] 3.1.1 配置日志格式和输出目标(文件+控制台)
  - [ ] 3.1.2 实现 `get_logger(module_name)` 函数
  - [ ] 3.1.3 配置日志轮转(避免文件过大)
- [ ] 3.2 集成日志到数据导出模块

## 4. 后端API实现
- [ ] 4.1 初始化Flask应用 `visualization/backend/app.py`
  - [ ] 4.1.1 配置Flask应用和CORS支持
  - [ ] 4.1.2 配置开发环境参数(端口5000)
- [ ] 4.2 实现API路由 `visualization/backend/api.py`
  - [ ] 4.2.1 实现 `GET /api/simulation-data` - 返回完整数据
  - [ ] 4.2.2 实现 `GET /api/relationship?type=phillips` - 返回失业率与通胀率数据和回归参数
  - [ ] 4.2.3 实现 `GET /api/relationship?type=okun` - 返回失业率与GDP增长率数据和回归参数
  - [ ] 4.2.4 实现 `GET /api/agent/:id` - 返回单个智能体详细数据
  - [ ] 4.2.5 实现错误处理(404, 500)
- [ ] 4.3 实现线性回归计算函数
  - [ ] 4.3.1 使用 NumPy/SciPy 计算斜率、截距、R²
  - [ ] 4.3.2 返回标准化的回归结果格式
- [ ] 4.4 编写API单元测试
- [ ] 4.5 添加API文档注释

## 5. 前端项目初始化
- [ ] 5.1 使用Vite创建React项目 `visualization/dashboard/`
  - [ ] 5.1.1 运行 `npm create vite@latest dashboard -- --template react`
  - [ ] 5.1.2 安装依赖: `npm install`
- [ ] 5.2 安装必要的npm包
  - [ ] 5.2.1 安装Ant Design: `npm install antd`
  - [ ] 5.2.2 安装ECharts: `npm install echarts echarts-for-react`
  - [ ] 5.2.3 安装HTTP客户端: `npm install axios`
  - [ ] 5.2.4 安装路由: `npm install react-router-dom`
- [ ] 5.3 配置Ant Design主题和全局样式
- [ ] 5.4 配置API请求基础URL

## 6. 前端布局和路由
- [ ] 6.1 实现主布局组件 `src/layouts/MainLayout.jsx`
  - [ ] 6.1.1 顶部导航栏(Logo + 标题)
  - [ ] 6.1.2 侧边栏菜单(6个菜单项)
  - [ ] 6.1.3 主内容区(动态路由内容)
- [ ] 6.2 配置路由 `src/App.jsx`
  - [ ] 6.2.1 概览页面路由 `/`
  - [ ] 6.2.2 关系图表页面路由 `/relationships`
  - [ ] 6.2.3 按月分析页面路由 `/monthly`
  - [ ] 6.2.4 智能体详情页面路由 `/agents`

## 7. 前端页面实现 - 概览页面
- [ ] 7.1 创建 `src/pages/Overview.jsx`
- [ ] 7.2 实现统计卡片区域
  - [ ] 7.2.1 使用Ant Design的 `Statistic` 组件
  - [ ] 7.2.2 显示智能体数量、模拟月数、平均失业率、平均通胀率
- [ ] 7.3 实现月度趋势图
  - [ ] 7.3.1 创建失业率趋势折线图(ECharts)
  - [ ] 7.3.2 创建通胀率趋势折线图
  - [ ] 7.3.3 创建GDP增长率趋势折线图
  - [ ] 7.3.4 配置图表样式和交互(tooltip, legend)

## 8. 前端页面实现 - 关系图表页面
- [ ] 8.1 创建 `src/pages/Relationships.jsx`
- [ ] 8.2 实现Tab切换(菲利普斯曲线 / 奥肯定律)
- [ ] 8.3 实现菲利普斯曲线图表组件 `src/components/PhillipsCurve.jsx`
  - [ ] 8.3.1 绘制失业率与通胀率散点图(ECharts)
  - [ ] 8.3.2 添加线性回归趋势线
  - [ ] 8.3.3 显示回归方程和R²值
  - [ ] 8.3.4 添加经济学解释文本区域
  - [ ] 8.3.5 计算并显示相关系数
  - [ ] 8.3.6 生成结论和政策建议文本
- [ ] 8.4 实现奥肯定律图表组件 `src/components/OkunLaw.jsx`
  - [ ] 8.4.1 绘制失业率与GDP增长率散点图
  - [ ] 8.4.2 添加线性回归趋势线
  - [ ] 8.4.3 显示回归方程和R²值
  - [ ] 8.4.4 添加经济学解释文本区域
  - [ ] 8.4.5 计算并显示奥肯系数
  - [ ] 8.4.6 生成结论和政策建议文本

## 9. 前端页面实现 - 按月分析页面
- [ ] 9.1 创建 `src/pages/MonthlyAnalysis.jsx`
- [ ] 9.2 实现月份选择器
  - [ ] 9.2.1 使用Ant Design的 `Select` 组件
  - [ ] 9.2.2 选项为第1月到第12月
- [ ] 9.3 实现月度详细数据展示
  - [ ] 9.3.1 创建数据展示卡片(失业率、通胀率、GDP增长率等)
  - [ ] 9.3.2 创建智能体状态汇总表格(就业人数、失业人数、平均财富)
  - [ ] 9.3.3 响应月份选择变化,更新数据

## 10. 前端页面实现 - 智能体详情页面
- [ ] 10.1 创建 `src/pages/AgentDetails.jsx`
- [ ] 10.2 实现智能体列表表格
  - [ ] 10.2.1 使用Ant Design的 `Table` 组件
  - [ ] 10.2.2 显示列: ID, 姓名, 年龄, 城市, 职业, 最终财富
  - [ ] 10.2.3 支持按列排序
  - [ ] 10.2.4 支持搜索过滤
  - [ ] 10.2.5 添加"查看详情"操作按钮
- [ ] 10.3 实现智能体详情模态框 `src/components/AgentModal.jsx`
  - [ ] 10.3.1 显示智能体基本信息
  - [ ] 10.3.2 显示财富变化时间序列折线图
  - [ ] 10.3.3 显示就业状态时间轴
  - [ ] 10.3.4 显示消费和收入时间序列图

## 11. 前端数据服务层
- [ ] 11.1 创建 `src/services/api.js`
  - [ ] 11.1.1 实现 `fetchSimulationData()` - 获取完整模拟数据
  - [ ] 11.1.2 实现 `fetchRelationshipData(type)` - 获取关系图数据
  - [ ] 11.1.3 实现 `fetchAgentData(id)` - 获取单个智能体数据
  - [ ] 11.1.4 实现错误处理和重试逻辑
- [ ] 11.2 创建数据状态管理(使用React Context或简单的state)

## 12. 测试和验证
- [ ] 12.1 准备测试数据
  - [ ] 12.1.1 运行模拟生成30智能体12月的数据
  - [ ] 12.1.2 使用数据导出模块生成JSON文件
- [ ] 12.2 后端测试
  - [ ] 12.2.1 测试所有API端点返回正确数据
  - [ ] 12.2.2 测试错误处理(数据不存在等情况)
- [ ] 12.3 前端测试
  - [ ] 12.3.1 测试所有页面正常加载和渲染
  - [ ] 12.3.2 测试图表交互功能(tooltip, zoom)
  - [ ] 12.3.3 测试月份选择器和表格搜索排序
  - [ ] 12.3.4 测试智能体详情模态框
- [ ] 12.4 集成测试
  - [ ] 12.4.1 测试完整的数据流: 模拟 → 导出 → API → 前端展示
  - [ ] 12.4.2 验证失业率与通胀率关系图的正确性
  - [ ] 12.4.3 验证失业率与GDP增长率关系图的正确性
  - [ ] 12.4.4 验证经济学解释文本的准确性

## 13. 文档和注释
- [ ] 13.1 为所有Python模块添加文档字符串
  - [ ] 13.1.1 模块级别文档
  - [ ] 13.1.2 函数级别文档(参数、返回值、异常)
- [ ] 13.2 为所有React组件添加JSDoc注释
  - [ ] 13.2.1 组件功能描述
  - [ ] 13.2.2 Props类型和说明
- [ ] 13.3 创建用户使用文档
  - [ ] 13.3.1 编写 `econagent_simulation/visualization/README.md`
  - [ ] 13.3.2 包含安装步骤、运行说明、功能介绍
- [ ] 13.4 创建开发者文档
  - [ ] 13.4.1 API接口文档
  - [ ] 13.4.2 数据格式说明
  - [ ] 13.4.3 扩展指南

## 14. 日志和功能标注
- [ ] 14.1 为所有关键功能添加日志记录
  - [ ] 14.1.1 数据导出操作日志
  - [ ] 14.1.2 API请求日志
  - [ ] 14.1.3 错误和异常日志
- [ ] 14.2 在代码中添加功能新增标注
  - [ ] 14.2.1 使用注释标记 `# ADDED: [日期] - [功能描述]`
  - [ ] 14.2.2 在关键函数顶部说明功能目的

## 15. 部署准备
- [ ] 15.1 编写启动脚本
  - [ ] 15.1.1 创建 `scripts/start_backend.sh` - 启动Flask服务
  - [ ] 15.1.2 创建 `scripts/start_frontend.sh` - 启动React开发服务器
  - [ ] 15.1.3 创建 `scripts/export_data.sh` - 快捷导出数据
- [ ] 15.2 创建配置文件
  - [ ] 15.2.1 后端配置: `visualization/backend/config.py`
  - [ ] 15.2.2 前端环境变量: `.env.development`
- [ ] 15.3 更新项目根目录的 `README.md`
  - [ ] 15.3.1 添加可视化仪表板使用说明章节
  - [ ] 15.3.2 更新路线图,标记本功能为已完成

## 16. 最终验收
- [ ] 16.1 运行完整的端到端测试
  - [ ] 16.1.1 从头开始运行模拟(30智能体, 12月)
  - [ ] 16.1.2 导出数据并启动仪表板
  - [ ] 16.1.3 验证所有页面和功能正常工作
- [ ] 16.2 检查日志记录是否完整
- [ ] 16.3 检查代码注释和文档是否齐全
- [ ] 16.4 生成功能演示截图或录屏
- [ ] 16.5 更新OpenSpec: 运行 `openspec validate add-economic-visualization-dashboard --strict`
