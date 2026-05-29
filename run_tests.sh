#!/bin/bash
# 接口自动化测试运行脚本

set -e

PROJECT_DIR="/Users/hailin/projects/hailin-project"
cd "$PROJECT_DIR"

echo "========================================="
echo "  接口自动化测试框架"
echo "========================================="
echo ""

# 检查依赖
echo "📦 检查依赖..."
if ! python -c "import pytest" 2>/dev/null; then
    echo "⚠️  pytest 未安装，正在安装依赖..."
    pip install -r requirements.txt
fi
echo "✅ 依赖检查完成"
echo ""

# 创建报告目录
mkdir -p tests/reports

# 运行测试
echo "🚀 运行测试..."
pytest -v

echo ""
echo "========================================="
echo "✅ 测试完成！"
echo "========================================="
echo ""
echo "📊 报告位置："
echo "   HTML: tests/reports/report.html"
echo "   JSON: tests/reports/report.json"
echo ""

# 提交到 QHub
if [ -f "tests/utils/qhub_reporter.py" ]; then
    echo "📤 提交到 QHub..."
    python -c "
import yaml
from pathlib import Path
from tests.utils.qhub_reporter import QHubReporter

config_path = Path('$PROJECT_DIR/tests/config/config.yaml')
with open(config_path) as f:
    config = yaml.safe_load(f)

reporter = QHubReporter(config)
reporter.submit_from_json_report('$PROJECT_DIR/tests/reports/report.json')
"
    echo "✅ QHub 提交完成"
fi

echo ""
echo "💡 查看报告: open tests/reports/report.html"
