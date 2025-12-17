"""
Decision Trace System Integration Test

测试决策追踪系统的完整功能
"""

import requests
import json
from typing import Dict, Any


def test_api_health():
    """测试API健康状态"""
    print("=" * 80)
    print("1. 测试API健康状态")
    print("=" * 80)

    try:
        response = requests.get("http://localhost:5002/api/health")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        assert response.status_code == 200
        print("✅ API健康检查通过")
    except Exception as e:
        print(f"❌ API健康检查失败: {e}")
        return False

    return True


def test_get_decision_trace():
    """测试获取单个决策追踪"""
    print("\n" + "=" * 80)
    print("2. 测试获取单个决策追踪")
    print("=" * 80)

    try:
        agent_id = "0"
        step = 5

        response = requests.get(
            f"http://localhost:5002/api/agent/{agent_id}/decision-trace/{step}"
        )
        print(f"状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()

            # 检查关键字段
            assert "agent_id" in data
            assert "timestep" in data
            assert "decision_trace" in data
            assert "event_type" in data
            assert "decision_style" in data
            assert "stress_index" in data

            print(f"Agent ID: {data['agent_id']}")
            print(f"Timestep: {data['timestep']}")
            print(f"Event Type: {data['event_type']}")
            print(f"Decision Style: {data['decision_style']}")
            print(f"Stress Index: {data['stress_index']['value']}")

            # 检查决策追踪结构
            dt = data['decision_trace']
            assert "perception" in dt
            assert "analysis" in dt
            assert "pre_decision_reasoning" in dt
            assert "action" in dt

            print("✅ 决策追踪数据结构完整")
            return True
        else:
            print(f"❌ API返回错误: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def test_get_timeline():
    """测试获取时间线"""
    print("\n" + "=" * 80)
    print("3. 测试获取决策追踪时间线")
    print("=" * 80)

    try:
        agent_id = "0"

        response = requests.get(
            f"http://localhost:5002/api/agent/{agent_id}/decision-trace/timeline"
        )
        print(f"状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()

            assert "agent_id" in data
            assert "total_steps" in data
            assert "timeline" in data

            print(f"Agent ID: {data['agent_id']}")
            print(f"Total Steps: {data['total_steps']}")
            print(f"Start Step: {data['start_step']}")
            print(f"End Step: {data['end_step']}")

            # 检查时间线数据
            timeline = data['timeline']
            if len(timeline) > 0:
                first_trace = timeline[0]
                print(f"第一个追踪的时间步: {first_trace['timestep']}")
                print(f"第一个追踪的事件类型: {first_trace['event_type']}")

            print("✅ 时间线数据正确")
            return True
        else:
            print(f"❌ API返回错误: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def test_compare_traces():
    """测试对比两个时间步的追踪"""
    print("\n" + "=" * 80)
    print("4. 测试对比决策追踪")
    print("=" * 80)

    try:
        agent_id = "0"
        step1 = 3
        step2 = 7

        response = requests.get(
            f"http://localhost:5002/api/agent/{agent_id}/decision-trace/compare",
            params={"step1": step1, "step2": step2}
        )
        print(f"状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()

            assert "agent_id" in data
            assert "step1" in data
            assert "step2" in data
            assert "changes" in data

            changes = data['changes']
            print(f"事件变化: {changes['event_change']['from']} -> {changes['event_change']['to']}")
            print(f"压力变化: {changes['stress_change']['delta']:.3f}")
            print(f"风格变化: {changes['style_change']['changed']}")

            print("✅ 对比功能正常")
            return True
        else:
            print(f"❌ API返回错误: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def test_event_traces():
    """测试获取特定事件的追踪"""
    print("\n" + "=" * 80)
    print("5. 测试获取特定事件的决策追踪")
    print("=" * 80)

    try:
        agent_id = "0"
        event_type = "normal"

        response = requests.get(
            f"http://localhost:5002/api/agent/{agent_id}/events/{event_type}/decision-trace"
        )
        print(f"状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()

            assert "agent_id" in data
            assert "event_type" in data
            assert "count" in data
            assert "traces" in data

            print(f"Agent ID: {data['agent_id']}")
            print(f"Event Type: {data['event_type']}")
            print(f"Event Description: {data.get('event_description', 'N/A')}")
            print(f"Count: {data['count']}")
            print(f"Timesteps: {data.get('timesteps', [])[:5]}...")  # 只显示前5个

            print("✅ 事件追踪功能正常")
            return True
        else:
            print(f"❌ API返回错误: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def test_decision_trace_quality():
    """测试决策追踪数据质量"""
    print("\n" + "=" * 80)
    print("6. 测试决策追踪数据质量")
    print("=" * 80)

    try:
        agent_id = "0"
        step = 5

        response = requests.get(
            f"http://localhost:5002/api/agent/{agent_id}/decision-trace/{step}"
        )

        if response.status_code == 200:
            data = response.json()
            dt = data['decision_trace']

            # 检查感知阶段数据完整性
            perception = dt['perception']
            assert 'self_state' in perception
            assert 'environment' in perception
            assert 'wealth' in perception['self_state']
            assert 'income' in perception['self_state']
            print("✅ 感知阶段数据完整")

            # 检查分析阶段数据完整性
            analysis = dt['analysis']
            assert 'factors' in analysis
            assert len(analysis['factors']) > 0
            assert 'overall_assessment' in analysis
            print("✅ 分析阶段数据完整")

            # 检查推理阶段数据完整性
            reasoning = dt['pre_decision_reasoning']
            assert 'labor_decision' in reasoning
            assert 'consumption_decision' in reasoning
            assert 'calculation' in reasoning['labor_decision']
            print("✅ 推理阶段数据完整")

            # 检查决策阶段数据完整性
            action = dt['action']
            assert 'labor' in action
            assert 'consumption' in action
            assert 'decision_summary' in action
            print("✅ 决策阶段数据完整")

            # 检查数值合理性
            labor = action['labor']
            assert 0 <= labor <= 168, f"劳动时间不合理: {labor}"
            consumption = action['consumption']
            assert consumption >= 0, f"消费不能为负: {consumption}"
            print("✅ 数值范围合理")

            print("✅ 决策追踪数据质量检查通过")
            return True
        else:
            print(f"❌ API返回错误: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("\n" + "🚀" * 40)
    print("Decision Trace System Integration Test")
    print("决策追踪系统集成测试")
    print("🚀" * 40 + "\n")

    tests = [
        ("API健康检查", test_api_health),
        ("获取单个决策追踪", test_get_decision_trace),
        ("获取时间线", test_get_timeline),
        ("对比决策追踪", test_compare_traces),
        ("获取事件追踪", test_event_traces),
        ("数据质量检查", test_decision_trace_quality),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} 测试异常: {e}")
            results.append((name, False))

    # 打印汇总
    print("\n" + "=" * 80)
    print("测试结果汇总")
    print("=" * 80)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} - {name}")

    print("=" * 80)
    print(f"总计: {passed}/{total} 测试通过")

    if passed == total:
        print("🎉 所有测试通过！决策追踪系统已成功实现！")
    else:
        print(f"⚠️ 有 {total - passed} 个测试失败")

    return passed == total


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
