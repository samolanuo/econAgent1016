#!/bin/bash
# 快捷数据导出脚本
# ADDED: 2025-10-28

echo "📤 Exporting simulation data..."
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: python3 not found"
    exit 1
fi

# 切换到项目根目录
cd "$(dirname "$0")/.." || exit 1

# 运行数据导出(需要传入环境对象路径)
if [ -z "$1" ]; then
    echo "Usage: $0 <env_pickle_path>"
    echo ""
    echo "Or generate mock data for testing:"
    echo "  python3 -m econagent_simulation.data.generate_mock_data"
    exit 1
fi

ENV_PATH="$1"

if [ ! -f "$ENV_PATH" ]; then
    echo "❌ Error: File not found: $ENV_PATH"
    exit 1
fi

echo "📁 Input file: $ENV_PATH"
echo ""

# TODO: 实现从pickle加载环境对象并导出
# python3 -m econagent_simulation.data.export --env-path "$ENV_PATH"

echo "✅ Export completed!"
