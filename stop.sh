#!/bin/bash
# BTC 挖矿投资计算器 - 停止脚本

echo "========================================="
echo "  停止 BTC 挖矿投资计算器"
echo "========================================="

# 停止后端
BACKEND_PIDS=$(pgrep -f "uvicorn main:app" || true)
if [ -n "$BACKEND_PIDS" ]; then
    echo "停止后端: $BACKEND_PIDS"
    pkill -9 -f "uvicorn main:app"
else
    echo "后端未运行"
fi

# 停止前端
FRONTEND_PIDS=$(pgrep -f "python3 -m http.server 3000" || true)
if [ -n "$FRONTEND_PIDS" ]; then
    echo "停止前端: $FRONTEND_PIDS"
    pkill -9 -f "python3 -m http.server 3000"
else
    echo "前端未运行"
fi

sleep 1

# 验证
if pgrep -f "uvicorn main:app" >/dev/null || pgrep -f "python3 -m http.server 3000" >/dev/null; then
    echo "⚠ 仍有进程运行"
else
    echo "✓ 所有服务已停止"
fi

echo "========================================="

