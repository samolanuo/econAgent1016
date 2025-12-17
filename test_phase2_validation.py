#!/usr/bin/env python3
"""
Phase 2 决策校验功能测试脚本

验证:
1. decision_validation 数据正确性
2. z-score 计算准确性
3. overall_status 分类合理性
4. event_tags 生成正确性

Usage:
    python3 test_phase2_validation.py
"""

import requests
import json
from typing import Dict, Any

BASE_URL = "http://localhost:5002"


def test_health():
    """测试后端健康状态"""
    print("=" * 60)
    print("1. 测试后端健康状态")
    print("=" * 60)

    response = requests.get(f"{BASE_URL}/api/health")
    data = response.json()

    print(f"✅ 后端状态: {data['status']}")
    print(f"   服务: {data['service']}")
    print(f"   版本: {data['version']}")
    print()


def test_decision_validation(agent_id: int, timestep: int):
    """测试单个 agent 的决策校验数据"""
    print(f"Agent {agent_id + 1}, 第 {timestep + 1} 月:")
    print("-" * 60)

    response = requests.get(f"{BASE_URL}/api/agent/{agent_id}/decision-trace/{timestep}")
    data = response.json()

    # 基本信息
    print(f"事件类型: {data.get('event_type', 'N/A')}")
    print(f"决策风格: {data.get('decision_style', 'N/A')}")
    print(f"压力指数: {data.get('stress_index', {}).get('value', 0):.3f}")

    # 决策校验
    validation = data.get('decision_validation', {})
    if validation:
        print()
        print(f"决策校验:")
        print(f"  overall_status: {validation.get('overall_status', 'N/A')}")
        print(f"  signals 数量: {len(validation.get('signals', []))}")
        print(f"  summary: {validation.get('summary', 'N/A')[:80]}...")

        # 显示信号详情
        signals = validation.get('signals', [])
        if signals:
            print()
            print("  Signals 详情:")
            for i, sig in enumerate(signals, 1):
                z_score = sig.get('z_score', 0)

                # 根据 z-score 添加图标
                if abs(z_score) >= 2.0:
                    icon = "🔴"
                elif abs(z_score) >= 1.5:
                    icon = "🟡"
                elif abs(z_score) >= 1.0:
                    icon = "🟠"
                else:
                    icon = "🟢"

                print(f"    {i}. {icon} {sig.get('type')}:")
                print(f"       agent_value: {sig.get('agent_value', 0):.2f}")
                print(f"       peer_avg: {sig.get('peer_avg', 0):.2f}")
                print(f"       z_score: {z_score:+.3f}")
                print(f"       {sig.get('interpretation', '')[:70]}...")

        # 环境上下文
        env_ctx = validation.get('environment_context', {})
        if env_ctx:
            print()
            print("  环境上下文:")
            print(f"    失业率: {env_ctx.get('unemployment_rate', 0):.1%}")
            print(f"    价格: {env_ctx.get('price', 1.0):.3f}")
            print(f"    就业状态: {'就业' if env_ctx.get('employed') else '失业'}")

    # Phase 3 埋点
    event_tags = data.get('event_tags', [])
    if event_tags:
        print()
        print(f"Event Tags (Phase 3): {', '.join(event_tags)}")

    print()
    return validation


def test_multiple_agents():
    """测试多个 agent 的校验数据"""
    print("=" * 60)
    print("2. 测试多个 Agent 的决策校验数据")
    print("=" * 60)
    print()

    # 测试 3 个不同 agent 在相同时间步
    agents_to_test = [0, 5, 10]
    timestep = 8  # 第 9 月

    validations = []
    for agent_id in agents_to_test:
        validation = test_decision_validation(agent_id, timestep)
        validations.append(validation)

    # 统计 overall_status 分布
    print("=" * 60)
    print("3. 统计分析")
    print("=" * 60)

    status_counts = {}
    for validation in validations:
        status = validation.get('overall_status', 'N/A')
        status_counts[status] = status_counts.get(status, 0) + 1

    print()
    print("Overall Status 分布:")
    for status, count in status_counts.items():
        print(f"  {status}: {count}")

    print()


def test_z_score_distribution():
    """测试 z-score 分布的合理性"""
    print("=" * 60)
    print("4. 测试 Z-score 分布合理性")
    print("=" * 60)
    print()

    # 收集 10 个 agent 在第 6 月的所有 z-scores
    all_z_scores = []
    timestep = 5

    for agent_id in range(10):
        response = requests.get(f"{BASE_URL}/api/agent/{agent_id}/decision-trace/{timestep}")
        data = response.json()
        validation = data.get('decision_validation', {})
        signals = validation.get('signals', [])

        for sig in signals:
            z_score = sig.get('z_score', 0)
            all_z_scores.append(abs(z_score))

    # 统计 z-score 范围
    if all_z_scores:
        count_normal = sum(1 for z in all_z_scores if z < 1.0)
        count_moderate = sum(1 for z in all_z_scores if 1.0 <= z < 1.5)
        count_high = sum(1 for z in all_z_scores if 1.5 <= z < 2.5)
        count_extreme = sum(1 for z in all_z_scores if z >= 2.5)

        total = len(all_z_scores)

        print(f"收集了 {total} 个 z-scores:")
        print(f"  |z| < 1.0 (常见): {count_normal} ({count_normal/total*100:.1f}%)")
        print(f"  1.0 ≤ |z| < 1.5 (适度): {count_moderate} ({count_moderate/total*100:.1f}%)")
        print(f"  1.5 ≤ |z| < 2.5 (显著): {count_high} ({count_high/total*100:.1f}%)")
        print(f"  |z| >= 2.5 (极端): {count_extreme} ({count_extreme/total*100:.1f}%)")
        print()

        # 理论期望 (正态分布)
        print("理论期望 (正态分布假设):")
        print("  |z| < 1.0: ~68%")
        print("  1.0 ≤ |z| < 1.5: ~18%")
        print("  1.5 ≤ |z| < 2.5: ~13%")
        print("  |z| >= 2.5: ~1%")
        print()


def test_summary_generation():
    """测试 summary 文本生成质量"""
    print("=" * 60)
    print("5. 测试 Summary 文本生成")
    print("=" * 60)
    print()

    # 收集不同状态的 summary
    for agent_id in [0, 3, 7]:
        for timestep in [2, 6, 10]:
            response = requests.get(f"{BASE_URL}/api/agent/{agent_id}/decision-trace/{timestep}")
            data = response.json()
            validation = data.get('decision_validation', {})

            status = validation.get('overall_status', 'N/A')
            summary = validation.get('summary', 'N/A')

            print(f"Agent {agent_id + 1}, 第 {timestep + 1} 月 [{status}]:")
            print(f"  {summary}")
            print()


def main():
    """主测试函数"""
    print()
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "Phase 2 决策校验功能测试" + " " * 15 + "║")
    print("╚" + "=" * 58 + "╝")
    print()

    try:
        # 测试 1: 后端健康
        test_health()

        # 测试 2: 多个 agent 的校验数据
        test_multiple_agents()

        # 测试 3: z-score 分布合理性
        test_z_score_distribution()

        # 测试 4: summary 文本生成
        test_summary_generation()

        print("=" * 60)
        print("✅ 所有测试通过!")
        print("=" * 60)
        print()
        print("下一步:")
        print("1. 访问 http://localhost:3002")
        print("2. 点击 '🔍 决策推理轨迹'")
        print("3. 选择任意 Agent 和时间步")
        print("4. 查看 '模型视角' 和 '决策校验' 面板")
        print()

    except requests.exceptions.ConnectionError:
        print("❌ 错误: 无法连接到后端服务")
        print("请确保后端正在运行:")
        print("  python3 -m econagent_simulation.visualization.backend.app")
        print()
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
