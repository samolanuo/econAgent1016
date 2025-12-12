"""
生成模拟测试数据

用于在没有运行完整模拟的情况下测试可视化系统。

ADDED: 2025-10-28 - 测试数据生成脚本

Usage:
    python generate_mock_data.py

Author: Claude Code
Created: 2025-10-28
"""

import json
import os
import random
from datetime import datetime
import numpy as np

from econagent_simulation.utils.logging import get_logger
from econagent_simulation.data.metrics import calculate_all_metrics, calculate_average_metrics

logger = get_logger(__name__)


def generate_mock_simulation_data(num_agents=30, num_timesteps=12, seed=42):
    """
    生成模拟测试数据

    Args:
        num_agents: 智能体数量
        num_timesteps: 时间步数
        seed: 随机数种子，用于确保数据可复现

    Returns:
        dict: 模拟数据字典
    """
    # 设置随机种子，确保数据可复现
    random.seed(seed)
    np.random.seed(seed)

    logger.info(f"Generating mock data: {num_agents} agents, {num_timesteps} timesteps, seed={seed}")

    # 元数据
    metadata = {
        "num_agents": num_agents,
        "num_timesteps": num_timesteps,
        "start_time": "2020-01",
        "end_time": f"2020-{num_timesteps:02d}",
        "export_time": datetime.now().isoformat()
    }

    # 生成智能体数据
    agents = []
    names = ["Alice", "Bob", "Charlie", "David", "Emma", "Frank", "Grace", "Henry",
             "Ivy", "Jack", "Kate", "Leo", "Mary", "Nathan", "Olivia", "Peter",
             "Quinn", "Rachel", "Sam", "Tina", "Uma", "Victor", "Wendy", "Xander",
             "Yara", "Zack", "Amy", "Ben", "Cathy", "Dan"]
    cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia"]
    jobs = ["Engineer", "Teacher", "Doctor", "Artist", "Lawyer", "Accountant"]

    for i in range(num_agents):
        agent = {
            "id": str(i),
            "name": names[i] if i < len(names) else f"Agent_{i}",
            "age": random.randint(25, 60),
            "city": random.choice(cities),
            "job": random.choice(jobs),
            "skill": round(random.uniform(8, 15), 2),
            "timeseries": []
        }

        # 生成时间序列数据
        wealth = random.uniform(3000, 10000)
        for t in range(num_timesteps):
            # 模拟财富波动
            income = random.uniform(2000, 4000) if random.random() > 0.1 else 0
            consumption = random.uniform(1500, 2500) if wealth > 1000 else random.uniform(500, 1000)

            wealth = wealth + income - consumption + random.uniform(-200, 300)
            wealth = max(0, wealth)  # 确保不为负

            employed = income > 0
            work_action = 1 if employed else 0

            ts_data = {
                "timestep": t,
                "wealth": round(wealth, 2),
                "income": round(income, 2),
                "consumption": round(consumption, 2),
                "employed": employed,
                "work_action": work_action,
                "consumption_action": round(consumption / (wealth + income + 1), 2),
                "skill": round(agent["skill"] + random.uniform(-0.2, 0.2), 2)
            }

            agent["timeseries"].append(ts_data)

        agents.append(agent)

    # 生成环境数据
    environment = {"timeseries": []}
    base_price = 1.0
    base_interest_rate = 0.05

    for t in range(num_timesteps):
        # 模拟价格波动(通胀/通缩)
        price_change = random.uniform(-0.02, 0.04)
        base_price *= (1 + price_change)

        # 计算平均工资
        avg_wage = sum(agent["timeseries"][t]["income"] for agent in agents) / num_agents

        # 模拟税收
        tax_revenue = sum(agent["timeseries"][t]["income"] * 0.15 for agent in agents if agent["timeseries"][t]["income"] > 0)

        ts_data = {
            "timestep": t,
            "price": round(base_price, 4),
            "interest_rate": round(base_interest_rate + random.uniform(-0.01, 0.01), 4),
            "avg_wage": round(avg_wage, 2),
            "tax_revenue": round(tax_revenue, 2)
        }

        environment["timeseries"].append(ts_data)

    # 组合数据
    full_data = {
        "metadata": metadata,
        "agents": agents,
        "environment": environment
    }

    # 使用metrics.py中的函数计算指标（包含CPI）
    metrics = calculate_all_metrics(full_data)
    full_data["metrics"] = metrics

    # 计算平均指标
    monthly_metrics = metrics["monthly"]
    avg_metrics = calculate_average_metrics(monthly_metrics)

    full_data["metadata"]["avg_unemployment_rate"] = round(avg_metrics["avg_unemployment_rate"], 2)
    full_data["metadata"]["avg_inflation_rate"] = round(avg_metrics["avg_inflation_rate"], 2)
    full_data["metadata"]["avg_gdp_growth_rate"] = round(avg_metrics["avg_gdp_growth_rate"], 2)
    full_data["metadata"]["avg_cpi"] = round(avg_metrics["avg_cpi"], 2)
    full_data["metadata"]["avg_cpi_growth_rate"] = round(avg_metrics["avg_cpi_growth_rate"], 2)

    logger.info("Mock data generation completed")

    return full_data


if __name__ == "__main__":
    # 生成模拟数据
    data = generate_mock_simulation_data(num_agents=30, num_timesteps=12)

    # 保存到文件
    exports_dir = os.path.join(os.path.dirname(__file__), 'exports')
    os.makedirs(exports_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(exports_dir, f"simulation_data_{timestamp}.json")

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    logger.info(f"Mock data saved to: {output_path}")
    print(f"✅ Mock data generated successfully!")
    print(f"📁 File: {output_path}")
    print(f"📊 Agents: {data['metadata']['num_agents']}, Timesteps: {data['metadata']['num_timesteps']}")
