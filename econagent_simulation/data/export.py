"""
模拟数据导出模块

从AI Economist Foundation的环境对象中提取数据并导出为JSON格式。

ADDED: 2025-10-28 - 数据提取和导出功能

Usage:
    from econagent_simulation.data.export import export_simulation_data

    # 导出模拟数据
    file_path = export_simulation_data(env, output_path="/path/to/output.json")

Author: Claude Code
Created: 2025-10-28
"""

import json
import os
from datetime import datetime
from typing import Optional, Dict, Any, List
from econagent_simulation.utils.logging import get_logger
from econagent_simulation.data.metrics import calculate_all_metrics, calculate_average_metrics

logger = get_logger(__name__, 'export.log')


def extract_agent_data(env) -> List[Dict[str, Any]]:
    """
    从环境对象提取所有智能体的数据

    Args:
        env: AI Economist环境对象

    Returns:
        list: 智能体数据列表,每个元素包含智能体信息和时间序列数据

    Example:
        >>> agents = extract_agent_data(env)
        >>> print(agents[0]['name'])
    """
    logger.info(f"Extracting data for {env.num_agents} agents")

    agents_data = []
    dense_log = env.dense_log

    states = dense_log.get('states', [])
    actions = dense_log.get('actions', [])

    num_timesteps = len(states)

    for agent_idx in range(env.num_agents):
        agent_id = str(agent_idx)
        agent_obj = env.get_agent(agent_id)

        # 提取智能体基本信息
        endogenous = agent_obj.endogenous if hasattr(agent_obj, 'endogenous') else {}

        agent_info = {
            "id": agent_id,
            "name": endogenous.get('name', f"Agent_{agent_idx}"),
            "age": endogenous.get('age', 0),
            "city": endogenous.get('city', "Unknown"),
            "job": endogenous.get('job', "Unknown"),
            "skill": agent_obj.state.get('skill', 0) if hasattr(agent_obj, 'state') else 0,
            "timeseries": []
        }

        # 提取时间序列数据
        for timestep in range(num_timesteps):
            state = states[timestep].get(agent_id, {}) if timestep < len(states) else {}
            action = actions[timestep].get(agent_id, {}) if timestep < len(actions) else {}

            # 提取关键状态和动作
            ts_data = {
                "timestep": timestep,
                "wealth": state.get('inventory', {}).get('Coin', 0),
                "income": state.get('income', 0),
                "consumption": state.get('consumption', {}).get('Coin', 0),
                "employed": state.get('employed', False),
                "work_action": action.get('SimpleLabor', 0) if action else 0,
                "consumption_action": action.get('SimpleConsumption', 0) if action else 0,
                "skill": state.get('skill', 0)
            }

            agent_info['timeseries'].append(ts_data)

        agents_data.append(agent_info)

    logger.info(f"Successfully extracted data for {len(agents_data)} agents, "
                f"{num_timesteps} timesteps")

    return agents_data


def extract_environment_data(env) -> Dict[str, Any]:
    """
    从环境对象提取环境层面的数据

    Args:
        env: AI Economist环境对象

    Returns:
        dict: 环境数据,包含时间序列信息

    Example:
        >>> env_data = extract_environment_data(env)
        >>> print(env_data['timeseries'][0])
    """
    logger.info("Extracting environment-level data")

    dense_log = env.dense_log
    states = dense_log.get('states', [])

    # 提取环境时间序列数据
    timeseries = []

    # 获取价格、利率等全局变量
    price_series = env.world.price if hasattr(env.world, 'price') else []
    interest_rate_series = env.world.interest_rate if hasattr(env.world, 'interest_rate') else []

    num_timesteps = len(states)

    for timestep in range(num_timesteps):
        state = states[timestep] if timestep < len(states) else {}

        # 计算平均工资
        avg_wage = 0.0
        wage_count = 0
        for agent_id in range(env.num_agents):
            agent_state = state.get(str(agent_id), {})
            income = agent_state.get('income', 0)
            if income > 0:
                avg_wage += income
                wage_count += 1

        avg_wage = avg_wage / wage_count if wage_count > 0 else 0.0

        # 提取税收信息(如果有)
        tax_revenue = 0.0
        for agent_id in range(env.num_agents):
            agent_id_str = str(agent_id)
            # 尝试从state中获取税收信息
            if f'p{agent_id}' in state:
                tax_revenue += state[f'p{agent_id}'].get('PeriodicBracketTax-tax_paid', 0)

        ts_data = {
            "timestep": timestep,
            "price": price_series[timestep] if timestep < len(price_series) else 1.0,
            "interest_rate": (interest_rate_series[timestep]
                             if timestep < len(interest_rate_series) else 0.05),
            "avg_wage": avg_wage,
            "tax_revenue": tax_revenue
        }

        timeseries.append(ts_data)

    env_data = {
        "timeseries": timeseries
    }

    logger.info(f"Successfully extracted environment data for {len(timeseries)} timesteps")

    return env_data


def export_to_json(data: Dict[str, Any], output_path: str) -> str:
    """
    将数据导出为JSON文件

    Args:
        data: 要导出的数据字典
        output_path: 输出文件路径

    Returns:
        str: 实际导出的文件路径

    Raises:
        IOError: 文件写入失败时抛出

    Example:
        >>> data = {"metadata": {...}, "agents": [...]}
        >>> path = export_to_json(data, "/path/to/output.json")
    """
    try:
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        # 写入JSON文件
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        file_size = os.path.getsize(output_path)
        logger.info(f"Data exported to {output_path} (size: {file_size} bytes)")

        return output_path

    except Exception as e:
        logger.error(f"Failed to export data to {output_path}: {str(e)}", exc_info=True)
        raise IOError(f"Failed to write JSON file: {str(e)}")


def export_simulation_data(env, output_path: Optional[str] = None) -> str:
    """
    从模拟环境导出完整数据

    主函数:提取智能体数据、环境数据、计算指标并导出为JSON文件

    Args:
        env: AI Economist环境对象
        output_path: 输出文件路径(可选),默认使用时间戳命名

    Returns:
        str: 导出文件的完整路径

    Raises:
        ValueError: 环境对象无效时抛出
        IOError: 文件写入失败时抛出

    Example:
        >>> from econagent_simulation.data.export import export_simulation_data
        >>> file_path = export_simulation_data(env)
        >>> print(f"Data exported to: {file_path}")
    """
    logger.info("Starting simulation data export")

    # 验证环境对象
    if env is None:
        logger.error("Environment object is None")
        raise ValueError("Invalid environment object")

    if not hasattr(env, 'dense_log'):
        logger.error("Environment object missing 'dense_log' attribute")
        raise ValueError("Environment object must have 'dense_log' attribute")

    # 生成默认输出路径
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        exports_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'data', 'exports'
        )
        os.makedirs(exports_dir, exist_ok=True)
        output_path = os.path.join(exports_dir, f"simulation_data_{timestamp}.json")

    # 提取元数据
    num_timesteps = len(env.dense_log.get('states', []))
    metadata = {
        "num_agents": env.num_agents,
        "num_timesteps": num_timesteps,
        "start_time": "2020-01",  # 可以从配置中读取
        "end_time": f"2020-{num_timesteps:02d}",
        "export_time": datetime.now().isoformat()
    }

    logger.info(f"Metadata: {env.num_agents} agents, {num_timesteps} timesteps")

    # 提取智能体数据
    agents_data = extract_agent_data(env)

    # 提取环境数据
    environment_data = extract_environment_data(env)

    # 组合数据
    full_data = {
        "metadata": metadata,
        "agents": agents_data,
        "environment": environment_data
    }

    # 计算宏观指标
    logger.info("Calculating macroeconomic metrics")
    metrics = calculate_all_metrics(full_data)
    full_data["metrics"] = metrics

    # 计算平均指标
    avg_metrics = calculate_average_metrics(metrics["monthly"])
    full_data["metadata"].update(avg_metrics)

    # 导出为JSON
    final_path = export_to_json(full_data, output_path)

    logger.info(f"Export completed successfully: {final_path}")

    return final_path


def batch_export(env_list: List, output_dir: str) -> List[str]:
    """
    批量导出多个模拟结果

    Args:
        env_list: 环境对象列表
        output_dir: 输出目录

    Returns:
        list: 导出文件路径列表

    Example:
        >>> envs = [env1, env2, env3]
        >>> paths = batch_export(envs, "/path/to/output/dir")
        >>> print(f"Exported {len(paths)} files")
    """
    logger.info(f"Starting batch export for {len(env_list)} environments")

    os.makedirs(output_dir, exist_ok=True)
    exported_paths = []

    for idx, env in enumerate(env_list):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(output_dir,
                                      f"simulation_data_{idx}_{timestamp}.json")
            path = export_simulation_data(env, output_path)
            exported_paths.append(path)
            logger.info(f"Exported environment {idx+1}/{len(env_list)}: {path}")
        except Exception as e:
            logger.error(f"Failed to export environment {idx}: {str(e)}")

    logger.info(f"Batch export completed: {len(exported_paths)}/{len(env_list)} successful")

    return exported_paths
