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

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import os
import json
import glob
from typing import Optional, Dict, Any
import numpy as np
from scipy import stats

from econagent_simulation.utils.logging import get_logger

logger = get_logger(__name__, 'api.log')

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

    logger.info(f"Returned data for agent {agent_id}")
    return jsonify(agent), 200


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
        "version": "1.0.0",
        "endpoints": {
            "/api/simulation-data": "Get full simulation data",
            "/api/relationship?type=phillips|okun": "Get relationship chart data",
            "/api/agent/<id>": "Get individual agent data",
            "/api/health": "Health check"
        }
    }), 200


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
