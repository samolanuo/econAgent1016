"""
宏观经济指标计算模块

提供失业率、通胀率、GDP增长率等宏观经济指标的计算函数。

ADDED: 2025-10-28 - 宏观经济指标计算功能

Usage:
    from econagent_simulation.data.metrics import calculate_unemployment_rate

    unemployment_rate = calculate_unemployment_rate(agent_data, timestep=5)

Author: Claude Code
Created: 2025-10-28
"""

from typing import List, Dict, Any
import numpy as np
from econagent_simulation.utils.logging import get_logger

logger = get_logger(__name__, 'metrics.log')


def calculate_unemployment_rate(agents_data: List[Dict], timestep: int) -> float:
    """
    计算指定时间步的失业率

    失业率 = (失业智能体数量 / 总智能体数量) × 100%
    失业定义: work_action == 0 或 employed == False

    Args:
        agents_data: 智能体数据列表
        timestep: 时间步索引(0-based)

    Returns:
        float: 失业率百分比(0-100)

    Example:
        >>> agents = [{"timeseries": [{"timestep": 0, "work_action": 1}, ...]}, ...]
        >>> rate = calculate_unemployment_rate(agents, 0)
        >>> print(f"Unemployment rate: {rate:.2f}%")
    """
    if not agents_data:
        logger.warning("No agent data provided for unemployment rate calculation")
        return 0.0

    unemployed_count = 0
    total_count = len(agents_data)

    for agent in agents_data:
        timeseries = agent.get('timeseries', [])
        if timestep < len(timeseries):
            ts_data = timeseries[timestep]
            # 检查work_action或employed字段
            work_action = ts_data.get('work_action', 1)
            employed = ts_data.get('employed', True)

            if work_action == 0 or not employed:
                unemployed_count += 1

    unemployment_rate = (unemployed_count / total_count) * 100 if total_count > 0 else 0.0

    logger.debug(f"Timestep {timestep}: {unemployed_count}/{total_count} unemployed, "
                 f"rate={unemployment_rate:.2f}%")

    return unemployment_rate


def calculate_inflation_rate(price_series: List[float], timestep: int) -> float:
    """
    计算指定时间步的通胀率

    通胀率 = ((当月价格 - 上月价格) / 上月价格) × 100%
    首月(timestep=0)通胀率返回0.0

    Args:
        price_series: 价格时间序列列表
        timestep: 时间步索引(0-based)

    Returns:
        float: 通胀率百分比(-100 到 +∞)

    Example:
        >>> prices = [1.0, 1.02, 1.05, 1.03]
        >>> rate = calculate_inflation_rate(prices, 2)
        >>> print(f"Inflation rate: {rate:.2f}%")
    """
    if timestep == 0:
        logger.debug(f"Timestep {timestep}: First month, inflation rate = 0.0%")
        return 0.0

    if timestep >= len(price_series) or timestep < 1:
        logger.warning(f"Invalid timestep {timestep} for price series length {len(price_series)}")
        return 0.0

    current_price = price_series[timestep]
    previous_price = price_series[timestep - 1]

    if previous_price == 0:
        logger.warning(f"Previous price is 0 at timestep {timestep-1}, cannot calculate inflation")
        return 0.0

    inflation_rate = ((current_price - previous_price) / previous_price) * 100

    logger.debug(f"Timestep {timestep}: Price {previous_price:.4f} → {current_price:.4f}, "
                 f"inflation={inflation_rate:.2f}%")

    return inflation_rate


def calculate_gdp_growth_rate(agents_data: List[Dict], timestep: int) -> float:
    """
    计算指定时间步的GDP增长率(代理指标)

    GDP增长率 = ((当月总收入 - 上月总收入) / 上月总收入) × 100%
    总收入 = sum(所有智能体的月收入)
    首月(timestep=0)增长率返回0.0

    Args:
        agents_data: 智能体数据列表
        timestep: 时间步索引(0-based)

    Returns:
        float: GDP增长率百分比(-100 到 +∞)

    Example:
        >>> agents = [{"timeseries": [{"timestep": 0, "income": 3000}, ...]}, ...]
        >>> rate = calculate_gdp_growth_rate(agents, 1)
        >>> print(f"GDP growth rate: {rate:.2f}%")
    """
    if timestep == 0:
        logger.debug(f"Timestep {timestep}: First month, GDP growth rate = 0.0%")
        return 0.0

    if not agents_data:
        logger.warning("No agent data provided for GDP growth rate calculation")
        return 0.0

    # 计算当月总收入
    current_total_income = 0.0
    previous_total_income = 0.0

    for agent in agents_data:
        timeseries = agent.get('timeseries', [])

        if timestep < len(timeseries):
            current_total_income += timeseries[timestep].get('income', 0.0)

        if timestep - 1 < len(timeseries):
            previous_total_income += timeseries[timestep - 1].get('income', 0.0)

    if previous_total_income == 0:
        logger.warning(f"Previous total income is 0 at timestep {timestep-1}, "
                       f"cannot calculate GDP growth")
        return 0.0

    gdp_growth_rate = ((current_total_income - previous_total_income) /
                       previous_total_income) * 100

    logger.debug(f"Timestep {timestep}: Total income ${previous_total_income:.2f} → "
                 f"${current_total_income:.2f}, GDP growth={gdp_growth_rate:.2f}%")

    return gdp_growth_rate


def calculate_cpi(price_series: List[float], timestep: int, base_index: float = 100.0) -> float:
    """
    计算指定时间步的消费者价格指数(CPI)

    CPI以第一个月为基期(base_index=100),通过价格变化计算每月的CPI
    CPI_t = base_index × (Price_t / Price_0)

    Args:
        price_series: 价格时间序列列表
        timestep: 时间步索引(0-based)
        base_index: 基期指数值,默认为100.0

    Returns:
        float: CPI指数值

    Example:
        >>> prices = [1.0, 1.02, 1.05, 1.03]
        >>> cpi = calculate_cpi(prices, 2)
        >>> print(f"CPI: {cpi:.2f}")
    """
    if timestep >= len(price_series) or timestep < 0:
        logger.warning(f"Invalid timestep {timestep} for price series length {len(price_series)}")
        return base_index

    if len(price_series) == 0:
        logger.warning("Empty price series for CPI calculation")
        return base_index

    base_price = price_series[0]
    current_price = price_series[timestep]

    if base_price == 0:
        logger.warning("Base price is 0, cannot calculate CPI")
        return base_index

    cpi = base_index * (current_price / base_price)

    logger.debug(f"Timestep {timestep}: Base price={base_price:.4f}, "
                 f"Current price={current_price:.4f}, CPI={cpi:.2f}")

    return cpi


def calculate_cpi_growth_rate(cpi_series: List[float], timestep: int) -> float:
    """
    计算CPI的环比增长率

    CPI增长率 = (本期CPI - 上期CPI) / 上期CPI × 100%
    首月(timestep=0)增长率返回0.0

    Args:
        cpi_series: CPI时间序列列表
        timestep: 时间步索引(0-based)

    Returns:
        float: CPI增长率百分比

    Example:
        >>> cpi_values = [100.0, 102.0, 105.0, 103.0]
        >>> growth = calculate_cpi_growth_rate(cpi_values, 2)
        >>> print(f"CPI growth rate: {growth:.2f}%")
    """
    if timestep == 0:
        logger.debug(f"Timestep {timestep}: First month, CPI growth rate = 0.0%")
        return 0.0

    if timestep >= len(cpi_series) or timestep < 1:
        logger.warning(f"Invalid timestep {timestep} for CPI series length {len(cpi_series)}")
        return 0.0

    current_cpi = cpi_series[timestep]
    previous_cpi = cpi_series[timestep - 1]

    if previous_cpi == 0:
        logger.warning(f"Previous CPI is 0 at timestep {timestep-1}, cannot calculate growth rate")
        return 0.0

    growth_rate = ((current_cpi - previous_cpi) / previous_cpi) * 100

    logger.debug(f"Timestep {timestep}: CPI {previous_cpi:.2f} → {current_cpi:.2f}, "
                 f"growth={growth_rate:.2f}%")

    return growth_rate


def calculate_gini_coefficient(agents_data: List[Dict], timestep: int) -> float:
    """
    计算指定时间步的基尼系数

    基尼系数用于衡量财富分配的不平等程度
    基尼系数 = 0 表示完全平等，= 1 表示完全不平等
    通常基尼系数在0.3-0.4之间被认为是合理的

    Args:
        agents_data: 智能体数据列表
        timestep: 时间步索引(0-based)

    Returns:
        float: 基尼系数 (0-1之间)

    Example:
        >>> agents = [{"timeseries": [{"timestep": 0, "wealth": 5000}, ...]}, ...]
        >>> gini = calculate_gini_coefficient(agents, 0)
        >>> print(f"Gini coefficient: {gini:.4f}")
    """
    if not agents_data:
        logger.warning("No agent data provided for Gini coefficient calculation")
        return 0.0

    # 提取所有智能体在指定时间步的财富
    wealth_values = []
    for agent in agents_data:
        timeseries = agent.get('timeseries', [])
        if timestep < len(timeseries):
            wealth = timeseries[timestep].get('wealth', 0.0)
            wealth_values.append(wealth)

    if not wealth_values:
        logger.warning(f"No wealth data found at timestep {timestep}")
        return 0.0

    # 将财富值排序
    wealth_values = sorted(wealth_values)
    n = len(wealth_values)

    # 计算基尼系数
    # 使用公式: G = (2 * sum(i * x_i)) / (n * sum(x_i)) - (n + 1) / n
    # 其中 x_i 是排序后的财富值，i 是索引（从1开始）
    cumulative_wealth = sum((i + 1) * wealth for i, wealth in enumerate(wealth_values))
    total_wealth = sum(wealth_values)

    if total_wealth == 0:
        logger.warning(f"Total wealth is 0 at timestep {timestep}, cannot calculate Gini")
        return 0.0

    gini = (2 * cumulative_wealth) / (n * total_wealth) - (n + 1) / n

    logger.debug(f"Timestep {timestep}: Gini coefficient={gini:.4f}")

    return gini


def calculate_all_metrics(data: Dict[str, Any]) -> Dict[str, List[Dict]]:
    """
    计算所有时间步的宏观经济指标

    Args:
        data: 包含agents和environment数据的字典

    Returns:
        dict: 包含monthly metrics的字典,格式为:
            {
                "monthly": [
                    {
                        "timestep": 0,
                        "unemployment_rate": 10.0,
                        "inflation_rate": 0.0,
                        "gdp_growth_rate": 0.0,
                        "cpi": 100.0,
                        "cpi_growth_rate": 0.0
                    },
                    ...
                ]
            }

    Example:
        >>> data = {"agents": [...], "environment": {"timeseries": [...]}}
        >>> metrics = calculate_all_metrics(data)
        >>> print(metrics["monthly"][0])
    """
    logger.info("Starting calculation of all macroeconomic metrics")

    agents_data = data.get('agents', [])
    env_timeseries = data.get('environment', {}).get('timeseries', [])

    if not agents_data or not env_timeseries:
        logger.error("Missing agents or environment data")
        return {"monthly": []}

    # 提取价格序列
    price_series = [ts.get('price', 1.0) for ts in env_timeseries]
    num_timesteps = len(env_timeseries)

    # 首先计算所有月份的CPI
    cpi_series = [calculate_cpi(price_series, t) for t in range(num_timesteps)]

    monthly_metrics = []

    for timestep in range(num_timesteps):
        metrics_data = {
            "timestep": timestep,
            "unemployment_rate": calculate_unemployment_rate(agents_data, timestep),
            "inflation_rate": calculate_inflation_rate(price_series, timestep),
            "gdp_growth_rate": calculate_gdp_growth_rate(agents_data, timestep),
            "cpi": cpi_series[timestep],
            "cpi_growth_rate": calculate_cpi_growth_rate(cpi_series, timestep),
            "gini_coefficient": calculate_gini_coefficient(agents_data, timestep)
        }
        monthly_metrics.append(metrics_data)

        logger.info(f"Timestep {timestep}: Unemployment={metrics_data['unemployment_rate']:.2f}%, "
                    f"Inflation={metrics_data['inflation_rate']:.2f}%, "
                    f"GDP Growth={metrics_data['gdp_growth_rate']:.2f}%, "
                    f"CPI={metrics_data['cpi']:.2f}, "
                    f"CPI Growth={metrics_data['cpi_growth_rate']:.2f}%, "
                    f"Gini={metrics_data['gini_coefficient']:.4f}")

    logger.info(f"Completed calculation for {num_timesteps} timesteps")

    return {"monthly": monthly_metrics}


def calculate_average_metrics(monthly_metrics: List[Dict]) -> Dict[str, float]:
    """
    计算指标的平均值

    Args:
        monthly_metrics: 月度指标列表

    Returns:
        dict: 包含平均指标的字典

    Example:
        >>> monthly = [{"unemployment_rate": 10.0, "inflation_rate": 2.0}, ...]
        >>> averages = calculate_average_metrics(monthly)
        >>> print(f"Average unemployment: {averages['avg_unemployment_rate']:.2f}%")
    """
    if not monthly_metrics:
        return {
            "avg_unemployment_rate": 0.0,
            "avg_inflation_rate": 0.0,
            "avg_gdp_growth_rate": 0.0,
            "avg_cpi": 100.0,
            "avg_cpi_growth_rate": 0.0
        }

    unemployment_rates = [m['unemployment_rate'] for m in monthly_metrics]
    inflation_rates = [m['inflation_rate'] for m in monthly_metrics]
    gdp_growth_rates = [m['gdp_growth_rate'] for m in monthly_metrics]
    cpi_values = [m.get('cpi', 100.0) for m in monthly_metrics]
    cpi_growth_rates = [m.get('cpi_growth_rate', 0.0) for m in monthly_metrics]

    return {
        "avg_unemployment_rate": float(np.mean(unemployment_rates)),
        "avg_inflation_rate": float(np.mean(inflation_rates)),
        "avg_gdp_growth_rate": float(np.mean(gdp_growth_rates)),
        "avg_cpi": float(np.mean(cpi_values)),
        "avg_cpi_growth_rate": float(np.mean(cpi_growth_rates))
    }
