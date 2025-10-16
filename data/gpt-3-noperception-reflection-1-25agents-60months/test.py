# ===============================================================
# analyze_dense_log_final.py
# EconAgent 仿真结果自动分析（终极稳定版）
# 兼容 dense_log.pkl 的 dict / list / list+list / dict+list 结构
# 输出 GDP、通胀、失业率、财富分布，可视化与统计汇总
# ===============================================================

import pickle
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from simulate_utils import get_completion, prettify_document

# ---------- 1️⃣ 修改路径 ----------
dense_log_path = "dense_log.pkl"

# ---------- 2️⃣ 加载数据 ----------
print(f"📂 正在加载 {dense_log_path} ...")
with open(dense_log_path, "rb") as f:
    log = pickle.load(f)

print("✅ 加载成功！包含字段：", list(log.keys()))

world = log.get("world", None)
states = log.get("states", None)
actions = log.get("actions", None)
tax = log.get("PeriodicTax", None)

# ---------- 3️⃣ 通用工具函数 ----------
def extract_value(obj):
    """递归提取数值（支持 dict/list/标量）"""
    if isinstance(obj, (int, float, np.integer, np.floating)):
        return float(obj)
    if isinstance(obj, list):
        return extract_value(obj[-1]) if obj else 0.0
    if isinstance(obj, dict):
        if "Coin" in obj:
            return extract_value(obj["Coin"])
        for v in obj.values():
            return extract_value(v)
    return 0.0

def gini(x):
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    if x.size == 0: return np.nan
    total = x.sum()
    if total <= 0: return 0.0
    x = np.sort(x)
    n = x.size
    cumx = np.cumsum(x)
    return (n + 1 - 2 * np.sum(cumx) / cumx[-1]) / n

# ---------- 4️⃣ 抽取指标函数 ----------
def get_price_series(world):
    if world is None: return np.array([])
    keys = ["price", "price_index", "price_level"]
    if isinstance(world, list) and world:
        for k in keys:
            if k in world[0]:
                return np.array([extract_value(w.get(k, 1.0)) for w in world], dtype=float)
    if isinstance(world, dict):
        for k in keys:
            if k in world:
                v = world[k]
                if isinstance(v, list):
                    return np.array([extract_value(x) for x in v], dtype=float)
                return np.array([extract_value(v)], dtype=float)
    return np.array([])

def get_gdp_series(world, states):
    if isinstance(world, list) and world:
        for k in ["output", "total_output"]:
            if k in world[0]:
                return np.array([extract_value(w[k]) for w in world], dtype=float)
    if isinstance(world, dict):
        for k in ["output", "total_output"]:
            if k in world:
                v = world[k]
                if isinstance(v, list):
                    return np.array([extract_value(x) for x in v], dtype=float)
                return np.array([extract_value(v)], dtype=float)
    # 回退：income 求和
    gdp = []
    if isinstance(states, list):
        for s_t in states:
            gdp_t = sum([extract_value(v.get("income", 0)) for v in s_t.values()])
            gdp.append(gdp_t)
    elif isinstance(states, dict):
        T = max(len(info.get("income", [])) if isinstance(info.get("income", []), list) else 0
                for info in states.values())
        for t in range(T):
            gdp_t = sum([
                extract_value(info["income"][t]) if isinstance(info.get("income"), list) and t < len(info["income"]) 
                else extract_value(info.get("income", 0))
                for info in states.values()
            ])
            gdp.append(gdp_t)
    return np.array(gdp, dtype=float)

def get_labor_series(states, actions):
    """计算失业率：从 states 或 actions 取 labor/work"""
    if states is None: return np.array([])
    labor_rate = []
    if isinstance(states, list):
        T = len(states)
        for t in range(T):
            s_t = states[t]
            a_t = actions[t] if isinstance(actions, list) and t < len(actions) else {}
            labs = []
            for aid, info in s_t.items():
                val = info.get("labor", None)
                if val is None:
                    l = None
                    if isinstance(a_t, dict):
                        if aid in a_t:
                            v = a_t[aid]
                            l = extract_value(v[0]) if isinstance(v, (list, tuple)) else extract_value(v)
                        elif "SimpleLabor" in a_t:
                            key = f"p{aid}" if not str(aid).startswith("p") else str(aid)
                            if isinstance(a_t["SimpleLabor"], dict) and key in a_t["SimpleLabor"]:
                                l = extract_value(a_t["SimpleLabor"][key])
                    if l is None: continue
                    labs.append(1 if l > 0 else 0)
                else:
                    labs.append(1 if extract_value(val) > 0 else 0)
            labor_rate.append(np.mean(labs) if labs else np.nan)
    elif isinstance(states, dict):
        T = max(len(info.get("labor", [])) if isinstance(info.get("labor", []), list) else 0
                for info in states.values())
        for t in range(T):
            labs = []
            for info in states.values():
                lv = info.get("labor", [])
                if isinstance(lv, list) and t < len(lv):
                    labs.append(1 if extract_value(lv[t]) > 0 else 0)
            labor_rate.append(np.mean(labs) if labs else np.nan)
    labor_rate = np.array(labor_rate, dtype=float)
    unemp = 1 - labor_rate
    unemp[np.isnan(unemp)] = np.nanmean(unemp)
    return unemp

def get_final_wealth(states):
    if states is None: return np.array([])
    wealths = []
    if isinstance(states, list) and states:
        s_final = states[-1]
        for info in s_final.values():
            for key in ["wealth", "inventory", "savings", "money"]:
                if key in info:
                    wealths.append(extract_value(info[key]))
                    break
            else:
                wealths.append(extract_value(info.get("Coin", 0)))
    elif isinstance(states, dict):
        for info in states.values():
            for key in ["wealth", "inventory", "savings", "money"]:
                if key in info:
                    wealths.append(extract_value(info[key]))
                    break
            else:
                wealths.append(extract_value(info.get("Coin", 0)))
    return np.array(wealths, dtype=float)

# ---------- 5️⃣ 计算各指标 ----------
print("\n🧩 自动结构识别并提取中...")
gdp = get_gdp_series(world, states)
price = get_price_series(world)
inflation = np.diff(price) / price[:-1] if price.size >= 2 else np.zeros(1)
unemployment = get_labor_series(states, actions)
final_wealth = get_final_wealth(states)

print(f"✅ 检测完成：GDP {len(gdp)}步, 通胀 {len(inflation)}步, 失业率 {len(unemployment)}步, 财富样本 {len(final_wealth)}个")

# ---------- 6️⃣ 可视化 ----------
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(gdp)
ax.set_title("GDP over Time")
ax.set_xlabel("Month")
ax.set_ylabel("GDP")
ax.grid(True)
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(inflation * 100)
ax.set_title("Inflation Rate (%)")
ax.set_xlabel("Month")
ax.set_ylabel("Inflation (%)")
ax.grid(True)
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(unemployment * 100)
ax.set_title("Unemployment Rate (%)")
ax.set_xlabel("Month")
ax.set_ylabel("Unemployment (%)")
ax.grid(True)
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(final_wealth, bins=20, edgecolor="black")
ax.set_title("Wealth Distribution (Final Month)")
ax.set_xlabel("Wealth")
ax.set_ylabel("Number of Agents")
ax.grid(True)
plt.close(fig)

# ---------- 7️⃣ 汇总输出 ----------
print("\n============== 宏观经济指标汇总 ==============")
print(f"平均 GDP: {np.nanmean(gdp):.2f}")
print(f"平均 通胀率: {np.nanmean(inflation)*100:.2f}%")
print(f"平均 失业率: {np.nanmean(unemployment)*100:.2f}%")
print(f"最终 财富基尼系数: {gini(final_wealth):.3f}")
print("=============================================")

# ---------- 8️⃣ 调用 QwQ API 生成文字分析 ----------
dialog = [
    {"role": "system", "content": "You are an economics analyst summarizing simulation results."},
    {"role": "user", "content": (
        "请根据以下数据提供简洁的观察："
        f"平均GDP约为{np.nanmean(gdp):.2f}；"
        f"平均通胀率约为{np.nanmean(inflation)*100:.2f}%；"
        f"平均失业率约为{np.nanmean(unemployment)*100:.2f}%；"
        f"最终财富基尼系数约为{gini(final_wealth):.3f}。"
        "结合这些指标描述经济总体状况，并给出一条建议。"
    )}
]
summary, cost = get_completion(dialog, temperature=0.2, max_tokens=200)
if summary:
    if "</think>" in summary:
        summary = summary.split("</think>", 1)[1]
    summary = summary.replace("<think>", "").strip()
summary = prettify_document(summary) if summary else "QwQ 模型未返回内容。"
print("\n============== QwQ 模型分析 ==============")
print(summary)
print(f"(估算调用成本: ${cost:.4f})")
print("=============================================")
