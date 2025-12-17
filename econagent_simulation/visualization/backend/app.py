"""
Flask后端API主应用

提供REST API服务,用于向前端提供模拟数据和分析结果。

ADDED: 2025-10-28 - Flask API应用

Usage:
    python app.py

    访问: http://localhost:5000/api/simulation-data

Author: Claude Code
Created: 2025-10-28
"""

import sys
import os

# 添加项目根目录到 Python 路径
# backend -> visualization -> econagent_simulation -> project_root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json
import glob
from typing import Optional, Dict, Any, List
import numpy as np
from scipy import stats

from econagent_simulation.utils.logging import get_logger
from econagent_simulation.whitebox import (
    AgentWhiteboxRecorder,
    AgentExplanationEngine,
    get_mock_whitebox_data,
    get_mock_trajectory,
    get_mock_agents
)

logger = get_logger(__name__, 'api.log')

# Flag to use mock data when real data is unavailable
USE_MOCK_DATA_FALLBACK = True

# ==================== 英中翻译映射 ====================
# 英文名到中文名的映射
NAME_TRANSLATION = {
    "Alice": "张伟", "Bob": "王芳", "Charlie": "李娜", "Diana": "刘洋",
    "Eve": "陈静", "Frank": "杨帆", "Grace": "赵磊", "Henry": "黄丽",
    "Iris": "周强", "Jack": "吴敏", "Kate": "郑勇", "Leo": "孙艳",
    "Mary": "马超", "Nathan": "朱琳", "Olivia": "胡波", "Peter": "郭晓",
    "Quinn": "林峰", "Rachel": "何雨", "Sam": "高飞", "Tina": "罗敏",
    "Uma": "梁凯", "Victor": "宋婷", "Wendy": "唐明", "Xavier": "许涛",
    "Yara": "韩雪", "Zack": "冯杰", "Anna": "邓丽", "Ben": "曹鑫",
    "Cara": "彭宇", "David": "萧红", "Amy": "王静", "Cathy": "李华", "Dan": "张强"
}

# 城市翻译映射
CITY_TRANSLATION = {
    "Beijing": "北京", "Shanghai": "上海", "Guangzhou": "广州",
    "Shenzhen": "深圳", "Chengdu": "成都", "Hangzhou": "杭州",
    "Wuhan": "武汉", "Xi'an": "西安", "Nanjing": "南京", "Tianjin": "天津",
    "New York": "纽约", "Los Angeles": "洛杉矶", "Chicago": "芝加哥",
    "Houston": "休斯顿", "Phoenix": "凤凰城", "Philadelphia": "费城"
}

# 职业翻译映射
JOB_TRANSLATION = {
    "Engineer": "工程师", "Teacher": "教师", "Doctor": "医生",
    "Worker": "工人", "Manager": "经理", "Clerk": "职员",
    "Driver": "司机", "Chef": "厨师", "Artist": "艺术家",
    "Scientist": "科学家", "Lawyer": "律师", "Accountant": "会计师"
}


def translate_agent_data(agent: Dict[str, Any]) -> Dict[str, Any]:
    """
    翻译智能体数据中的英文字段为中文

    Args:
        agent: 原始智能体数据

    Returns:
        翻译后的智能体数据
    """
    translated = agent.copy()
    if 'name' in translated:
        translated['name'] = NAME_TRANSLATION.get(translated['name'], translated['name'])
    if 'city' in translated:
        translated['city'] = CITY_TRANSLATION.get(translated['city'], translated['city'])
    if 'job' in translated:
        translated['job'] = JOB_TRANSLATION.get(translated['job'], translated['job'])
    return translated

# 创建Flask应用
app = Flask(__name__)

# 配置CORS(允许前端访问)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# 数据目录路径
DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    'data', 'exports'
)


def get_latest_data_file() -> Optional[str]:
    """
    获取最新的数据文件路径

    Returns:
        str: 最新数据文件的完整路径,如果没有找到返回None
    """
    try:
        pattern = os.path.join(DATA_DIR, 'simulation_data_*.json')
        files = glob.glob(pattern)

        if not files:
            logger.warning(f"No data files found in {DATA_DIR}")
            return None

        # 按修改时间排序,返回最新的
        latest_file = max(files, key=os.path.getmtime)
        logger.info(f"Found latest data file: {latest_file}")
        return latest_file

    except Exception as e:
        logger.error(f"Error finding data file: {str(e)}", exc_info=True)
        return None


def load_simulation_data() -> Optional[Dict[str, Any]]:
    """
    加载模拟数据

    Returns:
        dict: 模拟数据字典,如果加载失败返回None
    """
    data_file = get_latest_data_file()

    if data_file is None:
        return None

    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        logger.info(f"Successfully loaded data from {data_file}")
        return data

    except Exception as e:
        logger.error(f"Error loading data from {data_file}: {str(e)}", exc_info=True)
        return None


def calculate_linear_regression(x_data: list, y_data: list) -> Dict[str, Any]:
    """
    计算线性回归参数

    Args:
        x_data: X轴数据列表
        y_data: Y轴数据列表

    Returns:
        dict: 包含回归参数的字典
            - slope: 斜率
            - intercept: 截距
            - r_squared: R²值
            - correlation: 相关系数
            - equation: 回归方程字符串
    """
    try:
        x = np.array(x_data)
        y = np.array(y_data)

        # 计算线性回归
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

        r_squared = r_value ** 2
        correlation = r_value

        # 格式化方程
        if intercept >= 0:
            equation = f"y = {slope:.4f}x + {intercept:.4f}"
        else:
            equation = f"y = {slope:.4f}x - {abs(intercept):.4f}"

        result = {
            "slope": float(slope),
            "intercept": float(intercept),
            "r_squared": float(r_squared),
            "correlation": float(correlation),
            "p_value": float(p_value),
            "equation": equation
        }

        logger.debug(f"Linear regression: {equation}, R²={r_squared:.4f}")

        return result

    except Exception as e:
        logger.error(f"Error calculating linear regression: {str(e)}", exc_info=True)
        return {
            "slope": 0,
            "intercept": 0,
            "r_squared": 0,
            "correlation": 0,
            "p_value": 1,
            "equation": "y = 0x + 0"
        }


# ==================== API路由 ====================

@app.route('/api/simulation-data', methods=['GET'])
def get_simulation_data():
    """
    获取完整模拟数据

    Returns:
        JSON响应包含完整的模拟数据或错误信息
    """
    logger.info("API request: GET /api/simulation-data")

    data = load_simulation_data()

    if data is None:
        logger.error("No simulation data found")
        return jsonify({"error": "No simulation data found"}), 404

    # 翻译所有智能体数据
    if 'agents' in data:
        data['agents'] = [translate_agent_data(agent) for agent in data['agents']]

    logger.info("Successfully returned simulation data")
    return jsonify(data), 200


@app.route('/api/relationship', methods=['GET'])
def get_relationship_data():
    """
    获取经济关系图数据(菲利普斯曲线或奥肯定律)

    Query参数:
        type: 'phillips' 或 'okun'

    Returns:
        JSON响应包含数据点和回归参数
    """
    relationship_type = request.args.get('type', 'phillips')
    logger.info(f"API request: GET /api/relationship?type={relationship_type}")

    data = load_simulation_data()

    if data is None:
        return jsonify({"error": "No simulation data found"}), 404

    metrics = data.get('metrics', {}).get('monthly', [])

    if not metrics:
        return jsonify({"error": "No metrics data found"}), 404

    try:
        # 提取数据点
        data_points = []
        x_values = []
        y_values = []

        for m in metrics:
            unemployment = m['unemployment_rate']

            if relationship_type == 'phillips':
                # 菲利普斯曲线: 失业率 vs 通胀率
                inflation = m['inflation_rate']
                data_points.append({
                    "month": m['timestep'] + 1,
                    "x": unemployment,
                    "y": inflation
                })
                x_values.append(unemployment)
                y_values.append(inflation)

            elif relationship_type == 'okun':
                # 奥肯定律: 失业率 vs GDP增长率
                gdp_growth = m['gdp_growth_rate']
                data_points.append({
                    "month": m['timestep'] + 1,
                    "x": unemployment,
                    "y": gdp_growth
                })
                x_values.append(unemployment)
                y_values.append(gdp_growth)

            else:
                return jsonify({"error": f"Invalid type: {relationship_type}"}), 400

        # 计算线性回归
        regression = calculate_linear_regression(x_values, y_values)

        result = {
            "type": relationship_type,
            "data_points": data_points,
            "regression": regression
        }

        logger.info(f"Returned {len(data_points)} data points for {relationship_type}")
        return jsonify(result), 200

    except Exception as e:
        logger.error(f"Error processing relationship data: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/api/agent/<agent_id>', methods=['GET'])
def get_agent_data(agent_id: str):
    """
    获取单个智能体的详细数据

    Args:
        agent_id: 智能体ID

    Returns:
        JSON响应包含智能体详细数据
    """
    logger.info(f"API request: GET /api/agent/{agent_id}")

    data = load_simulation_data()

    if data is None:
        return jsonify({"error": "No simulation data found"}), 404

    agents = data.get('agents', [])

    # 查找指定的智能体
    agent = next((a for a in agents if a['id'] == agent_id), None)

    if agent is None:
        logger.warning(f"Agent {agent_id} not found")
        return jsonify({"error": f"Agent {agent_id} not found"}), 404

    # 翻译智能体数据
    translated_agent = translate_agent_data(agent)

    logger.info(f"Returned data for agent {agent_id}")
    return jsonify(translated_agent), 200


# ==================== 白盒可视化 API ====================

# 全局白盒记录器和解释器实例
_whitebox_recorder: Optional[AgentWhiteboxRecorder] = None
_explanation_engine: Optional[AgentExplanationEngine] = None


def get_whitebox_recorder() -> AgentWhiteboxRecorder:
    """获取或创建白盒记录器实例"""
    global _whitebox_recorder
    if _whitebox_recorder is None:
        _whitebox_recorder = AgentWhiteboxRecorder()
        # 尝试从现有数据填充
        _load_whitebox_from_data()
    return _whitebox_recorder


def get_explanation_engine() -> AgentExplanationEngine:
    """获取或创建解释引擎实例"""
    global _explanation_engine
    if _explanation_engine is None:
        _explanation_engine = AgentExplanationEngine(language='zh')
    return _explanation_engine


def _load_whitebox_from_data() -> None:
    """从模拟数据加载白盒记录"""
    global _whitebox_recorder
    data = load_simulation_data()
    if data is None:
        logger.warning("No simulation data to populate whitebox recorder")
        return

    # 构建模拟的 dense_log 格式
    agents = data.get('agents', [])
    environment = data.get('environment', {})

    # 将 agents 数据转换为按时间步组织的格式
    if agents and 'timeseries' in agents[0]:
        num_steps = len(agents[0]['timeseries'])

        # 构建 dense_log 结构
        dense_log = {'states': [], 'actions': []}

        for t in range(num_steps):
            state_snapshot = {}
            action_snapshot = {}

            for agent in agents:
                agent_id = f"p{agent['id']}"
                ts = agent['timeseries'][t] if t < len(agent['timeseries']) else {}

                state_snapshot[agent_id] = {
                    'skill': ts.get('skill', 1.0),
                    'income': ts.get('income', 0),
                    'employed': ts.get('employed', True),
                    'inventory': {'Coin': ts.get('wealth', 0)},
                    'consumption': {'Coin': ts.get('consumption', 0)},
                    'PeriodicBracketTax-tax_paid': ts.get('tax_paid', 0),
                    'PeriodicBracketTax-lump_sum': ts.get('lump_sum', 0),
                    'labor': ts.get('labor_hours', 80),
                    'name': agent.get('name', ''),
                    'age': agent.get('age', 30),
                    'city': agent.get('city', ''),
                    'job': agent.get('job', '')
                }

                # 构建 action
                action_snapshot[agent_id] = [
                    ts.get('labor_hours', 80),
                    ts.get('consumption_rate', 0.5)
                ]

            dense_log['states'].append(state_snapshot)
            dense_log['actions'].append(action_snapshot)

        # 构建模拟的 world 对象
        class MockWorld:
            def __init__(self, env_data):
                self.price = env_data.get('price', [1.0] * 240)
                self.interest_rate = env_data.get('interest_rate', [0.03] * 240)
                self.n_agents = len(agents)

        mock_world = MockWorld(environment)
        _whitebox_recorder.record_from_dense_log(dense_log, mock_world)
        logger.info(f"Loaded whitebox data for {len(agents)} agents across {num_steps} steps")


@app.route('/api/agent/<agent_id>/whitebox/<int:step>', methods=['GET'])
def get_agent_whitebox_step(agent_id: str, step: int):
    """
    获取单个智能体在特定时间步的白盒信息

    Args:
        agent_id: 智能体ID (如 '0', '1', ...)
        step: 时间步 (0-based)

    Returns:
        JSON响应包含白盒数据
    """
    logger.info(f"API request: GET /api/agent/{agent_id}/whitebox/{step}")

    recorder = get_whitebox_recorder()
    explainer = get_explanation_engine()

    # 转换 agent_id 格式
    internal_id = f"p{agent_id}" if not agent_id.startswith('p') else agent_id

    # 获取白盒数据
    whitebox = recorder.build_whitebox(internal_id, step, explainer)

    if 'error' in whitebox:
        # 尝试使用 mock 数据作为回退
        if USE_MOCK_DATA_FALLBACK:
            logger.info(f"Using mock data for agent {agent_id} at step {step}")
            try:
                mock_data = get_mock_whitebox_data(int(agent_id) + 1, step)
                mock_data['agent_id'] = agent_id
                mock_data['is_mock_data'] = True
                return jsonify(mock_data), 200
            except Exception as e:
                logger.warning(f"Failed to get mock data: {e}")

        logger.warning(f"Whitebox data not found for agent {agent_id} at step {step}")
        return jsonify(whitebox), 404

    # 转换 agent_id 为外部格式
    whitebox['agent_id'] = agent_id

    logger.info(f"Returned whitebox data for agent {agent_id} at step {step}")
    return jsonify(whitebox), 200


@app.route('/api/agent/<agent_id>/whitebox', methods=['GET'])
def get_agent_whitebox_trajectory(agent_id: str):
    """
    获取单个智能体的完整白盒轨迹

    Args:
        agent_id: 智能体ID

    Query参数:
        start: 起始时间步 (可选, 默认0)
        end: 结束时间步 (可选, 默认最后一步)

    Returns:
        JSON响应包含完整白盒轨迹数组
    """
    logger.info(f"API request: GET /api/agent/{agent_id}/whitebox")

    # 获取查询参数
    start = request.args.get('start', type=int, default=0)
    end = request.args.get('end', type=int, default=None)

    recorder = get_whitebox_recorder()
    explainer = get_explanation_engine()

    # 转换 agent_id 格式
    internal_id = f"p{agent_id}" if not agent_id.startswith('p') else agent_id

    # 获取时间范围
    min_step, max_step = recorder.get_step_range(internal_id)

    if max_step == 0 and min_step == 0:
        # 尝试重新加载数据
        _load_whitebox_from_data()
        min_step, max_step = recorder.get_step_range(internal_id)

    if end is None:
        end = max_step

    # 获取指定范围的白盒数据
    trajectory = []
    for t in range(start, min(end + 1, max_step + 1)):
        whitebox = recorder.build_whitebox(internal_id, t, explainer)
        if 'error' not in whitebox:
            whitebox['agent_id'] = agent_id
            trajectory.append(whitebox)

    if not trajectory:
        # 尝试使用 mock 数据作为回退
        if USE_MOCK_DATA_FALLBACK:
            logger.info(f"Using mock trajectory for agent {agent_id}")
            try:
                mock_trajectory = get_mock_trajectory(int(agent_id) + 1)
                for item in mock_trajectory:
                    item['agent_id'] = agent_id
                    item['is_mock_data'] = True

                result = {
                    "agent_id": agent_id,
                    "total_steps": len(mock_trajectory),
                    "start_step": 0,
                    "end_step": len(mock_trajectory) - 1,
                    "trajectory": mock_trajectory,
                    "is_mock_data": True
                }
                return jsonify(result), 200
            except Exception as e:
                logger.warning(f"Failed to get mock trajectory: {e}")

        logger.warning(f"No whitebox trajectory found for agent {agent_id}")
        return jsonify({
            "error": f"No whitebox data found for agent {agent_id}",
            "agent_id": agent_id
        }), 404

    result = {
        "agent_id": agent_id,
        "total_steps": len(trajectory),
        "start_step": start,
        "end_step": end,
        "trajectory": trajectory
    }

    logger.info(f"Returned {len(trajectory)} whitebox records for agent {agent_id}")
    return jsonify(result), 200


@app.route('/api/agent/<agent_id>/environment-context', methods=['GET'])
def get_agent_environment_context(agent_id: str):
    """
    获取单个智能体的环境上下文信息

    展示该agent在群体中的相对位置、与平均水平的对比、环境影响历史

    Args:
        agent_id: 智能体ID

    Returns:
        JSON响应包含环境上下文数据
    """
    logger.info(f"API request: GET /api/agent/{agent_id}/environment-context")

    try:
        # 加载模拟数据
        sim_data = load_simulation_data()
        if not sim_data:
            return jsonify({"error": "No simulation data available"}), 404

        agents = sim_data.get('agents', [])
        environment_data = sim_data.get('environment', {})

        # environment 是字典，包含 timeseries 键
        if isinstance(environment_data, dict):
            environment_history = environment_data.get('timeseries', [])
        elif isinstance(environment_data, list):
            environment_history = environment_data
        else:
            environment_history = []

        # 找到目标agent
        target_agent = None
        agent_id_int = int(agent_id)
        for agent in agents:
            if agent.get('id') == agent_id or agent.get('id') == agent_id_int:
                target_agent = agent
                break

        if not target_agent:
            return jsonify({"error": f"Agent {agent_id} not found"}), 404

        # 计算排名和百分位
        ranking = _calculate_agent_ranking(target_agent, agents)

        # 计算与平均水平的对比
        comparison = _calculate_agent_vs_average(target_agent, agents)

        # 获取环境历史（针对该agent的时间范围）
        trajectory_length = len(target_agent.get('trajectory', target_agent.get('timeseries', [])))
        env_history = environment_history[:trajectory_length] if environment_history else []

        # 计算相对表现摘要
        summary = _calculate_relative_performance(target_agent, agents)

        # 分析环境冲击对该Agent的个体影响（替代原来的environment_history）
        environment_impact_analysis = _analyze_environment_impact_on_agent(target_agent, env_history)

        # 获取agent的基本信息（名称等）
        agent_info = {
            'id': agent_id,
            'name': translate_agent_data(target_agent).get('name', f'Agent {int(agent_id) + 1}'),
            'city': translate_agent_data(target_agent).get('city', ''),
            'job': translate_agent_data(target_agent).get('job', '')
        }

        result = {
            'agent_id': agent_id,
            'agent_info': agent_info,
            'ranking': ranking,
            'comparison': comparison,
            'environment_impact_analysis': environment_impact_analysis,
            'summary': summary
        }

        logger.info(f"Returned environment context for agent {agent_id}")
        return jsonify(result), 200

    except Exception as e:
        logger.error(f"Error getting environment context for agent {agent_id}: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


def _calculate_agent_ranking(agent: Dict[str, Any], all_agents: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    计算agent在群体中的排名
    """
    # 获取最终状态（兼容 trajectory 和 timeseries 两种字段名）
    agent_trajectory = agent.get('trajectory', agent.get('timeseries', []))
    if not agent_trajectory:
        return {
            'wealth_rank': 0,
            'wealth_percentile': 0,
            'skill_rank': 0,
            'skill_percentile': 0,
            'total_agents': len(all_agents)
        }

    final_state = agent_trajectory[-1]
    agent_wealth = final_state.get('wealth', 0)
    agent_skill = final_state.get('skill', 1)

    # 收集所有agent的最终财富和技能
    wealth_list = []
    skill_list = []
    for a in all_agents:
        traj = a.get('trajectory', a.get('timeseries', []))
        if traj:
            final = traj[-1]
            wealth_list.append(final.get('wealth', 0))
            skill_list.append(final.get('skill', 1))

    if not wealth_list or not skill_list:
        return {
            'wealth_rank': 0,
            'wealth_percentile': 0,
            'skill_rank': 0,
            'skill_percentile': 0,
            'total_agents': len(all_agents)
        }

    # 计算排名（降序，越大排名越靠前）
    # 使用计数方法而不是 index，以处理重复值
    wealth_rank = sum(1 for w in wealth_list if w > agent_wealth) + 1
    skill_rank = sum(1 for s in skill_list if s > agent_skill) + 1

    # 计算百分位（超过了多少百分比的agent）
    total = len(all_agents)
    wealth_percentile = round((total - wealth_rank) / total * 100, 1) if total > 0 else 0
    skill_percentile = round((total - skill_rank) / total * 100, 1) if total > 0 else 0

    return {
        'wealth_rank': wealth_rank,
        'wealth_percentile': wealth_percentile,
        'skill_rank': skill_rank,
        'skill_percentile': skill_percentile,
        'total_agents': total
    }


def _calculate_agent_vs_average(agent: Dict[str, Any], all_agents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    计算agent与平均水平的对比数据
    """
    agent_trajectory = agent.get('trajectory', agent.get('timeseries', []))
    if not agent_trajectory:
        return []

    comparison = []
    max_steps = max(len(a.get('trajectory', a.get('timeseries', []))) for a in all_agents)

    for step in range(len(agent_trajectory)):
        # 该agent在这一步的数据
        agent_state = agent_trajectory[step]
        agent_wealth = agent_state.get('wealth', 0)
        agent_income = agent_state.get('income', 0)

        # 计算所有agent在这一步的平均值
        step_wealths = []
        step_incomes = []
        for a in all_agents:
            traj = a.get('trajectory', a.get('timeseries', []))
            if len(traj) > step:
                step_wealths.append(traj[step].get('wealth', 0))
                step_incomes.append(traj[step].get('income', 0))

        avg_wealth = sum(step_wealths) / len(step_wealths) if step_wealths else 0
        avg_income = sum(step_incomes) / len(step_incomes) if step_incomes else 0

        comparison.append({
            'step': step,
            'agent_wealth': round(agent_wealth, 2),
            'avg_wealth': round(avg_wealth, 2),
            'agent_income': round(agent_income, 2),
            'avg_income': round(avg_income, 2)
        })

    return comparison


def _calculate_relative_performance(agent: Dict[str, Any], all_agents: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    计算相对表现摘要
    """
    agent_trajectory = agent.get('trajectory', agent.get('timeseries', []))
    if not agent_trajectory:
        return {
            'wealth_vs_avg': 0,
            'income_vs_avg': 0,
            'skill_vs_avg': 0,
            'career_level': 'L1'
        }

    final_state = agent_trajectory[-1]
    agent_wealth = final_state.get('wealth', 0)
    agent_income = final_state.get('income', 0)
    agent_skill = final_state.get('skill', 1)

    # 计算平均值
    total_wealth = 0
    total_income = 0
    total_skill = 0
    count = 0

    for a in all_agents:
        traj = a.get('trajectory', a.get('timeseries', []))
        if traj:
            final = traj[-1]
            total_wealth += final.get('wealth', 0)
            total_income += final.get('income', 0)
            total_skill += final.get('skill', 1)
            count += 1

    avg_wealth = total_wealth / count if count > 0 else 0
    avg_income = total_income / count if count > 0 else 0
    avg_skill = total_skill / count if count > 0 else 1

    # 计算差距百分比
    wealth_vs_avg = round((agent_wealth - avg_wealth) / avg_wealth * 100, 1) if avg_wealth > 0 else 0
    income_vs_avg = round((agent_income - avg_income) / avg_income * 100, 1) if avg_income > 0 else 0
    skill_vs_avg = round((agent_skill - avg_skill) / avg_skill * 100, 1) if avg_skill > 0 else 0

    # 判断职级
    career_level = 'L1'
    if agent_skill >= 1.6:
        career_level = 'L3'
    elif agent_skill >= 1.3:
        career_level = 'L2'

    return {
        'wealth_vs_avg': wealth_vs_avg,
        'income_vs_avg': income_vs_avg,
        'skill_vs_avg': skill_vs_avg,
        'career_level': career_level
    }


def _analyze_environment_impact_on_agent(agent: Dict[str, Any], environment_history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    分析环境冲击对该Agent的个体影响

    计算：
    1. 失业冲击事件 - 识别失业率高峰期间Agent的劳动变化
    2. 价格冲击 - 价格变化与消费的关系
    3. 相关性分析 - 环境指标与Agent行为的相关系数
    4. 适应指标 - 高压力vs稳定时期的经济表现对比
    """
    agent_trajectory = agent.get('trajectory', agent.get('timeseries', []))

    if not agent_trajectory or not environment_history:
        return {
            'unemployment_shocks': [],
            'price_shocks': [],
            'correlations': {'unemployment_vs_labor': 0, 'price_vs_consumption': 0},
            'adaptation_metrics': {'high_stress': {}, 'stable': {}}
        }

    # 提取环境和agent数据
    unemployment_rates = [e.get('unemployment_rate', 0) for e in environment_history]
    prices = [e.get('price', 1.0) for e in environment_history]

    agent_labor = [a.get('labor_hours', 0) for a in agent_trajectory]
    agent_consumption = [a.get('consumption', 0) for a in agent_trajectory]
    agent_employed = [a.get('employed', True) for a in agent_trajectory]

    # 1. 识别失业冲击事件
    unemployment_shocks = _identify_unemployment_shocks(
        unemployment_rates, agent_labor, agent_employed, agent_trajectory
    )

    # 2. 识别价格冲击事件
    price_shocks = _identify_price_shocks(prices, agent_consumption, agent_trajectory)

    # 3. 计算相关性
    correlations = _calculate_environment_correlations(
        unemployment_rates, prices, agent_labor, agent_consumption
    )

    # 4. 计算适应指标
    adaptation_metrics = _calculate_adaptation_metrics(
        unemployment_rates, agent_trajectory
    )

    return {
        'unemployment_shocks': unemployment_shocks,
        'price_shocks': price_shocks,
        'correlations': correlations,
        'adaptation_metrics': adaptation_metrics
    }


def _identify_unemployment_shocks(unemployment_rates: List[float], agent_labor: List[float],
                                   agent_employed: List[bool], agent_trajectory: List[Dict]) -> List[Dict[str, Any]]:
    """识别失业率冲击事件和Agent的反应"""
    if not unemployment_rates or len(unemployment_rates) < 2:
        return []

    avg_unemployment = np.mean(unemployment_rates)
    std_unemployment = np.std(unemployment_rates)
    shock_threshold = avg_unemployment + 0.5 * std_unemployment

    shocks = []
    in_shock = False
    shock_start = 0

    for i, unemployment in enumerate(unemployment_rates):
        if unemployment > shock_threshold and not in_shock:
            # 开始冲击
            in_shock = True
            shock_start = i
        elif unemployment <= shock_threshold and in_shock:
            # 结束冲击，记录数据
            shock_end = i

            # 计算冲击期间的数据
            period_desc = f"第{shock_start + 1}-{shock_end}月"
            unemployment_during = np.mean(unemployment_rates[shock_start:shock_end])

            # Agent在冲击前、期间、后的劳动时长
            labor_before = agent_labor[max(0, shock_start - 1)] if shock_start > 0 else agent_labor[0]
            labor_during = np.mean(agent_labor[shock_start:shock_end]) if shock_start < len(agent_labor) else 0
            labor_after = agent_labor[min(len(agent_labor) - 1, shock_end)] if shock_end < len(agent_labor) else agent_labor[-1]

            # 检查是否有失业事件
            was_unemployed = any(not employed for employed in agent_employed[shock_start:shock_end])

            # 劳动变化百分比
            labor_change_pct = round((labor_during - labor_before) / max(labor_before, 1) * 100, 1)

            shocks.append({
                'period': period_desc,
                'start_month': shock_start + 1,
                'end_month': shock_end,
                'unemployment_rate_avg': round(unemployment_during * 100, 2),
                'agent_labor_before': round(labor_before, 1),
                'agent_labor_during': round(labor_during, 1),
                'agent_labor_after': round(labor_after, 1),
                'labor_change_pct': labor_change_pct,
                'was_unemployed': was_unemployed,
                'reaction': 'increased_effort' if labor_change_pct > 5 else 'normal' if labor_change_pct > -5 else 'reduced_effort'
            })

            in_shock = False

    # 如果还在冲击中
    if in_shock:
        shock_end = len(unemployment_rates)
        period_desc = f"第{shock_start + 1}-{shock_end}月"
        unemployment_during = np.mean(unemployment_rates[shock_start:])
        labor_before = agent_labor[max(0, shock_start - 1)] if shock_start > 0 else agent_labor[0]
        labor_during = np.mean(agent_labor[shock_start:]) if shock_start < len(agent_labor) else 0
        was_unemployed = any(not employed for employed in agent_employed[shock_start:])
        labor_change_pct = round((labor_during - labor_before) / max(labor_before, 1) * 100, 1)

        shocks.append({
            'period': period_desc,
            'start_month': shock_start + 1,
            'end_month': shock_end,
            'unemployment_rate_avg': round(unemployment_during * 100, 2),
            'agent_labor_before': round(labor_before, 1),
            'agent_labor_during': round(labor_during, 1),
            'agent_labor_after': agent_labor[-1] if agent_labor else 0,
            'labor_change_pct': labor_change_pct,
            'was_unemployed': was_unemployed,
            'reaction': 'increased_effort' if labor_change_pct > 5 else 'normal' if labor_change_pct > -5 else 'reduced_effort'
        })

    return shocks


def _identify_price_shocks(prices: List[float], agent_consumption: List[float],
                           agent_trajectory: List[Dict]) -> List[Dict[str, Any]]:
    """识别价格冲击事件和Agent的反应"""
    if not prices or len(prices) < 2:
        return []

    shocks = []

    # 计算价格变化率
    price_changes = []
    for i in range(len(prices) - 1):
        if prices[i] > 0:
            change = (prices[i + 1] - prices[i]) / prices[i] * 100
            price_changes.append(change)
        else:
            price_changes.append(0)

    avg_change = np.mean(price_changes)
    std_change = np.std(price_changes)
    shock_threshold = avg_change + 1.5 * std_change  # 更激进的阈值

    for i, change in enumerate(price_changes):
        if abs(change) > shock_threshold:
            # 找到冲击期的消费变化
            consumption_before = agent_consumption[i] if i < len(agent_consumption) else 0
            consumption_after = agent_consumption[i + 1] if i + 1 < len(agent_consumption) else 0

            consumption_change_pct = round(
                (consumption_after - consumption_before) / max(consumption_before, 1) * 100, 1
            )

            shocks.append({
                'month': i + 2,  # 价格在第i+1个月变化，消费在第i+2个月反应
                'period': f"第{i + 1}-{i + 2}月",
                'price_change_pct': round(change, 2),
                'direction': 'inflation' if change > 0 else 'deflation',
                'consumption_before': round(consumption_before, 1),
                'consumption_after': round(consumption_after, 1),
                'consumption_change_pct': consumption_change_pct,
                'agent_response': 'reduced_consumption' if consumption_change_pct < -2 else 'maintained' if consumption_change_pct > -2 else 'reduced'
            })

    return shocks


def _calculate_environment_correlations(unemployment_rates: List[float], prices: List[float],
                                       agent_labor: List[float], agent_consumption: List[float]) -> Dict[str, float]:
    """计算环境指标与Agent行为的相关系数"""
    correlations = {'unemployment_vs_labor': 0, 'price_vs_consumption': 0}

    try:
        # 确保数据长度一致
        min_len = min(len(unemployment_rates), len(agent_labor))
        if min_len > 1:
            unemployment_vs_labor = np.corrcoef(
                unemployment_rates[:min_len],
                agent_labor[:min_len]
            )[0, 1]
            correlations['unemployment_vs_labor'] = round(float(unemployment_vs_labor), 3)

        min_len = min(len(prices), len(agent_consumption))
        if min_len > 1:
            price_vs_consumption = np.corrcoef(
                prices[:min_len],
                agent_consumption[:min_len]
            )[0, 1]
            correlations['price_vs_consumption'] = round(float(price_vs_consumption), 3)
    except Exception as e:
        logger.warning(f"Error calculating correlations: {e}")

    return correlations


def _calculate_adaptation_metrics(unemployment_rates: List[float], agent_trajectory: List[Dict]) -> Dict[str, Any]:
    """计算Agent在高压力vs稳定时期的适应指标"""
    if not unemployment_rates or not agent_trajectory:
        return {'high_stress': {}, 'stable': {}}

    avg_unemployment = np.mean(unemployment_rates)
    high_stress_threshold = avg_unemployment + 0.3 * np.std(unemployment_rates)

    high_stress_periods = []
    stable_periods = []

    for i, unemployment in enumerate(unemployment_rates):
        if i < len(agent_trajectory):
            if unemployment > high_stress_threshold:
                high_stress_periods.append(i)
            else:
                stable_periods.append(i)

    # 计算高压力时期的平均指标
    high_stress_metrics = {
        'avg_income': 0,
        'avg_consumption': 0,
        'avg_wealth_change': 0,
        'avg_labor': 0,
        'employment_rate': 0
    }

    if high_stress_periods:
        high_stress_incomes = [agent_trajectory[i].get('income', 0) for i in high_stress_periods if i < len(agent_trajectory)]
        high_stress_consumptions = [agent_trajectory[i].get('consumption', 0) for i in high_stress_periods if i < len(agent_trajectory)]
        high_stress_labors = [agent_trajectory[i].get('labor_hours', 0) for i in high_stress_periods if i < len(agent_trajectory)]
        high_stress_employed = [agent_trajectory[i].get('employed', True) for i in high_stress_periods if i < len(agent_trajectory)]

        high_stress_metrics['avg_income'] = round(np.mean(high_stress_incomes), 2) if high_stress_incomes else 0
        high_stress_metrics['avg_consumption'] = round(np.mean(high_stress_consumptions), 2) if high_stress_consumptions else 0
        high_stress_metrics['avg_labor'] = round(np.mean(high_stress_labors), 2) if high_stress_labors else 0
        high_stress_metrics['employment_rate'] = round(sum(high_stress_employed) / len(high_stress_employed) * 100, 1) if high_stress_employed else 0

        # 计算财富变化
        if high_stress_periods and len(agent_trajectory) > 0:
            wealth_changes = []
            for i in high_stress_periods:
                if i > 0 and i < len(agent_trajectory):
                    wealth_before = agent_trajectory[i-1].get('wealth', 0)
                    wealth_after = agent_trajectory[i].get('wealth', 0)
                    wealth_changes.append(wealth_after - wealth_before)
            high_stress_metrics['avg_wealth_change'] = round(np.mean(wealth_changes), 2) if wealth_changes else 0

        # 计算储蓄率
        if high_stress_metrics['avg_income'] > 0:
            savings_rate = (high_stress_metrics['avg_income'] - high_stress_metrics['avg_consumption']) / high_stress_metrics['avg_income']
            high_stress_metrics['savings_rate'] = round(savings_rate, 3)

    # 计算稳定时期的平均指标
    stable_metrics = {
        'avg_income': 0,
        'avg_consumption': 0,
        'avg_wealth_change': 0,
        'avg_labor': 0,
        'employment_rate': 0
    }

    if stable_periods:
        stable_incomes = [agent_trajectory[i].get('income', 0) for i in stable_periods if i < len(agent_trajectory)]
        stable_consumptions = [agent_trajectory[i].get('consumption', 0) for i in stable_periods if i < len(agent_trajectory)]
        stable_labors = [agent_trajectory[i].get('labor_hours', 0) for i in stable_periods if i < len(agent_trajectory)]
        stable_employed = [agent_trajectory[i].get('employed', True) for i in stable_periods if i < len(agent_trajectory)]

        stable_metrics['avg_income'] = round(np.mean(stable_incomes), 2) if stable_incomes else 0
        stable_metrics['avg_consumption'] = round(np.mean(stable_consumptions), 2) if stable_consumptions else 0
        stable_metrics['avg_labor'] = round(np.mean(stable_labors), 2) if stable_labors else 0
        stable_metrics['employment_rate'] = round(sum(stable_employed) / len(stable_employed) * 100, 1) if stable_employed else 0

        # 计算财富变化
        if stable_periods and len(agent_trajectory) > 0:
            wealth_changes = []
            for i in stable_periods:
                if i > 0 and i < len(agent_trajectory):
                    wealth_before = agent_trajectory[i-1].get('wealth', 0)
                    wealth_after = agent_trajectory[i].get('wealth', 0)
                    wealth_changes.append(wealth_after - wealth_before)
            stable_metrics['avg_wealth_change'] = round(np.mean(wealth_changes), 2) if wealth_changes else 0

        # 计算储蓄率
        if stable_metrics['avg_income'] > 0:
            savings_rate = (stable_metrics['avg_income'] - stable_metrics['avg_consumption']) / stable_metrics['avg_income']
            stable_metrics['savings_rate'] = round(savings_rate, 3)

    return {
        'high_stress': high_stress_metrics,
        'stable': stable_metrics
    }


@app.route('/api/whitebox/agents', methods=['GET'])
def get_whitebox_agents():
    """
    获取所有有白盒数据的智能体列表

    Returns:
        JSON响应包含智能体ID列表和基本信息
    """
    logger.info("API request: GET /api/whitebox/agents")

    recorder = get_whitebox_recorder()
    agent_ids = recorder.get_all_agents()

    # 加载模拟数据以获取 agent 名字
    sim_data = load_simulation_data()
    agent_names = {}
    if sim_data and 'agents' in sim_data:
        for agent in sim_data['agents']:
            # 翻译智能体数据
            translated = translate_agent_data(agent)
            agent_names[agent['id']] = {
                'name': translated.get('name', ''),
                'city': translated.get('city', ''),
                'job': translated.get('job', '')
            }

    # 转换为外部格式并获取步数范围
    agents_info = []
    for internal_id in agent_ids:
        external_id = internal_id[1:] if internal_id.startswith('p') else internal_id
        min_step, max_step = recorder.get_step_range(internal_id)
        agent_info = {
            "id": external_id,
            "min_step": min_step,
            "max_step": max_step,
            "total_steps": max_step - min_step + 1 if max_step > 0 else 0
        }
        # 添加 agent 名字和其他信息
        if external_id in agent_names:
            agent_info.update(agent_names[external_id])
        agents_info.append(agent_info)

    # 如果没有真实数据，使用 mock 数据
    if not agents_info and USE_MOCK_DATA_FALLBACK:
        logger.info("Using mock agent list")
        mock_agents = get_mock_agents()
        # 预设的中文名字列表
        chinese_names = ["张伟", "王芳", "李娜", "刘洋", "陈静", "杨帆", "赵磊", "黄丽", "周强", "吴敏",
                        "郑勇", "孙艳", "马超", "朱琳", "胡波", "郭晓", "林峰", "何雨", "高飞", "罗敏",
                        "梁凯", "宋婷", "唐明", "许涛", "韩雪", "冯杰", "邓丽", "曹鑫", "彭宇", "萧红"]
        cities = ["北京", "上海", "广州", "深圳", "成都", "杭州", "武汉", "西安", "南京", "天津"]
        jobs = ["工程师", "教师", "医生", "工人", "经理", "职员", "司机", "厨师", "设计师", "研究员"]
        agents_info = [{
            "id": str(a['id'] - 1),  # 转换为0-based ID
            "min_step": 0,
            "max_step": a['max_step'],
            "total_steps": a['total_steps'],
            "name": chinese_names[a['id'] - 1] if a['id'] <= len(chinese_names) else f"智能体{a['id']}",
            "city": cities[(a['id'] - 1) % len(cities)],
            "job": jobs[(a['id'] - 1) % len(jobs)]
        } for a in mock_agents]

    result = {
        "total_agents": len(agents_info),
        "agents": agents_info,
        "is_mock_data": len(recorder.get_all_agents()) == 0 and USE_MOCK_DATA_FALLBACK
    }

    logger.info(f"Returned info for {len(agents_info)} agents with whitebox data")
    return jsonify(result), 200


@app.route('/api/whitebox/summary/<int:step>', methods=['GET'])
def get_whitebox_summary(step: int):
    """
    获取特定时间步所有智能体的白盒摘要

    Args:
        step: 时间步

    Returns:
        JSON响应包含该时间步所有智能体的摘要信息
    """
    logger.info(f"API request: GET /api/whitebox/summary/{step}")

    recorder = get_whitebox_recorder()
    explainer = get_explanation_engine()
    agent_ids = recorder.get_all_agents()

    summaries = []
    validity_stats = {'valid': 0, 'warnings': 0, 'errors': 0}
    career_distribution = {'L1': 0, 'L2': 0, 'L3': 0}
    employment_stats = {'employed': 0, 'unemployed': 0}

    for internal_id in agent_ids:
        whitebox = recorder.build_whitebox(internal_id, step, explainer)
        if 'error' not in whitebox:
            external_id = internal_id[1:] if internal_id.startswith('p') else internal_id

            # 收集统计数据
            validity = whitebox.get('validity_check', {})
            if validity.get('is_valid', True):
                validity_stats['valid'] += 1
            if validity.get('warnings_count', 0) > 0:
                validity_stats['warnings'] += validity['warnings_count']
            if validity.get('errors_count', 0) > 0:
                validity_stats['errors'] += validity['errors_count']

            growth = whitebox.get('growth', {})
            career = growth.get('career_after', 'L1')
            career_distribution[career] = career_distribution.get(career, 0) + 1

            after = whitebox.get('state_after', {})
            if after.get('employed', True):
                employment_stats['employed'] += 1
            else:
                employment_stats['unemployed'] += 1

            summaries.append({
                'agent_id': external_id,
                'wealth': after.get('wealth', 0),
                'income': after.get('income', 0),
                'skill': after.get('skill', 1.0),
                'career_level': career,
                'employed': after.get('employed', True),
                'is_valid': validity.get('is_valid', True)
            })

    result = {
        "step": step,
        "total_agents": len(summaries),
        "statistics": {
            "validity": validity_stats,
            "career_distribution": career_distribution,
            "employment": employment_stats
        },
        "agents": summaries
    }

    logger.info(f"Returned whitebox summary for step {step} with {len(summaries)} agents")
    return jsonify(result), 200


@app.route('/api/whitebox/compare', methods=['GET'])
def compare_whitebox_steps():
    """
    比较两个时间步之间的变化

    Query参数:
        agent_id: 智能体ID
        step1: 第一个时间步
        step2: 第二个时间步

    Returns:
        JSON响应包含两个时间步的对比数据
    """
    agent_id = request.args.get('agent_id', '0')
    step1 = request.args.get('step1', type=int, default=0)
    step2 = request.args.get('step2', type=int, default=1)

    logger.info(f"API request: GET /api/whitebox/compare?agent_id={agent_id}&step1={step1}&step2={step2}")

    recorder = get_whitebox_recorder()
    explainer = get_explanation_engine()

    internal_id = f"p{agent_id}" if not agent_id.startswith('p') else agent_id

    whitebox1 = recorder.build_whitebox(internal_id, step1, explainer)
    whitebox2 = recorder.build_whitebox(internal_id, step2, explainer)

    if 'error' in whitebox1 or 'error' in whitebox2:
        return jsonify({
            "error": "Data not found for one or both steps",
            "step1_error": whitebox1.get('error'),
            "step2_error": whitebox2.get('error')
        }), 404

    # 计算变化
    state1 = whitebox1.get('state_after', {})
    state2 = whitebox2.get('state_after', {})

    changes = {
        'wealth': {
            'before': state1.get('wealth', 0),
            'after': state2.get('wealth', 0),
            'change': state2.get('wealth', 0) - state1.get('wealth', 0)
        },
        'income': {
            'before': state1.get('income', 0),
            'after': state2.get('income', 0),
            'change': state2.get('income', 0) - state1.get('income', 0)
        },
        'skill': {
            'before': state1.get('skill', 1.0),
            'after': state2.get('skill', 1.0),
            'change': state2.get('skill', 1.0) - state1.get('skill', 1.0)
        },
        'consumption': {
            'before': state1.get('consumption', 0),
            'after': state2.get('consumption', 0),
            'change': state2.get('consumption', 0) - state1.get('consumption', 0)
        }
    }

    career1 = whitebox1.get('growth', {}).get('career_after', 'L1')
    career2 = whitebox2.get('growth', {}).get('career_after', 'L1')

    result = {
        "agent_id": agent_id,
        "step1": step1,
        "step2": step2,
        "changes": changes,
        "career_change": {
            "before": career1,
            "after": career2,
            "promoted": career2 != career1
        },
        "whitebox_step1": whitebox1,
        "whitebox_step2": whitebox2
    }

    logger.info(f"Returned comparison for agent {agent_id} between steps {step1} and {step2}")
    return jsonify(result), 200


@app.route('/api/whitebox/refresh', methods=['POST'])
def refresh_whitebox_data():
    """
    刷新白盒数据（重新从模拟数据加载）

    Returns:
        JSON响应表示刷新状态
    """
    logger.info("API request: POST /api/whitebox/refresh")

    global _whitebox_recorder
    _whitebox_recorder = AgentWhiteboxRecorder()
    _load_whitebox_from_data()

    recorder = get_whitebox_recorder()
    agent_count = len(recorder.get_all_agents())

    return jsonify({
        "status": "success",
        "message": "Whitebox data refreshed",
        "agents_loaded": agent_count
    }), 200


@app.route('/api/environment/overview', methods=['GET'])
def get_environment_overview():
    """
    获取环境信息概览（增强版）

    包含：
    - 当前环境状态
    - 历史趋势数据
    - 宏观经济指标
    - 全体 Agent 统计
    - 经济健康度评分

    Returns:
        JSON响应包含完整的环境概览数据
    """
    logger.info("API request: GET /api/environment/overview")

    data = load_simulation_data()

    if data is None:
        return jsonify({"error": "No simulation data found"}), 404

    try:
        # 1. 环境指标历史趋势
        env_timeseries = data.get('environment', {}).get('timeseries', [])
        metrics_monthly = data.get('metrics', {}).get('monthly', [])

        history = []
        for i, env in enumerate(env_timeseries):
            month_data = {
                'timestep': env.get('timestep', i),
                'price': env.get('price', 1.0),
                'interest_rate': env.get('interest_rate', 0.03),
                'unemployment_rate': env.get('unemployment_rate', 0.05),
                'inflation': env.get('inflation', 0.0)
            }
            # 合并 metrics 数据
            if i < len(metrics_monthly):
                m = metrics_monthly[i]
                month_data['gdp_growth_rate'] = m.get('gdp_growth_rate', 0)
                month_data['gini_coefficient'] = m.get('gini_coefficient', 0)
                month_data['cpi'] = m.get('cpi', 100)
                month_data['avg_wage'] = m.get('avg_wage', 0)
            history.append(month_data)

        # 2. 宏观经济汇总
        metadata = data.get('metadata', {})
        macro_summary = {
            'avg_unemployment_rate': metadata.get('avg_unemployment_rate', 0),
            'avg_inflation_rate': metadata.get('avg_inflation_rate', 0),
            'avg_gdp_growth_rate': metadata.get('avg_gdp_growth_rate', 0),
            'num_agents': metadata.get('num_agents', 0),
            'num_timesteps': metadata.get('num_timesteps', 0),
            'simulation_period': f"{metadata.get('start_time', '')} - {metadata.get('end_time', '')}"
        }

        # 最新一期的宏观指标
        if metrics_monthly:
            latest = metrics_monthly[-1]
            macro_summary['current_unemployment_rate'] = latest.get('unemployment_rate', 0)
            macro_summary['current_inflation_rate'] = latest.get('inflation_rate', 0)
            macro_summary['current_gdp_growth_rate'] = latest.get('gdp_growth_rate', 0)
            macro_summary['current_gini'] = latest.get('gini_coefficient', 0)
            macro_summary['current_cpi'] = latest.get('cpi', 100)

        # 3. 全体 Agent 统计
        agents = data.get('agents', [])
        agent_stats = _calculate_agent_statistics(agents)

        # 4. 经济健康度评分
        health_score = _calculate_economic_health_score(macro_summary, agent_stats)

        result = {
            'history': history,
            'macro_summary': macro_summary,
            'agent_stats': agent_stats,
            'health_score': health_score
        }

        logger.info("Returned environment overview data")
        return jsonify(result), 200

    except Exception as e:
        logger.error(f"Error getting environment overview: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


def _calculate_agent_statistics(agents: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    计算全体 Agent 统计数据

    Args:
        agents: Agent 数据列表

    Returns:
        统计数据字典
    """
    if not agents:
        return {
            'total_agents': 0,
            'wealth_distribution': {},
            'employment_rate': 0,
            'career_distribution': {},
            'avg_wealth': 0,
            'avg_skill': 0
        }

    # 获取最新时间步的数据
    latest_wealth = []
    latest_skills = []
    employed_count = 0
    career_counts = {'L1': 0, 'L2': 0, 'L3': 0}

    for agent in agents:
        timeseries = agent.get('timeseries', [])
        if timeseries:
            latest = timeseries[-1]
            wealth = latest.get('wealth', 0)
            skill = latest.get('skill', 1.0)
            employed = latest.get('employed', True)

            latest_wealth.append(wealth)
            latest_skills.append(skill)

            if employed:
                employed_count += 1

            # 职业等级分类
            if skill >= 1.6:
                career_counts['L3'] += 1
            elif skill >= 1.3:
                career_counts['L2'] += 1
            else:
                career_counts['L1'] += 1

    total = len(agents)

    # 财富分布（分位数）
    sorted_wealth = sorted(latest_wealth)
    wealth_distribution = {
        'min': sorted_wealth[0] if sorted_wealth else 0,
        'q1': sorted_wealth[int(len(sorted_wealth) * 0.25)] if sorted_wealth else 0,
        'median': sorted_wealth[int(len(sorted_wealth) * 0.5)] if sorted_wealth else 0,
        'q3': sorted_wealth[int(len(sorted_wealth) * 0.75)] if sorted_wealth else 0,
        'max': sorted_wealth[-1] if sorted_wealth else 0,
        'avg': sum(latest_wealth) / total if total > 0 else 0
    }

    return {
        'total_agents': total,
        'wealth_distribution': wealth_distribution,
        'employment_rate': employed_count / total * 100 if total > 0 else 0,
        'employed_count': employed_count,
        'unemployed_count': total - employed_count,
        'career_distribution': career_counts,
        'avg_wealth': sum(latest_wealth) / total if total > 0 else 0,
        'avg_skill': sum(latest_skills) / total if total > 0 else 0
    }


def _calculate_economic_health_score(macro: Dict[str, Any], agent_stats: Dict[str, Any]) -> Dict[str, Any]:
    """
    计算经济健康度评分

    评分维度：
    1. 就业健康度 (25%) - 基于失业率
    2. 价格稳定性 (25%) - 基于通胀率
    3. 增长动力 (25%) - 基于GDP增长率
    4. 财富公平性 (25%) - 基于基尼系数

    Returns:
        健康度评分字典
    """
    scores = {}

    # 1. 就业健康度 (失业率越低越好)
    unemployment = macro.get('current_unemployment_rate', macro.get('avg_unemployment_rate', 5))
    if unemployment <= 3:
        employment_score = 100
    elif unemployment <= 5:
        employment_score = 90 - (unemployment - 3) * 5
    elif unemployment <= 10:
        employment_score = 80 - (unemployment - 5) * 6
    else:
        employment_score = max(20, 50 - (unemployment - 10) * 3)
    scores['employment'] = {
        'score': round(employment_score, 1),
        'label': '就业健康度',
        'description': f'失业率 {unemployment:.1f}%',
        'status': 'good' if employment_score >= 80 else 'warning' if employment_score >= 60 else 'danger'
    }

    # 2. 价格稳定性 (通胀2-3%最佳)
    inflation = macro.get('current_inflation_rate', macro.get('avg_inflation_rate', 2))
    if 1.5 <= inflation <= 3:
        price_score = 100
    elif 0.5 <= inflation <= 4:
        price_score = 85
    elif inflation < 0:  # 通缩
        price_score = 60 - abs(inflation) * 10
    elif inflation > 5:  # 高通胀
        price_score = max(20, 70 - (inflation - 5) * 10)
    else:
        price_score = 75
    scores['price_stability'] = {
        'score': round(price_score, 1),
        'label': '价格稳定性',
        'description': f'通胀率 {inflation:.1f}%',
        'status': 'good' if price_score >= 80 else 'warning' if price_score >= 60 else 'danger'
    }

    # 3. 增长动力 (GDP增长2-5%为佳)
    gdp_growth = macro.get('current_gdp_growth_rate', macro.get('avg_gdp_growth_rate', 2))
    if 2 <= gdp_growth <= 5:
        growth_score = 100
    elif 0 <= gdp_growth < 2:
        growth_score = 70 + gdp_growth * 15
    elif gdp_growth > 5:
        growth_score = 90  # 过热也不完美
    else:  # 负增长
        growth_score = max(20, 60 + gdp_growth * 10)
    scores['growth'] = {
        'score': round(growth_score, 1),
        'label': '增长动力',
        'description': f'GDP增长率 {gdp_growth:.1f}%',
        'status': 'good' if growth_score >= 80 else 'warning' if growth_score >= 60 else 'danger'
    }

    # 4. 财富公平性 (基尼系数越低越好，0.3以下为佳)
    gini = macro.get('current_gini', 0.3)
    if gini <= 0.2:
        fairness_score = 100
    elif gini <= 0.3:
        fairness_score = 90 - (gini - 0.2) * 100
    elif gini <= 0.4:
        fairness_score = 80 - (gini - 0.3) * 100
    else:
        fairness_score = max(30, 70 - (gini - 0.4) * 100)
    scores['fairness'] = {
        'score': round(fairness_score, 1),
        'label': '财富公平性',
        'description': f'基尼系数 {gini:.3f}',
        'status': 'good' if fairness_score >= 80 else 'warning' if fairness_score >= 60 else 'danger'
    }

    # 综合评分 (加权平均)
    total_score = (
        scores['employment']['score'] * 0.25 +
        scores['price_stability']['score'] * 0.25 +
        scores['growth']['score'] * 0.25 +
        scores['fairness']['score'] * 0.25
    )

    # 综合评级
    if total_score >= 85:
        overall_status = 'excellent'
        overall_label = '经济繁荣'
    elif total_score >= 70:
        overall_status = 'good'
        overall_label = '经济稳健'
    elif total_score >= 55:
        overall_status = 'warning'
        overall_label = '需要关注'
    else:
        overall_status = 'danger'
        overall_label = '经济困难'

    return {
        'total_score': round(total_score, 1),
        'overall_status': overall_status,
        'overall_label': overall_label,
        'dimensions': scores
    }


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    健康检查端点

    Returns:
        JSON响应表示服务正常运行
    """
    return jsonify({
        "status": "healthy",
        "service": "EconAgent Visualization API",
        "version": "1.0.0"
    }), 200


@app.route('/', methods=['GET'])
def index():
    """
    API根路径

    Returns:
        API信息
    """
    return jsonify({
        "message": "EconAgent Visualization API",
        "version": "1.3.0",
        "endpoints": {
            "/api/simulation-data": "Get full simulation data",
            "/api/relationship?type=phillips|okun": "Get relationship chart data",
            "/api/agent/<id>": "Get individual agent data",
            "/api/agent/<id>/whitebox/<step>": "Get agent whitebox data at specific step",
            "/api/agent/<id>/whitebox": "Get agent complete whitebox trajectory",
            "/api/whitebox/agents": "Get list of agents with whitebox data",
            "/api/whitebox/summary/<step>": "Get whitebox summary for all agents at step",
            "/api/whitebox/compare?agent_id=X&step1=Y&step2=Z": "Compare two steps",
            "/api/whitebox/refresh": "Refresh whitebox data (POST)",
            "/api/environment/overview": "Get enhanced environment overview",
            "/api/agent/<id>/decision-trace/<step>": "Get agent decision reasoning trace at step (NEW)",
            "/api/agent/<id>/decision-trace/timeline": "Get agent complete decision trace timeline (NEW)",
            "/api/agent/<id>/decision-trace/compare?step1=X&step2=Y": "Compare decision traces (NEW)",
            "/api/agent/<id>/events/<event_type>/decision-trace": "Get decision traces for specific event type (NEW)",
            "/api/decision-trace/refresh": "Refresh decision trace data (POST, NEW)",
            "/api/health": "Health check"
        }
    }), 200


# ==================== 决策追踪系统 API ====================

# 导入决策追踪模块
from econagent_simulation.agents.decision.trace_builder import DecisionTraceBuilder
from econagent_simulation.agents.decision.event_detector import EventDetector
from econagent_simulation.agents.decision.impact_analyzer import EnvironmentImpactAnalyzer
from econagent_simulation.agents.decision.style_analyzer import DecisionStyleAnalyzer
from econagent_simulation.agents.decision.decision_validator import DecisionValidator

# 全局实例
_trace_builder: Optional[DecisionTraceBuilder] = None
_event_detector: Optional[EventDetector] = None
_impact_analyzer: Optional[EnvironmentImpactAnalyzer] = None
_style_analyzer: Optional[DecisionStyleAnalyzer] = None


def get_trace_builder() -> DecisionTraceBuilder:
    """获取或创建DecisionTraceBuilder实例"""
    global _trace_builder
    if _trace_builder is None:
        _trace_builder = DecisionTraceBuilder()
        _populate_decision_traces()
    return _trace_builder


def get_event_detector() -> EventDetector:
    """获取或创建EventDetector实例"""
    global _event_detector
    if _event_detector is None:
        _event_detector = EventDetector()
    return _event_detector


def get_impact_analyzer() -> EnvironmentImpactAnalyzer:
    """获取或创建EnvironmentImpactAnalyzer实例"""
    global _impact_analyzer
    if _impact_analyzer is None:
        _impact_analyzer = EnvironmentImpactAnalyzer()
    return _impact_analyzer


def get_style_analyzer() -> DecisionStyleAnalyzer:
    """获取或创建DecisionStyleAnalyzer实例"""
    global _style_analyzer
    if _style_analyzer is None:
        _style_analyzer = DecisionStyleAnalyzer()
    return _style_analyzer


def _populate_decision_traces():
    """从模拟数据填充决策追踪数据"""
    global _trace_builder, _event_detector

    data = load_simulation_data()
    if data is None:
        logger.warning("No simulation data to populate decision traces")
        return

    trace_builder = get_trace_builder()
    event_detector = get_event_detector()

    agents = data.get('agents', [])
    environment_timeseries = data.get('environment', {}).get('timeseries', [])

    logger.info(f"Populating decision traces for {len(agents)} agents...")

    for agent in agents:
        agent_id = str(agent['id'])
        timeseries = agent.get('timeseries', [])

        for t, state in enumerate(timeseries):
            # 构建当前状态
            agent_state = {
                'wealth': state.get('wealth', 0),
                'income': state.get('income', 0),
                'skill': state.get('skill', 1.0),
                'employed': state.get('employed', True),
                'consumption_preference': state.get('consumption_preference', 1.0),
            }

            # 获取环境状态
            if t < len(environment_timeseries):
                env = environment_timeseries[t]
            else:
                env = {'price': 1.0, 'unemployment_rate': 0.05, 'interest_rate': 0.03, 'tax_rate': 0.15}

            # 构建action
            action = {
                'labor': state.get('labor_hours', 80),
                'consumption': state.get('consumption', 0),
            }

            # 获取previous state用于检测事件
            previous_state = None
            previous_env = None
            if t > 0:
                prev = timeseries[t - 1]
                previous_state = {
                    'wealth': prev.get('wealth', 0),
                    'income': prev.get('income', 0),
                    'skill': prev.get('skill', 1.0),
                    'employed': prev.get('employed', True),
                    'prev_env': environment_timeseries[t - 1] if t - 1 < len(environment_timeseries) else {}
                }
                previous_env = environment_timeseries[t - 1] if t - 1 < len(environment_timeseries) else None

            # 构建trace
            trace = trace_builder.build_trace(
                agent_id=agent_id,
                timestep=t,
                agent_state=agent_state,
                environment=env,
                action=action,
                previous_state=previous_state
            )

            # 检测事件
            events = event_detector.detect_events(
                agent_id=agent_id,
                timestep=t,
                current_state=agent_state,
                previous_state=previous_state,
                current_env=env,
                previous_env=previous_env
            )
            primary_event = event_detector.get_primary_event(events)
            trace["event_type"] = primary_event
            trace["all_events"] = events

            # 添加post-reflection（如果有下一个状态）
            if t + 1 < len(timeseries):
                next_state = timeseries[t + 1]
                current_state_for_reflection = {
                    'wealth': next_state.get('wealth', 0),
                    'income': next_state.get('income', 0),
                    'skill': next_state.get('skill', 1.0),
                    'employed': next_state.get('employed', True),
                }
                trace_builder.build_post_reflection(
                    agent_id=agent_id,
                    timestep=t,
                    current_state=current_state_for_reflection,
                    previous_state=agent_state,
                    action_taken=action
                )

    # Phase 2: 初始化决策校验器并为每个trace添加validation
    try:
        logger.info("Initializing decision validator...")

        # 转换traces为validator所需格式
        all_traces_for_validator = {}
        for agent_id, agent_traces in trace_builder.traces.items():
            all_traces_for_validator[agent_id] = [
                {'timestep': t, 'decision_trace': trace['decision_trace'], **trace}
                for t, trace in agent_traces.items()
            ]

        validator = DecisionValidator(all_traces_for_validator)

        # 为每个trace添加validation数据
        validation_count = 0
        for agent_id, agent_traces in trace_builder.traces.items():
            for timestep, trace in agent_traces.items():
                try:
                    validation_result = validator.validate(agent_id, timestep, trace)
                    trace['decision_validation'] = validation_result
                    validation_count += 1
                except Exception as e:
                    logger.warning(f"Validation failed for agent {agent_id} step {timestep}: {e}")
                    trace['decision_validation'] = {
                        'overall_status': 'normal',
                        'signals': [],
                        'summary': '校验数据不足。',
                        'environment_context': {}
                    }

        logger.info(f"Decision validator initialized successfully. Validated {validation_count} traces.")
    except Exception as e:
        logger.warning(f"Failed to initialize validator: {e}")

    logger.info("Decision traces populated successfully")


@app.route('/api/agent/<agent_id>/decision-trace/<int:step>', methods=['GET'])
def get_agent_decision_trace_step(agent_id: str, step: int):
    """
    获取单个agent在特定时间步的决策追踪

    Args:
        agent_id: Agent ID
        step: Time step

    Returns:
        JSON响应包含完整的决策追踪数据
    """
    logger.info(f"API request: GET /api/agent/{agent_id}/decision-trace/{step}")

    try:
        trace_builder = get_trace_builder()
        trace = trace_builder.get_trace(agent_id, step)

        if trace is None:
            return jsonify({
                "error": f"No decision trace found for agent {agent_id} at step {step}"
            }), 404

        logger.info(f"Returned decision trace for agent {agent_id} at step {step}")
        return jsonify(trace), 200

    except Exception as e:
        logger.error(f"Error getting decision trace: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/api/agent/<agent_id>/decision-trace/timeline', methods=['GET'])
def get_agent_decision_trace_timeline(agent_id: str):
    """
    获取agent的完整决策追踪时间线

    Args:
        agent_id: Agent ID

    Query参数:
        start: 起始时间步 (可选)
        end: 结束时间步 (可选)

    Returns:
        JSON响应包含完整时间线
    """
    logger.info(f"API request: GET /api/agent/{agent_id}/decision-trace/timeline")

    try:
        start = request.args.get('start', type=int, default=0)
        end = request.args.get('end', type=int, default=None)

        trace_builder = get_trace_builder()
        timeline = trace_builder.get_agent_timeline(agent_id)

        if not timeline:
            return jsonify({
                "error": f"No decision trace timeline found for agent {agent_id}"
            }), 404

        # 筛选范围
        if end is not None:
            timeline = [t for t in timeline if start <= t['timestep'] <= end]
        else:
            timeline = [t for t in timeline if t['timestep'] >= start]

        result = {
            "agent_id": agent_id,
            "total_steps": len(timeline),
            "start_step": timeline[0]['timestep'] if timeline else 0,
            "end_step": timeline[-1]['timestep'] if timeline else 0,
            "timeline": timeline
        }

        logger.info(f"Returned {len(timeline)} decision traces for agent {agent_id}")
        return jsonify(result), 200

    except Exception as e:
        logger.error(f"Error getting decision trace timeline: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/api/agent/<agent_id>/decision-trace/compare', methods=['GET'])
def compare_agent_decision_traces(agent_id: str):
    """
    比较agent在两个时间步的决策追踪

    Args:
        agent_id: Agent ID

    Query参数:
        step1: 第一个时间步
        step2: 第二个时间步

    Returns:
        JSON响应包含对比数据
    """
    logger.info(f"API request: GET /api/agent/{agent_id}/decision-trace/compare")

    try:
        step1 = request.args.get('step1', type=int)
        step2 = request.args.get('step2', type=int)

        if step1 is None or step2 is None:
            return jsonify({"error": "Missing required parameters: step1 and step2"}), 400

        trace_builder = get_trace_builder()
        trace1 = trace_builder.get_trace(agent_id, step1)
        trace2 = trace_builder.get_trace(agent_id, step2)

        if trace1 is None or trace2 is None:
            return jsonify({
                "error": f"Decision trace not found for one or both steps"
            }), 404

        # 构建对比数据
        comparison = {
            "agent_id": agent_id,
            "step1": step1,
            "step2": step2,
            "trace1": trace1,
            "trace2": trace2,
            "changes": {
                "event_change": {
                    "from": trace1.get("event_type", "normal"),
                    "to": trace2.get("event_type", "normal")
                },
                "stress_change": {
                    "from": trace1.get("stress_index", {}).get("value", 0),
                    "to": trace2.get("stress_index", {}).get("value", 0),
                    "delta": trace2.get("stress_index", {}).get("value", 0) -
                            trace1.get("stress_index", {}).get("value", 0)
                },
                "style_change": {
                    "from": trace1.get("decision_style", "balanced"),
                    "to": trace2.get("decision_style", "balanced"),
                    "changed": trace1.get("decision_style") != trace2.get("decision_style")
                }
            }
        }

        logger.info(f"Returned comparison for agent {agent_id} between steps {step1} and {step2}")
        return jsonify(comparison), 200

    except Exception as e:
        logger.error(f"Error comparing decision traces: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/api/agent/<agent_id>/events/<event_type>/decision-trace', methods=['GET'])
def get_agent_event_decision_traces(agent_id: str, event_type: str):
    """
    获取agent特定事件类型的所有决策追踪

    Args:
        agent_id: Agent ID
        event_type: 事件类型 (unemployment, promotion, price_shock, etc.)

    Returns:
        JSON响应包含该事件类型的所有决策追踪
    """
    logger.info(f"API request: GET /api/agent/{agent_id}/events/{event_type}/decision-trace")

    try:
        event_detector = get_event_detector()
        timesteps = event_detector.get_events_by_type(agent_id, event_type)

        if not timesteps:
            return jsonify({
                "agent_id": agent_id,
                "event_type": event_type,
                "count": 0,
                "traces": [],
                "message": f"No {event_type} events found for agent {agent_id}"
            }), 200

        trace_builder = get_trace_builder()
        traces = []
        for t in timesteps:
            trace = trace_builder.get_trace(agent_id, t)
            if trace:
                traces.append(trace)

        result = {
            "agent_id": agent_id,
            "event_type": event_type,
            "event_description": event_detector.describe_event(event_type),
            "count": len(traces),
            "timesteps": timesteps,
            "traces": traces
        }

        logger.info(f"Returned {len(traces)} {event_type} decision traces for agent {agent_id}")
        return jsonify(result), 200

    except Exception as e:
        logger.error(f"Error getting event decision traces: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/api/decision-trace/refresh', methods=['POST'])
def refresh_decision_traces():
    """
    刷新决策追踪数据（重新从模拟数据加载）

    Returns:
        JSON响应表示刷新状态
    """
    logger.info("API request: POST /api/decision-trace/refresh")

    try:
        global _trace_builder, _event_detector
        _trace_builder = DecisionTraceBuilder()
        _event_detector = EventDetector()
        _populate_decision_traces()

        trace_builder = get_trace_builder()
        agent_count = len(trace_builder.traces)

        return jsonify({
            "status": "success",
            "message": "Decision traces refreshed",
            "agents_loaded": agent_count
        }), 200

    except Exception as e:
        logger.error(f"Error refreshing decision traces: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


# ==================== 错误处理 ====================

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    logger.error(f"Internal server error: {str(error)}", exc_info=True)
    return jsonify({"error": "Internal server error"}), 500


# ==================== 主程序 ====================

if __name__ == '__main__':
    logger.info("Starting EconAgent Visualization API server")
    logger.info(f"Data directory: {DATA_DIR}")

    # 确保数据目录存在
    os.makedirs(DATA_DIR, exist_ok=True)

    # 检查是否有数据文件
    if get_latest_data_file() is None:
        logger.warning("No data files found. Please run simulation and export data first.")
    else:
        logger.info("Data files found, ready to serve")

    # 启动Flask应用
    app.run(
        host='0.0.0.0',
        port=5002,
        debug=True
    )
