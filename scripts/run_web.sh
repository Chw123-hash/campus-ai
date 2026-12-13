#!/usr/bin/env bash
# 一键启动「校园事务AI问答助手 · 网页版」
# 用法: bash scripts/run_web.sh [port]   （默认 8000）
set -e

PORT="${1:-8000}"
cd "$(dirname "$0")/.."

# 优先使用项目虚拟环境，否则使用系统 python3
PYTHON="${PYTHON:-.venv/bin/python}"
if [ ! -x "$PYTHON" ]; then
    PYTHON=python3
fi

echo "🚀 正在启动 校园事务AI问答助手（http://localhost:${PORT}）..."
echo "按 Ctrl+C 停止服务"

export WEB_PORT="$PORT"
exec "$PYTHON" -m src.web_app