#!/bin/bash
# 启动Flask后端服务
# ADDED: 2025-10-28

echo "🚀 Starting EconAgent Visualization API Backend..."
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: python3 not found"
    exit 1
fi

# 检查依赖
echo "📦 Checking dependencies..."
python3 -c "import flask" 2>/dev/null || { echo "❌ Flask not installed. Run: pip install -r requirements_visualization.txt"; exit 1; }
python3 -c "import flask_cors" 2>/dev/null || { echo "❌ Flask-CORS not installed. Run: pip install -r requirements_visualization.txt"; exit 1; }

# 切换到项目根目录
cd "$(dirname "$0")/.." || exit 1

# 启动Flask应用
echo "✅ Starting Flask server on http://localhost:5000"
echo ""
python3 -m econagent_simulation.visualization.backend.app
